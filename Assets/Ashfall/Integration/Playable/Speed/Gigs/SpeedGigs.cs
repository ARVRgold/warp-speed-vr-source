#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.World;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>One show on THE CIRCUIT: a short job on a lent map, said in one line, with three stars.</summary>
    public sealed class SpeedGig
    {
        public enum Work { Win, Smash, Chase, Escape, Carry, Boss }
        /// <summary>Line: what to do, on its flyer. Call: the same in a few words, for the sign in front of your eyes.</summary>
        public string Id, Title, Map, Line, Call; public Work Job; public int Number, Tier; public string[] Stars; public string Boss;
        public string JobWord { get { return Job == Work.Win ? "WIN A FIGHT" : Job == Work.Boss ? "BOSS" : Job.ToString().ToUpperInvariant(); } }
        public bool MapInstalled { get { return R23MapCatalog.Find(Map) != null; } }
    }

    /// <summary>
    /// THE CIRCUIT (0.3.0 spec 5.4): twelve gigs in four tiers. A tier opens with stars or a level (catalog ids circuit:2 to 4);
    /// inside a tier the boss waits until one of the other two is done. A gig lends you its map even if you do not own it.
    /// </summary>
    public static class SpeedGigs
    {
        public static readonly string[] Tiers = { "BASEMENT", "CLUB", "THEATER", "ARENA" };
        public static readonly SpeedGig[] All =
        {
            Gig("first_night", "FIRST NIGHT", 1, "screamline", SpeedGig.Work.Win, "Team deathmatch. First team to 25 kills wins.", "Win", "Use WARP", "Win by 10"),
            Gig("noise_complaint", "NOISE COMPLAINT", 1, "amp-sky", SpeedGig.Work.Smash, "Shoot five amps to pieces before the song ends. Each one fills your WARP.", "Break all five", "A minute to spare", "Never go down"),
            Gig("riot", "RIOT", 1, "demo-arena", SpeedGig.Work.Boss, "Stand in front of an amp. RIOT charges and hits it. Then unload.", "Beat RIOT", "Under 3 minutes", "Lose one life at most", "riot"),
            Gig("runaways", "RUNAWAYS", 2, "screamline", SpeedGig.Work.Chase, "Catch three thieves on hoverbikes. Step on their road: it carries you.", "Catch all three", "Under 3 minutes", "Ride 300 m of their road"),
            Gig("stage_dive", "STAGE DIVE", 2, "backstage", SpeedGig.Work.Win, "Pistols and blades. First to 30. A kill from above counts double.", "Win", "5 kills from above", "Lose two lives at most"),
            Gig("splitlip", "SPLITLIP", 2, "backstage", SpeedGig.Work.Boss, "Parry the lunge on the third beat, or hit at 40 m/s.", "Beat SPLITLIP", "Parry twice", "Under 3 minutes", "splitlip"),
            Gig("gravity_run", "GRAVITY RUN", 3, "spillway", SpeedGig.Work.Escape, "Dive down the chute and get out. No jetpack, and a flood behind you.", "Get out", "10 seconds ahead", "Never touch the water"),
            Gig("bootleggers", "BOOTLEGGERS", 3, "multistorey", SpeedGig.Work.Carry, "Carry the tape and stay fast: only speed scores. Four against four, with hoverbikes.", "Win", "Carry 40 points yourself", "Win by 30"),
            Gig("vandal", "VANDAL", 3, "multistorey", SpeedGig.Work.Boss, "When the painted road turns gold, get on. It takes you to VANDAL.", "Beat VANDAL", "Ride 3 gold roads", "Under 4 minutes", "vandal"),
            Gig("lightning_rod", "LIGHTNING ROD", 4, "relay", SpeedGig.Work.Win, "First to 25. Lightning hits whoever is hottest: lead it onto them.", "Win", "Lead it onto 3 of them", "Use WARP twice"),
            Gig("the_heist", "THE HEIST", 4, "hull", SpeedGig.Work.Escape, "Break three locks, take the core, outrun the jet.", "Get away", "Under 5 minutes", "3 jet hits at most"),
            Gig("the_headliner", "THE HEADLINER", 4, "hull", SpeedGig.Work.Boss, "Shoot out the lights, fly the rings, then WARP through the last song.", "Beat THE HEADLINER", "Under 6 minutes", "WARP in the last song", "headliner"),
        };

        static SpeedGig Gig(string id, string title, int tier, string map, SpeedGig.Work job, string line, string one, string two, string three, string boss = null)
        {
            return new SpeedGig { Id = id, Title = title, Tier = tier, Map = "forge:" + map, Job = job, Line = line, Stars = new[] { one, two, three }, Boss = boss };
        }
        static readonly string[] Calls =
        {
            "FIRST TEAM TO 25 KILLS",
            "SHOOT ALL FIVE AMPS TO PIECES",
            "STAND IN FRONT OF AN AMP. LET IT CHARGE",
            "CATCH THREE THIEVES. RIDE THEIR ROADS",
            "FIRST TO 30. FROM ABOVE COUNTS DOUBLE",
            "PARRY THE LUNGE ON THE THIRD BEAT",
            "DIVE. THE FLOOD IS BEHIND YOU",
            "CARRY THE TAPE. ONLY SPEED SCORES",
            "RIDE THE ROAD WHEN IT TURNS GOLD",
            "LIGHTNING HITS THE HOTTEST",
            "BREAK THE THREE LOCKS",
            "THREE SONGS. SAVE A WARP FOR THE LAST",
        };
        static SpeedGigs() { for (int i = 0; i < All.Length; i++) { All[i].Number = i + 1; All[i].Call = Calls[i]; } }
        public static SpeedGig Find(string id) { foreach (var g in All) if (g.Id == id) return g; return null; }

        static ProgressionProfile Profile { get { return ProgressionRuntime.Service.Profile; } }
        public static bool TierOpen(int tier) { return tier <= 1 || ProgressionRuntime.IsUnlocked("circuit:" + tier); }
        public static int TierStars(int tier) { int n = 0; foreach (var g in All) if (g.Tier == tier) n += Profile.GigStars(g.Id); return n; }
        public static int Stars { get { return Profile.AllGigStars; } }

        /// <summary>The jobs that exist in this build register here (SpeedGigRun): id to a check that it can start.</summary>
        public static Func<SpeedGig, bool> Runs;
        public static bool Installed(SpeedGig g) { return g != null && g.MapInstalled && Runs != null && Runs(g); }
        public static bool Open(SpeedGig g) { return Why(g) == null; }
        /// <summary>Why a gig is closed, in words for its flyer; null when you can play it.</summary>
        public static string Why(SpeedGig g)
        {
            if (!Installed(g)) return "NOT IN THIS BUILD";
            if (ProgressionRuntime.Service.UnlockAll) return null;
            if (!TierOpen(g.Tier)) return ProgressionRuntime.LockReason("circuit:" + g.Tier);
            if (g.Job != SpeedGig.Work.Boss || Profile.GigDone(g.Id)) return null;
            bool any = false; foreach (var o in All) if (o.Tier == g.Tier && o != g) { if (Profile.GigDone(o.Id)) return null; any |= Installed(o); }
            return any ? "PLAY ONE OF THE OTHERS FIRST" : null;
        }
        /// <summary>What PLAY GIG starts: the first open gig you have not finished, else the one with the fewest stars.</summary>
        public static SpeedGig Next()
        {
            SpeedGig best = null; int stars = 4;
            foreach (var g in All)
            {
                if (!Open(g)) continue;
                if (!Profile.GigDone(g.Id)) return g;
                int s = Profile.GigStars(g.Id); if (s < stars) { stars = s; best = g; }
            }
            return best;
        }
    }
}
#endif
