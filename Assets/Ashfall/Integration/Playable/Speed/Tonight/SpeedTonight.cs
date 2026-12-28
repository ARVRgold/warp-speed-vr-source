#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Progression;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>Today's featured event: a track, a lap, a gig or a night, with one twist.</summary>
    public sealed class TonightEvent
    {
        public enum Kind { Race, Trial, Gig, Night }
        public Kind What; public string Day, Id, Title, Twist, TwistId; public int Seed;
        public string Verb { get { return What == Kind.Race ? "RACE" : What == Kind.Trial ? "ONE LAP" : What == Kind.Gig ? "GIG" : "ALL-NIGHTER"; } }
        /// <summary>The twist in a word or two, for a small flyer; null when it is short enough as it is.</summary>
        public string TwistShort
        {
            get
            {
                switch (TwistId)
                {
                    case "warp_fest": return "DOUBLE HEAT"; case "groove_night": return "DOUBLE GROOVES"; case "bare_hands": return "NO PEDALS"; case "gatecrasher": return "A HEADLINER";
                    case "rush_hour": return "DOUBLE PEDALS"; case "glass": return "ONE HIT KILLS"; case "warp_night": return "HALF HOT"; default: return null;
                }
            }
        }
    }

    /// <summary>
    /// TONIGHT (0.3.0 spec 6.3): one event a day, chosen by the date alone, so everybody with the game gets the same one. Try it
    /// as often as you like, the best score counts; miss a day and you lose nothing. It lends you what you do not own.
    /// </summary>
    public static class SpeedTonight
    {
        /// <summary>The event being played right now, or null.</summary>
        public static TonightEvent Playing;
        /// <summary>Set once the ALL-NIGHTER can be started with a fixed seed.</summary>
        public static bool NightsRun = true;
        /// <summary>Tests: pretend it is another day.</summary>
        public static DateTime? Today;

        static readonly string[,] RaceTwists =
        {
            { "warp_fest", "HEAT BUILDS DOUBLE" }, { "groove_night", "GROOVES PULL DOUBLE" }, { "bare_hands", "NO PEDALS, JUST YOUR BLADE" },
            { "gatecrasher", "A HEADLINER TURNS UP" }, { "rush_hour", "TWICE THE PEDALS" },
        };
        static readonly string[,] NightTwists =
        {
            { "katanas", "KATANAS ONLY" }, { "low_gravity", "LOW GRAVITY" }, { "glass", "ONE HIT KILLS. YOU TOO." }, { "lights_out", "LIGHTS OUT" }, { "warp_night", "HEAT STAYS OVER HALF" },
        };
        // Monday to Sunday. Friday and Saturday are for staying up.
        static readonly TonightEvent.Kind[] Week = { TonightEvent.Kind.Race, TonightEvent.Kind.Trial, TonightEvent.Kind.Gig, TonightEvent.Kind.Race, TonightEvent.Kind.Night, TonightEvent.Kind.Night, TonightEvent.Kind.Gig };

        static TonightEvent now;
        public static TonightEvent Now
        {
            get
            {
                var date = (Today ?? DateTime.Now).Date; string day = date.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
                if (now != null && now.Day == day && now.Seed != 0) return now;
                return now = Make(date, day);
            }
        }
        /// <summary>The track list finished loading: choose again.</summary>
        public static void Forget() { now = null; }

        static TonightEvent Make(DateTime date, string day)
        {
            unchecked
            {
                uint h = 2166136261; foreach (char c in day + "/warp") { h ^= c; h *= 16777619; }
                int seed = (int)(h & 0x7fffffff), days = (int)(date - new DateTime(2026, 1, 5)).TotalDays, week = (days - ((days % 7 + 7) % 7)) / 7, today = days - week * 7;
                var e = new TonightEvent { Day = day, Seed = Math.Max(1, seed), What = Week[today] };
                if (e.What == TonightEvent.Kind.Night && !NightsRun) e.What = TonightEvent.Kind.Race;
                if (e.What == TonightEvent.Kind.Gig)
                {
                    var gigs = new List<SpeedGig>(); foreach (var g in SpeedGigs.All) if (SpeedGigs.Installed(g)) gigs.Add(g);
                    if (gigs.Count == 0) e.What = TonightEvent.Kind.Race;
                    else { var g = gigs[Dealt(week, today, 1, gigs.Count)]; e.Id = g.Id; e.Title = g.Title; e.TwistId = "warp_fest"; e.Twist = "HEAT BUILDS DOUBLE"; }
                }
                if (e.What == TonightEvent.Kind.Night) { int t = Dealt(week, today, 2, NightTwists.GetLength(0)); e.Id = "night"; e.Title = "ALL-NIGHTER"; e.TwistId = NightTwists[t, 0]; e.Twist = NightTwists[t, 1]; }
                if (e.What == TonightEvent.Kind.Race || e.What == TonightEvent.Kind.Trial)
                {
                    var tracks = new List<SkyjackCourse>(); foreach (var c in SkyjackCourses.All) if (c.Installed) tracks.Add(c);
                    var track = tracks[Dealt(week, today, 3, tracks.Count)]; e.Id = track.Id; e.Title = track.Title;
                    if (e.What == TonightEvent.Kind.Trial) { e.TwistId = "one_lap"; e.Twist = "TRY IT ALL DAY"; }
                    else { int t = Dealt(week, today, 4, RaceTwists.GetLength(0)); e.TwistId = RaceTwists[t, 0]; e.Twist = RaceTwists[t, 1]; }
                }
                return e;
            }
        }

        /// <summary>
        /// The next card of a shuffled deck, by the date alone: everything comes up once before anything comes back, and never twice
        /// in a row. What: 1 gigs, 2 night twists, 3 tracks (races and laps share one deck), 4 race twists.
        /// </summary>
        internal static int Dealt(int week, int today, int what, int count)
        {
            if (count <= 1) return 0; int per = 0, before = 0;
            for (int d = 0; d < 7; d++) { bool mine = what == 1 ? Week[d] == TonightEvent.Kind.Gig : what == 2 ? Week[d] == TonightEvent.Kind.Night : what == 4 ? Week[d] == TonightEvent.Kind.Race : Week[d] == TonightEvent.Kind.Race || Week[d] == TonightEvent.Kind.Trial; if (!mine) continue; per++; if (d < today) before++; }
            long n = (long)week * per + before; long round = n / count; int at = (int)(n - round * count); if (at < 0) { at += count; round--; }
            if (count == 2) return (int)((n % 2 + 2) % 2); // two cards can only take turns
            // A new deck never opens with the card that closed the last one.
            var deck = Deck(what, round, count); if (deck[0] == Deck(what, round - 1, count)[count - 1]) { int t = deck[0]; deck[0] = deck[1]; deck[1] = t; }
            return deck[at];
        }
        static int[] Deck(int what, long round, int count)
        {
            var deck = new int[count]; for (int i = 0; i < count; i++) deck[i] = i;
            uint s = unchecked((uint)(round * 2654435761L + what * 40503L + 977L)) | 1; for (int i = count - 1; i > 0; i--) { unchecked { s ^= s << 13; s ^= s >> 17; s ^= s << 5; } int j = (int)(s % (uint)(i + 1)); int t = deck[i]; deck[i] = deck[j]; deck[j] = t; }
            return deck;
        }

        /// <summary>The words of a race twist, or null when there is no such twist (a room's host names it by its id).</summary>
        internal static string RaceTwist(string id) { for (int t = 0; t < RaceTwists.GetLength(0); t++) if (RaceTwists[t, 0] == id) return RaceTwists[t, 1]; return null; }

        public static bool Twisted(string id) { return Playing != null && Playing.TwistId == id; }

        /// <summary>Points for a race or a lap: the gold time is worth 10,000 and every second counts.</summary>
        public static double TimeScore(double seconds, double gold) { return seconds > 0 && gold > 0 ? Math.Round(10000 * gold / seconds) : 0; }

        public static double Best { get { return ProgressionRuntime.Service.Profile.TonightScore(Now.Day); } }
        public static bool Done { get { return ProgressionRuntime.Service.Profile.TonightDone(Now.Day); } }

        /// <summary>Books a score for the event being played. True on the first finish of the day (400 XP, paid by the event).</summary>
        public static bool Book(double score)
        {
            var e = Playing; if (e == null || score <= 0) return false;
            bool first = ProgressionRuntime.Service.Profile.BookTonight(e.Day, score); ProgressionRuntime.Save();
            return first;
        }
    }
}
#endif
