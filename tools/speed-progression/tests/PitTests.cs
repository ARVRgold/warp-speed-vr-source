// THE PIT in the save: floors, stars, picks, foes, the way back in, and what it pays.
using System;
using System.IO;
using System.Linq;
using Ashfall.Integration.Playable.Progression;

static class PitTests
{
    const string One = "lost-and-found", Two = "death-by-catering";
    public static void Run(Action<bool, string> check, ProgressionCatalog catalog)
    {
        var now = new DateTime(2027, 1, 5, 20, 0, 0, DateTimeKind.Utc); var p = ProgressionProfile.Fresh(now); bool best;
        check(!p.PitBeaten(One) && p.PitStars(One) == 0 && p.PitContinue(One) == null && p.PitLast == null && p.PitLevel == 1 && p.PitFalls(One) == -1 && p.PitHardest(One) == -1 && p.PitPickCount(One) == 0 && p.PitOwed("foes") == 0, "a new profile knows nothing of THE PIT");

        // the way back in, through a restart of the game
        var at = new PitMemo { Beat = 6, Beats = 14, Level = 2, Lowest = 1, Falls = 3, Seconds = 401.26, Room = "pawn shop" }; at.Bag.Add("axe"); at.Bag.Add("gun:m1014"); p.KeepPit(One, at); p.PitLast = One; p.PitLevel = 2; check(p.FindPitPick(One, "04"), "a new pick"); check(!p.FindPitPick(One, "04"), "the same pick again is not new"); check(p.BookPitFoe("oddsock", 4) && !p.BookPitFoe("oddsock", 2), "the first oddsock is new, the next is not"); p.OwePit("foes", 6);
        string root = Path.Combine(Path.GetTempPath(), "speed-pit-test-" + Guid.NewGuid().ToString("N"));
        try
        {
            var store = new ProgressionStore(root); check(store.Save(p), "it saves"); var q = new ProgressionStore(root).Load(now); var c = q.PitContinue(One);
            check(c != null && c.Beat == 6 && c.Beats == 14 && c.Level == 2 && c.Lowest == 1 && c.Falls == 3 && Math.Abs(c.Seconds - 401.3) < 1e-6 && c.Room == "pawn shop" && c.Whole && string.Join(",", c.Bag) == "axe,gun:m1014", "the checkpoint is there after a restart"); check(q.PitLast == One && q.PitLevel == 2 && q.PitPickCount(One) == 1 && q.PitFoeCount("oddsock") == 6 && q.PitOwed("foes") == 6, "and so is the rest"); p = q;
        }
        finally { try { Directory.Delete(root, true); } catch (Exception) { } }

        // beaten: one star at once, the others on their own terms
        check(p.BookPit(One, 0, 700, 6, 840, true, out best) == ProgressionProfile.PitStarBeaten && best, "on EASY with six falls: one star"); check(p.PitContinue(One) == null, "a beaten floor has no way back in"); check(p.PitBeaten(One) && p.PitBeaten(One, 0) == 1 && p.PitBeaten(One, 1) == 0 && p.PitHardest(One) == 0 && p.PitFalls(One) == 6, "counted for its own level");
        check(p.BookPit(One, 1, 900, 5, 840, true, out best) == ProgressionProfile.PitStarFalls && best, "five falls is few enough"); check(p.BookPit(One, 1, 840, 9, 840, true, out best) == ProgressionProfile.PitStarPar && best && p.PitStars(One) == 3, "in time on MEDIUM"); check(p.BookPit(One, 1, 850, 0, 840, true, out best) == 0 && !best && p.PitBest(One, 1) == 840 && p.PitBest(One, 0) == 700 && p.PitFalls(One) == 0, "a slower time stays out, fewer falls do not");
        check(p.BookPit(Two, 3, 20, 0, 840, false, out best) == ProgressionProfile.PitStarBeaten && !best && p.PitBest(Two, 3) == 0 && p.PitFalls(Two) == -1 && p.PitHardest(Two) == 3, "who comes in half way beats it, without a time"); check(p.AllPitStars == 4 && p.AllGigStars == 0 && p.AllRaceStars == 0, "its stars open no gigs or races");

        // THE AFTERPARTY: a best wave per level, alone and together; no floor, no stars, no picks
        {
            var q = ProgressionProfile.Fresh(now); int on; check(q.PartyBest(out on) == 0 && on == -1 && q.PartyBand == -1 && q.PartyNights == 0 && q.PartyWave(1, false) == 0, "no party yet"); check(!q.BookParty(1, false, 0, 0) && q.PartyNights == 0, "no wave, no evening");
            check(q.BookParty(1, false, 7, 60) && q.BookParty(1, false, 9, 80) && !q.BookParty(1, false, 8, 200) && q.PartyWave(1, false) == 9 && q.PartyKills(1, false) == 80, "the higher wave counts"); check(q.BookParty(1, false, 9, 91) && !q.BookParty(1, false, 9, 91) && q.PartyKills(1, false) == 91, "the same wave with more beaten is a record, the same again is none");
            check(q.BookParty(1, true, 5, 40) && q.PartyWave(1, true) == 5 && q.PartyWave(1, false) == 9 && q.PartyWave(2, false) == 0, "friends and levels have records of their own"); check(q.BookParty(3, true, 9, 10) && q.PartyBest(out on) == 9 && on == 3, "of two equal ones the harder level is the best"); q.PartyBand = 4; check(q.PartyNights == 7, "every evening counts: " + q.PartyNights);
            check(q.AllPitStars == 0 && q.AllPitPicks == 0 && q.PitLast == null && !q.PitBeaten(ProgressionProfile.PitParty) && ProgressionProfile.PitParty != One, "it gives no stars, no picks, and is no floor to go on with"); var r = ProgressionProfile.FromJson(q.ToJson()); check(r.PartyWave(1, false) == 9 && r.PartyKills(1, false) == 91 && r.PartyWave(3, true) == 9 && r.PartyBand == 4, "it is there after a restart");
        }

        // the pay: the first time about a gig, and never a kill
        var s = new ProgressionService(catalog, ProgressionProfile.Fresh(now)) { LocalNow = () => now.ToLocalTime(), UtcNow = () => now, SkinCount = w => 3 }; s.Profile.LastFirstEventBonus = ProgressionService.DayKey(now.ToLocalTime());
        var a = s.Award(new ProgressionEvent { Kind = ProgressionEvent.Pit, Finished = true, Seconds = 900, ActiveSeconds = 900, EndedLocal = now.ToLocalTime(), Difficulty = "medium", Foes = 70, NewFoes = 17, PitPicks = 1, NewStars = 1, FirstClear = true }); Console.WriteLine("  THE PIT, a floor for the first time: " + string.Join("; ", a.Lines.Select(l => l.ToString())) + " = " + a.Total);
        check(a.Total > 900 && a.Total < 1700, "a floor for the first time pays about a gig: " + a.Total); check(s.Profile.Counter("kills") == 0 && s.Profile.Counter("melee_kills") == 0 && a.Mastery.Count == 0 && a.FeatProgress.Count == 0, "its foes are no kills"); check(s.Profile.Counter("pit_events") == 1, "counted as a trip");
        // the four characters only THE PIT gives: a floor each, and one for all nine picks
        const string Three = "dead-air"; var w = new ProgressionService(catalog, ProgressionProfile.Fresh(now)) { LocalNow = () => now.ToLocalTime(), UtcNow = () => now, SkinCount = _ => 3 }; Func<string, bool> has = id => w.IsUnlocked("outfit:" + id);
        var wings = new[] { "glider:flight_case", "glider:silver_service", "glider:loud_web", "glider:umbrella_riot" };
        check(wings.All(g => catalog.Gated(g) && !w.IsUnlocked(g)) && w.LockReason(wings[0]) == "BEAT LEVEL 1 OF THE PIT" && w.LockReason(wings[3]) == "FIND 9 GOLDEN PICKS IN THE PIT (0/9)" && w.LockStamp(wings[2]) == "THE PIT", "their four gliders wait with them");
        check(catalog.Pit.Count == 8 && catalog.Pit.All(u => catalog.Gated(u.Id)) && !has("roadie") && !has("sous_shark") && !has("encore_widow") && !has("lost_property"), "four outfits wait in THE PIT"); check(w.LockReason("outfit:roadie") == "BEAT LEVEL 1 OF THE PIT" && w.LockStamp("outfit:roadie") == "THE PIT" && w.LockReason("outfit:lost_property") == "FIND 9 GOLDEN PICKS IN THE PIT (0/9)", "and say how: " + w.LockReason("outfit:lost_property"));
        w.Profile.Xp = catalog.TotalFor(40); w.CatchUp(); check(!has("roadie") && !has("lost_property") && !w.Catalog.Unlocks.Any(u => catalog.Pit.Contains(u)), "no level opens them"); check(!wings.Any(w.IsUnlocked), "nor their gliders");
        Func<ProgressionAward> down = () => w.Award(new ProgressionEvent { Kind = ProgressionEvent.Pit, Finished = true, Seconds = 900, ActiveSeconds = 900, EndedLocal = now.ToLocalTime(), Difficulty = "easy" });
        w.Profile.BookPit(One, 0, 700, 6, 840, true, out best); var one = down().Opened; check(one.Any(u => u.Id == "outfit:roadie") && has("roadie") && !has("sous_shark"), "floor 1 opens ROADIE"); check(one.Any(u => u.Id == wings[0]) && !wings.Skip(1).Any(w.IsUnlocked), "and FLIGHT CASE"); w.Profile.BookPit(Two, 1, 700, 6, 840, false, out best); w.Profile.BookPit(Three, 3, 700, 6, 840, true, out best); down(); check(has("sous_shark") && has("encore_widow") && !has("lost_property"), "floors 2 and 3 open SOUS SHARK and ENCORE WIDOW"); check(wings.Take(3).All(w.IsUnlocked) && !w.IsUnlocked(wings[3]), "and SILVER SERVICE and LOUD WEB");
        foreach (var floor in new[] { One, Two, Three }) foreach (var room in new[] { "02", "05", "08" }) { check(!has("lost_property"), "not before the ninth pick"); w.Profile.FindPitPick(floor, room); w.CatchUp(); } check(w.Profile.AllPitPicks == 9 && has("lost_property") && w.LockReason("outfit:lost_property") == null, "nine picks open LOST PROPERTY"); check(w.IsUnlocked(wings[3]), "and UMBRELLA RIOT");
        var old = new ProgressionService(catalog, ProgressionProfile.FromJson(w.Profile.ToJson())); check(old.IsUnlocked("outfit:encore_widow") && old.IsNew("outfit:roadie"), "and it stays so after a restart");

        var b = s.Award(new ProgressionEvent { Kind = ProgressionEvent.Pit, Finished = true, Seconds = 900, ActiveSeconds = 900, EndedLocal = now.ToLocalTime(), Difficulty = "hard", Foes = 70 }); check(b.Total < a.Total * .75 && b.Lines.Any(l => l.Label == "HARD x1.25"), "again pays less: " + b.Total + " " + string.Join("; ", b.Lines.Select(l => l.ToString()))); var h = s.Award(new ProgressionEvent { Kind = ProgressionEvent.Pit, Seconds = 200, ActiveSeconds = 200, EndedLocal = now.ToLocalTime(), Difficulty = "medium", Foes = 12 }); check(h.Total > 100 && h.Total < 220 && !h.Lines.Any(l => l.Label == "LEVEL CLEARED"), "going home half way pays for what was done: " + h.Total);
    }
}
