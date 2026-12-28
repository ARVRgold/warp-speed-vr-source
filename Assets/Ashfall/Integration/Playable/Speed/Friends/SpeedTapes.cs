#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using Ashfall.Integration.Playable.Progression;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// TAPES (0.3.0 spec 6.2 and 6.3): when two players share a room, their headsets quietly swap best laps and tonight's score.
    /// Each one says what is on its shelf (track and time); whoever lacks one, or has a slower one, asks for it, and the lap
    /// comes over in the background (about 5 KB). From then on it flies with you in TIME TRIAL, room or no room.
    /// </summary>
    public static class SpeedTapes
    {
        const int MostTracks = 32, MostAsks = 24;
        static bool awake; static readonly HashSet<string> asked = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>A friend's best on tonight's event.</summary>
        public struct Score { public string Name; public double Points; }
        /// <summary>Raised after a friend's tape or score landed on the shelf.</summary>
        public static event Action Landed;
        public static int Received { get; private set; }
        public static int Handed { get; private set; }

        internal static void Wake()
        {
            asked.Clear(); if (awake) return; awake = true;
            SpeedRoom.Heard += Hear;
        }

        /// <summary>Their card came: now we know whose tapes these are.</summary>
        internal static void Met(string actor) { SayShelf(actor); }
        /// <summary>You cut a new best lap or a better score tonight: tell the room.</summary>
        public static void Changed() { if (SpeedRoom.Friends > 0) SayShelf(null); News(); }

        static int Cents(double seconds) { return (int)Math.Round(seconds * 100); }

        static void SayShelf(string to)
        {
            var mine = new List<SkyjackGhost>();
            foreach (var c in SkyjackCourses.All) { if (mine.Count >= MostTracks) break; var g = SkyjackGhost.Load(c.Id, SkyjackGhost.Mine); if (g != null) mine.Add(g); }
            var e = SpeedTonight.Now; double best = SpeedTonight.Best;
            SpeedRoom.Say(RoomWord.Shelf, w =>
            {
                w.Write(e.Day); w.Write(best);
                w.Write((byte)mine.Count); foreach (var g in mine) { w.Write(g.track); w.Write(Cents(g.seconds)); }
            }, to);
        }

        static void Hear(RoomWord word, string from, byte[] data)
        {
            if (SpeedRoom.Blocked(from)) return; if (word == RoomWord.Shelf) HearShelf(from, data);
            else if (word == RoomWord.Want) HearWant(from, data);
            else if (word == RoomWord.Tape) HearTape(from, data);
        }

        static void HearShelf(string from, byte[] data)
        {
            var card = SpeedRoom.CardOf(from); if (card == null || !card.Known || card.Pilot.Length < 8) return;
            string day = null; double points = 0; var rows = new List<KeyValuePair<string, int>>();
            if (!SpeedRoom.Read(data, r => { day = r.ReadString(); points = r.ReadDouble(); int n = Math.Min(MostTracks, (int)r.ReadByte()); for (int i = 0; i < n; i++) rows.Add(new KeyValuePair<string, int>(r.ReadString(), r.ReadInt32())); })) return;
            if (day == SpeedTonight.Now.Day && points > 0 && points < 1e7) KeepScore(card.Pilot, SpeedRoom.NameOf(from), day, points);
            int asks = 0;
            foreach (var row in rows)
            {
                if (!Known(row.Key) || row.Value < 500 || row.Value > 60000 || asks >= MostAsks) continue;
                var have = SkyjackGhost.Load(row.Key, card.Pilot);
                if (have != null && Cents(have.seconds) <= row.Value || !asked.Add(from + "/" + row.Key + "/" + row.Value)) continue;
                asks++; string id = row.Key; SpeedRoom.Say(RoomWord.Want, w => w.Write(id), from);
            }
        }
        static bool Known(string track) { foreach (var c in SkyjackCourses.All) if (c.Id == track) return true; return false; }

        static void HearWant(string from, byte[] data)
        {
            string track = null; if (!SpeedRoom.Read(data, r => track = r.ReadString()) || !Known(track)) return;
            var g = SkyjackGhost.Load(track, SkyjackGhost.Mine); if (g == null) return;
            if (SpeedRoom.Say(RoomWord.Tape, Encoding.UTF8.GetBytes(JsonUtility.ToJson(g)), from)) Handed++;
        }

        static void HearTape(string from, byte[] data)
        {
            var card = SpeedRoom.CardOf(from); if (card == null || !card.Known || card.Pilot.Length < 8 || card.Pilot == SkyjackGhost.PilotId) return;
            SkyjackGhost g; try { g = JsonUtility.FromJson<SkyjackGhost>(Encoding.UTF8.GetString(data)); } catch (Exception) { return; }
            if (g == null || !Known(g.track) || !g.Good) return;
            g.pilot = card.Pilot; g.name = SpeedRoom.NameOf(from); // whatever the tape says, it is filed under who handed it over
            if (!SkyjackGhost.Keep(g, card.Pilot)) return;
            Received++; Debug.Log("TAPES " + g.name + " " + g.track + " " + g.seconds.ToString("0.00", CultureInfo.InvariantCulture));
            News(); var l = Landed; if (l != null) l();
        }

        // ---------------------------------------------------------------- what the home wall says

        /// <summary>The friend just ahead of you on a track you have flown, else the newest tape you have no answer to.</summary>
        static void News()
        {
            string line = null; double close = double.MaxValue; string open = null;
            foreach (var c in SkyjackCourses.All)
            {
                if (!c.Installed) continue;
                var mine = SkyjackGhost.Load(c.Id, SkyjackGhost.Mine); var friends = SkyjackGhost.Friends(c.Id); if (friends.Count == 0) continue;
                if (mine == null) { if (open == null) open = friends[0].name + " left you a tape|" + c.Title + " IN " + SkyjackRun.TrialTime(friends[0].seconds); continue; }
                foreach (var f in friends)
                {
                    double gap = mine.seconds - f.seconds; if (gap <= .005 || gap >= close) continue;
                    close = gap; line = f.name + " beat you by " + gap.ToString(gap < 10 ? "0.0" : "0", CultureInfo.InvariantCulture) + " s.|" + c.Title;
                }
            }
            var p = ProgressionRuntime.Service.Profile; string now = line ?? open;
            if (p.Note("ghost_news") == now) return;
            p.SetNote("ghost_news", now); ProgressionRuntime.Save();
        }

        /// <summary>The fastest friend on a track, or null.</summary>
        public static SkyjackGhost FriendBest(string track) { var f = SkyjackGhost.Friends(track); return f.Count > 0 ? f[0] : null; }

        // ---------------------------------------------------------------- TONIGHT

        // "day;pilot=points=name;..." in the profile notes: today's friends only, at most eight.
        static void KeepScore(string pilot, string name, string day, double points)
        {
            var rows = Rows(day); int at = rows.FindIndex(r => r[0] == pilot);
            string text = Math.Round(points).ToString("0", CultureInfo.InvariantCulture); name = name.Replace(";", "").Replace("=", "");
            if (at >= 0) { double had; if (double.TryParse(rows[at][1], NumberStyles.Float, CultureInfo.InvariantCulture, out had) && had >= points) return; rows[at] = new[] { pilot, text, name }; }
            else rows.Add(new[] { pilot, text, name });
            rows.Sort((a, b) => Number(b[1]).CompareTo(Number(a[1]))); if (rows.Count > 8) rows.RemoveRange(8, rows.Count - 8);
            var o = new StringBuilder(day); foreach (var r in rows) o.Append(';').Append(r[0]).Append('=').Append(r[1]).Append('=').Append(r[2]);
            ProgressionRuntime.Service.Profile.SetNote("tonight_friends", o.ToString()); ProgressionRuntime.Save();
            var l = Landed; if (l != null) l();
        }
        static double Number(string s) { double d; return double.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out d) ? d : 0; }
        static List<string[]> Rows(string day)
        {
            var list = new List<string[]>(); string note = ProgressionRuntime.Service.Profile.Note("tonight_friends");
            if (string.IsNullOrEmpty(note) || !note.StartsWith(day, StringComparison.Ordinal)) return list;
            foreach (var part in note.Substring(day.Length).Split(';')) { var f = part.Split('='); if (f.Length == 3) list.Add(f); }
            return list;
        }
        /// <summary>The best score a friend has brought you for tonight's event.</summary>
        public static bool TonightBest(out Score best)
        {
            var rows = Rows(SpeedTonight.Now.Day); best = default(Score); if (rows.Count == 0) return false;
            best = new Score { Name = rows[0][2], Points = Number(rows[0][1]) }; return best.Points > 0;
        }
    }
}
#endif
