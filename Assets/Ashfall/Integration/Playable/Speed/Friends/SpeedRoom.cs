#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What members of a room tell each other beside the fight. The numbers are on the wire: add at the end.</summary>
    public enum RoomWord : byte { Card = 1, Shelf = 2, Want = 3, Tape = 4, Glow = 5, Blow = 6, Boot = 7, Tour = 8, Night = 9, Race = 10, Cheer = 11 }

    /// <summary>Who somebody in the room is: their level, the patch they wear and the id their tapes are filed under.</summary>
    public sealed class RoomCard
    {
        public string Actor = "", Pilot = "", Patch = "", Glider = ""; public int Level = 1, Plate, TrailColor, TrailPattern, Stickers; public bool Known;
    }

    /// <summary>
    /// The room as the game sees it (0.3.0 spec 6): is there one, who is in it, and one line to say things on. The lobby carries
    /// it (R30LanLobby.Club.cs); the session ticks it (R30LanSession.Club.cs); tapes, levels, the shared BOOTLEG and MIXTAPE
    /// listen. Everything a friend sends is read as if it were written by a stranger: sizes, numbers and names are checked.
    /// </summary>
    public static class SpeedRoom
    {
        static R24LanLobby lobby;
        static readonly Dictionary<string, RoomCard> cards = new Dictionary<string, RoomCard>(StringComparer.Ordinal);
        static readonly List<string> present = new List<string>(), gone = new List<string>();
        static int cardLevel = -1; static string cardPatch, cardLooks; static float cardLook;

        /// <summary>In a room, with or without anybody else in it.</summary>
        public static bool Live { get { return lobby != null && (lobby.State == R24LanLobbyState.Hosting || lobby.State == R24LanLobbyState.Connected); } }
        /// <summary>This headset decides what counts: alone, or hosting.</summary>
        public static bool Host { get { return !Live || lobby.State == R24LanLobbyState.Hosting; } }
        public static bool Guest { get { return Live && lobby.State != R24LanLobbyState.Hosting; } }
        public static string Me { get { return Live ? lobby.OwnActor : null; } }
        internal static R24LanLobby Lobby { get { return Live ? lobby : null; } }
        /// <summary>Other people in the room.</summary>
        public static int Friends { get { return Live ? present.Count : 0; } }
        public static string FriendAt(int i) { return present[i]; }
        /// <summary>The room's own clock, the same everywhere to a few hundredths of a second.</summary>
        public static double Clock { get { return Live ? lobby.EncoreHostTime(Time.realtimeSinceStartupAsDouble) : Time.realtimeSinceStartupAsDouble; } }

        /// <summary>(word, from, data). Raised on the main thread, once per message.</summary>
        public static event Action<RoomWord, string, byte[]> Heard;
        public static event Action<string> Arrived, Left;
        /// <summary>The room opened or closed.</summary>
        public static event Action<bool> Opened;

        public static string NameOf(string actor)
        {
            if (Live && actor != null) for (int i = 0; i < lobby.MemberCount; i++) { var m = lobby.RosterAt(i); if (m != null && m.Actor == actor) return Clean(m.Name, 20); }
            return "SOMEBODY";
        }
        /// <summary>The player blocked them: nothing they hand over is kept (0.3.2).</summary>
        public static bool Blocked(string actor) { return Live && lobby.ActorBlocked(actor); }
        public static RoomCard CardOf(string actor) { RoomCard c; return actor != null && cards.TryGetValue(actor, out c) ? c : null; }

        public static bool Say(RoomWord word, byte[] data, string to = null)
        {
            if (!Live || (to == null && present.Count == 0 && lobby.State == R24LanLobbyState.Hosting)) return false;
            try { return lobby.SendClub((byte)word, data, to); }
            catch (Exception e) { Debug.LogWarning("ROOM " + word + ": " + e.Message); return false; }
        }
        public static bool Say(RoomWord word, Action<BinaryWriter> write, string to = null) { return Say(word, Pack(write), to); }
        public static byte[] Pack(Action<BinaryWriter> write) { using (var m = new MemoryStream()) using (var w = new BinaryWriter(m, Encoding.UTF8)) { write(w); w.Flush(); return m.ToArray(); } }
        /// <summary>False when the message is not what it says it is.</summary>
        public static bool Read(byte[] data, Action<BinaryReader> read)
        {
            try { using (var m = new MemoryStream(data, false)) using (var r = new BinaryReader(m, Encoding.UTF8)) { read(r); return true; } }
            catch (Exception) { return false; }
        }
        public static float Sane(float v, float limit) { return float.IsNaN(v) || float.IsInfinity(v) ? 0 : Mathf.Clamp(v, -limit, limit); }
        /// <summary>Printable, short and in capitals or not as it came: safe to put on a wall.</summary>
        public static string Clean(string s, int most)
        {
            var o = new StringBuilder(); foreach (char c in s ?? "") { if (o.Length >= most) break; if (!char.IsControl(c) && c != '<' && c != '>' && c != '|') o.Append(c); }
            return o.ToString().Trim();
        }
        static string Id(string s, int most) { var o = new StringBuilder(); foreach (char c in s ?? "") { if (o.Length >= most) break; if (char.IsLetterOrDigit(c) || c == '_' || c == '-') o.Append(c); } return o.ToString(); }

        /// <summary>Once a frame from the session, after the lobby's own tick. Null: no room.</summary>
        internal static void Tick(R24LanLobby now)
        {
            if (now != lobby) { if (lobby != null) Close(); lobby = now; }
            if (!Live) { if (present.Count > 0) Close(); return; }
            if (!wasLive) { wasLive = true; SpeedTapes.Wake(); SpeedRoomTape.Wake(); SpeedRoomRaces.Wake(); var o = Opened; if (o != null) o(true); }
            Roster();
            MyCard();
            R30ClubMessage m; int budget = 64;
            while (budget-- > 0 && lobby.TryReceiveClub(out m))
            {
                if (m.From == null || !present.Contains(m.From)) { if (!lobby.ClubHasMember(m.From)) continue; Roster(); }
                try
                {
                    if (m.Kind == (byte)RoomWord.Card) { TakeCard(m.From, m.Data); continue; }
                    var h = Heard; if (h != null) h((RoomWord)m.Kind, m.From, m.Data);
                }
                catch (Exception e) { Debug.LogWarning("ROOM " + (RoomWord)m.Kind + " from " + NameOf(m.From) + ": " + e); }
            }
        }
        static bool wasLive;

        static void Close()
        {
            for (int i = present.Count - 1; i >= 0; i--) { var a = present[i]; present.RemoveAt(i); var l = Left; if (l != null) l(a); }
            cards.Clear(); cardLevel = -1;
            if (wasLive) { wasLive = false; var o = Opened; if (o != null) o(false); }
        }

        static void Roster()
        {
            gone.Clear(); gone.AddRange(present);
            for (int i = 0; i < lobby.MemberCount; i++)
            {
                var m = lobby.RosterAt(i); if (m == null || m.Actor == lobby.OwnActor || R24LanLobby.IsBotActor(m.Actor)) continue;
                if (gone.Remove(m.Actor)) continue;
                present.Add(m.Actor); cards[m.Actor] = new RoomCard { Actor = m.Actor };
                SendCard(m.Actor);
                var a = Arrived; if (a != null) a(m.Actor);
            }
            foreach (var actor in gone) { present.Remove(actor); cards.Remove(actor); var l = Left; if (l != null) l(actor); }
        }

        // ---------------------------------------------------------------- cards

        static void MyCard()
        {
            if (Time.unscaledTime < cardLook) return; cardLook = Time.unscaledTime + 1;
            var s = ProgressionRuntime.Service; string patch = s.Profile.Note("tag_patch") ?? "";
            string looks = SpeedTrailStyles.LocalColorChoice + "/" + SpeedTrailStyles.LocalPattern + "/" + SpeedGliders.Current.Id + "/" + SpeedGliderStickers.Mine;
            if (s.Level == cardLevel && patch == cardPatch && looks == cardLooks) return;
            cardLevel = s.Level; cardPatch = patch; cardLooks = looks;
            if (present.Count > 0) SendCard(null);
        }
        static void SendCard(string to)
        {
            var s = ProgressionRuntime.Service; string patch = s.Profile.Note("tag_patch") ?? "";
            Say(RoomWord.Card, w => { w.Write((byte)Mathf.Clamp(s.Level, 1, 255)); w.Write((byte)Mathf.Clamp(s.PatchPlate, 0, 4)); w.Write(SkyjackGhost.PilotId); w.Write(patch); w.Write((byte)SpeedTrailStyles.LocalColorChoice); w.Write((byte)SpeedTrailStyles.LocalPattern); w.Write(SpeedGliders.Current.Id); w.Write((byte)SpeedGliderStickers.Mine); }, to);
        }
        static void TakeCard(string from, byte[] data)
        {
            var c = new RoomCard { Actor = from };
            if (!Read(data, r => { c.Level = Mathf.Clamp(r.ReadByte(), 1, 99); c.Plate = Mathf.Clamp(r.ReadByte(), 0, 4); c.Pilot = Id(r.ReadString(), 24); c.Patch = Id(r.ReadString(), 40);
                c.TrailColor = Mathf.Clamp(r.ReadByte(), 0, SpeedTrailStyles.ColorNames.Length - 1); c.TrailPattern = Mathf.Clamp(r.ReadByte(), 0, SpeedTrailStyles.PatternCount - 1); string g = Id(r.ReadString(), 24); foreach (var known in SpeedGliders.All) if (known.Id == g) c.Glider = g; c.Stickers = r.ReadByte() & 31; })) return;
            c.Known = true; cards[from] = c;
            SpeedTapes.Met(from);
        }
    }
}
#endif
