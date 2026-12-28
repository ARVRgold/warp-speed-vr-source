#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Progression;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Which tracks are open (0.3.0 spec 4.4): finish a track in any place and the next one opens; RECORD 2 wants 5 stars or
    /// level 9, RECORD 3 wants 12 stars or level 16, RECORD 4 (0.4.0) 18 stars or level 21. Tracks that are not installed are skipped, never shown as a wall.
    /// </summary>
    public static class RaceCareer
    {
        public static readonly int[] RecordStars = { 0, 5, 12, 18 }, RecordLevels = { 1, 9, 16, 21 };
        static ProgressionProfile Profile { get { return ProgressionRuntime.Service != null ? ProgressionRuntime.Service.Profile : null; } }

        public static int Stars { get { var p = Profile; int n = 0; if (p != null) foreach (var c in SkyjackCourses.All) n += p.RaceStars(c.Id); return n; } }
        public static bool RecordOpen(int record)
        {
            if (record <= 1 || ProgressionRuntime.Service.UnlockAll) return true;
            var p = Profile; if (p == null) return true;
            int i = Mathf.Clamp(record, 1, RecordStars.Length) - 1;
            if (ProgressionRuntime.Service.Catalog.Gated("record:" + record)) return ProgressionRuntime.IsUnlocked("record:" + record);
            return Stars >= RecordStars[i] || ProgressionRuntime.Service.Level >= RecordLevels[i];
        }
        public static bool Open(SkyjackCourse c)
        {
            if (c == null || !c.Installed) return false;
            if (ProgressionRuntime.Service.UnlockAll) return true;
            var p = Profile; if (p == null) return true;
            if (!RecordOpen(c.Record)) return false;
            var before = Before(c);
            return before == null || p.RaceFinished(before.Id) || p.RaceFinished(c.Id);
        }
        /// <summary>The installed track before this one on the same record.</summary>
        static SkyjackCourse Before(SkyjackCourse c)
        {
            for (int i = c.Index - 1; i >= 0 && SkyjackCourses.All[i].Record == c.Record; i--) if (SkyjackCourses.All[i].Installed) return SkyjackCourses.All[i];
            return null;
        }
        public static SkyjackCourse NextOpen(SkyjackCourse c)
        {
            for (int i = c.Index + 1; i < SkyjackCourses.All.Length; i++) { var n = SkyjackCourses.All[i]; if (n.Installed) return Open(n) ? n : null; }
            return null;
        }
        /// <summary>Why a track is closed, in words for the sleeve.</summary>
        public static string Why(SkyjackCourse c)
        {
            if (!c.Installed) return "NOT IN THIS BUILD";
            if (!RecordOpen(c.Record)) return RecordStars[c.Record - 1] + " STARS OR LEVEL " + RecordLevels[c.Record - 1];
            var before = Before(c);
            return before != null ? "FINISH " + before.Title : "";
        }
        /// <summary>A record can be toured once its three tracks are open.</summary>
        public static bool TourOpen(int record)
        {
            if (!SkyjackCourses.Complete(record)) return false;
            foreach (var c in SkyjackCourses.Of(record)) if (!Open(c)) return false;
            return true;
        }
    }
}
#endif
