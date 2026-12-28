#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The coach: words for buttons, what two hands take hold of on this floor, and for the test players where to go and what to do there.</summary>
    internal sealed partial class DeadOnTour
    {
        // Keys(text) lives in PitWords.cs since 0.5.1, for every floor.

        // ---------------------------------------------------------------- what hands can hold: 1 pull once, 3 pull hand over hand, on and on

        int grab, tugs; string grabbed; Vector3 grabAt; float grabYaw, mine, told, tugged; readonly bool[] holds = new bool[2]; readonly Vector3[] held = new Vector3[2]; /// <summary>How long a rope there is to pull in (kind 3), meters.</summary>
        float rope = 1.7f;
        void Grab(int kind, int yaw, Vector3 at, string prop) { holds[0] = holds[1] = false; if (kind == 0) { grab = 0; return; } grab = kind; grabbed = prop; grabAt = at; grabYaw = yaw; share = mine = told = 0f; tugs = 0; }
        Vector3 Out_ { get { return Quaternion.Euler(0f, grabYaw, 0f) * Vector3.forward; } }
        /// <summary>What this hand takes hold of for somebody who stands there. His tail has two pairs of grips: whoever stands beside it uses the two on that side, one hand behind the other.</summary>
        Vector3 Handle(int hand, Vector3 by) { Prop p; props.TryGetValue(grabbed, out p); var rig = p == null ? null : p.Rig; if (grab == 3 && rig != null && rig.Model.Points.ContainsKey("grip2L")) { var side = Quaternion.Euler(0f, grabYaw, 0f) * Vector3.right; bool r = Vector3.Dot(by - grabAt, side) > 0f == Vector3.Dot(rig.Point("gripR") - rig.Point("gripL"), side) > 0f; Vector3 deep = rig.Point(r ? "gripR" : "gripL"), out_ = rig.Point(r ? "grip2R" : "grip2L"); var left = Quaternion.Euler(0f, -90f, 0f) * PitNav.Flat(grabAt - by); return Vector3.Dot(deep - out_, left) > 0f == (hand == 0) ? deep : out_; } string g = grab == 1 ? "grip" : hand == 0 ? "gripL" : "gripR"; return rig != null && rig.Model.Points.ContainsKey(g) ? rig.Point(g) : grabAt + Out_ * .4f + Vector3.up * .2f; }
        void Hands_(float dt)
        {
            told -= dt; tugged = Mathf.Max(0f, tugged - dt); PitBody who = null; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; if (b is PitPuppet) { if (Vector3.Distance(b.Chest, grabAt) < 2.6f) { mine += dt * (.1f + .1f * Skill(b)) * (grab == 1 ? 3f : 1f); who = b; } continue; } var you = b as PitSelf; if (you == null) continue; for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; var at = Handle(h, b.Chest); float far = Vector3.Distance(hand.At, at), near = grab == 3 ? .85f : .5f; if (hand.Grip < .5f || far > near + .85f) { holds[h] = false; continue; } var rel = hand.At - b.Chest; if (!holds[h]) { if (far < near) { holds[h] = true; held[h] = rel; PitSelf.Buzz(h, .5f, .06f); } continue; }
                    float pull = Vector3.Dot(rel - held[h], (b.Chest - at).normalized); if (grab == 3) pull = Mathf.Max(pull, Vector3.Dot(rel - held[h], Out_)); held[h] = rel; if (pull > 0f) mine += pull / (grab == 1 ? .4f : rope); who = b; if (mine > .004f && (int)(Run.Clock * 14f) != (int)((Run.Clock - dt) * 14f)) PitSelf.Buzz(h, .25f, .03f);
                }
            }
            if (who != null && mine > .001f && told <= 0f) { told = .1f; Request("pull", Mathf.Max(1, Mathf.RoundToInt(mine * 1000f)), grabAt, "", who); mine = 0f; }
        }
        void Tug(int by) { tugged = .25f; int n = (int)(share * 10f + .001f); if (n == tugs) return; tugs = n; Pulled?.Invoke(n); if (!Run.Quiet) Run.Sound.Play("worm_pull", grabAt, .9f); } Action<int> Pulled;
        void DrawGrab(PitFx fx, float beat)
        {
            for (int h = 0; h < (grab == 3 ? 2 : 1); h++)
            {
                var at = Handle(h, Run.Eye); var eye = (Run.Eye - at).normalized; Face(fx, at + eye * .15f, .3f + .05f * beat, PitBit.Ring, Fade(gold, holds[0] || holds[1] ? .5f : 1f)); var way = grab == 3 ? Out_ : (Run.Eye + Vector3.down * .3f - at); float far = Mathf.Min(1.1f, way.magnitude * .7f); way.Normalize(); var s = Vector3.Cross(way, Run.Gaze * Vector3.forward); if (s.sqrMagnitude < .05f) s = Run.Gaze * Vector3.right; s = s.normalized * .11f; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f + i / 3f, 1f); var c = at + way * (.1f + far * k) + Vector3.up * .12f; var l = way * .11f; fx.Quad(c - s - l, c - s + l, c + s + l, c + s - l, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); }
            }
            if (share <= 0f) return; var m = Handle(0, Run.Eye) + Vector3.up * .6f; if (grab == 3) m = grabAt + Vector3.up * 1.1f + PitNav.Flat(grabAt - Run.Eye).normalized * 1.2f; var x = PitNav.Flat(Run.Gaze * Vector3.right).normalized; var near = (Run.Eye - m).normalized * .02f; fx.Fill(m - x * .42f - Vector3.up * .06f, m - x * .42f + Vector3.up * .06f, m + x * .42f + Vector3.up * .06f, m + x * .42f - Vector3.up * .06f, new Color(.08f, .05f, .12f, .95f)); fx.Fill(m + near - x * .4f - Vector3.up * .04f, m + near - x * .4f + Vector3.up * .04f, m + near + x * (.8f * share - .4f) + Vector3.up * .04f, m + near + x * (.8f * share - .4f) - Vector3.up * .04f, gold);
        }

        // ---------------------------------------------------------------- test players

        static float Skill(PitBody b) { var p = b as PitPuppet; return p == null || p.Pilot == null ? .6f : p.Pilot.Skill; }
        /// <summary>The real rig of a test does it with its own hands: where they are to be now, and whether they close. false: nothing to hold here.</summary>
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip, float[] trigger)
        {
            if (van != null && van.Job(you, clock, at, grip, trigger)) return true; if (boards != null && boards.Open && boards.Job(you, clock, at, grip)) return true; if (grab == 0 || Vector3.Distance(you.Chest, grabAt) > 2.6f) return false; for (int h = 0; h < 2; h++) { var from = Handle(h, you.Chest); float c = Mathf.Repeat(clock + h * .55f, 1.1f); at[h] = from + (grab == 3 ? Out_ : (you.Chest - from).normalized) * (.5f * Mathf.Clamp01((c - .4f) / .4f)); grip[h] = c > .3f && c < .85f ? 1f : 0f; } return true;
        }
        /// <summary>For the test player: this job comes before the fight.</summary>
        internal bool First_ { get { if (van != null || grab > 0) return true; if (boards == null || !boards.Open) return false; var you = Me; foreach (var f in Run.Foes) if (!f.Dead && (!(f.Brain is Fan w) || w.Window < 0) && you != null && PitNav.Flat(f.Pos - you.Feet).magnitude < 3.5f) return false; return true; } }
        readonly int[] pilotAt = { -1, -1, -1, -1 };
        internal override Vector3? PilotGoal(PitBody b)
        {
            if (RoomNow < 0) return null; if (Bound < 0) { if (Errand.HasValue) return Errand; if (boards != null && boards.Open) return boards.Need(b); return null; } Vector3 at, exit; float yaw; if (!Run.Floor.Mark(Bound, "start1", out at, out yaw)) at = Run.Floor.Rooms[Bound].Middle; if (Bound == RoomNow || Run.Floor.RoomAt(b.Feet) == Bound || !Spot("exit", out exit, out yaw)) return at; return PitNav.Flat(b.Feet - exit).magnitude < 1.9f || pilotAt[b.Index & 3] == Bound ? Through(b, at) : exit;
        }
        /// <summary>Out: to the middle of the door, a good step past it, and only then on to the place in the next room.</summary>
        Vector3 Through(PitBody b, Vector3 at)
        {
            pilotAt[b.Index & 3] = Bound; var d = Run.Floor.DoorBetween(RoomNow, Bound); if (d == null) return at; Vector3 exit; float yaw; Spot("exit", out exit, out yaw); var way = Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.forward; if (Vector3.Dot(way, PitNav.Flat(d.At - exit)) < 0f) way = -way; var mid = d.At + Vector3.up * .4f; float past = Vector3.Dot(b.Feet - d.At, way), aside = PitNav.Flat(b.Feet - d.At - way * past).magnitude;
            if (past < -.9f && aside > .5f) return mid - way * 1.2f; return past < 1.4f ? mid + way * 2.4f : at;
        }
        internal override Vector3? PilotMust(PitBody b)
        {
            if (RoomNow < 0 || Bound >= 0) return null; if (van != null) { bool drives = b.Index == 0; var seat = Place("wheel"); seat.y = b.Feet.y; return drives ? seat + Vector3.back * .5f : (Vector3?)null; } if (grab > 0) return grab == 3 ? grabAt + Quaternion.Euler(0f, grabYaw, 0f) * Vector3.right * (b.Index % 2 == 0 ? 1.15f : -1.15f) : grabAt + Out_ * 1.2f; if (Errand.HasValue && Here == "11" && EarBones.Next == 9) return Errand; if (Errand.HasValue && Here == "04") { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Fan && PitNav.Flat(f.Pos - b.Feet).magnitude < 9f) return null; return Errand; }
            if (boards != null && boards.Open) { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Fan w && w.Window < 0 && PitNav.Flat(f.Pos - b.Feet).magnitude < 3.2f) return null; return boards.Need(b, Skill(b) > .7f ? 3 : 2); } return null;
        }
        internal override Vector3? PilotLook(PitBody b) { return gazeFor > 0f ? gazeAt : (Vector3?)null; }
    }
}
#endif
