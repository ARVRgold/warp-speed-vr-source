#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The coach: words for buttons, what hands take hold of on this floor (the brake, the wheel, the lid, a finger, a red button), and for the test players where to go, what to hook on to and what to keep away from.</summary>
    internal sealed partial class BlockParty
    {
        // Keys(text) lives in PitWords.cs since 0.5.1, for every floor.

        // ---------------------------------------------------------------- what hands can hold: 1 pull once, 2 turn it, 3 touch it, 4 hit it

        int grab; string grabbed; Vector3 grabAt; float grabYaw, mine_, told_, tugged, spun; readonly bool[] holds = new bool[2]; readonly Vector3[] held = new Vector3[2]; readonly float[] swept = new float[2];
        void Grab(int kind, int yaw, Vector3 at, string prop) { holds[0] = holds[1] = false; swept[0] = swept[1] = 0f; if (kind == 0) { grab = 0; return; } grab = kind; grabbed = prop; grabAt = at; grabYaw = yaw; share = mine_ = told_ = spun = 0f; }
        Vector3 Out_ { get { return Quaternion.Euler(0f, grabYaw, 0f) * Vector3.forward; } }
        Vector3 Handle(int hand)
        {
            Vector3 at; if (grabbed == "lid") { var jam = Jam_; return jam != null && jam.Me.Rig.TryPoint("lid", out at) ? at : grabAt; } if (grabbed == "finger") return Finger; Prop p; props.TryGetValue(grabbed ?? "", out p); var rig = p == null ? null : p.Rig; return rig != null && rig.TryPoint("handle", out at) ? at : grabAt;
        }
        /// <summary>How far from the middle a hand may hold on.</summary>
        float Near_9 { get { return grabbed == "lid" ? 1.55f : grab == 2 ? .6f : grab == 3 ? 1.15f : .5f; } }
        void Hands_(float dt)
        {
            told_ -= dt; tugged = Mathf.Max(0f, tugged - dt); PitBody who = null; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; var at = Handle(0); if (b is PitPuppet) { if (Vector3.Distance(b.Chest, at) < 3.2f) { mine_ += dt * (.12f + .12f * Skill(b)) * (grab == 2 ? 1f : 3f); who = b; } continue; } var you = b as PitSelf; if (you == null) continue; for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; if (!hand.Tracked) { holds[h] = false; continue; } float far = Vector3.Distance(hand.At, at); if (grab == 3) { if (far < Near_9) { mine_ += dt / 1.1f; who = b; if ((int)(Run.Clock * 8f) != (int)((Run.Clock - dt) * 8f)) PitSelf.Buzz(h, .5f, .05f); } continue; } if (grab == 4) { if (far < .28f && holds[h] || far < .28f && (hand.At - hand.Was).magnitude > .004f) { mine_ += 1f; who = b; PitSelf.Buzz(h, 1f, .1f); } holds[h] = far < .5f; continue; }
                    if (hand.Grip < .5f || far > Near_9 + .8f) { holds[h] = false; continue; } var rel = grab == 2 ? hand.At - at : hand.At - b.Chest; if (!holds[h]) { if (far < Near_9) { holds[h] = true; held[h] = rel; PitSelf.Buzz(h, .5f, .06f); if (!Run.Quiet) Run.Sound.Play("rein_grab", hand.At, .7f); } continue; }
                    if (grab == 2) { var axis = Out_; Vector3 a = Vector3.ProjectOnPlane(held[h], axis), c = Vector3.ProjectOnPlane(rel, axis); held[h] = rel; if (a.magnitude < .08f || c.magnitude < .08f) continue; float turn = Vector3.SignedAngle(a, c, axis); if (Mathf.Abs(turn) > 70f) continue; mine_ += Mathf.Abs(turn) / 330f; spun += turn; }
                    else { var move = rel - held[h]; held[h] = rel; float pull = Mathf.Max(Vector3.Dot(move, (b.Chest - at).normalized), -move.y); if (pull > 0f) mine_ += pull / .34f; }
                    who = b; if (mine_ > .004f && (int)(Run.Clock * 14f) != (int)((Run.Clock - dt) * 14f)) PitSelf.Buzz(h, .3f, .03f);
                }
            }
            if (who != null && mine_ > .001f && told_ <= 0f) { told_ = .1f; Request("pull", Mathf.Max(1, Mathf.RoundToInt(mine_ * 1000f)), grabAt, "", who); mine_ = 0f; }
            Prop pr; if (grab == 1 && grabbed == "brake" && props.TryGetValue("brake", out pr) && pr.Rig != null) pr.Rig.Play("pull", 0f, true, share * .5f, .03f);
        }
        void DrawGrab(PitFx fx, float beat)
        {
            var at = Handle(0); var eye = (Run.Eye - at).normalized; bool any = holds[0] || holds[1]; if (grab == 2)
            {
                // Round it goes, counterclockwise as one sees it from the front.
                float wide = grabbed == "lid" ? 1.25f : .42f; var axis = Out_; Vector3 x = Vector3.Cross(Vector3.up, axis).normalized, y = Vector3.Cross(axis, x).normalized; for (int i = 0; i < 6; i++) { float a = i * Mathf.PI / 3f + Run.Clock * 1.6f; var c = at + axis * .16f + (x * Mathf.Cos(a) + y * Mathf.Sin(a)) * wide; var way = (y * Mathf.Cos(a) - x * Mathf.Sin(a)) * (wide * .2f); var s = (x * Mathf.Cos(a) + y * Mathf.Sin(a)) * (wide * .16f); fx.Quad(c - s - way, c - s + way, c + s + way, c + s - way, PitBit.Chevron, Fade(gold, any ? .6f : 1f)); }
                Bar(fx, at + axis * .3f + Vector3.up * (wide + .35f), share); return;
            }
            Face(fx, at + eye * .15f, (grab == 3 ? .5f : .28f) + .05f * beat, PitBit.Ring, Fade(gold, any ? .5f : 1f)); if (grab == 1) { var way = Run.Eye + Vector3.down * .5f - at; float far = Mathf.Min(1.1f, way.magnitude * .7f); way.Normalize(); var s = Vector3.Cross(way, Run.Gaze * Vector3.forward); if (s.sqrMagnitude < .05f) s = Run.Gaze * Vector3.right; s = s.normalized * .11f; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f + i / 3f, 1f); var c = at + way * (.1f + far * k) + Vector3.up * .12f; var l = way * .11f; fx.Quad(c - s - l, c - s + l, c + s + l, c + s - l, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } } else Arrows(fx, at + Vector3.up * .5f, gold); Bar(fx, at + Vector3.up * .6f, share);
        }

        // ---------------------------------------------------------------- test players

        static float Skill(PitBody b) { var p = b as PitPuppet; return p == null || p.Pilot == null ? .6f : p.Pilot.Skill; }
        /// <summary>The real rig of a test does it with its own hands: where they are to be now, and whether they close. false: nothing to hold here.</summary>
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip)
        {
            if (RoomNow < 0) return false; if (drums) { var tank = Tank(you.Index) + Vector3.up * Head_; for (int h = 0; h < 2; h++) { float c = Mathf.Repeat(clock * 1.87f + h * .5f, 1f); at[h] = tank + Zone(h * 2) + new Vector3(0f, .30f - .34f * Mathf.Sin(Mathf.Clamp01(c * 2f) * Mathf.PI), -.34f); grip[h] = 1f; } return true; }
            if (riding == 8 && train != null) foreach (var p in pianos) if (!p.Done && p.Age > .5f && Mathf.Abs(p.X - train.Side - you.Feet.x) < 2.2f && Mathf.Abs(train.SideGoal) < 5f) { int s = PitNav.Flat(RopeAt(-1) - you.Feet).magnitude < PitNav.Flat(RopeAt(1) - you.Feet).magnitude ? -1 : 1; var r = RopeAt(s); if (PitNav.Flat(r - you.Feet).magnitude > 1.2f) break; float c = Mathf.Repeat(clock, 1f); at[0] = at[1] = r + Vector3.up * (.15f - .4f * Mathf.Clamp01((c - .4f) / .3f)); grip[0] = grip[1] = c > .25f && c < .85f ? 1f : 0f; return true; }
            for (int k = 1; k <= plugs.Count; k++) { var p = plugs[k - 1]; if (p.State == 1 && PitNav.Flat(p.At - you.Feet).magnitude < 1f) { float c = Mathf.Repeat(clock, .8f); int h = 1 - you.Main; at[0] = at[1] = p.At; at[1 - h] = you.Chest + you.Look * .3f; grip[h] = c > .3f ? 1f : 0f; grip[1 - h] = 0f; return true; } if (p.State == 2 && p.Carrier == you.Index) { int h = p.Hand & 1; var hole = Hole(k); bool near = PitNav.Flat(hole - you.Feet).magnitude < 1.3f; at[h] = near ? hole : you.Chest + PitNav.Flat(you.Look).normalized * .4f; at[1 - h] = you.Chest + PitNav.Flat(you.Look).normalized * .35f; grip[h] = 1f; grip[1 - h] = 0f; return near; } }
            if (grab == 0 || Vector3.Distance(you.Chest, Handle(0)) > (grabbed == "lid" ? 2.8f : 2.2f)) return false; var on = Handle(0); if (grab == 2) { var axis = Out_; Vector3 x = Vector3.Cross(Vector3.up, axis).normalized, y = Vector3.Cross(axis, x).normalized; float w = grabbed == "lid" ? .7f : .3f; for (int h = 0; h < 2; h++) { float c = Mathf.Repeat(clock + h * .5f, 1f), a = (h == 0 ? 0f : Mathf.PI) + 1.6f * Mathf.Clamp01((c - .2f) / .6f); at[h] = on + (x * Mathf.Cos(a) + y * Mathf.Sin(a)) * w; grip[h] = c > .16f && c < .84f ? 1f : 0f; } return true; }
            for (int h = 0; h < 2; h++) { float c = Mathf.Repeat(clock + h * .55f, 1.1f); at[h] = on + (grab == 1 ? (you.Chest - on).normalized * (.5f * Mathf.Clamp01((c - .4f) / .4f)) : grab == 4 ? Vector3.up * (.35f * Mathf.Abs(Mathf.Cos(c * 2.86f))) : Vector3.right * (h == 0 ? -.1f : .1f)); grip[h] = grab == 1 && c > .3f && c < .85f ? 1f : 0f; } return true;
        }
        /// <summary>For the test player: this job comes before the fight.</summary>
        internal bool First_ { get { if (drums) return true; if (grab > 0) return true; var you = Me; if (you == null) return false; if (riding == 8 && pianos.Count > 0) return true; foreach (var p in plugs) if (p.State == 2 && p.Carrier == you.Index || p.State == 1 && PitNav.Flat(p.At - you.Feet).magnitude < 1f) return true; return false; } }
        internal override bool First(PitItem i) { return i.What == "jackhammer"; }
        readonly int[] pilotAt = { -1, -1, -1, -1 };
        internal override Vector3? PilotGoal(PitBody b)
        {
            if (RoomNow < 0) return null; if (Bound < 0) { var way9 = Want9(b); if (way9 != null || !(b is PitSelf)) return way9; var far9 = Next9(b); return far9 == null ? (Vector3?)null : Run.OnFloor(new Vector3(far9.Pos.x, Mathf.Max(far9.Pos.y, b.Feet.y) + .5f, far9.Pos.z)); } Vector3 at, exit; float yaw; if (Here == "02" && Bound != RoomNow && Run.Floor.RoomAt(b.Feet) == RoomNow && b.Feet.y < Place("exit").y - 2f) { int on = Step2(b); if (on == 0) return Run.OnFloor(new Vector3(Place("hook1").x - .8f, b.Feet.y + 1f, Place("hook1").z - 6f)); return Place("land" + on); } if (!Run.Floor.Mark(Bound, "start1", out at, out yaw)) at = Run.Floor.Rooms[Bound].Middle; if (Bound == RoomNow || Run.Floor.RoomAt(b.Feet) == Bound || !Spot("exit", out exit, out yaw)) return at; return PitNav.Flat(b.Feet - exit).magnitude < 1.9f && Mathf.Abs(b.Feet.y - exit.y) < 1.5f || pilotAt[b.Index & 3] == Bound ? Through(b, at) : exit;
        }
        /// <summary>Out: to the middle of the door, a good step past it, and only then on to the place in the next room.</summary>
        Vector3 Through(PitBody b, Vector3 at)
        {
            pilotAt[b.Index & 3] = Bound; var d = Run.Floor.DoorBetween(RoomNow, Bound); if (d == null) return at; Vector3 exit; float yaw; Spot("exit", out exit, out yaw); var way = Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.forward; if (Vector3.Dot(way, PitNav.Flat(d.At - exit)) < 0f) way = -way; var mid = d.At + Vector3.up * .4f; float past = Vector3.Dot(b.Feet - d.At, way), aside = PitNav.Flat(b.Feet - d.At - way * past).magnitude;
            if (past < -.9f && aside > .5f) return mid - way * 1.2f; return past < 1.4f ? mid + way * 2.4f : at;
        }
        internal override Vector3? PilotMust(PitBody b)
        {
            if (Here == "02" && Bound != RoomNow) { var up9 = Bound >= 0 ? null : Apart(b); int on9 = Step2(b); if (up9 != null && on9 == 0) return Run.OnFloor(new Vector3(Place("hook1").x - .8f, b.Feet.y + 1f, Place("hook1").z - 6f)); if (on9 == 3 && (up9 != null || Bound >= 0)) return Place("land3") + new Vector3(0f, 0f, -1.1f); } if (RoomNow < 0 || Bound >= 0) return null; if (Giant != null && !Giant.Has(b) && PitNav.Flat(b.Feet - Place("roof5")).magnitude > 7f) return Leg9(b); if (drums) return b.Feet; foreach (var c in convoys) { Vector3 away; if (c.Age < .4f + .8f * (1f - Skill(b)) || c.First > c.Jar) continue; float gap = c.Aside(b.Feet, out away); if (gap < 2.6f && b.Feet.y < Place("jar").y + 1.2f) { var to = b.Feet + away * 4f; int n = Run.Floor.Nav.NearestHere(to, 3f, false, RoomNow); return n >= 0 ? Run.Floor.Nav.Place(n) : to; } }
            foreach (var p in pianos) if (!p.Done && train != null && p.Age > .9f + (1f - Skill(b))) { float d = p.X - train.Side - b.Feet.x; if (Mathf.Abs(d) < 2f) { var deck = Place("deck"); float to = b.Feet.x - (d >= 0f ? 1f : -1f) * 2.6f; if (Mathf.Abs(to - deck.x) > 4.4f) to = b.Feet.x + (d >= 0f ? 1f : -1f) * 4.6f; return new Vector3(Mathf.Clamp(to, deck.x - 4.4f, deck.x + 4.4f), deck.y, deck.z); } }
            if (grab == 1 || grab == 2 && grabbed != "lid" || grab >= 3) { bool near = false; foreach (var f in Run.Foes) if (f.Targetable && !f.Brain.Thing && PitNav.Flat(f.Pos - b.Feet).magnitude < 2.4f && Mathf.Abs(f.Pos.y - b.Feet.y) < 2f) near = true; if (near) return null; var h = Handle(0); var to = grab == 3 ? h + Vector3.back * 1.3f : h + (grabbed == "brake" ? Vector3.left : grabbed == "tap" ? Vector3.right : Vector3.back) * .7f; return Run.OnFloor(to); }
            if (grab == 2) { var h = Handle(0); return Run.OnFloor(h + Out_ * 1.1f); }
            for (int k = 1; k <= plugs.Count; k++) { var p = plugs[k - 1]; if (p.State != 1 && !(p.State == 2 && p.Carrier == b.Index)) continue; bool busy = false; if (p.State == 1) foreach (var f in Run.Foes) if (f.Targetable && !f.Brain.Thing && PitNav.Flat(f.Pos - b.Feet).magnitude < 6f) busy = true; if (busy && Alive_ > 1) return null; var to = p.State == 1 ? p.At : Place("outlet" + k); var d = PitNav.Flat(Run.Floor.Rooms[RoomNow].Middle - to).normalized; int n = Run.Floor.Nav.NearestHere(Run.OnFloor(to + (p.State == 1 ? d * .5f : Quaternion.Euler(0f, Yaw("outlet" + k), 0f) * Vector3.forward * .8f)), 2.5f, false, RoomNow); return n >= 0 ? Run.Floor.Nav.Place(n) : Run.OnFloor(to); }
            return null;
        }
        /// <summary>For the test players: hook on to this ring now. Only on the way somewhere, and only if it brings them nearer; on his back always the next one up.</summary>
        internal override PitRing PilotRing(PitBody b)
        {
            if (RoomNow < 0 || !Has(PitPowers.Hook) || Run.Rings.All.Count == 0 || !b.Standing) return null; if (Giant != null) { var on = Giant.Of(b); if (on != null && !Giant.Has(b)) on = null; var foot = Place("roof5"); if (on == null && (PitNav.Flat(b.Feet - foot).magnitude > 11f || b.Feet.y < foot.y - 2f)) return Toward(b, foot, 12f); var king9 = Giant.Foe.Brain as KingConga; if (king9 != null && king9.Hand9.HasValue && on != null && Vector3.Distance(b.Chest, king9.Hand9.Value) < KingConga.Palm + .6f) { PitRing next9 = null; float most9 = Skill(b) > .35f ? KingConga.Palm + .8f : 99f; foreach (var r in Giant.Rings) { float d9 = Vector3.Distance(r.At, king9.Hand9.Value), way9 = Vector3.Distance(r.At, b.Chest); if (r != on && d9 > most9 && way9 < PitHook.Reach - 2f && (next9 == null || way9 < Vector3.Distance(next9.At, b.Chest))) next9 = r; } return next9; } return Giant.Up(b.Feet, on); }
            var h = Hook_(b); if (h != null && h.Now == PitHook.Phase.Hang && h.Ring != null) { var next = Run.Rings.Find(h.Ring.Id + 1); if (next != null && Vector3.Distance(next.At, b.Chest) < PitHook.Reach - 1f) return next; }
            Vector3 to; var want9 = Want9(b); if (Here == "03" && want9.HasValue && Errand.Value.z > 133f + PitStage.Home.z && b.Feet.z < 130f + PitStage.Home.z) { var over9 = Run.Rings.Find(7); if (over9 != null && over9.On && Vector3.Distance(over9.At, b.Chest) < PitHook.Reach - 1f && Run.Rings.Sees(b.Chest, over9.At)) return over9; } /* over the street: the ring that hangs in the middle of it */ if (want9.HasValue) to = want9.Value; else if (Bound >= 0 && Bound != RoomNow && Run.Floor.RoomAt(b.Feet) == RoomNow) to = Place("exit"); else { var f = Bound >= 0 || Here == "10" ? null : Apart(b); if (f == null && Bound < 0 && Here == "03") { f = Next9(b); if (f != null && PitNav.Flat(f.Pos - b.Feet).magnitude < 17f) f = null; if (f != null) { to = f.Pos; to.y = Mathf.Min(to.y, b.Feet.y + 2f); return Toward(b, to); } } /* on another roof: fly there */ if (f == null) return null; to = f.Pos; } if (Here == "02") { if (to.y < b.Feet.y + 2f && Step2(b) != 4) return null; var next = Run.Rings.Find(Step2(b) + 1); return next != null && next.On && Vector3.Distance(next.At, b.Chest) < PitHook.Reach - 1f && Run.Rings.Sees(b.Chest, next.At) ? next : null; } return Toward(b, to);
        }
        /// <summary>In the alley: on which landing somebody stands, 0 = on the ground.</summary>
        int Step2(PitBody b) { int on = 0; float least = 99f; for (int i = 1; i <= 5; i++) { var d = b.Feet - Place("land" + i); if (Mathf.Abs(d.y) < 1.6f && d.magnitude < least) { least = d.magnitude; on = i; } } return on; }
        /// <summary>The nearest one of them, if he stands on another level: nobody gets there on foot.</summary>
        PitFoe Apart(PitBody b) { PitFoe best = null; float least = 1e9f; foreach (var f in Run.Foes) { if (f.Dead || f.Brain.Thing) continue; float d = Vector3.Distance(f.Pos, b.Feet); if (d < least) { least = d; best = f; } } return best != null && !best.Flying && best.Pos.y - b.Feet.y > 2.4f ? best : null; }
        /// <summary>Whoever is nearest, in the air or not; things do not count.</summary>
        PitFoe Next9(PitBody b) { PitFoe best = null; float least = 1e9f; foreach (var f in Run.Foes) { if (f.Dead || f.Brain.Thing || f.Brain is KingConga) continue; float d = (f.Pos - b.Feet).sqrMagnitude; if (d < least) { least = d; best = f; } } return best; }
        /// <summary>Where the errand sends one, seen from here: over the street of 03 one goes by the ring in the middle of it, and that is seen from the corner of the roof.</summary>
        Vector3? Want9(PitBody b) { if (Errand.HasValue && Here == "03" && Errand.Value.z > 133f + PitStage.Home.z && b.Feet.z < 130f + PitStage.Home.z) return Place("land5"); return Errand; }
        /// <summary>For the test of the real game: a can is only worth the way if one gets there on foot.</summary>
        internal bool Gets9(PitBody b, Vector3 at) { return Mathf.Abs(at.y - b.Feet.y) < 1.8f && Run.Floor.RoomAt(at) == Run.Floor.RoomAt(b.Feet) && (Here != "03" && Here != "10" || PitNav.Flat(at - b.Feet).magnitude < 11f); }
        /// <summary>Up to the high roof there is no way on foot from the front ones: to the corner from which one sees the next ring.</summary>
        Vector3 Leg9(PitBody b) { var foot = Place("roof5"); if (b.Feet.z > foot.z - 46f) return foot; if (b.Feet.x < foot.x + 13f) return Place("roof2"); int n = Run.Floor.Nav.NearestHere(Place("roof8") + new Vector3(2.5f, .3f, 4f), 3f, false, RoomNow); return n >= 0 ? Run.Floor.Nav.Place(n) : Place("roof8"); }
        /// <summary>For everybody: where the way up his back goes on for the first one who is not there yet.</summary>
        Vector3? Next_9(KingConga him) { var foot = Place("roof5"); foreach (var b in Run.Bodies) { if (!b.Standing || On9(him, b.Index)) continue; if (PitNav.Flat(b.Feet - foot).magnitude < 12f && b.Feet.y > foot.y - 2f) return Giant == null || Giant.Rings.Count == 0 ? foot : Giant.Rings[0].At; var r = Toward(b, foot, 8f); return r != null ? r.At + Vector3.down * 1.4f : Leg9(b) + Vector3.up; } return null; }
        /// <summary>Up is farther than along.</summary>
        static float Cost(Vector3 d) { return PitNav.Flat(d).magnitude + 3f * Mathf.Abs(d.y); }
        PitRing Toward(PitBody b, Vector3 to, float gain = 4f) { PitRing best = null; float least = Cost(b.Feet - to) - gain; foreach (var r in Run.Rings.All) { if (!r.On || r.Id >= 100 || !r.Lands) continue; var land = r.LandFor(b.Feet).Value; float d = Cost(land - to), far = Vector3.Distance(r.At, b.Chest); if (d > least || far > PitHook.Reach - 1f || far < 1.5f || !Run.Rings.Sees(b.Chest, r.At)) continue; least = d; best = r; } return best; }
        /// <summary>For the test of the real game: what on this one a person shoots at.</summary>
        internal bool Sees9(PitFoe f, Vector3 eye, out Vector3 at)
        {
            at = f.Middle; var b = f.Brain; if (b is TrafficJam jam && jam.Heart) return f.Rig.TryPoint("heart", out at); if (b is GreenLight) return f.Rig.TryPoint("target", out at); if (b is SkyScraper && !f.Is(PitMood.Open) && Vector3.Distance(eye, f.Middle) < 12f /* a knot far away is too small */) return f.Rig.TryPoint("rope", out at); var king9 = b as KingConga; if (king9 == null) return false; if (king9.Act_ != 1) return f.Rig.TryPoint("bow", out at);
            float least = 1e9f; for (int i = 1; i <= 6; i++) { Vector3 p; if (!f.Rig.TryPoint("nail" + i, out p)) continue; float d = (p - eye).sqrMagnitude + (Run.Floor.Clear(eye, p) ? 0f : 1e6f); if (d < least) { least = d; at = p; } } return least < 1e9f;
        }
        /// <summary>... and where it goes for that: his fingers cannot be seen from everywhere, and in the second act one goes up.</summary>
        internal Vector3? Post9(PitBody b, PitFoe f) { var king9 = f.Brain as KingConga; if (king9 == null || On9(king9, b.Index)) return null; if (king9.Act_ != 1) return Leg9(b); Vector3 at; Sees9(f, b.Head, out at); return Run.Floor.Clear(b.Head, at) ? (Vector3?)null : Place("roof1"); }
        internal override Vector3? PilotLook(PitBody b) { return gazeFor > 0f ? gazeAt : (Vector3?)null; }
    }
}
#endif
