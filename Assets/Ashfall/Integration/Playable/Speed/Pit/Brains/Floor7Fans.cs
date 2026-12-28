#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor7(Dictionary<string, Func<PitBrain>> table)
        {
            table["fan"] = () => new Brains.Fan(); table["bellhop"] = () => new Brains.Bellhop(); table["splitends"] = () => new Brains.SplitEnds(); table["braid"] = () => new Brains.Braid(); table["pallbearer"] = () => new Brains.Pallbearer(); table["deadhead"] = () => new Brains.Deadhead(); table["gravedancer"] = () => new Brains.GraveDancer(); table["misterblister"] = () => new Brains.MisterBlister(); table["earworm"] = () => new Brains.Earworm(); table["earring"] = () => new Brains.Earring();
            table["hornhearse"] = () => new Brains.HornHearse(); table["barrel"] = () => new Brains.Keg(); table["piano"] = () => new Brains.HangingPiano(); table["tollbell"] = () => new Brains.TollBell(); table["bones"] = () => new Brains.EarBones(); var shots = Brains.TourShots.Coffin;
            // Noises: borrowed from whoever sounds most like them; what is new is in Sound/sounds.json (group f7).
            Lend("fan", "groupie", "fan_moan", "fan_grab"); PitSound.Like["fan_move"] = ""; PitSound.Like["fan_hurt"] = "oddsock_hurt"; PitSound.Like["fan_die"] = "oddsock_die"; PitSound.Like["fan_idle"] = "fan_moan"; Lend("bellhop", "silverservice", "glint", "thump"); Lend("splitends", "popstar", "axe_swing", "cleaver_swing_hard"); Lend("pallbearer", "bouncer", "bouncer_tell_slam", "shirtgun_fire"); Lend("deadhead", "yesman", "deadhead_laugh", "cleaver_swing"); Lend("gravedancer", "knifeblock", "bone_rattle", "cleaver_swing"); PitSound.Like["gravedancer_move"] = "tap_step"; Lend("misterblister", "baggagecase", "blister_squeak", "baggagecase_die"); Lend("earworm", "tapeworm", "worm_hum", "worm_strike"); Lend("earring", "wobble", "worm_hum", "thump");
            foreach (string thing in new[] { "hornhearse", "barrel", "piano", "tollbell", "braid", "bones" }) foreach (string what in new[] { "_idle", "_move", "_spawn", "_hurt", "_die", "_tell", "_do" }) PitSound.Like[thing + what] = "";
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>
    /// FAN CLUB: the crowd of DEAD ON TOUR. The question: which ear? The answer: the green one. They walk, never run, one step on every beat of the music, all in step; at most eight come close, the others wait round them and sway.
    /// A hit in the ear and the worm is out. A hit anywhere else slows it, takes an arm, takes a leg; without a leg it crawls, and before it bites an ankle it jumps at your chest, once.
    /// </summary>
    internal sealed class Fan : PitBrain, IPitFan
    {
        internal const int Ring = 8; internal static int Jumps; /// <summary>Everybody sways and does no harm (the ride, the encore).</summary>
        internal static bool Friendly; bool arm, leg, wakes; float armAt, legAt, gone, hop, look; string[] offArm = { "foreL", "handL" }, offLeg = { "shinL", "footL", "shinR", "footR" };
        bool IPitFan.Whole { get { return !arm && !leg && !fast; } }
        float IPitFan.Sunk { get { return Me.Rig.Action == "spawn" ? 1.75f * (1f - Mathf.Clamp01(Me.Rig.ActionTime / 1f)) : 0f; } }
        internal override float Shy { get { return 3.2f; } } internal bool Crawls { get { return leg; } }
        internal override void Setup()
        {
            Me.Most = Me.Hp = Me.Model.Hp * Run.Level.Health; /* friends do not make a fan tougher, only more of them */ Me.Scale = .94f + Me.Id * 37 % 13 * .01f; Me.TurnRate = 200f; Stagger = 0f; Guts = PitBit.Fluff; GutsInk = new Color(.62f, 1f, .72f); GutsCount = 5; Me.Heft = .7f;
            On("do_hug", new PitBlow { Damage = 7f, Reach = 1.35f, Arc = 55f, Push = 2f, Low = .75f, High = 2.3f }); On("armoff", "pop", () => { arm = true; Pop("handL"); if ((Me.Aim - Me.Pos).sqrMagnitude < 4f) return; /* shot off: it aims at nobody */ armAt = .3f; TourShots.Slap(this, Me, Run, TourShots.Arm, "handL", Me.Aim, 1, 0f); if (!Run.Quiet) Run.Sound.Play("cleaver_swing", Me.Middle, .9f); }); On("legoff", "pop", () => { leg = true; Pop(null); }); On("pull", "rip", () => Ripped?.Invoke(this)); On("knock", "strike", () => { if (!Run.Quiet && Run.Near(Me.Pos)) Run.Sound.Play("board_knock", Me.Middle, .5f); });
        }
        /// <summary>Who hears it when it tears a board off (PitBoards).</summary>
        internal static Action<Fan> Ripped;
        void Pop(string where) { if (Run.Quiet) return; var at = where == null ? Me.Pos + Vector3.up * .5f : Me.Rig.Point(where); Fx.Burst(PitBit.Fluff, at, 7, 2.6f, .11f, .8f, GutsInk, 5f); Fx.Burst(PitBit.Disc, at, 3, 3f, .06f, 1f, new Color(1f, .85f, .3f), 8f); Run.Sound.Play("fan_limb", at, .8f); }

        // ---------------------------------------------------------------- where it goes

        /// <summary>One step per beat: the tempo of the music is how hard the horde comes.</summary>
        float Stride { get { float beat = Run.Score == null ? .5f : Run.Score.BeatSeconds, f = Run.Score == null ? 0f : (float)(Run.Score.Beat % 1.0), slow = Me.SinceHurt < .7f ? .35f : 1f; return .45f * Hurry * (Run.Clock - Driven < .3f ? 1.4f : 1f) / Mathf.Max(.28f, beat) * (1f + .6f * Mathf.Cos((f - .25f) * 6.2832f)) * slow * (Run.Level.Tell > 1.2f ? .85f : 1f) * Me.Tempo * (leg ? .7f : 1f); } } internal static float Hurry = 1f, Driven = -9f, LureUntil = -9f; static Vector3 lureAt; /// <summary>A horn honks: everybody goes there and dances until it stops (PitRun.Clock).</summary>
        internal static void Lure(Vector3 at, float until) { lureAt = at; LureUntil = until; } bool Lured { get { return !leg && LureUntil > Run.Clock && LureUntil < Run.Clock + 60f && (lureAt - Me.Pos).sqrMagnitude < 2500f && Me.Id % 7 != 0; } }
        IEnumerator Dance() { float a = Me.Id * 137.5f, r = 1.9f + Me.Id % 4 * .75f; var spot = new Vector3(lureAt.x, Me.Pos.y, lureAt.z) + Quaternion.Euler(0f, a, 0f) * Vector3.forward * r; while (Lured) { if (PitNav.Flat(spot - Me.Pos).magnitude > .8f && Run.Floor.Nav.Walkable(spot, 1.5f)) { if (Me.Rig.Action != null) Me.Rest(); Shuffle(spot); } else { Loop("cheer"); Me.Face(lureAt); } yield return null; } Me.Rest(); }
        void Shuffle(Vector3 goal) { float left; var way = Run.Floor.Nav.Way(Me.Pos, goal, false, out left); var step = (way + wide) * Stride; if (wide != Vector3.zero && !Run.Floor.Nav.Walkable(Me.Pos + (way + wide).normalized * .6f)) step = way * Stride; Me.Go(step); }
        /// <summary>A horde comes on a broad front: whoever walks at somebody's heels drifts to the side.</summary>
        void Spread() { wide = Vector3.zero; if (Far < 5f) return; var ahead = PitNav.Flat(Goal - Me.Pos).normalized; foreach (var f in Run.Foes) { if (f == Me || f.Dead || !(f.Brain is Fan)) continue; var d = PitNav.Flat(Me.Pos - f.Pos); float far = d.magnitude; if (far > 2.4f) continue; d -= ahead * Vector3.Dot(d, ahead); if (d.sqrMagnitude < .01f) d = Vector3.Cross(Vector3.up, ahead) * (Me.Id % 2 == 0 ? .2f : -.2f); wide += d.normalized * (1f - far / 2.4f); } wide = Vector3.ClampMagnitude(wide, .75f); } Vector3 wide;
        /// <summary>Are there eight between me and my target already?</summary>
        bool Full() { float mine = Far; int n = 0; foreach (var f in Run.Foes) { if (f == Me || f.Dead || f.Target != Me.Target || !(f.Brain is Fan)) continue; float d = PitNav.Flat(f.Pos - Goal).magnitude; if (d < 5f && d < mine) n++; } return n >= (Run.Level.Tell > 1.2f ? Ring - 3 : Ring); }
        /// <summary>Seconds between two volleys of arms, of all fans together (0: never). It is what makes standing far away and shooting cost something: some of those who see you lift both arms, one glints, and off they come, one where you are, the others where you may be going.</summary>
        internal static float Arms = 4.5f; internal static int Volleys; internal static bool Held; static float thrown = -99f; static int more; int Most_ { get { return Run.Level.Tell > 1.2f ? 2 : Run.Level.Tell < .9f ? 5 : 4; } } static readonly float[] leads = { 1f, .1f, 1.8f, .55f, 1.35f };
        /// <summary>Its place in the volley that is on right now, or the first of a new one; -1: it keeps its arms.</summary>
        int Order() { if (arm || leg || Arms <= 0f || Held && !Above || Friendly || Far < (Above ? 0f : 4.6f) || Far > 19f || Me.Age < 2.5f) return -1; float now = Run.Clock; if (now < thrown) { thrown = now; more = 0; } bool first = now - thrown > Arms * Run.Level.Tell * Run.Level.Tell / (1f + .4f * (Run.Players - 1)); if (!first && (more <= 0 || now - thrown > .9f) || !SeesT) return -1; if (first) { thrown = now; more = Most_; Volleys++; } return Most_ - more--; }
        /// <summary>You stand on a car, a stall, a crate: no hug reaches you there, so nobody waits below until you are done shooting.</summary>
        bool Above { get { return High && Run.Floor.Clear(Me.Middle, T.Chest); } } bool High { get { var t = T; return t != null && t.Feet.y - Me.Pos.y > .85f; } } /* right below you it sees nothing: back it goes to where it can throw or jump */ bool spies; Vector3 spy; internal string Note { get { return (High ? "high " : "") + (spies ? "spies " + (spy - PitStage.Home).ToString("0.0") : "") + (arm ? " arm" : "") + (leg ? " leg" : "") + " far " + Far.ToString("0.0"); } }
        /// <summary>You stand on a roof or a tombstone, no way leads up there: to where it sees you, or at least to right below.</summary>
        bool Under_(out Vector3 at) { at = Me.Pos; float left; bool lost = Far > 2.4f && Run.Floor.Nav.Way(Me.Pos, Goal, false, out left) == Vector3.zero; if (!lost && (Far > 9f || Run.Floor.Clear(Me.Middle, T.Chest))) return false; if (TourBrain.Overlook(Run, Me, T, Goal, 2.4f, 7f, out at)) return true; int n = Run.Floor.Nav.NearestHere(new Vector3(Goal.x, Me.Pos.y, Goal.z), 6f, false, Me.Room); if (n >= 0) at = Run.Floor.Nav.Place(n); return n >= 0; }
        IEnumerator Throw(int n) { yield return Tell("tell_hug", true, true, "handL"); if (arm || leg || T == null || !T.Standing) yield break; var at = Ahead(TourShots.Arm.Speed, leads[n % leads.Length]); if (High && n > 0) at += Vector3.Cross(Vector3.up, PitNav.Flat(at - Me.Pos).normalized) * ((n % 2 == 0 ? .7f : -.7f) * (n + 1)); /* somebody on a wall: one at him, the others beside him, where he may swing to */ yield return Do("armoff", 1f, at); Me.Rest(); }
        /// <summary>STAGE DIVER. Seconds between two of them, of all fans together (0: never): one of them cannot wait any longer, lifts its arms, runs at you with a ring round its ear and jumps. The question: which one runs? The answer: step aside, or hit the ear before it is there.</summary>
        internal static float Dives = 8f; internal static int Divers; static float dived = -99f; bool fast, dives; float legs, trail; float Rush { get { return Run.Level.Tell > 1.2f ? 3.4f : Run.Level.Tell < .9f ? 6f : 5.2f; } }
        bool Eager() { if (leg || arm && !Above || Dives <= 0f || Held && !Above || Friendly || Far < (Above ? 0f : 4.2f) || Far > 20f || Me.Age < 2f) return false; float now = Run.Clock; if (now < dived) dived = now; if (now - dived < Dives * (Above ? .5f : 1f) * Run.Level.Tell * Run.Level.Tell / (1f + .4f * (Run.Players - 1)) || !SeesT) return false; dived = now; return true; }
        IEnumerator Dive()
        {
            yield return Tell("tell_hug", true, true, "earL"); if (leg || T == null || !T.Standing) yield break; Divers++; Me.Rest(); bool up = High && Under_(out spy); /* no way leads to you: to the place from which it can jump up there */ for (float t = 0f; t < (up ? 7f : 4.5f) && T != null && T.Standing && (up ? PitNav.Flat(spy - Me.Pos).magnitude > .5f : Far > 3.2f); t += Dt) { Me.Walk(up ? spy : Goal, Rush / Mathf.Max(.1f, Me.Speed)); yield return null; } if (T == null || !T.Standing || Far > (up ? 7.6f : 6f)) { Loop("sway"); yield return Still(.6f); Me.Rest(); yield break; }
            var from = Me.Pos; var to = Goal + PitNav.Flat(T.Velocity) * (.3f * Run.Level.Lead); to -= PitNav.Flat(to - from).normalized * .6f; int n = Run.Floor.Nav.Nearest(new Vector3(to.x, Mathf.Min(to.y, from.y) - .5f, to.z), 2.5f); var land = n >= 0 ? Run.Floor.Nav.Place(n) : from; /* back to the ground it came from: down from a tombstone nobody of them can walk */ float air = Mathf.Max(.5f, (to - from).magnitude / 11f); Me.Act("do_hug", .5f / air, true, to); Hold(PitMood.Air, true); dives = true; for (float t = 0f; t < air; t += Dt) { float k = t / air; Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(from, to, k) + Vector3.up * (4f * .55f * k * (1f - k)); yield return null; }
            var top = Me.Pos; if ((land - top).magnitude > .25f) for (float t = 0f; t < .3f; t += Dt) { float k = t / .3f; Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(top, land, k) + Vector3.up * (1.2f * k * (1f - k)); yield return null; } Me.Pos = land; Hold(PitMood.Air, false); dives = false; Loop("sway"); yield return Still(1.1f); Me.Rest();
        }
        void Loop(string clip) { if (Me.Rig.Action != clip) Me.Act(clip, 1f, true); }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (dives) { dives = false; Hold(PitMood.Air, false); int n = Run.Floor.Nav.Nearest(Me.Pos, 3f); if (n >= 0) Me.Pos = Run.Floor.Nav.Place(n); } /* knocked out of its jump: down it comes */ if (Friendly) { Loop("sway"); yield return .5f; yield break; } if (leg) { yield return Crawl(); yield break; } if (Lured) { yield return Dance(); yield break; } if (T == null || !T.Standing) { Loop("sway"); yield return .4f; yield break; }
            bool full = false; look = 0f; spies = false; while ((Far > 1.55f || High) && T != null && T.Standing && !Lured) { if ((look -= Dt) <= 0f) { look = .4f + Me.Id % 5 * .05f; full = Far > 4.4f && Far < 6.5f && Full(); spies = High && Under_(out spy); Spread(); int n = Order(); if (n >= 0) { yield return Throw(n); continue; } if (Eager()) { yield return Dive(); continue; } } if (spies && PitNav.Flat(spy - Me.Pos).magnitude > .4f) { if (Me.Rig.Action == "sway") Me.Rest(); Shuffle(spy); } else if (full) { Loop("sway"); Me.Face(Goal); } else if (Far < 1.3f) { Loop("sway"); Me.Face(Goal); } else { if (Me.Rig.Action == "sway") Me.Rest(); Shuffle(Goal); } yield return null; }
            if (T == null || !T.Standing || Lured) yield break; if (Me.Rig.Action == "sway") Me.Rest(); if (!Run.Tokens.Take(Me, Me.Target, true)) { Loop("sway"); float wait = Rnd(.5f, .9f); for (float t = 0f; t < wait; t += Dt) { Me.Face(Goal); yield return null; } yield break; }
            yield return Strike("hug"); Free(); Loop("sway"); yield return Rest(Rnd(1.2f, 2f)); Me.Rest();
        }
        /// <summary>No legs left: along the ground until three meters away, then up and at you, once.</summary>
        IEnumerator Crawl()
        {
            Loop("crawl"); for (float t = 0f; t < 9f && T != null && T.Standing && Far > 3.1f; t += Dt) { Shuffle(Goal); yield return null; } if (T == null || !T.Standing) { yield return .5f; yield break; } for (float t = 0f; t < 3f && !Run.Tokens.Take(Me, Me.Target, true); t += .3f) yield return .3f; if (T == null || !T.Standing) { Free(); yield return .5f; yield break; } /* 0.5.3: it went down meanwhile */
            Jumps++; Me.Act("tell_hug", 1f, true, T.Chest); Run.Glint(Me, null, true); for (float t = 0f; t < .75f * Run.Level.Tell; t += Dt) { hop = Mathf.Lerp(hop, .9f, 1f - Mathf.Exp(-9f * Dt)); if (T != null) Me.Face(T.Feet); yield return null; }
            var from = Me.Pos; var to = T == null ? from + Me.Front * 2f : Goal - (Goal - from).normalized * .7f; Me.Act("do_hug", 1f, true, to); Hold(PitMood.Air, true); for (float t = 0f; t < .5f; t += Dt) { float k = t / .5f; Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(from, to, k) + Vector3.up * (4f * .45f * k * (1f - k)); yield return null; } Me.Pos = to; Hold(PitMood.Air, false); hop = 0f; Free(); Run.Kill(Me, -1, Vector3.zero);
        }

        // ---------------------------------------------------------------- what hits it

        internal override float Factor(int shape, PitPain pain, PitBody by) { var kind = shape >= 0 && shape < Me.Model.Hits.Length ? Me.Model.Hits[shape].Kind : PitHitKind.Body; return kind == PitHitKind.Weak ? 2f : pain == PitPain.Shot ? .62f : 1f; }
        internal override void Frame(float dt)
        {
            float v = PitNav.Flat(Me.Vel).magnitude; fast = !Me.Dead && v > 2.9f && !Me.Is(PitMood.Air); if (fast) { legs += dt * v / Mathf.Max(.3f, Me.Model.StrideLength) * 2f; if (!Run.Quiet && (trail -= dt) <= 0f) { trail = .1f; Fx.Pop(PitBit.Ring, Me.Rig.Point(Me.Id % 2 == 0 ? "earL" : "earR"), .12f, .8f, .3f, GutsInk); } } /* a runner's legs keep up with it, not with the music */ Me.Rig.Beat = fast ? legs : Run.Score == null ? -1f : (float)(Run.Score.Beat % 4096.0); if (arm && (armAt += dt) > .3f) foreach (string b in offArm) Me.Rig.Hide(b); if (leg && (legAt += dt) > .3f) foreach (string b in offLeg) Me.Rig.Hide(b);
            if (Me.Dead) { Home(dt); return; } if (!Run.Host || Me.Rig.Action == "spawn" || Me.Rig.Action == "window" || hop > 0f || dives) return; /* what it lost in the air falls off when it is down */ if (!leg && Me.Share < .34f && Me.Rig.Action != "legoff") { Free(); Me.Rethink(Lose("legoff")); } else if (!arm && !leg && Me.Share < .67f && Me.Rig.Action != "armoff" && Me.Rig.Action != "legoff") Me.Rethink(Lose("armoff"));
        }
        IEnumerator Lose(string clip) { yield return Do(clip, 1f, Me.Pos); if (clip == "legoff") leg = true; else arm = true; if (plan == null) yield break; if (leg) { Hold(PitMood.Air, false); Run.Kill(Me, Me.LastBy, Vector3.up); yield break; } /* nobody climbs a window without legs */ yield return Follow(); }
        internal override void Fell(Vector3 push) { var at = Me.Rig.Point(Me.Id % 2 == 0 ? "earL" : "earR"); if (!Run.Quiet) { Fx.Burst(PitBit.Drop, at, 1, 4.5f, .16f, .9f, new Color(.45f, 1f, .2f), 7f); Fx.Pop(PitBit.Ring, at, .1f, .7f, .25f, new Color(.5f, 1f, .3f)); Run.Sound.Play("fan_plug", at, .9f); } if (!arm && !leg && Me.Id % 3 == 0 && !Run.Quiet && (Me.Pos - Run.Eye).sqrMagnitude < 80f && Me.Model.Has("wake")) { wakes = true; Linger = 3.6f; Me.Rig.Play("wake", 1f, true); } }
        /// <summary>The worm is out: it blinks, looks round, waves, and goes home.</summary>
        void Home(float dt) { if (!wakes || (gone += dt) < 1.8f) return; if (Me.Rig.Action != "home") { Me.Rig.Play("home", 1f, true); var away = PitNav.Flat(Me.Pos - Run.Eye); Me.FaceNow(Mathf.Atan2(away.x, away.z) * Mathf.Rad2Deg + (Me.Id % 5 - 2) * 14f); } var next = Me.Pos + Me.Front * .9f * dt; if (Run.Floor.Nav.Walkable(next)) Me.Pos = next; }

        // ---------------------------------------------------------------- what the rooms ask of it (host)

        /// <summary>First to these places, then for the players.</summary>
        internal void Via(params Vector3[] way) { Me.Rethink(Along(way)); }
        IEnumerator Along(Vector3[] way) { foreach (var p in way) for (float t = 0f; t < 40f && PitNav.Flat(p - Me.Pos).magnitude > .6f; t += Dt) { Shuffle(p); yield return null; } }
        internal void Plan(Func<Fan, IEnumerator> what) { plan = what; Me.Rethink(Follow()); } Func<Fan, IEnumerator> plan; IEnumerator Follow() { yield return plan(this); plan = null; }
        /// <summary>On the road: it stands there, the van comes. Hit in the middle it lands on the hood, knocks at the glass and reaches in until the wipers wipe it off.</summary>
        internal IEnumerator Road(PitVan van, float s, float x)
        {
            Hold(PitMood.Air, true); Loop("sway"); int slot = -1; while (true) { float rel = s - van.Dist; if (rel < -12f) { Gone_(); yield break; } if (rel < 28f && rel > 7f) x = Mathf.MoveTowards(x, van.X, Dt * 1.1f); Glide(van.Place(s, x), van.Back); Me.Face(van.Origin); if (rel < van.Nose + .2f && rel > 1f && Mathf.Abs(x - van.X) < van.Side) { slot = Array.FindIndex(van.Hood, f => f == null || f.Dead); if (slot < 0) { Run.Kill(Me, -1, (Me.Pos - van.Origin).normalized * 5f + Vector3.up * 3f); yield break; } break; } yield return null; }
            van.Hood[slot] = Me; var seat = van.Seats[slot]; var from = Me.Pos; Run.Script.Tell("sound", 100, 0, from, "van_fan"); Loop("cheer"); for (float t = 0f; t < .45f; t += Dt) { float k = t / .45f; Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(from, seat, k) + Vector3.up * (3.2f * k * (1f - k)); Me.Face(seat + van.Behind); yield return null; }
            while (true) { Me.Pos = seat; Loop("knock"); for (int k = 0; k < 4; k++) yield return Beat(); yield return Tell("tell_hug"); Me.Act("do_hug"); yield return .25f; foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - seat).magnitude < 3.7f) { Run.Script.Tell("f7slap", b.Index, 0, Me.Middle, ""); break; } yield return .6f; }
        }
        void Glide(Vector3 to, Vector3 v) { Me.Want = Me.Vel = v + Vector3.ClampMagnitude((to - Me.Pos) * 9f, 6f); Me.Wanted = true; if ((to - Me.Pos).sqrMagnitude > 4f) { Me.Pos = to; } }
        /// <summary>Left behind: no noise about it.</summary>
        void Gone_() { Me.Hp = 0f; GutsCount = 0; Run.Kill(Me, -1, Vector3.zero); }
        internal IEnumerator Walks(Vector3 to, float near, float most) { if (Me.Rig.Action != null) Me.Rest(); for (float t = 0f; t < most && PitNav.Flat(to - Me.Pos).magnitude > near; t += Dt) { Shuffle(to); yield return null; } }
        internal int Window = -1;
        /// <summary>Straight there over ground nobody has measured (outside a window, on the road): no way round anything.</summary>
        internal IEnumerator Straight(Vector3 to, float near, float most) { if (Me.Rig.Action != null) Me.Rest(); Hold(PitMood.Air, true); for (float t = 0f; t < most && PitNav.Flat(to - Me.Pos).magnitude > near; t += Dt) { var d = PitNav.Flat(to - Me.Pos); Me.Go(Vector3.ClampMagnitude(d * 4f, Stride)); Me.Face(to); yield return null; } Me.Go(Vector3.zero); }
        internal IEnumerator Beat() { if (Run.Score == null) { yield return .5f; yield break; } double b = Math.Floor(Run.Score.Beat); for (float t = 0f; t < 1.5f && Math.Floor(Run.Score.Beat) == b; t += Dt) yield return null; }
        /// <summary>Over the sill and in. The clip lifts the body; the place slides along underneath.</summary>
        internal IEnumerator Climb(Vector3 from, Vector3 to, float low) { float high = to.y; var under = to + Vector3.down * 1f; int n = Run.Floor.Nav.Node(under, .6f); if (n < 0) n = Run.Floor.Nav.Nearest(under, 1.2f); if (n >= 0) high = Run.Floor.Nav.Place(n).y; /* 0.5.3: the floor below the sill; the nearest place was the sill itself, and there they stood */ Me.Face(to); Hold(PitMood.Air, true); Me.Act("window", 1f, true, to); var start = Me.Pos; start.y = low; to.y = high; for (float t = 0f; t < 1.2f; t += Dt) { float k = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((t - .1f) / .95f)); Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(start, to, k); yield return null; } Me.Pos = to; Hold(PitMood.Air, false); Me.Rest(); }
        internal IEnumerator Plays(string clip) { yield return Do(clip); }
        internal void Loops(string clip) { Loop(clip); }
    }
}
#endif
