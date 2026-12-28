#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>One wave that never thins out, or a boss with company: who walks on at a gig.</summary>
    public sealed class GigPlan : NightPlan
    {
        readonly string title, line, guest; readonly int total, atOnce; readonly Func<int, NightRole> roles; readonly Func<NightRole, int, string> guns; readonly float hard;
        public GigPlan(int seed, SpeedGig gig, int total, int atOnce, Func<int, NightRole> roles, float hard = 0f, Func<NightRole, int, string> guns = null, bool indoors = false) : base(seed, 1, indoors)
        {
            title = gig.Title; line = gig.Call; guest = gig.Boss; this.total = total + (guest != null ? 1 : 0); this.atOnce = Math.Min(this.total, atOnce + (guest != null ? 1 : 0)); this.roles = roles; this.guns = guns; this.hard = hard;
        }
        public override bool GuestsAreShort { get { return false; } }
        public bool Thieves; public override bool Runaways { get { return Thieves; } }
        public override float Breather { get { return 1f; } }
        public override NightWave Wave(int wave) { return new NightWave { Number = Math.Max(1, wave), Theme = guest != null ? NightTheme.Guest : NightTheme.Mixed, Title = title, Line = line, Guest = guest, Total = Math.Max(1, total), AtOnce = Math.Max(1, atOnce) }; }
        public override NightRole Role(NightWave w, int index) { if (guest != null) { if (index == 0) return NightRole.Guest; index--; } return roles != null ? roles(index) : NightRole.Regular; }
        public override string Gun(NightRole role, int wave, int index) { string g = guns != null ? guns(role, index) : null; return g ?? base.Gun(role, wave, index); }
        public override float Difficulty(int wave) { return hard; }
    }

    /// <summary>What there is to do at a gig. One job kind serves all gigs of that kind.</summary>
    public abstract class GigJob
    {
        internal SpeedGigRun Run; internal SpeedGig Gig;
        protected R23PlayableLoop Loop { get { return Run.Loop; } }
        /// <summary>Seconds you have been playing it.</summary>
        protected float Clock { get { return Run.Clock; } }
        protected int Falls { get { var h = Loop.Gameplay != null ? Loop.Gameplay.LocalMatchHealth : null; return h == null ? 0 : h.Deaths; } }

        internal abstract R24PlayableMatchRules Rules(string map);
        internal virtual NightPlan Plan(int seed) { return null; }
        internal virtual int Respawns { get { return 2; } }
        /// <summary>Bots on your side and against you in a gig with two teams (null: as you set them for Quick Match).</summary>
        internal virtual int[] Crew { get { return null; } }
        /// <summary>False: nobody walks on, ever. You are alone with it.</summary>
        internal virtual bool Company { get { return true; } }
        /// <summary>You come back now. True: the job put you somewhere itself.</summary>
        internal virtual bool Return() { return false; }
        /// <summary>What a bot carries in a gig without a plan (null: what the match says).</summary>
        internal virtual string BotGun(int index) { return null; }
        internal virtual void Begin() { }
        internal virtual void Started() { }
        internal virtual void Cleared() { }
        internal abstract void Step(float dt, bool live);
        internal virtual void End() { }
        /// <summary>You did it / it cannot be done any more. An ordinary match ends by its own rules.</summary>
        internal bool Won, Lost;
        /// <summary>The second and third star (the first is for doing it).</summary>
        internal abstract bool Second(ProgressionEvent e); internal abstract bool Third(ProgressionEvent e);
        internal virtual string Label { get { return Gig.Title; } }
        internal virtual string Main { get { return ""; } }
        internal virtual string WonTitle { get { return "GIG PLAYED OUT"; } }
        internal virtual string LostTitle { get { return "THROWN OUT"; } }

        protected static string Time_(float seconds) { int s = Mathf.Max(0, Mathf.CeilToInt(seconds)); return s / 60 + ":" + (s % 60).ToString("00"); }
        protected void Slam(string title, string sub, bool good) { if (Loop.UI != null) Loop.UI.GigSlam(title, sub, good); }
    }

    /// <summary>
    /// A gig of THE CIRCUIT (0.3.0 spec 5.4) while you play it: starts the match it needs, lets its job run, ends it when the job is
    /// done, and books the stars.
    /// </summary>
    public sealed class SpeedGigRun : SpeedShow
    {
        public static SpeedGigRun Active { get { return Current as SpeedGigRun; } }
        static SpeedGig next; static R24PlayableMatchRules nextRules; static TonightEvent nextTonight;
        /// <summary>TONIGHT's gig: the crowd is wilder and your result goes on today's poster.</summary>
        public TonightEvent Tonight { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { next = null; nextRules = null; nextTonight = null; SpeedGigs.Runs = g => Make(g) != null; }

        public SpeedGig Gig { get; private set; }
        internal GigJob Job; internal R23PlayableLoop Loop; internal float Clock; bool closed, booked; float doneAt = -1f, doors; int newBits, bits;

        static GigJob Make(SpeedGig g)
        {
            GigJob job;
            switch (g == null ? null : g.Id)
            {
                case "first_night": job = new GigFirstNight(); break;
                case "lightning_rod": job = new GigLightningRod(); break;
                case "noise_complaint": job = new GigNoise(); break;
                case "runaways": job = new GigRunaways(); break;
                case "stage_dive": job = new GigStageDive(); break;
                case "bootleggers": job = new GigBootleggers(); break;
                case "gravity_run": job = new GigGravityRun(); break;
                case "the_heist": job = new GigHeist(); break;
                case "riot": case "splitlip": case "vandal": case "the_headliner": job = new GigBoss(); break;
                default: return null;
            }
            job.Gig = g; return job;
        }

        /// <summary>The match a gig needs. Start it right after.</summary>
        internal static R24PlayableMatchRules Book(SpeedGig gig, TonightEvent tonight = null) { var job = Make(gig); if (job == null || !gig.MapInstalled) return null; var rules = job.Rules(gig.Map); Next(gig, rules); nextTonight = tonight; return rules; }
        /// <summary>The bots of the match that runs under these rules, when it is a gig that brings its own.</summary>
        internal static int[] CrewFor(R24PlayableMatchRules rules)
        {
            if (rules == null) return null; if (SpeedColdOpen.Owns(rules)) return SpeedColdOpen.CrewFor(rules); if (next != null && ReferenceEquals(rules, nextRules)) { var job = Make(next); return job == null ? null : job.Crew; } return Active != null && ReferenceEquals(Active.rules, rules) ? Active.Job.Crew : null;
        }
        R24PlayableMatchRules rules;
        internal static void KitChanged(R24PlayableMatchRules old, R24PlayableMatchRules next) { if (Active != null && ReferenceEquals(Active.rules, old)) Active.rules = next; }
        internal static void Next(SpeedGig gig, R24PlayableMatchRules rules) { next = gig; nextRules = rules; }
        /// <summary>This match is the one that was booked for a gig (any other match forgets the booking).</summary>
        internal static bool Waiting(R24PlayableMatchRules rules) { bool mine = next != null && ReferenceEquals(rules, nextRules); if (!mine) { next = null; nextRules = null; nextTonight = null; } return mine; }

        internal static SpeedGigRun Begin(R23PlayableLoop loop)
        {
            var gig = next; var asked = nextRules; var tonight = nextTonight; next = null; nextRules = null; nextTonight = null; var run = Stage<SpeedGigRun>(loop, "GIG " + gig.Title); run.rules = asked; run.Loop = loop; run.Gig = gig; run.Tonight = tonight; if (tonight != null) SpeedHeat.GainMod = 2f; run.Job = Make(gig); run.Job.Run = run;
            run.Plan = run.Job.Plan(UnityEngine.Random.Range(1, 1 << 24)); SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); Debug.Log("GIG open " + gig.Id + " map=" + gig.Map); return run;
        }

        internal override int Respawns { get { return Job.Respawns; } }
        internal override bool Over { get { return doneAt >= 0f && Time.time - doneAt > (Job.Won ? 3.4f : 2.2f); } }
        internal override string Mode { get { return ProgressionEvent.Gig; } }
        internal override bool Won { get { return Job.Won; } }
        /// <summary>The fight is over and the lights come on.</summary>
        internal bool Done { get { return doneAt >= 0f; } }

        internal override void WaveStarted(int wave) { SpeedModifierBus.RaiseSfx("wave_start", Vector3.zero, .9f); Job.Started(); }
        internal override void WaveCleared(int wave) { Job.Cleared(); }
        bool begun;
        internal override void Step(float dt, bool live)
        {
            if (closed) return;
            if (!begun) { if (!live) return; begun = true; Job.Begin(); if (Plan == null) Loop.UI.GigSlam(Gig.Title, Gig.Call, true); }
            if (Plan != null && Job.Company && doors >= 0f && live && (doors += dt) > 1.2f) { doors = -1f; var bots = BotMove.R26BotRuntime.Active; if (bots != null) bots.ReleaseNight(.4f); else doors = 1f; }
            if (Done) { Job.Step(dt, false); return; }
            Clock += dt; Job.Step(dt, live); if (!Job.Won && !Job.Lost) return;
            doneAt = Time.time; Debug.Log("GIG " + Gig.Id + (Job.Won ? " won" : " lost") + " after " + Clock.ToString("0.0") + " s");
            if (Job.Won) { SpeedModifierBus.RaiseSfx("night_won", Vector3.zero, 1f); SpeedModifierBus.RaiseSfx("crowd_high", Vector3.zero, .9f); Loop.UI.GigSlam(Job.WonTitle, Gig.Title, true); }
            else { SpeedModifierBus.RaiseSfx("crowd_boo", Vector3.zero, .8f); Loop.UI.GigSlam(Job.LostTitle, null, false); }
        }

        internal override void Closing(bool finished) { closed = true; if (!finished && !Job.Won) Job.Lost = true; }
        internal override void Fill(ProgressionEvent e)
        {
            if (booked) return; booked = true; e.Kind = ProgressionEvent.Gig; e.Wave = 0;
            if (Plan == null && e.Finished) Job.Won = e.Win; e.Win = Job.Won;
            bits = Job.Won ? 1 | (Job.Second(e) ? 2 : 0) | (Job.Third(e) ? 4 : 0) : 0; if (!e.Finished) return;
            newBits = ProgressionRuntime.Service.Profile.BookGig(Gig.Id, Job.Won, bits); for (int b = 0; b < 3; b++) if ((newBits & 1 << b) != 0) e.NewStars++;
            if (Job.Won && Gig.Boss != null) ProgressionRuntime.Service.Profile.Beat(Gig.Boss);
            // On TONIGHT's poster: half for the win, a tenth per star, and the rest for being quick.
            if (Tonight != null && Job.Won) { int stars = (bits & 1) + (bits >> 1 & 1) + (bits >> 2 & 1); SpeedTonight.Playing = Tonight; e.TonightFirst = SpeedTonight.Book(5000 + stars * 1000 + Mathf.Clamp(2000f - Clock * 4f, 0f, 2000f)); SpeedTonight.Playing = null; }
            Debug.Log("GIG booked " + Gig.Id + " won=" + Job.Won + " stars=" + bits + " new=" + newBits);
        }
        internal override string ResultTitle(int cleared) { return Job.Won ? Job.WonTitle : Job.LostTitle; }
        internal override string ResultLine(int cleared)
        {
            if (!Job.Won) return Gig.Title + "  /  " + Gig.Stars[0].ToUpperInvariant();
            string s = ""; for (int b = 0; b < 3; b++) s += (b > 0 ? "   " : "") + ((bits & 1 << b) != 0 ? "★ " : "☆ ") + Gig.Stars[b].ToUpperInvariant(); return s;
        }
        internal override Star[] ResultStars { get { var s = new Star[3]; for (int b = 0; b < 3; b++) s[b] = new Star { Won = (bits & 1 << b) != 0, New = (newBits & 1 << b) != 0, For = Gig.Stars[b].ToUpperInvariant() }; return s; } }
        internal override bool Return() { return Job.Return(); }
        internal override string BotGun(int index) { return Job.BotGun(index); }
        internal override string HudLabel(int wave, bool breather) { return Job.Label; }
        internal override string HudMain(int left, bool breather, float remaining) { return Done ? (Job.Won ? "DONE" : "OVER") : Job.Main; }
        protected override void Shut() { Job.End(); }
    }

}
#endif
