using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// The solo career inside the profile (0.3.0 spec sections 4.5, 5.4, 6.3, 6.4): race stars and times, gig stars, the
    /// score against each member of the band, ALL-NIGHTER bests and today's TONIGHT score. Unity-free like the rest of Core.
    /// </summary>
    public sealed partial class ProgressionProfile
    {
        public const int StarPodium = 1, StarWin = 2, StarGold = 4;

        Dictionary<string, object> CareerObj(string part, string id, bool make)
        {
            if (make) return ProgressionJson.Ensure(ProgressionJson.Ensure(ProgressionJson.Ensure(root, "career"), part), id);
            return ProgressionJson.Obj(ProgressionJson.Obj(ProgressionJson.Obj(root, "career"), part), id);
        }
        static int Bits(int v) { int n = 0; while (v != 0) { n += v & 1; v >>= 1; } return n; }

        // ---------- races ----------
        public bool RaceFinished(string track) { return ProgressionJson.Int(CareerObj("tracks", track, false), "place", 0) > 0; }
        public int RacePlace(string track) { return ProgressionJson.Int(CareerObj("tracks", track, false), "place", 0); }
        public double RaceSeconds(string track) { return ProgressionJson.Num(CareerObj("tracks", track, false), "race", 0); }
        public double RaceLap(string track) { return ProgressionJson.Num(CareerObj("tracks", track, false), "lap", 0); }
        public double TrialLap(string track) { return ProgressionJson.Num(CareerObj("tracks", track, false), "trial", 0); }
        public int RaceStarBits(string track) { return ProgressionJson.Int(CareerObj("tracks", track, false), "stars", 0); }
        public int RaceStars(string track) { return Bits(RaceStarBits(track)); }
        public int Races(string track) { return ProgressionJson.Int(CareerObj("tracks", track, false), "runs", 0); }

        /// <summary>Books a finished race. Returns the star bits that are new. goldSeconds 0 means no gold time for this track.
        /// solo false (a race with friends): the finish and the times count, stars do not.</summary>
        public int BookRace(string track, int place, double seconds, double bestLap, double goldSeconds, bool solo = true)
        {
            if (string.IsNullOrEmpty(track) || place < 1 || !(seconds > 0)) return 0;
            var t = CareerObj("tracks", track, true);
            int had = ProgressionJson.Int(t, "place", 0); double race = ProgressionJson.Num(t, "race", 0), lap = ProgressionJson.Num(t, "lap", 0);
            if (had == 0 || place < had) t["place"] = (double)place;
            if (race <= 0 || seconds < race) t["race"] = Math.Round(seconds, 3);
            if (bestLap > 0 && (lap <= 0 || bestLap < lap)) t["lap"] = Math.Round(bestLap, 3);
            t["runs"] = (double)(ProgressionJson.Int(t, "runs", 0) + 1);
            int stars = ProgressionJson.Int(t, "stars", 0), won = (place <= 3 ? StarPodium : 0) | (place == 1 ? StarWin : 0) | (goldSeconds > 0 && seconds <= goldSeconds ? StarGold : 0);
            if (!solo) won = 0;
            t["stars"] = (double)(stars | won);
            return won & ~stars;
        }

        /// <summary>Books a time trial lap. True when it is a new best.</summary>
        public bool BookTrial(string track, double seconds)
        {
            if (string.IsNullOrEmpty(track) || !(seconds > 0)) return false;
            var t = CareerObj("tracks", track, true); double had = ProgressionJson.Num(t, "trial", 0);
            if (had > 0 && seconds >= had) return false;
            t["trial"] = Math.Round(seconds, 3); return true;
        }

        /// <summary>The trial medals you hold as bits (1 bronze, 2 silver, 4 gold, 8 platinum), or -1 when no lap was booked since 0.3.1.</summary>
        public int TrialMedals(string track) { return ProgressionJson.Int(CareerObj("tracks", track, false), "medals", -1); }
        /// <summary>A medal, once won, stays: later versions may ask for faster laps.</summary>
        public void KeepMedals(string track, int bits) { if (!string.IsNullOrEmpty(track) && bits >= 0) { var t = CareerObj("tracks", track, true); t["medals"] = (double)(Math.Max(0, ProgressionJson.Int(t, "medals", 0)) | bits); } }

        public int CupPlace(string record) { return ProgressionJson.Int(CareerObj("cups", record, false), "place", 0); }
        public void BookCup(string record, int place)
        {
            var c = CareerObj("cups", record, true); int had = ProgressionJson.Int(c, "place", 0);
            if (had == 0 || place < had) c["place"] = (double)place;
        }

        // ---------- gigs ----------
        public int GigStarBits(string gig) { return ProgressionJson.Int(CareerObj("gigs", gig, false), "stars", 0); }
        public int GigStars(string gig) { return Bits(GigStarBits(gig)); }
        public bool GigDone(string gig) { return ProgressionJson.Int(CareerObj("gigs", gig, false), "done", 0) > 0; }
        /// <summary>Books a finished gig with its three star checks as bits. Returns the bits that are new.</summary>
        public int BookGig(string gig, bool won, int bits)
        {
            var g = CareerObj("gigs", gig, true); int had = ProgressionJson.Int(g, "stars", 0);
            g["runs"] = (double)(ProgressionJson.Int(g, "runs", 0) + 1);
            if (!won) return 0;
            g["done"] = 1.0; g["stars"] = (double)(had | bits);
            return bits & ~had;
        }

        // ---------- totals and people who were beaten ----------
        int AllStars(string part)
        {
            int n = 0; var d = ProgressionJson.Obj(ProgressionJson.Obj(root, "career"), part); if (d == null) return 0;
            foreach (var row in d.Values) n += Bits(ProgressionJson.Int(row as Dictionary<string, object>, "stars", 0));
            return n;
        }
        public int AllRaceStars { get { return AllStars("tracks"); } }
        public int AllGigStars { get { return AllStars("gigs"); } }
        /// <summary>A headliner (conductor, feedback, encore) or boss (riot, splitlip, vandal, headliner) that lost to you once.</summary>
        public bool Beaten(string who) { return ProgressionJson.Int(CareerObj("beaten", who, false), "times", 0) > 0; }
        public void Beat(string who) { var b = CareerObj("beaten", who, true); b["times"] = (double)(ProgressionJson.Int(b, "times", 0) + 1); }

        // ---------- the band ----------
        public int RivalYou(string name) { return ProgressionJson.Int(CareerObj("band", name, false), "you", 0); }
        public int RivalThem(string name) { return ProgressionJson.Int(CareerObj("band", name, false), "them", 0); }
        public int RivalStreak(string name) { return ProgressionJson.Int(CareerObj("band", name, false), "streak", 0); }
        public bool RivalChallenge(string name) { return ProgressionJson.Int(CareerObj("band", name, false), "flyer", 0) > 0; }
        public bool RivalSticker(string name) { return ProgressionJson.Int(CareerObj("band", name, false), "sticker", 0) > 0; }
        /// <summary>One meeting with a member of the band. The third win in a row puts their challenge flyer up; returns true then.</summary>
        public bool BookRival(string name, bool youWon)
        {
            if (string.IsNullOrEmpty(name)) return false;
            var r = CareerObj("band", name, true);
            string key = youWon ? "you" : "them"; r[key] = (double)(ProgressionJson.Int(r, key, 0) + 1);
            int streak = ProgressionJson.Int(r, "streak", 0); streak = youWon ? Math.Max(0, streak) + 1 : Math.Min(0, streak) - 1; r["streak"] = (double)streak;
            if (streak < 3 || RivalChallenge(name) || RivalSticker(name)) return false;
            r["flyer"] = 1.0; return true;
        }
        /// <summary>The one on one is over: a win keeps their sticker; either way the flyer comes down.</summary>
        public void BookChallenge(string name, bool youWon)
        {
            var r = CareerObj("band", name, true); r["flyer"] = 0.0; r["streak"] = 0.0;
            if (youWon) r["sticker"] = 1.0; else r["lost"] = (double)(ProgressionJson.Int(r, "lost", 0) + 1);
        }

        // ---------- nights ----------
        public int NightWave { get { return ProgressionJson.Int(CareerObj("night", "best", false), "wave", 0); } }
        /// <summary>The highest VOLUME that has been survived; the next one up is open.</summary>
        public int NightVolume { get { return ProgressionJson.Int(CareerObj("night", "best", false), "volume", 0); } }
        /// <summary>Books a night. Returns true the first time this VOLUME is beaten.</summary>
        public bool BookNight(int wave, int volume, bool beaten)
        {
            var n = CareerObj("night", "best", true); int best = ProgressionJson.Int(n, "wave", 0), had = ProgressionJson.Int(n, "volume", 0);
            if (wave > best) n["wave"] = (double)wave;
            if (!beaten || volume <= had) return false;
            n["volume"] = (double)volume; return true;
        }
        public bool DuetFound(string id) { return ProgressionJson.Int(CareerObj("night", "duets", false), id, 0) > 0; }
        public bool FindDuet(string id) { if (DuetFound(id)) return false; CareerObj("night", "duets", true)[id] = 1.0; return true; }

        // ---------- TONIGHT ----------
        public double TonightScore(string day) { var t = CareerObj("tonight", "now", false); return ProgressionJson.Str(t, "day") == day ? ProgressionJson.Num(t, "score", 0) : 0; }
        public bool TonightDone(string day) { return ProgressionJson.Str(CareerObj("tonight", "now", false), "day") == day; }
        /// <summary>Books a TONIGHT score (higher is better). Returns true on the first finish of the day.</summary>
        public bool BookTonight(string day, double score)
        {
            var t = CareerObj("tonight", "now", true); bool first = ProgressionJson.Str(t, "day") != day;
            if (first) { t["day"] = day; t["score"] = 0.0; }
            if (score > ProgressionJson.Num(t, "score", 0)) t["score"] = Math.Round(score, 3);
            return first;
        }

        // ---------- small strings (pinned card, dealt cards, the reigning champion) ----------
        public string Note(string key) { return ProgressionJson.Str(ProgressionJson.Obj(root, "notes"), key); }
        public void SetNote(string key, string value) { var n = ProgressionJson.Ensure(root, "notes"); if (value == null) n.Remove(key); else n[key] = value; }
    }
}
