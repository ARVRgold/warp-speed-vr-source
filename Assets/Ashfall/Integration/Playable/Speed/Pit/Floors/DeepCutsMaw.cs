#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// How THE ANGLER swallows you, on every machine for its own player. He swims round until he is in front of your eyes, opens the garage door and comes over you: teeth above, teeth below, the tongue, the light in the throat.
    /// The jaws shut, one blink of dark; then you sit on his tongue and look out between his teeth, he takes two bites, the tongue lifts, and down it goes, slowly dark. He moves and the mouth moves; you never do, and nothing turns your head.
    /// </summary>
    internal sealed partial class DeepCuts
    {
        const float Rounds = 2.2f, Comes = 1.75f, Blink_ = .34f, Mouthful = 5.4f, Swallow_ = Rounds + Comes + Blink_ + Mouthful;
        float eatAt = -1f, eatLook, eatTurn, eatFar, eatHigh, eatSwing; int eatStep; Angler eater; PitRig maw; Vector3 mawAt, mawFeet; Action<PitFx> mawGlow; Func<PitBody, Vector3> pinned;

        void Eat(int id)
        {
            NoMaw(); PitFoe foe = null; foreach (var f in Run.Foes) if (f.Id == id) foe = f; eater = foe == null ? null : foe.Brain as Angler; if (eater == null) return; if (Run.Host) { eater.Asleep = true; foe.Rethink(null); } eatAt = 0f; eatStep = 0; eater.Eats = true; eater.EatAt = foe.Pos; eater.EatTurn = foe.Rig.Root.rotation; if (Run.Quiet) return;
            var d = foe.Pos - Run.Eye; eatTurn = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; eatFar = PitNav.Flat(d).magnitude; eatHigh = d.y; eatLook = LookYaw; eatSwing = Mathf.DeltaAngle(eatTurn, eatLook); foe.Rig.Play("swim", 1f, true, 0f, .4f); Run.Sound.Play("angler_growl", foe.Pos, 1f);
        }
        float LookYaw { get { var l = Run.Gaze * Vector3.forward; if (l.x * l.x + l.z * l.z < .04f) l = Run.Gaze * Vector3.up * -Mathf.Sign(l.y); return Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg; } }
        void NoMaw() { if (eater != null) eater.Eats = false; eater = null; eatAt = -1f; maw?.Dispose(); maw = null; if (mawGlow != null) { Run.Fx.Extra -= mawGlow; mawGlow = null; } if (pinned != null && Me != null && Me.Ride == pinned) Me.Ride = null; pinned = null; }
        void Pin_() { if (Me == null || pinned != null || Me.Ride != null) return; pinned = _ => Vector3.zero; Me.Ride = pinned; }
        static void Both(float hard, float seconds) { PitSelf.Buzz(0, hard, seconds); PitSelf.Buzz(1, hard, seconds); }

        void Eating(float dt)
        {
            float t = eatAt += dt; if (Run.Quiet || eater == null) { if (t > Swallow_) eatAt = -1f; return; } var foe = eater.Me; var eye = Run.Eye;
            if (t < Rounds)
            {
                // Round to where one is looking: on a bow, nose first, and at the end the whole face.
                eatLook = Mathf.MoveTowardsAngle(eatLook, LookYaw, 50f * dt); float k = Mathf.SmoothStep(0f, 1f, t / Rounds), a = eatTurn + Mathf.DeltaAngle(eatTurn, eatTurn + eatSwing) * k; a = Mathf.LerpAngle(a, eatLook, Mathf.SmoothStep(0f, 1f, (t - Rounds * .6f) / (Rounds * .4f)));
                float far = Mathf.Lerp(Mathf.Max(8f, eatFar), 12f, k), high = Mathf.Lerp(eatHigh, .55f, k); var out_ = Quaternion.Euler(0, a, 0) * Vector3.forward; var at = eye + out_ * far + Vector3.up * high; var along = Vector3.Cross(Vector3.up, out_) * Mathf.Sign(eatSwing); var face = Vector3.Slerp(along, -out_, Mathf.SmoothStep(0f, 1f, (k - .35f) / .6f));
                eater.EatAt = at; eater.EatTurn = Quaternion.LookRotation(face, Vector3.up); if (eatStep == 0 && t > Rounds - .55f) { eatStep = 1; foe.Rig.Play("inhale", 1f, true, 0f, .5f); Run.Sound.Play("maw_open", at, 1f); Run.Sound.Play("angler_inhale", at, 1f); } Breathes(foe); return;
            }
            if (t < Rounds + Comes)
            {
                Pin_(); float k = (t - Rounds) / Comes; k = k * k * (3f - 2f * k) * .55f + k * k * .45f; var out_ = Quaternion.Euler(0, eatLook, 0) * Vector3.forward; eater.EatAt = eye + out_ * Mathf.Lerp(12f, 3.75f, k) + Vector3.up * Mathf.Lerp(.55f, .75f, k); eater.EatTurn = Quaternion.LookRotation(-out_, Vector3.up); Breathes(foe); if (k > .5f && (eatBuzz -= dt) < 0f) { eatBuzz = .1f; Both(.15f + .4f * k, .04f); }
                if (eatStep < 2 && t > Rounds + Comes - .16f) { eatStep = 2; foe.Rig.Play("swallow", 1f, true, .64f, .06f); Run.Sound.Play("maw_shut", eye, 1f); veilTo = 1f; veilBy = 1f / .15f; white = false; Both(1f, .16f); } return;
            }
            if (t < Rounds + Comes + Blink_) { veil = veilTo = 1f; eater.EatAt = eye + Vector3.down * 400f; return; }
            if (maw == null)
            {
                eater.EatAt = eye + Vector3.down * 400f; var m = Run.Prop("maw"); if (m == null) { eatAt = Swallow_; return; } maw = new PitRig(m, Run.Stage, "In his mouth"); mawAt = eye; mawFeet = Me != null ? Me.Feet : eye; maw.Root.SetPositionAndRotation(eye, Quaternion.Euler(0, LookYaw, 0)); maw.SetBase("idle"); maw.Play("mouth", 1f, true, 0f, 0f);
                maw.Happened = e => { if (e == "open") Run.Sound.Play("maw_open", mawAt, .7f); else if (e == "gulp") Run.Sound.Play("angler_gulp", mawAt, 1f); else { Run.Sound.Play("maw_shut", mawAt, .8f); Both(.7f, .1f); Run.Fx.Burst(PitBit.Ring, maw.Root.TransformPoint(0f, -.3f, 1.7f), 12, 1.6f, .07f, .9f, foam, -2f); } }; mawGlow = MawLight; Run.Fx.Extra += mawGlow; veilTo = 0f; veilBy = 1f / .4f;
            }
            float s = t - (Rounds + Comes + Blink_); if (s < Mouthful + .6f) { maw.Root.position = mawAt + (Me != null ? Me.Feet - mawFeet : Vector3.zero); float open = Mathf.Clamp01(Mathf.InverseLerp(.35f, 1f, s)) * (1f - .75f * Mathf.Clamp01(Mathf.InverseLerp(3.9f, 5f, s))); maw.Light = Color.Lerp(new Color(.34f, .22f, .42f), new Color(.95f, .92f, 1f), open); maw.Glow = .55f + .6f * open; maw.Step(dt); if ((eatBuzz -= dt) < 0f) { eatBuzz = .2f; Run.Fx.Burst(PitBit.Ring, maw.Root.TransformPoint(UnityEngine.Random.Range(-1f, 1f), -.8f, 1.5f), 1, .3f, .05f, 1.6f, foam, -1.2f); } }
            if (s > 4.15f && veilTo < 1f) { veilTo = 1f; veilBy = 1f / 1.05f; white = false; }
        }
        float eatBuzz;
        /// <summary>Water that goes his way, past your ears.</summary>
        void Breathes(PitFoe foe) { if (foe.Rig.Action != "inhale" && eatStep != 1) return; var m = foe.Rig.Point("throat"); for (int i = 0; i < 2; i++) { var from = Run.Eye + UnityEngine.Random.onUnitSphere * 5f; var d = m - from; if (d.magnitude > 1.5f) Run.Fx.Line(from, from + d.normalized * 1.2f, .03f, .3f, new Color(.7f, .95f, 1f, .5f)); } }
        /// <summary>The golden microphone out there, and the glow of the throat behind you.</summary>
        void MawLight(PitFx fx)
        {
            if (maw == null) return; var r = Run.Gaze * Vector3.right; var u = Run.Gaze * Vector3.up; float b = .5f + .5f * Mathf.Sin(Run.Clock * 3f); void Disc(Vector3 p, float w, Color ink) { fx.Quad(p - r * w - u * w, p - r * w + u * w, p + r * w + u * w, p + r * w - u * w, PitBit.Disc, ink); } var mic = maw.Point("mic"); Disc(mic, .62f + .08f * b, new Color(1f, .80f, .30f, .34f)); Disc(mic, .34f, new Color(1f, .92f, .62f, .5f)); Disc(maw.Point("throat"), .8f + .1f * b, new Color(1f, .2f, .35f, .28f));
        }
    }
}
#endif
