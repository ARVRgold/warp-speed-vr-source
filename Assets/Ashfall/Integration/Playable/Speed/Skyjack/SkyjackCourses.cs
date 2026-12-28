#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.Speed
{
    // track.json, one per folder under StreamingAssets/PlayableR23/Tracks/<slug>/ (tools/speed-tracks/FORMAT.md).
    // Lengths are metres in the track's own space (Y up, left handed); s is arc length along the line from the lap line;
    // moving parts are timed in beats of the track's song, so everything hits with the band.
    [Serializable] public sealed class SkyjackSpan { public float from = 0, to = 0, r = 15; }
    [Serializable] public sealed class SkyjackSpot { public float s = 0, lat = 0, vert = 0, radius = 7.2f; }
    [Serializable] public sealed class SkyjackShapeRow
    {
        public string kind = "capsule";                 // capsule (a, b, r) | box (a centre, b half extents) | disc (r, h, hub, gap)
        public float[] a = null, b = null; public float r = 1, h = .5f, hub = 0, gap = 0;
    }
    [Serializable] public sealed class SkyjackPartRow
    {
        public int[] chunks = null;                     // geometry chunks that move with this part, built around its pivot
        public float[] pivot = null, axis = null, slide = null, rot = null; // rot: quaternion x y z w
        // swing | strike | turn | shoot | hammer | pump (as SOUNDHOLE), spin (a1 degrees a beat, never stops),
        // path (d1 metres a beat along path[], looped), hold (still)
        public string move = "hold";
        public float phase = 0, period = 4, a0 = 0, a1 = 0, d0 = 0, d1 = 0;
        public float[] window = null;                   // [from, to] beats of the cycle in which the part exists at all
        public float[] path = null;                     // flattened xyz points, for move = path
        public SkyjackShapeRow[] shapes = null;         // what it hits you with; none = scenery
    }
    [Serializable] public sealed class SkyjackHazardRow
    {
        public string name = "OBSTACLE", sound = "";    // sound: SpeedAudio name (hz_*) on a hit
        public string cue = ""; public float cueBeat = 0; // sound played at the site once a cycle, at this beat
        public float s = 0, reach = 3; public SkyjackPartRow[] parts = null;
    }
    [Serializable] public sealed class SkyjackFieldRow  // a wind, a magnet, falling water: pushes flyers while it is on
    {
        public string name = "GUST", sound = ""; public float[] at = null, push = null; // push: m/s2 (constant), or
        public float pull = 0, radius = 20, phase = 0, period = 4, on = 4; // pull: m/s2 toward `at`
        public int[] chunks = null;                     // shown only while it blows
    }
    // A soft wall: over from..to flyers stay inside a tube of radius r, or inside x0..x1 (right) and y0..y1 (up) around the line.
    [Serializable] public sealed class SkyjackWallRow { public float from = 0, to = 0, r = 0, x0 = -999, x1 = 999, y0 = -999, y1 = 999; }
    [Serializable] public sealed class SkyjackMoment { public float s = 0; public string sound = "", text = ""; public float volume = .8f; public float[] at = null; }
    [Serializable] public sealed class SkyjackMedals { public float bronze = 0, silver = 0, gold = 0; } // lap seconds
    [Serializable] public sealed class SkyjackTrackData
    {
        public int version = 0; public string slug = "", title = "", tagline = "", song = "";
        public float bpm = 140, gateSpacing = 100, par = 38, farClip = 1000, floorY = -200, raceGold = 0;
        public float[] line = null, gates = null;       // control points xyz...; optional ring positions (s)
        public SkyjackSpan[] radius = null; public SkyjackSpot[] golds = null, pedals = null;
        public SkyjackHazardRow[] hazards = null; public SkyjackPartRow[] movers = null; public SkyjackFieldRow[] fields = null;
        public SkyjackMoment[] moments = null; public SkyjackMedals medals = null;
        public SkyjackWallRow[] walls = null; public float groundY = -9999; // scenery has no colliders: these keep flyers out of it
        public SkyjackSpan[] warps = null;              // straights worth a WARP (rivals spend theirs here)
        public int[] gateChunks = null, goldChunks = null; // art for a ring of radius 15 / 7.2 around the origin, facing +Z
        public string gateColour = "16f8ff", gateDark = "142c44", goldColour = "ffc229";
        public float[] mist = null, skyColour = null, sun = null; // for the racers' shader: haze, upper sky, direction to the sun
        public float mistNear = 26, mistFar = 510;

        internal float RadiusAt(float s)
        {
            if (radius != null) foreach (var row in radius) if (row != null && (row.from <= row.to ? s >= row.from && s <= row.to : s >= row.from || s <= row.to)) return row.r;
            return 15;
        }
        internal static int Colour(string hex, int fallback) { try { return Convert.ToInt32(hex, 16); } catch (Exception) { return fallback; } }
    }

    // One race a player can pick.
    public sealed class SkyjackCourse
    {
        public string Id, Title, Folder, Song, Tagline; public float Bpm; public bool Reversed; public int Record, Index;
        public float Bronze, Silver, Gold, RaceGold; // lap seconds; race seconds
        /// <summary>The long chase after gold (0.3.1): a lap most of it at full HEAT, with a WARP on every straight.</summary>
        public float Platinum { get { return Gold > 0 ? Mathf.Round(Gold * .8f * 10f) * .1f : 0; } }
        /// <summary>What 0.3.0 asked for: medals flown there stay (SkyjackRun.HeldMedals).</summary>
        internal float FirstBronze, FirstSilver, FirstGold;
        internal SkyjackTrackData Data; internal object Line; internal string Failure;
        public string Place => "track:" + Id;
        public bool Installed => Folder == null || Data != null;
    }

    public static class SkyjackCourses
    {
        internal static readonly SkyjackCourse Soundhole = new SkyjackCourse
        { Id = "soundhole", Title = "SOUNDHOLE", Song = null, Bpm = 128, Record = 1, Tagline = "giant instruments at sunset", Bronze = 112, Silver = 98, Gold = 85, RaceGold = 276, FirstBronze = 128, FirstSilver = 109, FirstGold = 95 };

        // RECORD 4 comes off the press one track at a time. THE switch: the ids whose files are in StreamingAssets (Tracks/<id> and
        // Soundscape/Encore/<id with _>). A track that is not named here does not exist for the game: no card, no row, no stand-in.
        const string Pressed = "star-jar windfall ceasefire"; // all of it: "star-jar windfall ceasefire"
        static readonly SkyjackCourse[] BigIdeas =
        {
            New("star-jar", "STAR JAR", 4, 155, "a stolen star in a bottle"),
            New("windfall", "WINDFALL", 4, 144, "a storm on a leash"),
            New("ceasefire", "CEASEFIRE", 4, 136, "the day all armies gave up"),
        };

        // Career order. A record holds three; the third one has the headliner.
        public static readonly SkyjackCourse[] All = With(BigIdeas, new[]
        {
            Soundhole,
            New("tape-deck", "TAPE DECK", 1, 140, "a record shop at midnight"),
            New("ghost-train", "GHOST TRAIN", 1, 150, "the dead pier at night"),
            New("underpass", "UNDERPASS", 2, 170, "storm drains of a drowned city"),
            New("scrapheap", "SCRAPHEAP", 2, 160, "towers of stacked cars at dusk"),
            New("static", "STATIC", 2, 150, "pirate radio in a storm"),
            New("sunken-cost", "SUNKEN COST", 3, 138, "a hungry flooded ballroom"),
            New("conga-line", "CONGA LINE", 3, 132, "the whole city dances behind him"),
            New("knight-shift", "KNIGHT SHIFT", 3, 150, "a castle that works nights"),
        });
        public static readonly string[] Records = { "DEMO TAPE", "LOUD", "SOUVENIRS", "BIG IDEAS" };
        public static readonly string[] Headliners = { "CONDUCTOR", "FEEDBACK", "ENCORE" };

        static SkyjackCourse New(string id, string title, int record, float bpm, string tagline) => new SkyjackCourse
        { Id = id, Title = title, Folder = "Tracks/" + id, Song = id.Replace('-', '_'), Bpm = bpm, Record = record, Tagline = tagline };

        static SkyjackCourse[] With(SkyjackCourse[] late, SkyjackCourse[] first)
        {
            var list = new List<SkyjackCourse>(first); string[] pressed = Pressed.Split(' ');
            foreach (var c in late) if (Array.IndexOf(pressed, c.Id) >= 0) list.Add(c);
            return list.ToArray();
        }

        static readonly SkyjackCourse[][] byRecord;
        static SkyjackCourses()
        {
            for (int i = 0; i < All.Length; i++) All[i].Index = i;
            byRecord = new SkyjackCourse[Records.Length][];
            for (int r = 0; r < byRecord.Length; r++) byRecord[r] = Array.FindAll(All, c => c.Record == r + 1);
        }
        public const int PerRecord = 3;
        /// <summary>The tracks of record 1 to 4 in order: three, or fewer while a record is still at the pressing plant.</summary>
        public static SkyjackCourse[] Of(int record) { return byRecord[Mathf.Clamp(record, 1, byRecord.Length) - 1]; }
        public static bool Complete(int record) { return Of(record).Length == PerRecord; }
        /// <summary>The last track of a whole record: a headliner is on its grid.</summary>
        public static bool Closes(SkyjackCourse c) { return Complete(c.Record) && Of(c.Record)[PerRecord - 1] == c; }
        public static SkyjackCourse Find(string id) { foreach (var c in All) if (c.Id == id) return c; return null; }
        public static SkyjackCourse Selected { get => Find(PlayerPrefs.GetString("speed.race.track", "soundhole")) ?? Soundhole; set => PlayerPrefs.SetString("speed.race.track", value.Id); }
        internal static string Url(string relative)
        {
            string path = Application.streamingAssetsPath.TrimEnd('/', '\\') + "/PlayableR23/" + relative;
            return path.Contains("://") ? path : new Uri(path).AbsoluteUri;
        }

        // Every track.json is small; read them all once so the picker knows titles, medal times and what is installed.
        public static bool Loaded { get; internal set; }
        internal static IEnumerator Load()
        {
            if (Loaded) yield break;
            foreach (var course in All)
            {
                if (course.Folder == null || course.Data != null) continue;
                using (var request = ContentRequest.Get(Url(course.Folder + "/track.json")))
                {
                    request.timeout = 20;
                    yield return request.SendWebRequest();
                    if (request.result != UnityWebRequest.Result.Success) { course.Failure = "not installed"; continue; }
                    Accept(course, request.downloadHandler.text);
                }
            }
            Loaded = true;
        }

        static float People(float pilot, float ease) { return Mathf.Round(pilot * ease * 2f) * .5f; }
        internal static void Accept(SkyjackCourse course, string json)
        {
            try
            {
                var data = JsonUtility.FromJson<SkyjackTrackData>(json);
                if (data == null || data.version != 1 || data.line == null || data.line.Length < 24 || data.line.Length % 3 != 0) throw new Exception("track.json needs version 1 and at least 8 line points");
                course.Data = data; course.Failure = null; course.Bpm = data.bpm; course.Line = null;
                if (!string.IsNullOrEmpty(data.tagline)) course.Tagline = data.tagline;
                if (!string.IsNullOrEmpty(data.song)) course.Song = data.song;
                // The files hold a test pilot's times, flown at 50 m/s. 0.3.0 gave people 15% more and every gold fell on the first
                // evening; gold is now the pilot's own time, bronze and silver stay within reach of a second try.
                if (data.medals != null) { course.Bronze = People(data.medals.bronze, 1.12f); course.Silver = People(data.medals.silver, 1.06f); course.Gold = People(data.medals.gold, 1f); }
                if (data.medals != null) { course.FirstBronze = People(data.medals.bronze, 1.25f); course.FirstSilver = People(data.medals.silver, 1.19f); course.FirstGold = People(data.medals.gold, 1.15f); }
                course.RaceGold = Mathf.Round(People(data.raceGold, 1f));
            }
            catch (Exception e) { course.Data = null; course.Failure = e.Message; Debug.LogWarning("TRACK " + course.Id + ": " + e.Message); }
        }
    }
}
#endif
