#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Tools
{
    /// <summary>
    /// THE JACKHAMMER (floor 9): both hands on the bar, trigger, and it drives whoever stands before its tip into the ground like a nail. It strikes twice a beat; the blow on the beat is the hard one and sends a ring through the floor.
    /// One hand can hold it, too, then it strikes half as hard.
    /// </summary>
    internal sealed class Jackhammer : PitTool
    {
        static readonly Vector3 Left = new Vector3(-.42f, 0f, 0f); const float Long = .95f; int beat = -1; float rev; bool on, two; Vector3 down = Vector3.down; Quaternion lay = Quaternion.identity; readonly Dictionary<PitFoe, int> nails = new Dictionary<PitFoe, int>();
        internal override string Label { get { return "JACKHAMMER"; } } internal override string Detail { get { return "PALMS DOWN, TRIGGER"; } }
        internal override bool BothHands { get { return two || Vector3.Distance(Other.At, Grip) < (Other.Grip > .5f ? .32f : .2f); } } internal override bool Using { get { return on; } }
        internal override void Show(bool shown) { base.Show(shown); on = two = false; rev = 0f; beat = -1; }
        /// <summary>Where the other hand belongs: a left-handed player holds the left end, the right hand the other one.</summary>
        Vector3 Grip { get { return H.At + lay * (Hand == 1 ? Left : -Left); } }
        Vector3 Tip { get { return Rig != null && Rig.Model.Points.ContainsKey("tip") ? Rig.Point("tip") : H.At + down * Long; } }
        /// <summary>
        /// 0.5.5: held like a real one. The bar runs through the fist, or through both; the chisel comes out where the palm looks: palms down, it stands upright on the floor;
        /// palms forward, or a fist with the thumb up like around a gun, and it points at whoever is in front. It goes with the hand, up to the ceiling if you like.
        /// </summary>
        void Lay(float dt)
        {
            var to = Other.At - H.At; float far = to.magnitude; two = Other.Tracked && Other.Grip > .5f && far > .12f && (two ? far < .85f : Vector3.Distance(Other.At, Grip) < .32f); var bar = H.Up * (Hand == 1 ? -1f : 1f); var want = Palm(H, Hand);
            if (two) { bar = to * (Hand == 1 ? -1f : 1f); want += Palm(Other, 1 - Hand); } bar.Normalize(); want = Vector3.ProjectOnPlane(want, bar); if (want.sqrMagnitude < .02f) want = Vector3.ProjectOnPlane(down, bar); if (want.sqrMagnitude < .0001f) want = Vector3.ProjectOnPlane(Vector3.down, bar);
            down = Vector3.Slerp(down, want.normalized, 1f - Mathf.Exp(-(two ? 26f : 34f) * dt)).normalized; bar = Vector3.ProjectOnPlane(bar, down).normalized; lay = Quaternion.LookRotation(Vector3.Cross(bar, -down), -down); if (Rig != null) Rig.Root.SetPositionAndRotation(Hand == 1 ? H.At : H.At - lay * Left, lay);
        }
        /// <summary>Which way the chisel goes in this hand alone: out of the palm; the more the thumb looks up, the more it goes where the knuckles look.</summary>
        static Vector3 Palm(PitHand h, int hand) { var palm = h.Turn * (hand == 1 ? Vector3.left : Vector3.right); return Vector3.Slerp(palm, h.Forward, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(.4f, .8f, h.Up.y))).normalized; }
        protected override void Seat() { Stick(Rig, Hand, two); }
        protected override void Use(float dt)
        {
            Lay(dt); on = H.Trigger > .35f || two && Other.Trigger > .6f; rev = Mathf.MoveTowards(rev, on ? 1f : 0f, dt * 6f); if (Rig != null) { if (!on && Rig.Action == "run") Rig.Release(.1f); else if (on && Rig.Action == null) Rig.Play("run", 1f, true); Rig.Glow = 1f + .8f * rev; if (on) Rig.Root.position += down * (.018f * Mathf.Sin(Clock * 95f)); } if (!on) { beat = -1; return; }
            int now = Run.Score == null ? (int)(Clock * 4f) : (int)System.Math.Floor(Run.Score.Beat * 2.0); if (now == beat) { if ((int)(Clock * 18f) != (int)((Clock - dt) * 18f)) { PitSelf.Buzz(Hand, .3f, .03f); if (two) PitSelf.Buzz(1 - Hand, .3f, .03f); } return; } bool first = beat < 0; beat = now; if (first) return; Slam(now % 2 == 0);
        }
        void Slam(bool heavy)
        {
            var tip = Tip; var from = H.At; if (Rig != null) Rig.Play("slam", 1.6f); PitSelf.Buzz(Hand, heavy ? 1f : .6f, .06f); if (two) PitSelf.Buzz(1 - Hand, heavy ? 1f : .6f, .06f); int hits = 0; float hard = (heavy ? 74f : 40f) * (two ? 1f : .5f);
            for (int i = 0; i < Run.Foes.Count; i++)
            {
                var f = Run.Foes[i]; if (!f.Targetable || f.Gap(from, tip) > .42f && !(f.Model.Size < 1.5f && PitNav.Flat(f.Pos - tip).magnitude < .75f && Mathf.Abs(f.Pos.y - tip.y) < 1.1f)) continue; Vector3 at; int shape = f.ShapeOnWay(from, tip, .32f, out at); hits++; int n; nails.TryGetValue(f, out n); nails[f] = n + 1; Run.Strike(f, shape, hard, at, down, Me, .6f, PitPain.Bash, heavy ? .9f : .4f); if (Run.Quiet) continue; Run.Fx.Hit(at, heavy ? .9f : .5f, new Color(1f, .82f, .25f)); Run.Fx.Dust(f.Pos, heavy ? 1f : .6f, new Color(.8f, .72f, .85f, .7f));
            }
            if (nails.Count > 24) nails.Clear(); if (Run.Quiet) return; Run.Sound.Play("jackhammer_hit", tip, heavy ? 1f : .7f); if (hits > 0) Run.Sound.Play("shovel_hit", tip, .7f); RaycastHit floor; if (!Physics.Raycast(from, down, out floor, Long + .35f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) return; Run.Fx.Sparks(floor.point, floor.normal, heavy ? 7 : 3, new Color(1f, .85f, .4f), 4f); if (!heavy) return; Run.Fx.Flat(PitBit.Ring, floor.point, .2f, 2.4f, .3f, new Color(1f, .82f, .25f, .8f)); if (two) Run.BlastFoes(floor.point + Vector3.up * .3f, 1.7f, 16f, 2.5f, Me);
        }
        internal override PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back) { back = -way; if (Near(at - way.normalized * .3f, at + way.normalized * .4f, H.At, Grip) > .2f + size && Near(at - way.normalized * .3f, at + way.normalized * .4f, H.At, Tip) > .16f + size) return PitGuard.None; if (Rig != null) Rig.Flash = 1f; Run.Sound.Play("shovel_hit", H.At, .8f); return PitGuard.Block; }
    }
}
#endif
