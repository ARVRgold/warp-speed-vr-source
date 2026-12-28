#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Tools
{
    /// <summary>THE SHOVEL (floor 7): swats whole rows aside, and held in the way its blade stops what comes.</summary>
    internal sealed class Shovel : PitTool
    {
        readonly Swish air = new Swish(); float tip, rung = -9f; Vector3 was; bool had; internal override string Label { get { return "SHOVEL"; } } internal override string Detail { get { return "SWAT, OR HOLD IT UP"; } }
        bool Two { get { return Other.Grip > .5f && Vector3.Distance(Other.At, At(0, -.27f, 0)) < .34f; } }
        /// <summary>The blade is up, where the thumb points: the model stands on its blade, so it is turned round. With two hands the shaft runs through both.</summary>
        protected override void Seat() { Stick(Rig, Hand, Two); }
        void Lay(bool two) { if (Rig == null) return; var up = H.Up; if (two) { var a = (H.At - Other.At).normalized; if (Vector3.Dot(a, up) > .4f) up = a; } var face = Vector3.ProjectOnPlane(H.Forward, up); if (face.sqrMagnitude < .01f) face = H.Turn * Vector3.right; var q = Quaternion.LookRotation(-face, -up); Rig.Root.SetPositionAndRotation(H.At - q * new Vector3(0f, .85f, 0f), q); }
        Vector3 Blade { get { return Rig != null ? Rig.Root.position + Rig.Root.up * .16f : At(0, .7f, 0); } }
        protected override void Use(float dt)
        {
            bool two = Two; Lay(two); var high = Blade; var low = Vector3.Lerp(H.At, high, .3f); float s = had ? (high - was).magnitude / Mathf.Max(.001f, dt) : 0f; tip = Mathf.Lerp(tip, s, .6f); was = high; had = true; air.Step(Run, Me, high, dt, Clock, "cleaver_swing", "axe_swing_hard", 4f, 12f); float strong = two ? 1.25f : 1f;
            int n = Sweep(low, high, .2f, 2.3f, v => Grade(v, 2.3f, 8.5f, 34f, 78f) * strong, 11f, .35f, PitPain.Bash, .8f); if (n > 0) { Run.Sound.Play("shovel_hit", high, Mathf.Lerp(.6f, 1f, Mathf.InverseLerp(3f, 9f, tip))); rung = Clock; Run.Fx.Pop(PitBit.Star, high, .1f, .5f, .16f, Color.white); }
        }
        internal override void Show(bool on) { base.Show(on); had = false; tip = 0f; air.Forget(); }
        internal override PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back)
        {
            back = Homeward(Run, at, way, 1.4f); float near = Near(at - way.normalized * .35f, at + way.normalized * .5f, Vector3.Lerp(H.At, Blade, .45f), Blade); if (near > .3f + size) return PitGuard.None; Run.Sound.Play("shovel_hit", Blade, 1f); if (Rig != null) Rig.Flash = 1f; return H.V.magnitude > 1.2f ? PitGuard.Bat : PitGuard.Block;
        }
    }

    /// <summary>THE CHAIN GUITAR (floor 7): one hand on the body, one at the neck, squeeze the trigger: it plays a riff and cuts whatever is before it. One hand alone can hold it, but then it shakes and cuts half as well.</summary>
    internal sealed class ChainGuitar : PitTool
    {
        static readonly Vector3 Body = new Vector3(-.1f, -.133f, .118f), Neck = new Vector3(0f, .245f, .01f); readonly Dictionary<PitFoe, float> last = new Dictionary<PitFoe, float>(); float rev, tick, riff, smoke, buzz; bool on, bites; int played; /// <summary>When the trigger of one was held on this machine for the last time: the solo in the music goes with it.</summary>
        internal static float Loud = -9f; internal override string Label { get { return "CHAIN GUITAR"; } } internal override string Detail { get { return "BOTH HANDS, TRIGGER"; } }
        internal override bool BothHands { get { return Two || Other.Grip > .5f && Vector3.Distance(Other.At, Place(Neck)) < .3f; } } bool Two { get; set; } internal override bool Using { get { return on; } } internal override void Show(bool shown) { base.Show(shown); on = false; Two = false; rev = 0f; }
        protected override void Seat() { Stick(Rig, Hand, Two); }
        Vector3 Place(Vector3 p) { return Rig != null ? Rig.Root.TransformPoint(p) : H.At + H.Forward * (p.y + .13f); } Vector3 along = Vector3.forward;
        void Lay()
        {
            var to = Other.At - H.At; float far = to.magnitude; Two = Other.Tracked && Other.Grip > .5f && far > .16f && far < (Two ? .95f : .7f) && Vector3.Angle(to, H.Forward) < (Two ? 95f : 70f); var want = Two ? to.normalized : (H.Forward + H.Up * .25f).normalized; along = Vector3.Slerp(along, want, Two ? .85f : .5f).normalized; var face = Vector3.ProjectOnPlane(H.Up - H.Forward * .2f, along); if (face.sqrMagnitude < .02f) face = Vector3.ProjectOnPlane(Vector3.up, along); var q = Quaternion.LookRotation(face, along); if (Rig != null) Rig.Root.SetPositionAndRotation(H.At - q * Body, q);
        }
        protected override void Use(float dt)
        {
            Lay(); on = H.Trigger > .35f || Two && Other.Trigger > .6f; rev = Mathf.MoveTowards(rev, on ? 1f : 0f, dt * (on ? 5f : 2.5f)); string clip = !on ? null : bites ? "cut" : "rev"; if (Rig != null) { if (clip == null) { if (Rig.Action != null) Rig.Release(.1f); } else if (Rig.Action != clip) Rig.Play(clip, 1f, true); Rig.Glow = 1f + rev; } if (on) Loud = Run.Clock; riff -= dt; smoke -= dt; if (!on) { bites = false; if (riff < 0f) played = 0; return; }
            Vector3 low = Place(new Vector3(0f, .3f, .02f)), tip = Place(new Vector3(0f, 1.06f, 0f)); float beat = Run.Score == null ? .5f : Run.Score.BeatSeconds; if (riff <= 0f) { riff = beat; Run.Sound.Play(played++ % 4 == 3 ? "chain_riff_end" : "chain_riff", H.At, 1f); if (!Run.Quiet) Run.Fx.Burst(PitBit.Note, tip, 1, 1.6f, .22f, .8f, new Color(1f, .75f, .2f), -1.4f); }
            if (smoke <= 0f) { smoke = .12f; Run.Fx.Burst(PitBit.Puff, Place(new Vector3(0f, -.275f, .07f)), 1, .5f, .11f, .7f, new Color(.75f, .7f, .85f, .55f), -1.2f); } if ((buzz -= dt) < 0f) { buzz = .05f; PitSelf.Buzz(Hand, bites ? .75f : .3f, .05f); if (Two) PitSelf.Buzz(1 - Hand, bites ? .6f : .22f, .05f); }
            if ((tick -= dt) > 0f) return; tick = .05f; bites = false; for (int i = 0; i < Run.Foes.Count; i++)
            {
                var f = Run.Foes[i]; if (!f.Targetable || f.Gap(low, tip) > .34f) continue; float t; if (last.TryGetValue(f, out t) && Clock - t < .1f) { bites = true; continue; } Vector3 at; int shape = f.ShapeOnWay(low, tip, .22f, out at); if (Vector3.Distance(at, Vector3.Lerp(low, tip, .5f)) > .9f) continue; last[f] = Clock; bites = true; Run.Strike(f, shape, (Two ? 21f : 11f) * Mathf.Lerp(.5f, 1f, rev), at, along, Me, f.Model.Size < 2f ? 1.6f : .2f, PitPain.Cut, .25f); if (!Run.Quiet) { Run.Fx.Sparks(at, -along, 4, new Color(1f, .85f, .3f), 5f); Run.Fx.Burst(f.Brain.Guts, at, 2, 4f, .1f, .6f, f.Brain.GutsInk, 6f); if (Run.Clock - bit > .16f) { bit = Run.Clock; Run.Sound.Play("chain_bite", at, .8f); } }
            }
        } float bit;
        /// <summary>A running chain knocks things out of the air.</summary>
        internal override PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back) { back = -way; if (!on) return PitGuard.None; return Near(at - way.normalized * .3f, at + way.normalized * .4f, Place(new Vector3(0f, .3f, 0f)), Place(new Vector3(0f, 1.05f, 0f))) < .22f + size ? PitGuard.Block : PitGuard.None; }
    }
}
#endif
