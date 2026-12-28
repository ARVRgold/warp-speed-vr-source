#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// THE SEAT ON ASHLEY (0.5.0, floor 8). She never turns anybody: she looks north, the horizon stays level, only her own body leans a little. In the canyon she stays where she is and the canyon comes;
    /// to the sides, up and down she really flies, softly, inside a window. One rein in one hand is enough: she goes where that hand goes. Let go and she flies by herself, a little late.
    /// Whoever holds the reins says where she is; everybody sits where she is. Her hiccups are balls of fire that go where the pilot looks.
    /// </summary>
    internal sealed class PitDragon
    {
        internal const float Cruise = 14f, Aside = 5.4f, Rises = 3.6f; const float Eyes = 1.15f, Reach = .34f;
        const float HoopUp = 3f, HoopWide = 2.9f; /* a ring hangs round the eyes of the riders, not round her feet */ internal sealed class Hoop { public int Id; public float S, X, Y; public int State; public float Age; } /* 0 ahead, 1 flown through, 2 missed */
        internal static PitDragon Now; /// <summary>What she spits when she hiccups; the great one is for whoever flew through a ring.</summary>
        internal static readonly PitShotKind Hiccup = new PitShotKind("hicball") { Speed = 24f, Damage = 85f, Splash = 2.6f, SplashDamage = 60f, Push = 5f, Radius = .5f, Life = 3.2f, Spin = 200f, Ink = new Color(1f, .55f, .15f), Pain = PitPain.Fire, Sound = "ashley_fire" };
        readonly PitRun run; internal readonly Vector3 Home; readonly Vector3[] seats; internal readonly PitRig Rig; readonly PitRig[] straps = new PitRig[2]; /// <summary>How far to the side, down and up she may go.</summary>
        internal float Wide = 9f, Low = 5f, High = 7f; internal Vector3 Off, V; internal float Dist, Speed, Limit = 1f; internal bool Rolls, Hovers /* in a hall: she stays, but she hiccups */; internal int Pilot = -1; internal readonly List<Hoop> Hoops = new List<Hoop>(); internal int Flown, Missed, Hiccups; /// <summary>Host: every so many seconds she cannot help it (0: never).</summary>
        internal float Every = 5.5f; Vector2 steer; float free = 9f, told, lean, hic = 4f, swallow = -1f; int hicBy = -1, hicMany; int nextHoop = 1; bool fired; Vector3 look = Vector3.forward; PitFoe marked; float nods;
        /// <summary>From the pilot's machine to the host: where she is. Host: what everybody has to know.</summary>
        internal Action<Vector3, PitBody> Steered; internal Action<string, int, int, Vector3, string> Tell; internal Action<Hoop> Through;
        readonly bool[] holds = new bool[2]; readonly Vector3[] held = new Vector3[2]; sealed class Rider { public PitBody Who; public Vector3 Root; public bool Sits; public float On; } readonly List<Rider> riders = new List<Rider>();

        /// <summary>home: her feet while she flies; seats: places on her neck, in the world, while she is at home.</summary>
        internal PitDragon(PitRun run, Vector3 home, Vector3[] seats, PitRig rig = null)
        {
            this.run = run; Home = home; this.seats = new Vector3[seats.Length]; for (int i = 0; i < seats.Length; i++) this.seats[i] = seats[i] - home; Now = this; if (run.Quiet) return; var m = run.Prop("ashley"); Rig = rig ?? (m == null ? null : new PitRig(m, run.Stage, "ASHLEY")); Rig?.SetBase("ride"); var r = run.Prop("reins"); for (int i = 0; i < 2 && r != null; i++) straps[i] = new PitRig(r, run.Stage, "Rein " + i); run.Fx.Extra += Draw;
        }
        internal Vector3 At { get { return Home + Off; } } /// <summary>A place that far down the canyon, beside and above her home.</summary>
        internal Vector3 Place(float s, float x, float y) { return Home + new Vector3(x, y, s - Dist); }
        internal Vector3 Seat(int i) { return At + seats[Mathf.Clamp(i, 0, seats.Length - 1)]; } /// <summary>Where a rein hangs while nobody holds it: before the chest of whoever sits in front.</summary>
        internal Vector3 Rein(int h) { return Seat(0) + new Vector3(h == 0 ? -.27f : .27f, .78f, .48f); }
        internal Vector3 Mouth { get { return Rig != null ? Rig.Point("mouth") : Seat(0) + new Vector3(0f, -.2f, 3.6f); } }
        internal bool Carries(PitBody b) { foreach (var r in riders) if (r.Who == b && r.Sits) return true; return false; } /// <summary>Does this closing hand mean a rein (and not the string of a bow)?</summary>
        internal bool Wants(PitSelf you, int hand) { return Carries(you) && (holds[hand] || Vector3.Distance(you.Hands[hand].At, Rein(hand)) < .2f || Vector3.Distance(you.Hands[hand].At, Rein(1 - hand)) < .2f); }

        // ---------------------------------------------------------------- up, along, down again

        /// <summary>Every machine: everybody it owns sits down, the way she looks.</summary>
        internal void Mount() { riders.Clear(); int n = 0; foreach (var b in run.Bodies) { if (!b.Here) { n++; continue; } var r = new Rider { Who = b, Sits = true }; riders.Add(r); if (b.Owned) Sit(r, n); n++; } }
        void Sit(Rider r, int seat)
        {
            var at = Seat(seat); r.On = 0f; r.Sits = true; var you = r.Who as PitSelf; if (you == null) { r.Who.Place(at + Vector3.down * .7f, 0f); return; } float tall = Mathf.Clamp(you.Head.y - you.Feet.y, .9f, 2.1f); you.Place(at + Vector3.up * (Eyes - tall), 0f); r.Root = Vector3.zero; you.Ride = Along;
        }
        /// <summary>The rig goes where the seat goes. Whoever leans, leans: only the root is held.</summary>
        Vector3 Along(PitSelf you)
        {
            var r = riders.Find(x => x.Who == you); if (r == null || !r.Sits) return Vector3.zero; var root = you.Loop.Rig.transform.position; var seat = Seat(you.Index) + Vector3.up * Eyes; if (r.On < .12f) { r.Root = root - you.Head; return V + (seat - you.Head) * 8f; }
            var want = seat + r.Root; if ((you.Head - seat).magnitude > 1.3f) { r.Root = root - you.Head; want = seat + r.Root; } return V + Vector3.ClampMagnitude((want - root) * 7f, 6f);
        }
        internal void Dismount() { foreach (var r in riders) { var you = r.Who as PitSelf; if (you != null && you.Ride != null) you.Ride = null; r.Sits = false; } riders.Clear(); holds[0] = holds[1] = false; Pilot = -1; }
        internal void Roll(float speed = 5f) { Rolls = true; Speed = speed; }

        // ---------------------------------------------------------------- the host

        internal void Heard(Vector3 at, PitBody from) { if (from == null) return; if (Pilot >= 0 && Pilot != from.Index && free < .8f) return; Pilot = from.Index; free = 0f; if (!from.Owned) { V = (at - Off) / .1f; V = Vector3.ClampMagnitude(V, Aside); goal = at; } } Vector3 goal;
        internal void Ring(float ahead, float x, float y) { Tell?.Invoke("f8hoop", nextHoop++, 0, new Vector3(Mathf.Clamp(x, -Wide + 1f, Wide - 1f), Mathf.Clamp(y, -Low + 1f, High - 1f), Dist + ahead), ""); }
        internal void Spit(int many = 1) { if (swallow >= 0f) return; hic = Every; Tell?.Invoke("f8hic", many, Eye_(), Vector3.zero, ""); }
        int Eye_() { if (Pilot >= 0 && Pilot < run.Bodies.Count && run.Bodies[Pilot].Standing) return Pilot; foreach (var r in riders) if (r.Who.Standing) return r.Who.Index; return 0; }
        void Host(float dt)
        {
            free += dt; if (free > 1.2f && Pilot >= 0) { Pilot = -1; } if (Rolls) Speed = Mathf.MoveTowards(Speed, Cruise * Limit, dt * 3.5f); if (Every > 0f && (Rolls || Hovers) && (hic -= dt) <= 0f) Spit();
            foreach (var h in Hoops) if (h.State == 0 && h.S <= Dist) { bool in_ = new Vector2(Off.x - h.X, Off.y - h.Y).magnitude < 2.7f; Tell?.Invoke("f8hoop", h.Id, in_ ? 1 : 2, new Vector3(h.X, h.Y, h.S), ""); if (in_) { Through?.Invoke(h); if (Every > 0f) Spit(3); } break; }
            if ((told -= dt) <= 0f) { told = .12f; Tell?.Invoke("f8fly", Pilot, Mathf.RoundToInt(Speed * 100f), new Vector3(Off.x, Off.y, Dist), ""); }
        }
        /// <summary>Nobody steers: she looks for the next ring herself, and is a little late.</summary>
        Vector2 Alone() { Vector2 away; if (Dodges(null, 9f, out away)) { stay = run.Clock + 3.5f; return away * (Hovers ? .6f : .8f); } if (Hovers && run.Clock < stay) return Vector2.zero; /* where she dodged to is as good as the middle: no swinging back and forth */ Hoop next = null; foreach (var h in Hoops) if (h.State == 0 && h.S > Dist + 4f && (next == null || h.S < next.S)) next = h; var to = next == null ? Vector2.zero : new Vector2(next.X, next.Y); var d = to - new Vector2(Off.x, Off.y); return Vector2.ClampMagnitude(d * .25f, Hovers ? .22f : .5f); } float stay;

        // ---------------------------------------------------------------- every machine

        internal bool Hears(string word, int a, int b, Vector3 v, string text)
        {
            switch (word)
            {
                case "f8fly": if (run.Host) return true; Rolls = b > 0; Speed = b / 100f; if (Mathf.Abs(v.z - Dist) > 6f) Dist = v.z; else Dist = Mathf.Lerp(Dist, v.z, .3f); Pilot = a; if (Mine(a)) return true; V = Vector3.ClampMagnitude((new Vector3(v.x, v.y, 0f) - Off) / .12f, Aside); goal = new Vector3(v.x, v.y, 0f); return true;
                case "f8hoop": { var h = Hoops.Find(x => x.Id == a); if (h == null) { h = new Hoop { Id = a, S = v.z, X = v.x, Y = v.y }; Hoops.Add(h); } if (b == 0) return true; h.State = b; h.Age = 0f; if (b == 1) Flown++; else Missed++; if (run.Quiet || b != 1) return true; var at = Place(h.S, h.X, h.Y + HoopUp); run.Sound.Play("ring_through", Seat(0), 1f); run.Fx.Burst(PitBit.Star, at, 18, 7f, .3f, .8f, gold, 0f); PitSelf.Buzz(0, .6f, .08f); PitSelf.Buzz(1, .6f, .08f); return true; }
                case "f8hic": swallow = 0f; hicMany = Mathf.Max(1, a); hicBy = b; fired = false; marked = null; if (!run.Quiet) { Rig?.Play("hicride", .62f, false); run.Sound.Play("ashley_hic", Mouth, 1f); } return true;
            }
            return false;
        }
        bool Mine(int body) { return body >= 0 && body < run.Bodies.Count && run.Bodies[body].Owned; }
        internal void Step(float dt)
        {
            if (dt <= 0f) return; bool mine = false; foreach (var r in riders) { r.On += dt; var b = r.Who; if (!b.Owned) continue; if (b.Down && r.Sits) { continue; } var you = b as PitSelf; if (you != null) { if (you.Ride == null && r.Sits) you.Ride = Along; mine |= Hands(you, dt); } else { mine |= Puppet(b, dt); b.Feet = Seat(b.Index) + Vector3.down * .7f; b.Head = b.Feet + Vector3.up * 1.65f; b.Velocity = V; } }
            if (run.Host) Host(dt); if (mine || run.Host && Pilot < 0) { if (!mine) steer = Alone(); var want = new Vector3(steer.x * Aside, steer.y * Rises, 0f); want.x *= Soft(Off.x, want.x, -Wide, Wide); want.y *= Soft(Off.y, want.y, -Low, High); V = Vector3.Lerp(V, want, 1f - Mathf.Exp((mine ? -3.2f : -1.8f) * dt)); Off += V * dt; goal = Off; /* 0.5.5: whoever lets go of the rein leaves her where she is. Before, she was pulled to the middle for a third of a second */ }
            else { Off += V * dt; Off = Vector3.Lerp(Off, goal, 1f - Mathf.Exp(-5f * dt)); V *= Mathf.Exp(-1.5f * dt); } Off.x = Mathf.Clamp(Off.x, -Wide, Wide); Off.y = Mathf.Clamp(Off.y, -Low, High); Off.z = 0f; if (Rolls) Dist += Speed * dt;
            for (int i = Hoops.Count - 1; i >= 0; i--) { var h = Hoops[i]; h.Age += dt; if (h.S - Dist < -20f) Hoops.RemoveAt(i); } Hic(dt); Body(dt); if (!run.Quiet) Wind(dt);
        }
        /// <summary>Slower and slower before the edge of the window: nobody bumps into anything.</summary>
        static float Soft(float now, float v, float low, float high) { float left = v > 0f ? high - now : now - low; return Mathf.Clamp01(left / 2.2f); }

        /// <summary>One rein, two reins: she goes where the hand has gone since it closed. The hand with a gun shoots, the other one holds.</summary>
        bool Hands(PitSelf you, float dt)
        {
            if (Pilot >= 0 && Pilot != you.Index) { holds[0] = holds[1] = false; return false; } var bow = you.Tools.Tool as Tools.Bow; Vector3 pull = Vector3.zero; int n = 0; var seat = Seat(you.Index); for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; bool full = you.Tools.Held != null && (h == you.Main && bow == null || bow != null && (h == bow.BowHand || bow.Using)); var rel = hand.At - seat; if (!hand.Tracked || hand.Grip < .5f || full) { holds[h] = false; continue; } if (!holds[h]) { if (!hand.GripDown || Vector3.Distance(hand.At, Rein(h)) > Reach && Vector3.Distance(hand.At, Rein(1 - h)) > Reach) continue; holds[h] = true; held[h] = rel; nods = 1f; PitSelf.Buzz(h, .7f, .08f); run.Sound?.Play("rein_grab", hand.At, .8f); }
                pull += rel - held[h]; n++;
            }
            if (n == 0) { if (Pilot == you.Index && run.Host) free = Mathf.Max(free, .9f); return false; } pull /= n; float x = Dead(pull.x, .03f) / .2f, y = Dead(pull.y - Mathf.Min(0f, pull.z) * .5f, .035f) / .18f; steer = new Vector2(Mathf.Clamp(x, -1f, 1f), Mathf.Clamp(y, -1f, 1f)); if ((said -= dt) <= 0f) { said = .1f; Steered?.Invoke(Off, you); } return true;
        }
        float said; static float Dead(float v, float by) { return Mathf.Abs(v) < by ? 0f : v - Mathf.Sign(v) * by; }
        bool Puppet(PitBody b, float dt) { var p = b as PitPuppet; if (p == null || p.Pilot == null || Pilot >= 0 && Pilot != b.Index || b.Index > 0 && Pilot < 0) return false; Vector2 away; if (Dodges(b, p.Pilot.Skill, out away)) { steer = away; if ((said -= dt) <= 0f) { said = .1f; Steered?.Invoke(Off, b); } return true; } Hoop next = null; foreach (var h in Hoops) if (h.State == 0 && (next == null || h.S < next.S) && h.S > Dist) next = h; var to = next == null ? Vector2.zero : new Vector2(next.X, next.Y) - new Vector2(Off.x, Off.y); steer = Vector2.ClampMagnitude(to * (.25f + .5f * p.Pilot.Skill), 1f); if ((said -= dt) <= 0f) { said = .1f; Steered?.Invoke(Off, b); } return true; }

        object alarm; float alarmFor, sureFor; Vector2 sure; /* whoever steers away goes through with it */ /// <summary>Something comes at whoever sits here: which way is out? Seen a moment later than it could be, and not always.</summary>
        bool Dodges(PitBody b, float skill, out Vector2 way)
        {
            way = sure; if (run.Clock < sureFor && sureFor - run.Clock < 1f) return true; way = Vector2.zero; if (b == null) { foreach (var r in riders) if (r.Who.Standing) { b = r.Who; break; } if (b == null) return false; skill = .35f; } Vector3 away; object seen = run.Hazards.BurstFor(b, V, out away); if (seen == null) foreach (var f in run.Foes) { if (f.Dead || !(f.Brain is IAirFoe him)) continue; seen = him.Threat(b, V, out away); if (seen != null) break; }
            if (seen == null) foreach (var s in run.Shots.Live) { if (s.Friendly || s.Gone || s.Stuck) continue; var to = b.Chest - s.At; float time = to.magnitude / Mathf.Max(1f, s.V.magnitude); Vector3 on; if (time > 1.1f || Vector3.Dot(s.V, to) <= 0f || b.Miss(s.At, s.At + s.V * (time + .2f), out on) > 1.4f) continue; seen = s; var side = Vector3.ProjectOnPlane(to, s.V); away = side.sqrMagnitude > .03f ? side : Vector3.right * (Off.x > 0f ? -1f : 1f); break; }
            if (seen == null) { alarm = null; return false; } if (!seen.Equals(alarm)) { alarm = seen; alarmFor = run.Clock + .28f + (1f - skill) * .5f + (Mathf.Repeat(run.Clock * 7.31f, 1f) > .4f + .55f * skill ? 9f : 0f); } if (run.Clock < alarmFor) return false; way = new Vector2(away.x, away.y); if (way.sqrMagnitude < .01f) way = Vector2.up; way.Normalize(); if (Mathf.Abs(Off.x + way.x) > Wide - .5f) way.x = -way.x; sure = way; sureFor = run.Clock + .75f; return true;
        }

        /// <summary>First she swallows (half a second: whoever steers sees the ring close round what they look at), then it comes out.</summary>
        void Hic(float dt)
        {
            if (hicBy >= 0 && hicBy < run.Bodies.Count) { var eye = run.Bodies[hicBy]; look = eye.Look; } if (swallow < 0f) return; swallow += dt; var who = hicBy >= 0 && hicBy < run.Bodies.Count ? run.Bodies[hicBy] : null; if (who == null) { swallow = -1f; return; } if (!fired) marked = Look(who); if (swallow < .72f || fired) { if (swallow > 1.3f) swallow = -1f; return; }
            fired = true; Hiccups++; nods = 1.4f; var from = Mouth; if (!run.Quiet) { run.Fx.Burst(PitBit.Star, from, 10, 5f, .35f, .5f, Hiccup.Ink, 0f, Vector3.forward * 5f); run.Fx.Pop(PitBit.Ring, from, .4f, 2.6f, .3f, Hiccup.Ink); } if (!who.Owned) return;
            for (int i = 0; i < hicMany; i++) { var f = i == 0 ? marked : Another(from, i); var way = f != null ? Lead(f, from) : (who.Head + who.Look * 45f - from).normalized; if (i > 0 && f == null) way = Quaternion.Euler(0f, i == 1 ? -9f : 9f, 0f) * way; var s = run.Shots.Throw(Hiccup, from + way * .6f, way * Hiccup.Speed, who); run.Net?.ShotReturned(s); }
        }
        Vector3 Lead(PitFoe f, Vector3 from) { float t = Vector3.Distance(f.Middle, from) / Hiccup.Speed; return (f.Middle + f.Vel * Mathf.Min(t, 1.4f) - from).normalized; }
        PitFoe Look(PitBody who) { PitFoe best = null; float least = 16f; foreach (var f in run.Foes) { if (!f.Targetable) continue; var to = f.Middle - who.Head; float off = Vector3.Angle(who.Look, to) - Mathf.Atan2(f.Radius, to.magnitude) * Mathf.Rad2Deg + to.magnitude * .05f; if (off < least) { least = off; best = f; } } return best; }
        PitFoe Another(Vector3 from, int n) { int k = 0; foreach (var f in run.Foes) { if (!f.Targetable || f == marked || f.Middle.z < from.z + 2f || Vector3.Distance(f.Middle, from) > 60f) continue; if (++k == n) return f; } return null; }

        void Body(float dt)
        {
            nods = Mathf.MoveTowards(nods, 0f, dt * 2.5f); lean = Mathf.Lerp(lean, -V.x / Aside * 9f, 1f - Mathf.Exp(-3f * dt)); if (Rig != null) { var turn = Quaternion.Euler(-V.y / Rises * 4f, 0f, lean); var pivot = seats[0]; Rig.Root.SetPositionAndRotation(At + pivot - turn * pivot, turn); Rig.Light = Color.Lerp(Rig.Light, run.Floor.LightAt(At + Vector3.up * 2f), 1f - Mathf.Exp(-4f * dt)); Rig.LookAt = marked != null && !marked.Dead ? marked.Middle : Seat(0) + look * 30f; Rig.Step(dt); }
            for (int h = 0; h < 2; h++) { var s = straps[h]; if (s == null) continue; var at = Rein(h) + new Vector3(0f, .012f * Mathf.Sin(run.Clock * 3f + h), 0f); var me = Rider_(); if (me != null && holds[h]) at = me.Hands[h].At; Vector3 end; if (Rig == null || !Rig.TryPoint(h == 0 ? "rein1" : "rein2", out end)) end = Rein(h) + Vector3.forward * 2f; var d = end - at; float far = Mathf.Max(.2f, d.magnitude); s.Root.SetPositionAndRotation(at, Quaternion.LookRotation(d / far, Vector3.up)); s.Root.localScale = new Vector3(1f, 1f, far / .62f); s.Light = Rig != null ? Rig.Light : Color.white; s.Glow = Pilot < 0 ? 1.35f : 1f; s.Step(dt); }
        }
        PitSelf Rider_() { foreach (var r in riders) { var y = r.Who as PitSelf; if (y != null && r.Sits) return y; } return null; }
        float gust; /// <summary>Air that passes: one sees where it goes before she goes there.</summary>
        void Wind(float dt) { if (!Rolls || (gust -= dt) > 0f) return; gust = .05f; var eye = run.Eye; for (int i = 0; i < 2; i++) { var at = eye + new Vector3(run.Fx.R(-11f, 11f) + V.x * 1.2f, run.Fx.R(-6f, 7f) + V.y, run.Fx.R(8f, 26f)); if (Mathf.Abs(at.x - eye.x) < 2.4f && Mathf.Abs(at.y - eye.y) < 2f) continue; run.Fx.Line(at, at + new Vector3(-V.x * .12f, -V.y * .12f, -Speed * .2f), .02f, .28f, new Color(1f, .96f, .85f, .35f)); } }

        /// <summary>The rig of a test: the free hand on a rein, toward the next ring; the other one shoots.</summary>
        internal bool Job(PitSelf you, int hand, out Vector3 at, out float grip)
        {
            at = Rein(hand); grip = 1f; if (!Carries(you) || Pilot >= 0 && Pilot != you.Index) return false; if (!holds[hand]) { grip = Mathf.Repeat(run.Clock, .6f) < .3f ? 1f : 0f; return true; } Hoop next = null; foreach (var h in Hoops) if (h.State == 0 && h.S > Dist && (next == null || h.S < next.S)) next = h; var to = next == null ? -new Vector2(Off.x, Off.y) * .5f : new Vector2(next.X, next.Y) - new Vector2(Off.x, Off.y); at = Seat(you.Index) + held[hand] + new Vector3(Mathf.Clamp(to.x * .09f, -.24f, .24f), Mathf.Clamp(to.y * .09f, -.22f, .22f), 0f); return true;
        }

        static readonly Color gold = new Color(1f, .82f, .25f);
        void Draw(PitFx fx)
        {
            float beat = .5f + .5f * Mathf.Sin(run.Clock * 5f); var you = Rider_(); if (you != null && Pilot < 0 && you.Index == 0 || you != null && Pilot < 0 && run.Players > 1) for (int h = 0; h < 2; h++) { var at = Rein(h); Face(fx, at + (run.Eye - at).normalized * .06f, .065f + .015f * beat, PitBit.Ring, gold); }
            foreach (var h in Hoops)
            {
                float far = h.S - Dist; if (far > 95f || far < -3f) continue; var c = Place(h.S, h.X, h.Y + HoopUp); var ink = h.State == 1 ? Color.white : h.State == 2 ? new Color(.6f, .5f, .7f, .4f) : gold; float r = HoopWide * (h.State == 1 ? 1f + h.Age * 2.2f : 1f) * Mathf.Clamp01(h.Age * 2f + (h.State == 0 ? 0f : 1f)); if (h.State == 1) ink.a = Mathf.Clamp01(1f - h.Age * 2f); else if (h.State == 0) ink.a = Mathf.Clamp01((95f - far) / 20f); var x = Vector3.right; var y = Vector3.up; const int n = 18; float w = h.State == 0 ? .24f : .12f; for (int i = 0; i < n; i++) { float a = i * 2f * Mathf.PI / n, b = (i + 1) * 2f * Mathf.PI / n; Vector3 p = x * Mathf.Cos(a) + y * Mathf.Sin(a), q = x * Mathf.Cos(b) + y * Mathf.Sin(b); float k = (i + (int)(run.Clock * 9f)) % 3 == 0 ? 1.25f : .8f; var c2 = ink * k; c2.a = ink.a; fx.Fill(c + p * (r - w), c + p * (r + w), c + q * (r + w), c + q * (r - w), c2); }
                if (h.State == 0) { var s = Vector3.right * .5f; var g = c + Vector3.up * (r + .8f + .35f * beat); fx.Quad(g - s + Vector3.up * .4f, g - s - Vector3.up * .4f, g + s - Vector3.up * .4f, g + s + Vector3.up * .4f, PitBit.Chevron, ink); }
            }
            if (swallow < 0f || fired || hicBy < 0 || you == null || hicBy != you.Index) return; { float k = Mathf.Clamp01(swallow / .7f); var to = marked != null ? marked.Middle : you.Head + you.Look * 22f; float eye = Vector3.Distance(run.Eye, to), size = (marked != null ? Mathf.Max(marked.Radius * 1.3f, eye * .035f) : eye * .035f) * Mathf.Lerp(2.6f, 1f, k); var ink = Hiccup.Ink; ink.a = .4f + .6f * k; Face(fx, to + (run.Eye - to).normalized * Mathf.Min(1f, eye * .1f), size, PitBit.Ring, ink); }
        }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = run.Gaze * Vector3.right * wide; var u = run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        /// <summary>keep: she stays (somebody else has her model now).</summary>
        internal void Dispose(bool keep = false) { Dismount(); if (Now == this) Now = null; if (run.Fx != null) run.Fx.Extra -= Draw; foreach (var s in straps) s?.Dispose(); if (!keep) Rig?.Dispose(); Hoops.Clear(); }
    }
}
#endif
