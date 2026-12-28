using System;
using System.Collections.Generic;
using System.Linq;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;

/// <summary>The ALL-NIGHTER on paper: the deck, the deals, the duets, the waves and VOLUME.</summary>
static class NightTests
{
    public static void Run(Action<bool, string> check, ProgressionCatalog catalog)
    {
        check(Riffs.All.Length == 24, "24 riffs");
        foreach (RiffFamily f in Enum.GetValues(typeof(RiffFamily))) check(Riffs.All.Count(r => r.Family == f) == 6, "six riffs in " + f);
        check(Riffs.All.All(r => r.Rules.All(t => t.Length > 0 && t.Length <= 52)), "every rule fits a poster (52 letters)");
        check(Riffs.Duets.All(d => Riffs.Find(d.A) != null && Riffs.Find(d.B) != null), "duets name real riffs");
        var open = new HashSet<string>(Riffs.Start);
        foreach (var r in Riffs.All) if (!open.Contains(r.Id)) check(catalog.Find("riff:" + r.Id) != null, "catalog opens " + r.Id);
        check(catalog.Unlocks.Count(u => u.Id.StartsWith("riff:")) == 16, "16 riffs to open");

        // Deals
        int same = 0, short3 = 0, families = 0, deals = 0, noBuild = 0, duets = 0, nights = 400;
        for (int seed = 1; seed <= nights; seed++)
        {
            var hand = new RiffHand(); var dealer = new RiffDealer(seed, null); var again = new RiffDealer(seed, null);
            for (int d = 0; d < 12; d++)
            {
                var a = dealer.Deal(hand, d, 3); var b = again.Deal(hand, d, 3); deals++;
                if (!a.SequenceEqual(b)) same++;
                if (a.Length != 3 || a.Distinct().Count() != 3 || a.Any(r => hand.Stack(r.Id) >= 3)) short3++;
                if (a.Select(r => r.Family).Distinct().Count() != 3) families++;
                if (d >= 2 && Riffs.All.Any(r => hand.Stack(r.Id) < 3 && (hand.Has(r.Id) || Riffs.Duets.Any(x => x.A == r.Id && hand.Has(x.B) || x.B == r.Id && hand.Has(x.A)))) && !a.Any(r => hand.Has(r.Id) || Riffs.Duets.Any(x => x.A == r.Id && hand.Has(x.B) || x.B == r.Id && hand.Has(x.A)))) noBuild++;
                if (hand.Add(a[(seed + d) % 3].Id) != null) duets++;
            }
            check(hand.Picks == 12, "twelve picks in night " + seed);
        }
        check(same == 0, "the same night deals the same posters (" + same + ")");
        check(short3 == 0, "always three different posters, never a full one (" + short3 + ")");
        check(families == 0, "three families on the table (" + families + " of " + deals + ")");
        check(noBuild == 0, "from the third deal one poster builds on your hand (" + noBuild + ")");
        check(duets > nights / 5 && duets < nights * 2, "duets turn up, but not every night (" + duets + " in " + nights + ")");
        // A new player: eight riffs, two in each family
        for (int seed = 1; seed <= 60; seed++)
        {
            var hand = new RiffHand(); var dealer = new RiffDealer(seed, id => open.Contains(id)); check(dealer.Open == 8, "eight riffs on night one");
            for (int d = 0; d < 13; d++) { var a = dealer.Deal(hand, d, 3); check(a.Length == 3, "three posters with eight riffs, deal " + d); hand.Add(a[seed % 3].Id); }
        }
        var h = new RiffHand(); check(h.Add("live_wire") == null && h.Add("long_play").Id == "mains_hum" && h.HasDuet("mains_hum"), "LIVE WIRE + LONG PLAY = MAINS HUM");
        check(h.Add("long_play") == null && h.Stack("long_play") == 2, "a duet is found once"); h.Add("long_play", 2); check(h.Stack("long_play") == 3, "never more than three");
        check(h.Value("long_play", 1f) == 3.2f && h.Value("redline", 2f) == 2f, "values follow the stack");

        // Waves
        for (int seed = 1; seed <= 200; seed++) for (int v = 1; v <= 11; v += 5)
        {
            var plan = new NightPlan(seed, v); NightTheme last = NightTheme.Mixed; var seen = new HashSet<NightTheme>(); bool bad = false, repeat = false, guest = true;
            for (int w = 1; w <= 16; w++)
            {
                var wave = plan.Wave(w); seen.Add(wave.Theme);
                bad |= wave.Total < 2 || wave.AtOnce < 1 || wave.AtOnce > NightPlan.SwarmAtOnce || wave.AtOnce > wave.Total || string.IsNullOrEmpty(wave.Title) || string.IsNullOrEmpty(wave.Line);
                repeat |= w > 1 && wave.Theme == last && w % 4 != 1; last = wave.Theme;
                if (w == 4 || w == 8) guest &= wave.Theme == NightTheme.Guest && wave.Guest != null;
                if (w == 12) guest &= wave.Guest == "headliner";
                if (wave.Guest != null) guest &= plan.Role(wave, 0) == NightRole.Guest && plan.Role(wave, 1) != NightRole.Guest;
            }
            check(!bad, "waves are sane, night " + seed + " volume " + v); check(!repeat, "no theme twice in a row, night " + seed); check(guest, "guests at 4, 8 and the headliner at 12, night " + seed);
            check(seen.Contains(NightTheme.Swarm) && seen.Contains(NightTheme.Flyers) && seen.Contains(NightTheme.Snipers) && seen.Contains(NightTheme.Riders), "all four themes in a night, " + seed);
            check(plan.GuestOf(4) != plan.GuestOf(8), "two different guests, night " + seed);
            check(new NightPlan(seed, v).Wave(6).Theme == plan.Wave(6).Theme, "same seed, same night");
            var inside = new NightPlan(seed, v, true); for (int w = 1; w <= 12; w++) for (int i = 0; i < 8; i++) check(inside.Role(inside.Wave(w), i) != NightRole.Rider, "no hoverbikes indoors");
            string before = null; for (int w = 1; w <= 16; w++) { string g = inside.Wave(w).Guest; if (g == null) continue; check(g != "riot", "RIOT stays outdoors"); check(g != "headliner" && inside.Wave(w).Also != "headliner", "THE HEADLINER needs a sky"); check((inside.Wave(w).Also != null) == (w == 12) && inside.Wave(w).Also != g, "two guests at once close a night indoors"); check(g != before, "two different guests indoors, night " + seed); before = g; }
        }
        check(NightVolume.Steps.Length == 11 && NightVolume.Posters(6) == 3 && NightVolume.Posters(7) == 2 && NightVolume.Respawns(11) == 1, "VOLUME steps");
        // In a room: only guests everybody can fight, a crowd that grows with the room, the same bill on every headset.
        for (int seed = 1; seed <= 60; seed++) for (int v = 1; v <= 11; v += 5) for (int people = 1; people <= 8; people++) foreach (bool inside in new[] { false, true })
        {
            var host = new NightPlan(seed, v, inside, true, people); var guest = new NightPlan(seed, v, inside, true, people); var alone = new NightPlan(seed, v, inside, true, 1);
            for (int w = 1; w <= 16; w++)
            {
                var a = host.Wave(w); var b = guest.Wave(w); check(a.Total == b.Total && a.Title == b.Title && a.Guest == b.Guest && a.Also == b.Also && a.AtOnce == b.AtOnce, "the same wave on both sides");
                check(a.AtOnce >= 1 && a.AtOnce <= NightPlan.CrowdMax && a.AtOnce <= a.Total && a.Total >= alone.Wave(w).Total, "a crowd that fits " + a.AtOnce + "/" + a.Total);
                foreach (var g in new[] { a.Guest, a.Also }) check(g == null || g == "splitlip" || g == "riot" && !inside, "a guest for a room: " + g);
                check(a.Also == null || a.Also != a.Guest && a.Guests == 2, "two different guests"); check(!string.IsNullOrEmpty(a.Title) && (a.Guest == null || !string.IsNullOrEmpty(a.Line)), "words for wave " + w);
                for (int i = 0; i < a.Total; i++) check((host.Role(a, i) == NightRole.Guest) == (i < a.Guests) && (a.GuestAt(i) != null) == (i < a.Guests), "guests walk on first");
            }
            check(NightVolume.RoomRespawns(v, people) == NightVolume.Respawns(v) + people - 1, "a life for every friend");
        }
        var p = new NightPlan(20261222, 1); for (int w = 1; w <= 13; w++) { var x = p.Wave(w); Console.WriteLine("  wave " + w + " " + x.Title + (x.Guest == null ? "" : " " + x.Guest) + " " + x.Total + " (" + x.AtOnce + " at once)"); }
    }
}
