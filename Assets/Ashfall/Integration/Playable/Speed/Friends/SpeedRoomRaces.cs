#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Racing with friends, what the room knows beside the race itself (0.4.0): which tracks everybody has (so nobody is sent to
    /// one they cannot load, and the host sees who), what comes after this race, and TONIGHT's race for a whole room.
    /// </summary>
    public static class SpeedRoomRaces
    {
        const byte Shelf = 1; const int Most = 40;
        static readonly Dictionary<string, HashSet<string>> shelves = new Dictionary<string, HashSet<string>>(StringComparer.Ordinal);
        static bool awake; static string mine; static float look;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { awake = false; mine = null; look = 0; shelves.Clear(); Stamp = 0; Closed = 0; }
        internal static void Wake()
        {
            if (awake) return; awake = true;
            SpeedRoom.Heard += Hear; SpeedRoom.Arrived += actor => { if (SkyjackCourses.Loaded) Tell(actor); };
            SpeedRoom.Left += actor => { if (shelves.Remove(actor)) Stamp++; };
            SpeedRoom.Opened += open => { mine = null; shelves.Clear(); Closed = 0; Stamp++; };
        }

        /// <summary>Goes up when somebody's shelf changes: pages that show it draw again.</summary>
        public static int Stamp { get; private set; }

        // ---------------------------------------------------------------- who has which track

        static string Mine() { var b = new System.Text.StringBuilder(); foreach (var c in SkyjackCourses.All) if (c.Installed) b.Append(c.Id).Append(' '); return b.ToString(); }
        /// <summary>Once a frame from the session: says it again when a track comes or goes.</summary>
        internal static void Tick()
        {
            if (!SpeedRoom.Live || !SkyjackCourses.Loaded || Time.unscaledTime < look) return; look = Time.unscaledTime + 1;
            string now = Mine(); if (now == mine) return; mine = now; Tell(null);
        }
        static void Tell(string to)
        {
            var ids = Mine().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            SpeedRoom.Say(RoomWord.Race, w => { w.Write(Shelf); w.Write((byte)Mathf.Min(Most, ids.Length)); for (int i = 0; i < ids.Length && i < Most; i++) w.Write(ids[i]); }, to);
        }
        static void Hear(RoomWord word, string from, byte[] data)
        {
            if (word != RoomWord.Race) return; var have = new HashSet<string>(StringComparer.Ordinal); bool shelf = false;
            if (!SpeedRoom.Read(data, r => { if (r.ReadByte() != Shelf) return; int n = Mathf.Min(Most, (int)r.ReadByte()); for (int i = 0; i < n; i++) { string id = r.ReadString(); if (id.Length <= 48) have.Add(id); } shelf = true; }) || !shelf) return;
            shelves[from] = have; Stamp++;
        }

        /// <summary>They told the room what they have, and this track is not in it. Somebody who has not said yet counts as having it.</summary>
        public static bool Lacks(string actor, SkyjackCourse c)
        {
            HashSet<string> have; return c != null && c.Folder != null && actor != null && shelves.TryGetValue(actor, out have) && !have.Contains(c.Id);
        }
        /// <summary>The names of the others in the room who cannot race on it.</summary>
        public static List<string> WhoLacks(SkyjackCourse c)
        {
            var names = new List<string>(); for (int i = 0; i < SpeedRoom.Friends; i++) { string a = SpeedRoom.FriendAt(i); if (Lacks(a, c)) names.Add(SpeedRoom.NameOf(a).ToUpperInvariant()); }
            return names;
        }
        /// <summary>"KIM DOES NOT HAVE IT", or null when everybody does.</summary>
        public static string LackLine(SkyjackCourse c)
        {
            var who = WhoLacks(c); return who.Count == 0 ? null : who.Count == 1 ? who[0] + " DOES NOT HAVE IT" : who.Count == 2 ? who[0] + " AND " + who[1] + " DO NOT HAVE IT" : who[0] + " AND " + (who.Count - 1) + " MORE DO NOT HAVE IT";
        }
        /// <summary>For a guest: the tracks the host can start and this headset does not have, or null.</summary>
        public static string MyLackLine()
        {
            HashSet<string> host; string actor = SpeedRoom.Guest ? SpeedRoomPlay.HostActor() : null; if (actor == null || !SkyjackCourses.Loaded || !shelves.TryGetValue(actor, out host)) return null;
            string first = null; int n = 0; foreach (string id in host) { var c = SkyjackCourses.Find(id); if (c != null && c.Installed) continue; n++; if (first == null) first = c != null ? c.Title : id.Replace('-', ' ').ToUpperInvariant(); }
            return n == 0 ? null : n == 1 ? "YOU DO NOT HAVE " + first + ". ON THAT TRACK YOU WATCH." : "YOU DO NOT HAVE " + first + " AND " + (n - 1) + " MORE. ON THOSE YOU WATCH.";
        }

        /// <summary>The same in fewer words, for a title too long for the flyer.</summary>
        public static string Shorter(string lack)
        {
            const string head = "YOU DO NOT HAVE "; if (!lack.StartsWith(head, StringComparison.Ordinal)) return lack; int stop = lack.LastIndexOf(". ON ", StringComparison.Ordinal);
            return stop < 0 ? lack : "NOT HERE: " + lack.Substring(head.Length, stop - head.Length) + ". YOU WATCH.";
        }

        // ---------------------------------------------------------------- what comes next

        /// <summary>The race on the room's wall that this player has put away (its id).</summary>
        internal static int Closed;
        /// <summary>The room's race, or the last one while its result still hangs. Null when there is nothing to show.</summary>
        internal static R28EncoreRace OnTheWall
        {
            get { var l = SpeedRoom.Lobby; var r = l == null || SpeedRoomTape.On ? null : l.Encore; return r == null || r.Aborted || r.Id == Closed || !r.Ended && !l.EncoreWatching ? null : r; }
        }

        /// <summary>The track after this one that the host may start: the next in the career's order that everybody has.</summary>
        public static SkyjackCourse After(SkyjackCourse c)
        {
            if (c == null) return null; SkyjackCourse some = null; int n = SkyjackCourses.All.Length;
            for (int k = 1; k < n; k++)
            {
                var next = SkyjackCourses.All[(c.Index + k) % n]; if (!RaceCareer.Open(next)) continue;
                if (WhoLacks(next).Count == 0) return next; if (some == null) some = next;
            }
            return some;
        }
        /// <summary>The host's one tap: the same track once more (TONIGHT stays TONIGHT), or the next one. False when it cannot start.</summary>
        internal static bool Again(R24LanSession session, R28EncoreRace race)
        {
            var c = race == null ? null : SkyjackCourses.Find(race.Track); if (c == null || session == null) return false; var e = Read(race.Tonight);
            return e != null ? session.StartEncoreForRoom(c, "TONIGHT   " + e.Twist, e) : session.StartEncoreForRoom(c, "ONCE MORE   " + c.Title);
        }
        internal static bool Next(R24LanSession session, R28EncoreRace race)
        {
            var c = race == null ? null : After(SkyjackCourses.Find(race.Track)); return c != null && session != null && session.StartEncoreForRoom(c, "NEXT TRACK   " + c.Title);
        }

        // ---------------------------------------------------------------- TONIGHT in a room

        /// <summary>Why the room cannot fly tonight's event together, or null when it can (a race on a track the host has).</summary>
        public static string WhyNotTonight(TonightEvent e)
        {
            if (e == null) return "NOTHING ON TONIGHT";
            if (e.What == TonightEvent.Kind.Trial) return "TONIGHT IS ONE LAP, ALONE";
            if (e.What == TonightEvent.Kind.Gig) return "TONIGHT IS A GIG, ALONE";
            if (e.What == TonightEvent.Kind.Night) return "TONIGHT IS AN ALL-NIGHTER, ALONE";
            var c = SkyjackCourses.Find(e.Id); return c == null || !c.Installed ? "THE TRACK IS MISSING" : null;
        }
        internal static string Write(TonightEvent e) { return e == null ? "" : e.Day + "/" + e.TwistId + "/" + e.Seed.ToString(CultureInfo.InvariantCulture); }
        /// <summary>The event a room race was started with. A twist this build does not know is no event.</summary>
        internal static TonightEvent Read(string line)
        {
            if (string.IsNullOrEmpty(line)) return null; var p = line.Split('/'); int seed; DateTime day;
            if (p.Length != 3 || !int.TryParse(p[2], NumberStyles.None, CultureInfo.InvariantCulture, out seed) || seed <= 0 || !DateTime.TryParseExact(p[0], "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out day)) return null;
            string twist = SpeedTonight.RaceTwist(p[1]); return twist == null ? null : new TonightEvent { What = TonightEvent.Kind.Race, Day = p[0], TwistId = p[1], Twist = twist, Seed = seed };
        }
    }
}
#endif
