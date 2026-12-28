#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What rolls and flies on this floor: the cart in the mine, ASHLEY's canyon, the way home. Nobody is moved: the tunnel and the canyon come, in pieces of sixty meters that follow each other in any order.</summary>
    internal sealed partial class HeavyMedieval
    {
        sealed class Land { public Transform[] All; public Vector3[] Home; public Renderer[] Seen; public bool Strip; } readonly Dictionary<string, Land> lands = new Dictionary<string, Land>(); const float Piece = 60f;
        Land Part(string id, bool strip) { Land l; if (lands.TryGetValue(id, out l)) return l; var r = Run.Floor == null || Run.Floor.Scene == null ? null : Run.Floor.Find(id); if (r == null) return null; var all = new List<Transform>(); foreach (int c in r.Chunks) { var t = Run.Floor.Scene.TrackChunk(c); if (t != null) all.Add(t); } l = new Land { All = all.ToArray(), Home = new Vector3[all.Count], Seen = r.Renderers ?? new Renderer[0], Strip = strip }; for (int i = 0; i < all.Count; i++) l.Home[i] = all[i].position; lands[id] = l; return l; }
        /// <summary>A mark in the piece that is the p-th on the way, given as if that piece lay in the room itself.</summary>
        Vector3 InPiece(int p, int last, string mark) { Vector3 at; float yaw; var ids = Here == "05" ? mine : canyon; int i = p < 1 || p >= last ? -1 : Index(ids[(p - 1) % 3]); return i >= 0 && Run.Floor.Mark(i, mark, out at, out yaw) ? at : Mark(mark); }
        static void Put_(Land l, Vector3 by) { for (int i = 0; i < l.All.Length; i++) if (l.All[i] != null) l.All[i].position = l.Home[i] + by; }
        /// <summary>The pieces belong to no room, so the floor never draws them by itself: they are switched on here.</summary>
        static void See(Land l, bool seen) { foreach (var r in l.Seen) if (r != null) { if (l.Strip) r.enabled = seen; else r.forceRenderingOff = !seen; } }
        static readonly string[] mine = { "t05a", "t05b", "t05c" }, canyon = { "t08a", "t08b", "t08c" }; static readonly float[] mineX = { 125f, 161f, 197f }, canyonX = { 110f, 190f, -100f }; string moving;
        /// <summary>The room itself is where the ride begins and, `last` pieces later, where it ends; between them the three pieces go round.</summary>
        void Shift(string room, float dist, int last, float past)
        {
            if (Run.Floor == null) return; if (room == null) { if (moving == null) return; foreach (var l in lands.Values) { Put_(l, Vector3.zero); See(l, !l.Strip); } Frames(Index(moving), Vector3.zero); Run.Items.CarryBack(); moving = null; return; } moving = room; var ids = room == "05" ? mine : canyon; var xs = room == "05" ? mineX : canyonX; var own = Part(room, false);
            if (own != null) { bool end = dist > last * Piece * .5f; float z = end ? last * Piece - dist : -dist; Put_(own, new Vector3(0f, 0f, z)); bool near = Mathf.Abs(z) < 200f; See(own, near); var by = new Vector3(0f, near ? 0f : -400f, z); Frames(Index(room), by); Run.Items.Carry(Index(room), by); } int first = Mathf.Max(1, Mathf.CeilToInt((dist - past) / Piece)); for (int i = 0; i < 3; i++) { var l = Part(ids[i], true); if (l == null) continue; int p = first; while ((p - 1) % 3 != i) p++; bool seen = p < last; Put_(l, new Vector3(-xs[i], 0f, Piece * p - dist)); See(l, seen); }
        }

        /// <summary>0.5.3: the doors of a room that rolls away go with it; they stood beside the cart all the way.</summary>
        void Frames(int room, Vector3 by) { foreach (var d in Run.Floor.Doors) if (d.A == room || d.B == room) { if (d.Rig != null && d.Rig.Root != null) d.Rig.Root.position = d.At + by; if (d.Solid != null) d.Solid.transform.position = d.At + by; } }

        // ---------------------------------------------------------------- the cart

        /// <summary>Two carts on one track: ours stands still, theirs comes closer or stays behind.</summary>
        sealed class Cart { public float Dist, Speed, Limit = 1f, Gap = 60f, GapTo = 60f, Told, Jolt, Whirr; public int Last; public bool Rolls; public PitRig Mine, Theirs; public Vector3 At, Behind; internal float Total { get { return Last * Piece + 30f; } } }
        Cart cart; const float CartPace = 8f; internal bool Rolling { get { return cart != null && cart.Rolls; } }
        void MakeCart(int last)
        {
            NoCart(); cart = new Cart { Last = last, At = Place("cart1") }; cart.Behind = cart.At; var c = cart; float floor = Place("seat1").y - .42f; var seats = (Place("seat1") + Place("seat4")) * .5f; seats.y = floor; Box(seats + Vector3.down * .15f, 0f, new Vector3(1.9f, .3f, 2.6f)); foreach (int s in new[] { -1, 1 }) { Box(seats + new Vector3(s * .92f, .3f, 0f), 0f, new Vector3(.14f, .62f, 2.6f)); Box(seats + new Vector3(0f, .3f, s * 1.3f), 0f, new Vector3(1.9f, .62f, .14f)); } cabin = seats; /* walls nobody sees, low enough to shoot over */
            RealmBrain.Path = (s, x, y) => c.At + new Vector3(x, y, s - c.Dist); RealmBrain.Went = () => c.Dist; Points.Track = s => new Vector3(0f, 0f, s - c.Dist); ShortFuse.Cart = () => c.At + Vector3.back * c.Gap; foreach (var b in Run.Bodies) if (b.Owned && !b.Down) Seat(b); if (Run.Quiet) return; var m = Run.Prop("minecart"); if (m == null) return; cart.Mine = new PitRig(m, Run.Stage, "Our cart"); cart.Mine.Root.SetPositionAndRotation(cart.At, Quaternion.identity); cart.Mine.SetBase("roll"); cart.Theirs = new PitRig(m, Run.Stage, "Their cart", 1); cart.Theirs.SetBase("roll");
        }
        void NoCart() { if (cart == null) return; cart.Mine?.Dispose(); cart.Theirs?.Dispose(); cart = null; RealmBrain.Path = null; RealmBrain.Went = null; Points.Track = null; ShortFuse.Cart = null; Shift(null, 0f, 0, 0f); }
        /// <summary>0.5.3: the lever stands between the two benches, in reach of all four, as high as a chest. On the right wall nobody ever saw it.</summary>
        const float LeverTall = 1.22f; Vector3 Lever { get { return Mark("cart1") + new Vector3(0f, .56f + .88f * LeverTall, -.22f); } }
        /// <summary>What a dwarf loses on the ride jumps into the cart instead of hanging in the air beside it.</summary>
        void Loot(float dt) { foreach (var i in Run.Items.All) { if (i.Gone || !i.Falls || Run.Items.Carried(i)) continue; var to = cabin + new Vector3((i.Id * 37 % 10 - 4.5f) * .11f, .12f, (i.Id * 53 % 10 - 4.5f) * .17f); float far = PitNav.Flat(to - i.At).magnitude; i.V = Vector3.zero; if (far > .02f || Mathf.Abs(i.At.y - to.y) > .02f) i.At = Vector3.MoveTowards(i.At, to + Vector3.up * Mathf.Min(1.2f, far * .5f), dt * 9f); } }
        Vector3 cabin; Vector3 SeatOf(PitBody b) { var at = Place("seat" + (b.Index % 4 + 1)); at.y = cabin.y; return at; } void Seat(PitBody b) { b.Place(SeatOf(b) + Vector3.up * .05f, 0f); }
        void Carting(float dt)
        {
            var c = cart; if (c == null) return; if (Run.Host && c.Rolls) { float left = c.Total - c.Dist; float want = CartPace * c.Limit * Mathf.Clamp(Mathf.Sqrt(Mathf.Max(0f, left) / 14f), .06f, 1f); c.Speed = Mathf.MoveTowards(c.Speed, want, dt * (want < c.Speed ? 7f : 3f)); c.Gap = Mathf.MoveTowards(c.Gap, c.GapTo, dt * (c.GapTo < c.Gap ? 5.5f : 9f)); if ((c.Told -= dt) <= 0f) { c.Told = .15f; Tell("f8ride", Mathf.RoundToInt(c.Speed * 100f), Mathf.RoundToInt(c.Gap * 100f), new Vector3(c.Dist, c.Rolls ? 1f : 0f, 0f)); } }
            if (c.Rolls) c.Dist = Mathf.Min(c.Total, c.Dist + c.Speed * dt); if (!Run.Host) c.Gap = Mathf.MoveTowards(c.Gap, c.GapTo, dt * 9f); Shift("05", c.Dist, c.Last, 67f); c.Jolt = Mathf.MoveTowards(c.Jolt, 0f, dt * 2.2f);
            foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; if (b is PitPuppet) { b.Feet = SeatOf(b); b.Head = b.Feet + Vector3.up * 1.5f; b.Velocity = Vector3.zero; continue; } var d = b.Feet - cabin; if (Mathf.Abs(d.x) > .95f || Mathf.Abs(d.z) > 1.4f || d.y < -.5f || d.y > 2.4f) Seat(b); } Loot(dt);
            if (Run.Quiet) return; float turn = c.Speed / 1.51f; var shake = new Vector3(0f, Mathf.Abs(Mathf.Sin(c.Dist * 2.1f)) * .012f * Mathf.Clamp01(c.Speed / 6f), 0f); if (c.Mine != null) { c.Mine.Root.SetPositionAndRotation(c.At + shake, Quaternion.Euler(0f, 0f, c.Jolt * 7f * Mathf.Sin(Run.Clock * 30f))); c.Mine.Light = Color.Lerp(c.Mine.Light, Run.Floor.LightAt(c.At + Vector3.up), dt * 4f); c.Mine.Step(dt * Mathf.Max(.01f, turn)); Prop p; if (props.TryGetValue("brake", out p) && p.Rig != null) { p.Rig.Light = Color.Lerp(c.Mine.Light, Color.white, grab == 1 ? .35f + .35f * Mathf.Sin(Run.Clock * 8f) : .15f); p.Rig.Root.localScale = Vector3.one * LeverTall; } } if (c.Theirs != null) { bool near = c.Gap < 46f; if (c.Theirs.Root.gameObject.activeSelf != near) c.Theirs.Root.gameObject.SetActive(near); if (near) { c.Theirs.Root.SetPositionAndRotation(c.At + Vector3.back * c.Gap + shake, Quaternion.identity); c.Theirs.Light = Run.Floor.LightAt(c.At + Vector3.up) * 1.05f; c.Theirs.Step(dt * Mathf.Max(.01f, turn)); } }
            if (c.Speed > 1f) { Run.Rattle = Mathf.Max(Run.Rattle, .1f * c.Speed / CartPace); if ((c.Whirr -= dt) <= 0f) { c.Whirr = .42f; Run.Sound.Play("van_bump", c.At, .16f + .05f * c.Speed / CartPace); Run.Fx.Burst(PitBit.Spark, c.At + new Vector3(Run.Fx.R(-1f, 1f) > 0f ? .7f : -.7f, .1f, -1f), 2, 2.4f, .06f, .4f, RealmShots.Ember, 5f, Vector3.back * 3f); } } if (c.Jolt > .4f) Run.Rattle = Mathf.Max(Run.Rattle, c.Jolt * .6f);
        }
        /// <summary>Every machine: the cart hits something. Whoever sits in it feels it.</summary>
        void Joltet(int pain) { if (cart != null) cart.Jolt = 1f; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && pain > 0) { var was = Run.Blame; Run.Blame = "cart"; b.Hurt(pain, b.Chest + Vector3.forward, PitPain.Bash, Vector3.zero); Run.Blame = was; } if (Run.Quiet || cart == null) return; Run.Sound.Play("van_bump", cart.At + Vector3.up, 1f); Run.Fx.Sparks(cart.At + new Vector3(0f, .4f, 1.4f), Vector3.back + Vector3.up, 26, RealmShots.Ember, 7f); PitSelf.Buzz(0, .9f, .15f); PitSelf.Buzz(1, .9f, .15f); }

        // ---------------------------------------------------------------- ASHLEY

        internal override bool LandMoves { get { return cart != null || dragon != null; } }
        PitDragon dragon; int flight, flightLast; static readonly Vector3[] neck = { new Vector3(0f, 2.4f, 0f), new Vector3(0f, 2.4f, -1.5f), new Vector3(0f, 2.4f, -3f), new Vector3(0f, 2.4f, -4.5f) };
        /// <summary>1 the canyon, 2 the hall, 3 the way home, 0 down again.</summary>
        void Saddle(int what, int last)
        {
            if (what == 0) { if (dragon != null) { dragon.Dispose(); dragon = null; } flight = 0; Shift(null, 0f, 0, 0f); return; } dragon?.Dispose(); flight = what; flightLast = last; var home = what == 2 ? new Vector3(Place("boss").x, Place("boss").y + 8f, Place("boss").z - 29f) : Place("fly"); var seats = new Vector3[4]; for (int i = 0; i < 4; i++) seats[i] = home + neck[i];
            dragon = new PitDragon(Run, home, seats) { Steered = (at, who) => Request("f8rein", 0, at, "", who), Tell = Tell }; if (what != 2) dragon.Dist = Piece + 10f; /* the gate of the far end stands in the same room: we begin behind it */ if (what == 2) { dragon.Hovers = true; dragon.Wide = 11f; dragon.Low = 4f; dragon.High = 8f; dragon.Every = 7f; } else if (what == 3) dragon.Every = 0f; dragon.Mount();
        }
        void Flying(float dt) { if (dragon == null) return; dragon.Step(dt); if (flight != 2) Shift("08", dragon.Dist, flightLast, 58f); }
        /// <summary>How far until she hovers before the ledge.</summary>
        float FlightLeft { get { return dragon == null ? 0f : flightLast * Piece + 22f - dragon.Dist; } }
    }
}
#endif
