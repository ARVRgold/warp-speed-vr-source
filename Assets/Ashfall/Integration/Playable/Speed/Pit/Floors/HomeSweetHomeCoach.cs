#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The coach: words for buttons, what hands take hold of (two straps, a red button), and for the test players where to go, what to carry and what to keep away from.</summary>
    internal sealed partial class HomeSweetHome
    {
        // Keys(text) lives in PitWords.cs since 0.5.1, for every floor.

        // ---------------------------------------------------------------- what hands can hold: 4 hit it, 5 hold on to two straps

        int grab; string grabbed; Vector3 grabAt; float grabYaw, mine_, told_, tugged; readonly bool[] holds = new bool[2];
        void Grab(int kind, int yaw, Vector3 at, string prop) { holds[0] = holds[1] = false; if (kind == 0) { grab = 0; return; } grab = kind; grabbed = prop; grabAt = at; grabYaw = yaw; share = mine_ = told_ = 0f; }
        Vector3 Strap(int i) { return Place("hand" + (i + 1)) + Vector3.up * .1f; }
        void Hands_(float dt)
        {
            told_ -= dt; tugged = Mathf.Max(0f, tugged - dt); PitBody who = null; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; if (b is PitPuppet) { if (PitNav.Flat(b.Feet - (grab == 5 ? Place("deck1") : grabAt)).magnitude < (grab == 5 ? 4f : 1.6f)) { mine_ += dt * (.2f + .25f * Skill(b)); who = b; } continue; } var you = b as PitSelf; if (you == null) continue; for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; if (!hand.Tracked) { holds[h] = false; continue; } if (grab == 4) { float far = Vector3.Distance(hand.At, grabAt); if (far < .24f && (hand.At - hand.Was).magnitude > .004f) { mine_ += 1f; who = b; PitSelf.Buzz(h, 1f, .1f); } continue; }
                    bool near = Vector3.Distance(hand.At, Strap(0)) < .34f || Vector3.Distance(hand.At, Strap(1)) < .34f; if (hand.Grip < .5f || !holds[h] && !near) { holds[h] = false; continue; } if (!holds[h]) { holds[h] = true; PitSelf.Buzz(h, .8f, .1f); if (!Run.Quiet) Run.Sound.Play("rein_grab", hand.At, .9f); } mine_ += dt / 1.4f; who = b;
                }
            }
            if (who != null && mine_ > .001f && told_ <= 0f) { told_ = .1f; Request("pull", Mathf.Max(1, Mathf.RoundToInt(mine_ * 1000f)), grabAt, "", who); mine_ = 0f; }
        }
        void DrawGrab(PitFx fx, float beat) { if (grab == 5) { Bar(fx, (Strap(0) + Strap(1)) * .5f + Vector3.up * 1.05f, share); return; } var eye = (Run.Eye - grabAt).normalized; Face(fx, grabAt + eye * .12f, .2f + .04f * beat, PitBit.Ring, gold); Arrows(fx, grabAt + Vector3.up * .3f, gold, .7f); }

        // ---------------------------------------------------------------- test players

        static float Skill(PitBody b) { var p = b as PitPuppet; return p == null || p.Pilot == null ? .6f : p.Pilot.Skill; }
        /// <summary>The real rig of a test does it with its own hands: where they are to be now, and whether they close. false: nothing to hold here.</summary>
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip)
        {
            if (RoomNow < 0) return false; var front = PitNav.Flat(you.Look).normalized; if (front == Vector3.zero) front = Vector3.forward; Vector3 rest = you.Chest + front * .35f;
            for (int k = 1; k <= leads.Count; k++)
            {
                var p = leads[k - 1]; int h = 1 - you.Main; if (p.State == 1 && PitNav.Flat(p.At - you.Feet).magnitude < 1.05f) { float c = Mathf.Repeat(clock, .8f); at[h] = p.At; at[1 - h] = rest; grip[h] = c > .3f ? 1f : 0f; grip[1 - h] = 0f; return true; }
                if (p.State == 2 && p.Carrier == you.Index) { h = p.Hand & 1; bool near = PitNav.Flat(p.Hole - you.Feet).magnitude < Fits + .72f; var to = p.Hole - you.Chest; at[h] = near ? you.Chest + Vector3.ClampMagnitude(to, .95f) : you.Chest + front * .4f; at[1 - h] = rest; grip[h] = 1f; grip[1 - h] = 0f; return near; }
            }
            if (Here == "02") for (int k = 1; k <= 4; k++) { if ((live & 1 << k) == 0 || hot[k] > 0f || rest_(k)) continue; var top = Place("stomp" + k) + Vector3.up * .95f; if (PitNav.Flat(top - you.Feet).magnitude > 1.9f) continue; float c = Mathf.Repeat(clock, .7f); var to = Vector3.MoveTowards(top, new Vector3(you.Feet.x, top.y, you.Feet.z), .5f); for (int h = 0; h < 2; h++) { at[h] = to + Vector3.up * (.45f - .55f * Mathf.Clamp01((c - .25f) / .2f)); grip[h] = 0f; } return true; }
            if (swims && (rode9 -= Time.deltaTime) < 0f && Vector3.Distance(whale, you.Chest) < 3.6f && Alive_ < 4) { bool on = you.Ride == Along9; if (rode9 < -9f) rode9 = 7f; for (int h = 0; h < 2; h++) { at[h] = on && holds9[h] ? whale + whaleQ * hold[h] : you.Chest + Vector3.ClampMagnitude(whale + Vector3.up * .5f + Vector3.right * (h == 0 ? -.3f : .3f) - you.Chest, .9f); grip[h] = on && holds9[h] || Mathf.Repeat(clock, .7f) > .3f ? 1f : 0f; } return true; }
            if (pad.HasValue && !padHit && PitNav.Flat(pad.Value - you.Feet).magnitude < 2.4f) { float c = Mathf.Repeat(clock, .7f); var to = Vector3.MoveTowards(pad.Value + Vector3.up * 1.15f, new Vector3(you.Feet.x, pad.Value.y + 1.15f, you.Feet.z), .5f); for (int h = 0; h < 2; h++) { at[h] = to + Vector3.up * (.4f - .5f * Mathf.Clamp01((c - .25f) / .2f)); grip[h] = 0f; } return true; }
            if (grab == 5) { if (PitNav.Flat(you.Feet - (Strap(0) + Strap(1)) * .5f).magnitude > 1.9f) return false; for (int h = 0; h < 2; h++) { var s = PitNav.Flat(you.Feet - Strap(0)).magnitude < PitNav.Flat(you.Feet - Strap(1)).magnitude ? Strap(0) : Strap(1); at[h] = s; grip[h] = Mathf.Repeat(clock, 2f) > .3f ? 1f : 0f; } return true; }
            if (grab == 4) { if (Here == "11b" && BeatSeconds < 16f) { string[] play = { "string1", "string2", "string3", "string4" }; var bass = Thing("bass11b"); if (bass == null || PitNav.Flat(bass.Root.position - you.Feet).magnitude > 1.5f) return false; for (int h = 0; h < 2; h++) { var s = bass.Point(play[(int)(clock * 1.4f + h * 2) % 4]); at[h] = s - you.Hands[h].Forward * .07f + bass.Root.right * (.12f * Mathf.Sin(clock * 7f + h)); grip[h] = 0f; } return true; } if (Vector3.Distance(you.Chest, grabAt) > 1.8f) return false; for (int h = 0; h < 2; h++) { float c = Mathf.Repeat(clock + h * .55f, 1.1f); at[h] = grabAt + Vector3.up * (.3f * Mathf.Abs(Mathf.Cos(c * 2.86f))); grip[h] = 0f; } return true; }
            return false;
        }
        /// <summary>The hand that carries something stays shut all the way, also while the other one shoots. -1: nothing carried.</summary>
        internal int Carry9(PitSelf you) { foreach (var p in leads) if (p.State == 2 && p.Carrier == you.Index) return p.Hand & 1; return -1; }
        /// <summary>What stands on dry land in 04 is reached by one of the two ramps, not through the edge of the wood.</summary>
        internal Vector3 Land9(Vector3 to, Vector3 feet) { if (Here != "04" || to.y < Run.Water.Top - .1f) return to; bool first = to.x - PitStage.Home.x > -75f; var foot = first ? At0(-77f, 2.2f, 100f) : At0(-87f, 2.2f, 106.8f); bool on = PitNav.Flat(feet - foot).magnitude < 2.5f || feet.y > PitStage.Home.y + 2.2f && Mathf.Abs(first ? feet.z - PitStage.Home.z - 100f : feet.x - PitStage.Home.x + 87f) < 2.2f; return on ? first ? At0(-70.6f, 5.7f, 100f) : At0(-87f, 5.7f, 113f) : foot; }
        float rode9; /// <summary>In the water: what the hands are to reach.</summary>
        internal Vector3? Hold_ { get { return swims ? whale + Vector3.up * .9f : (Vector3?)null; } }
        bool rest_(int k) { return rest[k] > 0f; }
        /// <summary>For the test player: this job comes before the fight.</summary>
        internal bool First_ { get { if (grab > 0) return true; var you = Me; if (you == null) return false; foreach (var p in leads) if (p.State == 2 && p.Carrier == you.Index || p.State == 1 && PitNav.Flat(p.At - you.Feet).magnitude < 1.05f) return true; if (pad.HasValue && !padHit) return true; if (Here == "02") for (int k = 1; k <= 4; k++) if ((live & 1 << k) != 0 && hot[k] <= 0f && !rest_(k) && PitNav.Flat(Place("stomp" + k) - you.Feet).magnitude < 1.9f) return true; return false; } }
        /// <summary>For the test of the real game in 08: where it flies with its own wings, null: it walks and shoots.</summary>
        internal Vector3? Wing9(PitBody b)
        {
            if (Here != "08" || !cymbals || !Winged) return null; if (Bound < 0) { bool sees = false; foreach (var f in Run.Foes) sees |= !f.Dead && !f.Brain.Thing && Vector3.Distance(f.Middle, b.Chest) < (Rung >= 6 ? 26f : 13f) && Run.Floor.Clear(b.Chest, f.Middle); if (sees) return null; if (Rung >= 6) { var last = Next9(b); if (last == null) return null; if (last.Pos.y > b.Feet.y + 4f) return Stairs9(b, last.Pos, 7f); return b.Feet.y > last.Pos.y + 4f ? At0(-87f, 1.5f, 284f) : (Vector3?)null; } }
            if (off9 <= 0f && b is PitSelf) { if ((b.Feet - still9).magnitude > 2f) { still9 = b.Feet; stood9 = 0f; } else if ((stood9 += Time.deltaTime) > 6f) { stood9 = 0f; off9 = 2.6f; offAt = b.Feet + Open9(b) * 9f; } } /* it stands in a gap and burns its jets against the ceiling: a person walks out of there */
            if (off9 > 0f) { off9 -= Time.deltaTime; return offAt; } /* it was pushed off a wall: first up and around, not straight at it again */
            { var you = b as PitSelf; if (you != null && you.Loop.Rig.Supported && (you.Loop.Rig.JetpackFuel <= .72f || Mathf.Repeat(Run.Clock, 1f) < .2f)) return b.Feet; } /* a person lets go of the button until the jets are full again, and presses it anew: a button still held from the flight before starts nothing */
            if (Physics.Raycast(b.Head, Vector3.up, 9f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) && b.Feet.y < PitStage.Home.y + 4f) for (float r = 2f; r < 11f; r += 1.5f) for (int i = 0; i < 12; i++) { var p = b.Feet + Quaternion.Euler(0f, i * 30f, 0f) * Vector3.forward * r; if (Run.Floor.RoomAt(p) == RoomNow && !Physics.Raycast(p + Vector3.up, Vector3.up, 9f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) && Run.Floor.Clear(b.Feet + Vector3.up * .7f, p + Vector3.up * .7f)) return p + (p - b.Feet).normalized; } /* out from under it first */
            if (Bound >= 0) { var door = Place("exit"); if (b.Feet.y > door.y - 1f && PitNav.Flat(b.Feet - door).magnitude < 3.4f) return null; return Stairs9(b, door + Vector3.left * 1.5f, 5.5f); } var to = NextCymbal(); return to.HasValue ? Over9(b, to.Value, 4.8f) : (Vector3?)null; }
        /// <summary>From cymbal to cymbal, always the nearest higher one, and on from there once it stands on it: one filling of the jets does not reach the top.</summary>
        Vector3 Stairs9(PitBody b, Vector3 to, float wide)
        {
            var you = b as PitSelf; if (!stair9.HasValue || you != null && you.Loop.Rig.Supported) { stair9 = null; float least = 1e9f; if (to.y > b.Feet.y + 7f) for (int i = 1; i <= 6; i++) { var c = Mark("cymbal" + i); if (c.y < b.Feet.y + 1.5f || c.y > b.Feet.y + 11f) continue; float d = (c - b.Feet).sqrMagnitude; if (d < least) { least = d; stair9 = c; } } if (!stair9.HasValue) stair9 = to; } return Over9(b, stair9.Value, (stair9.Value - to).sqrMagnitude < .1f ? wide : 4.8f);
        }
        /// <summary>Where there is the most room around somebody.</summary>
        Vector3 Open9(PitBody b) { var best = Vector3.forward; float most = -1f; RaycastHit hit; for (int i = 0; i < 12; i++) { var way = Quaternion.Euler(0f, i * 30f, 0f) * Vector3.forward; var back = Physics.Raycast(b.Chest, -way, out hit, 3f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) ? 3f - hit.distance : 0f; float room = (Physics.Raycast(b.Chest, way, out hit, 9f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) ? hit.distance : 9f) + back; if (room > most) { most = room; best = way; } } return best; }
        Vector3? stair9; Vector3 still9; float stood9;
        /// <summary>First up beside the edge, then over it: nobody flies through a cymbal from below.</summary>
        Vector3 Over9(PitBody b, Vector3 to, float wide) { if (b.Feet.y > to.y - .3f) return to + Vector3.up * .3f; var d = PitNav.Flat(b.Feet - to); if (d.magnitude > wide + 9f) return to + d.normalized * (wide + 1.5f) + Vector3.up * 1.4f; var way = d.magnitude > .6f ? d.normalized : PitNav.Flat(At0(-87f, to.y - PitStage.Home.y, 292f) - to).normalized; return to + way * (wide + 1.2f) + Vector3.up * 1.4f; }

        readonly int[] pilotAt = { -1, -1, -1, -1 };
        Vector3 On9(Vector3 to, float near = 2.5f) { int n = Run.Floor.Nav.NearestHere(Run.OnFloor(to + Vector3.up * .3f), near, false, RoomNow); return n >= 0 ? Run.Floor.Nav.Place(n) : Run.OnFloor(to + Vector3.up * .3f); }
        /// <summary>In front of something on a wall, or beside something on the floor, on the side where the room is.</summary>
        Vector3 Before(Vector3 to, float off) { var d = PitNav.Flat(Run.Floor.Rooms[RoomNow].Middle - to).normalized; return On9(to + d * off); }
        internal override Vector3? PilotGoal(PitBody b)
        {
            if (RoomNow < 0) return null; if (Bound < 0) { if (Errand.HasValue) return Errand; if (grab == 5) return On9(Place("deck1") + new Vector3(1.5f, 0f, .4f)); if (grab == 4) return BeatSeconds < 16f && Thing("bass11b") != null ? On9(Thing("bass11b").Root.position + Vector3.back * .9f, 1.2f) : On9(grabAt + Vector3.back * .6f, 1.2f); if (!(b is PitSelf)) return null; var far9 = Next9(b); return far9 == null ? (Vector3?)null : Run.OnFloor(new Vector3(far9.Pos.x, Mathf.Max(far9.Pos.y, b.Feet.y) + .5f, far9.Pos.z)); }
            if (Here == "04" && b.Feet.y < PitStage.Home.y + 4.4f && Run.Floor.RoomAt(b.Feet) == RoomNow) return At0(-87f, 5.2f, PitNav.Flat(b.Feet - At0(-87f, 0f, 108f)).magnitude > 2.5f && b.Feet.y < PitStage.Home.y + 2.2f ? 106.5f : 112.4f); /* out of the water by the ramp */ Vector3 at, exit; float yaw; if (!Run.Floor.Mark(Bound, "start1", out at, out yaw)) at = Run.Floor.Rooms[Bound].Middle; if (Bound == RoomNow || Run.Floor.RoomAt(b.Feet) == Bound || !Spot("exit", out exit, out yaw)) return at; return PitNav.Flat(b.Feet - exit).magnitude < 1.9f && Mathf.Abs(b.Feet.y - exit.y) < 1.5f || pilotAt[b.Index & 3] == Bound ? Through(b, at) : exit;
        }
        /// <summary>Out: to the middle of the door, a good step past it, and only then on to the place in the next room.</summary>
        Vector3 Through(PitBody b, Vector3 at)
        {
            pilotAt[b.Index & 3] = Bound; var d = Run.Floor.DoorBetween(RoomNow, Bound); if (d == null) return at; Vector3 exit; float yaw; Spot("exit", out exit, out yaw); var way = Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.forward; if (Vector3.Dot(way, PitNav.Flat(d.At - exit)) < 0f) way = -way; var mid = d.At + Vector3.up * .4f; float past = Vector3.Dot(b.Feet - d.At, way), aside = PitNav.Flat(b.Feet - d.At - way * past).magnitude;
            if (past < -.9f && aside > .5f) return mid - way * 1.2f; return past < 1.4f ? mid + way * 2.4f : at;
        }
        bool Crowded(PitBody b, float near) { foreach (var f in Run.Foes) if (f.Targetable && !f.Brain.Thing && PitNav.Flat(f.Pos - b.Feet).magnitude < near && Mathf.Abs(f.Pos.y - b.Feet.y) < 3f) return true; return false; }
        internal override Vector3? PilotMust(PitBody b)
        {
            if (RoomNow < 0 || Bound >= 0) return null; if (steed != null) return null; foreach (var f in Run.Foes) { var s = f.Dead ? null : f.Brain as SwitchBrain; if (s == null) continue; var to = s.Fan.Aside(b, Skill(b)); if (to.HasValue) return On9(to.Value); }
            foreach (var f in Run.Foes) { var v = f.Dead ? null : f.Brain as VacuumTube; if (v == null || v.Tamed) continue; string act = f.Rig.Action; if (act != "tellcharge" && act != "charge" || Skill(b) < .3f && f.Rig.ActionTime < .5f) continue; var d = PitNav.Flat(b.Feet - f.Pos); var side = Vector3.Cross(Vector3.up, f.Front); float off = Vector3.Dot(d, side); if (Vector3.Dot(d, f.Front) < -2f || Mathf.Abs(off) > VacuumTube.Wide + 1.2f) continue; float to = off >= 0f ? 1f : -1f; var want = b.Feet + side * (to * 5f); if (PitNav.Flat(want - v.Home).magnitude > 20f) want = b.Feet - side * (to * 6f); return On9(want, 3f); }
            for (int k = 1; k <= leads.Count; k++) { var p = leads[k - 1]; if (p.State != 1 && !(p.State == 2 && p.Carrier == b.Index)) continue; if (p.State == 1 && Crowded(b, 6f) && Alive_ > (him != null && !him.Dead ? 2 : 1)) return null; if (p.State == 1 && Other(b, p.At)) continue; return p.State == 1 ? Before(p.At, .55f) : leadKind == 2 ? On9(p.Hole + Quaternion.Euler(0f, p.HoleYaw, 0f) * Vector3.forward * .9f) : On9(p.Hole + Vector3.back * (leadKind == 1 ? .7f : 1.1f)); }
            if (Here == "04" && b is PitSelf && Alive_ > 0 && b.Feet.y > Run.Water.Top - .9f) { bool sees = false; foreach (var f in Run.Foes) sees |= !f.Dead && !f.Brain.Thing && Run.Floor.Clear(b.Head, f.Middle); if (!sees) return On9(b.Feet.x - PitStage.Home.x > -75f ? At0(-74.6f, 3.4f, 100f) : At0(-87f, 3.4f, 109f), 1f); } /* nobody comes out of the water: down the ramp */
            if (swims && b is PitSelf && rode9 < 0f && Alive_ < 3 && b.Feet.y < Run.Water.Top - .5f) return whale + Vector3.up * .9f;
            if (pad.HasValue && !padHit) return On9(pad.Value + PitNav.Flat(b.Feet - pad.Value).normalized * 1.5f);
            if (Here == "02" && (Count(live) == 1 || Alive_ > 2)) { int best = 0; float least = 60f; for (int k = 1; k <= 4; k++) if ((live & 1 << k) != 0 && hot[k] <= 0f && rest[k] <= 0f) { float d = PitNav.Flat(Place("stomp" + k) - b.Feet).magnitude; if (d < least) { least = d; best = k; } } if (best > 0 && (Count(live) == 1 || least < 14f) && !Crowded(b, 3.5f)) return Before(Place("stomp" + best), 1.75f); }
            if (Here == "05" && ready != 0 && !Crowded(b, 2.2f)) { int best = 0; float least = 30f; for (int k = 1; k <= 6; k++) if ((ready & 1 << k) != 0) { float z = Place("trophy" + k).z; int n = 0; foreach (var f in Run.Foes) if (f.Targetable && !f.Brain.Thing && Mathf.Abs(f.Pos.z - z) < 6f) n++; if (n < 2) continue; float d = PitNav.Flat(Place("trigger" + k) - b.Feet).magnitude - n * 2f; if (d < least) { least = d; best = k; } } if (best > 0) return Place("trigger" + best); }
            if (him != null && !him.Dead && (Here == "10" || Here == "11") && !leadBusy(b) && !Errand.HasValue) { var foot = Place("boss2"); var d = PitNav.Flat(b.Feet - foot); bool small9_ = Here == "10" && him.Kind == "offswitch"; float want = small9_ ? 17f : 30f; if (-d.z < want - 4f || !small9_ && -d.z > 33.5f || Mathf.Abs(d.x) > (small9_ ? 18f : 14f)) { /* in front of it, never along the wall */ float side = Mathf.Clamp(d.x + (b.Index % 2 == 0 ? 3f : -3f), -11f, 11f); /* a test player sees 40 m */ return On9(foot + new Vector3(side, 0f, -want), 4f); } } if (grab == 5) return On9((PitNav.Flat(b.Feet - Strap(0)).magnitude < PitNav.Flat(b.Feet - Strap(1)).magnitude ? Strap(0) : Strap(1)) + new Vector3(.45f, 0f, .35f), 1.5f); return null;
        }
        bool leadBusy(PitBody b) { foreach (var p in leads) if (p.State == 2 && p.Carrier == b.Index) return true; return false; }
        static int Count(int bits) { int n = 0; for (; bits != 0; bits &= bits - 1) n++; return n; }
        /// <summary>A friend is nearer to it.</summary>
        bool Other(PitBody b, Vector3 at) { foreach (var o in Run.Bodies) if (o != b && o.Standing && PitNav.Flat(o.Feet - at).magnitude < PitNav.Flat(b.Feet - at).magnitude - .3f) return true; return false; }
        PitFoe Next9(PitBody b) { PitFoe best = null; float least = 1e9f; foreach (var f in Run.Foes) { if (f.Dead || f.Brain.Thing) continue; float d = (f.Pos - b.Feet).sqrMagnitude; if (d < least) { least = d; best = f; } } return best; }
        /// <summary>For the test of the real game: what on this one a person shoots at.</summary>
        internal bool Sees9(PitFoe f, Vector3 eye, out Vector3 at)
        {
            at = f.Middle; if (f.Brain is SwitchBrain) return f.Rig.TryPoint(f.Rig.Action == "shield" ? "ring" : "face", out at); var tube = f.Brain as VacuumTube; if (tube == null) return false; string act = f.Rig.Action; if (act != "tellbolt" && act != "bolt" && act != "over") return false; float least = 1e9f; for (int i = 1; i <= 5; i++) { Vector3 p; if ((tube.Bits & 1 << i) != 0 || !f.Rig.TryPoint("valve" + i, out p)) continue; float d = (p - eye).sqrMagnitude; if (d < least) { least = d; at = p; } } return least < 1e9f;
        }
        internal override Vector3? PilotLook(PitBody b) { return gazeFor > 0f ? gazeAt : (Vector3?)null; }
    }
}
#endif
