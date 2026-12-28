#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The coach. For people: the words for buttons, the right ones for this player's hands and settings, put into goals where {grip}, {jet}, {wings} or {build} stands (every machine fills in its own).
    /// For the test players, who can neither climb nor fly: it carries them along the marks of a course at the pace of a person, so that everything a person sets off is set off by them, too.</summary>
    internal sealed partial class OnAir
    {
        // ---------------------------------------------------------------- the right button

        // Keys(text) lives in PitWords.cs since 0.5.1, for every floor.

        // ---------------------------------------------------------------- test players

        /// <summary>A puppet of the lab, or the real rig while a test plays it.</summary>
        static bool Fake(PitBody b) { return b is PitPuppet || PitTest.Driving && b is PitSelf; }
        string[] course; int climbedAt = -1; readonly int[] leg = new int[8]; readonly Vector3[] spots = new Vector3[8]; readonly bool[] going = new bool[8]; readonly float[] pause = new float[8], hop = new float[8], built = new float[8];
        void Astray(string marks) { if (course != null && marks == null && !course[course.Length - 1].StartsWith("ring", StringComparison.Ordinal) && !course[course.Length - 1].StartsWith("balloon", StringComparison.Ordinal)) climbed = course; if (marks != null) climbedIn = RoomNow; if (marks != null && At != climbedAt) { climbed = null; climbedAt = At; } once = false; gave = false; tried = 0f; ByHand = null; ByBuilder = false; course = string.IsNullOrEmpty(marks) ? null : marks.Split(' '); for (int i = 0; i < 8; i++) { leg[i] = 0; going[i] = false; pause[i] = .3f + i * .4f; hop[i] = 0f; built[i] = 0f; } }
        static float Skill(PitBody b) { var p = b as PitPuppet; return p == null || p.Pilot == null ? .6f : p.Pilot.Skill; }
        float Pace(PitBody b) { switch (Here) { case "01": return 1.1f; case "02": return 2.3f; case "03": return 3f; case "05": return 8.5f; case "07": return 1.15f + 1.1f * Skill(b); case "09": return 1.9f; default: return 2.6f; } }
        void Drive(float dt)
        {
            if (course == null) { if (PitTest.Driving && !Mount()) Again_(dt); return; } if (once && Run.Alive > 0) { Astray(null); return; } foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing || !Fake(b)) continue; int i = b.Index; if (b is PitSelf && !gave && Real(b, dt)) continue; if (!going[i]) { going[i] = true; spots[i] = b.Feet; } if (pause[i] > 0f) { pause[i] -= dt; Carry(b, spots[i], dt); continue; } if (leg[i] >= course.Length) { if (course[course.Length - 1] == "exit") continue; Arrived(b, dt); Carry(b, spots[i], dt); continue; }
                Vector3 to; float yaw; if (!Spot(course[leg[i]], out to, out yaw)) { leg[i]++; continue; } bool air = course[leg[i]].StartsWith("ring", StringComparison.Ordinal) || course[leg[i]].StartsWith("race", StringComparison.Ordinal) || course[leg[i]].StartsWith("balloon", StringComparison.Ordinal); to += air ? Vector3.down * 1.1f : new Vector3((i % 2) * .6f, 0f, (i / 2) * .6f); var d = to - spots[i]; float step = Pace(b) * dt; if (d.y > .4f && PitNav.Flat(d).magnitude < .6f + d.y && !air) spots[i] += Vector3.ClampMagnitude(new Vector3(d.x * .15f, d.y, d.z * .15f), step); else spots[i] += Vector3.ClampMagnitude(d, step); if ((to - spots[i]).magnitude < .15f) { leg[i]++; if (b is PitSelf) { gave = false; tried = 0f; } pause[i] = Here == "05" ? 0f : .5f + 1.4f * (1f - Skill(b)); } var look = PitNav.Flat(d); if (look.sqrMagnitude > .1f && Run.Alive == 0) b.Look = look.normalized; Carry(b, spots[i], dt);
            }
        }
        /// <summary>The real rig does it with its own hands and buttons (PitClimber): this says where to, and counts a mark as reached. Twenty seconds without getting there: carried to that mark, and the log says so.</summary>
        internal Vector3? ByHand; internal bool ByBuilder; bool gave; float tried, near = 99f; string[] climbed;
        bool Real(PitBody b, float dt)
        {
            int i = b.Index; ByHand = null; ByBuilder = false; if (course[0].StartsWith("balloon", StringComparison.Ordinal) || course[0].StartsWith("crate", StringComparison.Ordinal)) return true; /* it shoots them, it smashes it */ if (course[0].StartsWith("race", StringComparison.Ordinal)) { int now = Mathf.Min(gate[i] - 1, course.Length - 1); if (now != leg[i]) tried = 0f; leg[i] = now; } if (leg[i] >= course.Length) { if (once) { Astray(null); return true; } if (course[course.Length - 1] == "exit") return true; if (hail > 0 && Here == "06" && !Walled()) { Vector3 h; float y; Spot("hail", out h, out y); ByHand = h; ByBuilder = true; if ((tried += dt) > 20f) { Debug.Log("ONAIR LEG 06 the builder's trigger builds nothing"); gave = true; } } else { Vector3 end; float turn; ByHand = Spot(course[course.Length - 1], out end, out turn) ? end : b.Feet; } return true; }
            Vector3 to; float yaw; string name = course[leg[i]]; if (!Spot(name, out to, out yaw)) { leg[i]++; return true; } bool race = name.StartsWith("race", StringComparison.Ordinal), air = race || name.StartsWith("ring", StringComparison.Ordinal) || name.StartsWith("balloon", StringComparison.Ordinal); if (air) to += Vector3.down * 1.1f; var d = to - b.Feet; tried += dt; ByHand = to; if (air) near = Mathf.Min(near, (b.Chest - to - Vector3.up * 1.1f).magnitude);
            if (race) { if (tried > 45f && Mathf.Repeat(tried, 20f) < dt) Debug.Log("ONAIR LEG 05 " + name + " still not reached, at " + (b.Feet - PitStage.Home).ToString("0.0")); return true; } if (air ? d.magnitude < 1.8f || Here == "05" && b.Feet.z > to.z + .5f : PitNav.Flat(d).magnitude < 1.1f && Mathf.Abs(d.y) < .8f) { Debug.Log("ONAIR LEG " + Here + " " + name + " by hand in " + tried.ToString("0.0") + " s" + (air ? ", " + near.ToString("0.0") + " m from its middle" : "")); leg[i]++; tried = 0f; near = 99f; return true; }
            if (tried > 11f) { Debug.Log("ONAIR LEG " + Here + " " + name + " NOT by hand, stood at " + (b.Feet - PitStage.Home).ToString("0.0") + " for " + (to - PitStage.Home).ToString("0.0") + (b is PitSelf own ? ", tank " + own.Loop.Rig.JetpackFuel.ToString("0.00") + (own.Loop.Rig.Supported ? ", stands" : ", in the air") + ", speed " + own.Loop.Rig.MotionVelocity.ToString("0.0") + ", powers " + Powers : "")); gave = true; spots[i] = b.Feet; going[i] = true; ByHand = null; return false; } return true;
        }
        /// <summary>For tests (play job "floor ... roof=1"): once in act two the player lands on the roof of the crowd; where they are, every second and a half; and when the rule of 0.5.0 would have helped.</summary>
        internal static int Shove; internal static bool Stubborn, OldRule; /* roof=3: the rescue and the habits of before, for a comparison; */ /* roof=2: it has not learned anything: on foot first, then straight at him under the stage, then the button down with nothing in the tank */ int shoved; float traced, oldRule, actTwo; Vector3 oldSafe;
        void Roof_()
        {
            Stubborn = false; OldRule = Shove == 3; if (Shove == 0 || Me == null) return; int act_ = 0; foreach (var f in Run.Foes) { var h = f.Brain as Headliner; if (h != null && !f.Dead) act_ = h.Act_; } if (act_ < 2) { shoved = 0; actTwo = 0f; } float home = PitStage.Home.y + 95.88f, y = Me.Feet.y;
            if (act_ == 2) actTwo += Dt; Stubborn = Shove == 3 || Shove == 2 && act_ == 2 && actTwo < 54f; if (act_ == 2 && (shoved == 0 || Shove == 2 && Stubborn && shoved < 3 && actTwo > 18f * shoved)) { shoved++; Me.Place(shoved == 3 ? Place("item3") + Vector3.up * .1f : shoved == 1 && Shove < 3 ? PitStage.Home + new Vector3(21.4f, 94.45f, -18f) /* on top of the house behind the crowd */ : Place("crowd2") + Vector3.up * .1f, 130f); Debug.Log("ONAIR SHOVED " + shoved + (shoved == 3 ? ": holds the button on the stage" : " on the roof of the crowd")); } if (y > home - 1.6f && Mathf.Abs(Me.Velocity.y) < 1f && Run.Floor.In(RoomNow, Me.Feet) && Run.Floor.Nav.Walkable(Me.Feet, .4f)) { if (y < home - 1f && (oldSafe - Me.Feet).sqrMagnitude > 1f) Debug.Log("ONAIR old rule takes the roof of the house for a safe place: " + (Me.Feet - PitStage.Home).ToString("0.0")); oldSafe = Me.Feet; } if (y > home - 2.3f) { if (oldRule > .5f) Debug.Log("ONAIR old rule starts over at " + oldRule.ToString("0.0") + " s, height " + (y - home).ToString("0.0")); oldRule = 0f; } else { float was = oldRule; oldRule += Mathf.Abs(Me.Velocity.y) > 1f ? Dt * .5f : Dt; if (was < 4f && oldRule >= 4f) Debug.Log("ONAIR old rule would help now: back to " + (oldSafe - PitStage.Home).ToString("0.0") + ", the new one to " + (safe[Me.Index] - PitStage.Home).ToString("0.0")); }
            if ((traced -= Dt) > 0f) return; traced = 1.5f; Debug.Log("ONAIR TRACE act " + act_ + " at " + (Me.Feet - PitStage.Home).ToString("0.0") + " v " + Me.Velocity.ToString("0.0") + " tank " + Me.Loop.Rig.JetpackFuel.ToString("0.00") + (Me.Loop.Rig.Supported ? " stands" : " in the air") + " below " + below[Me.Index].ToString("0.0") + " hand " + (ByHand.HasValue ? (ByHand.Value - PitStage.Home).ToString("0.0") : "-"));
        }
        /// <summary>He kneels: up on his stage, as the goal says. Up there the test rig fights on by itself.</summary>
        bool Mount()
        {
            walk = null; Sees = null; if (Here != "10") return false; Roof_(); if (Stubborn && Me != null && shoved > 1) { if (shoved == 3) { ByHand = Me.Feet + Vector3.up * 9f; return true; } if (Me.Feet.y < PitStage.Home.y + 94.9f) { ByHand = PitStage.Home + new Vector3(8.7f, 98.8f, -4.4f); return true; } } foreach (var b in Run.Bodies) if (!Stubborn && b is PitSelf && b.Standing && Fake(b) && b.Feet.y < PitStage.Home.y + 95.9f - 1.2f) { var out_ = PitNav.Flat(b.Feet - PitStage.Home); ByHand = new Vector3(PitStage.Home.x, PitStage.Home.y + 96.2f, PitStage.Home.z) + out_.normalized * 16.5f; return true; } /* down with the crowd: back up on the stage, before anything else */ foreach (var f in Run.Foes) { var h = f.Brain as Headliner; if (h == null || f.Dead) continue; if (h.Act_ == 1) { ByHand = null; for (int n = 1; n <= 2 && !Sees.HasValue; n++) if (h.Shines(n)) { var eye = f.Rig.Point("eye" + n); foreach (var b in Run.Bodies) if (b is PitSelf && Run.Floor.Clear(b.Head, eye) && Vector3.Dot(b.Head - eye, f.Front) > 1f) Sees = eye; } return true; } if (h.Act_ == 2 && !h.Kneels) { ByHand = null; Round(f, h); return true; } if (!h.Kneels) continue; var at = f.Rig.Point("stage"); foreach (var b in Run.Bodies) if (b is PitSelf && b.Standing && Fake(b)) { bool up = Mathf.Abs(b.Feet.y - at.y) < 1f && PitNav.Flat(b.Feet - at).magnitude < 2.4f, high = b.Feet.y > at.y + 1.6f && PitNav.Flat(b.Feet - at - f.Front * 4f).magnitude > 1.5f; if (up) Sees = f.Rig.Point("fader"); ByHand = up ? (Vector3?)null : high ? at + f.Front * 4.4f + Vector3.up * .3f /* on his head: down in front of him first */ : at + f.Front * .6f + Vector3.up * .3f; { var rel = PitNav.Flat(b.Feet - at); var right = Vector3.Cross(Vector3.up, f.Front); float ahead = Vector3.Dot(rel, f.Front), side = Vector3.Dot(rel, right); if (!up && !high && ahead < 1f && (rel.magnitude > 4f || Mathf.Abs(b.Feet.y - at.y) > 1f)) ByHand = at + right * (Mathf.Sign(side) * 6.5f) + f.Front * (Mathf.Abs(side) < 5.4f ? ahead : 4.5f) + Vector3.up * .3f; } /* never through him: round the side to the front */ var front = Run.OnFloor(at + f.Front * 5f + Vector3.up); if (!up && b.Feet.y < at.y - 1f && PitNav.Flat(b.Feet - at).magnitude > 3.5f && PitNav.Flat(b.Feet - front).magnitude > 2.5f && Run.Floor.Nav.Walkable(front, .6f)) { ByHand = null; walk = front; } /* first on foot to the front of it */ return true; } } ByHand = null; return false;
        }
        /// <summary>The test rig walks round him to where one of the red fuses can be seen, stays there and shoots at that one, and goes on when it is gone from sight.</summary>
        void Round(PitFoe f, Headliner h)
        {
            foreach (var b in Run.Bodies)
            {
                if (!(b is PitSelf) || !b.Standing || !Fake(b)) continue; Sees = Fuse(f, h, b.Head); if (Sees.HasValue) { walk = PitNav.Flat(b.Feet - f.Pos).magnitude > 7f ? b.Feet : (Vector3?)null; seek = 0f; return; } if ((seek -= Dt) > 0f && spot.HasValue && PitNav.Flat(b.Feet - spot.Value).magnitude > .5f) { walk = spot; return; }
                seek = 2f; spot = null; float mine = Mathf.Atan2(b.Feet.x - f.Pos.x, b.Feet.z - f.Pos.z) * Mathf.Rad2Deg; for (int k = 0; k < 24 && !spot.HasValue; k++) for (float r = 15f; r >= 8f; r -= 1.75f) { var p = Run.OnFloor(f.Pos + Quaternion.Euler(0, mine + (k % 2 == 0 ? -1f : 1f) * 15f * ((k + 1) / 2), 0) * Vector3.forward * r + Vector3.up * 1.5f); if (Mathf.Abs(p.y - f.Pos.y) < .6f && Run.Floor.Nav.Walkable(p, 1.2f) && Fuse(f, h, p + Vector3.up * 1.6f).HasValue) { spot = p; break; } } walk = spot; return;
            }
        }
        /// <summary>The nearest whole fuse with nothing of him in the way.</summary>
        Vector3? Fuse(PitFoe f, Headliner h, Vector3 eye)
        {
            Vector3? best = null; float least = 60f; for (int i = 1; i <= 4; i++)
            {
                var c = f.ShapeCollider(i - 1); if ((h.Blown & 1 << i) != 0 || c == null || !c.enabled) continue; var at = c.bounds.center; float far = Vector3.Distance(eye, at); RaycastHit hit; var ray = new Ray(eye, (at - eye) / far); if (far > least || !c.Raycast(ray, out hit, far + 1f) || !Run.Floor.Clear(eye, hit.point)) continue; float front = hit.distance; bool free = true; for (int j = 4; j < f.Model.Hits.Length && free; j++) { var o = f.ShapeCollider(j); if (o != null && o.enabled && o.Raycast(ray, out hit, front)) free = false; } if (free) { best = at; least = far; }
            }
            return best;
        }
        internal Vector3? Sees; Vector3? spot; float seek;
        Vector3? walk; /// <summary>With its own hands the test rig uses what the room gives.</summary>
        internal PitPowers ByPowers { get { return Powers; } }
        /// <summary>The test rig stepped back down for something and cannot get on: up once more.</summary>
        void Again_(float dt) { if (course != null || climbed == null || Run.Alive > 0 || climbedIn != RoomNow && Here != "07") { fell = 0f; return; } foreach (var b in Run.Bodies) if (b is PitSelf && b.Standing && Fake(b)) { Vector3 top; float yaw; if (!Run.Floor.Mark(climbedIn, climbed[climbed.Length - 1], out top, out yaw) || b.Feet.y > top.y - 1.2f) { fell = 0f; if (ByHand.HasValue) ByHand = null; } else if ((fell += dt) > 3f) { fell = 0f; var again = climbed; int room = climbedIn; Astray(string.Join(" ", again)); climbedIn = room; once = true; Vector3 mark; while (leg[b.Index] < course.Length - 1 && Run.Floor.Mark(room, course[leg[b.Index]], out mark, out yaw) && mark.y < b.Feet.y + .3f) leg[b.Index]++; /* on from here, not from the bottom */ } } } float fell; bool once; int climbedIn;
        void Carry(PitBody b, Vector3 at, float dt)
        {
            var you = b as PitSelf; if (you == null) { b.Velocity = (at - b.Feet) / Mathf.Max(.001f, dt); b.Feet = at; b.Head = at + Vector3.up * 1.65f; return; } if ((at - b.Feet).magnitude < .5f || (hop[b.Index] -= dt) > 0f) return; hop[b.Index] = .25f; you.Place(at, Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg);
        }
        /// <summary>At the end of the course: the thing a person does there with their hands.</summary>
        void Arrived(PitBody b, float dt)
        {
            if (hail > 0 && Here == "06" && (built[b.Index] += dt) > 1.5f + 2f * (1f - Skill(b)) && built[b.Index] < 900f) { built[b.Index] = 999f; Vector3 at, from; float yaw; if (Spot("wall1", out at, out yaw) && Spot("hail", out from, out yaw)) { var way = PitNav.Flat(from - at).normalized; if (b is PitSelf) { if (Run.Build != null) Run.Build(b.Head + Vector3.down * .35f, way + Vector3.down * .12f); built[b.Index] = -1.5f; } else Solid(at + way * 1.6f, Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg, new Vector3(3f, 2.6f, .2f), 8); } }
        }
        internal override Vector3? PilotMust(PitBody b)
        {
            if (RoomNow < 0 || Bound >= 0) return null; if (course != null) return null; if (Here == "10") return b is PitSelf ? walk : null; if (Here == "01" && b is PitSelf && Count("brollybat") > 0 && b.Feet.y < Place("top2").y - 2f) return Place("start1"); /* they hang over the ledge: from right below nobody sees them */ if (Here == "06" && speaker && upload > 0 && upload < 50) { var at = Place("speaker"); return PitNav.Flat(b.Feet - at).magnitude > 5f ? at + PitNav.Flat(b.Feet - at).normalized * 2f : (Vector3?)null; } return null;
        }
    }
}
#endif
