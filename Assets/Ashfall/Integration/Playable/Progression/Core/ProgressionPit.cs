using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>Where a floor of THE PIT goes on: written at every checkpoint, gone when the floor is beaten.</summary>
    public sealed class PitMemo
    {
        /// <summary>The room's name ("the roost") and the things carried, by their names in the game ("axe", "gun:mp5").</summary>
        public string Room = ""; public readonly List<string> Bag = new List<string>();
        /// <summary>Level: the one it goes on with. Lowest: the easiest one used on the way, which is what the floor counts as in the end.</summary>
        public int Beat, Beats, Level = 1, Lowest = 1, Falls; public double Seconds;
        /// <summary>Played from the first room on (a friend who came in half way has no time to be proud of).</summary>
        public bool Whole = true;
    }

    /// <summary>THE PIT inside the profile: floors, stars, picks, foes and the way back in. Unity-free like the rest of Core; an older
    /// save simply has none of it.</summary>
    public sealed partial class ProgressionProfile
    {
        public const int PitStarBeaten = 1, PitStarFalls = 2, PitStarPar = 4, PitFallsAllowed = 5, PitPicksPerFloor = 3;

        Dictionary<string, object> PitFloor(string floor, bool make) { return CareerObj("pit", floor, make); }
        static void Plus(Dictionary<string, object> d, string key, double by) { d[key] = ProgressionJson.Num(d, key, 0) + by; }

        // ---------- floors ----------
        public int PitBeaten(string floor, int level) { return ProgressionJson.Int(PitFloor(floor, false), "beat_" + level, 0); }
        public bool PitBeaten(string floor) { for (int l = 0; l < 4; l++) if (PitBeaten(floor, l) > 0) return true; return false; }
        /// <summary>The hardest level it was beaten on, -1 for none.</summary>
        public int PitHardest(string floor) { for (int l = 3; l >= 0; l--) if (PitBeaten(floor, l) > 0) return l; return -1; }
        /// <summary>Best time in seconds on this level, 0 for none.</summary>
        public double PitBest(string floor, int level) { return ProgressionJson.Num(PitFloor(floor, false), "best_" + level, 0); }
        /// <summary>The fewest falls it was beaten with, -1 for none.</summary>
        public int PitFalls(string floor) { return ProgressionJson.Int(PitFloor(floor, false), "falls", -1); }
        public int PitStarBits(string floor) { return ProgressionJson.Int(PitFloor(floor, false), "stars", 0); }
        public int PitStars(string floor) { return Bits(PitStarBits(floor)); }
        public int AllPitStars { get { return AllStars("pit"); } }

        /// <summary>Books a beaten floor. level: the easiest one used on the way. whole false: no time, no falls, only that it was beaten.
        /// Returns the star bits that are new; best says whether the time is one.</summary>
        public int BookPit(string floor, int level, double seconds, int falls, double parSeconds, bool whole, out bool best)
        {
            best = false; if (string.IsNullOrEmpty(floor)) return 0; level = Math.Max(0, Math.Min(3, level)); var f = PitFloor(floor, true); Plus(f, "beat_" + level, 1);
            int won = PitStarBeaten;
            if (whole && seconds > 0)
            {
                double had = PitBest(floor, level); best = had <= 0 || seconds < had; if (best) f["best_" + level] = Math.Round(seconds, 1);
                int few = PitFalls(floor); if (few < 0 || falls < few) f["falls"] = (double)falls;
                if (falls <= PitFallsAllowed) won |= PitStarFalls; if (level >= 1 && parSeconds > 0 && seconds <= parSeconds) won |= PitStarPar;
            }
            int stars = ProgressionJson.Int(f, "stars", 0); f["stars"] = (double)(stars | won); f.Remove("point"); return won & ~stars;
        }

        // ---------- golden picks: by the room they stand in ----------
        public List<string> PitPicks(string floor) { var r = new List<string>(); var a = ProgressionJson.Arr(PitFloor(floor, false), "picks"); if (a != null) foreach (var v in a) if (v is string && !r.Contains((string)v)) r.Add((string)v); return r; }
        /// <summary>Golden picks found on all floors together.</summary>
        public int AllPitPicks { get { int n = 0; var d = ProgressionJson.Obj(ProgressionJson.Obj(root, "career"), "pit"); if (d != null) foreach (var floor in new List<string>(d.Keys)) n += PitPickCount(floor); return n; } }
        public int PitPickCount(string floor) { return Math.Min(PitPicksPerFloor, PitPicks(floor).Count); }
        /// <summary>True when it is a new one.</summary>
        public bool FindPitPick(string floor, string room) { if (string.IsNullOrEmpty(floor) || string.IsNullOrEmpty(room) || PitPicks(floor).Contains(room)) return false; ProgressionJson.EnsureList(PitFloor(floor, true), "picks").Add(room); return true; }

        // ---------- the way back in ----------
        /// <summary>The floor the poster on the wall shows; null before the first trip.</summary>
        public string PitLast { get { return Note("pit_floor"); } set { SetNote("pit_floor", value); } }
        /// <summary>The level that was chosen last, MEDIUM at first.</summary>
        public int PitLevel { get { int l; return int.TryParse(Note("pit_level"), out l) && l >= 0 && l <= 3 ? l : 1; } set { SetNote("pit_level", Math.Max(0, Math.Min(3, value)).ToString(System.Globalization.CultureInfo.InvariantCulture)); } }
        public PitMemo PitContinue(string floor)
        {
            var d = ProgressionJson.Obj(PitFloor(floor, false), "point"); if (d == null || ProgressionJson.Int(d, "beat", 0) <= 0) return null;
            var p = new PitMemo { Beat = ProgressionJson.Int(d, "beat", 0), Beats = ProgressionJson.Int(d, "beats", 0), Level = Math.Max(0, Math.Min(3, ProgressionJson.Int(d, "level", 1))), Falls = ProgressionJson.Int(d, "falls", 0), Seconds = ProgressionJson.Num(d, "seconds", 0), Room = ProgressionJson.Str(d, "room") ?? "", Whole = ProgressionJson.Bool(d, "whole", true) };
            p.Lowest = Math.Max(0, Math.Min(p.Level, ProgressionJson.Int(d, "lowest", p.Level))); var bag = ProgressionJson.Arr(d, "bag"); if (bag != null) foreach (var v in bag) if (v is string) p.Bag.Add((string)v); return p;
        }
        public void KeepPit(string floor, PitMemo p)
        {
            if (string.IsNullOrEmpty(floor)) return; var f = PitFloor(floor, true); if (p == null || p.Beat <= 0) { f.Remove("point"); return; }
            var d = ProgressionJson.Ensure(f, "point"); d["beat"] = (double)p.Beat; d["beats"] = (double)p.Beats; d["level"] = (double)p.Level; d["lowest"] = (double)Math.Min(p.Lowest, p.Level); d["falls"] = (double)p.Falls; d["seconds"] = Math.Round(p.Seconds, 1); d["room"] = p.Room ?? ""; d["whole"] = p.Whole; var bag = new List<object>(); foreach (var w in p.Bag) bag.Add(w); d["bag"] = bag;
        }

        // ---------- WANTED ----------
        public int PitFoeCount(string kind) { return ProgressionJson.Int(CareerObj("pit_foes", kind, false), "n", 0); }
        /// <summary>True when this kind was beaten for the first time.</summary>
        public bool BookPitFoe(string kind, int count) { if (string.IsNullOrEmpty(kind) || count <= 0) return false; bool first = PitFoeCount(kind) == 0; Plus(CareerObj("pit_foes", kind, true), "n", count); return first; }

        // ---------- earned but not paid yet: written with every checkpoint, so an empty battery costs nothing ----------
        public double PitOwed(string what) { return ProgressionJson.Num(ProgressionJson.Obj(ProgressionJson.Obj(root, "career"), "pit_owed"), what, 0); }
        public void OwePit(string what, double amount) { if (amount > 0) Plus(ProgressionJson.Ensure(ProgressionJson.Ensure(root, "career"), "pit_owed"), what, amount); }
        public void PaidPit() { var c = ProgressionJson.Obj(root, "career"); if (c != null) c.Remove("pit_owed"); }
    }

    public sealed partial class ProgressionService
    {
        /// <summary>THE PIT pays for the floor (the first time a good deal more), the foes a little, the picks some. Its foes are no kills:
        /// no gun gets better down there and no challenge moves.</summary>
        void AwardPit(ProgressionEvent e, List<ProgressionLine> lines)
        {
            var x = Catalog.Xp; var fight = new List<ProgressionLine>(); if (e.FirstClear) lines.Add(new ProgressionLine("FIRST TIME", x.PitFloor)); Add(fight, e.Foes, "FOE", "FOES", x.PitFoe); long sum = 0; foreach (var l in fight) sum += l.Xp; lines.AddRange(fight);
            Add(lines, e.NewFoes, "NEW FACE", "NEW FACES", x.PitNew); Add(lines, e.PitPicks, "GOLDEN PICK", "GOLDEN PICKS", x.PitPick); double mult; if (string.IsNullOrEmpty(e.Difficulty) || !x.Difficulty.TryGetValue(e.Difficulty, out mult) || Math.Abs(mult - 1) < 1e-6) return;
            if (e.Finished) sum += x.Finish; long delta = (long)Math.Round(sum * (mult - 1)); if (delta != 0) lines.Add(new ProgressionLine(e.Difficulty.ToUpperInvariant() + " x" + mult.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture), delta));
        }
    }
}
