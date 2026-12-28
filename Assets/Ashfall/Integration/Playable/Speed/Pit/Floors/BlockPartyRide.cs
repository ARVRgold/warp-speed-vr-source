#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What rolls, falls and drums: the night train, the lift with its five stops, the window cleaner's lift, traffic through the jam, pianos, and the drums made of water tanks. Every machine runs it by itself; the host says when and how fast.</summary>
    internal sealed partial class BlockParty
    {
        internal override bool LandMoves { get { return riding != 0; } }
        PitTrain train, front, dock, dock2; int riding; const float Fifty = 120f, Docks = 7f; /* the last meters: it lines up with the roof by itself, the ropes rest */ float Down_ { get { return Fifty; } }

        void NoRide()
        {
            train?.Dispose(); front?.Dispose(); dock?.Dispose(); dock2?.Dispose(); train = front = dock = dock2 = null; riding = 0; Landings(); lift = liftFrom = liftTo = 0f; liftFor = 0f; foreach (var c in convoys) c.Dispose(); convoys.Clear(); foreach (var p in pianos) p.Rig?.Dispose(); pianos.Clear(); slaps.Clear(); Drum_(false);
        }
        bool Rides(string word, int a, int b, Vector3 v, string text)
        {
            switch (word)
            {
                case "f9train": Train_(a); return true;
                case "f9run": if (train == null) return true; if (v.z == 1f) { if (!Run.Host || Mathf.Abs(v.y - train.SideGoal) > .01f) train.Heard(a / 100f, b / 100f, Run.Host ? train.Dist : v.x, v.y); return true; } train.Go(a / 100f, b / 100f); if (b >= 9000) train.Speed = train.Goal; return true;
                case "f9stop": Stop_(a, b, v.x); return true;
                case "f9gate": Unbox(ref gateA); Unbox(ref gateB); if (a != 0) { gateA = Box(Place("gatea") + Vector3.up * 5f, 0f, new Vector3(.3f, 10f, 5f)); gateB = Box(Place("gateb") + Vector3.up * 5f, 0f, new Vector3(.3f, 10f, 5f)); gateA.layer = gateB.layer = World.R23PlayableMap.PlayerOnlyLayer; } /* only for feet, never for shots, and too high to climb: over there is no floor yet (0.5.5) */ return true;
                case "f9rope": Roped(a, b); return true;
                case "f9piano": pianos.Add(new Piano { X = v.x + (train == null ? 0f : train.Side), Z = v.z, For = b / 1000f }); if (!Run.Quiet) Run.Sound.Play("piano_whistle", Place("deck") + Vector3.up * 6f, 1f); return true;
                case "f9lane": convoys.Add(new Convoy(this, Mathf.Clamp(a, 1, 4))); return true;
                case "f9hand": slaps.Add(new Slap { At = v, For = a / 100f, Kind = b }); return true;
                case "f9drum": Drum_(a != 0); return true;
                case "f9tap": Tapped(a, b, v.x, false, v.y > .5f ? (int)(v.y - .5f) & 3 : b & 3); return true;
            }
            return false;
        }
        void Train_(int which)
        {
            NoRide(); Parts(); riding = which; if (which == 0) return; if (which == 4) { foreach (string s in new[] { "s04a", "s04b", "s04c" }) Seen(s, true); Seen("s04e", false); train = new PitTrain(Run, new[] { "s04a", "s04b", "s04c" }, 60f, Vector3.back); }
            else if (which == 7) { front = new PitTrain(Run, new[] { "s07f" }, 16f, Vector3.up); dock = new PitTrain(Run, new[] { "s07", "s07e" }, 0f, Vector3.up, false); } else if (which == 8) { var deck9 = Place("deck"); foreach (float x9 in new[] { 13.8f, 23.4f }) Box(new Vector3(PitStage.Home.x + x9, deck9.y - .1f, deck9.z), 0f, new Vector3(.7f, .2f, 2.9f)); /* no foot gets caught in the gap */ Seen("s08d2", true); train = new PitTrain(Run, new[] { "s08a", "s08b", "s08c" }, 60f, Vector3.down, true, 90f); dock = new PitTrain(Run, new[] { "s08d1", "07", "s07f" }, 0f, Vector3.down, false); /* the lift one came with stays where it is, up there */ dock2 = new PitTrain(Run, new[] { "s08d2" }, 0f, Vector3.down, false); }
        }
        static void Drag(PitTrain t, float dist, float side, float dt) { if (t == null) return; t.Speed = t.Goal = 0f; t.Dist = dist; t.Side = t.SideGoal = side; t.Step(dt); }
        void Riding_(float dt)
        {
            if (riding == 7) { if (liftFor > 0f && liftAt < liftFor) { liftAt = Mathf.Min(liftFor, liftAt + dt); float k = liftAt / liftFor; lift = Mathf.Lerp(liftFrom, liftTo, k * k * k * (k * (k * 6f - 15f) + 10f)); } Drag(front, lift, 0f, dt); Drag(dock, lift, 0f, dt); }
            else if (train != null) { if (riding == 8) { float left = Down_ - train.Dist; if (left < 7f) train.Speed = Mathf.Min(train.Speed, Mathf.Sqrt(2f * .45f * Mathf.Max(0f, left)) + .03f); if (left < .02f) { train.Speed = train.Goal = 0f; train.Dist = Down_; } if (left < Docks) train.SideGoal = 0f; } train.Step(dt); Drag(dock, train.Dist, train.Side, dt); Drag(dock2, train.Dist - Down_, train.Side, dt); Landings(); if (Run.Host && Run.Net != null && train.Tells(dt)) Tell("f9run", Mathf.RoundToInt(train.Goal * 100f), Mathf.RoundToInt(train.Gains * 100f), new Vector3(train.Dist, train.SideGoal, 1f)); }
            Pianos(dt); Convoys(dt); for (int i = slaps.Count - 1; i >= 0; i--) if ((slaps[i].Age += dt) > slaps[i].For + .1f) slaps.RemoveAt(i); if (riding == 8) Ropes(dt); Drumming(dt);
        }

        bool house8, left8, ahead8;
        /// <summary>What belongs to the two landings goes with them: their doors (0.5.5: both used to hang in the air beside the deck all the way down), and shots pass where they are not.</summary>
        void Landings()
        {
            if (Run.Floor == null || Run.Floor.Scene == null) return; bool on = riding == 8 && train != null; float d = on ? train.Dist : 0f; Run.Floor.Shift(Run.Floor.FindDoor("d07"), Vector3.up * d); Run.Floor.Shift(Run.Floor.FindDoor("d08"), Vector3.up * (on ? d - Down_ : 0f)); Prop cab; if (props.TryGetValue("lift", out cab) && cab.Rig != null && cab.Rig.Renderer != null) cab.Rig.Renderer.forceRenderingOff = on && d > .3f;
            bool l = on && d > .4f, a = on && d < Down_ - .4f; var deck = Place("deck"); if (on != house8) { house8 = on; Run.Floor.Moved("stone house", deck, 45f, on); } /* the houses along the street are not drawn from up here, so nothing stops a shot there */ if (l != left8) { left8 = l; Gone8(deck + new Vector3(-10f, 0f, 0f), l); } if (a != ahead8) { ahead8 = a; Gone8(deck + new Vector3(10f, 0f, 0f), a); }
        }
        void Gone8(Vector3 at, bool away) { foreach (string s in new[] { "metal dock", "metal threshold", "metal frame" }) Run.Floor.Moved(s, at, 7.5f, away); }

        // ---------------------------------------------------------------- the lift with five stops

        float lift, liftFrom, liftTo, liftFor, liftAt;
        /// <summary>stop, 0: the ride there begins (so many seconds); 1: doors open, this party is on; 2: doors shut.</summary>
        void Stop_(int stop, int how, float seconds)
        {
            Prop door; props.TryGetValue("lift", out door); if (how != 1) { if (stopper == null) stopper = Box(Place("door") + new Vector3(0f, 1.25f, 0f), 0f, new Vector3(2f, 2.5f, .25f)); if (how == 2) { door?.Rig?.Play("shut", 1.4f, true); if (!Run.Quiet) Run.Sound.Play("door_shut", Place("door") + Vector3.up, 1f); } if (how == 0) { for (int i = 1; i <= 5; i++) Seen("s07p" + i, false); if (stop > 0) { liftFrom = lift; liftTo = Place("stop" + stop).y - Place("door").y; liftFor = Mathf.Max(.5f, seconds); liftAt = 0f; if (stop == 2) Seen("s07e", false); } } return; }
            liftAt = liftFor; lift = Place("stop" + stop).y - Place("door").y; for (int i = 1; i <= 5; i++) Seen("s07p" + i, i == stop); Unbox(ref stopper); door?.Rig?.Play("open", 1.2f, true); if (!Run.Quiet) { Run.Sound.Play("counter_bell", Place("door") + Vector3.up * 2f, 1f); Run.Sound.Play("door_open", Place("door") + Vector3.up, .8f); }
        }

        // ---------------------------------------------------------------- the window cleaner's lift: two ropes, and what the neighbors drop

        readonly Vector3[] roped = new Vector3[2]; readonly bool[] ropeHeld = new bool[2]; readonly int[] ropeOf = new int[2]; float ropeRest;
        Vector3 RopeAt(int side) { Prop p; Vector3 at; string name = side < 0 ? "ropeL" : "ropeR"; return props.TryGetValue(name, out p) && p.Rig != null && p.Rig.TryPoint("grip", out at) ? at : Place(name); }
        void Ropes(float dt)
        {
            if ((ropeRest -= dt) > 0f || train == null || train.Speed < .1f || Down_ - train.Dist < Docks) return; foreach (var b in Run.Bodies) if (b is PitPuppet && b.Owned && b.Standing) foreach (var p in pianos) if (!p.Done && p.Age > 1f + (1f - Skill(b)) && Mathf.Abs(p.X - train.Side - b.Feet.x) < 1.6f) { ropeRest = 3f; if (UnityEngine.Random.value < .3f + .5f * Skill(b)) Request("f9rope", train.SideGoal > 0f ? -1 : 1, Vector3.zero, "", b); return; }
            var you = Me; if (you == null || !you.Standing) return; for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; if (!hand.Tracked || hand.Grip < .5f) { ropeHeld[h] = false; continue; } if (!ropeHeld[h]) { for (int s = -1; s <= 1; s += 2) { var a = RopeAt(s); if (PitNav.Flat(hand.At - a).magnitude < .6f && hand.At.y > a.y - 1.2f && hand.At.y < a.y + 1.8f) { ropeHeld[h] = true; ropeOf[h] = s; roped[h] = hand.At; PitSelf.Buzz(h, .6f, .06f); if (!Run.Quiet) Run.Sound.Play("rein_grab", hand.At, .7f); break; } } continue; }
                if (roped[h].y - hand.At.y > .08f || (roped[h] - hand.At).magnitude > .16f) { roped[h] = hand.At; ropeRest = .55f; PitSelf.Buzz(h, .9f, .12f); Request("f9rope", ropeOf[h], Vector3.zero, "", you); return; } /* a tug in any direction will do, and the next one needs no new grip (0.5.5) */ if (hand.At.y > roped[h].y) roped[h].y = hand.At.y;
            }
        }
        void Roped(int side, int who) { Prop p; if (props.TryGetValue(side < 0 ? "ropeL" : "ropeR", out p) && p.Rig != null) p.Rig.Play("pull"); if (!Run.Quiet) Run.Sound.Play("rope_tight", RopeAt(side), 1f); }

        sealed class Piano { public float X, Z, Age, For; public bool Done; public PitRig Rig; } readonly List<Piano> pianos = new List<Piano>();
        void Pianos(float dt)
        {
            for (int i = pianos.Count - 1; i >= 0; i--)
            {
                var p = pianos[i]; p.Age += dt; var deck = Place("deck"); float side = train == null ? 0f : train.Side, k = p.Age / p.For; var at = new Vector3(p.X - side, deck.y + 30f * (1f - k * k), p.Z); if (p.Rig == null && !Run.Quiet && !p.Done) { var m = Run.Prop("piano"); if (m != null) { p.Rig = new PitRig(m, Run.Stage, "Falling piano"); p.Rig.Light = Color.Lerp(Run.Floor.LightAt(deck + Vector3.up * 2f), Color.white, .25f); } }
                if (p.Rig != null) { p.Rig.Root.SetPositionAndRotation(at, Quaternion.Euler(9f * Mathf.Sin(p.Age * 2.3f), 40f + p.Age * 38f, 12f * Mathf.Sin(p.Age * 1.7f))); p.Rig.Step(dt); } if (k < 1f) continue; bool hits = Mathf.Abs(at.x - deck.x) < 5.4f; if (!p.Done)
                {
                    p.Done = true; if (hits) { at.y = deck.y; var blame = Run.Blame; Run.Blame = "piano"; Run.Hazards.Blast(at, 1.9f, .01f, 13f, 6f, gold, PitPain.Bash, false, null, "piano_smash"); Run.Blame = blame; if (!Run.Quiet) { Run.Fx.Dust(at, 1.5f, new Color(.8f, .75f, .85f, .8f)); Run.Fx.Burst(PitBit.Note, at + Vector3.up * .5f, 22, 6f, .3f, 1.5f, gold, 1f); Run.Shake(at, 1f); } } else if (!Run.Quiet) Run.Sound.Play("hook_miss", at, 1f);
                }
                if (hits || k > 1.6f) { p.Rig?.Dispose(); p.Rig = null; pianos.RemoveAt(i); }
            }
        }

        // ---------------------------------------------------------------- traffic

        const float Rolls = 17f, Warns = 1.6f; static readonly string[] ways = { "lanew", "lanee", "lanen", "lanes" };
        /// <summary>Three cars that have waited since Tuesday: along one of the four streets, right into the jar.</summary>
        sealed class Convoy
        {
            readonly BlockParty on; public readonly Vector3[] Way; public readonly float[] Sum; public readonly int Lane; public readonly float Jar; public float Age; readonly PitRig[] cars = new PitRig[3]; readonly bool[] hit = new bool[3]; readonly float[] crash = new float[3], hurt = new float[4]; public bool Over;
            public Convoy(BlockParty on, int lane)
            {
                this.on = on; Lane = lane; string p = ways[lane - 1]; int n = 0; while (n < 9) { Vector3 at; float yaw; if (!on.Spot(p + (n + 1), out at, out yaw)) break; n++; } Way = new Vector3[Mathf.Max(2, n)]; Sum = new float[Way.Length]; for (int i = 0; i < Way.Length; i++) { Way[i] = on.Place(p + (i + 1)); if (i > 0) Sum[i] = Sum[i - 1] + (Way[i] - Way[i - 1]).magnitude; } var jar = on.Place("jar"); int best = 0; for (int i = 1; i < Way.Length; i++) if (PitNav.Flat(Way[i] - jar).sqrMagnitude < PitNav.Flat(Way[best] - jar).sqrMagnitude) best = i; Jar = Sum[best] - 4.4f;
                if (on.Run.Quiet) return; for (int i = 0; i < 3; i++) { var m = on.Run.Prop("car" + (1 + (lane + i) % 4)); if (m == null) continue; cars[i] = new PitRig(m, on.Run.Stage, "Traffic"); cars[i].SetBase("drive"); cars[i].Light = Color.Lerp(on.Run.Floor.LightAt(jar + Vector3.up * 2f), Color.white, .3f); cars[i].Root.position = Way[0]; }
            }
            public Vector3 At(float s, out Vector3 way) { s = Mathf.Clamp(s, 0f, Sum[Sum.Length - 1]); int i = 1; while (i < Sum.Length - 1 && s > Sum[i]) i++; float k = Mathf.InverseLerp(Sum[i - 1], Sum[i], s); way = (Way[i] - Way[i - 1]).normalized; return Vector3.Lerp(Way[i - 1], Way[i], k); }
            /// <summary>How far the first car is.</summary>
            public float First { get { return Mathf.Max(0f, Age - Warns) * Rolls; } }
            public void Step(float dt)
            {
                var run = on.Run; float was = Age; Age += dt; if (was < .05f && !run.Quiet) run.Sound.Play("car_horns", At(12f, out _), 1f); for (int i = 0; i < hurt.Length; i++) hurt[i] -= dt; bool any = false; for (int c = 0; c < 3; c++)
                {
                    float s = (Age - Warns) * Rolls - c * 6.2f; if (s < 0f) { any = true; continue; } Vector3 way; var at = At(Mathf.Min(s, Jar), out way); if (hit[c]) { crash[c] += dt; if (cars[c] != null) { cars[c].Step(dt); if (crash[c] > .75f) { run.Fx.Dust(cars[c].Root.position + Vector3.up, 1.4f, new Color(.7f, .65f, .8f, .8f)); cars[c].Dispose(); cars[c] = null; } } any |= crash[c] < .8f; continue; } any = true;
                    if (s >= Jar) { hit[c] = true; if (cars[c] != null) { cars[c].Play("crash", 1f, true); run.Sound.Play("car_crash", at, 1f); run.Boom(at + Vector3.up * 1.4f + way * 1.8f, 1.8f, BlockShots.Taxi, "boom"); run.Shake(at, .8f); } }
                    if (cars[c] != null) { cars[c].Root.SetPositionAndRotation(at, Quaternion.Slerp(cars[c].Root.rotation, Quaternion.LookRotation(way), 1f - Mathf.Exp(-9f * dt))); if (s < Rolls * dt * 1.5f) cars[c].Root.rotation = Quaternion.LookRotation(way); cars[c].Step(dt); if ((int)(s / 9f) != (int)((s - Rolls * dt) / 9f) && c == 0) cars[c].Play("honk"); }
                    foreach (var b in run.Bodies) { int k = b.Index & 3; if (!b.Owned || !b.Standing || hurt[k] > 0f) continue; var d = b.Feet - at; if (d.y > 1.7f || d.y < -1.5f) continue; d.y = 0f; float along = Vector3.Dot(d, way), aside = (d - way * along).magnitude; if (Mathf.Abs(along) > 2.2f || aside > 1.35f) continue; hurt[k] = 1f; var blame = run.Blame; run.Blame = "traffic"; var side = d - way * along; side = side.sqrMagnitude < .01f ? Vector3.Cross(Vector3.up, way) : side.normalized; b.Hurt(run.Level.Name == "EASY" ? 8f : 15f, at, PitPain.Bash, side * 6f + way * 3f); run.Blame = blame; }
                }
                Over = !any;
            }
            public void Dispose() { for (int i = 0; i < 3; i++) { cars[i]?.Dispose(); cars[i] = null; } }
            public float Aside(Vector3 at, out Vector3 away) { float best = 1e9f; away = Vector3.zero; for (int i = 1; i < Way.Length; i++) { Vector3 a = PitNav.Flat(Way[i - 1]), d = PitNav.Flat(Way[i]) - a, p = PitNav.Flat(at); float k = Mathf.Clamp01(Vector3.Dot(p - a, d) / Mathf.Max(.01f, d.sqrMagnitude)); var gap = p - a - d * k; if (gap.magnitude < best) { best = gap.magnitude; away = best < .05f ? Vector3.Cross(Vector3.up, d).normalized : gap.normalized; } } return best; }
        }
        readonly List<Convoy> convoys = new List<Convoy>(); void Convoys(float dt) { for (int i = convoys.Count - 1; i >= 0; i--) { convoys[i].Step(dt); if (convoys[i].Over) { convoys[i].Dispose(); convoys.RemoveAt(i); } } }
        float LaneSeconds(int lane) { foreach (var c in convoys) if (c.Lane == lane) return Warns + c.Jar / Rolls; return 3f; }

        // ---------------------------------------------------------------- his hands, before they come down

        sealed class Slap { public Vector3 At; public float Age, For; public int Kind; } readonly List<Slap> slaps = new List<Slap>();

        // ---------------------------------------------------------------- drums made of water tanks

        const float Head_ = .80f, Wide_ = .64f, Stick = .34f; bool drums; readonly Vector3[] tipWas = new Vector3[2], tipA = new Vector3[2], tipB = new Vector3[2]; readonly bool[] tipHad = new bool[2]; readonly float[] tapRest = new float[2]; float fakeTap; internal int Taps; readonly float[] tankLit = new float[4];
        /// <summary>One stands before each of us at first; whoever likes plays all four.</summary>
        Vector3 Tank(int who) { return Place("tank" + (1 + (who & 3))); }
        int Tank_(Vector3 at) { int best = 0; float least = 1e9f; for (int i = 0; i < 4; i++) { float d = PitNav.Flat(Tank(i) - at).sqrMagnitude; if (d < least) { least = d; best = i; } } return best; }
        /// <summary>Four drums, four voices: from the left, low to high.</summary>
        static readonly float[] Voices9 = { .84f, 1f, 1.122f, 1.26f };
        static Vector3 Zone(int i) { return new Vector3((i - 1) * .36f, 0f, i == 1 ? .12f : -.05f); }
        void Drum_(bool on)
        {
            if (on == drums) return; drums = on; tipHad[0] = tipHad[1] = false; var you = Me; if (!on) { if (you != null && !you.Down) you.Tools.Wake(); return; } foreach (var b in Run.Bodies) if (b.Owned && b.Standing) { Vector3 at; float yaw; if (Spot("start" + (1 + (b.Index & 3)), out at, out yaw)) { var tank = Tank(b.Index); var back = PitNav.Flat(at - tank).normalized; b.Place(tank + back * .82f + Vector3.up * .05f, Mathf.Atan2(-back.x, -back.z) * Mathf.Rad2Deg); } } if (you != null && !you.Down) you.Tools.Stow();
        }
        /// <summary>He has played, now it is us: the second half of every phrase, and at the end all the time.</summary>
        bool Ours { get { var s = Run.Score; if (s == null) return false; if (s.Now == "party") return true; if (s.Now != "sitin") return false; float t = s.InLoop; return t > 51.3f || Mathf.Repeat(t, 8.5714f) > 4.2f; } }
        void Drumming(float dt)
        {
            for (int i = 0; i < 4; i++) tankLit[i] = Mathf.Max(0f, tankLit[i] - dt * 3f); if (!drums) return; bool ours = Ours; for (int i = 0; i < 4; i++) { Prop p; if (props.TryGetValue("tank" + (i + 1), out p) && p.Rig != null) { p.Rig.SetBase(ours ? "yours" : "idle", .15f); p.Rig.Glow = 1f + 1.2f * tankLit[i]; } }
            for (int h = 0; h < 2; h++) tapRest[h] -= dt; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; var you = b as PitSelf; if (you == null) { if (ours && (fakeTap -= dt) < 0f) { fakeTap = .27f; Request("f9tap", UnityEngine.Random.Range(0, 3), new Vector3(.7f, 1f + (b.Index & 3), 0f), "", b); } continue; }
                for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; if (!hand.Tracked) { tipHad[h] = false; continue; } var from = hand.At - hand.Up * .02f; var way = (hand.Up * .35f + hand.Forward).normalized; var now = from + way * Stick; tipA[h] = from - way * .07f; tipB[h] = now; int which = Tank_(now); var tank = Tank(which); float top = tank.y + Head_; if (tipHad[h] && tapRest[h] <= 0f && tipWas[h].y > top && now.y <= top) { float k = Mathf.InverseLerp(tipWas[h].y, now.y, top); var at = Vector3.Lerp(tipWas[h], now, k); var d = at - tank; float speed = (now - tipWas[h] - you.Velocity * dt).magnitude / Mathf.Max(.001f, dt); if (PitNav.Flat(d).magnitude < Wide_ && speed > .45f && speed < 45f) { tapRest[h] = .07f; float hard = Mathf.InverseLerp(.45f, 5f, speed); int zone = d.x < -.18f ? 0 : d.x > .18f ? 2 : 1; PitSelf.Buzz(h, .4f + .5f * hard, .05f); Tapped(zone, b.Index, hard, true, which); Request("f9tap", zone, new Vector3(hard, 1f + which, 0f), "", you); } } tipWas[h] = now; tipHad[h] = true;
                }
            }
        }
        /// <summary>Every machine: somebody drummed. It sounds, it shines, and the houses around answer.</summary>
        void Tapped(int zone, int who, float hard, bool own, int which)
        {
            if (!own && Me != null && who == Me.Index) return; Taps++; tankLit[which] = 1f; if (Run.Quiet) return; var tank = Tank(which); var at = tank + Vector3.up * Head_ + Zone(zone); Run.Sound.Play(zone == 0 ? "conga_low" : zone == 1 ? "conga_open" : "conga_slap", at, .55f + .45f * hard, null, false, Voices9[which]); Prop p; if (props.TryGetValue("tank" + (1 + which), out p) && p.Rig != null) p.Rig.Play("hit"); var ink = zone == 0 ? pink : zone == 1 ? gold : mint; Run.Fx.Flat(PitBit.Ring, at + Vector3.up * .03f, .12f, .55f + .3f * hard, .25f, ink); Run.Fx.Pop(PitBit.Star, at + Vector3.up * .06f, .06f, .3f + .2f * hard, .14f, Color.white); if (hard > .3f) Run.Fx.Burst(PitBit.Note, at + Vector3.up * .2f, 1, 1.6f, .12f, 1.1f, ink, -.8f);
            // A house over there lights up with you.
            bool on = Mathf.Abs(Run.FromBeat) < .09f; if (on) { var far = Place("top" + (1 + (Taps * 3 + zone) % 8)); Run.Fx.Pop(PitBit.Ring, far, 2f, 11f, .5f, ink); Run.Fx.Pop(PitBit.Star, far, 1f, 5f, .2f, Color.white); }
        }

        // ---------------------------------------------------------------- drawing

        void DrawRides(PitFx fx, float beat)
        {
            foreach (var c in convoys)
            {
                // The street itself says where they come: red arrows that run ahead of the first car.
                float first = c.First, end = c.Jar + 1f; for (float s = 14f; s < end; s += 3.1f) { if (s < first - 1f) continue; float run = Mathf.Repeat(Run.Clock * 9f, 3.1f); Vector3 way; var at = c.At(Mathf.Min(end, s + run), out way) + Vector3.up * .1f; var side = Vector3.Cross(Vector3.up, way) * 1.25f; fx.Quad(at - side - way * .7f, at - side + way * .7f, at + side + way * .7f, at + side - way * .7f, PitBit.Chevron, Fade(Color.Lerp(red, gold, beat * .4f), Mathf.Clamp01(c.Age * 4f) * .95f)); }
            }
            if (pianos.Count > 0 && train != null) { var deck = Place("deck"); foreach (var p in pianos) { if (p.Done) continue; float k = Mathf.Clamp01(p.Age / p.For); var at = new Vector3(p.X - train.Side, deck.y + .05f, p.Z); if (Mathf.Abs(at.x - deck.x) < 5.4f) { Flat(fx, at, 1.9f, PitBit.Ring, red); Flat(fx, at, 1.9f * k, PitBit.Disc, new Color(1f, .15f, .3f, .35f)); } } }
            if (riding == 8 && train != null && train.Speed > .1f && Down_ - train.Dist > Docks) for (int s = -1; s <= 1; s += 2) { var a = RopeAt(s); bool near = PitNav.Flat(a - Run.Eye).magnitude < 3f; bool hot = false; foreach (var p in pianos) hot |= !p.Done; Face(fx, a + (Run.Eye - a).normalized * .12f, .17f + .04f * beat, PitBit.Ring, Fade(gold, near || hot ? 1f : .45f)); if (hot || near) for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * 1.1f + i / 3f, 1f); var c = a + Vector3.down * (.12f + .55f * k); var r = Run.Gaze * Vector3.right * .1f; fx.Quad(c - r + Vector3.up * .08f, c - r - Vector3.up * .08f, c + r - Vector3.up * .08f, c + r + Vector3.up * .08f, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            foreach (var s in slaps) { float left = Mathf.Max(0f, s.For - s.Age), k = Mathf.Clamp01(left / Mathf.Max(.2f, s.For)); var at = s.At + Vector3.up * .25f; Flat(fx, at, 5.2f, PitBit.Ring, red); Flat(fx, at, 5.2f + 9f * k, PitBit.Ring, Fade(gold, .9f * (1f - k))); Face(fx, at + Vector3.up * 3f, 1.6f + .4f * beat, PitBit.Star, Fade(red, .8f)); }
            if (!drums) return; var you = Me; if (you == null) return; var tank = Tank(Tank_(you.Feet)) + Vector3.up * (Head_ + .03f); float t = Run.Score == null ? 0f : Run.Score.InLoop; if (Run.Score != null && Run.Score.Now == "sitin") foreach (var h in hits) { bool together = h.x > 51.2f; float due = h.x + (together ? 0f : 4.2857f) - t; if (due < -.06f || due > 1.1f) continue; int zone = (int)h.y % 3; var at = tank + Zone(zone); float w = .13f + .34f * Mathf.Max(0f, due); Flat(fx, at + Vector3.up * .01f, w, PitBit.Ring, Fade(zone == 0 ? pink : zone == 1 ? gold : mint, Mathf.Clamp01(1.4f - due))); if (due < .1f) Flat(fx, at, .13f, PitBit.Disc, Fade(Color.white, .8f)); }
            for (int h = 0; h < 2; h++) { if (!tipHad[h]) continue; Vector3 a = tipA[h], b = tipB[h], side = Vector3.Cross(b - a, Run.Eye - (a + b) * .5f).normalized; for (int k = 0; k < 2; k++) { float w = k == 0 ? .017f : .010f; var c = k == 0 ? new Color(.08f, .05f, .12f, 1f) : h == 0 ? gold : mint; var up = (Run.Eye - b).normalized * (.002f * k); fx.Quad(a - side * w + up, b - side * w * .7f + up, b + side * w * .7f + up, a + side * w + up, PitBit.Disc, c); } Face(fx, b, .022f, PitBit.Disc, Color.white); }
        }
    }
}
#endif
