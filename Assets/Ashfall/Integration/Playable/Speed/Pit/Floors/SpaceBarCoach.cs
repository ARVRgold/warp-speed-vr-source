#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The coach: the words for buttons, put into goals where {jump} or {stick} stands; what two hands can take hold of (three levers, THE ECHO); and for the test players where to float and what to do there.</summary>
    internal sealed partial class SpaceBar
    {
        // Keys(text) lives in PitWords.cs since 0.5.1, for every floor.

        // ---------------------------------------------------------------- what hands can hold: 1 pull, 4 throw a lever

        int grab, tugs; string grabbed; Vector3 grabAt; float grabYaw, mine, told, tugged; readonly bool[] holds = new bool[2]; readonly Vector3[] held = new Vector3[2];
        void Grab(int kind, int yaw, Vector3 at, string prop) { holds[0] = holds[1] = false; grab = kind; if (kind == 0) return; grabbed = prop; grabAt = at; grabYaw = yaw; share = mine = told = 0f; tugs = 0; }
        /// <summary>A lever for the desk in the van: half as big, and its grip where the mark is.</summary>
        void Shrink(string name, Vector3 at) { Prop p; if (Run.Quiet || !props.TryGetValue(name, out p) || p.Rig == null) return; p.Rig.Root.localScale = Vector3.one * .55f; p.Rig.Step(0f); var grip = p.Rig.Point("grip"); p.At = at + (at - grip); p.Rig.Root.position = p.At; p.Rig.Step(0f); }
        Vector3 Handle() { Prop p; props.TryGetValue(grabbed ?? "", out p); return p != null && p.Rig != null && grab == 4 && p.Rig.Model.Points.ContainsKey("grip") ? p.Rig.Point("grip") : grabAt; }
        void Hands_(float dt)
        {
            told -= dt; tugged = Mathf.Max(0f, tugged - dt); PitBody who = null; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; if (b is PitPuppet) { if (Vector3.Distance(b.Chest, grabAt) < 2.4f) { mine += dt * (.3f + .3f * Skill(b)); who = b; } continue; } var you = b as PitSelf; if (you == null) continue; var at = Handle(); for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; float far = Vector3.Distance(hand.At, at), near = grab == 1 ? .42f : .36f; if (hand.Grip < .5f || far > near + .7f) { holds[h] = false; continue; } var rel = hand.At - b.Chest; if (!holds[h]) { if (far < near) { holds[h] = true; held[h] = rel; PitSelf.Buzz(h, .5f, .06f); } continue; }
                    // A lever goes down or toward you, whichever way it is pulled; THE ECHO comes toward you only.
                    var move = rel - held[h]; held[h] = rel; var home = (b.Chest - at).normalized; float pull = grab == 4 ? Mathf.Max(Vector3.Dot(move, home), -move.y) : Vector3.Dot(move, home); if (pull > 0f) mine += pull / (grab == 4 ? .2f : .3f); who = b; if (mine > .004f && (int)(Run.Clock * 14f) != (int)((Run.Clock - dt) * 14f)) PitSelf.Buzz(h, .25f + .3f * share, .03f);
                }
            }
            if (who != null && mine > .001f && told <= 0f) { told = .1f; Request("pull", Mathf.Max(1, Mathf.RoundToInt(mine * 1000f)), grabAt, "", who); mine = 0f; } Prop p; if (Run.Quiet || grab != 1 || !props.TryGetValue(grabbed, out p) || p.Rig == null) return; float shake = tugged > 0f ? .012f : 0f; p.Rig.Root.position = p.At + Quaternion.Euler(0f, grabYaw, 0f) * Vector3.forward * (.22f * share) + new Vector3(Mathf.Sin(Run.Clock * 60f), Mathf.Cos(Run.Clock * 47f), 0f) * shake; p.Rig.Glow = 1.2f + share;
        }
        void Tug() { tugged = .25f; if (Run.Quiet) return; if ((int)(share * 5f) == tugs) return; tugs = (int)(share * 5f); Run.Sound.Play("wheel_turn", grabAt, .7f); if (grab == 1) Run.Fx.Burst(PitBit.Star, grabAt, 6, 2f, .06f, .6f, gold, 0f); }
        void DrawGrab(PitFx fx, float beat)
        {
            var at = Handle(); var eye = (Run.Eye - at).normalized; Face(fx, at + eye * .12f, .22f + .04f * beat, PitBit.Ring, Fade(gold, holds[0] || holds[1] ? .5f : 1f)); var way = grab == 4 ? (eye + Vector3.down * 1.3f).normalized : eye; float far = Mathf.Min(grab == 4 ? .5f : .8f, Vector3.Distance(Run.Eye, at) - .5f); var s = Vector3.Cross(way, Run.Gaze * Vector3.forward); if (s.sqrMagnitude < .05f) s = Run.Gaze * Vector3.right; s = s.normalized * .08f; if (far > .12f) for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f + i / 3f, 1f); var c = at + way * (.06f + far * k) + eye * .1f; var l = way * .08f; fx.Quad(c - s - l, c - s + l, c + s + l, c + s - l, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); }
            if (share <= 0f) return; var m = at + Vector3.up * .4f; var x = PitNav.Flat(Run.Gaze * Vector3.right).normalized; var near = (Run.Eye - m).normalized * .02f; fx.Fill(m - x * .3f - Vector3.up * .045f, m - x * .3f + Vector3.up * .045f, m + x * .3f + Vector3.up * .045f, m + x * .3f - Vector3.up * .045f, new Color(.08f, .05f, .12f, .95f)); fx.Fill(m + near - x * .28f - Vector3.up * .03f, m + near - x * .28f + Vector3.up * .03f, m + near + x * (.56f * share - .28f) + Vector3.up * .03f, m + near + x * (.56f * share - .28f) - Vector3.up * .03f, gold);
        }

        // ---------------------------------------------------------------- test players

        /// <summary>A puppet of the lab, or the real rig while a test plays it.</summary>
        static bool Fake(PitBody b) { return b is PitPuppet || PitTest.Driving && b is PitSelf; }
        static float Skill(PitBody b) { var p = b as PitPuppet; return p == null || p.Pilot == null ? .6f : p.Pilot.Skill; }
        PitFoe One(string kind) { foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) return f; return null; }
        /// <summary>The nearest thing to hold on to in this room.</summary>
        Vector3? Rail_(Vector3 at, float most) { var l = Run.Water.Rails; Vector3? best = null; for (int i = 0; i + 1 < l.Count; i += 2) { var m = (l[i] + l[i + 1]) * .5f; float d = Vector3.Distance(m, at); if (d < most) { most = d; best = m; } } return best; }
        bool Storm { get { if (gustAt >= 0f) return true; var f = One("redgiant"); return f != null && ((RedGiant)f.Brain).Sucks; } }
        /// <summary>The real rig does it with its own hands: where they are to be now, and whether they close. false: nothing to hold here.</summary>
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip)
        {
            Hold_ = null; if (RoomNow < 0) return false; bool Both(Vector3 a, Vector3 b, float g) { at[0] = a; at[1] = b; grip[0] = grip[1] = g; Hold_ = (a + b) * .5f; return true; }
            if (grab > 0) { if (Vector3.Distance(you.Chest, grabAt) > 2.1f) return false; var h = Handle(); float c = Mathf.Repeat(clock, 1.3f); var to = h + ((you.Chest - h).normalized + (grab == 4 ? Vector3.down * .6f : Vector3.zero)) * (.4f * Mathf.Clamp01((c - .4f) / .55f)); var wide = Vector3.Cross(Vector3.up, PitNav.Flat(you.Chest - h).normalized) * .1f; return Both(to - wide, to + wide, c > .3f && c < .98f ? 1f : 0f); }
            if (lesson > 0) { if (Vector3.Distance(you.Chest, lessonAt) > 1.6f) return false; float c = Mathf.Repeat(clock, 2f); var r = lessonAt + (you.Chest - lessonAt).normalized * (.3f + .3f * Mathf.Clamp01((c - .9f) / .5f)); var wide = Vector3.Cross(Vector3.up, PitNav.Flat(you.Chest - lessonAt).normalized) * .12f; return Both(r - wide, r + wide, c > .4f && c < 1.35f ? 1f : 0f); }
            if (ride) { var side = Aimed_ * Vector3.right * Aside; var back = Pivot - aim * Rail; if (PitNav.Flat(you.Feet - Pivot).magnitude > 1.6f || gunner >= 0 && gunner != you.Index) return false; Both(back - side, back + side, 1f); Hold_ = Pivot + aim * 14f; /* eyes along the barrel */ return true; }
            if (drums) { foreach (var k in kits) if (k.Who == you) { for (int h = 0; h < 2; h++) { var m = MoonAt(k, h == 0 ? (int)(clock / 1.7f) % 4 : 3 + (int)(clock / 1.3f) % 4); at[h] = m - (m - you.Head).normalized * .34f + Vector3.up * (.16f * Mathf.Sin(clock * 6f + h * 2f)); grip[h] = 0f; } Hold_ = null; return clock % 8f < 5.5f; } }
            var lever = Handy(you.Chest); if (lever != null && Vector3.Distance(you.Chest, lever.Grip) < 1.5f && WantsLever()) { var g = lever.Grip; return Both(g, g, clock % 1f > .35f ? 1f : 0f); }
            var small = One("whitedwarf"); if (small != null && ((WhiteDwarf)small.Brain).Near_ && Vector3.Distance(you.Chest, small.Pos) < 1.2f) return Both(small.Middle + you.Look * -.05f, small.Middle, clock % .7f > .3f ? 1f : 0f);
            if (Storm) { var r = Rail_(you.Chest, 1.7f); if (r.HasValue) { var o = r.Value + (you.Chest - r.Value).normalized * .12f; return Both(o, o, clock % 6f > .25f ? 1f : 0f); } } return false;
        }
        internal Vector3? Eyes { get { return ride && Me != null && gunner == Me.Index ? Pivot + aim * 14f : (Vector3?)null; } }
        internal Vector3? Hold_; readonly int[] pilotAt = { -1, -1, -1, -1 }; float leverRest;
        /// <summary>The lever that is nearest to somebody; the one on the ceiling only counts without gravity.</summary>
        GravityLever Handy(Vector3 from) { GravityLever best = null; float least = 1e9f; foreach (var f in Run.Foes) { var l = f.Dead ? null : f.Brain as GravityLever; if (l == null || l.Overhead && !Run.Water.Space) continue; float d = Vector3.Distance(l.Grip, from); if (d < least) { least = d; best = l; } } return best; }
        /// <summary>Is it time to throw the lever? Up when nothing floats; down as soon as somebody hangs high enough to be hurt.</summary>
        bool WantsLever() { if (!Errand.HasValue && Run.Alive == 0) return false; if (Errand.HasValue && (Vector3.Distance(Errand.Value, Place("lever")) < 1f || Vector3.Distance(Errand.Value, Place("lever2")) < 1f)) return true; if (leverRest > 0f) return false; int high = 0, all = 0; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing) { all++; if (f.Pos.y - Run.OnFloor(f.Pos).y > 1.6f) high++; } return Run.Water.Space ? high * 2 >= all && high > 0 : all > 0; }
        void Coach(float dt)
        {
            leverRest -= dt; if (Here != "05") return; if (Run.Water.Space != spaceWas) { spaceWas = Run.Water.Space; leverRest = spaceWas ? 3.2f : 5f; } if (!Run.Host || !WantsLever()) return; foreach (var b in Run.Bodies) { if (!(b is PitPuppet) || !b.Owned || !b.Standing) continue; var lever = Handy(b.Chest); if (lever == null || Vector3.Distance(b.Chest, lever.Grip) > 1.9f) continue; lever.Use(b.Index); return; }
        }
        bool spaceWas;
        internal override Vector3? PilotGoal(PitBody b)
        {
            if (RoomNow < 0) return null; if (Bound < 0) return Errand; Vector3 at, exit; float yaw; if (!Run.Floor.Mark(Bound, "start1", out at, out yaw)) at = Run.Floor.Rooms[Bound].Middle; string here = Here; if (Bound == RoomNow || Run.Floor.RoomAt(b.Feet) == Bound || !Spot(here == "01" ? "dock" : "exit", out exit, out yaw)) return at; return PitNav.Flat(b.Feet - exit).magnitude < 1.9f && Mathf.Abs(b.Feet.y - exit.y) < 2.6f || pilotAt[b.Index & 3] == Bound ? Through(b, at) : exit;
        }
        /// <summary>Out: to the middle of the door, a good step past it, and only then on to the place in the next room.</summary>
        Vector3 Through(PitBody b, Vector3 at)
        {
            pilotAt[b.Index & 3] = Bound; var d = Run.Floor.DoorBetween(RoomNow, Bound); if (d == null) return at; var way = Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.forward; if (Vector3.Dot(way, at - d.At) < 0f) way = -way; var mid = d.At + Vector3.up * (Run.Water.Space ? .55f : 0f); float past = Vector3.Dot(b.Feet - d.At, way), aside = PitNav.Flat(b.Feet - d.At - way * past).magnitude; if (past < -.9f && aside > .5f) return mid - way * 1.2f; return past < 1.4f ? mid + way * 2.4f : at;
        }
        internal override Vector3? PilotMust(PitBody b)
        {
            if (RoomNow < 0 || Bound >= 0) return null; string here = Here; if (ride) return b.Index == gunner || gunner < 0 && b.Index == 0 ? Place("turret") + new Vector3(0f, 0f, -.74f) : (Vector3?)null; if (lesson > 0) return lessonAt + (b.Chest - lessonAt).normalized * .5f; if (grab > 0) return grabAt + (b.Chest - grabAt).normalized * .55f; if (drums) return b.Feet;
            if (here == "07" && Errand.HasValue && Run.Alive > 0) return Errand; /* first a look at the toys */ if (here == "07" && b is PitPuppet bare && bare.Pilot != null && !bare.Pilot.Bag.Contains("(")) { /* no gun: the toys are the weapon */ Vector3? go = null; float least = 9f; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing && f.Brain.Worth && Vector3.Distance(f.Middle, b.Chest) < 4f) return null; /* near enough to be hit */ foreach (var f in Run.Foes) { if (f.Dead || !(f.Brain is Toy toy) || !toy.Worth) continue; float d = Vector3.Distance(toy.Mouth, b.Chest); if (d < least) { least = d; go = toy.Mouth; } } return go; } if (here == "05") { var lever = Handy(b.Chest); if (lever == null || !WantsLever()) return null; var at = lever.Me.Pos; var side = PitNav.Flat(b.Feet - at); side = side.sqrMagnitude < .04f ? Vector3.back : side.normalized; return at + side * .85f + (lever.Overhead ? Vector3.down * 2.3f : Vector3.up * (Run.Water.Space ? .6f : 0f)); } if (here == "03" && gustAt >= 0f) return Rail_(b.Chest, 14f);
            foreach (var f in Run.Foes)
            {
                if (f.Dead) continue; var ring = f.Brain as RingMaster; Vector3 mid; if (ring != null && Skill(b) > .2f && ring.Coming(b, out mid) && Vector3.Distance(mid, b.Chest) < 4.5f) return mid; var her = f.Brain as SuperNova; if (her != null) { int way = her.Escape(b); if (way != 0 && Skill(b) > .25f) return b.Chest + Vector3.up * (3f * way); if (her.Burns(b)) return b.Chest + Vector3.Cross(Vector3.up, (f.Pos - b.Chest).normalized) * 3f; } var sun_ = f.Brain as RedGiant; if (sun_ != null && sun_.Sucks) return Rail_(b.Chest, 60f); if (sun_ != null && Vector3.Distance(b.Chest, f.Rig.Point("mouth")) < 26f) return Place(b.Index % 2 == 0 ? "hold6" : "hold7");
            }
            return null;
        }
        internal override Vector3? PilotLook(PitBody b) { return gazeFor > 0f ? gazeAt : ride && b.Index == gunner ? Pivot + aim * 14f : drums ? Place("seat") + new Vector3(0f, 1.1f, 6f) : (Vector3?)null; }
    }
}
#endif
