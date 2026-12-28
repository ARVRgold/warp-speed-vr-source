#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Pit;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>Editor only: profiles and trips for the pictures of THE PIT's pages (Editor/Playable/V040PitMenuCapture.cs).</summary>
    public sealed partial class R23VrUI
    {
        /// <summary>0: nothing yet. 1: half way (level 1 beaten, stuck in level 2, level 0 never seen: a player from before 0.5.1). 2: everything there is. 3: up to level 8, which is still to beat.</summary>
        public static void PitFixtureProfile(int stage)
        {
            var p = ProgressionRuntime.Service.Profile; if (stage == 0) return; bool best; var rng = new System.Random(4);
            for (int f = stage == 1 ? 1 : 0; f < (stage == 1 ? 3 : stage == 3 ? 8 : PitFloors.All.Length); f++)
            {
                var info = PitCareer.Floor(f); var cards = PitCard.On(f); int meet = stage >= 2 ? cards.Length : f == 1 ? 13 : 5; for (int i = 0; i < meet; i++) p.BookPitFoe(cards[i].Id, stage >= 2 ? 1 + rng.Next(i == 0 ? 1400 : 90) : 1 + rng.Next(24));
                for (int i = 0; i < (stage >= 2 ? 3 : 3 - f); i++) p.FindPitPick(info.Slug, "room" + i);
                if (stage >= 2) { p.BookPit(info.Slug, 1, 760 + f * 45, 4, info.Par * 60, true, out best); p.BookPit(info.Slug, f == 0 ? 3 : 2, 806 + f * 61, 2, info.Par * 60, true, out best); } else if (f == 1) p.BookPit(info.Slug, 1, 971, 4, info.Par * 60, true, out best);
            }
            if (stage == 1) { p.PitLast = PitFloors.All[2]; p.PitLevel = 1; p.KeepPit(PitFloors.All[2], PitFixtureMemo(2, 4, 2, 1)); } else { p.PitLast = PitFloors.All[stage == 3 ? 8 : 3]; p.PitLevel = stage == 3 ? 1 : 3; } ProgressionRuntime.Save();
        }
        /// <summary>For the test of the last stop: that floor is beaten now.</summary>
        public static void PitFixtureBeat(int floor) { bool best; var info = PitCareer.Floor(floor); ProgressionRuntime.Service.Profile.BookPit(info.Slug, 1, 1040, 1, info.Par * 60, true, out best); }
        static PitMemo PitFixtureMemo(int floor, int beat, int level, int lowest) { var info = PitCareer.Floor(floor); return new PitMemo { Beat = beat, Beats = info.Rooms.Length, Level = level, Lowest = lowest, Falls = 3, Seconds = 402, Room = info.RoomAt(beat), Whole = true }; }

        /// <summary>0: level 1 beaten for the first time. 1: went home in the middle. 2: all of them in one night. 3: left at the first door. 4: level 0 beaten for the first time.</summary>
        public static void PitFixtureReport(int kind)
        {
            var p = ProgressionRuntime.Service.Profile; var r = new PitReport(); var e = new ProgressionEvent { Kind = ProgressionEvent.Pit, Mode = "pit", Difficulty = "medium", Seconds = 900, ActiveSeconds = 860 };
            if (kind == 0) { r.Floors.Add(new PitReportFloor { Floor = PitCareer.Floor(1), Beaten = true, Best = true, Level = 1, Falls = 4, Stars = 3, NewStars = 3, Picks = 2, Seconds = 971 }); PitFixtureFoes(r, 1, 13, 9, true); e.Finished = e.FirstClear = true; e.NewStars = 2; e.PitPicks = 2; }
            if (kind == 1) { r.Floors.Add(new PitReportFloor { Floor = PitCareer.Floor(2), Level = 2, Falls = 3, Seconds = 402, Room = PitCareer.Floor(2).RoomAt(4) }); PitFixtureFoes(r, 2, 5, 2, true); e.Difficulty = "hard"; e.ActiveSeconds = 390; }
            if (kind == 2) { for (int f = 0; f < PitFloors.All.Length; f++) { r.Floors.Add(new PitReportFloor { Floor = PitCareer.Floor(f), Beaten = true, Best = f == 1, Level = 3, Falls = f * 2, Stars = 7, NewStars = f == 3 ? 4 : 0, Picks = 0, Seconds = 806 + 61 * f }); PitFixtureFoes(r, f, 17, 0, false); } e.Finished = true; e.Difficulty = "nightmare"; e.NewStars = 1; }
            if (kind == 4) { bool best; p.BookPit(PitFloors.Learn, 1, 1133, 1, PitCareer.Floor(0).Par * 60, true, out best); p.PitLast = PitFloors.First; r.Floors.Add(new PitReportFloor { Floor = PitCareer.Floor(0), Beaten = true, Best = true, Level = 1, Falls = 1, Stars = 7, NewStars = 7, Picks = 0, Seconds = 1133 }); PitFixtureFoes(r, 0, 6, 6, true); e.Finished = e.FirstClear = true; e.NewStars = 3; }
            if (kind == 3) { r.Floors.Add(new PitReportFloor { Floor = PitCareer.Floor(1), Level = 0, Falls = 1, Seconds = 48, Room = "THE LANDING" }); e.ActiveSeconds = 48; e.Difficulty = "easy"; }
            e.Foes = r.FoeCount; e.NewFoes = r.NewFoes.Count; r.Add(ProgressionRuntime.Award(e)); PitCareer.Pretend(r);
        }
        static void PitFixtureFoes(PitReport r, int floor, int kinds, int news, bool few) { var cards = PitCard.On(floor); for (int i = 0; i < kinds && i < cards.Length; i++) { r.Foes[cards[i].Id] = few ? 2 + i % 4 : 5 + i % 7; if (i < news) r.NewFoes.Add(cards[i].Id); } }

        /// <summary>The pause page as if a trip were on; -1 ends the pretending. ask: HOME was pressed.</summary>
        public void PitFixturePause(int floor, int beat, bool ask = false)
        {
            if (floor < 0) { PretendPitPause = null; pitHomeAsk = false; return; } var info = PitCareer.Floor(floor); PretendPitPause = new PitPause { Index = floor, Floor = "LEVEL " + floor + " · " + info.Title, Room = info.RoomAt(beat), Saved = beat > 0 ? info.RoomAt(beat) : "", Level = 2, Chosen = 2, Lowest = 1, Choose = l => { }, Falls = 3, Picks = info.HasPicks ? 1 : -1, Seconds = 402 };
            SetPage(R23UiPage.Pause); pitHomeAsk = ask; Build();
        }

        /// <summary>For the test in the real game (Speed/Pit/PitMenuSmoke.cs): what the poster's tab does, and HOME on the pause page, first the question, then yes.</summary>
        /// <summary>A checkpoint on any floor, to see its page with CONTINUE.</summary>
        public static void PitFixturePoint(int floor, int beat) { ProgressionRuntime.Service.Profile.KeepPit(PitFloors.All[floor], PitFixtureMemo(floor, beat, 3, 1)); }
        /// <summary>For captures: somebody who has been there a few times, and the sheet after an evening (0: a record, 1: sold out with friends, 2: a short one).</summary>
        public static void PartyFixture(int kind)
        {
            var p = ProgressionRuntime.Service.Profile; p.BookParty(1, false, 9, 88); p.BookParty(1, true, 14, 260); p.BookParty(2, false, 6, 51); p.PartyBand = 2; if (kind < 0) return; int[] wave = { 11, 17, 2 }, kills = { 131, 402, 9 }, level = { 1, 2, 0 }; var r = new PitReport { Friends = kind == 1 ? 3 : 0 }; var band = Speed.Pit.Floors.AfterParty.LineUps[kind * 2]; for (int i = 0; i < band.Band.Length; i++) r.Foes[band.Band[i]] = kind == 2 ? i < 3 ? 3 : 0 : 5 + (i * 7 + kind) % 19; if (kind == 2) foreach (string k in new List<string>(r.Foes.Keys)) if (r.Foes[k] == 0) r.Foes.Remove(k); if (kind == 0) { r.Foes[band.Star] = 2; r.NewFoes.Add(band.Star); }
            foreach (var kv in r.Foes) p.BookPitFoe(kv.Key, kv.Value); var night = new PitNight { Wave = wave[kind], Kills = kills[kind], Level = level[kind], Band = kind * 2, Had = p.PartyWave(level[kind], kind == 1), Sold = kind == 1, Together = kind == 1, Seconds = kind == 2 ? 75 : 640 + 300 * kind }; night.Record = p.BookParty(night.Level, night.Together, night.Wave, night.Kills);
            r.Add(ProgressionRuntime.Award(new ProgressionEvent { Kind = ProgressionEvent.Pit, Mode = "pit", Place = "pit:" + Speed.Pit.Floors.AfterParty.Name, Finished = kind != 2, Seconds = night.Seconds, ActiveSeconds = night.Seconds, Difficulty = pitLevels[night.Level].ToLowerInvariant(), Foes = r.FoeCount, NewFoes = r.NewFoes.Count, OtherHumans = r.Friends, EndedLocal = System.DateTime.Now })); PitCareer.PretendNight(night, r);
        }
        /// <summary>The pause page in the middle of an evening.</summary>
        public void PartyFixturePause(bool ask) { PretendPitPause = new PitPause { Index = PitCareer.PartyRow, Floor = PartyTitle, Party = "WAVE 7 · 61 BEATEN", Level = 1, Chosen = 1, Lowest = 1, Choose = l => { }, Seconds = 402 }; SetPage(R23UiPage.Pause); pitHomeAsk = ask; Build(); }
        internal void PartyFixtureGo(int level) { GoDown(PitCareer.PartyRow, level, true); }
        /// <summary>What GO IN would start: "after-party", which line-up, level.</summary>
        public static string PartyFixtureTrip(int level) { var t = PitCareer.PartyTrip(level); return t.Slug + " " + t.Beat + " " + t.Level; }
        /// <summary>The home wall as after leaving a room by its button.</summary>
        public void PitFixtureWall() { friendsOpen = false; WallHome(); }
        internal void PitFixtureDown() { int now = PitCareer.Current; var point = PitCareer.Point(now); GoDown(now, point != null ? point.Level : ProgressionRuntime.Service.Profile.PitLevel, false); }
        internal void PitFixtureHome(bool sure) { if (sure) SendHome(); else { pitHomeAsk = true; Build(); } }
        internal string PitFixtureView { get { return Page + " " + wallView; } }

        /// <summary>What the tab on the wall would start: floor, beat, level.</summary>
        public static string PitFixtureTrip(bool fromTheTop) { int now = PitCareer.Current; var point = PitCareer.Point(now); var t = PitCareer.Trip(now, point != null ? point.Level : ProgressionRuntime.Service.Profile.PitLevel, fromTheTop); return t.Slug + " " + t.Beat + " " + t.Level; }
        public const int PitFixtureParty = PitCareer.PartyRow;
        public static int PitFixtureFloors { get { return PitFloors.All.Length; } }
        public static int PitFixtureCards { get { return PitCard.Count; } }
        /// <summary>The wall points to level 0.</summary>
        public static bool PitFixtureNewcomer { get { return PitCareer.Newcomer; } }
        /// <summary>Which levels are open: "0123".</summary>
        public static string PitFixtureOpen { get { string s = ""; for (int i = 0; i < PitFloors.All.Length; i++) if (PitCareer.IsOpen(i)) s += i; return s; } }
        public static string PitFixtureSlug(int level) { return PitFloors.All[level]; }
        public static bool PitFixtureWaiting { get { return PitCareer.Waiting; } }
        /// <summary>Cards without a picture, or with words that do not belong: must be empty.</summary>
        public static string PitFixtureGaps() { var bad = new List<string>(); for (int f = 0; f < PitFloors.All.Length; f++) { if (PitArt.Floor(f) == null) bad.Add("level " + f); foreach (var c in PitCard.On(f)) { if (PitArt.Find(c.Id) == null) bad.Add(c.Id); foreach (char q in c.Name + c.Line + c.Weak) if (q == '\u2013' || q == '\u2014') bad.Add("dash in " + c.Id); } } return string.Join(" ", bad.ToArray()); }
    }
}
#endif
