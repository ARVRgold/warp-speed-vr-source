using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// 0.3.0 progression catalog (spec section 8): everything you tune, read from WarpSpeedProgression.json. The level curve,
    /// the XP values, the starting set, every unlock with its level (and what else can open it), the deck of cards for "pick
    /// one of three", and the 24 patches. An id that the catalog does not list is always open, so new content stays playable
    /// until it is given a place in the table.
    /// Id prefixes: gun: melee: grenade: streak: vehicle: glider: map: track: record: circuit: mode: feature: rule: riff:
    /// outfit: trail-pattern: trail-color:
    /// </summary>
    public sealed class ProgressionCatalog
    {
        public const string Schema = "warpspeed.catalog/2";

        public sealed class Unlock
        {
            public string Id, Name, FeatKind;
            /// <summary>One line about a card, in marker pen under its picture.</summary>
            public string Line;
            public int Level, FeatCount;
            public bool Big;
            /// <summary>Another way in: "race-stars" or "gig-stars" with OrCount, or "beat" with OrWho (a headliner or boss).
            /// The only way in for the rows of "pit": "pit-floor" with OrWho (the floor) or "pit-picks" with OrCount; Line says it.</summary>
            public string OrKind, OrWho;
            public int OrCount;
            /// <summary>A card of the pick deck: its kind (pistol, smg, rifle, blade, ...). Null for rows with a level.</summary>
            public string Pick;
            public bool Heavy;
            public bool IsCard { get { return Pick != null; } }
            internal int Order;   // file order, so the sort below is stable
            public string Kind { get { int c = Id.IndexOf(':'); return c < 0 ? "" : Id.Substring(0, c); } }
            public string Item { get { int c = Id.IndexOf(':'); return c < 0 ? Id : Id.Substring(c + 1); } }
        }

        /// <summary>A sewn patch (spec 17.2): earned when a lifetime counter reaches its count. It opens one of the older outfits.</summary>
        public sealed class Patch { public string Id, Name, Group, Goal, Counter, Opens; public long Count; }

        /// <summary>XP values (spec section 4). Field names match catalog.json "xp".</summary>
        public sealed class XpTable
        {
            public int Finish = 150, ActivePerMin = 40, ActiveCapMin = 12, FirstOfDay = 300, MinEventSeconds = 90;
            public int Kill = 25, KillWaves = 15, Assist = 10, Revive = 30, Headshot = 10, SpeedKill = 15, MultiKill = 20;
            public int StreakEarned = 40, StreakKill = 15, WavePer = 30, FewOpponents = 3;
            public int[] Win = { 200, 120, 80 };
            public int[] Place = { 250, 190, 140, 100, 70, 50, 40, 30 };
            public int Ring = 1, GoldRing = 5, RivalHit = 15, SourNote = 5, CleanLap = 40, PersonalBest = 100, FirstFinish = 300;
            /// <summary>Rival hits and popped sour notes pay for at most this many per race (the smoke race showed 115 hits).</summary>
            public int RaceHitCap = 10;
            public int[] Medal = { 100, 150, 250, 500 };
            public int Soundcheck = 300;
            /// <summary>Spec 8.3: WARP pays the first ten times, a cleared wave at most WaveMax, the first win at each VOLUME, TONIGHT once a day.</summary>
            public int Warp = 10, WarpCap = 10, WaveMax = 120, Volume = 500, Tonight = 400, GigStar = 100, RaceStar = 100;
            /// <summary>A MIXTAPE to the end: every song once more, and the champion on top (the songs themselves were paid as played).</summary>
            public int TapeSong = 50, TapeWin = 200;
            /// <summary>THE PIT: a floor beaten for the first time, a foe, a kind beaten for the first time, a golden pick, a star.</summary>
            public int PitFloor = 250, PitFoe = 2, PitNew = 15, PitPick = 75, PitStar = 75;
            /// <summary>A mastery step on a gun that has no skin for it.</summary>
            public int SkinInstead = 250;
            public double Crowd = .2;
            public readonly Dictionary<string, double> Difficulty = new Dictionary<string, double>(StringComparer.Ordinal)
                { { "easy", .8 }, { "medium", 1 }, { "hard", 1.25 }, { "nightmare", 1.4 } };
        }

        /// <summary>The deck (spec 8.1): Cards face up, one pick a level, one more every BonusEvery levels, heavy cards from HeavyFrom.</summary>
        public int PickCards = 3, PicksPerLevel = 1, PickBonusEvery = 5, HeavyFrom = 10;
        public int[] MasterySteps = { 100, 400, 1000 };
        public readonly List<Unlock> Cards = new List<Unlock>();
        public readonly List<Patch> Patches = new List<Patch>();
        /// <summary>What only THE PIT gives: a beaten floor or enough golden picks open it, no level does.</summary>
        public readonly List<Unlock> Pit = new List<Unlock>();
        public int LevelBase = 500, LevelStep = 150, LevelCap = 30, AfterCap = 4700;
        public readonly XpTable Xp = new XpTable();
        public readonly HashSet<string> Start = new HashSet<string>(StringComparer.Ordinal);
        public readonly List<Unlock> Unlocks = new List<Unlock>();
        readonly Dictionary<string, Unlock> byId = new Dictionary<string, Unlock>(StringComparer.Ordinal);
        readonly Dictionary<string, string> startNames = new Dictionary<string, string>(StringComparer.Ordinal);
        public readonly List<string> Errors = new List<string>();

        // ---------- levels ----------

        /// <summary>XP to go from level L to L+1 (500 + 150 (L - 1) up to the cap, then a flat AfterCap).</summary>
        public long Need(int level)
        {
            if (level < 1) level = 1;
            return level >= LevelCap ? AfterCap : LevelBase + (long)LevelStep * (level - 1);
        }

        /// <summary>Total XP to reach a level (level 1 is 0).</summary>
        public long TotalFor(int level)
        {
            long total = 0;
            for (int l = 1; l < level; l++) total += Need(l);
            return total;
        }

        /// <summary>Level for a total, with the XP into that level and the XP the next level needs.</summary>
        public int LevelFor(long xp, out long into, out long need)
        {
            if (xp < 0) xp = 0;
            int level = 1; long left = xp;
            while (left >= Need(level) && level < 100000) { left -= Need(level); level++; }
            into = left; need = Need(level);
            return level;
        }
        public int LevelFor(long xp) { long a, b; return LevelFor(xp, out a, out b); }

        /// <summary>Picks a player of this level has been given in all.</summary>
        public int PicksBy(int level)
        {
            int l = Math.Min(level, LevelCap); if (l < 2) return 0;
            return (l - 1) * PicksPerLevel + (PickBonusEvery > 0 ? l / PickBonusEvery : 0);
        }

        // ---------- lookups ----------

        public Unlock Find(string id) { Unlock u; return id != null && byId.TryGetValue(id, out u) ? u : null; }

        /// <summary>True when the catalog places this id behind a level or feat (start items and unlisted ids are open).</summary>
        public bool Gated(string id) { return id != null && byId.ContainsKey(id) && !Start.Contains(id); }

        /// <summary>A weapon id from the game (mk18, katana, frag) to its catalog row, whatever its prefix.</summary>
        public Unlock FindItem(string weaponId)
        {
            if (string.IsNullOrEmpty(weaponId)) return null;
            return Find("gun:" + weaponId) ?? Find("melee:" + weaponId) ?? Find("grenade:" + weaponId);
        }
        public string ItemId(string weaponId)
        {
            var u = FindItem(weaponId); if (u != null) return u.Id;
            foreach (var p in new[] { "gun:", "melee:", "grenade:" }) if (Start.Contains(p + weaponId)) return p + weaponId;
            return null;
        }

        public Patch FindPatch(string id) { foreach (var p in Patches) if (p.Id == id) return p; return null; }

        public string NameOf(string id)
        {
            var u = Find(id); if (u != null && !string.IsNullOrEmpty(u.Name)) return u.Name;
            string n; if (id != null && startNames.TryGetValue(id, out n)) return n;
            return null;
        }

        public IEnumerable<Unlock> At(int level) { foreach (var u in Unlocks) if (u.Level == level) yield return u; }

        // ---------- parse ----------

        public static ProgressionCatalog Parse(string json)
        {
            var c = new ProgressionCatalog();
            var root = ProgressionJson.Obj(ProgressionJson.Parse(json));
            if (root == null) throw new FormatException("catalog: not an object");
            if (ProgressionJson.Str(root, "schema") != Schema) throw new FormatException("catalog: schema must be " + Schema);
            var levels = ProgressionJson.Obj(root, "levels");
            c.LevelBase = ProgressionJson.Int(levels, "base", c.LevelBase);
            c.LevelStep = ProgressionJson.Int(levels, "step", c.LevelStep);
            c.LevelCap = ProgressionJson.Int(levels, "cap", c.LevelCap);
            c.AfterCap = ProgressionJson.Int(levels, "afterCap", c.AfterCap);
            ReadXp(c.Xp, ProgressionJson.Obj(root, "xp"));
            var start = ProgressionJson.Arr(root, "start");
            if (start != null)
                foreach (var s in start)
                {
                    var row = s as Dictionary<string, object>;
                    string id = row != null ? ProgressionJson.Str(row, "id") : s as string;
                    if (string.IsNullOrEmpty(id)) { c.Errors.Add("start: empty id"); continue; }
                    if (!c.Start.Add(id)) c.Errors.Add("start: duplicate " + id);
                    string name = row != null ? ProgressionJson.Str(row, "name") : null;
                    if (!string.IsNullOrEmpty(name)) c.startNames[id] = name;
                }
            var unlocks = ProgressionJson.Arr(root, "unlocks");
            if (unlocks != null)
                foreach (var o in unlocks)
                {
                    var row = o as Dictionary<string, object>;
                    if (row == null) { c.Errors.Add("unlocks: row is not an object"); continue; }
                    var u = new Unlock { Id = ProgressionJson.Str(row, "id"), Name = ProgressionJson.Str(row, "name"), Level = ProgressionJson.Int(row, "level", 0), Big = ProgressionJson.Bool(row, "big", false) };
                    var or = ProgressionJson.Obj(row, "or");
                    if (or != null)
                    {
                        string who = ProgressionJson.Str(or, "beat");
                        if (who != null) { u.OrKind = "beat"; u.OrWho = who; }
                        else if (or.ContainsKey("race-stars")) { u.OrKind = "race-stars"; u.OrCount = ProgressionJson.Int(or, "race-stars", 0); }
                        else if (or.ContainsKey("gig-stars")) { u.OrKind = "gig-stars"; u.OrCount = ProgressionJson.Int(or, "gig-stars", 0); }
                        if (u.OrKind == null || u.OrKind != "beat" && u.OrCount <= 0) c.Errors.Add("unlocks: " + u.Id + " unknown \"or\"");
                    }
                    ReadFeat(c, u, row);
                    if (string.IsNullOrEmpty(u.Id) || u.Id.IndexOf(':') <= 0) { c.Errors.Add("unlocks: bad id '" + u.Id + "'"); continue; }
                    if (u.Level < 2) c.Errors.Add("unlocks: " + u.Id + " level " + u.Level + " (must be 2 or more)");
                    if (c.byId.ContainsKey(u.Id)) { c.Errors.Add("unlocks: duplicate " + u.Id); continue; }
                    if (c.Start.Contains(u.Id)) c.Errors.Add("unlocks: " + u.Id + " is also in the starting set");
                    u.Order = c.Unlocks.Count; c.byId[u.Id] = u; c.Unlocks.Add(u);
                }
            var cards = ProgressionJson.Arr(root, "cards");
            if (cards != null)
                foreach (var o in cards)
                {
                    var row = o as Dictionary<string, object>;
                    var u = row == null ? null : new Unlock { Id = ProgressionJson.Str(row, "id"), Name = ProgressionJson.Str(row, "name"), Pick = ProgressionJson.Str(row, "pick"), Line = ProgressionJson.Str(row, "line"), Heavy = ProgressionJson.Bool(row, "heavy", false) };
                    if (u == null || string.IsNullOrEmpty(u.Id) || u.Id.IndexOf(':') <= 0 || string.IsNullOrEmpty(u.Pick)) { c.Errors.Add("cards: bad row"); continue; }
                    if (c.byId.ContainsKey(u.Id) || c.Start.Contains(u.Id)) { c.Errors.Add("cards: " + u.Id + " has another place already"); continue; }
                    ReadFeat(c, u, row);
                    u.Order = c.Cards.Count; c.byId[u.Id] = u; c.Cards.Add(u);
                }
            var picks = ProgressionJson.Obj(root, "picks");
            c.PickCards = ProgressionJson.Int(picks, "cards", c.PickCards); c.PicksPerLevel = ProgressionJson.Int(picks, "perLevel", c.PicksPerLevel);
            c.PickBonusEvery = ProgressionJson.Int(picks, "bonusEvery", c.PickBonusEvery); c.HeavyFrom = ProgressionJson.Int(picks, "heavyFrom", c.HeavyFrom);
            c.MasterySteps = Ints(root, "mastery", c.MasterySteps);
            var patches = ProgressionJson.Arr(root, "patches");
            if (patches != null)
                foreach (var o in patches)
                {
                    var row = o as Dictionary<string, object>; if (row == null) { c.Errors.Add("patches: bad row"); continue; }
                    var p = new Patch { Id = ProgressionJson.Str(row, "id"), Name = ProgressionJson.Str(row, "name"), Group = ProgressionJson.Str(row, "group"), Goal = ProgressionJson.Str(row, "goal"),
                        Counter = ProgressionJson.Str(row, "counter"), Opens = ProgressionJson.Str(row, "opens"), Count = ProgressionJson.Long(row, "count", 0) };
                    if (string.IsNullOrEmpty(p.Id) || string.IsNullOrEmpty(p.Counter) || p.Count <= 0 || c.FindPatch(p.Id) != null) { c.Errors.Add("patches: bad row '" + p.Id + "'"); continue; }
                    c.Patches.Add(p);
                    // The outfit a patch opens is gated like any row, but only the patch opens it.
                    if (!string.IsNullOrEmpty(p.Opens))
                    {
                        if (c.byId.ContainsKey(p.Opens) || c.Start.Contains(p.Opens)) { c.Errors.Add("patches: " + p.Opens + " has another place already"); continue; }
                        c.byId[p.Opens] = new Unlock { Id = p.Opens, Name = p.Name, OrKind = "patch", OrWho = p.Id, Order = int.MaxValue };
                    }
                }
            var pit = ProgressionJson.Arr(root, "pit");
            if (pit != null)
                foreach (var o in pit)
                {
                    var row = o as Dictionary<string, object>; if (row == null) { c.Errors.Add("pit: bad row"); continue; }
                    string floor = ProgressionJson.Str(row, "floor"); int found = ProgressionJson.Int(row, "picks", 0);
                    var u = new Unlock { Id = ProgressionJson.Str(row, "id"), Name = ProgressionJson.Str(row, "name"), Line = ProgressionJson.Str(row, "goal"), OrKind = floor != null ? "pit-floor" : "pit-picks", OrWho = floor, OrCount = found, Order = int.MaxValue };
                    if (string.IsNullOrEmpty(u.Id) || u.Id.IndexOf(':') <= 0 || string.IsNullOrEmpty(u.Line) || (floor == null) == (found <= 0)) { c.Errors.Add("pit: bad row '" + u.Id + "'"); continue; }
                    if (c.byId.ContainsKey(u.Id) || c.Start.Contains(u.Id)) { c.Errors.Add("pit: " + u.Id + " has another place already"); continue; }
                    c.byId[u.Id] = u; c.Pit.Add(u);
                }
            c.Unlocks.Sort(delegate (Unlock a, Unlock b) { return a.Level != b.Level ? a.Level.CompareTo(b.Level) : a.Order.CompareTo(b.Order); });
            return c;
        }

        static void ReadFeat(ProgressionCatalog c, Unlock u, Dictionary<string, object> row)
        {
            var feat = ProgressionJson.Obj(row, "feat"); if (feat == null) return;
            u.FeatKind = ProgressionJson.Str(feat, "kind"); u.FeatCount = ProgressionJson.Int(feat, "count", 0);
            if (u.FeatKind != "kills-with" || u.FeatCount <= 0) c.Errors.Add("unlocks: " + u.Id + " unknown feat " + u.FeatKind);
        }

        static void ReadXp(XpTable x, Dictionary<string, object> d)
        {
            if (d == null) return;
            x.Finish = ProgressionJson.Int(d, "finish", x.Finish);
            x.ActivePerMin = ProgressionJson.Int(d, "activePerMin", x.ActivePerMin);
            x.ActiveCapMin = ProgressionJson.Int(d, "activeCapMin", x.ActiveCapMin);
            x.FirstOfDay = ProgressionJson.Int(d, "firstOfDay", x.FirstOfDay);
            x.MinEventSeconds = ProgressionJson.Int(d, "minEventSeconds", x.MinEventSeconds);
            x.Kill = ProgressionJson.Int(d, "kill", x.Kill);
            x.KillWaves = ProgressionJson.Int(d, "killWaves", x.KillWaves);
            x.Assist = ProgressionJson.Int(d, "assist", x.Assist);
            x.Revive = ProgressionJson.Int(d, "revive", x.Revive);
            x.Headshot = ProgressionJson.Int(d, "headshot", x.Headshot);
            x.SpeedKill = ProgressionJson.Int(d, "speedKill", x.SpeedKill);
            x.MultiKill = ProgressionJson.Int(d, "multiKill", x.MultiKill);
            x.StreakEarned = ProgressionJson.Int(d, "streakEarned", x.StreakEarned);
            x.StreakKill = ProgressionJson.Int(d, "streakKill", x.StreakKill);
            x.WavePer = ProgressionJson.Int(d, "wavePer", x.WavePer);
            x.FewOpponents = ProgressionJson.Int(d, "fewOpponents", x.FewOpponents);
            x.Win = Ints(d, "win", x.Win);
            x.Place = Ints(d, "place", x.Place);
            x.Ring = ProgressionJson.Int(d, "ring", x.Ring);
            x.GoldRing = ProgressionJson.Int(d, "goldRing", x.GoldRing);
            x.RivalHit = ProgressionJson.Int(d, "rivalHit", x.RivalHit);
            x.SourNote = ProgressionJson.Int(d, "sourNote", x.SourNote);
            x.RaceHitCap = ProgressionJson.Int(d, "raceHitCap", x.RaceHitCap);
            x.CleanLap = ProgressionJson.Int(d, "cleanLap", x.CleanLap);
            x.PersonalBest = ProgressionJson.Int(d, "personalBest", x.PersonalBest);
            x.FirstFinish = ProgressionJson.Int(d, "firstFinish", x.FirstFinish);
            x.Medal = Ints(d, "medal", x.Medal);
            x.Soundcheck = ProgressionJson.Int(d, "soundcheck", x.Soundcheck);
            x.Crowd = ProgressionJson.Num(d, "crowd", x.Crowd);
            x.Warp = ProgressionJson.Int(d, "warp", x.Warp);
            x.WarpCap = ProgressionJson.Int(d, "warpCap", x.WarpCap);
            x.WaveMax = ProgressionJson.Int(d, "waveMax", x.WaveMax);
            x.Volume = ProgressionJson.Int(d, "volume", x.Volume);
            x.Tonight = ProgressionJson.Int(d, "tonight", x.Tonight); x.TapeSong = ProgressionJson.Int(d, "tapeSong", x.TapeSong); x.TapeWin = ProgressionJson.Int(d, "tapeWin", x.TapeWin);
            x.GigStar = ProgressionJson.Int(d, "gigStar", x.GigStar);
            x.PitFloor = ProgressionJson.Int(d, "pitFloor", x.PitFloor); x.PitFoe = ProgressionJson.Int(d, "pitFoe", x.PitFoe); x.PitNew = ProgressionJson.Int(d, "pitNew", x.PitNew); x.PitPick = ProgressionJson.Int(d, "pitPick", x.PitPick); x.PitStar = ProgressionJson.Int(d, "pitStar", x.PitStar);
            x.RaceStar = ProgressionJson.Int(d, "raceStar", x.RaceStar);
            x.SkinInstead = ProgressionJson.Int(d, "skinInstead", x.SkinInstead);
            var diff = ProgressionJson.Obj(d, "difficulty");
            if (diff != null) foreach (var kv in diff) if (kv.Value is double) x.Difficulty[kv.Key] = (double)kv.Value;
        }

        static int[] Ints(Dictionary<string, object> d, string key, int[] fallback)
        {
            var n = ProgressionJson.Nums(d, key, null); if (n == null) return fallback;
            var r = new int[n.Length]; for (int i = 0; i < n.Length; i++) r[i] = (int)Math.Round(n[i]); return r;
        }

        /// <summary>Structural checks that need no game registry (the editor check adds the registry ones).</summary>
        public List<string> Check()
        {
            var problems = new List<string>(Errors);
            for (int level = 2; level <= LevelCap; level++)
            {
                bool any = false; foreach (var u in At(level)) { any = true; break; }
                if (!any) problems.Add("level " + level + " gives nothing");
            }
            if (PicksBy(LevelCap) != Cards.Count) problems.Add(PicksBy(LevelCap) + " picks for " + Cards.Count + " cards");
            foreach (var u in Unlocks) if (u.Level > LevelCap) problems.Add(u.Id + " level " + u.Level + " is past the cap " + LevelCap);
            return problems;
        }
    }
}
