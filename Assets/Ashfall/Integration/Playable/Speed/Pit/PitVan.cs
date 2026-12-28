#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// THE VAN DRIVES (0.5.0, floor 7). It stands still and the road comes: nobody is turned, nothing tilts, the strongest thing one feels is a lane change. A real wheel (one hand is enough), the trigger of a hand that holds it is the pedal; it rolls by itself, too, and when nobody steers, ROADIE does.
    /// The host rolls it (Dist, X) and says so five times a second; the machine of whoever holds the wheel says how it is turned. Things on the road and foes on the hood ask Place where they are.
    /// </summary>
    internal sealed class PitVan
    {
        internal const float Slow = 9f, Fast = 15f; const float Rim = .23f, Most = 100f; /// <summary>From the middle of the floor to the front of the hood, to its side, from lane to lane (its marks say so), how far it may go to the side.</summary>
        internal readonly float Nose, Side = 1.4f, Wide, Half, Sideways;
        internal sealed class Thing { public int Id; public float S, X, Y, Yaw, Wide = 1f, Fly = -1f; public string Kind; public PitRig Rig; public bool Passed; }
        readonly PitRun run; internal readonly Vector3 Origin; readonly Quaternion q; readonly Vector3 ahead, right; Vector3 hub; Quaternion wheelTurn = Quaternion.identity; PitRig wheel, wiper; readonly bool[] holds = new bool[2]; readonly Vector3[] held = new Vector3[2]; float angle, gas, told, spin; internal readonly List<Thing> Things = new List<Thing>(); int nextThing = 1; float free = 9f, bumped, wiped = 9f, lastX; Vector3 stalk; bool stalkSpent;
        internal float Dist, X, Speed, Steer, Rattle; internal int Driver = -1, Bumps, Wipes, Lanes; internal bool Rolls; /// <summary>Host: how fast it goes at most; the last meters.</summary>
        internal float Limit = 1f;
        /// <summary>From the machine of a driver to the host: turn of the wheel (-1 to 1) and the pedal. From any machine: the wipers.</summary>
        internal Action<float, float, PitBody> Turned; internal Action<PitBody> Wipe; /// <summary>Host: what everybody has to know: word, number, number, where.</summary>
        internal Action<string, int, int, Vector3, string> Tell; internal Action<Thing> Hit; internal readonly PitFoe[] Hood = new PitFoe[3]; internal readonly Vector3[] Seats; readonly Vector3[] feet;

        /// <summary>origin: the road under the middle of the van. The wheel looks at the driver.</summary>
        internal PitVan(PitRun run, Vector3 origin, float yaw, float lanes, Vector3 wheelAt, Vector3 stalkAt, Vector3[] hood, Vector3[] feet)
        {
            this.run = run; Origin = origin; q = Quaternion.Euler(0f, yaw, 0f); ahead = q * Vector3.forward; right = q * Vector3.right; hub = wheelAt; stalk = stalkAt; Seats = hood; Wide = lanes; Half = lanes * 1.35f; Sideways = lanes * 1.05f; Nose = Vector3.Dot(hood[1] - origin, ahead) + .55f; this.feet = feet; wheelTurn = Quaternion.Euler(-22f, yaw + 180f, 0f); var m = run.Quiet ? null : run.Prop("vanwheel"); if (m != null) { wheel = new PitRig(m, run.Stage, "Van wheel"); wheel.Root.SetPositionAndRotation(hub, wheelTurn); } if (!run.Quiet) run.Fx.Extra += Draw;
        }
        /// <summary>Where something stands that is s meters down the road and x meters right of its middle.</summary>
        internal Vector3 Place(float s, float x, float y = 0f) { return Origin + ahead * (s - Dist) + right * (x - X) + Vector3.up * y; }
        internal Vector3 Behind { get { return -ahead; } } internal Vector3 Back { get { return ahead * -Speed + right * -((X - lastX) / Mathf.Max(.001f, step)); } } float step = .03f;
        /// <summary>Somebody sits on the hood (every machine sees that by itself).</summary>
        internal bool Dirty { get { foreach (var f in run.Foes) if (!f.Dead && f.Kind == "fan") foreach (var s in Seats) if ((f.Pos - s).sqrMagnitude < .5f) return true; return false; } }
        internal float Lane(int i) { return (i - 2) * Wide; }

        // ---------------------------------------------------------------- the host

        internal void Roll() { Rolls = true; Speed = 3f; }
        /// <summary>A machine says how the wheel is turned.</summary>
        internal void Heard(float steer, float pedal, PitBody from) { Steer = Mathf.Clamp(steer, -1f, 1f); gas = pedal; Driver = from == null ? -1 : from.Index; free = 0f; }
        internal Thing Put(string kind, float s, float x, float yaw = 0f, float wide = 1f, float y = 0f) { int id = nextThing++; Tell?.Invoke("f7road", id, Mathf.RoundToInt(yaw) * 100 + Mathf.RoundToInt(wide * 20f), new Vector3(x, y, s), kind); return Things.Count > 0 ? Things[Things.Count - 1] : null; }
        /// <summary>Which lane is free the longest: ROADIE and the test players look at it.</summary>
        internal float Clearest(float look = 42f) { float best = X, most = -1f; for (int i = 1; i <= 3; i++) { float x = Lane(i), room = look; foreach (var t in Things) if (t.Fly < 0f && t.S - Dist > -1f && t.S - Dist < look && Mathf.Abs(t.X - x) < t.Wide + Side + .5f) room = Mathf.Min(room, t.S - Dist); room -= Mathf.Abs(x - X) * 5.4f / Wide; if (room > most) { most = room; best = x; } } return best; }
        void Host(float dt)
        {
            if (!Rolls) return; free += dt; if (free > 2.2f) { Driver = -1; gas = .3f; Steer = Mathf.MoveTowards(Steer, Mathf.Clamp((Clearest() - X) * 2.4f / Wide, -.75f, .75f), dt * 2.5f); }
            bumped = Mathf.Max(0f, bumped - dt); Speed = Mathf.MoveTowards(Speed, Mathf.Lerp(Slow, Fast, gas) * Limit * (bumped > 0f ? .5f : 1f), dt * (bumped > 0f ? 14f : 5f)); foreach (var t in Things) { if (t.Passed || t.Fly >= 0f) continue; float rel = t.S - Dist; if (rel < -1f) t.Passed = true; if (rel < Nose && rel > -1f && Mathf.Abs(t.X - X) < t.Wide + Side) { t.Passed = true; Bumps++; bumped = .8f; Tell?.Invoke("f7bump", t.Id, 0, Vector3.zero, ""); } }
            if ((told -= dt) <= 0f) { told = .2f; Tell?.Invoke("f7van", Mathf.RoundToInt(Steer * 1000f), Driver, new Vector3(X, Speed, Dist), ""); }
        }

        // ---------------------------------------------------------------- every machine

        internal bool Hears(string word, int a, int b, Vector3 v, string text)
        {
            switch (word)
            {
                case "f7van": if (!run.Host) { Steer = a / 1000f; Driver = b; Speed = v.y; if (Mathf.Abs(v.z - Dist) > 6f) { Dist = v.z; X = v.x; } else { Dist = Mathf.Lerp(Dist, v.z, .35f); X = Mathf.Lerp(X, v.x, .35f); } Rolls = true; } return true;
                case "f7road": { var t = new Thing { Id = a, Kind = text, S = v.z, X = v.x, Y = v.y, Yaw = Mathf.Floor(b / 100f), Wide = (b - Mathf.Floor(b / 100f) * 100f) / 20f }; var m = run.Quiet ? null : run.Prop(text); if (m != null) { t.Rig = new PitRig(m, run.Stage, "Road " + a); } Things.Add(t); return true; }
                case "f7bump": foreach (var t in Things) if (t.Id == a) { t.Fly = 0f; t.Passed = true; Rattle = 1f; Hit?.Invoke(t); if (run.Quiet) break; run.Sound.Play("van_bump", Place(t.S, t.X, 1f), 1f); run.Boom(Place(Dist + Nose, t.X, 1f), 1f, new Color(1f, .7f, .3f), "thump"); } return true;
                case "f7wipe": Wipes++; wiped = 0f; if (!run.Quiet) run.Sound.Play("van_wiper", stalk, 1f); if (run.Host) for (int i = 0; i < Hood.Length; i++) { var f = Hood[i]; if (f == null || f.Dead) { Hood[i] = null; continue; } Hood[i] = null; run.Kill(f, a, right * (i % 2 == 0 ? 7f : -7f) + Vector3.up * 3f); } return true;
            }
            return false;
        }
        internal void Step(float dt)
        {
            step = dt; lastX = X; if (run.Host) Host(dt); if (Rolls) { X = Mathf.Clamp(X + Steer * Sideways * dt * Mathf.Clamp01(Speed / Slow), -Half, Half); Dist += Speed * dt; }
            wiped += dt; Rattle = Mathf.MoveTowards(Rattle, 0f, dt * 2f); float side = X - lastX; if (side != 0f) foreach (var s in run.Shots.Live) if (!s.Friendly) s.At -= right * side;
            for (int i = Things.Count - 1; i >= 0; i--) { var t = Things[i]; if (t.Fly >= 0f) t.Fly += dt; if (t.S - Dist < -40f || t.Fly > 1.6f) { t.Rig?.Dispose(); Things.RemoveAt(i); continue; } if (t.Rig == null) continue; var at = Place(t.S, t.X, t.Y); var turn = q * Quaternion.Euler(0f, t.Yaw, 0f); if (t.Fly >= 0f) { float k = t.Fly; at = Place(t.S, t.X, t.Y) + ahead * (Speed * 1.35f * k) + right * ((t.X >= X ? 5f : -5f) * k) + Vector3.up * (6f * k - 7f * k * k); turn *= Quaternion.Euler(300f * k, 120f * k, 0f); } t.Rig.Root.SetPositionAndRotation(at, turn); t.Rig.Light = run.Floor.LightAt(Origin + Vector3.up * 1.5f + ahead * 4f); t.Rig.Step(dt); }
            foreach (var b in run.Bodies) if (b.Owned && b.Standing) { if (b is PitSelf you) Hands(you, dt); else Puppet(b, dt); } else if (b is PitSelf off) Stand(off, false); angle = Mathf.Lerp(angle, Driver >= 0 && (holds[0] || holds[1]) ? angle : Steer * Most, 1f - Mathf.Exp(-8f * dt)); if (wheel != null) { wheel.Root.SetPositionAndRotation(hub + Vector3.up * (.01f * Rattle * Mathf.Sin(run.Clock * 80f)), wheelTurn * Quaternion.Euler(0f, 0f, angle)); wheel.Light = run.Floor.LightAt(hub); wheel.Glow = Driver < 0 ? 1.4f : .7f; wheel.Step(dt); }
        }
        /// <summary>0.5.3: with a hand on the wheel the stick walks nobody away from it; let go, and you may walk to the ammunition in the back.</summary>
        static readonly Func<PitSelf, Vector3> Stands = y => new Vector3(0f, y.Feet.y - y.Run.OnFloor(y.Feet + Vector3.up * .3f).y > .06f ? -2f : 0f, 0f); static void Stand(PitSelf you, bool on) { if (on) { if (you.Ride == null) you.Ride = Stands; } else if (you.Ride == Stands) you.Ride = null; }
        /// <summary>One hand or two on the rim: the wheel goes the way they go. Let go, and it turns back by itself.</summary>
        void Hands(PitSelf you, float dt)
        {
            var axis = wheelTurn * Vector3.forward; bool any = false; float pedal = 0f, moved = 0f; int n = 0; for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; bool armed = you.Tools.Held != null && h == you.Main; var rel = hand.At - hub; if (h != you.Main && you.Loop.Gameplay.SupportHandOccupied && (Mathf.Abs(Vector3.ProjectOnPlane(rel, axis).magnitude - Rim) > .1f || Mathf.Abs(Vector3.Dot(rel, axis)) > .12f)) { holds[h] = false; continue; } /* 0.5.3: this hand holds the gun, not the wheel */ if (hand.Grip < .5f || rel.magnitude > (holds[h] ? .75f : .42f) || armed && !holds[h] && rel.magnitude > .3f) { holds[h] = false; continue; } if (!holds[h]) { holds[h] = true; held[h] = rel; PitSelf.Buzz(h, .5f, .06f); }
                any = true; if (!armed) pedal = Mathf.Max(pedal, hand.Trigger); Vector3 a = Vector3.ProjectOnPlane(held[h], axis), c = Vector3.ProjectOnPlane(rel, axis); held[h] = rel; if (a.magnitude < .05f || c.magnitude < .05f) continue; float turn = Vector3.SignedAngle(a, c, axis); if (Mathf.Abs(turn) > 60f) continue; moved += turn; n++;
            }
            Stand(you, any); if (n > 0) moved /= n; if (any) { angle = Mathf.Clamp(angle + moved, -Most, Most); float s = Mathf.Abs(angle) < 6f ? 0f : angle / 75f; spin += Mathf.Abs(moved); if (spin > 24f) { spin = 0f; for (int h = 0; h < 2; h++) if (holds[h]) PitSelf.Buzz(h, .2f, .02f); } Say(Mathf.Clamp(s, -1f, 1f), pedal, you, dt); }
            // The stalk of the wipers: a tap is enough.
            bool near = false; for (int h = 0; h < 2; h++) if (Vector3.Distance(you.Hands[h].At, stalk) < .16f || you.Hands[h].GripDown && Vector3.Distance(you.Hands[h].At, stalk) < .4f) { near = true; if (!stalkSpent && wiped > .8f) { stalkSpent = true; PitSelf.Buzz(h, .8f, .08f); Wipe?.Invoke(you); } } if (!near) stalkSpent = false;
        }
        float said; void Say(float steer, float pedal, PitBody who, float dt) { if ((said -= dt) > 0f) return; said = .1f; Turned?.Invoke(steer, pedal, who); }
        /// <summary>A puppet steers with its own eyes: late, and not always to the best lane.</summary>
        void Puppet(PitBody b, float dt) { var p = b as PitPuppet; if (p == null || p.Pilot == null || !Rolls || Driver >= 0 && Driver != b.Index) return; if (Vector3.Distance(b.Chest, hub) > 1.6f) return; aim -= dt; if (aim <= 0f) { aim = .35f + (1f - p.Pilot.Skill) * .6f; goal = Clearest(12f + 22f * p.Pilot.Skill); } Say(Mathf.Clamp((goal - X) * 3f / Wide, -1f, 1f), .6f, b, dt); if (Dirty && wiped > 3.5f - 1.5f * p.Pilot.Skill) Wipe?.Invoke(b); } float aim, goal;
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip, float[] trigger) { if (Vector3.Distance(you.Chest, hub) > 1.7f) return false; int h = 1 - you.Main; float want = Mathf.Clamp((Clearest() - X) * 200f / Wide, -75f, 75f); float a = (want + 180f) * Mathf.Deg2Rad; if (Dirty && Mathf.Repeat(clock, 2f) < .5f) { at[h] = stalk; grip[h] = 0f; return true; } at[you.Main] = hub + wheelTurn * new Vector3(Rim, 0f, -.2f); grip[you.Main] = 0f; at[h] = hub + wheelTurn * new Vector3(-Mathf.Sin(a) * Rim, Mathf.Cos(a) * Rim, 0f); grip[h] = 1f; trigger[h] = .6f; return true; }

        static readonly Color gold = new Color(1f, .82f, .25f);
        void Draw(PitFx fx)
        {
            float beat = .5f + .5f * Mathf.Sin(run.Clock * 5f); if (Driver < 0) { Vector3 r = wheelTurn * Vector3.right * (.3f + .02f * beat), u = wheelTurn * Vector3.up * (.3f + .02f * beat), c = hub + wheelTurn * Vector3.forward * .04f; fx.Quad(c - r - u, c - r + u, c + r + u, c + r - u, PitBit.Ring, gold); }
            bool dirty = Dirty; { Vector3 r = q * Vector3.right * (dirty ? .13f + .03f * beat : .07f), u = Vector3.up * (dirty ? .13f + .03f * beat : .07f); fx.Quad(stalk - r - u, stalk - r + u, stalk + r + u, stalk + r - u, PitBit.Disc, gold); if (dirty) { r *= 1.7f; u *= 1.7f; fx.Quad(stalk - r - u, stalk - r + u, stalk + r + u, stalk + r - u, PitBit.Ring, gold); } }
            if (wiped < .7f) { float k = Mathf.Sin(Mathf.Clamp01(wiped / .7f) * Mathf.PI); foreach (var foot in feet) { float a = Mathf.Lerp(-75f, 75f, k) * Mathf.Deg2Rad; var tip = foot + right * (Mathf.Sin(a) * 1.05f) + Vector3.up * (Mathf.Cos(a) * 1.05f); fx.Cord(foot, tip, .035f, new Color(.05f, .04f, .08f, 1f), run.Eye); } }
        }
        internal void Dispose() { foreach (var b in run.Bodies) if (b is PitSelf you) Stand(you, false); if (run.Fx != null) run.Fx.Extra -= Draw; wheel?.Dispose(); foreach (var t in Things) t.Rig?.Dispose(); Things.Clear(); }
    }
}
#endif
