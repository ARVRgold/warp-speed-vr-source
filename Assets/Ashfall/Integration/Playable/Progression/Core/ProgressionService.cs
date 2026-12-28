using System;
using System.Collections.Generic;
using System.Globalization;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// 0.3.0 progression service (spec section 12.2): the one entry point. Answers IsUnlocked / LockReason for pickers,
    /// turns an event summary into XP lines, a level change and new unlocks (Award), and keeps gun mastery and lifetime
    /// counters. Unity-free: the game builds the event summary and owns saving (ProgressionStore) and the clock.
    /// </summary>
    public sealed partial class ProgressionService
    {
        public readonly ProgressionCatalog Catalog;
        public ProgressionProfile Profile { get; private set; }
        /// <summary>Developer marker progress.unlockall: every lock is off; the profile itself is untouched.</summary>
        public bool UnlockAll;
        /// <summary>Developer marker progress.fast: XP times this factor (10).</summary>
        public double XpScale = 1;
        public Func<DateTime> LocalNow = delegate { return DateTime.Now; };
        public Func<DateTime> UtcNow = delegate { return DateTime.UtcNow; };
        public event Action Changed;
        public int Revision { get; private set; }

        public ProgressionService(ProgressionCatalog catalog, ProgressionProfile profile)
        {
            Catalog = catalog; Profile = profile;
            CatchUp();
        }

        public void Replace(ProgressionProfile profile) { Profile = profile; CatchUp(); Raise(); }

        void Raise() { Revision++; var c = Changed; if (c != null) c(); }

        // ---------- level ----------
        public long Xp { get { return Profile.Xp; } }
        public int Level { get { return Catalog.LevelFor(Profile.Xp); } }
        public long XpIntoLevel { get { long into, need; Catalog.LevelFor(Profile.Xp, out into, out need); return into; } }
        public long XpForNextLevel { get { long into, need; Catalog.LevelFor(Profile.Xp, out into, out need); return need; } }

        // ---------- locks ----------
        public bool IsUnlocked(string id)
        {
            if (UnlockAll || id == null) return true;
            if (!Catalog.Gated(id)) return true;
            return Profile.IsUnlocked(id);
        }
        /// <summary>For pickers that use the game's bare weapon ids.</summary>
        public bool IsWeaponUnlocked(string weaponId)
        {
            var u = Catalog.FindItem(weaponId); return u == null || IsUnlocked(u.Id);
        }

        /// <summary>The rule printed on a locked item: "LEVEL 11", or "LEVEL 11 OR 10 KILLS WITH IT" for guns.</summary>
        public string LockReason(string id)
        {
            if (IsUnlocked(id)) return null;
            var u = Catalog.Find(id); if (u == null) return null;
            if (u.OrKind == "patch") { var p = Catalog.FindPatch(u.OrWho); return "PATCH: " + (p != null ? p.Goal : u.OrWho.ToUpperInvariant()); }
            if (InPit(u)) return u.Line + (u.OrCount > 1 ? " (" + Profile.AllPitPicks + "/" + u.OrCount + ")" : "");
            string reason = !u.IsCard ? "LEVEL " + u.Level.ToString(CultureInfo.InvariantCulture)
                : u.Heavy && Level < Catalog.HeavyFrom ? "PICK FROM LEVEL " + Catalog.HeavyFrom.ToString(CultureInfo.InvariantCulture) : "PICK IT AT A LEVEL-UP";
            if (u.OrKind == "beat") reason += " OR BEAT " + u.OrWho.ToUpperInvariant();
            else if (u.OrKind != null) reason += " OR " + u.OrCount + (u.OrKind == "race-stars" ? " RACE STARS (" : " GIG STARS (") + Stars(u.OrKind) + "/" + u.OrCount + ")";
            if (u.FeatKind == "kills-with" && u.FeatCount > 0)
            {
                long have = Profile.Counter("feat:" + u.Id);
                reason += " OR " + u.FeatCount + " KILLS WITH IT" + (have > 0 ? " (" + have + "/" + u.FeatCount + ")" : "");
            }
            return reason;
        }

        /// <summary>Opened by progression and not yet looked at (the NEW sticker).</summary>
        public bool IsNew(string id) { return !UnlockAll && id != null && Profile.IsUnlocked(id) && !Profile.Seen(id); }
        public void MarkSeen(string id) { if (Profile.MarkSeen(id)) Raise(); }

        public int Stars(string kind) { return kind == "race-stars" ? Profile.AllRaceStars : kind == "gig-stars" ? Profile.AllGigStars : 0; }
        /// <summary>The short stamp for a gray photocopy: "LEVEL 12", "PICK", "PATCH".</summary>
        public string LockStamp(string id)
        {
            if (IsUnlocked(id)) return null;
            var u = Catalog.Find(id); return u == null ? null : u.OrKind == "patch" ? "PATCH" : InPit(u) ? "THE PIT" : u.IsCard ? "PICK" : "LEVEL " + u.Level.ToString(CultureInfo.InvariantCulture);
        }

        /// <summary>The next thing to earn: the lowest-level locked unlock (the TOUR banner's "NEXT"). Cards are not in it: you choose those.</summary>
        public ProgressionCatalog.Unlock Next()
        {
            foreach (var u in Catalog.Unlocks) if (!Profile.IsUnlocked(u.Id)) return u;
            return null;
        }
        public List<ProgressionCatalog.Unlock> NextGroup()
        {
            var first = Next(); var r = new List<ProgressionCatalog.Unlock>();
            if (first == null) return r;
            foreach (var u in Catalog.Unlocks) if (u.Level == first.Level && !Profile.IsUnlocked(u.Id)) r.Add(u);
            return r;
        }

        /// <summary>Opens everything at or below the current level, or whose other condition is met (stars, a beaten headliner or
        /// boss). Never closes anything.</summary>
        public List<ProgressionCatalog.Unlock> CatchUp()
        {
            var opened = new List<ProgressionCatalog.Unlock>();
            int level = Level;
            KeepOldStart();
            foreach (var u in Catalog.Unlocks)
            {
                bool byLevel = u.Level <= level;
                if (!byLevel && !(u.OrKind == "beat" ? Profile.Beaten(u.OrWho) : u.OrKind != null && Stars(u.OrKind) >= u.OrCount)) continue;
                if (Profile.Unlock(u.Id, byLevel ? "level:" + u.Level.ToString(CultureInfo.InvariantCulture) : u.OrKind == "beat" ? "beat:" + u.OrWho : u.OrKind + ":" + u.OrCount, UtcNow())) opened.Add(u);
            }
            foreach (var u in Catalog.Pit)
                if ((u.OrKind == "pit-floor" ? Profile.PitBeaten(u.OrWho) : Profile.AllPitPicks >= u.OrCount) && Profile.Unlock(u.Id, u.OrKind + ":" + (u.OrWho ?? u.OrCount.ToString(CultureInfo.InvariantCulture)), UtcNow())) opened.Add(u);
            return opened;
        }
        static bool InPit(ProgressionCatalog.Unlock u) { return u.OrKind == "pit-floor" || u.OrKind == "pit-picks"; }

        /// <summary>0.3.1 starts with the CX4 where 0.3.0 started with the MK18: whoever played before keeps both.</summary>
        void KeepOldStart()
        {
            if (Profile.Note("start") != null) return;
            bool old = Profile.Counter("events") > 0;
            Profile.SetNote("start", old ? "mk18" : "cx4");
            if (old && Card("gun:mk18") != null && Profile.Unlock("gun:mk18", "start", UtcNow())) Profile.MarkSeen("gun:mk18");
        }

        /// <summary>The local date the first-event bonus uses: the day rolls over at 4 a.m.</summary>
        public static string DayKey(DateTime local) { return local.AddHours(-4).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture); }

        // ---------- award ----------
        public ProgressionAward Award(ProgressionEvent e)
        {
            var x = Catalog.Xp; var a = new ProgressionAward { XpBefore = Profile.Xp, LevelBefore = Level };
            var lines = a.Lines;
            bool counts = e.Finished && e.Seconds >= x.MinEventSeconds;

            // Base: taking part and active time.
            if (e.Kind == ProgressionEvent.Soundcheck)
            {
                if (Profile.Counter("soundcheck") == 0) lines.Add(new ProgressionLine("SOUNDCHECK", x.Soundcheck));
                Profile.AddCounter("soundcheck", 1);
            }
            else if (e.Kind == ProgressionEvent.Tape)
            {
                // Its songs were paid one by one; this is for playing it to the end.
                if (e.Finished && e.Laps > 0) lines.Add(new ProgressionLine("MIXTAPE, " + e.Laps + (e.Laps == 1 ? " SONG" : " SONGS"), (long)x.TapeSong * e.Laps));
                if (e.Finished && e.Win) lines.Add(new ProgressionLine("CHAMPION", x.TapeWin));
            }
            else
            {
                if (counts) lines.Add(new ProgressionLine(FinishLabel(e), x.Finish));
                double active = Math.Min(Math.Max(0, e.ActiveSeconds), x.ActiveCapMin * 60.0);
                long activeXp = (long)Math.Round(active / 60.0 * x.ActivePerMin);
                if (activeXp > 0) lines.Add(new ProgressionLine("ACTIVE " + Math.Max(1, (int)Math.Round(active / 60.0)) + " MIN", activeXp));
            }
            string today = DayKey(e.EndedLocal);
            if ((counts || e.Kind == ProgressionEvent.Soundcheck) && Profile.LastFirstEventBonus != today)
            {
                lines.Add(new ProgressionLine("FIRST EVENT TODAY", x.FirstOfDay));
                Profile.LastFirstEventBonus = today; a.FirstOfDay = true;
            }

            Capped(lines, e.Warps, "WARP", "WARPS", x.Warp, x.WarpCap);

            // Combat (scaled by bot difficulty).
            if (e.Kind == ProgressionEvent.Match || e.Kind == ProgressionEvent.Waves || e.Kind == ProgressionEvent.Gig)
            {
                var combat = new List<ProgressionLine>();
                int perKill = e.Kind == ProgressionEvent.Waves || e.Mode == "waves" ? x.KillWaves : x.Kill;
                double few = e.Opponents > 0 && e.Opponents < x.FewOpponents ? (double)e.Opponents / x.FewOpponents : 1.0;
                Add(combat, e.Kills, "KILL", "KILLS", (long)Math.Round(perKill * few));
                Add(combat, e.Assists, "ASSIST", "ASSISTS", x.Assist);
                Add(combat, e.Revives, "REVIVE", "REVIVES", x.Revive);
                Add(combat, e.HeadshotKills, "HEADSHOT", "HEADSHOTS", x.Headshot);
                Add(combat, e.SpeedKills, "SPEED KILL", "SPEED KILLS", x.SpeedKill);
                Add(combat, e.MultiKills, "MULTI-KILL", "MULTI-KILLS", x.MultiKill);
                Add(combat, e.StreaksEarned, "KILLSTREAK EARNED", "KILLSTREAKS EARNED", x.StreakEarned);
                Add(combat, e.StreakKills, "KILLSTREAK KILL", "KILLSTREAK KILLS", x.StreakKill);
                if (e.Kind == ProgressionEvent.Waves || e.Mode == "waves")
                {
                    long waveXp = 0; for (int w = 1; w <= e.Wave; w++) waveXp += Math.Min((long)x.WavePer * w, x.WaveMax);
                    if (waveXp > 0) combat.Add(new ProgressionLine(e.Wave + (e.Wave == 1 ? " WAVE CLEARED" : " WAVES CLEARED"), waveXp));
                }
                else if (e.Mode == "free_for_all" || e.Mode == "bootleg" && e.Placement > 0)
                {
                    if (e.Placement >= 1 && e.Placement <= x.Win.Length && counts) combat.Add(new ProgressionLine(Ordinal(e.Placement) + " PLACE", x.Win[e.Placement - 1]));
                }
                else if (e.Win && counts && x.Win.Length > 0) combat.Add(new ProgressionLine("WIN", x.Win[0]));
                lines.AddRange(combat);
                double mult;
                if (!string.IsNullOrEmpty(e.Difficulty) && x.Difficulty.TryGetValue(e.Difficulty, out mult) && Math.Abs(mult - 1) > 1e-6)
                {
                    long sum = 0; foreach (var l in combat) sum += l.Xp;
                    long delta = (long)Math.Round(sum * (mult - 1));
                    if (delta != 0) lines.Add(new ProgressionLine(e.Difficulty.ToUpperInvariant() + " BOTS x" + mult.ToString("0.##", CultureInfo.InvariantCulture), delta));
                }
            }

            // Racing.
            if (e.Kind == ProgressionEvent.Race)
            {
                if (e.RaceComplete && e.Placement >= 1 && e.Placement <= x.Place.Length) lines.Add(new ProgressionLine(Ordinal(e.Placement) + " PLACE", x.Place[e.Placement - 1]));
                Add(lines, e.Rings, "RING", "RINGS", x.Ring);
                Add(lines, e.GoldRings, "GOLD RING", "GOLD RINGS", x.GoldRing);
                Capped(lines, e.RivalHits, "RIVAL HIT", "RIVAL HITS", x.RivalHit, x.RaceHitCap);
                Capped(lines, e.SourNotes, "SOUR NOTE", "SOUR NOTES", x.SourNote, x.RaceHitCap);
                Add(lines, e.CleanLaps, "CLEAN LAP", "CLEAN LAPS", x.CleanLap);
                if (e.RaceComplete && !string.IsNullOrEmpty(e.Place) && !e.Online)
                {
                    if (!Profile.HasBest(e.Place))
                    {
                        lines.Add(new ProgressionLine("FIRST FINISH", x.FirstFinish)); a.FirstFinish = true;
                        Profile.SetBest(e.Place, e.RaceSeconds, e.Placement);
                    }
                    else
                    {
                        double best = Profile.BestSeconds(e.Place); int bestPlace = Profile.BestPlace(e.Place);
                        if (e.RaceSeconds > 0 && (best <= 0 || e.RaceSeconds < best - 1e-3)) { lines.Add(new ProgressionLine("PERSONAL BEST", x.PersonalBest)); a.PersonalBest = true; Profile.SetBest(e.Place, e.RaceSeconds, 0); }
                        if (e.Placement > 0 && (bestPlace <= 0 || e.Placement < bestPlace)) Profile.SetBest(e.Place, 0, e.Placement);
                    }
                }
            }

            if (e.Kind == ProgressionEvent.Pit) AwardPit(e, lines);

            // Career extras: they are paid once, whatever the difficulty.
            if (e.NewStars > 0) lines.Add(new ProgressionLine(e.NewStars == 1 ? "NEW STAR" : e.NewStars + " NEW STARS", e.NewStars * (long)(e.Kind == ProgressionEvent.Gig ? x.GigStar : e.Kind == ProgressionEvent.Pit ? x.PitStar : x.RaceStar)));
            for (int m = 0; m < MedalNames.Length; m++) if ((e.NewMedals & 1 << m) != 0 && m < x.Medal.Length) lines.Add(new ProgressionLine(MedalNames[m] + " TIME", x.Medal[m]));
            if (e.FirstVolume > 0) lines.Add(new ProgressionLine("VOLUME " + e.FirstVolume + " SURVIVED", x.Volume));
            if (e.TonightFirst) lines.Add(new ProgressionLine("TONIGHT", x.Tonight));

            // Gun mastery: 10 a kill, 1 a hit, 20 for using it in an event. A step without a skin adds a line.
            var used = new HashSet<string>(e.WeaponsUsed, StringComparer.Ordinal);
            foreach (var k in e.WeaponKills.Keys) used.Add(k);
            foreach (var k in e.WeaponHits.Keys) used.Add(k);
            foreach (var w in used)
            {
                int kills, hits; e.WeaponKills.TryGetValue(w, out kills); e.WeaponHits.TryGetValue(w, out hits);
                AddMastery(a, w, 10L * kills + hits + 20);
            }

            // Crowd bonus, then the developer fast marker.
            long subtotal = 0; foreach (var l in lines) subtotal += l.Xp;
            if (e.OtherHumans > 0 && subtotal > 0 && x.Crowd > 0) { long c = (long)Math.Round(subtotal * x.Crowd); lines.Add(new ProgressionLine("PLAYED WITH FRIENDS +" + Math.Round(x.Crowd * 100) + "%", c)); subtotal += c; }
            if (XpScale > 1 && subtotal > 0) { long f = (long)Math.Round(subtotal * (XpScale - 1)); lines.Add(new ProgressionLine("DEV FAST x" + XpScale.ToString("0.#", CultureInfo.InvariantCulture), f)); subtotal += f; }
            if (subtotal < 0) subtotal = 0;
            a.Total = subtotal;
            Profile.Xp = Profile.Xp + subtotal;
            a.XpAfter = Profile.Xp; a.LevelAfter = Level;

            // Lifetime counters first (patches read them), then what the level, the stars and the patches open.
            Count(e);
            a.Opened.AddRange(CatchUp());
            a.Patches.AddRange(SewPatches());

            // Feats: kills with a locked gun you picked up.
            foreach (var kv in e.WeaponKills)
            {
                var u = Catalog.FindItem(kv.Key);
                if (u == null || u.FeatKind != "kills-with" || u.FeatCount <= 0 || kv.Value <= 0 || Profile.IsUnlocked(u.Id)) continue;
                Profile.AddCounter("feat:" + u.Id, kv.Value);
                long have = Profile.Counter("feat:" + u.Id);
                if (have >= u.FeatCount) { if (Profile.Unlock(u.Id, "feat:kills-with", UtcNow())) a.Opened.Add(u); }
                else a.FeatProgress.Add(new KeyValuePair<string, int>(u.Id, (int)have));
            }

            // One pick for each thing you play (0.3.1): the rest of what your levels gave you waits for the next event.
            // A time trial is short, but it is a thing you play.
            if (counts || a.LeveledUp || e.Finished && e.Kind == ProgressionEvent.Trial) GiveTurn();
            a.Next = Next();
            a.PicksOwed = PicksOwed;
            Raise();
            return a;
        }

        static readonly string[] MedalNames = { "BRONZE", "SILVER", "GOLD", "PLATINUM" };
        static string FinishLabel(ProgressionEvent e)
        {
            switch (e.Kind)
            {
                case ProgressionEvent.Race: return "RACE FINISHED";
                case ProgressionEvent.Trial: return "TIME TRIAL";
                case ProgressionEvent.Waves: return e.Mode == "waves" ? "NIGHT PLAYED" : "WAVES FINISHED";
                case ProgressionEvent.Gig: return "GIG PLAYED";
                case ProgressionEvent.Pit: return e.Place == "pit:" + ProgressionProfile.PitParty ? "PARTY PLAYED" : "LEVEL CLEARED";
                default: return "MATCH FINISHED";
            }
        }

        void Count(ProgressionEvent e)
        {
            var p = Profile;
            if (e.Kind == ProgressionEvent.Tape) { if (e.Finished) { p.AddCounter("mixtapes", 1); if (e.Win) p.AddCounter("tapes_crowned", 1); if (e.Win && e.OtherHumans > 0) p.AddCounter("mixtapes_won", 1); } return; }
            p.AddCounter("events", 1);
            p.AddCounter(e.Kind + "_events", 1);
            if (e.OtherHumans > 0) p.AddCounter("events_with_friends", 1);
            p.AddCounter("kills", e.Kills); p.AddCounter("deaths", e.Deaths); p.AddCounter("assists", e.Assists); p.AddCounter("revives", e.Revives);
            p.AddCounter("headshot_kills", e.HeadshotKills); p.AddCounter("speed_kills", e.SpeedKills); p.AddCounter("melee_kills", e.MeleeKills); p.AddCounter("vehicle_kills", e.VehicleKills);
            p.AddCounter("streaks_earned", e.StreaksEarned);
            if (e.Kind == ProgressionEvent.Match && (e.Win || (e.Mode == "free_for_all" || e.Mode == "bootleg") && e.Placement == 1) && e.Finished) p.AddCounter("wins", 1);
            if (e.Wave > 0) p.MaxCounter("best_wave", e.Wave);
            if (e.Kind == ProgressionEvent.Race)
            {
                if (e.RaceComplete) p.AddCounter("races_finished", 1);
                if (e.RaceComplete && e.Placement == 1) p.AddCounter("race_wins", 1);
                if (e.RaceComplete && e.Placement >= 1 && e.Placement <= 3) p.AddCounter("podiums", 1);
                p.AddCounter("rings", e.Rings); p.AddCounter("gold_rings", e.GoldRings); p.AddCounter("sour_notes", e.SourNotes); p.AddCounter("rival_hits", e.RivalHits);
            }
            p.AddCounter("warps", e.Warps);
            if (e.NightSurvived) { p.AddCounter("nights_survived", 1); p.MaxCounter("best_volume", e.Volume); }
            foreach (var kv in e.Sums) p.AddCounter(kv.Key, (long)Math.Round(kv.Value));
            foreach (var kv in e.Maxes) p.MaxCounter(kv.Key, (long)Math.Floor(kv.Value + 1e-6));
            p.AddCounter("active_seconds", (long)Math.Round(Math.Max(0, e.ActiveSeconds)));
        }

        static void Add(List<ProgressionLine> lines, int count, string one, string many, long each)
        {
            if (count <= 0 || each == 0) return;
            lines.Add(new ProgressionLine(count + " " + (count == 1 ? one : many), count * each));
        }

        /// <summary>Like Add, but only the first <paramref name="cap"/> pay: "52 RIVAL HITS, 10 PAY".</summary>
        static void Capped(List<ProgressionLine> lines, int count, string one, string many, long each, int cap)
        {
            if (count <= 0 || each == 0) return;
            if (cap <= 0 || count <= cap) { Add(lines, count, one, many, each); return; }
            lines.Add(new ProgressionLine(count + " " + many + ", " + cap + " PAY", cap * each));
        }

        public static string Ordinal(int n)
        {
            int t = n % 100; string s = t >= 11 && t <= 13 ? "TH" : (n % 10) == 1 ? "ST" : (n % 10) == 2 ? "ND" : (n % 10) == 3 ? "RD" : "TH";
            return n.ToString(CultureInfo.InvariantCulture) + s;
        }
    }
}
