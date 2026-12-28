#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using TMPro;
using Ashfall.Integration.Playable.UI.Zine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // Rival pilots for ENCORE, kart-racer rules in the air (v0.2.6: competitive pass).
    // - Race pace: a par speed that follows the best pace the player has shown lately (it rises fast and forgets slowly,
    //   so your mistakes cost you), times each rival's own profile: base factor, a slow "form" drift, cornering grip in
    //   tight bends, straight-line speed, surges, drafting. A rubber band only acts beyond ~50 m, so near you they race.
    // - Hazards: rivals read the moving obstacles ahead and pick a clear line; some are better at it than others.
    // - Five personalities: TREBLE the ace (clean inside lines, takes gold rings, defends on the final lap), BASS the
    //   bruiser (blocks, fires often, drops mines), ALTO the trickster (wide lines, jinks and barrel-rolls away from
    //   your fire), TENOR the grudge holder (hit him and he comes after you), REED the drafter (sits in your slipstream
    //   and slingshots past).
    // - Interactions: sour notes fired from behind (telegraphed, dodgeable, shootable), sour-chord mines dropped ahead
    //   of you, slipstream for everyone, bumping, rivals diving through the gold rings (and clanging the hi-hat).
    // SkyjackRun turns the Cue events into speed changes, sounds and HUD chatter.
    internal sealed partial class SkyjackRacers
    {
        internal enum Persona { Ace, Bruiser, Trickster, Grudge, Drafter, Conductor, Feedback, Frontman }
        internal enum Cue { Overtook, Passed, HitYou, HitByYou, Incoming, Dodged, Popped, Bump, MineDropped, MineHitYou, Slingshot, Gold, Clang, Jinked, Bonked,
            // 0.3.0: pedals, WARP and the katana
            Warped, WarpedYou, RammedByYou, Deflected, Fuzz, Flange, Shoved, Echo, EchoPopped, MutedYou, Screamer, ScreamerHitYou, ScreamerBeaten, Tempo, Chipped }

        internal sealed class Racer
        {
            public string Name; public int Colour, Accent; public Color Ink;
            public Persona Persona; public float Skill; public SkyjackVoice Voice; public int Root; public int Index;
            // Online: Look = craft/persona row, Slot = roster slot, Mark = the human whose pace it follows (BaseMark when
            // no grudge), NetFlags = last host flags seen by a guest puppet. Offline: Look = Index, Mark = 0.
            public int Look, Mark, BaseMark, TagPlace = -1; public byte Slot = 255, NetFlags;
            public float Progress, Speed, Lat, Vert, LatTarget, VertTarget, Wander, Slow, Boost, Spin, Roll, Cooldown, Immune, Finish = -1;
            public float Draft, DraftTime, Grudge, Sore, Alert, MineCooldown, BumpCooldown, Hold, LastGap, RiffCooldown;
            public float Grip, Straight, Surge, SurgeCooldown, Mistakes, FormAmp, HazardImmune, PlanLat, PlanVert;
            public int PlanSite = -1, Bonks; public float PlanNext, PlanPace, GoldNext; public bool PlanMisread, GoldOpen;
            public Vector3 PrevPosition;
            public int Place, GoldTarget = -1, GoldLap = -1;
            // 0.3.0 (SkyjackRacers.Tricks.cs): the pedal it holds, what is acting on it, and where its next WARP stands.
            public SkyjackPedal Pedal; public float PedalWait, Mute, Flange, Warp, Heat, Wound, WoundClock, WoundAt = -9, WoundBurst, BarHold, Struck, FuzzClock, Special; public int Fuzz, PedalTarget = -1, PedalRow = -1;
            public bool Riding, WantGroove; public float GrooveThink; public long LastBullet;
            public Transform Body, Flame, BarBack, BarFill; public TextMeshPro Tag; public Mesh TrailMesh;
            public Vector3 Position, Forward = Vector3.forward, Velocity;
            public readonly Vector3[] Trail = new Vector3[22]; public int TrailCount; public float TrailClock;
        }

        sealed class Shot
        {
            public Transform T; public bool Live, Mine, Judged, OnTarget; public int From, Target, Human; public ushort Id;
            public Vector3 Pos, Vel; public float Life, Charge, Closest = float.MaxValue;
            public bool Rear, Whooshed; public Transform Tracer;
            // Yours: your own homing note (FUZZ, or a note you batted back). Echo: it flies at a decoy. FromSlot: another human's.
            public bool Yours; public int Echo = -1; public byte FromSlot = 255; public float Home;
        }

        struct GoldSpot { public float S; public bool HiHat; public float Lat, Vert; }

        // Race profiles. skill: base pace factor on par. grip: lateral m/s^2 it can hold in a bend (speed cap sqrt(grip/curvature)).
        // straight: bonus on open straights. mistakes: chance to misread a hazard (fewer per hazard on courses with more than 11, see
        // HazardPlan): one to three hits a race each, tuned with tools/speed-tracks/rivals. form: slow +- drift of pace (Perlin, ~25 s).
        static readonly (string name, int colour, int accent, Persona persona, float skill, float grip, float straight, float mistakes, float form, SkyjackVoice voice, int root)[] Roster =
        {
            ("TREBLE", 0xff3d7f, 0xfff3dc, Persona.Ace, 1.028f, 95, 0, .08f, .015f, SkyjackVoice.Harp, 76),
            ("BASS", 0x3d5cff, 0xffc229, Persona.Bruiser, .990f, 50, .07f, .18f, .03f, SkyjackVoice.Pluck, 52),
            ("ALTO", 0x2ee59d, 0x142138, Persona.Trickster, .975f, 75, 0, .12f, .04f, SkyjackVoice.Horn, 67),
            ("TENOR", 0xff8a1f, 0x142138, Persona.Grudge, 1.005f, 65, .02f, .13f, .025f, SkyjackVoice.Horn, 55),
            ("REED", 0xb44dff, 0x0ffbff, Persona.Drafter, .970f, 70, 0, .12f, .03f, SkyjackVoice.Organ, 62),
            // Headliners: one more racer on the last track of each record.
            ("CONDUCTOR", 0xf4f1e6, 0xffc229, Persona.Conductor, 1.032f, 90, .01f, .06f, .012f, SkyjackVoice.Piano, 64),
            ("FEEDBACK", 0x9dff4d, 0x16161c, Persona.Feedback, 1.022f, 72, .03f, .09f, .025f, SkyjackVoice.Pluck, 57),
            ("ENCORE", 0xff2244, 0xfff6db, Persona.Frontman, 1.036f, 95, .02f, .06f, .02f, SkyjackVoice.Harp, 69),
        };
        static readonly int[] RiffSteps = { 0, 4, 7, 12 };
        // Every note a rival riff can play, so SkyjackMusic can generate them at load.
        internal static IEnumerable<(SkyjackVoice voice, int midi)> RiffNotes()
        {
            foreach (var r in Roster) foreach (int step in RiffSteps) yield return (r.voice, r.root + step);
        }

        internal const int BandSize = 5;
        internal static string BandName(int i) => Roster[i].name;
        internal static Color BandInk(int i) { int c = Roster[i].colour; return new Color32((byte)(c >> 16), (byte)(c >> 8), (byte)c, 255); }

        internal const float ShotSpeed = 105, Scale = 1.7f, ChargeAtPlayer = .75f, ChargeAtRival = .5f, MineLife = 9, ShotLife = 2.8f, HomingPlayer = .35f;
        // Par pace: 38 m/s (a ~1:53 lap on the 4.3 km course) pulled 85% of the way to the player's shown pace, so a player
        // who flies 45 m/s meets rivals at ~44 m/s times their profile. Rubber band only beyond ~50 m.
        // Later records (RacePlan) raise the par and copy less of you.
        readonly float racePace = 38, adapt = .85f, craft = .55f;
        readonly RacePlan plan;
        const float PaceFloor = 30, PaceCeiling = 90, RacerRadius = 2.3f, PassHysteresis = 5;
        // 0.4.1: name tags a quarter smaller (they were 1), and a bullet has to come a little closer (it was 3.6 m). A guest judges its own
        // bullets with this same line and the host believes it, so solo, host and guest all have one shape.
        internal const float TagSize = .75f, RivalHitRadius = 3.15f;

        internal readonly List<Racer> All = new List<Racer>();
        readonly List<Shot> shots = new List<Shot>();
        readonly List<GoldSpot> golds = new List<GoldSpot>();
        readonly Transform root;
        readonly SkyjackMesh B;
        readonly SkyjackMusic music;
        readonly Material mat;
        readonly List<Mesh> owned = new List<Mesh>();
        readonly System.Random rng = new System.Random();
        float clock;
        bool racing, finalLap;
        internal event Action<Racer, Cue> Cued;
        internal Func<float> HatOpen;

        // Smoke-test and HUD surface.
        internal float PlayerPace => Humans[LocalHuman].Pace;
        internal float PlayerDraft { get; private set; }
        internal Racer DraftLeader { get; private set; }
        internal int Overtakes { get; private set; }
        internal int MinesDropped { get; private set; }
        internal int ShotsAtPlayer { get; private set; }
        internal Vector3 LastBumpPush { get; private set; }

        float Rand(float a, float b) => a + (float)rng.NextDouble() * (b - a);

        internal SkyjackRacers(Transform root, SkyjackMesh builder, Material mat, SkyjackMusic music, RacePlan plan = null) : this(root, builder, mat, music, null, -42, plan) { }

        // net == null: the five offline rivals. Online: one rival per bot slot of the roster (Look = persona row), placed on
        // the grid from gridFront backwards; humans fill the Human table in roster order.
        internal SkyjackRacers(Transform root, SkyjackMesh builder, Material mat, SkyjackMusic music, ISkyjackNet net, float gridFront, RacePlan plan = null)
        {
            this.root = root; B = builder; this.mat = mat; this.music = music; this.plan = plan;
            if (plan != null) { racePace = plan.Par; adapt = plan.Duel >= 0 ? .85f : plan.Adapt; craft = plan.Duel >= 0 ? 1 : plan.Craft; }
            B.Carve = 0;
            NetSetup(net);
            var roster = net?.Roster;
            int offline = plan == null ? BandSize : plan.Trial ? 0 : plan.Duel >= 0 ? 1 : BandSize + (plan.Headliner >= 0 ? 1 : 0);
            int rows = roster == null ? offline : roster.Count;
            for (int n = 0, i = 0; n < rows; n++)
            {
                if (roster != null && roster[n].Human) continue;
                int look = roster == null ? (plan != null && plan.Duel >= 0 ? plan.Duel : n == BandSize ? BandSize + Mathf.Clamp(plan.Headliner, 0, Roster.Length - BandSize - 1) : n) : Mathf.Clamp(roster[n].Look, 0, Roster.Length - 1);
                var ro = Roster[look];
                string name = roster == null || string.IsNullOrEmpty(roster[n].Name) ? ro.name : roster[n].Name;
                var r = new Racer { Name = name, Colour = ro.colour, Accent = ro.accent, Persona = ro.persona, Voice = ro.voice, Root = ro.root, Index = i, Look = look };
                if (roster != null) r.Slot = roster[n].Slot;
                r.Mark = r.BaseMark = i % HumanCount;
                i++;
                r.Ink = new Color32((byte)(r.Colour >> 16), (byte)(r.Colour >> 8), (byte)r.Colour, 255);
                r.Skill = ro.skill + Rand(-.004f, .004f) + (plan != null && plan.Duel >= 0 ? .02f : 0);
                r.Heat = Rand(0, 45); r.Special = Rand(14, 24);
                r.Grip = ro.grip; r.Straight = ro.straight; r.Mistakes = ro.mistakes; r.FormAmp = ro.form;
                r.SurgeCooldown = Rand(6, 12);
                r.Progress = gridFront - r.Index * 10;
                r.Lat = r.LatTarget = (r.Index % 2 == 0 ? -6 : 6) + Rand(-1, 1);
                r.Vert = r.VertTarget = Rand(-2, 2);
                r.Cooldown = Rand(8, 14);
                r.MineCooldown = Rand(10, 20);
                r.Body = Flyer(look, "Racer " + r.Name, Vector3.zero);
                r.Flame = Fire(r.Body, look);
                var go = new GameObject("Trail " + r.Name);
                go.transform.SetParent(root, false);
                r.TrailMesh = new Mesh { name = "Trail " + r.Name };
                r.TrailMesh.MarkDynamic();
                owned.Add(r.TrailMesh);
                go.AddComponent<MeshFilter>().sharedMesh = r.TrailMesh;
                var mr = go.AddComponent<MeshRenderer>(); mr.sharedMaterial = mat;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; mr.receiveShadows = false;
                r.Tag = ZineText.Create(root, "Racer tag", r.Name, ZineFont.Anton, 2.4f, 10, r.Ink, 9);
                All.Add(r);
                if (r.Slot < botBySlot.Length) botBySlot[r.Slot] = r.Index;
                Place(r, 0);
            }
            // One "sour note" shape, cloned into a pool shared by aimed notes and dropped mines.
            SourNote();
            var shape = B.Bake("Sour note", Vector3.zero);
            shape.gameObject.SetActive(false);
            for (int i = 0; i < 12; i++)
            {
                var t = i == 0 ? shape : UnityEngine.Object.Instantiate(shape.gameObject, root, false).transform;
                shots.Add(new Shot { T = t });
            }
            BurstBuild();
            ThreatBuild();
            TricksBuild();
            BarsBuild();
        }

        internal void Dispose()
        {
            foreach (var m in owned) UnityEngine.Object.Destroy(m);
            owned.Clear();
            foreach (var m in skins) UnityEngine.Object.Destroy(m);
            skins.Clear();
            TricksDispose();
        }

        // Gold boost rings the rivals may dive through (centre in race-root space, s on the line).
        internal void SetGolds(IEnumerable<(float s, Vector3 centre, bool hiHat)> spots)
        {
            golds.Clear();
            foreach (var (s, centre, hiHat) in spots)
            {
                Vector3 d = centre - T.At(s);
                golds.Add(new GoldSpot { S = s, HiHat = hiHat, Lat = Vector3.Dot(d, T.Right(s)), Vert = Vector3.Dot(d, T.Up(s)) });
            }
        }

        internal const float RaceLength = 3;
        internal void Go() { racing = true; foreach (var r in All) r.Speed = 34; }
        internal void FinalLap() { finalLap = true; }
        internal void ShieldPlayer(float seconds) { Humans[LocalHuman].Immune = Mathf.Max(Humans[LocalHuman].Immune, seconds); }
        internal bool PlayerShielded => Humans[LocalHuman].Immune > 0;

        internal static float SegmentDistance(Vector3 a, Vector3 b, Vector3 p)
        {
            Vector3 d = b - a;
            float t = Mathf.Clamp01(Vector3.Dot(p - a, d) / Mathf.Max(1e-4f, d.sqrMagnitude));
            return (a + d * t - p).magnitude;
        }

        void Place(Racer r, float dt)
        {
            float w = T.Wrap(r.Progress);
            Vector3 p = T.Offset(w, r.Lat, r.Vert + (racing ? 0 : Mathf.Sin(clock * 1.7f + r.Index) * .6f));
            if (dt > 0) r.Velocity = (p - r.Position) / dt;
            r.Position = p;
            r.Forward = T.Forward(w);
            float lateral = T.Turn(w) * r.Speed * r.Speed;
            float bank = Mathf.Clamp(Mathf.Atan2(lateral, 9.81f) * Mathf.Rad2Deg, -70, 70);
            r.Body.localPosition = p;
            r.Body.localRotation = Quaternion.LookRotation(r.Forward, T.Up(w)) * Quaternion.AngleAxis(-bank + r.Spin + r.Roll, Vector3.forward) * Quaternion.Euler(6, 0, 0);
        }

        // progressPlayer: the player's unwrapped race distance. eye/head in race-root space.
        // Online the remote humans are fed into Humans[] (HumanState) before this; a guest's rivals are host puppets.
        internal void Step(float dt, float raceTime, float progressPlayer, Vector3 eye, Vector3 playerVelocity, bool playerFlying, Vector3 head)
        {
            clock += dt; trailEye = eye;
            BurstStep(dt);
            ref Human me = ref Humans[LocalHuman];
            for (int k = 0; k < HumanCount; k++) Humans[k].FireCooldown -= dt;
            answerRest -= dt;
            me.Immune -= dt;
            if (racing && playerFlying && !float.IsNaN(me.LastProgress))
            {
                float rate = (progressPlayer - me.LastProgress) / Mathf.Max(dt, 1e-4f);
                // Respect the pace the player has shown: it rises in a few seconds and is forgotten slowly, so a crash or a
                // hazard costs the player ground instead of slowing the whole field down with them.
                if (!SpeedHeat.Warping) ShownPace(ref me, rate, dt);
            }
            me.LastProgress = progressPlayer;
            TricksStep(dt, raceTime);
            me.Active = true; me.Progress = progressPlayer; me.Eye = eye; me.Velocity = playerVelocity; me.Flying = playerFlying;
            for (int k = 0; k < HumanCount; k++)
            {
                ref Human h = ref Humans[k];
                if (!h.Active) { h.OnLine = false; continue; }
                float hw = T.Wrap(h.Progress);
                Vector3 local = h.Eye - T.At(hw);
                h.Lat = Vector3.Dot(local, T.Right(hw)); h.Vert = Vector3.Dot(local, T.Up(hw));
                h.OnLine = h.Flying && local.sqrMagnitude < 30 * 30;
            }

            for (int i = 0; i < All.Count; i++)
            {
                var r = All[i];
                if (Puppets) PuppetDrive(r, dt);
                else
                {
                    Remark(r);
                    if (racing) Drive(r, dt, raceTime);
                }
                r.Spin = Unwind(r.Spin, dt);
                r.Roll = Mathf.MoveTowards(r.Roll, 0, dt * 540);
                r.PrevPosition = r.Position;
                Place(r, dt);
                if (racing && r.Finish < 0 && !Puppets) HazardContact(r);
                float burn = racing ? (r.Warp > 0 ? 3.4f : r.Flange > 0 ? 2.6f : r.Boost > 0 || r.Surge > 0 ? 1.8f : 1) * (1 + r.Draft * .4f) * (.8f + .5f * Mathf.PerlinNoise(clock * 13, i)) : .4f;
                r.Flame.localScale = new Vector3(.8f + .2f * burn, .8f + .2f * burn, burn); r.Flame.localRotation = Quaternion.Euler(0, 0, clock * 420 + i * 50);
                Trail(r, dt);
                Tag(r, head); Bar(r, dt);
                if (!racing || r.Finish >= 0 || raceTime < 4 || Puppets) continue;
                Attack(r, i, dt);
                UseTricks(r, i, dt);
                for (int k = 0; k < HumanCount; k++)
                {
                    if (!Humans[k].Active || !Humans[k].Flying) continue;
                    if (k == LocalHuman) Bump(r, eye, playerVelocity);
                    else BumpRemote(r, k);
                }
            }
            Racer leader = null;
            PlayerDraft = racing && playerFlying ? Slipstream(eye, playerVelocity, out leader) : 0;
            DraftLeader = leader;
            StepShots(dt);
            ThreatStep(eye);
        }

        static void ShownPace(ref Human h, float rate, float dt)
        {
            // What you hold, not what a WARP does for four seconds: counting those made the band 10% too fast for you.
            if (rate > 5 && rate < 84) h.Pace = Mathf.Lerp(h.Pace, rate, 1 - Mathf.Exp(-dt / (rate > h.Pace ? 7f : 18f)));
        }

        // Overtake bookkeeping against your own player, with 2 m of hysteresis (cues for the radio and riffs).
        void Overtake(Racer r, float gap, bool playerNear)
        {
            if (r.Finish < 0 && playerNear)
            {
                if (r.LastGap < -PassHysteresis && gap > PassHysteresis) { Overtakes++; Cued?.Invoke(r, Cue.Overtook); r.LastGap = gap; }
                else if (r.LastGap > PassHysteresis && gap < -PassHysteresis) { Overtakes++; Cued?.Invoke(r, Cue.Passed); r.LastGap = gap; }
                else if (Mathf.Abs(gap) > PassHysteresis) r.LastGap = gap;
            }
            else r.LastGap = gap;
        }

        // ---------------------------------------------------------------- driving
        // Pace, blocking and room-giving follow the rival's mark (offline: you).
        void Drive(Racer r, float dt, float raceTime)
        {
            if (r.Finish < 0 && r.Progress >= RaceLength * T.Length && raceTime <= ClosedAt) { r.Finish = raceTime; BotFinished(r); }
            ref Human you = ref Humans[LocalHuman];
            Overtake(r, r.Progress - you.Progress, you.OnLine);
            ref Human mark = ref Humans[r.Mark];
            float gap = r.Progress - mark.Progress, playerLat = mark.Lat, playerVert = mark.Vert;
            bool playerNear = mark.OnLine;

            float target = PaceTarget(r, gap, T.Wrap(r.Progress), dt);
            r.Speed = Mathf.MoveTowards(r.Speed, target, dt * (r.Speed < target ? 9 : 16));
            r.Progress += r.Speed * dt;
            r.Slow -= dt; r.Boost -= dt; r.Immune -= dt; r.Grudge -= dt; r.Sore -= dt; r.Alert -= dt; r.Hold -= dt;
            r.MineCooldown -= dt; r.BumpCooldown -= dt; r.RiffCooldown -= dt; r.HazardImmune -= dt;
            TrickTimers(r, dt);

            DraftFor(r, dt);
            float w = T.Wrap(r.Progress);
            float limit = InTube(r.Progress) ? 6.5f : 9;
            float rate = 3;
            bool blocking = r.Finish < 0 && playerNear && gap > 6 && gap < 45 &&
                (r.Persona == Persona.Bruiser || r.Grudge > 0 || (finalLap && r.Persona == Persona.Ace));
            int gold = GoldFor(r, w);
            bool dodging = false, onLine = false, hazard = HazardPlan(r, w, limit, dt);
            // A gold ring is worth a detour, not a crash: the hazard comes first unless the way to the ring is clear.
            if (gold >= 0 && (!hazard || r.PlanMisread || GoldClear(r, w, gold, dt)))
            {
                var g = golds[gold];
                r.LatTarget = g.Lat; r.VertTarget = g.Vert; limit = 26; rate = 9;
                if (w > g.S - 1 && w < g.S + 6) TakeGold(r, gold);
            }
            else if (hazard)
            {
                // A hazard is coming: hold the clear line picked for it.
                if (gold >= 0) limit = 26;
                r.LatTarget = r.PlanLat; r.VertTarget = r.PlanVert; rate = 9; dodging = true;
            }
            else if (r.Alert > 0) rate = 11;
            else if (PedalLine(r, w, limit)) rate = 8;
            else if (GrooveLine(r, limit)) { rate = 6; onLine = true; }
            else if (blocking) { r.LatTarget = playerLat; r.VertTarget = playerVert; rate = 5.5f; }
            else if (r.Hold <= 0 && (r.Wander -= dt) <= 0)
            {
                r.Wander = Rand(1.5f, 3.5f);
                float turn = T.Turn(w + 60);
                float inside = -Mathf.Sign(turn) * Mathf.Clamp01(Mathf.Abs(turn) * 120);
                switch (r.Persona)
                {
                    case Persona.Ace: r.LatTarget = inside * 6 + Rand(-1.5f, 1.5f); r.VertTarget = Rand(-1.5f, 1.5f); break;
                    case Persona.Bruiser: r.LatTarget = Rand(-4, 4); r.VertTarget = Rand(-2, 2); break;
                    case Persona.Trickster: r.LatTarget = Rand(-8.5f, 8.5f); r.VertTarget = Rand(-5, 5); break;
                    default: r.LatTarget = Rand(-6, 6); r.VertTarget = Rand(-3, 3); break;
                }
            }
            if (!onLine) r.Riding = false;
            Vector2 off = Vector2.ClampMagnitude(new Vector2(r.LatTarget, r.VertTarget), limit);
            // Racers give you room: alongside you (within 12 m along the line) they steer to keep 5 m of air between you.
            // The bruiser, and anyone with a grudge, leans in instead.
            if (playerNear && gold < 0 && !dodging && Mathf.Abs(gap) < 12 && r.Persona != Persona.Bruiser && r.Grudge <= 0)
            {
                Vector2 me = new Vector2(playerLat, playerVert), away = off - me;
                if (away.magnitude < 5) { off = me + (away.sqrMagnitude > .01f ? away.normalized : (r.Index % 2 == 0 ? Vector2.left : Vector2.right)) * 5; off = Vector2.ClampMagnitude(off, limit); rate = Mathf.Max(rate, 7); }
            }
            r.Lat = Mathf.MoveTowards(r.Lat, off.x, dt * rate);
            r.Vert = Mathf.MoveTowards(r.Vert, off.y, dt * rate);
            if (gold < 0)
            {
                // Coming back from a gold dive or a bump: drift back inside the corridor.
                Vector2 now = new Vector2(r.Lat, r.Vert);
                now = Vector2.ClampMagnitude(now, Mathf.Max(limit, now.magnitude - dt * 8));
                r.Lat = now.x; r.Vert = now.y;
            }
            Vector2 lane = World == null ? new Vector2(r.Lat, r.Vert) : World.InsideWalls(w, new Vector2(r.Lat, r.Vert), 1.6f);
            r.Lat = lane.x; r.Vert = lane.y;
        }

        bool InTube(float progress) => T.GateRadius(progress) < 11;

        // Slipstream for a rival: anyone (rival or human) 4-30 m ahead on nearly the same line.
        void DraftFor(Racer r, float dt)
        {
            float best = 0, leaderGap = 99, leaderLat = r.Lat;
            int behindHuman = -1;
            for (int j = 0; j < All.Count + HumanCount; j++)
            {
                float lp, ll, lv;
                if (j >= All.Count) { ref Human h = ref Humans[j - All.Count]; if (!h.Active) continue; lp = h.Progress; ll = h.Lat; lv = h.Vert; }
                else { var other = All[j]; if (other == r || other.Finish >= 0) continue; lp = other.Progress; ll = other.Lat; lv = other.Vert; }
                float gap = lp - r.Progress;
                if (gap < 4 || gap > 30) continue;
                float off = new Vector2(ll - r.Lat, lv - r.Vert).magnitude;
                if (off > 5) continue;
                float s = (1 - (gap - 4) / 26) * (1 - off / 5);
                if (s > best) { best = s; leaderGap = gap; leaderLat = ll; behindHuman = j >= All.Count ? j - All.Count : -1; }
            }
            r.Draft = Mathf.MoveTowards(r.Draft, best, dt * 2);
            r.DraftTime = best > .35f ? r.DraftTime + dt : 0;
            // Drafters (and anyone else, now and then) slingshot out of a long tow.
            if (r.Boost <= 0 && r.DraftTime > (r.Persona == Persona.Drafter ? 1.4f : 3.5f) && leaderGap < 14)
            {
                r.Boost = r.Persona == Persona.Drafter ? 1.8f : 1.1f;
                r.DraftTime = 0;
                float side = Rand(0, 1) < .5f ? -1 : 1;
                r.LatTarget = Mathf.Clamp(leaderLat + side * 6, -8, 8);
                r.Hold = 1.6f;
                if (behindHuman == LocalHuman) Cued?.Invoke(r, Cue.Slingshot);
                else if (behindHuman >= 0) SlingshotPast(r, behindHuman);
            }
        }

        int GoldFor(Racer r, float w)
        {
            if (r.GoldTarget >= 0)
            {
                var g = golds[r.GoldTarget];
                if (w > g.S + 6 || w < g.S - 160) r.GoldTarget = -1;
                return r.GoldTarget;
            }
            int lap = Mathf.FloorToInt(r.Progress / T.Length);
            if (r.GoldLap == lap) return -1;
            for (int k = 0; k < golds.Count; k++)
            {
                var g = golds[k];
                if (w < g.S - 130 || w > g.S - 110) continue;
                r.GoldLap = lap;
                float chance = r.Persona == Persona.Ace ? .85f : r.Persona == Persona.Trickster ? .6f : .3f;
                if (Rand(0, 1) < chance) { r.GoldTarget = k; return k; }
            }
            return -1;
        }

        void TakeGold(Racer r, int k)
        {
            var g = golds[k];
            r.GoldTarget = -1;
            if (new Vector2(r.Lat - g.Lat, r.Vert - g.Vert).magnitude > 5) return;
            if (g.HiHat && HatOpen != null && HatOpen() < .55f)
            {
                r.Spin = 360; r.Slow = 1.2f; r.Speed *= .85f;
                NetSay(SkyjackNetEventKind.Clang, r, k);
                Cued?.Invoke(r, Cue.Clang);
                return;
            }
            r.Boost = 2.4f;
            NetSay(SkyjackNetEventKind.Gold, r, k);
            Cued?.Invoke(r, Cue.Gold);
        }

        // ---------------------------------------------------------------- attacks
        /// <summary>0 to 1: you keep being hit and neither dodge nor answer, so they leave more air between two notes (SkyjackRun).</summary>
        internal float Mercy;
        float answerRest; // seconds until a hit of yours may bring the next note forward

        void Attack(Racer r, int i, float dt)
        {
            r.Cooldown -= dt;
            // Ahead of a flying human (8-90 m, within 110 m): drop a sour-chord mine on their line.
            if (r.MineCooldown <= 0 && NearestHuman(r, out _, out _, true) >= 0)
            {
                float chance = r.Persona == Persona.Bruiser || r.Grudge > 0 ? .45f : r.Persona == Persona.Trickster ? .35f : r.Persona == Persona.Ace ? .1f : .2f;
                r.MineCooldown = Rand(10, 16);
                if (Rand(0, 1) < chance) DropMine(i);
            }
            if (r.Cooldown > 0) return;
            // Behind a human: fire forward at them (kart rules). Ahead of one: they lob notes back over their shoulder, which
            // you see coming (TREBLE only when you have shot at her, or on the final lap). The nearest human in range is the target.
            int target = NearestHuman(r, out bool rear, out _, false);
            if (target >= 0)
            {
                Fire(i, -1, rear, target);
                switch (r.Persona)
                {
                    case Persona.Ace: r.Cooldown = Rand(9, 13); break;
                    case Persona.Bruiser: r.Cooldown = Rand(5.5f, 8.5f); break;
                    case Persona.Grudge: r.Cooldown = r.Grudge > 0 ? Rand(3.5f, 5) : Rand(7, 11); break;
                    default: r.Cooldown = Rand(7.5f, 11); break;
                }
                // One note at a time, every 12 to 18 s while somebody is in range (8 to 13 s until 0.5.5, when you could still shoot back).
                Humans[target].FireCooldown = (Rand(12, 18) + (1 - craft) * 3) * (target == LocalHuman ? 1 + .8f * Mercy : 1);
                if (target == LocalHuman) answerRest = 5.5f;
                return;
            }
            // Rivals scrap with each other, mostly where their mark can see it.
            float nearYou = Mathf.Abs(r.Progress - Humans[r.Mark].Progress) < 160 ? .35f : .08f;
            if (rng.NextDouble() < dt * nearYou)
            {
                for (int j = 0; j < All.Count; j++)
                {
                    if (j == i || All[j].Finish >= 0) continue;
                    Vector3 t = All[j].Position - r.Position;
                    float dj = t.magnitude;
                    if (dj > 12 && dj < 70 && Vector3.Dot(t / dj, r.Forward) > .6f) { Fire(i, j); r.Cooldown = Rand(4, 8); break; }
                }
            }
        }

        // The nearest flying human this rival can mine (mine: it leads them by 8-90 m, within 110 m) or shoot (behind them
        // within 15-170 m and facing them; or 18-95 m ahead looking back), or -1.
        int NearestHuman(Racer r, out bool rear, out float distance, bool mine)
        {
            rear = false; distance = float.MaxValue;
            int best = -1;
            bool rough = r.Persona != Persona.Ace || r.Grudge > 0 || r.Sore > 0 || finalLap;
            for (int k = 0; k < HumanCount; k++)
            {
                ref Human h = ref Humans[k];
                if (!h.Active || !h.Flying || (!mine && h.FireCooldown > 0)) continue;
                float gap = r.Progress - h.Progress;
                Vector3 to = h.Eye - r.Position;
                float d = to.magnitude;
                if (d >= distance) continue;
                if (mine)
                {
                    if (gap > 8 && gap < 90 && d < 110) { best = k; distance = d; }
                    continue;
                }
                bool behind = gap < 0 && d > 15 && d < 170 && Vector3.Dot(to / d, r.Forward) > .4f;
                bool over = rough && gap > 18 && gap < 95 && d < 100 && Vector3.Dot(to / d, -r.Forward) > .5f;
                if (behind || over) { best = k; distance = d; rear = !behind; }
            }
            return best;
        }

        void Bump(Racer r, Vector3 eye, Vector3 playerVelocity)
        {
            Vector3 body = eye - Vector3.up * .7f;
            Vector3 d = body - r.Position;
            // WARP goes through people: ramming a rival throws it off the line, and its WARP does the same to you.
            if (PlayerWarping) { if (d.sqrMagnitude < 4.2f * 4.2f && r.Immune <= 0) Rammed(r, d, playerVelocity); return; }
            if (r.BumpCooldown > 0) return;
            if (d.sqrMagnitude > (r.Warp > 0 ? 3.6f * 3.6f : RacerRadius * RacerRadius)) return;
            r.BumpCooldown = 3.5f;
            float w = T.Wrap(r.Progress);
            Vector3 push = Vector3.ProjectOnPlane(d, T.Forward(w));
            if (push.sqrMagnitude < 1e-3f) push = T.Right(w);
            push.Normalize();
            // Shove the rival the other way; if you rammed it from behind it also loses a little speed.
            r.Lat -= Vector3.Dot(push, T.Right(w)) * 3; r.Vert -= Vector3.Dot(push, T.Up(w)) * 3;
            r.LatTarget = r.Lat; r.VertTarget = r.Vert; r.Hold = .8f;
            r.Spin += 140;
            if (Vector3.Dot(playerVelocity, r.Forward) > r.Speed) r.Speed *= .9f;
            LastBumpPush = push;
            Cued?.Invoke(r, r.Warp > 0 ? Cue.WarpedYou : Cue.Bump);
            // (online, a host's bump on a remote human is BumpRemote: the human's member applies the push)
        }

        // The player's slipstream: strongest 3 m behind a rival on its line, fading out by 30 m and a few metres aside.
        float Slipstream(Vector3 eye, Vector3 velocity, out Racer leader)
        {
            leader = null;
            float speed = velocity.magnitude;
            if (speed < 15) return 0;
            Vector3 dir = velocity / speed;
            float best = 0;
            foreach (var r in All)
            {
                if (r.Finish >= 0) continue;
                Vector3 d = r.Position - eye;
                float along = Vector3.Dot(d, dir);
                if (along < 3 || along > 30) continue;
                float side = (d - dir * along).magnitude;
                float width = 3 + along * .07f;
                if (side > width) continue;
                float s = (1 - (along - 3) / 27) * (1 - side / width);
                if (s > best) { best = s; leader = r; }
            }
            return best;
        }

        // ---------------------------------------------------------------- dressing
        void Trail(Racer r, float dt)
        {
            r.TrailClock += dt;
            if (r.TrailClock >= .05f || r.TrailCount == 0)
            {
                r.TrailClock = 0;
                for (int k = r.Trail.Length - 1; k > 0; k--) r.Trail[k] = r.Trail[k - 1];
                r.TrailCount = Mathf.Min(r.Trail.Length, r.TrailCount + 1);
            }
            r.Trail[0] = r.Position + r.Body.localRotation * (FlameAt(r.Look) - Vector3.forward * .1f) * Scale;
            if (!racing || r.TrailCount < 2) { r.TrailMesh.Clear(); return; }
            float width = .36f * (1 + r.Draft * .6f + (r.Boost > 0 ? .4f : 0) + (r.Warp > 0 ? 1.6f : r.Flange > 0 ? .8f : 0));
            for (int k = 0; k < r.TrailCount - 1; k++)
            {
                Vector3 a = r.Trail[k], b = r.Trail[k + 1];
                Vector3 side = Vector3.Cross(Vector3.up, b - a);
                if (side.sqrMagnitude < 1e-6f) continue;
                side.Normalize();
                // Thinner toward the tail, and gone where it would hang across your face.
                float w0 = width * (1 - k / (float)r.TrailCount) * NearFade(a), w1 = width * (1 - (k + 1) / (float)r.TrailCount) * NearFade(b);
                if (w0 + w1 < .01f) continue;
                int col = Mix(0xfff6db, r.Colour, k / (r.Warp > 0 ? 14f : 6f));
                B.Quad(a - side * w0, a + side * w0, b + side * w1, b - side * w1, col, 1 - .3f * k / r.TrailCount);
            }
            B.Into(r.TrailMesh);
        }

        float NearFade(Vector3 p) { float d = (p - trailEye).magnitude; return Mathf.Clamp01((d - 4) / 14); }
        Vector3 trailEye;
        static int Mix(int a, int b, float f)
        {
            f = Mathf.Clamp01(f); int m = 0;
            for (int s = 0; s <= 16; s += 8) m |= Mathf.RoundToInt(Mathf.Lerp(a >> s & 255, b >> s & 255, f)) << s;
            return m;
        }

        void Tag(Racer r, Vector3 head)
        {
            Vector3 at = r.Position + Vector3.up * TagHeight(r.Look);
            Vector3 look = at - head;
            float d = look.magnitude;
            bool show = d < 160 && d > 3;
            if (r.Tag.gameObject.activeSelf != show) r.Tag.gameObject.SetActive(show);
            if (!show) return;
            r.Tag.transform.localPosition = at + Vector3.up * (d * .015f);
            r.Tag.transform.localRotation = Quaternion.LookRotation(look);
            r.Tag.transform.localScale = Vector3.one * (Mathf.Clamp(d / 10f, .6f, 9f) * TagSize);
            if (r.TagPlace != r.Place) { r.TagPlace = r.Place; r.Tag.text = r.Place + " " + r.Name; }
            Color ink = r.Slow > 0 ? Color.white : r.Ink;
            if (r.Tag.color != ink) r.Tag.color = ink;
        }

        // A rival's signature riff (its instrument, from where it is), for overtakes and taunts.
        internal void PlayRiff(Racer r, int notes = 3)
        {
            if (music == null || r.RiffCooldown > 0) return;
            r.RiffCooldown = 5;
            for (int k = 0; k < notes && k < RiffSteps.Length; k++)
                music.PlayAt(r.Voice, r.Root + RiffSteps[k], .48f, root.position + r.Position + r.Forward * (k * .5f), k * .05859375f);
        }

        // ---------------------------------------------------------------- sour notes and mines
        Shot FreeShot()
        {
            foreach (var s in shots) if (!s.Live) { s.Yours = false; s.Echo = -1; s.FromSlot = 255; s.Home = 0; return s; }
            return null;
        }

        // target >= 0: a rival; target < 0: the human Humans[human] (offline: you).
        void Fire(int from, int target, bool rear = false, int human = -1)
        {
            var s = FreeShot();
            if (s == null) return;
            if (target < 0 && human < 0) human = LocalHuman;
            s.Live = true; s.Mine = false; s.Judged = false; s.Closest = float.MaxValue; s.Rear = rear; s.Whooshed = false;
            s.From = from; s.Target = target; s.Human = target < 0 ? human : -1; s.Charge = target < 0 ? ChargeAtPlayer : ChargeAtRival; s.Life = ShotLife; s.Vel = Vector3.zero;
            s.Id = ++shotSeq;
            s.Pos = All[from].Position; s.T.gameObject.SetActive(true);
            bool atYou = target < 0 && human == LocalHuman;
            music?.PlayAt(SkyjackVoice.Charge, 60, atYou ? .75f : .45f, root.position + s.Pos);
            // Decoys draw fire: three shots in four go for an echo while there is one.
            if (target < 0 && Rand(0, 1) < .75f) { s.Echo = EchoNear(human, All[from].Position); if (s.Echo >= 0) atYou = false; }
            if (All[from].Fuzz > 0) s.Home = .95f;
            if (s.Echo < 0) NetFired(s);
            if (atYou) { ShotsAtPlayer++; Cued?.Invoke(All[from], Cue.Incoming); }
        }

        void DropMine(int from)
        {
            var s = FreeShot();
            if (s == null) return;
            var r = All[from];
            s.Live = true; s.Mine = true; s.Judged = false; s.Closest = float.MaxValue;
            s.From = from; s.Target = -1; s.Human = -1; s.Charge = 0; s.Life = MineLife;
            s.Id = ++shotSeq;
            s.Pos = r.Position - r.Forward * 3; s.Vel = r.Forward * 4;
            s.T.gameObject.SetActive(true);
            s.T.localPosition = s.Pos; s.T.localScale = Vector3.one * .05f;
            music?.PlayAt(SkyjackVoice.Sour, 48, .5f, root.position + s.Pos);
            MinesDropped++;
            NetFired(s);
            Cued?.Invoke(r, Cue.MineDropped);
        }

        void StepShots(float dt)
        {
            ref Human me = ref Humans[LocalHuman];
            Vector3 eye = me.Eye, playerVelocity = me.Velocity;
            bool playerFlying = me.Flying;
            foreach (var s in shots)
            {
                if (!s.Live) continue;
                if (s.Yours || s.FromSlot != 255 || s.Echo >= 0) { if (StepTrickShot(s, dt, eye, playerFlying)) continue; }
                var from = All[s.From];
                if (s.Mine) { StepMine(s, dt, eye, playerFlying); continue; }
                bool atHuman = s.Target < 0, atYou = atHuman && s.Human == LocalHuman;
                // A note at another human flies at where that human is shown; only that human's member judges it.
                ref Human mark = ref Humans[atHuman && s.Human >= 0 && s.Human < HumanCount ? s.Human : LocalHuman];
                if (s.Charge > 0)
                {
                    float charge = s.Target < 0 ? ChargeAtPlayer : ChargeAtRival;
                    s.Charge -= dt;
                    s.Pos = from.Position + from.Forward * (s.Rear ? -3.2f : 3.2f) + Vector3.up * 1.4f;
                    s.T.localPosition = s.Pos;
                    s.T.localScale = Vector3.one * Mathf.Lerp(.3f, 1.9f, 1 - s.Charge / charge);
                    s.T.localRotation = Quaternion.LookRotation(from.Forward) * Quaternion.AngleAxis(clock * 400, Vector3.forward);
                    if (s.Charge <= 0)
                    {
                        float spread = from.Persona == Persona.Ace ? 3 : from.Persona == Persona.Bruiser ? 5 : 4.5f;
                        Vector3 error = UnityEngine.Random.insideUnitSphere * spread;
                        s.OnTarget = error.magnitude < 2.2f; // would hit if you held your line: only these count as dodges
                        Vector3 goal = atHuman ? mark.Eye + error : All[s.Target].Position;
                        Vector3 vel = atHuman ? mark.Velocity : All[s.Target].Velocity;
                        float t = (goal - s.Pos).magnitude / ShotSpeed;
                        s.Vel = ((goal + vel * t) - s.Pos).normalized * ShotSpeed;
                        music?.PlayAt(SkyjackVoice.Sour, 60, .5f, root.position + s.Pos);
                    }
                    continue;
                }
                Vector3 prev = s.Pos;
                if (s.Target >= 0) s.Vel = Vector3.RotateTowards(s.Vel, All[s.Target].Position - s.Pos, 5 * dt, 0);
                // Gentle homing on the player until the last 14 m: it follows you round a bend, but a hard late turn
                // still dodges it, and you can shoot it down.
                else if (!s.Judged && mark.Active && (mark.Eye - s.Pos).sqrMagnitude > 22 * 22 && Vector3.Dot(mark.Eye - s.Pos, s.Vel) > 0)
                    s.Vel = Vector3.RotateTowards(s.Vel, mark.Eye - s.Pos, Mathf.Max(HomingPlayer, s.Home) * dt, 0);
                s.Pos += s.Vel * dt;
                s.Life -= dt;
                s.T.localPosition = s.Pos;
                s.T.localScale = Vector3.one * 1.9f;
                s.T.localRotation = Quaternion.LookRotation(s.Vel) * Quaternion.AngleAxis(clock * 500, Vector3.forward);
                TracerStep(s);
                if (atYou)
                {
                    float miss = SegmentDistance(prev, s.Pos, eye);
                    if (playerFlying && miss < (PlayerWarping ? 4 : 5) && (PlayerWarping || PlayerParry)) { Deflect(s, from); continue; }
                    if (playerFlying && miss < 2.4f && me.Immune <= 0)
                    {
                        Kill(s);
                        from.Boost = 2.4f;
                        NetShotHitYou(s, from);
                        Cued?.Invoke(from, Cue.HitYou);
                        continue;
                    }
                    s.Closest = Mathf.Min(s.Closest, miss);
                    // Judge a near miss once the note has gone past you.
                    if (!s.Judged && Vector3.Dot(s.Pos - eye, s.Vel) > 0 && Vector3.Dot(prev - eye, s.Vel) <= 0)
                    {
                        s.Judged = true;
                        if (s.Closest < 14) Whoosh(s);
                        if (playerFlying && s.OnTarget && s.Closest < 9) Cued?.Invoke(from, Cue.Dodged);
                    }
                    if (s.Life <= 0) Kill(s);
                }
                else if (atHuman)
                {
                    if (!s.Judged && mark.Active && Vector3.Dot(s.Pos - mark.Eye, s.Vel) > 0) s.Judged = true; // past them: stop homing
                    if (s.Life <= 0) Kill(s);
                }
                else if ((All[s.Target].Position - s.Pos).magnitude < 3.6f)
                {
                    var hit = All[s.Target];
                    if (Puppets) Burst(hit.Index, hit.Position, hit.Forward * hit.Speed, 5, 8); // the host decides the slowdown
                    else if (hit.Immune <= 0) { Burst(hit.Index, hit.Position, hit.Forward * hit.Speed, 5, 8); hit.Slow = 1.6f; hit.Speed *= .8f; hit.Spin = 540; hit.Immune = 1; from.Boost = 1.6f; }
                    Kill(s);
                }
                else if (s.Life <= 0) Kill(s);
            }
        }

        void StepMine(Shot s, float dt, Vector3 eye, bool playerFlying)
        {
            s.Vel = Vector3.MoveTowards(s.Vel, Vector3.zero, dt * 3);
            s.Pos += s.Vel * dt + Vector3.up * Mathf.Sin(clock * 3 + s.From) * .4f * dt;
            s.Life -= dt;
            s.T.localPosition = s.Pos;
            float grow = Mathf.Clamp01((MineLife - s.Life) * 3);
            float fade = Mathf.Clamp01(s.Life * 2);
            s.T.localScale = Vector3.one * (1.6f * grow * fade + .05f);
            s.T.localRotation = Quaternion.Euler(0, clock * 140 + s.From * 70, Mathf.Sin(clock * 2) * 25);
            if (s.Life <= 0) { Kill(s); return; }
            if (playerFlying && PlayerWarping && (eye - s.Pos).magnitude < 4.5f) { Kill(s); Burst(All.Count, s.Pos, Vector3.zero, 8, 9); NetMineGone(s, Humans[LocalHuman].Slot, 0); return; }
            if (playerFlying && (eye - s.Pos).magnitude < 3.2f && Humans[LocalHuman].Immune <= 0)
            {
                Kill(s);
                NetMineGone(s, Humans[LocalHuman].Slot, .35f);
                Cued?.Invoke(All[s.From], Cue.MineHitYou);
                return;
            }
            if (Puppets) return; // the host decides which rivals run into mines
            foreach (var r in All)
            {
                if (r.Immune > 0 || r.Warp > 0 || (r.Index == s.From && s.Life > MineLife - 2.5f)) continue;
                if ((r.Position - s.Pos).sqrMagnitude > 3.2f * 3.2f) continue;
                Burst(r.Index, r.Position, r.Forward * r.Speed, 5, 8);
                r.Slow = 1.4f; r.Speed *= .85f; r.Spin = 360; r.Immune = 1;
                music?.PlayAt(SkyjackVoice.Sour, 48, .6f, root.position + s.Pos);
                NetMineGone(s, r.Slot, .35f);
                Kill(s);
                return;
            }
        }

        void Kill(Shot s) { s.Live = false; s.T.gameObject.SetActive(false); TracerStep(s); }

        // The player's bullet segment (race-root space). Pops notes and mines in flight (each pop cues Popped),
        // returns the rival hit, if any, and makes rivals the bullet only just missed jink away.
        // Online guest: rivals are host puppets, so a hit only bursts here; SkyjackRun sends the claim and the host applies it.
        // A rival has a bar (0.3.1): three CX4 hits or six from a rifle empty it, and only then it spins out. It fills again when you
        // stop hitting it. damage < 0: everyone races with the CX4 rules, whatever they hold.
        internal const float WoundLimit = 112, HeadlinerLimit = 150, PlainHit = 38;
        internal static float LimitOf(Racer r) => r.Look >= BandSize ? HeadlinerLimit : WoundLimit;
        internal Racer Shoot(Vector3 from, Vector3 to, float damage = -1, long bullet = 0)
        {
            ShootEchoes(from, to);
            foreach (var s in shots)
                if (s.Live && !s.Yours && s.Charge <= 0 && SegmentDistance(from, to, s.Pos) < 2.8f)
                {
                    Kill(s);
                    Burst(All.Count, s.Pos, Vector3.zero, s.Mine ? 8 : 6, 9);
                    music?.PlayAt(SkyjackVoice.Hat, 60, .7f, root.position + s.Pos);
                    if (s.Mine) NetMineGone(s, Humans[LocalHuman].Slot, 0);
                    if (s.Target < 0 && (s.Mine || s.Human == LocalHuman) && s.FromSlot == 255) Cued?.Invoke(All[s.From], Cue.Popped);
                }
            Racer best = null; float bestD = RivalHitRadius;
            foreach (var r in All)
            {
                float d = SegmentDistance(from, to, r.Position);
                if (d < bestD && r.Immune <= 0 && r.Warp <= 0) { best = r; bestD = d; }
            }
            if (!Puppets)
                foreach (var r in All)
                {
                    if (r == best || r.Alert > 0 || r.Finish >= 0 || SegmentDistance(from, to, r.Position) > 11) continue;
                    // Near miss: they flinch to a new line; the trickster barrel-rolls away.
                    r.Alert = r.Persona == Persona.Trickster ? 1.4f : .9f;
                    float w = T.Wrap(r.Progress);
                    Vector3 away = Vector3.ProjectOnPlane(r.Position - from, T.Forward(w));
                    r.LatTarget = Mathf.Clamp(r.Lat + Mathf.Sign(Vector3.Dot(away, T.Right(w)) + .01f) * Rand(4, 7), -8.5f, 8.5f);
                    r.VertTarget = Mathf.Clamp(r.Vert + Rand(-3, 3), -5, 5);
                    if (r.Persona == Persona.Trickster) { r.Roll = 360; Cued?.Invoke(r, Cue.Jinked); }
                }
            if (best == null) return null;
            // A bullet's path arrives in pieces: it counts once per racer.
            if (bullet != 0 && best.LastBullet == bullet) return null;
            best.LastBullet = bullet;
            if (!Wounded(best, damage >= 0 ? damage : PlainHit)) return null;
            if (Puppets) { Burst(best.Index, best.Position, best.Forward * best.Speed, BurstPerRacer, 12); return best; }
            ApplyHit(best, LocalHuman);
            Cued?.Invoke(best, Cue.HitByYou);
            return best;
        }

        // A human's bullet hit this rival (you, or a remote human's accepted claim on the host).
        internal void ApplyHit(Racer best, int shooter)
        {
            Burst(best.Index, best.Position, best.Forward * best.Speed, BurstPerRacer, 12);
            best.Speed *= .65f; best.Slow = 2.6f; best.Spin = 720; best.Immune = 1.2f;
            best.Grudge = best.Persona == Persona.Grudge ? 8 : 3; best.Wound = 0;
            best.Cooldown = Mathf.Min(best.Cooldown, best.Persona == Persona.Grudge ? 2.5f : 6);
            // While the grudge lasts the rival paces and hunts whoever shot it.
            if (shooter >= 0 && shooter < HumanCount) best.Mark = shooter;
            music?.PlayAt(SkyjackVoice.Sour, 48, .8f, root.position + best.Position);
        }

        internal int LiveShots { get { int n = 0; foreach (var s in shots) if (s.Live) n++; return n; } }
        internal int LiveMines { get { int n = 0; foreach (var s in shots) if (s.Live && s.Mine) n++; return n; } }
    }
}
#endif
