#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>A yellow ring one can hook on. With a landing the feet end up there; without one you hang under it until you hook on to the next or let go. It may move (the fur of a giant).</summary>
    internal sealed class PitRing
    {
        internal int Id; internal Vector3 Home; internal Vector3? Land; internal float Yaw; internal bool On = true, Bare; /* Bare: somebody else draws it */ internal Func<Vector3> Where, Stand; /* Stand: feet on something that moves (a shoulder): one is carried along until one hooks on or lets go */ internal PitRig Rig; internal float Struck = 9f; internal bool Near; internal PitFoe Foe; internal Func<Vector3> Away; /* Away: on something big one hangs so far out of it (a giant: nobody wants to look into his fur) */ internal Func<Vector3> Front; /* Front: away from the middle of what one stands on (a shoulder) */
        internal Vector3 At { get { return Where == null ? Home : Where(); } }
        /// <summary>A ring between two roofs has a landing on each side: one comes down on the one farther away from where one started.</summary>
        internal Vector3[] Ends; internal Vector3? LandFor(Vector3 feet) { if (Ends == null || Ends.Length == 0) return Land; var best = Ends[0]; float most = -1f; foreach (var e in Ends) { float d = PitNav.Flat(e - feet).sqrMagnitude; if (d > most) { most = d; best = e; } } return best; }
        internal bool Lands { get { return Land.HasValue || Ends != null && Ends.Length > 0; } }
    }

    /// <summary>A foe whose brain has something the hook can take hold of: a car door, a hose, a rope.</summary>
    internal interface IPitHooked { /// <summary>Every machine: is there something to hook now, and where?</summary>
        bool Hook(out Vector3 at); /// <summary>Host: somebody did.</summary>
        void Hooked(PitBody by); }

    /// <summary>
    /// THE GRAPPLE of floor 9, the motion alone. The body flies an arc that rises first and then goes over the edge; it starts and ends softly, never faster than eleven meters a second, never turns you.
    /// Let go early and you fly on with what you had. It moves whoever asks: the real rig (EvaluatePitHook below) and the stand-ins of the lab.
    /// </summary>
    internal sealed class PitHook
    {
        internal const float Reach = 28f, FoeReach = 16f, Fast = 11f, Speeds = 13f, Slows = 8f, Touch = .9f, Flies = 70f; internal enum Phase { Idle, Out, Pull, Hang, Back }
        internal Phase Now; internal PitRing Ring; internal float Time, Speed; internal Vector3 Claw, Start; internal int Shots, Lands, Hangs, Drops, Blocked; PitRing held; /* the one left behind while the claw flies to the next: until it bites one hangs on here instead of falling a little and being jerked up again */ internal bool Owns { get { return Now == Phase.Pull || Now == Phase.Hang || Now == Phase.Out && held != null; } }
        internal Func<Collider, bool> Passes; Vector3 from, over, was; Vector3? land; float u, stuck; int tries; float rise; bool pressed;

        internal void Fire(PitRing ring, Vector3 hand) { held = Now == Phase.Hang ? Ring : null; aside = Now == Phase.Hang && Ring != null && Ring.Away != null ? Ring.Away().normalized : left; left = Vector3.zero; Ring = ring; Now = Phase.Out; Time = 0f; Claw = Start = hand; Shots++; }
        /// <summary>Lets go: whoever flies keeps flying.</summary>
        Vector3 left; internal void Drop() { held = null; if (Now == Phase.Idle) return; left = Now == Phase.Hang && Ring != null && Ring.Away != null ? Ring.Away().normalized : Vector3.zero; if (Owns) Drops++; Now = Phase.Idle; Ring = null; Time = 0f; }
        /// <summary>The claw in the air (true: it has just arrived).</summary>
        internal bool Throw(float dt, Vector3 hand) { Time += dt; var at = Ring.At; float far = Vector3.Distance(hand, at), k = Mathf.Clamp01(Time * Flies / Mathf.Max(3f, far)); Claw = Vector3.Lerp(hand, at, k); return k >= 1f; }
        internal void Pull(Vector3 feet, Vector3 speed) { held = null; Now = Phase.Pull; Time = 0f; tries = 0; rise = 0f; was = Ring.At; land = Ring.LandFor(feet); Plan(feet); var way = Way(0f).normalized; Speed = Mathf.Clamp(Vector3.Dot(speed, way), .3f, Fast); }
        void Plan(Vector3 feet) { from = feet; u = 0f; stuck = 0f; }
        /// <summary>With friends everybody has a place of their own on a ring one hangs on: left and right of the middle, three and four the same a little farther out. Nobody hangs inside a friend. Below zero: alone, in the middle. Call it every step.</summary>
        internal void Sit(int seat, float dt) { float s, f; Seat(seat, out s, out f); bool now = !Owns; side = now ? s : Mathf.MoveTowards(side, s, dt); farther = now ? f : Mathf.MoveTowards(farther, f, dt); } float side, farther;
        internal static void Seat(int seat, out float side, out float farther) { side = seat < 0 ? 0f : seat % 2 == 0 ? -.6f : .6f; farther = seat < 2 ? 0f : 1.2f; }
        internal static Vector3 Beside(PitRing ring, float side, float farther) { if (side == 0f && farther == 0f) return Vector3.zero; var front = ring.Away != null ? PitNav.Flat(ring.Away()).normalized : ring.Front != null ? ring.Front() : Quaternion.Euler(0f, ring.Yaw, 0f) * Vector3.forward; return Vector3.Cross(Vector3.up, front) * side + front * farther; }
        Vector3 To(float tall) { var at = Ring.At; if (land.HasValue) return land.Value + (at - Ring.Home) + Vector3.up * .05f; at += Beside(Ring, side, farther); if (Ring.Stand != null) return Ring.Stand() + at - Ring.At; if (Ring.Away != null) return at + Ring.Away() - Vector3.up * (tall + .15f); var back = PitNav.Flat(from - Ring.At); return at + (back.sqrMagnitude > .04f ? back.normalized * .55f : Vector3.zero) - Vector3.up * (tall + .3f); }
        void Bend(float tall) { var d = To(tall) - from; float flat = PitNav.Flat(d).magnitude; over = from + PitNav.Flat(d) * (d.y > 0f ? Mathf.Lerp(.5f, .22f, d.y / Mathf.Max(1f, flat)) : .5f) + Vector3.up * (Mathf.Max(0f, d.y) + (land.HasValue || Ring.Stand != null ? 2f : .6f) + .03f * flat + rise); if (Ring.Away != null) over += (Ring.Away().normalized + aside).normalized * (3.5f + .35f * d.magnitude); } Vector3 aside; /* from ring to ring on a giant the way goes round him, not through */
        Vector3 Curve(float k, Vector3 to) { return (1f - k) * (1f - k) * from + 2f * k * (1f - k) * over + k * k * to; }
        Vector3 Way(float k) { var to = To(last); Bend(last); return 2f * (1f - k) * (over - from) + 2f * k * (to - over); } float last = 1.65f;
        float Left(Vector3 to) { float sum = 0f; var p = Curve(u, to); for (int i = 1; i <= 8; i++) { var q = Curve(Mathf.Lerp(u, 1f, i / 8f), to); sum += (q - p).magnitude; p = q; } return sum; }

        /// <summary>One step of the body: where the feet are, how tall it is; the velocity it should have now.</summary>
        internal Vector3 Step(Vector3 feet, float tall, bool letGo, float dt)
        {
            if (Now == Phase.Out) { if (held == null) return Vector3.zero; var next = Ring; float flown = Time; var to9 = land; land = null; Ring = held; Now = Phase.Hang; var keeps = Step(feet, tall, letGo, dt); if (Now != Phase.Hang) return keeps; /* let go meanwhile */ was = Ring.At; Now = Phase.Out; Ring = next; Time = flown; land = to9; return keeps; }
            last = tall; Time += dt; dt = Mathf.Max(.001f, dt); var ring = Ring.At; var drift = (ring - was) / dt; was = ring; if (drift.sqrMagnitude > 400f) drift = Vector3.zero; bool press = letGo && !pressed; pressed = letGo;
            if (Now == Phase.Hang) { if (press) { Drop(); return Vector3.up * 1.5f + drift; } var goal = To(tall); return Vector3.ClampMagnitude((goal - feet) * 5f, 3f) + drift; }
            var to = To(tall); Bend(tall); float left = Left(to); Speed = Mathf.Min(Mathf.MoveTowards(Speed, Fast, Speeds * dt), Mathf.Sqrt(Touch * Touch + 2f * Slows * left)); Speed = Mathf.Max(.3f, Mathf.Min(Speed, Bends(to))); var lag = Curve(u, to) - feet;
            // Something is in the way: wait for the body, then try a higher arc, then let go. Nobody hangs on a rope that pulls them into a wall.
            if (lag.magnitude > .45f) { stuck += dt; if (stuck > .3f) { Blocked++; if (++tries > 3) { Drop(); return Vector3.zero; } rise += 1.3f; Plan(feet); Speed = 2f; Bend(tall); } } else { stuck = Mathf.Max(0f, stuck - dt); var way = 2f * (1f - u) * (over - from) + 2f * u * (to - over); u = Mathf.Min(1f, u + Speed * dt / Mathf.Max(.2f, way.magnitude)); }
            var v = Vector3.ClampMagnitude((Curve(u, to) - feet) / dt, Fast * 1.1f); if (u >= 1f && (to - feet).magnitude < .25f) { if (land.HasValue) { Lands++; Now = Phase.Idle; Ring = null; return Vector3.down * .4f; } Now = Phase.Hang; Hangs++; Time = 0f; pressed = true; } return v;
        }
        /// <summary>How fast one may go so that no bend of the arc presses harder than Presses, also the bends that come next.</summary>
        const float Presses = 11.5f; float Bends(Vector3 to) { float most = Fast, gone = 0f; var acc = 2f * (to - 2f * over + from); var prior = Curve(u, to); for (int i = 0; i <= 6; i++) { float k = Mathf.Lerp(u, 1f, i / 6f); var p = Curve(k, to); gone += (p - prior).magnitude; prior = p; var way = 2f * (1f - k) * (over - from) + 2f * k * (to - over); float m = way.magnitude; if (m < .2f) continue; float bend = Vector3.Cross(way, acc).magnitude / (m * m * m); if (bend < 1e-4f) continue; most = Mathf.Min(most, Mathf.Sqrt(Presses / bend + 2f * Slows * gone)); } return most; }
        /// <summary>The arc ahead, for the eye: k from 0 to 1.</summary>
        internal Vector3 Path(PitRing ring, Vector3 feet, float tall, float k) { var r = Ring; var f = from; var l = land; float b = rise; var side = aside; if (Now == Phase.Hang && r != null && r.Away != null) aside = r.Away().normalized; Ring = ring; land = ring.LandFor(feet); from = feet; rise = 0f; Bend(tall); var p = Curve(k, To(tall)); Ring = r; from = f; land = l; rise = b; aside = side; return p; }
    }

    /// <summary>All rings of the room, on every machine; which one a hand points at; ropes of friends.</summary>
    internal sealed class PitRings
    {
        internal readonly List<PitRing> All = new List<PitRing>(); readonly PitRun run; internal PitRings(PitRun run) { this.run = run; for (int i = 0; i < ropes.Length; i++) ropes[i] = new Rope(); }
        /// <summary>What does not stop somebody on a rope: the giant they climb (PitTrain.cs). null: everything does.</summary>
        internal Func<Collider, bool> Passes;
        internal sealed class Rope { public int Ring = -1; public PitFoe Foe; public float Time = 9f, Far; public Vector3 At; public bool Holds; } readonly Rope[] ropes = new Rope[4];
        internal PitRing Add(int id, Vector3 at, Vector3? land, float yaw, bool bare = false) { var r = new PitRing { Id = id, Home = at, Land = land, Yaw = yaw, Bare = bare }; All.Add(r); if (!bare && !run.Quiet) { var m = run.Prop("hookring"); if (m != null) { r.Rig = new PitRig(m, run.Stage, "Ring " + id); r.Rig.Root.SetPositionAndRotation(at - (r.Rig.Point("hook") - r.Rig.Root.position), Quaternion.Euler(0f, yaw, 0f)); r.Rig.Root.position += at - r.Rig.Point("hook"); r.Rig.Light = run.Floor.LightAt(at); } } return r; }
        /// <summary>hook1 with land1, hook2 with land2 and so on, out of the marks of a room; or ring1, ring2 ..., whose landings the story knows (PitScript.Ends9).</summary>
        internal void FromMarks(int room, int from = 1, int to = 99) { for (int i = from; i <= to; i++) { Vector3 at, land; float yaw, y; if (!run.Floor.Mark(room, "hook" + i, out at, out yaw) && !run.Floor.Mark(room, "ring" + i, out at, out yaw)) { if (i > 40) break; continue; } if (Find(i) != null) continue; var ends = run.Script == null ? null : run.Script.Ends9(i); Add(i, at, ends == null && run.Floor.Mark(room, "land" + i, out land, out y) ? land : (Vector3?)null, yaw).Ends = ends; } }
        internal PitRing Find(int id) { foreach (var r in All) if (r.Id == id) return r; return null; }
        internal void Clear() { foreach (var r in All) r.Rig?.Dispose(); All.Clear(); foreach (var r in ropes) { r.Ring = -1; r.Foe = null; r.Time = 9f; } }
        /// <summary>What a hand points at: the ring nearest to its line, generously (12 degrees), what the eyes look at counts a little too. The one already chosen stays chosen a while.</summary>
        internal PitRing Aim(Vector3 from, Vector3 way, Vector3 look, PitRing keep, PitRing not, Vector3 body)
        {
            bool fur = Passes != null; /* on a giant that breathes and shakes one aims less exactly */ PitRing best = null; float least = fur ? 19f : 12f; foreach (var r in All) { r.Near = false; if (!r.On || r == not) continue; var d = r.At - from; float far = d.magnitude; if (far > PitHook.Reach || far < 1.2f) continue; if (r.Lands && not == null && (r.LandFor(body).Value + r.At - r.Home - body).magnitude < 1.4f) continue; /* one stands there already */ r.Near = true; float a = Vector3.Angle(way, d) - Mathf.Atan2(.45f, far) * Mathf.Rad2Deg; if (a > (fur ? 24f : 16f)) continue; a = Mathf.Max(0f, a) + .12f * Vector3.Angle(look, d) - (r == keep ? 2.5f : 0f); if (a < least && Sees(from, r.At)) { least = a; best = r; } }
            foreach (var f in run.Foes) { if (f.Dead) continue; var h = f.Brain as IPitHooked; Vector3 at; if (h == null || !h.Hook(out at)) continue; var d = at - from; float far = d.magnitude; if (far > PitHook.FoeReach || far < .8f) continue; float a = Mathf.Max(0f, Vector3.Angle(way, d) - Mathf.Atan2(.6f, far) * Mathf.Rad2Deg) + .12f * Vector3.Angle(look, d) - (keep != null && keep.Foe == f ? 2.5f : 0f); if (a >= least || !Sees(from, at)) continue; least = a; best = keep != null && keep.Foe == f ? keep : Of(f); } return best;
        }
        // ---- 0.5.5: no ring needed. Any roof one can stand on, any wall one can hang on, as far as the rope goes
        internal const int Loose = 500; readonly PitRing loose = new PitRing { Id = Loose, Bare = true };
        /// <summary>Where the hook would bite if there is no ring in that direction. On a flat place, or on a wall with an edge not far above, one comes down standing; on any other wall one hangs. Never outside the room. null: nothing there. The same object every time: Keep makes one that stays.</summary>
        internal PitRing Anywhere(Vector3 from, Vector3 way, Vector3 feet)
        {
            var script = run.Script; int room = script == null ? -1 : script.RoomNow; RaycastHit hit; if (room < 0 || !script.HooksAnywhere || !Physics.Raycast(from, way, out hit, PitHook.Reach, run.Floor.Mask, QueryTriggerInteraction.Ignore) || run.Floor.Left(hit.collider) || !run.Floor.Near(room, hit.point, .3f)) return null; Vector3? land = null; var n = hit.normal;
            if (n.y > .75f) { if (!Stands(room, hit.point)) return null; land = hit.point; }
            else
            {
                var flat = PitNav.Flat(n); if (flat.sqrMagnitude > .1f) { flat.Normalize(); RaycastHit top; for (int i = 0; i < 4 && land == null; i++) { var over = hit.point - flat * .55f + Vector3.up * (1.2f + 1.9f * i); if (Physics.CheckSphere(over, .12f, run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue; if (Physics.Raycast(over, Vector3.down, out top, i == 0 ? 1.4f : 2.1f, run.Floor.Mask, QueryTriggerInteraction.Ignore) && top.normal.y > .75f && Stands(room, top.point)) land = top.point; } }
            }
            if (land.HasValue ? (land.Value - feet).magnitude < 2.5f : hit.distance < 3f) return null; loose.Land = land; loose.Home = hit.point + n * (land.HasValue ? .05f : .3f); loose.Yaw = PitNav.Flat(n).sqrMagnitude > .01f ? Mathf.Atan2(n.x, n.z) * Mathf.Rad2Deg : 0f; loose.Near = true; return loose;
        }
        bool Stands(int room, Vector3 at) { return run.Floor.Near(room, at + Vector3.up, 0f) && !Physics.CheckCapsule(at + Vector3.up * .5f, at + Vector3.up * 1.5f, .26f, run.Floor.Mask, QueryTriggerInteraction.Ignore); }
        internal PitRing Keep(PitRing r) { return r != loose ? r : new PitRing { Id = Loose, Bare = true, Home = r.Home, Land = r.Land, Yaw = r.Yaw }; }
        /// <summary>The last half meter does not count: a ring hangs on something.</summary>
        internal bool Sees(Vector3 from, Vector3 at) { var d = at - from; float far = d.magnitude; return far < .7f || run.Floor.Clear(from, at - d / far * .6f); }
        internal static PitRing Of(PitFoe f) { return new PitRing { Id = -1 - f.Id, Foe = f, Bare = true, Where = () => { Vector3 at; var h = f.Brain as IPitHooked; return h != null && !f.Dead && h.Hook(out at) ? at : f.Middle; } }; }
        /// <summary>A friend threw the hook (ring, or below zero a foe), or let go (999).</summary>
        internal void Heard(int who, int ring, Vector3 at) { if (who < 0 || who >= ropes.Length) return; var r = ropes[who]; if (ring == 999) { r.Holds = false; r.Time = Mathf.Max(r.Time, 0f); return; } r.Ring = ring; r.Foe = ring < 0 ? run.Find(-1 - ring) : null; r.At = at; r.Time = 0f; r.Holds = true; var to = Find(ring); if (to != null) to.Struck = -.15f; }
        /// <summary>The ring a friend hangs on (null: none).</summary>
        internal PitRing RingOf(int who) { return who < 0 || who >= ropes.Length || !ropes[who].Holds || ropes[who].Time < .4f && ropes[who].Ring <= 100 ? null : Find(ropes[who].Ring); }
        internal void Step(float dt)
        {
            for (int i = 0; i < ropes.Length; i++) { var r = ropes[i]; r.Time += dt; if (r.Foe != null && r.Time > .5f || r.Time > 14f && r.Ring <= 100 /* on a giant one stays longer, and says when it is over */) r.Holds = false; }
            if (run.Quiet) return; foreach (var r in All) { float before = r.Struck; r.Struck += dt; if (r.Rig == null) continue; if (before < 0f && r.Struck >= 0f) { r.Rig.Play("hit"); run.Sound.Play("hook_clack", r.At, .7f); } if (r.Where != null) r.Rig.Root.position += r.At - r.Rig.Point("hook"); r.Rig.SetBase(r.Near && r.On ? "glow" : "idle", .25f); r.Rig.Glow = r.Near && r.On ? 1.5f : .8f; r.Rig.Step(dt, 0f, false); }
        }
        static readonly Color gold = new Color(1f, .82f, .2f);
        internal void Draw(PitFx fx)
        {
            float beat = run.Score == null ? 0f : 1f - (float)(run.Score.Beat - Math.Floor(run.Score.Beat)); foreach (var r in All) { if (!r.On) continue; var at = r.At; float far = Vector3.Distance(at, run.Eye); if (far > 70f) continue; float s = Mathf.Clamp(far * .035f, .42f, 1.5f) * (1f + (r.Near ? .14f * beat : 0f)); var x = run.Gaze * Vector3.right * s; var y = run.Gaze * Vector3.up * s; var ink = gold; ink.a = r.Near ? .9f : .32f; fx.Quad(at - x - y, at - x + y, at + x + y, at + x - y, PitBit.Ring, ink); }
            for (int i = 0; i < ropes.Length && i < run.Bodies.Count; i++) { var r = ropes[i]; var b = run.Bodies[i]; if (!r.Holds || b.Owned && b is PitSelf || !b.Here) continue; var ring = Find(r.Ring); Vector3 to = ring != null ? ring.At : r.Foe != null && !r.Foe.Dead ? Of(r.Foe).At : r.At, hand = b.Chest + Vector3.Cross(Vector3.up, b.Look).normalized * -.25f + b.Look * .3f; float span = Vector3.Distance(hand, to); if (r.Ring == Loose && span > PitHook.Reach + 12f) { r.Holds = false; continue; } /* no rope is that long: the word that it is over got lost */ float k = Mathf.Clamp01(r.Time * PitHook.Flies / Mathf.Max(3f, span)); Line(fx, hand, Vector3.Lerp(hand, to, k), k < 1f ? .5f : .06f, run.Eye, run.Clock); if (ring != null && ring.Lands && r.Time > .6f && b.Velocity.magnitude < 1.5f && b.Feet.y < ring.At.y - 2f) r.Holds = false; }
        }
        /// <summary>A rope: loose on its way out, tight when it pulls.</summary>
        internal static void Line(PitFx fx, Vector3 a, Vector3 b, float loose, Vector3 eye, float clock)
        {
            const int n = 9; var d = b - a; var side = Vector3.Cross(d, Vector3.up); side = side.sqrMagnitude < 1e-4f ? Vector3.right : side.normalized; var p = a; Color32 dark = new Color(.42f, .26f, .05f), light = new Color(1f, .8f, .22f); for (int i = 1; i <= n; i++) { float k = i / (float)n, w = Mathf.Sin(k * Mathf.PI) * loose; var q = a + d * k + Vector3.down * (w * .45f) + side * (Mathf.Sin(k * 14f + clock * 34f) * w * .35f); fx.Cord(p, q, .03f, dark, eye); fx.Cord(p, q, .017f, light, eye); p = q; }
        }
    }

    internal sealed partial class PitRun { PitRings rings; internal PitRings Rings { get { if (rings == null) { rings = new PitRings(this); if (!Quiet) Fx.Extra += rings.Draw; } return rings; } } internal bool AnyRings { get { return rings != null && rings.All.Count > 0; } } internal const int WordHooked = 40; }

    internal abstract partial class PitScript
    {
        /// <summary>Every machine: the rings of this room are there (hook1.. with land1..), from number a to number b. 0: gone.</summary>
        protected void Rings(int from = 1, int to = 99) { Tell("f9rings", from, to); }
        /// <summary>For the test players: hook on to this ring now. null: go on foot.</summary>
        internal virtual PitRing PilotRing(PitBody b) { return null; }
        /// <summary>Every machine: where one comes down from ring i of this room (feet, on the floor): one place, or one on each side. null: the mark land_i, or one hangs under it.</summary>
        internal virtual Vector3[] Ends9(int ring) { return null; }
        /// <summary>0.5.5: the hook holds on any wall and any roof, not only on the yellow rings.</summary>
        internal virtual bool HooksAnywhere { get { return false; } }
        /// <summary>This hand holds something of the story (a plug): the hook waits.</summary>
        internal virtual bool Full9(int hand) { return false; }
        void Hooks(string word, int a, int b, Vector3 v) { if (word == "f9rings") { Run.Rings.Clear(); if (a > 0 && RoomNow >= 0) Run.Rings.FromMarks(RoomNow, a, b); } else if (word == "f9hook") Run.Rings.Heard(a, b, v); else if (word == "back" || word == "room") { if (Run.AnyRings) Run.Rings.Clear(); } }
    }

    internal abstract partial class PitBrain { /// <summary>Host: the hook of a player took hold of this foe.</summary>
        internal void HookedBy(PitBody from) { var h = this as IPitHooked; Vector3 at; if (h != null && !Me.Dead && h.Hook(out at)) h.Hooked(from); } }

    internal sealed partial class PitSelf
    {
        PitHook hook; PitRing aimed; PitRig hookRig, claw; float hookAir, hookTick, streaks; bool hookSays; Action<PitFx> ropes; internal PitHook Hooks { get { return hook; } } internal PitRing Aimed { get { return aimed; } } bool hookRests; bool loose9; /* where it goes is no ring */
        /// <summary>0.5.5: the wheel puts the hook away and takes it out again, like the shield.</summary>
        internal bool HasHook { get { return Run.Script != null && Run.Script.Has(PitPowers.Hook); } } internal bool HookAway { get; private set; }
        internal void PutHook() { HookAway = !HookAway; Tools.Tell9(HookAway ? "HOOK PUT AWAY" : "HOOK IN YOUR HAND", HookAway ? "THE WHEEL BRINGS IT BACK" : ""); Buzz(1 - Main, .6f, .06f); }
        /// <summary>The hook lies in the hand right now: that trigger is not for the map.</summary>
        internal bool HookReady { get { return hook != null && !hookRests; } }
        /// <summary>The free hand holds the yellow hook: point, pull the trigger, fly. Runs before the swimmer; the rig does the moving.</summary>
        void Grapple(float dt)
        {
            var script = Run.Script; bool can = HasHook && !HookAway; if (!can) { if (hook != null) { if (script != null && (hookSays || hook.Now != PitHook.Phase.Idle)) Script9(999, Feet); /* friends would go on seeing the rope */ hookSays = loose9 = false; landed9 = 0; Unhook(); } return; } var rig = Loop.Rig; if (hook == null) { hook = new PitHook(); ropes = DrawHook; if (!Run.Quiet) Run.Fx.Extra += ropes; } rig.PitHooks = hook; hook.Passes = Run.Rings.Passes; hook.Sit(Run.Players > 1 ? Index : -1, dt); int h = 1 - Main; var hand = Hands[h]; hookAir = rig.Supported ? 0f : hookAir + dt;
            bool busy = script.Full9(h) || Tools.Tool != null && Tools.Tool.BothHands || hand.Grip > .6f && (hand.At - Hands[Main].At).magnitude < .4f; /* both hands on something */ hookRests = busy; Hold9(h, hand, !busy && !Down && !Loop.TacticalMapOpen /* it would lie on the sheet (0.5.1) */, dt); hookTick -= dt; if (hook.Now == PitHook.Phase.Back && (hook.Time += dt) > .18f) hook.Drop();
            var next = Down || busy || Loop.TacticalMapOpen ? null : Run.Rings.Aim(hand.At, hand.Forward, Look, aimed, hook.Owns ? hook.Ring : null, Feet); if (next == null && !Down && !busy && !Loop.TacticalMapOpen && (hand.TriggerDown || hand.At.y > Chest.y - .4f && Vector3.Angle(Look, hand.Forward) < 55f)) next = Run.Rings.Anywhere(hand.At, hand.Forward, Feet); if (next != aimed) { if (next != null && next.Id != PitRings.Loose && hookTick <= 0f) { hookTick = .12f; Buzz(h, .3f, .03f); } aimed = next; }
            if (hand.TriggerDown && !Down && !busy) { if (aimed != null && hook.Now != PitHook.Phase.Out) { Send(aimed, hand); return; } if (aimed == null && hook.Now == PitHook.Phase.Hang) Away9(); else if (aimed == null && hook.Now == PitHook.Phase.Idle && !Run.Quiet && !Loop.TacticalMapOpen /* that pull was for the map (0.5.1) */) { Run.Sound.Play("hook_miss", hand.At, .5f); hookRig?.Play("back"); } }
            switch (hook.Now)
            {
                case PitHook.Phase.Out: if (hook.Ring.Foe != null && hook.Ring.Foe.Dead) { hook.Drop(); break; } if (!hook.Throw(dt, hand.At)) break; hook.Ring.Struck = 0f; Buzz(h, .9f, .06f); if (hook.Ring.Foe != null) { var f = hook.Ring.Foe; if (!Run.Quiet) { Run.Sound.Play("hook_clack", hook.Ring.At, 1f); Run.Fx.Hit(hook.Ring.At, .5f, new Color(1f, .85f, .25f)); } if (Run.Host) f.Brain.HookedBy(this); else Run.Net?.Word(f, PitRun.WordHooked); hook.Now = PitHook.Phase.Back; hook.Time = 0f; hookRig?.Play("back"); break; } hook.Ring.Rig?.Play("hit"); if (!Run.Quiet) { Run.Sound.Play("hook_clack", hook.Ring.At, 1f); Run.Sound.Play("hook_pull", hand.At, .8f); Run.Fx.Pop(PitBit.Star, hook.Ring.At, .3f, 1.4f, .2f, Color.white); } hook.Pull(Feet, Velocity); hookSays = true; break;
                case PitHook.Phase.Pull: if (hand.TriggerUp && hook.Time > .1f && !Down) { Away9(); break; } if ((int)(Run.Clock * 11f) != (int)((Run.Clock - dt) * 11f)) Buzz(h, .16f, .02f); if (Run.Quiet) break; for (streaks += dt * (Velocity.magnitude - 3f) * 5f; streaks > 1f; streaks -= 1f) { var v = Velocity; if (v.sqrMagnitude < 9f) { streaks = 0f; break; } var at = Head + v.normalized * 2.6f + Run.Fx.Sphere() * 2.2f; if ((at - Head - v.normalized * 2.6f).magnitude > 1.1f) Run.Fx.Line(at + v * .1f, at - v * .06f, .02f, .22f, new Color(1f, .93f, .7f, .4f)); } break;
                case PitHook.Phase.Hang: if (Down) Away9(); break;
            }
            if (hook.Lands != landed9) { landed9 = hook.Lands; Buzz(0, .3f, .05f); Buzz(1, .3f, .05f); hookSays = false; if (loose9) { loose9 = false; Script9(999, Feet); } /* friends know the end of a rope only from a ring */ if (!Run.Quiet) { Run.Sound.Play("hook_land", Feet, .8f); Run.Fx.Dust(Feet, .35f, new Color(.9f, .85f, .95f, .6f)); hookRig?.Play("back"); } }
            if (hookSays && !hook.Owns) { hookSays = false; Script9(999, Feet); hookRig?.Play("back"); }
        }
        int landed9; void Script9(int ring, Vector3 at) { if (Run.Bodies.Count > 1) Run.Script.Request("f9hook", ring, at, "", this); }
        void Send(PitRing to, PitHand hand) { to = Run.Rings.Keep(to); loose9 = to.Id == PitRings.Loose; if (hook.Now == PitHook.Phase.Pull) hook.Drop(); hook.Fire(to, hand.At); Buzz(1 - Main, .7f, .06f); Script9(to.Id, to.At); if (Run.Quiet) return; Run.Sound.Play("hook_fire", hand.At, .9f); hookRig?.Play("fire"); }
        /// <summary>Lets go in the middle of it.</summary>
        void Away9() { hook.Drop(); hookSays = false; Script9(999, Feet); if (Run.Quiet) return; Run.Sound.Play("hook_miss", Hands[1 - Main].At, .4f); hookRig?.Play("back"); }
        void Unhook() { hook.Drop(); Loop.Rig.PitHooks = null; if (ropes != null) Run.Fx.Extra -= ropes; ropes = null; hook = null; aimed = null; hookRig?.Dispose(); claw?.Dispose(); hookRig = claw = null; }
        /// <summary>The thing itself in the free hand, and its claw in the air.</summary>
        void Hold9(int h, PitHand hand, bool shown, float dt)
        {
            if (Run.Quiet) return; if (hookRig == null) { var m = Run.Prop("grapple"); if (m == null) return; hookRig = new PitRig(m, Run.Stage, "Tool hook"); var c = Run.Prop("claw"); if (c != null) claw = new PitRig(c, Run.Stage, "Tool claw"); } var root = hookRig.Root.gameObject; if (root.activeSelf != shown) root.SetActive(shown); bool out_ = hook.Now != PitHook.Phase.Idle; if (claw != null && claw.Root.gameObject.activeSelf != out_) claw.Root.gameObject.SetActive(out_); var light = Color.Lerp(Run.Floor.LightAt(hand.At), Color.white, .3f);
            if (shown) { hookRig.Root.SetPositionAndRotation(hand.At, hand.Turn); hookRig.Light = light; hookRig.Hide("claw", out_); hookRig.SetBase(hook.Owns ? "pull" : out_ ? "out" : "idle"); hookRig.Glow = aimed != null ? 1.5f : 1f; hookRig.Step(dt, 0f, true); } if (claw == null || !out_) return; var at = ClawAt; var way = at - hand.At; claw.Root.SetPositionAndRotation(at, way.sqrMagnitude > .01f ? Quaternion.LookRotation(way) : hand.Turn); claw.Light = light; claw.Step(dt, 0f, true);
        }
        Vector3 Tip9 { get { var hand = Hands[1 - Main]; return hookRig != null && hookRig.Root.gameObject.activeSelf ? hookRig.Point("tip") : hand.At + hand.Forward * .1f; } }
        Vector3 ClawAt { get { return hook.Now == PitHook.Phase.Out ? hook.Claw : hook.Now == PitHook.Phase.Back ? Vector3.Lerp(hook.Ring == null ? Tip9 : hook.Ring.At, Tip9, hook.Time / .18f) : hook.Ring == null ? Tip9 : hook.Ring.At; } }
        void DrawHook(PitFx fx)
        {
            if (hook == null) return; if (hook.Now != PitHook.Phase.Idle && hook.Ring != null) PitRings.Line(fx, Tip9, ClawAt, hook.Now == PitHook.Phase.Out ? .45f : hook.Now == PitHook.Phase.Back ? .3f : .04f, Run.Eye, Run.Clock); if (aimed == null || hook.Now == PitHook.Phase.Out || Down) return;
            // Where it would go: dots along the arc, a star on the ring, a circle where the feet come down.
            float beat = .5f + .5f * Mathf.Sin(Run.Clock * 9f); var gold = new Color(1f, .86f, .3f); var at = aimed.At; float far = Vector3.Distance(at, Run.Eye), s = Mathf.Clamp(far * .05f, .45f, 1.5f) * (1f + .12f * beat); var x = Run.Gaze * Vector3.right; var y = Run.Gaze * Vector3.up; bool any9 = aimed.Id == PitRings.Loose; if (any9) { s *= .55f; gold.a = .8f; } fx.Quad(at - x * s - y * s, at - x * s + y * s, at + x * s + y * s, at + x * s - y * s, any9 ? PitBit.Ring : PitBit.Star, gold); if (aimed.Foe != null) return;
            float tall = Mathf.Max(.6f, Head.y - Feet.y); if (!any9) /* the dots only for a ring: a wall is everywhere, and they would never go away */ for (int i = 0; i < 14; i++) { float k = Mathf.Repeat((i + Run.Clock * 1.6f) / 14f, 1f); var p = hook.Path(aimed, Feet, tall, k) + Vector3.up * (tall * .55f); float w = Mathf.Clamp(Vector3.Distance(p, Run.Eye) * .012f, .012f, .11f); if ((p - Run.Eye).magnitude < 1.1f) continue; fx.Quad(p - x * w - y * w, p - x * w + y * w, p + x * w + y * w, p + x * w - y * w, PitBit.Disc, new Color(1f, .86f, .3f, .85f * Mathf.Sin(k * Mathf.PI))); }
            var ends = aimed.LandFor(Feet); if (!ends.HasValue) return; var land = ends.Value + at - aimed.Home + Vector3.up * .05f; float r = .62f + .06f * beat; fx.Quad(land + new Vector3(-r, 0, -r), land + new Vector3(-r, 0, r), land + new Vector3(r, 0, r), land + new Vector3(r, 0, -r), PitBit.Ring, gold);
        }
    }
}

namespace Ashfall.Integration.Playable
{
    using Ashfall.Core; using Ashfall.Modules.Player; using Ashfall.Integration.Playable.Speed.Pit;
    public sealed partial class R23VRRig
    {
        /// <summary>THE PIT, floor 9: the grapple moves the body (PitHook.cs). Same door into the motion as the swimmer's, same careful sweep. null: no hook here.</summary>
        internal PitHook PitHooks; bool hooking; internal bool Hooked { get { return PitHooks != null && PitHooks.Owns; } }
        bool EvaluatePitHook(InputFrame frame, float dt, out Vector3 delta, out Vector3 velocity)
        {
            delta = velocity = Vector3.zero; hooking = false; var s = PitHooks; if (HeadCollision != null) HeadCollision.PitPasses = s == null ? null : s.Passes; if (s == null || !s.Owns) return false; if (CarrierActive || Riding || SourceGhostMotion || GameplayBlocked || MenuLocomotion || !frame.Tracked || HeadCollision == null || !HeadCollision.Ready || !UseSourceHeadHull) { s.Drop(); return false; }
            hooking = true; swimming = false; if (frame.Paused) return true; velocity = s.Step(transform.position, Mathf.Clamp(Head.transform.position.y - transform.position.y, .5f, 2.2f), frame.Jump, dt); delta = velocity * dt; if (Climbing != null) Climbing.ResetMotion(); return true;
        }
        bool AcceptPitHook(Vector3 physical, float dt) { if (!hooking) return false; hooking = false; motor.SetVelocity(F(physical / Mathf.Max(.0001f, dt))); grounded = !PitHooks.Owns && FeetOnFloor(transform.position); return true; }
    }
}
#endif
