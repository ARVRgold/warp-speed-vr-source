#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// Something that runs without moving anybody: the night train, the glass lift, the window cleaner's lift of floor 9. The car stands still, the city comes to it in strips that go round and round.
    /// Way: where the car goes. Every machine runs it by itself; the host says how fast (word f9run) and once a second how far, so all see the same house at the same time.
    /// </summary>
    internal sealed class PitTrain
    {
        readonly PitRun run; readonly Transform[][] parts; readonly Vector3[][] homes; readonly Renderer[][] seen; readonly float[] at; readonly float round, first; internal readonly Vector3 Way; internal readonly bool Turns; internal float Dist, Speed, Goal, Gains = 1.6f, Side, SideGoal; internal Vector3 Aside; float sideways; readonly List<Pass> passing = new List<Pass>(); float told; bool shown = true;
        /// <summary>Something that hangs, stands or flies out there and comes by once: it moves with the city.</summary>
        internal sealed class Pass { public Transform Root; public PitRig Rig; public PitFoe Foe; public Vector3 Home; public float From; public bool Gone; }
        internal List<Pass> Passing { get { return passing; } }
        /// <param name="rooms">the strips: rooms of pit.json that are only pictures ("part")</param><param name="long_">length of one strip along the way (0: measured)</param><param name="turns">false: one long piece that passes once</param><param name="past">how far behind its first place a strip may go before it comes in again at the front (below 0: one length)</param>
        internal PitTrain(PitRun run, string[] rooms, float long_, Vector3 way, bool turns = true, float past = -1f)
        {
            this.run = run; Way = way.normalized; Turns = turns; Aside = Vector3.Cross(Vector3.up, Way); if (Aside.sqrMagnitude < .01f) Aside = Vector3.right; Aside.Normalize(); var all = new List<Transform[]>(); var looks = new List<Renderer[]>(); foreach (string id in rooms) { var r = run.Floor.Find(id); if (r == null || run.Floor.Scene == null) continue; var some = new List<Transform>(); foreach (int c in r.Chunks) { var t = run.Floor.Scene.TrackChunk(c); if (t != null) some.Add(t); } if (some.Count == 0) continue; all.Add(some.ToArray()); looks.Add(r.Renderers ?? new Renderer[0]); }
            parts = all.ToArray(); seen = looks.ToArray(); homes = new Vector3[parts.Length][]; at = new float[parts.Length]; float low = float.PositiveInfinity, high = float.NegativeInfinity; for (int i = 0; i < parts.Length; i++) { homes[i] = new Vector3[parts[i].Length]; for (int k = 0; k < parts[i].Length; k++) homes[i][k] = parts[i][k].position; float a = float.PositiveInfinity, b = float.NegativeInfinity; foreach (var r in seen[i]) { if (r == null) continue; var o = r.bounds; float m = Vector3.Dot(o.center, Way), e = Mathf.Abs(Way.x) * o.extents.x + Mathf.Abs(Way.y) * o.extents.y + Mathf.Abs(Way.z) * o.extents.z; a = Mathf.Min(a, m - e); b = Mathf.Max(b, m + e); } if (float.IsInfinity(a)) a = b = Vector3.Dot(homes[i][0], Way); at[i] = (a + b) * .5f; low = Mathf.Min(low, a); high = Mathf.Max(high, b); }
            // What sticks out of a strip must not shift the seams: the middles stand one length apart.
            if (long_ <= 0f) long_ = Mathf.Max(1f, high - low) / Mathf.Max(1, parts.Length); if (parts.Length > 1) { float least = float.PositiveInfinity; foreach (float m in at) least = Mathf.Min(least, m); for (int i = 0; i < at.Length; i++) at[i] = least + Mathf.Round((at[i] - least) / long_) * long_; low = least; } else if (parts.Length == 1) low = at[0]; first = parts.Length == 0 ? 0f : low - (past < 0f ? long_ : past); round = Mathf.Max(1f, long_ * parts.Length);
        }
        /// <summary>Pictures on or off (a train that stands in the station does not show the night outside).</summary>
        internal void Show(bool on) { if (shown == on) return; shown = on; foreach (var list in seen) foreach (var r in list) if (r != null) r.forceRenderingOff = !on; }
        internal int Strips { get { return parts.Length; } } internal float Round { get { return round; } }
        internal void Go(float speed, float gains = 1.6f) { Goal = speed; Gains = gains; } internal bool Stopped { get { return Speed < .05f && Goal < .05f; } }
        /// <summary>How long until it stands, braking as it does; how far it goes meanwhile.</summary>
        internal float BrakesIn { get { return Speed * Speed / (2f * Gains); } }
        internal void Step(float dt)
        {
            Speed = Mathf.MoveTowards(Speed, Goal, Gains * dt); Dist += Speed * dt; { float want = Mathf.Clamp((SideGoal - Side) * 1.6f, -2.6f, 2.6f); sideways = Mathf.MoveTowards(sideways, want, 3.2f * dt); Side += sideways * dt; } /* softly: somebody sits at the window */ var side = Aside * -Side;
            for (int i = 0; i < parts.Length; i++) { float shift = -Dist; if (Turns) shift = Mathf.Repeat(at[i] - Dist - first, round) + first - at[i]; var by = Way * shift + side; for (int k = 0; k < parts[i].Length; k++) if (parts[i][k] != null) parts[i][k].position = homes[i][k] + by; }
            for (int i = passing.Count - 1; i >= 0; i--) { var p = passing[i]; if (p.Foe != null && p.Foe.Dead || p.Rig == null && p.Foe == null && p.Root == null) { passing.RemoveAt(i); continue; } var now = p.Home - Way * (Dist - p.From) + side; if (p.Foe != null) { if (run.Host) p.Foe.Pos = now; } else if (p.Rig != null) p.Rig.Root.position = now; else p.Root.position = now; if (Vector3.Dot(now - p.Home, Way) < -round - 40f) { p.Rig?.Dispose(); p.Gone = true; passing.RemoveAt(i); } }
        }
        /// <summary>Where a place of the car is on the way (the city's own numbers): to put something out there so that it arrives in so many meters.</summary>
        internal Pass Bring(PitRig rig, Vector3 place, float ahead) { var p = new Pass { Rig = rig, Home = place + Way * ahead, From = Dist }; passing.Add(p); rig.Root.position = p.Home; return p; }
        internal Pass Bring(PitFoe foe, Vector3 place, float ahead) { var p = new Pass { Foe = foe, Home = place + Way * ahead, From = Dist }; passing.Add(p); return p; }
        /// <summary>Host: does the friends' city still stand where ours does? Once a second is enough.</summary>
        internal bool Tells(float dt) { if ((told -= dt) > 0f) return false; told = 1f; return true; }
        internal void Heard(float goal, float gains, float dist, float side) { Goal = goal; Gains = gains; SideGoal = side; if (Mathf.Abs(dist - Dist) > .4f) Dist = Mathf.Abs(dist - Dist) > 6f ? dist : Mathf.Lerp(Dist, dist, .4f); }
        internal void Dispose() { Show(true); for (int i = 0; i < parts.Length; i++) for (int k = 0; k < parts[i].Length; k++) if (parts[i][k] != null) parts[i][k].position = homes[i][k]; foreach (var p in passing) p.Rig?.Dispose(); passing.Clear(); }
    }

    internal abstract partial class PitScript
    {
        /// <summary>Who can be climbed right now (null: nobody).</summary>
        internal PitGiant Giant; /// <summary>Is this body (or anybody) hanging on him?</summary>
        internal bool On9(PitBrain who, int index) { return Giant != null && Giant.Foe == who.Me && index >= 0 && index < Run.Bodies.Count && Giant.Has(Run.Bodies[index]); } internal bool Among(PitBrain who) { if (Giant == null || Giant.Foe != who.Me) return false; foreach (var b in Run.Bodies) if (b.Standing && Giant.Has(b)) return true; return false; }
        /// <summary>Every machine: he shakes himself. Whoever does not hold on falls off.</summary>
        internal virtual void Shaken9(PitFoe f) { if (Giant == null || Giant.Foe != f) return; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Giant.Has(b) && !Holds9(b)) Giant.Off(b); }
        /// <summary>Host: his hand has closed there; whoever is still in it is set down somewhere safe.</summary>
        internal virtual void Fetched9(PitFoe f, Vector3 at, float near) { }
        protected virtual bool Holds9(PitBody b) { var you = b as PitSelf; return you == null || you.Hands[1 - you.Main].Trigger > .5f || you.Hands[0].Grip > .5f || you.Hands[1].Grip > .5f; }
    }

    /// <summary>
    /// Somebody so big that one climbs on him: rings of the grapple on the bones of his fur (hook1.. of his model), places to sit (perch1..). They move with him, and whoever hangs on them goes along.
    /// </summary>
    internal sealed class PitGiant
    {
        internal readonly PitFoe Foe; readonly PitRun run; internal readonly List<PitRing> Rings = new List<PitRing>(), Perches = new List<PitRing>(); const int First = 100;
        internal PitGiant(PitRun run, PitFoe foe)
        {
            this.run = run; Foe = foe; for (int i = 1; i <= 24; i++) { string name = "hook" + i; if (!foe.Rig.Model.Points.ContainsKey(name)) break; var r = run.Rings.Add(First + i, foe.Rig.Point(name), null, 0f, true); var last = r.Home; r.Where = () => { if (foe.Rig.Root != null) last = foe.Rig.Point(name); return last; }; /* he may be gone a moment before his rings */ int ring = i; var out9 = Vector3.back * 2.4f; r.Away = () => out9 = Out(ring, out9); Rings.Add(r); }
            for (int i = 1; i <= 9; i++) { string name = "perch" + i; if (!foe.Rig.Model.Points.ContainsKey(name)) break; var r = run.Rings.Add(First + 50 + i, foe.Rig.Point(name) + Vector3.up * 2.2f, null, 0f, true); var last = r.Home; r.Where = () => { if (foe.Rig.Root != null) last = foe.Rig.Point(name) + Vector3.up * 2.2f; return last; }; r.Stand = () => r.At - Vector3.up * 2.2f; r.Front = () => { var root = foe.Rig.Root; return root == null ? Vector3.right : Vector3.Dot(r.At - root.position, root.right) < 0f ? -root.right : root.right; }; Perches.Add(r); } Show(false); run.Rings.Passes = Mine;
        }
        /// <summary>Where one hangs, seen from each ring: degrees (0 = the way he looks) and meters. Measured on his real skin in all poses of the climb (v050/floor9/code/fur_best.py): the eyes stay 1.5 to 2.3 m out of the fur, and so do the arcs from ring to ring.</summary>
        static readonly float[] Hangs = { 180, 2.8f, 230, 4.8f, 255, 4.8f, 205, 2.4f, 180, 2.4f, 180, 3.4f, 180, 2.4f, 195, 2.8f, 135, 2.8f, 120, 4.8f, 165, 3.4f, 135, 2.8f, 45, 3.4f, 180, 2.4f, 255, 2.4f, 190, 2.4f, 135, 3.4f };
        Vector3 Out(int ring, Vector3 before) { var root = Foe.Rig.Root; int k = (ring - 1) * 2; return root == null || k + 1 >= Hangs.Length ? before : root.TransformVector(Quaternion.Euler(0f, Hangs[k], 0f) * Vector3.forward * Hangs[k + 1]); }
        /// <summary>A real head and body bump into whatever can be hit (the stand-ins of the lab do not): on the way up he would be a wall in front of every second ring.</summary>
        bool Mine(Collider c) { PitRun.Shape s; return c.gameObject.layer == Bots.R24CombatLayers.Combat && run.Owners.TryGetValue(c, out s) && s.Foe == Foe; }
        internal void Show(bool on) { foreach (var r in Rings) r.On = on && r.Id != First + 13; /* the one on his head hangs above the ceiling of the room (71 m): nobody gets there */ foreach (var r in Perches) r.On = on; }
        /// <summary>Who hangs on him, or sits on his shoulder.</summary>
        internal bool Has(PitBody b) { var you = b as PitSelf; if (you != null) return you.Hooks != null && you.Hooks.Owns && On(you.Hooks.Ring); if (b is PitMirror) return On(run.Rings.RingOf(b.Index)); /* a friend: his rope says it */ var p = b as PitPuppet; return p != null && p.Pilot != null && p.Pilot.Rope != null && p.Pilot.Rope.Owns && On(p.Pilot.Rope.Ring); }
        bool On(PitRing r) { return r != null && r.Id > First && r.Id < First + 80; }
        internal PitRing Of(PitBody b) { var you = b as PitSelf; if (you != null) return you.Hooks == null || !you.Hooks.Owns ? null : you.Hooks.Ring; if (b is PitMirror) return run.Rings.RingOf(b.Index); var p = b as PitPuppet; return p == null || p.Pilot == null || p.Pilot.Rope == null || !p.Pilot.Rope.Owns ? null : p.Pilot.Rope.Ring; }
        /// <summary>The way up goes from 1 to 7 and from there straight to 14 (his bow tie, 4 m above 7). 8 to 12 on his shoulders are for getting away from his hand, 15 to 17 close wide gaps.</summary>
        const int Goal = 14, Last = 7;
        /// <summary>The next ring up from here: the lowest one of the way that is near enough; hanging on one, the one after it. null: he is there.</summary>
        internal PitRing Up(Vector3 from, PitRing now)
        {
            int at = now == null ? 0 : Rings.IndexOf(now) + 1; if (at == Goal) return null; float reach = PitHook.Reach - 2f; if (at > 0 && at < Last && Rings.Count > at && Rings[at].On && Vector3.Distance(Rings[at].At, from) < reach) return Rings[at]; PitRing best = null; float least = 1e9f; var goal = Rings.Count >= Goal ? Rings[Goal - 1].At : from + Vector3.up * 20f;
            for (int i = 0; i < Rings.Count; i++) { var r = Rings[i]; if (!r.On || r == now) continue; var p = r.At; float far = Vector3.Distance(p, from); if (far > reach) continue; if (now != null && Vector3.Distance(p, goal) > Vector3.Distance(now.At, goal) - .8f) continue; float score = now == null ? far + i * .8f + (i >= Goal ? 9f : 0f) : Vector3.Distance(p, goal); if (score < least) { least = score; best = r; } } return best;
        }
        /// <summary>He shakes himself: everybody on him lets go.</summary>
        internal void Off(PitBody b) { var you = b as PitSelf; if (you != null) you.Hooks?.Drop(); else { var p = b as PitPuppet; p?.Pilot?.Rope?.Drop(); } }
        internal void Dispose() { run.Rings.Passes = null; foreach (var r in Rings) run.Rings.All.Remove(r); foreach (var r in Perches) run.Rings.All.Remove(r); Rings.Clear(); Perches.Clear(); }
    }
}
#endif
