// Pacing check (spec section 13): plays weak, average and strong players through the live catalog with the real
// award code, then prints minutes to each level and the unlock timeline. Because it calls ProgressionService
// itself, it cannot drift from the game's XP rules.
// Fails if any level up to 20 takes the average player more than 45 minutes of play, or if the average
// player's first 30 minutes open fewer than ten items.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Ashfall.Integration.Playable.Progression;

static class Pacing
{
    sealed class Player
    {
        public string Name; public int SessionMinutes;
        public Func<int, ProgressionEvent> Match, Race, Waves;   // argument: how many of this kind came before
    }

    static ProgressionEvent Combat(double minutes, int kills, int assists, int speed, int heads, int streaks, bool win)
    {
        var e = new ProgressionEvent { Kind = ProgressionEvent.Match, Mode = "team_respawn", Place = "map:amp-sky", Seconds = minutes * 60, ActiveSeconds = minutes * 60, Finished = true, Opponents = 6, Difficulty = "medium", Win = win };
        for (int i = 0; i < kills; i++) e.AddKill("cx4");
        e.Assists = assists; e.SpeedKills = speed; e.HeadshotKills = heads; e.StreaksEarned = streaks;
        return e;
    }
    static ProgressionEvent Race(int n, int place, int rings, int gold, int rival, int sour, int clean, double baseSeconds)
    {
        // A new personal best every third race.
        return new ProgressionEvent { Kind = ProgressionEvent.Race, Mode = "encore", Place = "track:soundhole", Seconds = 390, ActiveSeconds = 390, Finished = true, RaceComplete = true, Laps = 3,
            Placement = place, RaceSeconds = baseSeconds - 2 * (n / 3), Rings = rings, GoldRings = gold, RivalHits = rival, SourNotes = sour, CleanLaps = clean };
    }
    static ProgressionEvent WaveRun(double minutes, int wave, int kills)
    {
        var e = new ProgressionEvent { Kind = ProgressionEvent.Waves, Mode = "waves", Place = "map:demo-arena", Seconds = minutes * 60, ActiveSeconds = minutes * 60, Finished = true, Wave = wave, Opponents = 20 };
        for (int i = 0; i < kills; i++) e.AddKill("ump");
        return e;
    }

    // The spec's model events (section 4): 565 / 880 / 1,235 a match, 630 / 851 / 1,061 a race, waves to 4 / 6 / 8.
    static readonly Player[] Players =
    {
        new Player { Name = "weak", SessionMinutes = 30,
            Match = n => Combat(8, 3, 2, 0, 0, 0, false),
            Race = n => Race(n, 6, 110, 4, 1, 5, 0, 430),
            Waves = n => WaveRun(10, 4, 15) },
        new Player { Name = "average", SessionMinutes = 40,
            Match = n => Combat(8, 8, 3, 2, 1, 1, n % 2 == 0),
            Race = n => Race(n, 3, 141, 9, 4, 3, 1, 400),
            Waves = n => WaveRun(12, 6, 30) },
        new Player { Name = "strong", SessionMinutes = 60,
            Match = n => Combat(8, 14, 3, 5, 3, 2, true),
            Race = n => Race(n, 1, 171, 15, 4, 3, 2, 370),
            Waves = n => WaveRun(14, 8, 45) },
    };

    sealed class Result
    {
        public Player P; public double Minutes; public long Xp;
        public readonly double[] ReachedAt = new double[32];               // play minutes when each level was reached
        public readonly List<Tuple<double, int, string>> Opened = new List<Tuple<double, int, string>>();
    }

    static Result Simulate(ProgressionCatalog catalog, Player p)
    {
        var s = new ProgressionService(catalog, ProgressionProfile.Fresh(new DateTime(2027, 1, 1, 0, 0, 0, DateTimeKind.Utc)));
        var r = new Result { P = p };
        for (int i = 0; i < r.ReachedAt.Length; i++) r.ReachedAt[i] = -1;
        r.ReachedAt[1] = 0;
        double total = 0; int day = 0; double inSession = 0;
        int matches = 0, races = 0, waves = 0, step = 0;
        var firstDay = new Queue<string>(new[] { "soundcheck", "race", "match", "race", "match" });
        var rotation = new[] { "race", "match", "waves", "match" };
        while (s.Level < 30 && total < 60 * 40)
        {
            string kind;
            if (firstDay.Count > 0) kind = firstDay.Dequeue();
            else { kind = rotation[step++ % rotation.Length]; if (kind == "waves" && !s.IsUnlocked("mode:waves")) kind = "match"; }
            ProgressionEvent e;
            if (kind == "soundcheck") e = new ProgressionEvent { Kind = ProgressionEvent.Soundcheck, Seconds = 180, ActiveSeconds = 0, Finished = true };
            else if (kind == "race") e = p.Race(races++);
            else if (kind == "waves") e = p.Waves(waves++);
            else e = p.Match(matches++);
            double minutes = e.Seconds / 60.0;
            if (inSession > 0 && inSession + minutes > p.SessionMinutes + 4) { day++; inSession = 0; }
            inSession += minutes; total += minutes;
            e.EndedLocal = new DateTime(2027, 1, 4, 19, 0, 0, DateTimeKind.Local).AddDays(day).AddMinutes(inSession);
            var a = s.Award(e);
            for (int l = a.LevelBefore + 1; l <= Math.Min(a.LevelAfter, 31); l++) r.ReachedAt[l] = total;
            foreach (var u in a.Opened) r.Opened.Add(Tuple.Create(total, u.Level, u.Id));
            while (s.PicksOwed > 0) { var d = s.Deal(); var t = s.Take(d[0].Id); if (t == null) break; r.Opened.Add(Tuple.Create(total, s.Level, t.Id)); }
        }
        r.Minutes = total; r.Xp = s.Xp;
        return r;
    }

    static string Clock(double minutes)
    {
        if (minutes < 0) return "-";
        return minutes < 90 ? Math.Round(minutes).ToString(CultureInfo.InvariantCulture) + " min" : (minutes / 60).ToString("0.0", CultureInfo.InvariantCulture) + " h";
    }

    public static int Run(ProgressionCatalog catalog)
    {
        var results = Players.Select(p => Simulate(catalog, p)).ToList();
        Console.WriteLine("Play time to reach each level (event minutes, one session a day: weak 30, average 40, strong 60 min)");
        Console.WriteLine("level  " + string.Join("", results.Select(r => r.P.Name.PadLeft(12))) + "   average: this level alone");
        for (int l = 2; l <= 30; l++)
        {
            var avg = results[1];
            string alone = avg.ReachedAt[l] >= 0 && avg.ReachedAt[l - 1] >= 0 ? Clock(avg.ReachedAt[l] - avg.ReachedAt[l - 1]) : "-";
            Console.WriteLine(l.ToString().PadLeft(5) + "  " + string.Join("", results.Select(r => Clock(r.ReachedAt[l]).PadLeft(12))) + "   " + alone.PadLeft(8));
        }
        foreach (var r in results)
            Console.WriteLine(r.P.Name + ": " + (r.Xp / Math.Max(1, r.Minutes)).ToString("0", CultureInfo.InvariantCulture) + " XP/min overall, level 30 after " + Clock(r.ReachedAt[30]));

        var a = results[1];
        Console.WriteLine();
        Console.WriteLine("Average player's unlock timeline");
        foreach (var g in a.Opened.GroupBy(o => o.Item1))
            Console.WriteLine("  " + Clock(g.Key).PadLeft(8) + "  L" + g.Max(o => o.Item2).ToString().PadRight(3) + string.Join(", ", g.Select(o => catalog.NameOf(o.Item3))));

        var problems = new List<string>();
        for (int l = 2; l <= 20; l++)
        {
            double took = a.ReachedAt[l] - a.ReachedAt[l - 1];
            if (a.ReachedAt[l] < 0 || took > 45) problems.Add("level " + l + " takes the average player " + Clock(took) + " (limit 45 min)");
        }
        int early = a.Opened.Count(o => o.Item1 <= 30 + 1e-6);
        Console.WriteLine();
        Console.WriteLine("Average player's first 30 minutes open " + early + " items (minimum 10).");
        if (early < 10) problems.Add("the first 30 minutes open only " + early + " items (minimum 10)");
        foreach (var p in problems) Console.WriteLine("PACING FAIL " + p);
        Console.WriteLine(problems.Count == 0 ? "PACING PASS" : "PACING FAIL");
        return problems.Count == 0 ? 0 : 1;
    }
}
