#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using Ashfall.Integration.Playable.Progression;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // TIME TRIAL (0.3.0 spec 4.5): alone on the course with ghosts. You fly in at speed; the clock starts at the lap ring.
    // Miss a ring or stop, and you are back at the start in two seconds with the obstacles in the same places, so every
    // attempt is the same course.
    public sealed partial class SkyjackRun
    {
        internal const float FlyInMetres = 92, FlyInSpeed = 46, FlyInSeconds = 2;
        sealed class Phantom { internal SkyjackGhost Tape; internal Transform Body; internal bool Mine; internal string Name; }
        readonly List<Phantom> phantoms = new List<Phantom>();
        readonly List<Vector3> tape = new List<Vector3>(); // time, lat, vert every SkyjackGhost.Every metres
        bool timing, restartHeld = true; float split, splitUntil = -1, bestTrial; bool haveSplit;
        public int Attempts { get; private set; }
        public float TrialSeconds { get; private set; }
        public float BestTrial => bestTrial;
        public int GhostCount => phantoms.Count;

        void TrialBegin()
        {
            var profile = ProgressionRuntime.Service != null ? ProgressionRuntime.Service.Profile : null;
            bestTrial = profile != null ? (float)profile.TrialLap(plan.Course.Id) : 0;
            LoadPhantoms();
            Band?.Slam(plan.Course.Title, "TIME TRIAL   /   one lap", Color.cyan, Color.black, 2);
            TrialRestart();
        }

        void LoadPhantoms()
        {
            foreach (var p in phantoms) if (p.Body != null) Destroy(p.Body.gameObject);
            phantoms.Clear();
            var mine = SkyjackGhost.Load(plan.Course.Id, SkyjackGhost.Mine);
            if (mine != null) AddPhantom(mine, true, "YOU");
            // The next friend ahead of you, and the one behind: the ones you are racing.
            var friends = SkyjackGhost.Friends(plan.Course.Id);
            float me = mine != null ? mine.seconds : 9999; SkyjackGhost ahead = null, behind = null;
            foreach (var f in friends) { if (f.seconds < me) ahead = f; else if (behind == null) behind = f; }
            if (ahead != null) AddPhantom(ahead, false, ahead.name);
            if (behind != null) AddPhantom(behind, false, behind.name);
        }

        static readonly Color[] phantomInks = { new Color(.35f, .95f, 1.1f), new Color(1.1f, .42f, .85f), new Color(1.1f, .85f, .3f) };
        void AddPhantom(SkyjackGhost g, bool mine, string name)
        {
            // Ghosts fly the same line whatever its length was measured as; one from an older shape of the course does not.
            if (Mathf.Abs(g.length - T.Length) > 4) return;
            phantoms.Add(new Phantom { Tape = g, Mine = mine, Name = name.ToUpperInvariant(), Body = racers.GhostFlyer(mine ? phantomInks[0] : phantomInks[1 + phantoms.Count % 2], "Ghost " + name) });
        }

        void TrialRestart()
        {
            Attempts++;
            progressionAwarded = false; newMedals = 0; // every finished lap is its own event
            phase = Phase.Race; Complete = false; timing = false; haveSplit = false;
            Passed = 0; Gold = 0; Seconds = 0; nextClock = 0; goldGrace = -1; finishHold = 0; labelUntil = -1; hazardImmune = 0; bonkAt = nearAt = -99; nearSite = -1;
            LapTimes.Clear(); tape.Clear();
            for (int i = 0; i < goldLap.Length; i++) goldLap[i] = -1;
            for (int i = 0; i < passLap.Length; i++) passLap[i] = 0;
            world.Restart(); world.MomentPassed += Moment;
            world.SetClock(Mathf.Max(0, goAt - FlyInSeconds));
            world.ShowGates(0);
            if (Attempts == 1) racers.Go();
            SpeedHeat.Active?.ResetHeat();
            FlyIn(-FlyInMetres, FlyInSpeed);
            Progress = -FlyInMetres;
            foreach (var p in phantoms) if (p.Body != null) p.Body.gameObject.SetActive(false);
            SpeedModifierBus.RaiseSfx("again", Vector3.zero, .7f);
        }

        // True when this frame started a new attempt.
        bool TrialClock(float dt)
        {
            var keys = Keyboard.current;
            bool press = loop.Rig.RightInput.Tracked && loop.Rig.RightInput.Secondary || keys != null && keys.tKey.isPressed;
            bool go = press && !restartHeld && !SpeedPosters.Open && (timing || Complete);
            restartHeld = press;
            if (go) { Retries++; TrialRestart(); return true; }
            if (timing && !Complete)
            {
                Seconds += dt;
                Record();
                foreach (var p in phantoms) Pose(p);
            }
            return false;
        }

        void Pose(Phantom p)
        {
            float s = p.Tape.Read(Seconds, out float la, out float ve);
            Vector3 at = T.Offset(s, la, ve) - Vector3.up * .5f;
            // It fades as it nears your face, so it never blinds you; far away it is a bright speck to chase.
            bool show = (at - Eye).sqrMagnitude > 3.5f * 3.5f && Seconds < p.Tape.seconds + 1.5f;
            if (p.Body.gameObject.activeSelf != show) p.Body.gameObject.SetActive(show);
            if (!show) return;
            p.Body.localPosition = at;
            float turn = T.Turn(s) * 45 * 45;
            p.Body.localRotation = Quaternion.LookRotation(T.Forward(s), T.Up(s)) * Quaternion.Euler(6, 0, -Mathf.Clamp(Mathf.Atan2(turn, 9.81f) * Mathf.Rad2Deg, -65, 65));
        }

        void Record()
        {
            ref var me = ref racers.Humans[racers.LocalHuman];
            int n = Mathf.FloorToInt(Mathf.Max(0, Progress) / SkyjackGhost.Every);
            Vector3 now = new Vector3(Seconds, me.Lat, me.Vert);
            if (tape.Count == 0) tape.Add(new Vector3(0, me.Lat, me.Vert));
            if (n < tape.Count || n > tape.Count + 40) return;
            Vector3 from = tape[tape.Count - 1]; int have = tape.Count - 1;
            for (int k = have + 1; k <= n; k++) tape.Add(Vector3.Lerp(from, now, (k - have) / (float)(n - have)));
        }

        // True when the attempt ended here.
        bool TrialGate(int g, float late)
        {
            if (Passed == 1) { timing = true; Seconds = late; tape.Clear(); SpeedModifierBus.RaiseSfx("groove_lock", Vector3.zero, .8f); FlashLabel("GO", .8f); return false; }
            foreach (var p in phantoms)
                if (p.Mine) { split = Seconds - late - p.Tape.TimeAt(g == 0 ? T.Length : T.GateS[g]); haveSplit = true; splitUntil = Seconds + 1.6f; nextClock = 0; }
            if (g != 0) return false;
            LapTimes.Add(Seconds - late);
            TrialFinish(Seconds - late);
            return true;
        }

        void TrialFinish(float lap)
        {
            Complete = true; phase = Phase.Done; finishHold = 0; TrialSeconds = lap; Seconds = lap;
            // The tape has to reach the line.
            while (tape.Count > 1 && (tape.Count - 1) * SkyjackGhost.Every < T.Length)
            {
                Vector3 end = tape[tape.Count - 1]; float left = T.Length - (tape.Count - 1) * SkyjackGhost.Every;
                end.x = left <= SkyjackGhost.Every ? lap : Mathf.Lerp(end.x, lap, SkyjackGhost.Every / left);
                tape.Add(end);
            }
            float before = bestTrial; bool best = before <= 0 || lap < before;
            var profile = ProgressionRuntime.Service != null ? ProgressionRuntime.Service.Profile : null;
            int held = HeldMedals(plan.Course, profile);
            if (profile != null) { profile.KeepMedals(plan.Course.Id, held | MedalBits(plan.Course, lap)); profile.BookTrial(plan.Course.Id, lap); ProgressionRuntime.Save(); }
            if (plan.Tonight != null) { double points = SpeedTonight.TimeScore(lap, plan.Course.Gold > 0 ? plan.Course.Gold : plan.Par * 3f); TonightPoints = points; tonightFirst = SpeedTonight.Book(points); }
            newMedals = MedalBits(plan.Course, lap) & ~held;
            SkyjackGhost.Keep(SkyjackGhost.Pack(plan.Course.Id, R26PlayerName.Current, SkyjackGhost.PilotId, lap, T.Length, tape), SkyjackGhost.Mine);
            SpeedTapes.Changed();
            if (best) bestTrial = lap;
            string medal = Medal(plan.Course, lap), beaten = "";
            foreach (var p in phantoms) if (!p.Mine && lap < p.Tape.seconds) beaten = "   /   you beat " + p.Name;
            string sub = before > 0 ? (lap < before ? "-" : "+") + Mathf.Abs(lap - before).ToString("0.00") + (best ? "   NEW BEST" : "") : "FIRST TAPE CUT";
            Band?.Slam(TrialTime(lap), sub, best ? Color.yellow : Color.cyan, Color.black, 3);
            string xp = AwardProgression(false);
            Band?.Say(plan.Course.Title, Color.yellow, (medal.Length > 0 ? medal + " TIME" + (medal == "GOLD" ? "   /   " + NextMedal(plan.Course, lap) : "") : NextMedal(plan.Course, lap)) + beaten + xp);
            if (best) { music.Finish(true, false); SpeedModifierBus.RaiseSfx("star", Vector3.zero, .8f); }
            LoadPhantoms();
        }

        internal static string TrialTime(float s) => Mathf.FloorToInt(s / 60) + ":" + (s % 60).ToString("00.00");
        internal static string Medal(SkyjackCourse c, float lap) => lap <= 0 ? "" : c.Platinum > 0 && lap <= c.Platinum ? "PLATINUM" : c.Gold > 0 && lap <= c.Gold ? "GOLD" : c.Silver > 0 && lap <= c.Silver ? "SILVER" : c.Bronze > 0 && lap <= c.Bronze ? "BRONZE" : "";
        /// <summary>Bit 0 bronze, 1 silver, 2 gold, 3 platinum: a gold lap is worth the first three.</summary>
        internal static int MedalBits(SkyjackCourse c, float lap) => lap <= 0 ? 0 : (c.Bronze > 0 && lap <= c.Bronze ? 1 : 0) | (c.Silver > 0 && lap <= c.Silver ? 2 : 0) | (c.Gold > 0 && lap <= c.Gold ? 4 : 0) | (c.Platinum > 0 && lap <= c.Platinum ? 8 : 0);
        /// <summary>The medals you hold on a track. A lap from 0.3.0 is judged by the times 0.3.0 asked for.</summary>
        internal static int HeldMedals(SkyjackCourse c, ProgressionProfile p)
        {
            if (p == null) return 0;
            int kept = p.TrialMedals(c.Id); if (kept >= 0) return kept;
            double lap = p.TrialLap(c.Id); if (lap <= 0) return 0;
            return MedalBits(c, (float)lap) | (c.FirstBronze > 0 && lap <= c.FirstBronze ? 1 : 0) | (c.FirstSilver > 0 && lap <= c.FirstSilver ? 2 : 0) | (c.FirstGold > 0 && lap <= c.FirstGold ? 4 : 0);
        }
        internal static string MedalName(int bits) => (bits & 8) != 0 ? "PLATINUM" : (bits & 4) != 0 ? "GOLD" : (bits & 2) != 0 ? "SILVER" : (bits & 1) != 0 ? "BRONZE" : "";
        static string NextMedal(SkyjackCourse c, float lap)
        {
            float goal = lap > c.Bronze ? c.Bronze : lap > c.Silver ? c.Silver : lap > c.Gold ? c.Gold : c.Platinum;
            return goal > 0 ? (lap > c.Bronze ? "BRONZE" : lap > c.Silver ? "SILVER" : lap > c.Gold ? "GOLD" : "PLATINUM") + " is " + TrialTime(goal) : "";
        }

        void TrialHud()
        {
            string gap = haveSplit ? (split < 0 ? "-" : "+") + Mathf.Abs(split).ToString("0.00") : bestTrial > 0 ? "BEST" : "LAP";
            string label = Seconds < labelUntil ? flashLabel : haveSplit && Seconds < splitUntil ? (split < 0 ? "AHEAD" : "BEHIND") : bestTrial > 0 ? "BEST " + TrialTime(bestTrial) : "TIME TRIAL";
            Band?.SetRaceClock(gap, timing ? TrialTime(Seconds) : "READY", label);
        }
    }
}
#endif
