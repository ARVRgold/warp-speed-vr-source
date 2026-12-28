// Offline tests for the Warp Speed 0.3.0 progression core (spec section 13): store, catalog and award math.
// Golden values come from the spec's XP table (section 4) and level curve (section 5).
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Ashfall.Integration.Playable.Progression;

static class ProgressionTests
{
    static int passed, failed;
    static void Check(bool ok, string what)
    {
        if (ok) { passed++; } else { failed++; Console.WriteLine("FAIL " + what); }
    }
    static void Eq<T>(T expected, T actual, string what) { Check(Equals(expected, actual), what + " (expected " + expected + ", got " + actual + ")"); }

    static string catalogPath;
    static ProgressionCatalog Catalog() { return ProgressionCatalog.Parse(File.ReadAllText(catalogPath)); }
    static DateTime Local(int day, int hour) { return new DateTime(2027, 1, day, hour, 0, 0, DateTimeKind.Local); }
    // A MIXTAPE pays for being played to the end; its songs were paid on their own.
    static void Tapes()
    {
        var s = Fresh(); var a = s.Award(new ProgressionEvent { Kind = ProgressionEvent.Tape, Mode = "mixtape", Finished = true, Laps = 5, Placement = 2 });
        Check(a.Lines.Count == 1 && a.Total == 250, "five songs, no crown: " + a.Total); Check(!a.FirstOfDay && s.Profile.Counter("events") == 0 && s.Profile.Counter("mixtapes") == 1, "not an event of its own");
        a = s.Award(new ProgressionEvent { Kind = ProgressionEvent.Tape, Mode = "mixtape", Finished = true, Laps = 3, Placement = 1, Win = true });
        Check(a.Total == 350 && s.Profile.Counter("tapes_crowned") == 1 && s.Profile.Counter("mixtapes_won") == 0, "champion alone: " + a.Total); Check(a.Patches.Count == 0, "MIX MASTER needs friends");
        a = s.Award(new ProgressionEvent { Kind = ProgressionEvent.Tape, Mode = "mixtape", Finished = true, Laps = 3, Placement = 1, Win = true, OtherHumans = 2 });
        Check(s.Profile.Counter("mixtapes_won") == 1 && a.Patches.Count == 1 && a.Total == 420, "with friends the patch is sewn on: " + a.Total);
        a = s.Award(new ProgressionEvent { Kind = ProgressionEvent.Tape, Laps = 3 }); Check(a.Total == 0, "a stopped tape pays nothing");
    }

    static ProgressionService Fresh(DateTime? now = null)
    {
        var s = new ProgressionService(Catalog(), ProgressionProfile.Fresh(new DateTime(2027, 1, 1, 0, 0, 0, DateTimeKind.Utc)));
        var t = now ?? Local(4, 19);
        s.LocalNow = () => t; s.UtcNow = () => t.ToUniversalTime(); s.SkinCount = w => 3;
        return s;
    }

    static int Main(string[] args)
    {
        catalogPath = args.Length > 0 ? args[0] : "WarpSpeedProgression.json";
        if (args.Length > 1 && args[1] == "pacing") return Pacing.Run(Catalog());
        if (args.Length > 2 && args[1] == "save-forever") return SaveTests.SaveForever(args[2]);
        Levels();
        CatalogChecks();
        AwardGolden();
        Unlocks();
        Feats();
        Picks();
        OldStart();
        MasteryAndPatches();
        Career();
        Races();
        DayRollover();
        Json();
        Store();
        HeatTests.Run(Check); FrameGuardTests.Run(Check); FrameRecordTests.Run(Check);
        NightTests.Run(Check, Catalog());
        MixtapeTests.Run(Check); Tapes();
        PitTests.Run(Check, Catalog());
        SaveTests.Upgrades(Check, Catalog(), Path.Combine(Path.GetDirectoryName(Path.GetFullPath(catalogPath)), "../../../../../../tools/speed-progression/tests/profiles")); SaveTests.PowerCuts(Check, Path.GetFullPath(catalogPath));
        Console.WriteLine((failed == 0 ? "PASS " : "FAIL ") + passed + " passed, " + failed + " failed");
        return failed == 0 ? 0 : 1;
    }

    static void Levels()
    {
        var c = Catalog();
        Eq(500L, c.Need(1), "level 1 to 2 costs 500");
        Eq(4700L, c.Need(29), "level 29 to 30 costs 4,700");
        Eq(0L, c.TotalFor(1), "level 1 total");
        Eq(500L, c.TotalFor(2), "level 2 total");
        Eq(2900L, c.TotalFor(5), "level 5 total (spec table)");
        Eq(9900L, c.TotalFor(10), "level 10 total (spec table)");
        Eq(20650L, c.TotalFor(15), "level 15 total (spec table)");
        Eq(35150L, c.TotalFor(20), "level 20 total (spec table)");
        Eq(53400L, c.TotalFor(25), "level 25 total (spec table)");
        Eq(75400L, c.TotalFor(30), "level 30 total (spec table)");
        Eq(30, c.LevelFor(75400), "75,400 XP is level 30");
        Eq(29, c.LevelFor(75399), "75,399 XP is level 29");
        Eq(31, c.LevelFor(75400 + 4700), "past the cap: flat 4,700 a level");
        long into, need; Eq(2, c.LevelFor(600, out into, out need), "600 XP is level 2"); Eq(100L, into, "100 into level 2"); Eq(650L, need, "level 2 to 3 costs 650");
    }

    static void CatalogChecks()
    {
        var c = Catalog();
        var problems = c.Check();
        foreach (var p in problems) Console.WriteLine("  catalog: " + p);
        Check(problems.Count == 0, "catalog has no structural problems");
        // Every map, mode and gun named in the spec's level table has a row (or is in the start set).
        foreach (var id in new[] { "map:amp-sky", "map:no-vacancy", "map:hot-wax", "map:grave-shift", "map:backstage", "map:multistorey", "map:relay", "map:hull", "mode:bootleg", "record:2", "record:3", "record:4", "circuit:2", "circuit:3", "circuit:4", "map:spillway", "map:sodium-knot", "map:starwell", "map:stonewood", "map:lullaby", "map:last-berth", "map:windseam", "map:cloudweir", "map:shaft",
                                   "mode:free_for_all", "mode:waves", "mode:team_revive", "feature:more_rules",
                                   "vehicle:hoverbike", "vehicle:tank", "vehicle:helicopter", "streak:ground_drone", "streak:ultralight", "gun:gl40" })
            Check(c.Find(id) != null, "catalog row " + id);
        foreach (var id in new[] { "map:screamline", "map:demo-arena", "mode:team_respawn", "gun:cx4", "gun:ump", "gun:m1014", "gun:1911", "melee:katana", "grenade:frag", "streak:uav", "track:soundhole" })
            Check(c.Start.Contains(id), "start set has " + id);
        int guns = c.Unlocks.Count(u => u.Kind == "gun") + c.Cards.Count(u => u.Kind == "gun") + c.Start.Count(s => s.StartsWith("gun:"));
        Eq(35, guns, "35 guns and launchers in the table");
        Eq(35, c.Cards.Count, "35 cards"); Eq(35, c.PicksBy(30), "35 picks by level 30"); Eq(1, c.PicksBy(2), "one pick at level 2"); Eq(5, c.PicksBy(5), "level 5 gives two"); Eq(0, c.PicksBy(1), "no pick at level 1");
        Eq(24, c.Patches.Count, "24 patches"); Eq(24, c.Unlocks.Count(u => u.Kind == "riff") + 8, "24 riffs, 8 from the first night"); Eq(5, c.Unlocks.Count(u => u.Kind == "glider"), "5 gliders to earn"); Eq(7, c.Unlocks.Count(u => u.Kind == "rule"), "6 loud rules and DOUBLE BILL");
        Check(c.Gated("outfit:cinder_scout") && c.Unlocks.All(u => u.Id != "outfit:cinder_scout"), "a patch gates its outfit, no level does");
        // Release criterion: every map, track and mode can be reached by level 25 with no stars at all.
        foreach (var u in c.Unlocks.Where(u => u.Kind == "map" || u.Kind == "track" || u.Kind == "mode" || u.Kind == "record" || u.Kind == "circuit")) Check(u.Level <= 25, u.Id + " opens by level 25");
        // Guns, melee and grenades all carry the 10-kill feat.
        foreach (var u in c.Unlocks.Concat(c.Cards).Where(u => u.Kind == "gun" || u.Kind == "melee" || u.Kind == "grenade")) Check(u.FeatKind == "kills-with" && u.FeatCount == 10, u.Id + " has the 10-kill feat");
        Check(!c.Gated("gun:mg338") && !c.Gated("outfit:nobody"), "unlisted ids are open");
        Check(!c.Gated("map:screamline"), "start ids are open");
    }

    static ProgressionEvent CombatEvent(int kills, int assists, int speed, int heads, int streaks, bool win)
    {
        var e = new ProgressionEvent { Kind = ProgressionEvent.Match, Mode = "team_respawn", Place = "map:amp-sky", Seconds = 480, ActiveSeconds = 480, Finished = true, Opponents = 6, Difficulty = "medium", Win = win };
        for (int i = 0; i < kills; i++) e.AddKill("cx4");
        e.Assists = assists; e.SpeedKills = speed; e.HeadshotKills = heads; e.StreaksEarned = streaks;
        return e;
    }

    static long WithoutFirstOfDay(ProgressionAward a) { return a.Total - (a.FirstOfDay ? 300 : 0); }

    static void AwardGolden()
    {
        // Spec section 4 model: average bot match, 8 min, 8 kills, 3 assists, 2 speed kills, 1 headshot, 1 streak.
        var s = Fresh();
        var a = s.Award(CombatEvent(8, 3, 2, 1, 1, true));
        Eq(980L, WithoutFirstOfDay(a), "average match with a win = 980 (the spec's 880 averages a win half the time)");
        Check(a.FirstOfDay, "first event of the day pays");
        var b = s.Award(CombatEvent(8, 3, 2, 1, 1, false));
        Eq(780L, b.Total, "average match, loss = 780 (spec)");
        Check(!b.FirstOfDay, "first-of-day pays once");
        // Struggling: 3 kills, 2 assists, no win = 150 + 320 + 75 + 20 = 565.
        Eq(565L, Fresh().Award(CombatEvent(3, 2, 0, 0, 0, false)).Total - 300, "struggling match = 565 (spec)");
        // Strong: 14 kills, 5 speed, 3 heads, 2 streaks, win = 150+320+350+75+30+80+200 = 1205 (spec 1,235 adds 3 assists).
        Eq(1235L, Fresh().Award(CombatEvent(14, 3, 5, 3, 2, true)).Total - 300, "strong match = 1,235 (spec)");
        // Waves to wave 6 in 12 min with 30 kills = 150 + 480 + 630 + 450 = 1,710.
        var w = new ProgressionEvent { Kind = ProgressionEvent.Waves, Mode = "waves", Place = "map:demo-arena", Seconds = 720, ActiveSeconds = 720, Finished = true, Wave = 6, Opponents = 20 };
        for (int i = 0; i < 30; i++) w.AddKill("ump");
        Eq(150L + 480 + 300 + 420, Fresh().Award(w).Total - 300, "a night to wave 6: 30 kills at 10, waves 20 to 120");
        w.Wave = 12; Eq(150L + 480 + 300 + 420 + 6 * 120, Fresh().Award(w).Total - 300, "a cleared wave pays 120 at most");
        // Difficulty applies to combat XP only: HARD x1.25 on (200 + 200 win) = +100.
        var hard = CombatEvent(8, 0, 0, 0, 0, true); hard.Difficulty = "hard";
        var h = Fresh().Award(hard);
        Check(h.Lines.Any(l => l.Label.StartsWith("HARD BOTS") && l.Xp == 100), "HARD bots add 25% of combat XP");
        // Few opponents: one bot pays a third per kill.
        var one = CombatEvent(9, 0, 0, 0, 0, false); one.Opponents = 1;
        Check(Fresh().Award(one).Lines.Any(l => l.Label == "9 KILLS" && l.Xp == 9 * 8), "one opponent pays 8 a kill (25 / 3)");
        // Crowd +20% of everything.
        var crowd = CombatEvent(0, 0, 0, 0, 0, false); crowd.OtherHumans = 2;
        var cr = Fresh().Award(crowd);
        Eq((150 + 320 + 300) * 12 / 10L, cr.Total, "crowd bonus is +20%");
        // Short or abandoned events pay only active time.
        var quit = CombatEvent(2, 0, 0, 0, 0, false); quit.Finished = false; quit.Seconds = quit.ActiveSeconds = 60;
        var q = Fresh().Award(quit);
        Check(!q.Lines.Any(l => l.Label == "MATCH FINISHED") && !q.FirstOfDay, "a quit match earns no finish or first-of-day");
        // Active time is capped at 12 minutes.
        var longMatch = CombatEvent(0, 0, 0, 0, 0, false); longMatch.Seconds = longMatch.ActiveSeconds = 30 * 60;
        Check(Fresh().Award(longMatch).Lines.Any(l => l.Label.StartsWith("ACTIVE") && l.Xp == 480), "active time capped at 12 min");
        // FREE FOR ALL places 1-3 pay 200/120/80.
        var ffa = CombatEvent(0, 0, 0, 0, 0, false); ffa.Mode = "free_for_all"; ffa.Placement = 2;
        Check(Fresh().Award(ffa).Lines.Any(l => l.Label == "2ND PLACE" && l.Xp == 120), "FREE FOR ALL 2nd pays 120");
        // Developer fast marker multiplies the total.
        var fast = Fresh(); fast.XpScale = 10;
        var f = fast.Award(CombatEvent(0, 0, 0, 0, 0, false));
        Eq((150 + 320 + 300) * 10L, f.Total, "progress.fast is x10");
    }

    static void Unlocks()
    {
        var s = Fresh();
        Check(s.IsUnlocked("map:screamline") && !s.IsUnlocked("map:amp-sky"), "fresh: SCREAMLINE open, AMP SKY locked");
        Eq("LEVEL 3", s.LockReason("map:amp-sky"), "map lock reason"); Eq("LEVEL 3", s.LockStamp("map:amp-sky"), "map stamp");
        Eq("PICK IT AT A LEVEL-UP OR 10 KILLS WITH IT", s.LockReason("gun:p90"), "card lock reason"); Eq("PICK", s.LockStamp("gun:p90"), "card stamp");
        Eq("PICK FROM LEVEL 10 OR 10 KILLS WITH IT", s.LockReason("gun:smaw"), "heavy card lock reason");
        Eq("LEVEL 10 OR BEAT CONDUCTOR", s.LockReason("glider:baton"), "headliner lock reason");
        Eq("LEVEL 9 OR 5 RACE STARS (0/5)", s.LockReason("record:2"), "record lock reason");
        Eq("LEVEL 21 OR 18 RACE STARS (0/18)", s.LockReason("record:4"), "RECORD 4 opens after RECORD 3"); // 0.4.0
        Eq("PATCH: REACH 80 M/S", s.LockReason("outfit:cinder_scout"), "patch lock reason");
        Check(s.IsWeaponUnlocked("cx4") && !s.IsWeaponUnlocked("p90") && s.IsWeaponUnlocked("mg338"), "weapon ids: start open, p90 locked, unlisted open");
        Eq("mode:waves", s.Next().Id, "NEXT is the first level 2 item");
        var a = s.Award(CombatEvent(8, 3, 2, 1, 1, true));   // 1,280 XP: level 3
        Eq(1, a.LevelBefore, "level before"); Eq(3, a.LevelAfter, "980 + 300 = 1,280 XP reaches level 3");
        Check(a.Opened.Any(u => u.Id == "map:no-vacancy") && a.Opened.Any(u => u.Id == "map:amp-sky"), "levels 2 and 3 open");
        Eq(1, a.PicksOwed, "two levels, but one pick after an event"); Eq(2, s.PicksEarned, "the other one waits");
        Check(s.IsNew("map:amp-sky"), "AMP SKY open and NEW");
        s.MarkSeen("map:amp-sky"); Check(!s.IsNew("map:amp-sky"), "seen clears NEW");
        // A catalog that later moves an item up never takes it back.
        var json = s.Profile.ToJson();
        var moved = Catalog(); moved.Find("map:amp-sky").Level = 9;
        var again = new ProgressionService(moved, ProgressionProfile.FromJson(json));
        Check(again.IsUnlocked("map:amp-sky"), "an unlock is never taken back");
        // Unlock-all marker opens everything without touching the profile.
        var dev = Fresh(); dev.UnlockAll = true;
        Check(dev.IsUnlocked("gun:gl40") && !dev.Profile.IsUnlocked("gun:gl40") && dev.PicksOwed == 0, "progress.unlockall leaves the profile alone");
        // Stars and beaten headliners open rows early.
        var c = Fresh();
        c.Profile.BookRace("soundhole", 1, 300, 95, 310); c.Profile.BookRace("tape-deck", 1, 300, 95, 0); Eq(5, c.Profile.AllRaceStars, "five race stars");
        c.Profile.Beat("conductor");
        var o = c.Award(CombatEvent(0, 0, 0, 0, 0, false));
        Check(o.Opened.Any(u => u.Id == "record:2") && o.Opened.Any(u => u.Id == "glider:baton"), "5 stars open RECORD 2, beating CONDUCTOR opens BATON");
        Eq("race-stars:5", c.Profile.UnlockedBy("record:2"), "the profile says why");
        // Level 30 opens every row, and the picks empty the deck.
        var top = Fresh(); top.Profile.Xp = 75400; top.CatchUp();
        foreach (var u in top.Catalog.Unlocks) if (!top.Profile.IsUnlocked(u.Id)) Check(false, "level 30 opens " + u.Id);
        int taken = 0; while (top.PicksOwed > 0 && taken < 99) { var d = top.Deal(); if (top.Take(d[d.Count - 1].Id) == null) break; taken++; Check(top.PicksOwed == 0, "one pick for each event"); Play(top); }
        Eq(35, taken, "35 picks to take at level 30"); Check(top.Catalog.Cards.All(k => top.IsUnlocked(k.Id)), "by level 30 you own every card");
    }

    // Something finished that pays nothing to speak of: the next pick may be taken.
    static void Play(ProgressionService s) { long xp = s.Profile.Xp; s.Award(CombatEvent(0, 0, 0, 0, 0, false)); s.Profile.Xp = xp; }

    static void OldStart()
    {
        // 0.3.0 began with the MK18, 0.3.1 with the CX4: a pilot who has flown before keeps the MK18.
        var fresh = Fresh(); fresh.CatchUp(); Check(fresh.IsUnlocked("gun:cx4") && !fresh.IsUnlocked("gun:mk18"), "a new pilot starts with the CX4, the MK18 is a card");
        var before = ProgressionProfile.Fresh(DateTime.UtcNow); before.AddCounter("events", 7); var old = new ProgressionService(Catalog(), before); Check(old.IsUnlocked("gun:mk18") && old.IsUnlocked("gun:cx4") && !old.IsNew("gun:mk18"), "an old pilot has both");
        var played = Fresh(); played.CatchUp(); Play(played); played.CatchUp(); Check(!played.IsUnlocked("gun:mk18"), "a new pilot does not get it by playing once");
    }

    static void Picks()
    {
        var s = Fresh(); Check(s.Deal().Count == 0 && s.PicksOwed == 0, "level 1: nothing to pick");
        s.Profile.Xp = 500; s.CatchUp();
        var d = s.Deal(); Eq(3, d.Count, "three cards"); Eq(3, d.Select(c => c.Pick).Distinct().Count(), "three kinds of thing"); Check(d.All(c => !c.Heavy), "no heavy card before level 10");
        var json = s.Profile.ToJson();
        var crash = new ProgressionService(Catalog(), ProgressionProfile.FromJson(json));
        Check(crash.Deal().Select(c => c.Id).SequenceEqual(d.Select(c => c.Id)), "a crash between the deal and the pick deals the same three");
        var before = new ProgressionService(Catalog(), ProgressionProfile.Fresh(new DateTime(2027, 1, 1, 0, 0, 0, DateTimeKind.Utc))); before.Profile.Xp = 500;
        Check(before.Deal().Select(c => c.Id).SequenceEqual(d.Select(c => c.Id)), "even a crash before the save deals the same three");
        Check(s.Take("gun:gl40") == null, "a card that was not dealt cannot be taken");
        var got = s.Take(d[0].Id); Check(got != null && s.IsUnlocked(got.Id) && s.PicksOwed == 0 && s.Take(d[1].Id) == null, "one pick, one card");
        Eq("pick:2", s.Profile.UnlockedBy(got.Id), "the profile says it was a pick");
        s.Profile.Xp = s.Catalog.TotalFor(5); s.CatchUp(); Eq(4, s.PicksEarned, "level 5: two picks there, one each at 3 and 4"); Eq(0, s.PicksOwed, "but this event's pick is taken");
        Play(s); Eq(1, s.PicksOwed, "one more after the next event"); Eq(4, s.PicksEarned, "of four");
        var next = s.Deal(); Check(!next.Any(c => c.Id == d[1].Id || c.Id == d[2].Id), "what you turned down stays away while there are others");
        // Pins
        Check(!s.Pin("gun:smaw"), "a heavy card cannot be pinned before level 10");
        string pin = s.Deck().First(c => !next.Contains(c)).Id;
        Check(s.Pin(pin) && s.Deal().Any(c => c.Id == pin) && s.Deal().Count == 3, "a pinned card joins the table");
        s.Take(s.Deal().First(c => c.Id != pin).Id); Play(s); Check(s.Deal().Any(c => c.Id == pin), "and stays until you take it");
        s.Take(pin); Play(s); Check(s.Pinned == null && s.IsUnlocked(pin), "taking it clears the pin");
        // A gun opened by its feat leaves the table.
        var t = s.Deal(); var gun = t.FirstOrDefault(c => c.Kind == "gun");
        if (gun != null) { var e = CombatEvent(0, 0, 0, 0, 0, false); for (int i = 0; i < 10; i++) e.AddKill(gun.Item); s.Award(e); Check(s.IsUnlocked(gun.Id) && !s.Deal().Any(c => c.Id == gun.Id) && s.Deal().Count == 3, "a gun won by its feat is replaced on the table"); }
        s.Profile.Xp = s.Catalog.TotalFor(10); Check(s.Deck().Any(c => c.Id == "gun:smaw"), "heavy cards join at level 10");
    }

    static void MasteryAndPatches()
    {
        var s = Fresh(); s.SkinCount = w => w == "cx4" ? 2 : 3;
        var e = CombatEvent(9, 0, 0, 0, 0, false); var a = s.Award(e);
        Check(a.Mastery.Count == 1 && a.Mastery[0].Weapon == "cx4" && a.Mastery[0].Step == 1 && a.Mastery[0].Skin && s.SkinOpen("cx4", 1) && !s.SkinOpen("cx4", 2), "110 points: the second skin");
        a = s.Award(CombatEvent(30, 0, 0, 0, 0, false));
        Check(a.Mastery.Count == 1 && !a.Mastery[0].Skin && a.Lines.Any(l => l.Label == "MASTERY WITH THE OPENER" && l.Xp == 250), "no third skin: 250 XP instead");
        a = s.Award(CombatEvent(60, 0, 0, 0, 0, false)); Check(s.FinishOpen("cx4") && a.Mastery.Single().Step == 3, "1,000 points: the black and crimson finish");
        var p = Fresh(); e = CombatEvent(0, 0, 0, 0, 0, false); e.Max("top_speed", 79.9); e.Sum("road_m", 6000);
        Check(p.Award(e).Patches.Count == 0, "79.9 m/s is not 80");
        e = CombatEvent(0, 0, 0, 0, 0, false); e.Max("top_speed", 80.2); e.Sum("road_m", 4000.4); e.Warps = 3; a = p.Award(e);
        Check(a.Patches.Select(x => x.Id).OrderBy(x => x).SequenceEqual(new[] { "road_crew", "terminal_velocity" }), "TERMINAL VELOCITY and ROAD CREW");
        Check(p.IsUnlocked("outfit:cinder_scout") && !p.IsUnlocked("outfit:slag_warden"), "a patch opens its outfit");
        Check(a.Lines.Any(l => l.Label == "3 WARPS" && l.Xp == 30), "WARP pays 10"); e = CombatEvent(0, 0, 0, 0, 0, false); e.Warps = 14; Check(p.Award(e).Lines.Any(l => l.Label == "14 WARPS, 10 PAY" && l.Xp == 100), "ten times an event");
        foreach (var b in ProgressionService.BossIds) p.Profile.Beat(b);
        Check(p.Award(CombatEvent(0, 0, 0, 0, 0, false)).Patches.Any(x => x.Id == "stage_crasher"), "four bosses: STAGE CRASHER");
        p.Profile.Xp = p.Catalog.TotalFor(30); Check(p.Award(CombatEvent(0, 0, 0, 0, 0, false)).Patches.Any(x => x.Id == "top_of_the_bill") && p.PatchPlate == 0, "level 30: TOP OF THE BILL"); p.Profile.Xp += 10 * 4700; Eq(2, p.PatchPlate, "level 40: brass");
        // Extras
        e = CombatEvent(0, 0, 0, 0, 0, false); e.Kind = ProgressionEvent.Gig; e.NewStars = 2; e.FirstVolume = 3; e.TonightFirst = true; a = Fresh().Award(e);
        Check(a.Lines.Any(l => l.Label == "2 NEW STARS" && l.Xp == 200) && a.Lines.Any(l => l.Label == "VOLUME 3 SURVIVED" && l.Xp == 500) && a.Lines.Any(l => l.Label == "TONIGHT" && l.Xp == 400) && a.Lines.Any(l => l.Label == "GIG PLAYED"), "stars, VOLUME and TONIGHT pay once");
        var trial = new ProgressionEvent { Kind = ProgressionEvent.Trial, Mode = "trial", Place = "track:tape-deck", Seconds = 95, ActiveSeconds = 95, Finished = true, NewMedals = 3 }; a = Fresh().Award(trial);
        Check(a.Lines.Any(l => l.Label == "BRONZE TIME" && l.Xp == 100) && a.Lines.Any(l => l.Label == "SILVER TIME" && l.Xp == 150), "medal times pay once each");
        var waits = Fresh(); waits.Profile.SetNote("turn", "x"); trial.Seconds = trial.ActiveSeconds = 62; trial.NewMedals = 0; waits.Award(trial); Check(waits.Profile.Note("turn") == null, "a time trial brings the next pick"); waits.Profile.SetNote("turn", "x"); trial.Finished = false; waits.Award(trial); Check(waits.Profile.Note("turn") != null, "a trial you left does not");
    }

    static void Career()
    {
        var p = ProgressionProfile.Fresh(DateTime.UtcNow);
        Eq(7, p.BookRace("x", 1, 100, 33, 120), "a win under the gold time: three stars at once"); Eq(0, p.BookRace("x", 2, 90, 30, 120), "no star twice"); Eq(1, p.RacePlace("x"), "best place stays"); Eq(90.0, p.RaceSeconds("x"), "best time moves"); Eq(3, p.RaceStars("x"), "three stars");
        Check(p.BookTrial("x", 31) && !p.BookTrial("x", 32) && p.TrialLap("x") == 31, "trial best");
        Eq(-1, p.TrialMedals("x"), "a lap from 0.3.0 has no medals written down"); p.KeepMedals("x", 7); p.KeepMedals("x", 1); Eq(7, p.TrialMedals("x"), "a medal stays"); Eq(-1, p.TrialMedals("y"), "no lap, no medals"); p.KeepMedals("y", 0); Eq(0, p.TrialMedals("y"), "a slow lap is written down too");
        Check(!p.BookRival("BASS", true) && !p.BookRival("BASS", true) && p.BookRival("BASS", true) && p.RivalChallenge("BASS"), "three wins in a row put the flyer up");
        p.BookChallenge("BASS", true); Check(p.RivalSticker("BASS") && !p.RivalChallenge("BASS"), "winning the duel keeps the sticker"); p.BookRival("REED", true); p.BookRival("REED", false); p.BookRival("REED", true); Eq(1, p.RivalStreak("REED"), "a loss breaks the streak");
        Eq(3, p.BookGig("g", true, 3), "gig stars as bits"); Eq(4, p.BookGig("g", true, 5), "only the new ones"); Eq(3, p.GigStars("g"), "all three"); Eq(0, p.BookGig("h", false, 7), "a lost gig has none"); Eq(3, p.AllGigStars, "gig stars add up");
        Check(p.BookNight(12, 1, true) && !p.BookNight(9, 1, true) && p.NightWave == 12 && p.NightVolume == 1, "VOLUME 1 beaten once"); Check(p.FindDuet("pinball") && !p.FindDuet("pinball"), "a duet is found once");
        Check(p.BookTonight("d1", 10) && !p.BookTonight("d1", 8) && p.TonightScore("d1") == 10 && p.TonightScore("d2") == 0 && p.BookTonight("d2", 1), "TONIGHT keeps the best of the day");
        p.SetNote("champion", "SAM"); var q = ProgressionProfile.FromJson(p.ToJson()); Check(q.Note("champion") == "SAM" && q.RaceStars("x") == 3 && q.RivalSticker("BASS") && q.TonightScore("d2") == 1, "the career survives a save");
    }

    static void Feats()
    {
        var s = Fresh();
        var e = CombatEvent(0, 0, 0, 0, 0, false);
        for (int i = 0; i < 6; i++) e.AddKill("m60");
        var a = s.Award(e);
        Check(!s.IsUnlocked("gun:m60") && a.FeatProgress.Any(p => p.Key == "gun:m60" && p.Value == 6), "6 kills with a locked M60: progress 6/10");
        Eq("PICK IT AT A LEVEL-UP OR 10 KILLS WITH IT (6/10)", s.LockReason("gun:m60"), "lock reason shows feat progress");
        var e2 = CombatEvent(0, 0, 0, 0, 0, false);
        for (int i = 0; i < 4; i++) e2.AddKill("m60");
        var b = s.Award(e2);
        Check(s.IsUnlocked("gun:m60") && b.Opened.Any(u => u.Id == "gun:m60") && s.Profile.UnlockedBy("gun:m60") == "feat:kills-with", "10th kill opens the M60");
        Check(s.Profile.Mastery("m60") == 10 * 10 + 2 * 20, "mastery: 10 a kill + 20 an event");
    }

    static void Races()
    {
        var s = Fresh();
        // Spec model: 3rd place, 141 rings, 9 gold, 4 rival hits, 3 sour notes, 1 clean lap, 6.5 min = 809 (851 until 0.3.0).
        ProgressionEvent Race(int place, double seconds)
        {
            return new ProgressionEvent { Kind = ProgressionEvent.Race, Mode = "encore", Place = "track:soundhole", Seconds = 390, ActiveSeconds = 390, Finished = true, RaceComplete = true,
                Placement = place, RaceSeconds = seconds, Rings = 141, GoldRings = 9, RivalHits = 4, SourNotes = 3, CleanLaps = 1, Laps = 3 };
        }
        var a = s.Award(Race(3, 380));
        Eq(809L + 200 + 300, a.Total, "first race: 809 + first finish 200 + first of day 300");
        Check(a.FirstFinish, "first finish flagged");
        var b = s.Award(Race(4, 379));
        Check(b.PersonalBest && b.Lines.Any(l => l.Label == "PERSONAL BEST" && l.Xp == 60), "a faster time pays a personal best");
        var c = s.Award(Race(1, 390));
        Check(!c.PersonalBest && !c.FirstFinish, "a slower time pays no best");
        Eq(379.0, s.Profile.BestSeconds("track:soundhole"), "best time kept");
        Eq(1, s.Profile.BestPlace("track:soundhole"), "best place kept");
        var online = Race(1, 300); online.Online = true; online.Place = "track:soundhole";
        Check(!s.Award(online).PersonalBest, "online races do not set bests");
        var spam = Race(5, 500); spam.RivalHits = 115; spam.SourNotes = 40;
        var sp = s.Award(spam);
        Check(sp.Lines.Any(l => l.Label == "115 RIVAL HITS, 10 PAY" && l.Xp == 120) && sp.Lines.Any(l => l.Label == "40 SOUR NOTES, 10 PAY" && l.Xp == 50), "rival hits and sour notes pay for 10 a race");
        var dnf = Race(2, 0); dnf.RaceComplete = false;
        Check(!s.Award(dnf).Lines.Any(l => l.Label.EndsWith("PLACE")), "an unfinished race pays no place");
    }

    static void DayRollover()
    {
        Eq("2027-01-04", ProgressionService.DayKey(Local(5, 3)), "3 a.m. still counts as the previous day");
        Eq("2027-01-05", ProgressionService.DayKey(Local(5, 4)), "4 a.m. starts the day");
        var s = Fresh();
        var e1 = CombatEvent(0, 0, 0, 0, 0, false); e1.EndedLocal = Local(5, 2);
        var e2 = CombatEvent(0, 0, 0, 0, 0, false); e2.EndedLocal = Local(5, 5);
        Check(s.Award(e1).FirstOfDay && s.Award(e2).FirstOfDay, "2 a.m. and 5 a.m. are different days");
    }

    static void Json()
    {
        var text = "{\"schema\":\"warpspeed.profile/1\",\"xp\":12840,\"future\":{\"a\":[1,2,{\"b\":\"x\\\"y\"}]},\"unlocked\":{}}";
        var p = ProgressionProfile.FromJson(text);
        Eq(12840L, p.Xp, "xp read");
        p.Xp = 13000;
        var back = ProgressionProfile.FromJson(p.ToJson());
        var fut = ProgressionJson.Obj(back.Root, "future");
        Check(fut != null && ProgressionJson.Arr(fut, "a").Count == 3, "unknown fields survive a write");
        Eq(13000L, back.Xp, "xp written");
        bool threw = false; try { ProgressionProfile.FromJson("{\"schema\":\"something/1\"}"); } catch (FormatException) { threw = true; }
        Check(threw, "a non-profile is refused");
        var newer = ProgressionProfile.FromJson("{\"schema\":\"warpspeed.profile/7\",\"xp\":5}");
        Eq(5L, newer.Xp, "a newer profile version still reads");
    }

    static void Store()
    {
        string root = Path.Combine(Path.GetTempPath(), "speed-progression-test-" + Guid.NewGuid().ToString("N"));
        try
        {
            var now = new DateTime(2027, 1, 5, 12, 0, 0, DateTimeKind.Utc);
            var store = new ProgressionStore(root);
            var p = store.Load(now); Eq("fresh", store.LoadedFrom, "no file: fresh");
            p.Xp = 4200; p.Root["future"] = "kept";
            Check(store.Save(p), "save");
            var q = store.Load(now); Eq("file", store.LoadedFrom, "round trip from the file"); Eq(4200L, q.Xp, "xp round trip");
            Eq("kept", ProgressionJson.Str(q.Root, "future"), "unknown field round trip");
            q.Xp = 5000; store.Save(q);
            Check(File.Exists(store.BackupPath) && ProgressionProfile.FromJson(File.ReadAllText(store.BackupPath)).Xp == 4200, "the previous good file is the .bak");
            // Damaged file: load the .bak.
            File.WriteAllText(store.ProfilePath, "{\"schema\":\"warpspeed.profile/1\",\"xp\":");
            var r = store.Load(now); Eq("bak", store.LoadedFrom, "damaged file falls back to .bak"); Eq(4200L, r.Xp, ".bak content");
            // Saving over a damaged file keeps the good .bak.
            r.Xp = 4300; store.Save(r);
            Eq(4200L, ProgressionProfile.FromJson(File.ReadAllText(store.BackupPath)).Xp, "a damaged file never replaces a good .bak");
            // Killed between the two renames: profile.json missing, .tmp complete.
            var s2 = store.Load(now); s2.Xp = 7777;
            File.WriteAllText(store.TempPath, s2.ToJson()); File.Delete(store.ProfilePath);
            var t = store.Load(now); Eq("tmp", store.LoadedFrom, "a finished .tmp is used when the file is missing"); Eq(7777L, t.Xp, ".tmp content");
            // Everything damaged: set aside, start fresh, never delete.
            File.WriteAllText(store.ProfilePath, "garbage"); File.WriteAllText(store.TempPath, "garbage"); File.WriteAllText(store.BackupPath, "{");
            var u = store.Load(now);
            Eq("recovered", store.LoadedFrom, "all damaged: recovered");
            Check(u.Xp == 0 && u.RecoveryNote != null, "fresh profile with a note");
            Check(Directory.GetFiles(store.Folder, "profile.corrupt-*").Length == 3, "all three damaged copies kept");
            // START FRESH moves the profile aside.
            store.Save(new Func<ProgressionProfile>(() => { var x = ProgressionProfile.Fresh(now); x.Xp = 900; return x; })());
            var fresh = store.StartFresh(now.AddMinutes(1));
            Check(fresh.Xp == 0 && Directory.GetFiles(store.Folder, "profile.set-aside-*").Length >= 1, "START FRESH sets the old profile aside");
        }
        finally { try { Directory.Delete(root, true); } catch (Exception) { } }
    }
}
