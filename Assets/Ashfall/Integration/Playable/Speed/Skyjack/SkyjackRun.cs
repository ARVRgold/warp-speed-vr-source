#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI.Zine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // A race: three laps against the band. Rings top up the jetpack (gold rings fill it) and kick you along; shooting a
    // rival steals their speed, and their sour notes steal yours. The course itself (scenery, moving parts, song) is the
    // stage's (SkyjackStage) and outlives the run, so AGAIN is a countdown. A time trial is the same thing alone, one lap
    // against a ghost (SkyjackRun.Trial.cs).
    public sealed partial class SkyjackRun : MonoBehaviour
    {
        internal const int RaceLaps = 3;
        internal int Laps => plan.Laps;
        static int N => T.GateS.Length;
        float Gap => T.GapBefore(Passed);

        enum Phase { Intro, Countdown, Race, Done }
        Phase phase;
        int count;
        RacePlan plan = new RacePlan();
        SkyjackStage stage; bool ownStage;
        // The world clock reads this at the green light: the song's first bar, so GO lands on the downbeat.
        float goAt = 5.4f, countStep = 1;
        internal RacePlan Plan => plan;
        internal static float GoAt(SkyjackCourse c) { float bar = 240f / c.Bpm; return c.Bpm == 128 ? 5.4f : SkyjackScore.LeadBars(c.Bpm) * bar + bar / 8; }
        internal static float CountStep(SkyjackCourse c) => c.Bpm == 128 ? 1 : 120f / c.Bpm;

        public int Passed { get; private set; }
        public int Retries { get; private set; }
        public int Gold { get; private set; }
        public const float RingFuel = .25f;
        public bool Complete { get; private set; }
        public bool Racing => phase == Phase.Race;
        public bool Airborne => airborne;
        public float Seconds { get; private set; }
        public int Place { get; private set; } = 6;
        public int Lap => Mathf.Clamp(Passed == 0 ? 1 : (Passed - 1) / N + 1, 1, Laps);
        public float Progress { get; private set; } = -64;
        internal readonly List<float> LapTimes = new List<float>();
        internal int RivalHits, HitsTaken, CymbalHits, ShotsDodged;
        internal SkyjackRacers Racers => racers;
        float NextAbs => T.GateAbs(Passed);
        /// <summary>Which parts of the song play: laps bring them in, HEAT brings one more, WARP brings everything.</summary>
        internal int SongLap => SpeedHeat.Warping ? 3 : plan.Trial ? 1 + SpeedHeat.Steps / 2 : Lap + (SpeedHeat.Live && SpeedHeat.Steps >= 3 ? 1 : 0);
        public Vector3 Goal => transform.position + T.At(T.GateS[Passed % N]);
        public Vector3 Ahead(float metres) => transform.position + T.At(Progress + metres);

        // Editor smoke-test surface (the editor assembly cannot see internals).
        public static float TrackLength => T.Length;
        public static int RingCount => N;
        public static Vector3 TrackPoint(float s) => T.At(s);
        public static float SectionS(string name)
        {
            switch (name)
            {
                case "neck": return 250;
                case "soundhole": return T.ControlS[T.Soundhole] - 30;
                case "inside": return T.ControlS[T.Soundhole] + 75;
                case "kick": return T.ControlS[T.Kick] - 80;
                case "hihat": return T.ControlS[T.Cymbals] - 40;
                case "horn": return T.ControlS[T.HornIn] - 70;
                case "coil": return T.ControlS[T.HornIn] + 260;
                case "bell": return T.ControlS[T.HornOut] + 20;
                case "keys": return T.ControlS[T.Keys] + 20;
                case "piano": return T.ControlS[T.Piano] - 20;
                case "organ": return T.ControlS[T.Organ] + 60;
                case "harp": return T.ControlS[T.Harp] - 120;
                case "chicane": return T.ControlS[T.Chicane] + 40;
                case "weave": return T.ControlS[T.Organ] + 200;
                case "corkscrew": return T.ControlS[T.Corkscrew] + 120;
                default: return 0;
            }
        }
        public int RivalCount => racers.All.Count;
        public Vector3 RivalPosition(int i) => transform.position + racers.All[i].Position;
        public float RivalProgress(int i) => racers.All[i].Progress;
        public string RivalName(int i) => racers.All[i].Name;
        public bool RivalSlowed(int i) => racers.All[i].Slow > 0;
        public float RivalFinish(int i) => racers.All[i].Finish;
        public int LiveSourNotes => racers.LiveShots;
        public int CarvedCount => world.Carved;
        public int HitsOnRivals => RivalHits;
        public int HitsTakenFromRivals => HitsTaken;
        public float[] LapSeconds => LapTimes.ToArray();
        public Vector3 Facing => T.Forward(Progress);
        public int GoldCount => world.Golds.Count;
        public Vector3 GoldCentre(int i) => transform.position + world.Golds[i].Centre;
        public bool GoldUsedThisLap(int i) => goldLap[i] == Lap;
        public int HazardCount => world.Hazards.Count;
        public int HazardHitCount => HazardHits;
        public int RivalBonkCount => racers.RivalBonks;
        public int ShotWhooshes => racers.Whooshes;
        public int RivalBonks(int i) => racers.All[i].Bonks;
        // A careful pilot's aim point `ahead` metres up the line, moved onto a line clear of the next hazard (smoke test).
        public Vector3 PilotAim(float ahead, out bool dodging)
        {
            float w = T.Wrap(Progress);
            Vector3 local = Eye - T.At(w);
            Vector2 line = racers.PilotLine(w, loop.Rig.MotionVelocity.magnitude, Vector3.Dot(local, T.Right(w)), Vector3.Dot(local, T.Up(w)), out dodging);
            return transform.position + (dodging ? T.Offset(Progress + ahead, line.x, line.y) : T.At(Progress + ahead));
        }

        R23PlayableLoop loop;
        SkyjackWorld world;
        SkyjackRacers racers;
        SkyjackMusic music;
        SkyjackScore score;

        internal bool StepScore(float dt, bool active, float gain, float effects)
        {
            music.SetEffects(effects);
            return score.Step(dt, net == null ? world.Clock : net.RaceTime + goAt, active, gain);
        }
        Vector3 last, padAt;
        bool airborne;
        float stranded, nextClock, finishHold, boostCooldown, goldGrace = -1;
        string result;
        readonly int[] goldLap = new int[8];
        ZineHudBand Band => loop.UI.HudBand;
        Vector3 Eye => loop.Rig.Head.transform.position - transform.position;

        public void Initialize(R23PlayableLoop owner) => Initialize(owner, null);
        internal void Initialize(R23PlayableLoop owner, ISkyjackNet net) => Initialize(owner, net, new RacePlan(), null, false);

        // net == null: an offline race. Otherwise an online race (SkyjackRun.Online.cs). stage == null: SOUNDHOLE, built now.
        // again: the same stage is flown once more, so only the countdown plays.
        internal void Initialize(R23PlayableLoop owner, ISkyjackNet net, RacePlan plan, SkyjackStage stage, bool again)
        {
#if UNITY_EDITOR
            if (net == null && EditorNet != null) { net = EditorNet; EditorNet = null; } // editor loopback test
#endif
            loop = owner;
            this.net = net;
            this.plan = plan;
            transform.position = SkyjackStage.Home;
            if (stage == null) { stage = SkyjackStage.Create(owner.transform); stage.PrepareNow(plan.Course); ownStage = true; }
            this.stage = stage;
            world = stage.World; music = stage.Music; score = stage.Score;
            score.Race = this;
            T.Load(plan.Course);
            if (plan.Course.Reversed) T.Reverse(); // Load puts the forward line back; the stage's world is already turned round
            goAt = GoAt(plan.Course); countStep = CountStep(plan.Course);
            music.SetEffects(loop.UI.Settings.SfxVolume);
            // This run's own shapes (rivals, trails, boards) share the course's material and go when the run goes.
            Builder = new SkyjackMesh(transform, world.Material, ownMeshes);
            gridAt = StartPad(0);
            racers = net == null ? new SkyjackRacers(transform, Builder, world.Material, music, plan)
                : new SkyjackRacers(transform, Builder, world.Material, music, net, OnlineSetup(), plan);
            if (net == null) racers.Form = 1 + RaceForm.Value;
            HookRivals();
            world.MomentPassed += Moment;
            if (net != null) OnlineDress();
            loop.Gameplay.LocalBulletSegment += Bullet;
            if (Band != null) Band.LiveObjective = Objective;
            for (int i = 0; i < goldLap.Length; i++) goldLap[i] = -1;
            world.ShowGates(0);
            GroovesBuild();
            FlightLog.Begin();
            if (again && !plan.Trial) world.SetClock(Mathf.Max(0, goAt - 3 * countStep - .4f));
            if (plan.Trial) TrialBegin();
            else
            {
                Respawn(true);
                string title = plan.Heading ?? (net != null ? plan.Course.Title + " ONLINE" : plan.Course.Title);
                string sub = net != null ? (remoteCount + 1) + " pilots   /   3 laps   /   blades and pedals" : plan.Duel >= 0 ? "one on one   /   3 laps" : "3 laps   /   ride their slipstream, cut them as you pass";
                if (!again) Band?.Slam(title, sub, Color.cyan, Color.black, 2.4f);
                if (!again) Greeting();
            }
            Debug.Log("ENCORE track " + T.Length.ToString("0") + " m, " + N + " rings, carved " + world.Carved + (net == null ? "" :
                "; online " + (net.IsHost ? "host" : "guest") + " slot " + net.OwnSlot + ", " + (remoteCount + 1) + " humans, " + racers.All.Count + " rivals"));
        }

        internal SkyjackMesh Builder { get; private set; }
        readonly List<Mesh> ownMeshes = new List<Mesh>();

        // SOUNDHOLE's strip has always stood at the origin. Elsewhere it hangs under the line, 64 m before the lap ring.
        Vector3 StartPad(int row)
        {
            if (plan.Course == SkyjackCourses.Soundhole && row == 0) return Vector3.zero;
            float s = -64 - row * 16;
            return T.At(s) - Vector3.up * 5.5f;
        }

        void Moment(SkyjackMoment m) { if (!string.IsNullOrEmpty(m.text) && phase == Phase.Race && !Complete) Band?.Say(plan.Course.Title, Color.yellow, m.text); }

        public void Detach()
        {
            AbandonProgression();
            if (loop.Gameplay != null) loop.Gameplay.LocalBulletSegment -= Bullet;
            if (racers != null) UnhookRivals();
            if (world != null) world.MomentPassed -= Moment;
            TricksEnd();
            if (loop.UI != null) Band?.ClearCampaign();
            if (score != null && score.Race == this) { score.Race = null; score.Rewind(); }
            if (posters != null) posters.Close();
            gameObject.SetActive(false);
            if (ownStage && stage != null) Destroy(stage.gameObject);
        }

        void OnDestroy()
        {
            OnlineDispose(); grooves?.Dispose(); racers?.Dispose();
            foreach (var m in ownMeshes) Destroy(m);
        }

        void Respawn(bool start)
        {
            spin = 0;
            if (plan.Trial) { TrialRestart(); return; }
            if (!start && !Complete && SpeedToybox.AirDrop) { AirRespawn(); return; }
            Vector3 at, goal;
            if (start) { at = gridAt; goal = T.At(0); }
            else
            {
                float pad = NextAbs - Gap * .55f;
                at = T.At(pad) - T.Up(pad) * 4.6f;
                goal = T.At(NextAbs);
            }
            padAt = at;
            world.PlacePad(at, goal);
            Physics.SyncTransforms();
            loop.Climbing.ResetMotion();
            loop.Activities.ResetRound();
            loop.Rig.SetSpawn(transform.position + at + Vector3.up * .04f, transform.position + goal);
            loop.Rig.ChargeSkyjackPack();
            loop.Calibration.NotifyRootPoseReset();
            last = Eye;
            airborne = false;
            stranded = 0;
        }

        // 0.3.0: you come back in the air, gliding at the next ring, never into a moving obstacle.
        internal const float RespawnSpeed = 27;
        void AirRespawn()
        {
            float back = Gap * .6f, s = NextAbs - back;
            for (int tries = 0; tries < 7; tries++)
            {
                bool clear = true;
                for (float d = 0; d <= back && clear; d += 5) clear = world.HazardClear(T.At(s + d), 3.2f, world.Clock + d / RespawnSpeed);
                if (clear) break;
                s -= 6; back += 6;
            }
            FlyIn(s, RespawnSpeed);
            racers.ShieldPlayer(1.5f);
            hazardImmune = 4; // you are slower than the check above assumes: the obstacle that threw you out must not get you again on the way in
            SpeedModifierBus.RaiseSfx("respawn_drop", Vector3.zero, .7f);
        }

        // Puts you on the line at s, already flying along it.
        void FlyIn(float s, float speed)
        {
            Vector3 at = T.At(s);
            loop.Climbing.ResetMotion();
            loop.Activities.ResetRound();
            loop.Rig.SetAirSpawn(transform.position + at - Vector3.up * 1.6f, (T.Forward(s) + Vector3.up * .04f).normalized * speed);
            loop.Rig.ChargeSkyjackPack();
            loop.Calibration.NotifyRootPoseReset();
            Physics.SyncTransforms();
            padAt = at;
            world.HidePad();
            last = Eye;
            airborne = true;
            stranded = -1.5f;
            Lift();
        }

        static string Ordinal(int n) => n + (n == 1 ? "ST" : n == 2 ? "ND" : n == 3 ? "RD" : "TH");
        static string Clock(float s) => Mathf.FloorToInt(s / 60) + ":" + (s % 60).ToString("00.0");

        bool Objective(out Vector3 worldPos, out string action, out float metres)
        {
            worldPos = Goal;
            metres = Complete ? -1 : Vector3.Distance(Eye, T.At(T.GateS[Passed % N]));
            action = Complete ? result : phase != Phase.Race ? "GET READY" : !airborne ? "RUN ONTO THE ARROWS" : plan.Trial ? "ONE LAP   BEAT THE GHOST" :
                "LAP " + Lap + "/" + Laps + (held != SkyjackPedal.None ? "   TRIGGER: " + SkyjackPedals.Name(held) : racers.Beside(Eye, BladeReach + 3) != null ? "   SWING YOUR BLADE" : Place > 1 ? "   PASS THEM" : "   STAY AHEAD");
            return true;
        }

        void Bullet(Vector3 origin, Vector3 from, Vector3 to)
        {
            if (phase != Phase.Race) return;
            Vector3 a = from - transform.position, b = to - transform.position;
            if (world.HitCymbal(a, b)) CymbalHits++;
            float damage = loop.Gameplay.LocalSegmentDamage; // nobody carries a gun here since 0.5.5; whatever else sends a bullet still counts
            var hit = racers.Shoot(a, b, damage, loop.Gameplay.LocalSegmentId); // hits, pops and near misses come back through OnCue
            if (net != null) NetBullet(a, b, hit, damage);
        }

        public bool Step(float dt)
        {
            Vector3 eye = Eye;
            boostCooldown -= dt;
            if (net != null) { NetReceive(); OnlineClock(); }
            else if (plan.Trial) { if (TrialClock(dt)) return false; eye = Eye; }
            else
            {
                float t = world.Clock + dt - goAt; // seconds since the green light
                if (phase == Phase.Intro && t >= -3 * countStep) { phase = Phase.Countdown; count = 4; }
                if (phase == Phase.Countdown)
                {
                    int c = Mathf.CeilToInt(-t / countStep - 1e-4f);
                    if (t >= 0) Green();
                    else if (c < count) { count = c; CountBeep(c); }
                }
                if (phase == Phase.Race) Seconds += dt;
            }

            if (phase != Phase.Intro) Progress = T.Nearest(eye, NextAbs - Gap - 40, NextAbs + 40);
            world.Animate(dt, eye, Progress, phase == Phase.Race && airborne, net != null ? net.RaceTime + goAt : double.NaN);
            racers.HeadRotation = loop.Rig.Head.transform.rotation;
            if (net != null) NetHumans(dt);
            TricksBefore(dt, eye);
            racers.Step(dt, net != null ? (float)net.RaceTime : Seconds, Laps * T.Length * (Complete ? 1 : 0) + (Complete ? 0 : Progress), eye, loop.Rig.MotionVelocity, airborne && phase == Phase.Race, eye);
            Standings();
            if (net != null) NetPublish(dt);
            if (phase == Phase.Race && airborne && !Complete) RivalFeel(dt);
            TricksAfter(dt, eye);
            if (Seconds >= nextClock)
            {
                nextClock = Seconds + .1f;
                if (plan.Trial) TrialHud();
                else Band?.SetRaceClock(Ordinal(Place), (Complete ? "FINISH   " : "LAP " + Lap + "/" + Laps + "   ") + Clock(Seconds), RaceLabel());
            }

            if (net != null && net.Ended && !Complete) FinishDnf();
            if (phase == Phase.Done)
            {
                finishHold += dt;
                if (net != null) return OnlineDone(dt, eye);
                return ResultsStep(dt, eye);
            }
            if (Seconds > 900) { Finish(true); return false; }

            if (!airborne)
            {
                if (phase == Phase.Race && world.PastArrows(eye))
                {
                    Vector3 direction = T.At(NextAbs) - eye;
                    direction.y = Mathf.Clamp(direction.y / Mathf.Max(1, direction.magnitude) + .14f, .09f, .32f) * direction.magnitude;
                    airborne = loop.Rig.TryLaunchPad(direction.normalized, 38);
                }
                else if (world.OffPad(eye)) Respawn(Passed == 0 || !SpeedToybox.AirDrop);
                last = eye;
                return false;
            }
            if ((eye - padAt).sqrMagnitude > 30 * 30) world.HidePad();

            int g = Passed % N;
            Vector3 P = T.At(T.GateS[g]), n = T.Forward(T.GateS[g]);
            float R = T.GateRadius(T.GateS[g]);
            float da = Vector3.Dot(last - P, n), db = Vector3.Dot(eye - P, n);
            bool missed = false;
            if (da < 0 && db >= 0)
            {
                Vector3 at = Vector3.Lerp(last, eye, da / (da - db));
                float lat = (at - P).magnitude;
                // A ring counts up to 4 m outside its rim, and up to 18 m for the first ring after a gold-ring dive (the
                // hi-hat gold sits 22 m off the line, 46 m before the next ring): a good dive should never respawn you.
                // 0.3.0: 18, not 12. With HEAT and WARP the last lap is flown at 60 to 70 m/s, too fast to get back any closer.
                if (lat <= R + (Seconds < goldGrace ? 18f : 4f)) PassGate(g, (1 - da / (da - db)) * dt);
                else if (lat < 70) missed = true;
            }
            if (!Complete) Golds(eye);
            if (!Complete) PlayerHazards(eye, dt);

            stranded = loop.Rig.MotionVelocity.sqrMagnitude < 8 * 8 ? stranded + dt : 0;
            if (!Complete && (missed || stranded > 2f || eye.y < world.Floor + 3 || (eye - T.At(Progress)).sqrMagnitude > 100 * 100 ||
                Progress < NextAbs - Gap - 60))
            {
                Retries++;
                Respawn(false);
                if (!plan.Trial) Band?.Say("RESPAWN", Color.yellow, SpeedToybox.AirDrop ? (missed ? "Missed a ring. Fly." : "Back on the line. Fly.") :
                    missed ? "Missed a ring. Run forward to relaunch." : "Back on the line. Run forward to relaunch.");
                return false;
            }
            last = eye;
            return false;
        }

        void CountBeep(int n)
        {
            music.Count(false);
            Band?.Slam(n.ToString(), "", Color.yellow, Color.black, .9f);
        }

        void Green()
        {
            phase = Phase.Race;
            music.Count(true);
            Band?.Slam("GO!", "run onto the arrows", Color.cyan, Color.black, 1.2f);
            racers.Go();
        }

        // late: how much of this frame came after the ring, for lap times finer than a frame.
        void PassGate(int g, float late)
        {
            Passed++;
            SpeedHeat.Earn(HeatEvent.Ring);
            if (plan.Trial && TrialGate(g, late)) return;
            world.Pass(g);
            world.ShowGates(Passed % N);
            // A ring is a sip of fuel, not a full tank: holding the jet all lap would halve the lap time.
            loop.Rig.TopUpSkyjackPack(RingFuel);
            if (g == 0 && Passed > 1)
            {
                float done = 0; foreach (float t in LapTimes) done += t;
                LapTimes.Add(Seconds - done);
                CountCleanLap();

                if (LapTimes.Count >= Laps) { Finish(false); return; }
                foreach (var ring in world.Golds) ring.Shape.gameObject.SetActive(true);
                bool final = LapTimes.Count == Laps - 1;
                if (final) racers.FinalLap();
                music.LapCall(final);
                if (final) SpeedVoice.Say("mc_final_lap", SpeedVoice.Call);
                Band?.Slam(final ? "FINAL LAP" : "LAP " + (LapTimes.Count + 1), "lap " + Clock(LapTimes[LapTimes.Count - 1]) + "   /   " + Ordinal(Place), Color.yellow, Color.black, 2);
            }
            else music.Gate(Passed - 1, Lap);
            Vector3 toward = (T.At(NextAbs) - Eye).normalized;
            float kick = SpeedHeat.Warping ? 0 : Mathf.Clamp(39 - loop.Rig.MotionVelocity.magnitude, 0, 19);
            SpeedModifierBus.RaiseVelocityImpulse(toward, kick);
            SpeedModifierBus.RaiseSfx("boost_ring", loop.Rig.Head.transform.position, .31f + .28f * kick / 19f);
        }

        void Golds(Vector3 eye)
        {
            int lap = Lap;
            for (int i = 0; i < world.Golds.Count && i < goldLap.Length; i++)
            {
                if (goldLap[i] == lap) continue;
                var ring = world.Golds[i];
                float da = Vector3.Dot(last - ring.Centre, ring.Normal), db = Vector3.Dot(eye - ring.Centre, ring.Normal);
                if (da >= 0 || db < 0) continue;
                Vector3 at = Vector3.Lerp(last, eye, da / (da - db));
                float wide = (at - ring.Centre).magnitude;
                if (wide > ring.Radius + 1.5f)
                {
                    // You left the line for it and just missed. No gold is penalty enough: the next ring is as forgiving as after a catch.
                    if (wide < 15 && (at - T.At(Progress)).sqrMagnitude > 9 * 9) goldGrace = Seconds + 3;
                    continue;
                }
                goldLap[i] = lap;
                ring.Shape.gameObject.SetActive(false);
                Vector3 v = loop.Rig.MotionVelocity;
                if (ring.HiHat && world.HatOpen < .55f && !SpeedHeat.Warping)
                {
                    // The closed hat bats you back toward the next ring 8 m/s slower: the clang costs speed, never a respawn
                    // (a dive with an empty tank cannot steer back from 22 m out on its own).
                    if (v.sqrMagnitude > 9)
                    {
                        Vector3 back = T.At(NextAbs) - eye;
                        Vector3 dv = (back.sqrMagnitude > 1 ? back.normalized : ring.Normal) * Mathf.Max(v.magnitude - 8, 12) - v;
                        SpeedModifierBus.RaiseVelocityImpulse(dv, dv.magnitude);
                    }
                    goldGrace = Seconds + 3; // the clang is the penalty: do not also respawn you at the next ring
                    music.Play(SkyjackVoice.Hat, 60, .9f);
                    NetSelf(SkyjackNetEventKind.Clang, i);
                    Band?.Say("CLANG", Color.red, "The hi-hat shut on you. Time the open beat.");
                    continue;
                }
                Gold++;
                SpeedHeat.Earn(HeatEvent.GoldRing);
                NetSelf(SkyjackNetEventKind.Gold, i);
                goldGrace = Seconds + 3;
                world.Flash(ring.Centre);
                loop.Rig.ChargeSkyjackPack();
                // A slingshot: the gold turns your whole velocity at the next ring and adds the boost, so a dive off the line
                // (the hi-hat gold sits 22 m out, the track bends away behind it) cannot strand you past the next ring.
                float kick = Mathf.Clamp(52 - v.magnitude, 8, 22);
                Vector3 next = T.At(NextAbs) - eye;
                Vector3 sling = (next.sqrMagnitude > 1 ? next.normalized : ring.Normal) * (v.magnitude + kick) - v;
                SpeedModifierBus.RaiseVelocityImpulse(sling, sling.magnitude);
                music.Gold();
                Band?.Say("GOLD", Color.yellow, ring.HiHat ? "Through the open hi-hat. Big boost." : "Inside line. Big boost.");
            }
        }

        // Standings without allocation: rivals and remote humans ordered (finished first, by time; then by progress),
        // your place counted against them, and every other racer numbered around you.
        struct Standing { public SkyjackRacers.Racer Bot; public int Remote; public float Finish, Progress; }
        readonly Standing[] order = new Standing[24];
        int orderCount;

        static bool Before(in Standing a, in Standing b)
        {
            if (a.Finish >= 0 || b.Finish >= 0)
            {
                if (a.Finish >= 0 && b.Finish >= 0) return a.Finish < b.Finish;
                return a.Finish >= 0;
            }
            return a.Progress > b.Progress;
        }

        void Insert(Standing e)
        {
            if (orderCount >= order.Length) return;
            int n = orderCount++;
            while (n > 0 && Before(e, order[n - 1])) { order[n] = order[n - 1]; n--; }
            order[n] = e;
        }

        void Standings()
        {
            // Finished: ranked by time among finishers. Racing, or DNF when the race closed: ranked by progress.
            bool byTime = Complete && !dnf;
            float mine = byTime ? float.MaxValue : Progress;
            orderCount = 0;
            foreach (var r in racers.All) Insert(new Standing { Bot = r, Remote = -1, Finish = r.Finish, Progress = r.Progress });
            for (int k = 0; k < remoteCount; k++)
                if (remotes[k].Seen && !remotes[k].Gone) Insert(new Standing { Remote = k, Finish = remotes[k].Finish, Progress = remotes[k].Progress });
            int ahead = 0;
            for (int n = 0; n < orderCount; n++)
            {
                bool beatsMe = byTime ? order[n].Finish >= 0 && order[n].Finish < Seconds : order[n].Finish >= 0 || order[n].Progress > mine;
                if (beatsMe) ahead++;
            }
            // Offline your place freezes at the line; online late Finish events from other humans can still move it.
            if (!Complete || net != null) Place = ahead + 1;
            int place = 1;
            for (int n = 0; n < orderCount; n++)
            {
                if (place == Place) place++;
                if (order[n].Bot != null) order[n].Bot.Place = place++;
                else remotes[order[n].Remote].Place = place++;
            }
        }

        void Finish(bool timeout)
        {
            Complete = true;
            phase = Phase.Done;
            float best = float.MaxValue; foreach (float t in LapTimes) best = Mathf.Min(best, t);
            double before = ProgressionRuntime.Service.Profile.RaceSeconds(plan.Course.Id);
            bool record = !timeout && plan.Duel < 0 && before > 0 && Seconds < before;
            result = (record ? "BEST  " : "") + Ordinal(Place) + "  " + Clock(Seconds);
            Band?.ClearCampaign();
            Band?.SetRaceClock(Ordinal(Place), "FINISH   " + Clock(Seconds), plan.Course.Title);
            Band?.Slam(Ordinal(Place) + " PLACE", Clock(Seconds) + "   /   best lap " + (best < 1e6f ? Clock(best) : "-"), Color.yellow, Color.black, 4);
            var podium = new List<string>();
            for (int p = 1; p <= 3; p++)
            {
                if (p == Place) { podium.Add(p + " YOU"); continue; }
                foreach (var r in racers.All) if (r.Place == p) podium.Add(p + " " + r.Name);
                for (int k = 0; k < remoteCount; k++) if (remotes[k].Seen && !remotes[k].Gone && remotes[k].Place == p) podium.Add(p + " " + remotes[k].Name);
            }
            LearnForm(timeout);
            string booked = BookResult(timeout, best), xp = AwardProgression(timeout) + booked; // the career first: its stars are part of the award
            Band?.Say(plan.Course.Title, Color.yellow, string.Join("   ", podium) + "   /   " + RivalHits + " hits   " + Gold + " gold" + xp);
            music.Finish(!timeout && Place == 1, timeout);
            LastWord(timeout);
            if (net != null && !timeout) NetFinished();
        }
    }
}
#endif
