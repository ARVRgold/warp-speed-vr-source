#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        internal SkyjackMesh Builder => B;
        internal Material Material => mat;
        internal float HatOpen { get; private set; } = 1;

        float StepSeconds = 60f / 128 / 2; // eighth notes: SOUNDHOLE is 128 BPM, other courses bring their song's tempo
        float beatClock, kickPulse, hatTarget = 1, lastS = float.NaN;
        int beatStep = -1, lastFret = -1, lastKey = -1, lastPipe = -1, hornStep = -1, lastExternalBeat = int.MinValue;
        Vector3 lastEye;
        static readonly int[] PipeTune = { 5, 7, 6, 8, 7, 9, 8, 10, 9, 7, 8, 6 };

        internal void Animate(float dt, Vector3 eye, float progress, bool racing, double externalClock = double.NaN)
        {
            if (sky != null) sky.localPosition = eye;
            bool shared = !double.IsNaN(externalClock);
            if (shared) clock = (float)externalClock;
            else clock += dt;
            HazardsAnimate(dt);
            DebrisStep(dt);
            GuideStep(dt);
            if (data != null) { DataAnimate(dt, eye, progress, racing); lastEye = eye; }
            for (int i = 0; i < notes.Count; i++)
            {
                notes[i].localPosition = noteBase[i] + Y * Mathf.Sin(clock * .6f + i) * 4;
                notes[i].localRotation = Quaternion.Euler(0, clock * 8 + i * 40, Mathf.Sin(clock * .5f + i) * 8);
            }
            if (flash < 1)
            {
                flash += dt * 1.8f;
                burst.localScale = Vector3.one * (2 + 24 * flash);
                if (flash >= 1) burst.gameObject.SetActive(false);
            }
            for (int i = 0; i < glint.Length; i++)
            {
                if (glintLife[i] <= 0) continue;
                glintLife[i] -= dt;
                float wob = 1 + .35f * Mathf.Sin(clock * 95 + i);
                glint[i].localScale = new Vector3(glintSize[i].x * wob, glintSize[i].y * wob, glintSize[i].z);
                if (glintLife[i] <= 0) glint[i].gameObject.SetActive(false);
            }
            if (data != null) return;
            KrakenStep(eye);
            kickPulse = Mathf.MoveTowards(kickPulse, 0, dt * 6);
            kick.localScale = Vector3.one * (1 + .05f * kickPulse);
            for (int i = 0; i < cymbals.Count; i++)
            {
                var c = cymbals[i];
                c.Wobble = Mathf.MoveTowards(c.Wobble, 0, dt * .6f);
                c.T.localRotation = Quaternion.AngleAxis(Mathf.Sin(clock * 9 + i) * c.Wobble * 14, c.Axis);
                cymbals[i] = c;
            }

            // The band keeps time whether or not anyone is near: the hi-hat chomps on the "and" of two and four.
            bool nearDrums = racing && !float.IsNaN(progress) && T.Between(T.ToForward(progress), KickS - 320, CymbalS + 260);
            if (shared)
            {
                int totalStep = Mathf.FloorToInt((float)(externalClock / StepSeconds));
                int modStep = ((totalStep - 1) % 8 + 8) % 8;
                if (lastExternalBeat == int.MinValue || totalStep < lastExternalBeat || totalStep - lastExternalBeat > 4)
                {
                    lastExternalBeat = totalStep;
                    beatStep = modStep;
                    hatTarget = beatStep == 3 || beatStep == 7 ? 0 : 1;
                    HatOpen = hatTarget;
                }
                else if (totalStep > lastExternalBeat)
                {
                    for (int s = lastExternalBeat + 1; s <= totalStep; s++)
                    {
                        beatStep = ((s - 1) % 8 + 8) % 8;
                        hatTarget = beatStep == 3 || beatStep == 7 ? 0 : 1;
                        if (!nearDrums) continue;
                        Vector3 drums = root.position + kickAt;
                        if (beatStep == 0 || beatStep == 4 || beatStep == 5) { music.PlayAt(SkyjackVoice.Kick, 60, .9f, drums); kickPulse = 1; }
                        if (beatStep == 2 || beatStep == 6) music.PlayAt(SkyjackVoice.Snare, 60, .6f, drums);
                        music.PlayAt(SkyjackVoice.Hat, 60, beatStep == 3 || beatStep == 7 ? .55f : .22f, root.position + hatAt);
                    }
                    lastExternalBeat = totalStep;
                }
            }
            else
            {
                beatClock += dt;
                while (beatClock >= StepSeconds)
                {
                    beatClock -= StepSeconds;
                    beatStep = (beatStep + 1) % 8;
                    hatTarget = beatStep == 3 || beatStep == 7 ? 0 : 1;
                    if (!nearDrums) continue;
                    Vector3 drums = root.position + kickAt;
                    if (beatStep == 0 || beatStep == 4 || beatStep == 5) { music.PlayAt(SkyjackVoice.Kick, 60, .9f, drums); kickPulse = 1; }
                    if (beatStep == 2 || beatStep == 6) music.PlayAt(SkyjackVoice.Snare, 60, .6f, drums);
                    music.PlayAt(SkyjackVoice.Hat, 60, beatStep == 3 || beatStep == 7 ? .55f : .22f, root.position + hatAt);
                }
            }
            HatOpen = Mathf.MoveTowards(HatOpen, hatTarget, dt * 12);
            hatTop.localPosition = hatAt + Y * Mathf.Lerp(-5.5f, 8, HatOpen);

            if (racing && !float.IsNaN(progress)) Interact(eye, progress);
            else lastS = float.NaN;
            lastEye = eye;
        }

        bool Crossed(float a, float lw, float w)
        {
            if (T.Reversed) { float swap = lw; lw = w; w = swap; }
            float d = w - lw;
            if (d < -T.Length * .5f) d += T.Length;
            return d > 0 && d < 200 && T.Between(a, lw, w);
        }

        void Interact(Vector3 eye, float progress)
        {
            float w = T.ToForward(progress), lw = float.IsNaN(lastS) ? w : T.ToForward(lastS); // the instruments' own arc length
            lastS = progress;

            // Guitar neck: every fret you cross rings the string you are over, climbing the neck.
            if (eye.z >= Nut && eye.z <= FretZ(20) && Mathf.Abs(eye.x) < 50 && eye.y > -40 && eye.y < 40 && w < T.ToForward(T.ControlS[T.Soundhole]) + 60)
            {
                int fret = 0;
                for (int k = 1; k <= 20; k++) if (FretZ(k) <= eye.z) fret = k;
                if (fret != lastFret && fret > 0)
                {
                    int str = Mathf.Clamp(Mathf.RoundToInt((eye.x + 20) / 8), 0, 5);
                    music.Play(SkyjackVoice.Pluck, Mathf.Min(96, OpenStrings[str] + fret), .3f);
                    float z0 = FretZ(fret - 1), z1 = FretZ(fret);
                    GlintBeam(V(StringX(str), StringY(z0), z0), V(StringX(str), StringY(z1), z1), 1.1f);
                }
                lastFret = fret;
            }
            else lastFret = -1;

            // Soundhole: the whole chord strums as you dive through.
            if ((lastEye.y > GuitarTop) != (eye.y > GuitarTop) && new Vector2(eye.x, eye.z - HoleZ).magnitude < HoleR + 6)
            {
                for (int i = 0; i < 6; i++)
                {
                    music.Play(SkyjackVoice.Pluck, OpenStrings[i], .26f, i * .035f);
                    GlintBeam(V(StringX(i), StringY(HoleZ - 60), HoleZ - 60), V(StringX(i), StringY(HoleZ + 60), HoleZ + 60), 1.2f);
                }
                music.Play(SkyjackVoice.Kick, 60, .45f);
            }

            if (Crossed(KickS, lw, w))
            {
                music.Play(SkyjackVoice.Crash, 60, .42f);
                for (int i = 0; i < cymbals.Count; i++) { var c = cymbals[i]; c.Wobble = 1; cymbals[i] = c; }
                kickPulse = 1;
            }

            // French horn: the coil climbs a scale.
            if (T.Between(w, HornIn, HornOut))
            {
                int step = (int)((T.Wrap(w - HornIn)) / 70);
                if (step != hornStep) music.Play(SkyjackVoice.Horn, SkyjackMusic.Penta(5 + step), .34f);
                hornStep = step;
            }
            else hornStep = -1;
            if (Crossed(HornOut + 90, lw, w))
                foreach (int m in new[] { 5, 7, 9 }) music.Play(SkyjackVoice.Horn, SkyjackMusic.Penta(m), .26f);

            // Keyboard glissando: each white key under you plays.
            float keysTo = KeysFrom + KeyLength * WhiteKeys;
            if (T.Between(w, KeysFrom, keysTo))
            {
                int key = Mathf.Clamp((int)(T.Wrap(w - KeysFrom) / KeyLength), 0, WhiteKeys - 1);
                float sKey = KeysFrom + KeyLength * key + KeyLength * .5f;
                if (key != lastKey && (eye - KeyTop(T.ToForward(sKey))).magnitude < 45)
                {
                    music.Play(SkyjackVoice.Piano, SkyjackMusic.WhiteKey(key), .34f);
                    Quaternion q = T.Frame(T.ToForward(sKey));
                    Glint(KeyTop(T.ToForward(sKey)) + q * Y * .3f, q, V(34, .9f, KeyLength - .6f), .3f);
                }
                lastKey = key;
            }
            else lastKey = -1;

            if (Crossed(PianoIn, lw, w))
                foreach (int m in new[] { 45, 57, 60, 64 }) music.Play(SkyjackVoice.Piano, m, .3f);
            if (Crossed(PianoOut, lw, w)) { music.Play(SkyjackVoice.Piano, 33, .4f); music.Play(SkyjackVoice.Piano, 45, .3f); }

            // Organ pipes: a phrase as you weave.
            if (T.Between(w, OrganFrom, OrganTo))
            {
                int pipe = (int)(T.Wrap(w - OrganFrom) / PipeStep);
                if (pipe != lastPipe)
                {
                    music.Play(SkyjackVoice.Organ, SkyjackMusic.Penta(PipeTune[pipe % PipeTune.Length]), .26f);
                    if (pipe % 4 == 0) music.Play(SkyjackVoice.Organ, SkyjackMusic.Penta(PipeTune[pipe % PipeTune.Length] - 5), .18f);
                }
                lastPipe = pipe;
            }
            else lastPipe = -1;

            // Harp: crossing the string plane plays a glissando and the nearest strings shimmer.
            float da = Vector3.Dot(lastEye - harpO, harpN), db = Vector3.Dot(eye - harpO, harpN);
            if ((da < 0) != (db < 0) && (eye - harpO).magnitude < 140)
            {
                for (int i = 0; i < 10; i++) music.Play(SkyjackVoice.Harp, SkyjackMusic.Penta(4 + i), .24f, i * .045f);
                float u = Vector3.Dot(eye - harpO, harpU);
                int shown = 0;
                for (float reach = 8; reach < 60 && shown < 8; reach += 8)
                    foreach (var str in harpStrings)
                    {
                        float su = Vector3.Dot(str.a - harpO, harpU);
                        if (Mathf.Abs(su - u) <= reach && Mathf.Abs(su - u) > reach - 8 && shown < 8) { GlintBeam(str.a, str.b, 1.3f); shown++; }
                    }
            }
        }

        // Shooting a cymbal crashes it. Positions in race-root space.
        internal bool HitCymbal(Vector3 a, Vector3 b)
        {
            for (int i = 0; i < cymbals.Count; i++)
            {
                var c = cymbals[i];
                if (SkyjackRacers.SegmentDistance(a, b, c.C) > c.R * .8f) continue;
                c.Wobble = 1; cymbals[i] = c;
                music.PlayAt(SkyjackVoice.Crash, 60, .8f, root.position + c.C);
                return true;
            }
            return false;
        }
    }
}
#endif
