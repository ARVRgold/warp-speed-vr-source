#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Threading.Tasks;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI;
using UnityEngine;
using UnityEngine.XR;

namespace Ashfall.Integration.Playable.Diagnostics
{
    /// <summary>The setting FOVEATION: how coarsely the edge of the view is drawn. Kept on this headset.</summary>
    public static class Foveation
    {
        public const int Off = 0, Auto = 1, On = 2; const string Key = "speed.foveation"; static int mode = -1; static float forced = -1f;
        /// <summary>AUTO at first: sharp to the edge, coarser only while frames come late (FrameGuard).</summary>
        public static int Mode { get { if (mode < 0) mode = Mathf.Clamp(PlayerPrefs.GetInt(Key, Auto), Off, On); return mode; } set { mode = Mathf.Clamp(value, Off, On); PlayerPrefs.SetInt(Key, mode); PlayerPrefs.Save(); Changed = true; } }
        /// <summary>The headset has not heard of the last change yet.</summary>
        internal static bool Changed = true;
        /// <summary>The guard may move it: only in AUTO, and not while a test holds it.</summary>
        internal static bool Guarded { get { return forced < 0f && Mode == Auto; } }
        /// <summary>Where it stands without the guard: 0 sharp to the edge, 1 as coarse as it goes.</summary>
        internal static float Base { get { return forced >= 0f ? forced : Mode == On ? 1f : 0f; } }
        internal static string Word { get { return forced >= 0f ? forced.ToString("0.##", CultureInfo.InvariantCulture) : Mode == Off ? "off" : Mode == On ? "on" : "auto"; } }
        /// <summary>For one launch only, never saved: "off", "auto", "on" or a number from 0 to 1 (perf tour). False: not a word it knows.</summary>
        internal static bool Hold(string word)
        {
            if (string.IsNullOrEmpty(word)) return false; float level; word = word.Trim().ToLowerInvariant(); if (word == "auto") { forced = -1f; mode = Auto; } else if (word == "off") forced = 0f; else if (word == "on") forced = 1f; else if (float.TryParse(word, NumberStyles.Float, CultureInfo.InvariantCulture, out level) && level >= 0f && level <= 1f) forced = level; else return false; Changed = true; return true;
        }
        /// <summary>One sentence of what it does, one of what it did.</summary>
        public static string Help { get { string last = FrameLog.LastWords; return "AUTO: the edge of the view gets coarser only while the picture stutters. ON: always. OFF: never." + (last == null ? "" : "\n" + last); } }
    }

    /// <summary>
    /// Keeps FrameRecord's lines in files/Logs/frames.jsonl on this headset: at most about a megabyte, nothing about the player, sent nowhere.
    /// The file is written on another thread, and only when a place ends.
    /// </summary>
    internal static class FrameLog
    {
        internal const int Most = 1000000, Keep = 600000; /// <summary>Seconds a session needs before it has something to say.</summary>
        internal static float Enough = 60f; const string Last = "speed.foveation.last"; static readonly FrameRecord record = new FrameRecord { Line = Write }; static readonly List<string> waiting = new List<string>(); static readonly object gate = new object();
        static string path, lastWords; static bool begun, readLast; static R23PlayableLoop loop; static float look, find; static string slug; static int room = -2; static string map; static int kind = -1; internal static FrameRecord Record { get { return record; } }

        /// <summary>What the session before this one says about it.</summary>
        internal static string LastWords { get { if (!readLast) { readLast = true; lastWords = Read(PlayerPrefs.GetString(Last, "")); } return lastWords; } }
        static string Read(string kept) { var p = kept.Split('|'); double s, on, saved; int n; var c = CultureInfo.InvariantCulture; return p.Length == 5 && double.TryParse(p[0], NumberStyles.Float, c, out s) && double.TryParse(p[1], NumberStyles.Float, c, out on) && double.TryParse(p[2], NumberStyles.Float, c, out saved) && int.TryParse(p[3], out n) ? FrameRecord.Words(s, on, saved, n, p[4]) : null; }

        /// <summary>From the rig, once a frame while the headset is worn.</summary>
        internal static void Frame(XRDisplaySubsystem display, float hertz, int step)
        {
            if (R30PerfTour.Touring) return; if (!begun) Begin(hertz); float dt = Time.unscaledDeltaTime; look -= dt; if (look <= 0f) { look = .2f; Where(); } record.Frame(dt, hertz, Gpu(display), step);
        }
        /// <summary>Milliseconds the graphics chip spent on our last frame; 0 when nobody can say. The headset itself knows (XR_META_performance_metrics); Unity's own timer is off in a release build.</summary>
        internal static float Gpu(XRDisplaySubsystem display) { float ms; return display != null && UnityEngine.XR.Provider.XRStats.TryGetStat(display, "perfmetrics.appgputime", out ms) && ms > 0f ? ms : 0f; }

        static void Begin(float hertz)
        {
            begun = true; var unused = LastWords; try { string dir = Path.Combine(Application.persistentDataPath, "Logs"); Directory.CreateDirectory(dir); path = Path.Combine(dir, "frames.jsonl"); Trim(path); } catch (Exception) { path = null; }
            Write("{\"what\":\"start\",\"day\":\"" + DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mmZ", CultureInfo.InvariantCulture) + "\",\"version\":\"" + Application.version + "\",\"mode\":\"" + Foveation.Word + "\",\"hertz\":" + hertz.ToString("0", CultureInfo.InvariantCulture) + "}");
        }
        /// <summary>Too long: the older part goes.</summary>
        internal static void Trim(string file)
        {
            var info = new FileInfo(file); if (!info.Exists || info.Length <= Most) return; var all = File.ReadAllBytes(file); int cut = all.Length - Keep; while (cut < all.Length && all[cut] != (byte)'\n') cut++; cut++; var rest = new byte[Math.Max(0, all.Length - cut)]; Array.Copy(all, Math.Min(cut, all.Length), rest, 0, rest.Length); File.WriteAllBytes(file, rest);
        }
        static void Write(string line) { lock (gate) { if (waiting.Count < 400) waiting.Add(line); } }

        // Home, a map, a track, a room of THE PIT. Text is made only when it is another one.
        static void Where()
        {
            if (loop == null) { if (Time.unscaledTime < find) return; find = Time.unscaledTime + 2f; loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop == null) return; }
            int now; string where; int at = -1; var pit = loop.Pit; if (pit != null && pit.Stage != null && pit.Stage.Trip != null) { now = 1; where = pit.Stage.Trip.Slug; var script = pit.Stage.Script; at = script == null ? -1 : script.RoomNow; } else if (loop.Heist != null) { now = 2; where = loop.Heist.Plan == null || loop.Heist.Plan.Course == null ? "" : loop.Heist.Plan.Course.Id; } else if (loop.MatchActive) { now = 3; where = loop.Map == null ? "" : loop.Map.MapId; } else { now = 0; where = "home"; }
            if (now == kind && at == room && string.Equals(where, slug, StringComparison.Ordinal)) return; kind = now; slug = where; room = at;
            var floor = now == 1 && pit.Stage.Run != null ? pit.Stage.Run.Floor : null; record.Enter(now == 1 ? "pit:" + where : now == 2 ? "track:" + where : now == 3 ? "map:" + where : where, floor != null && at >= 0 && at < floor.Rooms.Count ? floor.Rooms[at].Id : ""); Flush(false);
        }

        /// <summary>The headset comes off or the game ends: everything down to the file, and the numbers for the setting's help line.</summary>
        internal static void Close()
        {
            if (!begun) return; record.Leave(); if (record.Seconds >= Enough) { record.Total(Foveation.Word); var c = CultureInfo.InvariantCulture; PlayerPrefs.SetString(Last, record.Seconds.ToString("0", c) + "|" + record.On.ToString("0.0000", c) + "|" + record.Saved.ToString("0.00", c) + "|" + record.Pairs + "|" + Foveation.Word); PlayerPrefs.Save(); } Flush(true);
        }
        static void Flush(bool now)
        {
            string text; lock (gate) { if (waiting.Count == 0) return; text = string.Join("\n", waiting) + "\n"; waiting.Clear(); } if (path == null) return; string file = path; if (now) Append(file, text); else Task.Run(() => Append(file, text));
        }
        static readonly object writing = new object();
        static void Append(string file, string text) { lock (writing) { try { var info = new FileInfo(file); if (info.Exists && info.Length > Most) return; File.AppendAllText(file, text); } catch (Exception) { } } }
    }
}
#endif
