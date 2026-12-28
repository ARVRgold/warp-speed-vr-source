#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.HandsWeapons;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    public enum SpeedBladeVoice
    {
        Katana = 0,
        XCaliber = 1,
        Cyberblade = 2,
        Knife = 3,
    }

    /// <summary>
    /// Deterministic real-time "swishing machine" for melee blades.
    /// Driven continuously by exact 3D sword kinematics (tip speed, whip acceleration, angular speed,
    /// edge-on vs flat-of-blade alignment, and arc curvature). 0.4.1: air instead of steel ("a bit annoying, more swishy,
    /// less high pitched"): three broad bands of turbulent air between 200 Hz and 2.5 kHz whose middle follows the speed, a soft
    /// top, no comb and no singing sines (the cyberblade keeps a low hum). Every stroke draws its own pitch, weight and
    /// roughness, so no two sound alike, and a slow move is only a breath. Zero allocations on the audio thread.
    /// </summary>
    [RequireComponent(typeof(AudioSource))]
    public sealed class SpeedSwordSwishSynth : MonoBehaviour
    {
        AudioSource source;
        float sampleRate = 48000f;

        // Kinematic tracking (main thread)
        bool hasPrev;
        Vector3 prevTip, prevBase, prevTipVel;
        Transform prevFrame;
        float prevEdgeAlign, swordStrokeTravel, swordHandTravel;
        bool swordStrokeOpen;
        int currentBlade; // 0=katana, 1=xcaliber, 2=cyberblade, 3=knife

        // Thread-safe atomic/volatile targets written on main thread, smoothed on audio thread
        volatile float targetSpeed;      // 0..1 normalized tip speed
        volatile float targetAccel;      // 0..1 whip acceleration transient
        volatile float targetAngular;    // 0..1 angular whip velocity
        volatile float targetEdge;       // 0..1 (1 = razor edge-on cut, 0 = broad flat slap)
        volatile float targetCurve;      // 0..1 swing arc curvature
        volatile float targetVolume = 1f;
        volatile int targetBladeVoice;
        volatile int activeFlag;
        // What this stroke sounds like (0.4.1): pitch, weight of the low band, roughness of the air.
        volatile float targetPitch = 1f, targetWeight = 1f, targetRough = .4f;
        int lastDraw = -1; bool knifeStroke;
        void DrawStroke()
        {
            int k = UnityEngine.Random.Range(0, 6); if (k == lastDraw) k = (k + 1 + UnityEngine.Random.Range(0, 5)) % 6; lastDraw = k;
            targetPitch = (.84f + .065f * k) * UnityEngine.Random.Range(.975f, 1.025f); targetWeight = 1.18f - .11f * ((k * 2) % 5); targetRough = .22f + .10f * ((k * 3) % 5);
        }

        // Audio-thread DSP state (zero heap allocations)
        uint rngState = 0x5EEDB1ADu;
        float pink0, pink1, pink2;

        // Smoothed parameter followers
        float envSpeed, envWhip, envEdge, envAng, envCurve, envActive;

        // 3 State-Variable Resonant Filters (Sub-Air Body, Primary Swish Formant, Whip Transient)
        float svf1Low, svf1Band;
        float svf2Low, svf2Band;
        float svf3Low, svf3Band;
        float safetyLp;

        float safetyFloor, safetyLp2, turbulence = 1f, turbulenceTarget = 1f, pitchNow = 1f, weightNow = 1f, roughNow = .4f;
        int turbulenceLeft;

        // The cyberblade's hum
        double phaseA, phaseB;

        public static SpeedSwordSwishSynth Attach(Transform parent)
        {
            var go = new GameObject("SPEED Sword Swish Synth");
            go.transform.SetParent(parent, false);
            var src = go.AddComponent<AudioSource>();
            src.playOnAwake = true;
            src.loop = true;
            src.spatialBlend = 0.35f; // mostly intimate VR presence with subtle hand localization
            src.dopplerLevel = 0f;
            src.minDistance = 1.5f;
            src.maxDistance = 14f;
            src.volume = 1f;
            // Create a silent 1-second clip so Unity reliably runs OnAudioFilterRead on Android/Quest.
            var clip = AudioClip.Create("SpeedSwishCarrier", 48000, 1, 48000, false);
            src.clip = clip;
            var synth = go.AddComponent<SpeedSwordSwishSynth>();
            synth.source = src;
            synth.sampleRate = Mathf.Max(22050f, UnityEngine.AudioSettings.outputSampleRate);
            src.Play();
            return synth;
        }

        public void SetVolume(float volume)
        {
            targetVolume = Mathf.Clamp01(volume);
        }

        public void ResetMotion()
        {
            hasPrev = false;
            swordStrokeTravel = swordHandTravel = 0f;
            swordStrokeOpen = false;
            targetSpeed = 0f;
            targetAccel = 0f;
            targetAngular = 0f;
            activeFlag = 0;
        }

        /// <summary>
        /// Feed exact frame-by-frame blade kinematics from R23HandsWeapons.
        /// </summary>
        public void SampleKinematics(
            string bladeId,
            Vector3 basePos,
            Vector3 tipPos,
            Vector3 edgeForward,
            float dt,
            bool usable,
            Transform motionFrame = null)
        {
            if (!usable || dt <= 0.0001f || !float.IsFinite(tipPos.sqrMagnitude))
            {
                ResetMotion();
                return;
            }

            if (source != null && !source.isPlaying) source.Play();
            transform.position = Vector3.Lerp(basePos, tipPos, 0.72f);

            int voice = MapVoice(bladeId);
            if (voice != currentBlade || !ReferenceEquals(motionFrame, prevFrame))
            {
                ResetMotion();
                currentBlade = targetBladeVoice = voice;
                prevFrame = motionFrame;
            }
            activeFlag = 1;

            // F1: measure the swing in the player's own frame (the rig's tracking origin), so flying,
            // dashing or turning with a blade out is not heard as a swing. Only blade motion relative
            // to the body counts.
            if (motionFrame != null)
            {
                basePos = motionFrame.InverseTransformPoint(basePos);
                tipPos = motionFrame.InverseTransformPoint(tipPos);
                edgeForward = motionFrame.InverseTransformDirection(edgeForward);
            }

            if (!hasPrev)
            {
                prevBase = basePos;
                prevTip = tipPos;
                prevTipVel = Vector3.zero;
                prevEdgeAlign = 0.5f;
                hasPrev = true;
                return;
            }

            float invDt = 1f / Mathf.Clamp(dt, 0.002f, 0.05f);
            Vector3 tipVel = (tipPos - prevTip) * invDt;
            Vector3 baseVel = (basePos - prevBase) * invDt;
            // Relative tip velocity isolates true sword swing from walking/flying translation!
            Vector3 relTipVel = tipVel - baseVel * 0.78f;
            float tipSpd = relTipVel.magnitude;

            Vector3 prevDir = (prevTip - prevBase);
            Vector3 curDir = (tipPos - basePos);
            float angSpd = prevDir.sqrMagnitude > 0.0001f && curDir.sqrMagnitude > 0.0001f
                ? Vector3.Angle(prevDir, curDir) * Mathf.Deg2Rad * invDt
                : 0f;

            Vector3 tipAccVec = (relTipVel - prevTipVel) * invDt;
            float whipAccel = Mathf.Max(0f, Vector3.Dot(tipAccVec, tipSpd > 0.1f ? relTipVel / tipSpd : Vector3.zero));
            // Also detect crisp snap-stops / curvature changes for dramatic whip cracks
            float perpAccel = tipSpd > 0.5f
                ? Vector3.Cross(relTipVel / tipSpd, tipAccVec).magnitude
                : 0f;

            // Edge alignment: 1.0 when slicing directly along the sharpened edge, 0.0 when slapping flat of blade
            float edgeAlign = prevEdgeAlign;
            if (tipSpd > 0.4f && edgeForward.sqrMagnitude > 0.001f)
            {
                Vector3 velDir = relTipVel / tipSpd;
                edgeAlign = Mathf.Abs(Vector3.Dot(velDir, edgeForward.normalized));
            }

            // Deterministic normalized control parameters (0..1). 0.1.0: the swords' floors are raised (tip
            // .85 -> 2.5 m/s, rotation 1.2 -> 3 rad/s, whip 12 -> 25 m/s^2) with the full-scale points kept, so
            // big slashes sound as before; the knife keeps the old floors.
            bool knife = voice == (int)SpeedBladeVoice.Knife;
            float speedNorm = knife ? Mathf.Clamp01((tipSpd - 0.85f) / 11.5f) : Mathf.Clamp01((tipSpd - SwordSpeedFloor) / (12.35f - SwordSpeedFloor));
            float angNorm = knife ? Mathf.Clamp01((angSpd - 1.2f) / 15.0f) : Mathf.Clamp01((angSpd - 3.0f) / 13.2f);
            float accelNorm = knife ? Mathf.Clamp01((whipAccel - 12f) / 95f) : Mathf.Clamp01((whipAccel - 25f) / 82f);
            float curveNorm = Mathf.Clamp01(perpAccel / (Mathf.Max(1f, tipSpd) * 18f));

            // 0.1.0 (playtest 2, "only on larger movements"): a sword sings only once one continuous stroke (tip at
            // SwordWhooshSpeed or faster, no reversal) has carried the tip SwordWhooshTravel and the hand
            // SwordHandTravel. A wrist turn moves the hand only a few centimetres, so it stays silent. An open
            // stroke stays open down to SwordSpeedFloor, so the swish fades out with the blade instead of cutting.
            bool audible = knife;
            if (!knife)
            {
                float hold = swordStrokeOpen ? SwordSpeedFloor : R24MeleeRuntime.SwordWhooshSpeed;
                if (tipSpd < hold || Vector3.Dot(relTipVel, prevTipVel) < 0f)
                {
                    swordStrokeTravel = swordHandTravel = 0f;
                    swordStrokeOpen = false;
                }
                if (tipSpd >= hold)
                {
                    swordStrokeTravel += tipSpd / invDt;
                    swordHandTravel += baseVel.magnitude / invDt;
                }
                if (!swordStrokeOpen && swordStrokeTravel >= R24MeleeRuntime.SwordWhooshTravel && swordHandTravel >= SwordHandTravel) { swordStrokeOpen = true; DrawStroke(); }
                audible = swordStrokeOpen;
            }
            if (knife) { bool moving = tipSpd > 1.6f; if (moving && !knifeStroke) DrawStroke(); knifeStroke = moving && Vector3.Dot(relTipVel, prevTipVel) >= 0f; }
            targetSpeed = audible ? Mathf.Clamp01(speedNorm * 0.72f + angNorm * 0.42f) : 0f;
            targetAngular = audible ? angNorm : 0f;
            targetAccel = audible ? accelNorm : 0f;
            targetEdge = edgeAlign;
            targetCurve = curveNorm;

            prevBase = basePos;
            prevTip = tipPos;
            prevTipVel = relTipVel;
            prevEdgeAlign = edgeAlign;
        }

        const float SwordSpeedFloor = 2.5f, SwordHandTravel = 0.2f;

        static int MapVoice(string id)
        {
            if (id == "excalibur" || id == "axe") return (int)SpeedBladeVoice.XCaliber;
            if (id == "cyberblade") return (int)SpeedBladeVoice.Cyberblade;
            if (id == "knife") return (int)SpeedBladeVoice.Knife;
            return (int)SpeedBladeVoice.Katana;
        }

        void OnAudioFilterRead(float[] data, int channels)
        {
            if (data == null || data.Length == 0 || channels <= 0) return;
            float sr = sampleRate > 10000f ? sampleRate : 48000f;
            float invSr = 1f / sr;
            float twoPiInvSr = 6.2831853f * invSr;

            float tSpd = targetSpeed;
            float tAcc = targetAccel;
            float tAng = targetAngular;
            float tEdg = targetEdge;
            float tCrv = targetCurve;
            float tVol = targetVolume;
            float tAct = activeFlag != 0 ? 1f : 0f;
            int voice = targetBladeVoice;

            // Per blade: where its air sits, how heavy it is, how fast it swells and dies.
            float freqScale = 1f, bodyScale = 1f, humGain = 0f, attackSpd = .0040f, releaseSpd = .00050f;
            switch ((SpeedBladeVoice)voice)
            {
                case SpeedBladeVoice.XCaliber: freqScale = .74f; bodyScale = 1.35f; attackSpd = .0030f; releaseSpd = .00038f; break;                      // a heavy broadsword
                case SpeedBladeVoice.Cyberblade: freqScale = .95f; bodyScale = 1.05f; humGain = .075f; attackSpd = .0046f; releaseSpd = .00046f; break; // with a hum of its own
                case SpeedBladeVoice.Knife: freqScale = 1.22f; bodyScale = .62f; attackSpd = .0070f; releaseSpd = .00095f; break;                        // short and light
            }
            float lowCut = 1f - Mathf.Exp(-twoPiInvSr * 170f), floorLp = safetyFloor;
            float topCut = 1f - Mathf.Exp(-twoPiInvSr * 3000f); // two of these in a row: the soft top
            float tPitch = targetPitch, tWeight = targetWeight, tRough = targetRough, pit = pitchNow, wei = weightNow, rou = roughNow, lpB = safetyLp2, tur = turbulence, turTo = turbulenceTarget; int turLeft = turbulenceLeft;

            float eSpd = envSpeed, eWhip = envWhip, eEdg = envEdge, eAng = envAng, eCrv = envCurve, eAct = envActive;
            float l1 = svf1Low, b1 = svf1Band;
            float l2 = svf2Low, b2 = svf2Band;
            float l3 = svf3Low, b3 = svf3Band;
            float lp = safetyLp;
            uint rng = rngState;
            float p0 = pink0, p1 = pink1, p2 = pink2;
            double phA = phaseA, phB = phaseB;

            int frames = data.Length / channels;
            for (int i = 0; i < frames; i++)
            {
                // Smooth envelopes (fast intuitive attack, velvety natural tail)
                eAct += (tAct - eAct) * 0.002f;
                eSpd += (tSpd - eSpd) * (tSpd > eSpd ? attackSpd : releaseSpd);
                eWhip += (tAcc - eWhip) * (tAcc > eWhip ? 0.012f : 0.00065f);
                eAng += (tAng - eAng) * (tAng > eAng ? 0.006f : 0.0007f);
                eEdg += (tEdg - eEdg) * 0.0018f;
                eCrv += (tCrv - eCrv) * 0.002f;

                float gate = eAct * (eSpd + eWhip * 0.55f);
                if (gate < 0.0004f)
                {
                    // Completely silent at rest (zero background hiss!)
                    l1 *= 0.995f; b1 *= 0.995f; l2 *= 0.995f; b2 *= 0.995f; l3 *= 0.995f; b3 *= 0.995f; lp *= 0.995f; lpB *= 0.995f;
                    for (int c = 0; c < channels; c++) data[i * channels + c] = 0f;
                    continue;
                }

                // Deterministic xorshift white + 3-pole pink air turbulence
                rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5;
                float white = ((int)rng) * (1f / 2147483648f);
                p0 = 0.996f * p0 + white * 0.045f;
                p1 = 0.982f * p1 + white * 0.095f;
                p2 = 0.920f * p2 + white * 0.210f;
                float pinkAir = (p0 + p1 + p2 + white * 0.12f);

                // Turbulence: the strength of the air wanders 20 to 45 times a second. That is what makes it a swish and not a hiss.
                if (--turLeft <= 0) { turLeft = (int)(sr * (.022f + .026f * (.5f + .5f * white))); turTo = 1f + rou * ((((rng >> 9) & 1023) / 511.5f) - 1f); }
                tur += (turTo - tur) * .0011f;
                pit += (tPitch - pit) * .003f; wei += (tWeight - wei) * .003f; rou += (tRough - rou) * .003f;
                float scale = freqScale * pit;

                // The push of air: 210 to 520 Hz, fuller for the flat of the blade.
                float f1Hz = Mathf.Clamp((225f + eSpd * 250f + eWhip * 60f) * scale, 170f, 700f);
                float f1 = Mathf.Min(0.45f, 2f * Mathf.Sin(3.1415927f * f1Hz * invSr));
                float h1 = pinkAir - l1 - .92f * b1; b1 += f1 * h1; l1 += f1 * b1;
                float push = b1 * .78f * bodyScale * wei * (.80f + (1f - eEdg) * .45f);

                // The swish: 450 to 2000 Hz with the speed, broad, a little narrower for a clean cut.
                float f2Hz = Mathf.Clamp((430f + eSpd * 1150f + eAng * 380f + eEdg * 120f) * scale, 300f, 2300f);
                float f2 = Mathf.Min(0.6f, 2f * Mathf.Sin(3.1415927f * f2Hz * invSr));
                float h2 = pinkAir - l2 - (.86f - .24f * eEdg) * b2; b2 += f2 * h2; l2 += f2 * b2;

                // The breath on top: 1 to 2.4 kHz, only when it is fast.
                float f3Hz = Mathf.Clamp((950f + eSpd * 900f + eWhip * 500f) * scale, 700f, 2500f);
                float f3 = Mathf.Min(0.7f, 2f * Mathf.Sin(3.1415927f * f3Hz * invSr));
                float h3 = white * .30f - l3 - .95f * b3; b3 += f3 * h3; l3 += f3 * b3;
                float air = push * .95f + b2 * 1.35f + b3 * (eSpd * eSpd * 1.25f + eWhip * .5f);

                if (humGain > 0f)
                {
                    float glide = 1f + eSpd * .22f; phA += 148f * glide * twoPiInvSr; phB += 296.7f * glide * twoPiInvSr; if (phA > 6.283185307) phA -= 6.283185307; if (phB > 6.283185307) phB -= 6.283185307;
                    air += ((float)Math.Sin(phA) * .65f + (float)Math.Sin(phB) * .35f) * humGain * (.3f + eSpd);
                }

                // A slow move is a breath; the loudness grows faster than the speed.
                float amp = eAct * tVol * Mathf.Clamp01(Mathf.Pow(eSpd, 1.5f) * 1.20f + eWhip * eSpd * .45f);
                floorLp += (air - floorLp) * lowCut; air -= floorLp; // nothing under 170 Hz
                float raw = air * amp * tur * 1.02f;
                lp += (raw - lp) * topCut; lpB += (lp - lpB) * topCut;
                float outSample = (float)Math.Tanh(lpB * 1.35f) * 0.78f;

                for (int c = 0; c < channels; c++)
                    data[i * channels + c] = outSample;
            }

            envSpeed = eSpd; envWhip = eWhip; envEdge = eEdg; envAng = eAng; envCurve = eCrv; envActive = eAct;
            svf1Low = l1; svf1Band = b1;
            svf2Low = l2; svf2Band = b2;
            svf3Low = l3; svf3Band = b3;
            safetyLp = lp;
            rngState = rng;
            pink0 = p0; pink1 = p1; pink2 = p2;
            safetyFloor = floorLp; safetyLp2 = lpB; turbulence = tur; turbulenceTarget = turTo; turbulenceLeft = turLeft; pitchNow = pit; weightNow = wei; roughNow = rou;
            phaseA = phA; phaseB = phB;
        }
    }
}
#endif
