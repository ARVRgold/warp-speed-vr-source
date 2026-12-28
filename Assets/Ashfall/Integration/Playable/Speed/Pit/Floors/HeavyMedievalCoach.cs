#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The coach: words for buttons, what hands take hold of on this floor (ladders, the brake, the lance, the string, her nose), and for the test players where to go and what to do there.</summary>
    internal sealed partial class HeavyMedieval
    {
        // Keys(text) lives in PitWords.cs since 0.5.1, for every floor.

        // ---------------------------------------------------------------- what hands can hold: 1 pull once, 2 lay a hand on it and breathe, 3 pull with both, hand over hand

        int grab, tugs; string grabbed; Vector3 grabAt; float grabYaw, mine_, told, tugged, breath; readonly bool[] holds = new bool[2]; readonly Vector3[] held = new Vector3[2]; float rope = 2.6f; /* how long a string there is to pull in, meters */
        void Grab(int kind, int yaw, Vector3 at, string prop) { holds[0] = holds[1] = false; if (kind == 0) { grab = 0; return; } grab = kind; grabbed = prop; grabAt = at; grabYaw = yaw; share = mine_ = told = 0f; tugs = 0; breath = 0f; }
        Vector3 Out_ { get { return Quaternion.Euler(0f, grabYaw, 0f) * Vector3.forward; } }
        Vector3 Handle(int hand)
        {
            if (grabbed == "lance") { var t = RoundTable.It; Vector3 on; return t != null && t.Rig.TryPoint("handle", out on) ? on : grabAt; } Prop p; props.TryGetValue(grabbed ?? "", out p); var rig = p == null ? null : p.Rig; Vector3 at; if (grab == 2) return grabAt; if (grab == 3) return rig != null && rig.TryPoint(hand == 0 ? "gripL" : "gripR", out at) ? at : grabAt + Quaternion.Euler(0f, grabYaw, 0f) * new Vector3(hand == 0 ? .2f : -.2f, 0f, .1f); return rig != null && rig.TryPoint("handle", out at) ? at : grabAt;
        }
        void Hands_(float dt)
        {
            told -= dt; tugged = Mathf.Max(0f, tugged - dt); PitBody who = null; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; if (b is PitPuppet) { if (Vector3.Distance(b.Chest, grab == 1 ? Handle(0) : grabAt) < 3f) { mine_ += dt * (.1f + .1f * Skill(b)) * (grab == 1 ? 3f : 1f); who = b; } continue; } var you = b as PitSelf; if (you == null) continue; if (grab == 2) { for (int h = 0; h < 2; h++) if (you.Hands[h].Tracked && Vector3.Distance(you.Hands[h].At, grabAt) < .5f) { mine_ += dt / 9.5f; who = b; if ((int)(Run.Clock * 3f) != (int)((Run.Clock - dt) * 3f)) PitSelf.Buzz(h, .25f + .3f * breath, .05f); break; } continue; }
                for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; var at = Handle(h); float far = Vector3.Distance(hand.At, at), near = grab == 3 ? .8f : .5f; if (hand.Grip < .5f || far > near + .85f) { holds[h] = false; continue; } var rel = hand.At - b.Chest; if (!holds[h]) { if (far < near) { holds[h] = true; held[h] = rel; PitSelf.Buzz(h, .5f, .06f); if (!Run.Quiet) Run.Sound.Play("rein_grab", hand.At, .7f); } continue; }
                    var move = rel - held[h]; float pull = Vector3.Dot(move, (b.Chest - at).normalized); if (grab == 3) pull = Mathf.Max(pull, Vector3.Dot(move, Out_)); else pull = Mathf.Max(pull, -move.y); held[h] = rel; if (pull > 0f) mine_ += pull / (grab == 1 ? .34f : rope); who = b; if (mine_ > .004f && (int)(Run.Clock * 14f) != (int)((Run.Clock - dt) * 14f)) PitSelf.Buzz(h, .3f, .03f);
                }
            }
            if (who != null && mine_ > .001f && told <= 0f) { told = .1f; Request("pull", Mathf.Max(1, Mathf.RoundToInt(mine_ * 1000f)), grabAt, "", who); mine_ = 0f; }
            Prop pr; if (grab == 1 && grabbed == "brake" && props.TryGetValue("brake", out pr) && pr.Rig != null) pr.Rig.Play("pull", 0f, true, share * .5f, .03f);
        }
        void Tug(int by) { tugged = .25f; int n = (int)(share * 10f + .001f); if (n == tugs) return; tugs = n; Pulled?.Invoke(n); if (!Run.Quiet && grab == 3) Run.Sound.Play("rope_tight", grabAt, .9f); } Action<int> Pulled;
        /// <summary>In and out, as the music does: one breath in 3.3 seconds.</summary>
        void Breathing(float dt) { if (grab != 2) return; breath = .5f - .5f * Mathf.Cos(Mathf.Repeat(Run.Clock - tuneAt, 3.333f) / 3.333f * 2f * Mathf.PI); }
        /// <summary>A mark for a hand is as large as a hand can use, never as large as a face: it shrinks when one is near.</summary>
        float Near(Vector3 at) { return Mathf.Clamp((Run.Eye - at).magnitude / 1.7f, .38f, 1f); }
        void DrawGrab(PitFx fx, float beat)
        {
            if (grab == 2) { float n = Near(grabAt); var eye = (Run.Eye - grabAt).normalized; Face(fx, grabAt + eye * .12f, (.16f + .2f * breath) * n, PitBit.Ring, Fade(gold, .9f)); Face(fx, grabAt + eye * .12f, .12f * n, PitBit.Ring, Fade(Color.white, .7f)); Bar(fx, grabAt + Vector3.up * .55f, share); return; }
            for (int h = 0; h < (grab == 3 ? 2 : 1); h++) { var at = Handle(h); var eye = (Run.Eye - at).normalized; Face(fx, at + eye * .15f, ((grab == 3 ? .2f : .28f) + .05f * beat) * Near(at), PitBit.Ring, Fade(gold, holds[0] || holds[1] ? .5f : 1f)); var way = grab == 3 ? Out_ : Run.Eye + Vector3.down * .5f - at; float far = Mathf.Min(1.1f, way.magnitude * .7f); way.Normalize(); var s = Vector3.Cross(way, Run.Gaze * Vector3.forward); if (s.sqrMagnitude < .05f) s = Run.Gaze * Vector3.right; s = s.normalized * .11f; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f + i / 3f, 1f); var c = at + way * (.1f + far * k) + Vector3.up * .12f; var l = way * .11f; fx.Quad(c - s - l, c - s + l, c + s + l, c + s - l, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            Bar(fx, Handle(0) + Vector3.up * .6f, share); if (!holds[0] && !holds[1]) Aside(fx, Handle(0));
        }
        /// <summary>0.5.3: it is beside or below what you look at: three arrows before your eyes run towards it.</summary>
        void Aside(PitFx fx, Vector3 at)
        {
            Vector3 to = at - Run.Eye, ahead = Run.Gaze * Vector3.forward; if (to.magnitude > 4f || Vector3.Angle(ahead, to) < 36f) return; var way = Vector3.ProjectOnPlane(to, ahead); if (way.sqrMagnitude < .0001f) way = Run.Gaze * Vector3.right; way.Normalize(); Vector3 s = Vector3.Cross(ahead, way) * .045f, l = way * .045f, from = Run.Eye + ahead * .8f;
            for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * 1.1f + i / 3f, 1f); var c = from + way * (.14f + .26f * k); fx.Quad(c - s - l, c - s + l, c + s + l, c + s - l, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); }
        }

        // ---------------------------------------------------------------- ladders: grip, push; or the shield

        readonly int[] onLad = { -1, -1 }; float ladTold; int shoves; float pushed;
        /// <summary>Both hands on it and away from you: twenty-five centimeters and it goes (forty until 0.5.2, which was too hard). One hand needs twice as long, one push of the shield is two thirds of it.</summary>
        internal void PushLadders(float dt)
        {
            if (lads.Count == 0) return; ladTold -= dt; foreach (var b in Run.Bodies) if (b is PitPuppet && b.Owned && b.Standing) for (int i = 0; i < lads.Count; i++) if (lads[i].State == 2 && PitNav.Flat(b.Feet - lads[i].Stone).magnitude < 2.2f) { if (ladTold <= 0f) Request("f8push", Mathf.RoundToInt(100f * (.7f + .8f * Skill(b))), new Vector3(i, 0f, 0f), "", b); break; }
            var you = Me; if (you == null || !you.Standing) { if (ladTold <= 0f) ladTold = .15f; return; } int at = -1; for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; if (!hand.Tracked || hand.Grip < .5f) { onLad[h] = -1; continue; } var rel = hand.At - you.Chest; if (onLad[h] < 0) { for (int i = 0; i < lads.Count; i++) if (lads[i].State == 2 && Mathf.Min(Vector3.Distance(hand.At, Rung(lads[i], 0)), Vector3.Distance(hand.At, Rung(lads[i], 1))) < .7f) { onLad[h] = i; held[h] = rel; PitSelf.Buzz(h, .6f, .06f); Run.Sound.Play("rein_grab", hand.At, .7f); break; } continue; }
                var l = lads[onLad[h]]; if (l.State != 2 || Vector3.Distance(hand.At, Rung(l, h)) > 1.6f) { onLad[h] = -1; continue; } float go = Vector3.Dot(rel - held[h], l.Way); held[h] = rel; if (go > 0f) { pushed += go / .5f; PitSelf.Buzz(h, .35f, .03f); } at = onLad[h];
            }
            var arm = you.Tools.Arm as Tools.Shield; if (arm != null) { if (arm.Pushes > shoves) for (int i = 0; i < lads.Count; i++) if (lads[i].State == 2 && PitNav.Flat(you.Feet - lads[i].At).magnitude < 2.6f && Vector3.Dot(arm.Way, lads[i].Way) > .3f) { pushed += .7f; at = i; } shoves = arm.Pushes; }
            if (at >= 0 && pushed > .01f && (ladTold <= 0f || pushed > .3f)) { ladTold = .1f; Request("f8push", Mathf.RoundToInt(pushed * 1000f), new Vector3(at, 0f, 0f), "", you); pushed = 0f; }
        }

        // ---------------------------------------------------------------- test players

        static float Skill(PitBody b) { var p = b as PitPuppet; return p == null || p.Pilot == null ? .6f : p.Pilot.Skill; }
        /// <summary>The ladder this one goes to: the nearest that stands (every second player takes another one).</summary>
        Lad Falls(PitBody b) { Lad best = null; float least = 999f; for (int i = 0; i < lads.Count; i++) { var l = lads[i]; if (l.State != 1 && l.State != 2) continue; float d = PitNav.Flat(b.Feet - l.Stone).magnitude + (i % Mathf.Max(1, Run.Players) == b.Index ? 0f : 9f) - Mathf.Min(6f, l.Age); if (d < least) { least = d; best = l; } } return best; }
        /// <summary>The real rig of a test does it with its own hands: where they are to be now, and whether they close. false: nothing to hold here.</summary>
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip)
        {
            foreach (var line in Run.Archery.Lines) { if (Run.Archery.Slides) { var up = you.Head + Vector3.up * .4f; at[0] = up; at[1] = up + Vector3.right * .1f; grip[0] = grip[1] = 1f; return true; } if (PitNav.Flat(line.A - you.Feet).magnitude < 1.6f && line.Age > .4f) { at[0] = line.A + line.Way * .4f; at[1] = at[0] + line.Way * .15f; grip[0] = grip[1] = Mathf.Repeat(clock, .8f) < .5f ? 1f : 0f; return true; } }
            foreach (var l in lads) if (l.State == 2 && PitNav.Flat(l.Stone - you.Feet).magnitude < 1.5f) { float c = Mathf.Repeat(clock, 1.1f), k = Mathf.Clamp01((c - .35f) / .45f); for (int h = 0; h < 2; h++) { at[h] = Rung(l, h) - l.Way * .1f + l.Way * (.45f * k); grip[h] = c > .22f && c < .9f ? 1f : 0f; } return true; }
            if (grab == 0) return false; if (grab == 2) { if (Vector3.Distance(you.Chest, grabAt) > 1.6f) return false; at[0] = at[1] = grabAt; at[0] += Vector3.left * .1f; grip[0] = grip[1] = 0f; return true; } if (Vector3.Distance(you.Chest, Handle(0)) > 2.4f) return false; for (int h = 0; h < 2; h++) { var from = Handle(h); float c = Mathf.Repeat(clock + (grab == 3 ? 0f : h * .55f), 1.1f); at[h] = from + (grab == 3 ? Out_ : (you.Chest - from).normalized) * (.5f * Mathf.Clamp01((c - .4f) / .4f)); grip[h] = c > .3f && c < .85f ? 1f : 0f; } return true;
        }
        /// <summary>For the test player: this job comes before the fight.</summary>
        internal bool First_ { get { if (grab > 0 || Run.Archery.Lines.Count > 0) return true; var you = Me; if (you == null) return false; foreach (var f in Run.Foes) if (f.Targetable && !f.Brain.Thing && PitNav.Flat(f.Pos - you.Feet).magnitude < 3f && Mathf.Abs(f.Pos.y - you.Feet.y) < 2f) return false; return Falls(you) != null; } }
        internal override bool First(PitItem i) { return i.What == "bow" || i.What == "shield" || i.What == "axeofaxes"; }
        readonly int[] pilotAt = { -1, -1, -1, -1 };
        internal override Vector3? PilotGoal(PitBody b)
        {
            if (RoomNow < 0) return null; if (Bound < 0) return Errand; Vector3 at, exit; float yaw; if (!Run.Floor.Mark(Bound, "start1", out at, out yaw)) at = Run.Floor.Rooms[Bound].Middle; if (Bound == RoomNow || Run.Floor.RoomAt(b.Feet) == Bound || !Spot("exit", out exit, out yaw)) return at; return PitNav.Flat(b.Feet - exit).magnitude < 1.9f || pilotAt[b.Index & 3] == Bound ? Through(b, at) : exit;
        }
        /// <summary>Out: to the middle of the door, a good step past it, and only then on to the place in the next room.</summary>
        Vector3 Through(PitBody b, Vector3 at)
        {
            pilotAt[b.Index & 3] = Bound; var d = Run.Floor.DoorBetween(RoomNow, Bound); if (d == null) return at; Vector3 exit; float yaw; Spot("exit", out exit, out yaw); var way = Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.forward; if (Vector3.Dot(way, PitNav.Flat(d.At - exit)) < 0f) way = -way; var mid = d.At + Vector3.up * .4f; float past = Vector3.Dot(b.Feet - d.At, way), aside = PitNav.Flat(b.Feet - d.At - way * past).magnitude;
            if (past < -.9f && aside > .5f) return mid - way * 1.2f; return past < 1.4f ? mid + way * 2.4f : at;
        }
        internal override Vector3? PilotMust(PitBody b)
        {
            if (RoomNow < 0 || Bound >= 0) return null; if (cart != null) return SeatOf(b); if (dragon != null) return b.Feet; if (Here == "11" && grab == 0 && Errand.HasValue) return Errand; { var hide = Cover(b); if (hide != null) return hide; } if (Run.Archery.Lines.Count > 0) return Run.OnFloor(Run.Archery.Lines[0].A); if (carpet) { float left; bool still = Hush(out left); return still || left < .35f + .3f * (1f - Skill(b)) ? b.Feet : (Vector3?)null; }
            if (grab == 1 && grabbed == "lance") { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Knight k && !k.Seated && PitNav.Flat(f.Pos - b.Feet).magnitude < 4f) return null; var h = Handle(0); return Run.OnFloor(h + PitNav.Flat(b.Feet - h).normalized * .6f); }
            if (grab == 2) return Run.OnFloor(grabAt + PitNav.Flat(Place("stage") - grabAt).normalized * .75f); if (grab == 3) return Run.OnFloor(grabAt + Out_ * .55f); var l = Falls(b); if (l != null) { foreach (var f in Run.Foes) if (f.Targetable && !f.Brain.Thing && PitNav.Flat(f.Pos - b.Feet).magnitude < 3.2f && Mathf.Abs(f.Pos.y - b.Feet.y) < 2f) return null; return l.Stone; } return null;
        }
        readonly Vector3?[] cover = new Vector3?[4]; readonly bool[] hid = new bool[4];
        /// <summary>What ROADIE says: he breathes in, get behind a rock. The nearest place his mouth does not see; not everybody thinks of it every time.</summary>
        Vector3? Cover(PitBody b)
        {
            int k = b.Index & 3; var him = Him; if (him == null || !him.Burns) { hid[k] = false; cover[k] = null; return null; } if (hid[k]) return cover[k]; hid[k] = true; cover[k] = null; if (Mathf.Repeat(Run.Clock * 7.31f + k * .37f, 1f) > .35f + .6f * Skill(b)) return null; var maw = him.Maw;
            for (float r = 0f; r < 7.6f && cover[k] == null; r += 1.5f) for (int i = 0; i < 12; i++) { int n = Run.Floor.Nav.Nearest(b.Feet + Quaternion.Euler(0f, i * 30f, 0f) * Vector3.forward * r, .8f); if (n < 0) continue; var at = Run.Floor.Nav.Place(n); if (Mathf.Abs(at.y - b.Feet.y) > 1.2f || Run.Floor.Clear(maw, at + Vector3.up * 1.2f) || Run.Floor.Clear(maw, at + Vector3.up * .8f)) continue; cover[k] = at; break; } return cover[k];
        }
        internal override Vector3? PilotLook(PitBody b) { return gazeFor > 0f ? gazeAt : (Vector3?)null; }
    }
}
#endif
