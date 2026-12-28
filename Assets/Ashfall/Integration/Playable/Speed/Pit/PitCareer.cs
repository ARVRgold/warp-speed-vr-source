#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>What is known about a floor without standing on it.</summary>
    internal sealed class PitFloorInfo
    {
        internal string Slug, Title, Took, Story; internal string[] Rooms = Array.Empty<string>(); internal float Par = 14f; internal int Index;
        /// <summary>What there is to get, for the poster: level 0 gives, the others give back.</summary>
        internal string Want { get { return Index == 0 ? "LEARN EVERYTHING" : "GET YOUR " + Took; } } internal string Lost { get { return Index == 0 ? "YOUR VERY FIRST SHOW" : "THEY TOOK YOUR " + Took; } } internal string Back { get { return Index == 0 ? "YOU KNOW IT ALL" : "YOU GOT IT ALL BACK"; } }
        /// <summary>Golden picks hide only on the three cellar floors.</summary>
        internal bool HasPicks { get { return PickFloor(Slug); } } internal static bool PickFloor(string slug) { int i = Array.IndexOf(PitFloors.All, slug); return i >= 1 && i < PitFloors.Tour; } // THE AFTERPARTY and the yard are none of the ten: -1
        internal string RoomAt(int beat) { return beat >= 0 && beat < Rooms.Length ? Rooms[beat].ToUpperInvariant() : ""; }
    }

    /// <summary>One floor of the last trip down.</summary>
    internal sealed class PitReportFloor { internal PitFloorInfo Floor; internal bool Beaten, Best; internal int Level, Falls, Stars, NewStars, Picks; internal double Seconds; internal string Room = ""; }

    /// <summary>The last trip down, from the first door to the way home: for the sheet in the menu.</summary>
    internal sealed class PitReport
    {
        internal readonly List<PitReportFloor> Floors = new List<PitReportFloor>(); internal readonly List<string> NewFoes = new List<string>(); internal readonly Dictionary<string, int> Foes = new Dictionary<string, int>(StringComparer.Ordinal); internal ProgressionAward Award; internal int Friends;
        internal int FoeCount { get { int n = 0; foreach (var v in Foes.Values) n += v; return n; } }
        internal PitReportFloor Last { get { return Floors.Count == 0 ? null : Floors[Floors.Count - 1]; } }
        /// <summary>Every stretch was paid on its own; the sheet shows one bill.</summary>
        internal void Add(ProgressionAward a)
        {
            if (a == null) return; if (Award == null) Award = new ProgressionAward { XpBefore = a.XpBefore, LevelBefore = a.LevelBefore }; Award.Total += a.Total; Award.XpAfter = a.XpAfter; Award.LevelAfter = a.LevelAfter; Award.Next = a.Next; Award.PicksOwed = a.PicksOwed; Award.FirstOfDay |= a.FirstOfDay; Award.Opened.AddRange(a.Opened); Award.Patches.AddRange(a.Patches);
            foreach (var line in a.Lines) { int n; string rest = Rest(line.Label, out n); ProgressionLine same = null; foreach (var l in Award.Lines) { int m; if (Rest(l.Label, out m) == rest) { same = l; if (n + m > 0) l.Label = rest.Replace("#", Math.Max(1, n + m).ToString()); l.Xp += line.Xp; break; } } if (same == null) Award.Lines.Add(new ProgressionLine(line.Label, line.Xp)); }
        }
        // "1 FOE" and "2 FOES" are one line; HARD x1.25 is a name.
        static readonly string[] one = { "LEVEL CLEARED", "NEW STAR", "# FOE", "# GOLDEN PICK", "# NEW FACE" }, many = { "# LEVELS CLEARED", "# NEW STARS", "# FOES", "# GOLDEN PICKS", "# NEW FACES" };
        static string Rest(string label, out int n)
        {
            n = 0; if (label.Contains(" x")) return label; var w = label.Split(' '); for (int i = 0; i < w.Length; i++) { int v; if (int.TryParse(w[i], out v)) { n = v; w[i] = "#"; } }
            string rest = string.Join(" ", w); int k = Array.IndexOf(one, rest); if (k < 0) return rest; n = Math.Max(1, n); return many[k];
        }
    }

    /// <summary>THE PIT remembers: listens to a stage from the first door to the lift, writes the profile at every checkpoint, pays, and
    /// knows the way back in. The rules are in Progression/Core/ProgressionPit.cs (tested without Unity).</summary>
    internal static partial class PitCareer
    {
        static ProgressionProfile Profile { get { return ProgressionRuntime.Service.Profile; } }

        // ---------------------------------------------------------------- the floors

        static readonly string[] took = { "FIRST SHOW", "DRUMS", "BASS", "VOICE", "LOW END", "ECHO", "HOOK", "POWER CHORD", "BEAT", "VOLUME" }, stories =
        {
            "Your very first show tonight. Learn everything on the way up.",
            "Everything you lost is here. It missed you.",
            "The buffet is open. The menu is you.",
            "Where songs go to be quiet. Go and be loud.",
            "The lowest note in the world sits at the bottom of the sea. In chains.",
            "Nobody can hear you up there. A star keeps every echo for herself.",
            "One tune woke the whole graveyard. Now everybody wants an encore.",
            "A dragon owns every amplifier in the realm. He has never plugged one in.",
            "The city lost the beat. A very large gorilla found it.",
            "All five parts are home. Plug in. Somebody there likes it quiet.",
        };
        static readonly PitFloorInfo[] floors = new PitFloorInfo[PitFloors.All.Length];
        internal static PitFloorInfo Floor(int i)
        {
            if (floors[i] != null) return floors[i]; var f = new PitFloorInfo { Slug = PitFloors.All[i], Title = PitFloors.Titles[i], Took = took[i], Story = stories[i], Index = i };
            try { var script = PitFloors.Make(f.Slug); if (script != null) { f.Par = script.ParMinutes; f.Rooms = Array.ConvertAll(script.Beats, b => b.Name ?? ""); } } catch (Exception e) { Debug.LogWarning("PIT career, floor " + f.Slug + ": " + e.Message); }
            return floors[i] = f;
        }
        internal static int Index(string slug) { return Array.IndexOf(PitFloors.All, slug); }
        /// <summary>Levels 0 and 1 are always open, the others when the one before is beaten (or this one was ever reached).</summary>
        internal static bool IsOpen(int i) { if (i <= 1 || ProgressionRuntime.Service.UnlockAll) return true; var p = Profile; string slug = PitFloors.All[i]; return p.PitBeaten(PitFloors.All[i - 1]) || p.PitBeaten(slug) || p.PitContinue(slug) != null; }
        /// <summary>The last stop is a surprise: until level 8 is beaten the menu shows a torn poster and a question mark, no name, no faces.</summary>
        internal static bool Secret(int i) { return i >= 9 && i < PitFloors.All.Length && !IsOpen(i); }
        /// <summary>What the menu may say about a floor.</summary>
        internal static PitFloorInfo Seen(int i) { var f = Floor(i); return !Secret(i) ? f : new PitFloorInfo { Slug = f.Slug, Title = "?", Took = "?", Story = "Somebody tore this one off the wall. Nobody says who, and nobody says why.", Index = i, Par = f.Par, Rooms = f.Rooms }; }
        /// <summary>The floor you are on: where the poster's tab leads.</summary>
        internal static int Current { get { int i = Index(Profile.PitLast); return i >= 0 && IsOpen(i) ? i : 0; } }
        /// <summary>What the poster shows after this one is beaten: the next one, or whichever is still open and waiting.</summary>
        static string Onward(string slug) { var p = Profile; string next = PitFloors.Next(slug); if (next != null && !p.PitBeaten(next)) return next; for (int i = 1; i < PitFloors.All.Length; i++) if (IsOpen(i) && !p.PitBeaten(PitFloors.All[i])) return PitFloors.All[i]; return next ?? PitFloors.First; }
        /// <summary>Somebody for whom the home wall points to level 0: nothing played yet, and level 0 neither beaten nor waved away. Decided once, at the first look at the wall: whoever has played before is not taught.</summary>
        internal static bool Newcomer
        {
            get
            {
                if (ProgressionRuntime.Service.UnlockAll || Profile.PitBeaten(PitFloors.Learn)) return false; var p = Profile; string note = p.Note("learn");
                if (note == null) { note = p.Counter("events") == 0 && p.Counter("mixtapes") == 0 && p.PitLast == null ? "new" : "old"; p.SetNote("learn", note); } return note == "new";
            }
        }
        /// <summary>"I know how to play": the wall hangs as for everybody from now on.</summary>
        internal static void LearnLater() { Profile.SetNote("learn", "later"); ProgressionRuntime.Save(); }
        internal static PitMemo Point(int i) { return Profile.PitContinue(PitFloors.All[i]); }
        /// <summary>The trip a tab on the wall starts: on from the checkpoint with what you carried, or from the first room.</summary>
        internal static PitTrip Trip(int i, int level, bool fromTheTop)
        {
            var p = Profile; string slug = PitFloors.All[i]; var point = fromTheTop ? null : p.PitContinue(slug); p.PitLast = slug; p.PitLevel = level; ProgressionRuntime.Save();
            var trip = new PitTrip { Slug = slug, Level = level }; if (point != null) { trip.Beat = point.Beat; if (point.Bag.Count > 0) trip.Bag = new List<string>(point.Bag); } return trip;
        }

        // ---------------------------------------------------------------- a trip

        // Parts of a bigger foe: they pay, but have no card of their own.
        static readonly HashSet<string> parts = new HashSet<string>(StringComparer.Ordinal) { "icecube", "baggagecase", "tentacle", "cb_arm", "cb_arm_a", "cb_arm_b", "cb_arm_c", "cb_arm_d", "redgiant", "whitedwarf", "earring", "knight_a", "knight_b", "knight_c", "knight_d", "offopen", "offlamp" };
        internal static bool IsPart(string kind) { return parts.Contains(kind); }
        // A mine, a lock, a lamp, a balloon: it breaks like a foe, but it is nobody. It does not pay and is no new face.
        static bool IsThing(string kind) { return !IsPart(kind) && UI.PitCard.Find(kind) == null; }
        static readonly string[][] bosses = { new[] { "headliner" }, new[] { "mamahoard" }, new[] { "cordonbleugh" }, new[] { "hush", "bighush" }, new[] { "angler" }, new[] { "supernova" }, new[] { "earworm" }, new[] { "hoardrock" }, new[] { "kingconga" }, new[] { "offswitch" } };

        sealed class Dive
        {
            internal PitStage Stage; internal string Slug; internal int Index, Level, Lowest, FallsBefore, FirstCheck; internal double SecondsBefore, Counted; internal bool Whole = true, Done, Kept, Guest; internal readonly Dictionary<string, int> Booked = new Dictionary<string, int>(StringComparer.Ordinal); internal PitReportFloor Row;
            internal double Seconds { get { return SecondsBefore + Stage.Run.Script.Seconds; } } internal int Falls { get { return FallsBefore + Stage.Run.Falls; } }
        }
        static Dive dive; static float closedAt = -99f; static bool moving; internal static PitReport Report { get; private set; } static bool pending;
        /// <summary>There is a trip to show. Not while the lift is on its way to the next floor.</summary>
        internal static bool Waiting { get { return pending && Report != null && dive == null && !(moving && Time.unscaledTime - closedAt < 3f); } }
        internal static void Shown() { pending = false; }
        /// <summary>For captures: this trip instead of a played one.</summary>
        internal static void Pretend(PitReport report) { Night = null; Report = report; pending = report != null; moving = false; }

        /// <summary>The stage stands and you are in it.</summary>
        internal static void Open(PitStage stage)
        {
            int i = Index(stage.Trip.Slug); dive = null; pending = false; Night = null; if (i < 0) { OpenNight(stage); return; } var p = Profile; var script = stage.Run.Script; var d = new Dive { Stage = stage, Slug = stage.Trip.Slug, Index = i, Level = Mathf.Clamp(stage.Trip.Level, 0, 3), Guest = stage.Link != null && !stage.Link.Host }; d.Lowest = d.Level;
            var point = p.PitContinue(d.Slug); if (stage.Trip.Beat > 0) { if (point != null && point.Beat == stage.Trip.Beat) { d.SecondsBefore = point.Seconds; d.FallsBefore = point.Falls; d.Lowest = Math.Min(point.Lowest, d.Level); d.Whole = point.Whole; d.Kept = true; } else d.Whole = false; }
            d.FirstCheck = stage.Trip.Beat + 1; while (d.FirstCheck < script.Beats.Length && script.Beats[d.FirstCheck].Runs) d.FirstCheck++;
            bool on = Report != null && moving && Report.Last != null && Report.Last.Beaten && PitFloors.Lift(Report.Last.Floor.Slug) == d.Slug && Time.unscaledTime - closedAt < 120f; if (!on) Report = new PitReport(); moving = false; d.Row = new PitReportFloor { Floor = Floor(i), Level = d.Lowest }; Report.Floors.Add(d.Row);
            p.PitLast = d.Slug; if (!d.Guest) p.PitLevel = d.Level; dive = d; script.Checked += a => { if (dive == d) Checkpoint(d, a); }; stage.Won += s => { if (dive == d && !d.Done) Beaten(d); };
            var items = stage.Run.Items; var show = items.Present; items.Present = (item, visible) => { show?.Invoke(item, visible); if (!visible && item.Gone && item.What == "pick" && dive == d) Pick(d); };
        }
        /// <summary>The stage goes: home, or down the lift.</summary>
        internal static void Close(PitStage stage)
        {
            var d = dive; if (d == null || d.Stage != stage) return; dive = null; closedAt = Time.unscaledTime; moving = d.Done && stage.Left && PitFloors.Lift(d.Slug) != null; if (stage.Run == null || stage.Run.Script == null) return; if (d.Index == PartyRow) { CloseNight(d); return; }
            if (!d.Done) { Count(d); var point = Profile.PitContinue(d.Slug); if (d.Kept && point != null && point.Beat == stage.Run.Script.Check) { point.Seconds = d.Seconds; point.Falls = d.Falls; Profile.KeepPit(d.Slug, point); } Row(d); d.Row.Room = Where(d); if (Profile.PitOwed("seconds") > 5 || Profile.PitOwed("foes") > 0 || Profile.PitOwed("picks") > 0) Pay(d, false, 0, false); }
            pending = d.Done || stage.Run.Script.Seconds > 20f || Report.FoeCount > 0 || Report.Floors.Count > 1; if (!pending) ProgressionRuntime.Save();
        }

        static string Where(Dive d) { var run = d.Stage.Run; int room = run.Script.RoomNow; return room >= 0 && run.Floor != null && room < run.Floor.Rooms.Count ? (run.Floor.Rooms[room].Name ?? "").ToUpperInvariant() : ""; }
        static void Row(Dive d) { d.Row.Seconds = d.Seconds; d.Row.Falls = d.Falls; d.Row.Level = d.Lowest; Report.Friends = Math.Max(Report.Friends, Friends(d)); }
        static int Friends(Dive d) { int n = 0; foreach (var b in d.Stage.Run.Bodies) if (b.Here) n++; return Math.Max(0, n - 1); }

        /// <summary>Time and foes since the last look, into the profile and onto the bill.</summary>
        static void Count(Dive d)
        {
            var p = Profile; double now = d.Stage.Run.Script.Seconds; p.OwePit("seconds", now - d.Counted); d.Counted = now;
            foreach (var kv in new Dictionary<string, int>(d.Stage.Run.Tally)) { int had; d.Booked.TryGetValue(kv.Key, out had); int more = kv.Value - had; if (more <= 0 || IsThing(kv.Key)) continue; d.Booked[kv.Key] = kv.Value; Foe(kv.Key, more); }
        }
        static void Foe(string kind, int more) { var p = Profile; int n; Report.Foes.TryGetValue(kind, out n); Report.Foes[kind] = n + more; p.OwePit("foes", more); if (p.BookPitFoe(kind, more) && !IsPart(kind)) { Report.NewFoes.Add(kind); p.OwePit("new", 1); } }

        static void Pick(Dive d)
        {
            var run = d.Stage.Run; int room = run.Script.RoomNow; if (room < 0 || room >= run.Floor.Rooms.Count || !Profile.FindPitPick(d.Slug, run.Floor.Rooms[room].Id)) return; d.Row.Picks++; Profile.OwePit("picks", 1); ProgressionRuntime.Save();
            int have = Profile.PitPickCount(d.Slug); d.Stage.Loop?.UI.HudBand?.Slam("GOLDEN PICK", have + " OF " + ProgressionProfile.PitPicksPerFloor + (have >= ProgressionProfile.PitPicksPerFloor ? ". THAT IS ALL OF THEM" : " ON THIS LEVEL"), ZineTheme.Gold, ZineTheme.Toner, 2.4f);
        }

        static void Checkpoint(Dive d, int beat)
        {
            if (d.Done) return; Count(d); if (beat > 0)
            {
                if (d.Guest && !d.Kept && beat > d.FirstCheck) d.Whole = false; var had = Profile.PitContinue(d.Slug);
                // Your own trip always counts from where it is now; along with a friend you never lose a better place of your own.
                if (!d.Guest || had == null || beat >= had.Beat) { var point = new PitMemo { Beat = beat, Beats = d.Stage.Run.Script.Beats.Length, Level = d.Level, Lowest = d.Lowest, Falls = d.Falls, Seconds = d.Seconds, Room = d.Row.Floor.RoomAt(beat), Whole = d.Whole }; if (d.Stage.You != null) foreach (var c in d.Stage.You.Tools.Bag) point.Bag.Add(c.What); Profile.KeepPit(d.Slug, point); d.Kept = true; }
            }
            ProgressionRuntime.Save();
        }

        static void Beaten(Dive d)
        {
            d.Done = true; Count(d); foreach (string boss in bosses[d.Index]) if (!d.Booked.ContainsKey(boss)) { d.Booked[boss] = 1; Foe(boss, 1); }
            var p = Profile; bool first = !p.PitBeaten(d.Slug), best; double seconds = d.Seconds; int falls = d.Falls, news = p.BookPit(d.Slug, d.Lowest, seconds, falls, d.Row.Floor.Par * 60.0, d.Whole, out best); p.PitLast = Onward(d.Slug); int bits = 0; for (int v = news; v != 0; v >>= 1) bits += v & 1;
            Row(d); d.Row.Beaten = true; d.Row.Best = best; d.Row.Stars = p.PitStarBits(d.Slug); d.Row.NewStars = news; Pay(d, true, bits, first); if (d.Stage.Loop != null && d.Stage.isActiveAndEnabled) d.Stage.StartCoroutine(Cheer(d, p.PitStars(d.Slug)));
        }
        /// <summary>The seven seconds before the lift: three words on the visor.</summary>
        static IEnumerator Cheer(Dive d, int stars)
        {
            var band = d.Stage.Loop.UI.HudBand; var row = d.Row; if (band == null) yield break; yield return new WaitForSecondsRealtime(.2f); band.Slam("LEVEL CLEAR", row.Floor.Title, ZineTheme.Gold, ZineTheme.Toner, 2f); yield return new WaitForSecondsRealtime(2.3f); if (d.Stage == null) yield break;
            band.Slam(Clock(row.Seconds) + (row.Best ? " · BEST" : ""), (row.Falls == 0 ? "NO FALLS" : row.Falls == 1 ? "1 FALL" : row.Falls + " FALLS") + " · " + PitLevel.All[row.Level].Name, ZineTheme.Pink, ZineTheme.Toner, 2f); yield return new WaitForSecondsRealtime(2.3f); if (d.Stage == null) yield break;
            int picks = Profile.PitPickCount(d.Slug); int here = Array.IndexOf(PitFloors.All, d.Slug); band.Slam(stars + " OF 3 STARS", PitFloorInfo.PickFloor(d.Slug) ? picks + " OF " + ProgressionProfile.PitPicksPerFloor + " PICKS" : here < 0 ? "" : "LEVEL " + here + ", " + PitFloors.Titles[here], ZineTheme.Gold, ZineTheme.Toner, 1.9f);
        }
        internal static string Clock(double seconds) { int s = Mathf.Max(0, Mathf.RoundToInt((float)seconds)); return s / 60 + ":" + (s % 60).ToString("00"); }

        /// <summary>For the pause page.</summary>
        internal static UI.R23VrUI.PitPause Pause(PitStage stage)
        {
            var d = dive != null && dive.Stage == stage ? dive : null; var point = d == null ? null : Profile.PitContinue(d.Slug);
            return new UI.R23VrUI.PitPause { Level = Mathf.Clamp(stage.Trip.Level, 0, 3), Chosen = ChosenLevel(stage), Lowest = LowestLevel(stage), Choose = MayChoose(stage) ? l => ChooseLevel(stage, l) : (Action<int>)null, Falls = d != null ? d.Falls : stage.Run.Falls, Seconds = d != null ? d.Seconds : stage.Run.Script.Seconds, Picks = d == null || !PitFloorInfo.PickFloor(d.Slug) ? -1 : Profile.PitPickCount(d.Slug), Saved = point != null ? point.Room : "" };
        }

        static readonly string[] words = { "easy", "medium", "hard", "nightmare" };
        static void Pay(Dive d, bool finished, int newStars, bool first)
        {
            var p = Profile; int friends = Friends(d); var e = new ProgressionEvent { Kind = ProgressionEvent.Pit, Mode = "pit", Place = "pit:" + d.Slug, Finished = finished, Seconds = d.Seconds, ActiveSeconds = p.PitOwed("seconds"), Difficulty = words[d.Lowest], Foes = (int)p.PitOwed("foes"), NewFoes = (int)p.PitOwed("new"), PitPicks = (int)p.PitOwed("picks"), NewStars = newStars, FirstClear = first && finished, Online = d.Stage.Link != null, Host = d.Stage.Link != null && d.Stage.Link.Host, OtherHumans = friends, EndedLocal = DateTime.Now };
            p.PaidPit(); Report.Add(ProgressionRuntime.Award(e));
        }
    }
}
#endif
