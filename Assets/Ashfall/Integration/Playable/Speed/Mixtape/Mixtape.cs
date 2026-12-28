using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

namespace Ashfall.Integration.Playable.Speed
{
    public enum TapeSong { Race, Bootleg, Loud, Fight }

    /// <summary>One song of a MIXTAPE: what is played, where, and with which loud rule.</summary>
    public sealed class TapeSlot
    {
        public TapeSong Song; public string Id, Loud;
        public TapeSlot(TapeSong song, string id, string loud = null) { Song = song; Id = id; Loud = song == TapeSong.Loud ? loud : null; }
        public bool Match { get { return Song != TapeSong.Race; } }
    }

    public sealed class TapePlayer
    {
        public string Id, Name; public int Total, Gain, Rank = 1, Before = 1; public bool You;
        /// <summary>The place in every song so far (0: did not finish it).</summary>
        public readonly List<int> Places = new List<int>();
        public int Last { get { return Places.Count > 0 && Places[Places.Count - 1] > 0 ? Places[Places.Count - 1] : 99; } }
    }

    /// <summary>
    /// MIXTAPE (0.3.0 spec 6.1): three or five songs, races and fights, points in every one, the last counts double, one champion.
    /// This is the paper: songs, points and standings. Free of Unity on purpose, so rooms and tests can use it as it is.
    /// </summary>
    public sealed class Mixtape
    {
        public static readonly int[] Points = { 10, 8, 6, 5, 4, 3, 2, 1 };
        public const int BreakSeconds = 25, MostSongs = 5, MostPlayers = 16;
        public readonly List<TapeSlot> Songs = new List<TapeSlot>();
        public readonly List<TapePlayer> Players = new List<TapePlayer>();
        /// <summary>One person against the band. In a room every headset has to work out the same table.</summary>
        public bool Alone = true;
        /// <summary>How many songs are booked.</summary>
        public int Done { get; private set; }
        public bool Over { get { return Songs.Count > 0 && Done >= Songs.Count; } }
        public TapeSlot Next { get { return Done < Songs.Count ? Songs[Done] : null; } }
        public int Worth(int song) { return song == Songs.Count - 1 ? 2 : 1; }
        public static int PointsFor(int place) { return place < 1 ? 0 : Points[Math.Min(place, Points.Length) - 1]; }

        public TapePlayer Find(string id) { foreach (var p in Players) if (p.Id == id) return p; return null; }
        public TapePlayer Join(string id, string name, bool you = false)
        {
            var p = Find(id); if (p == null) { p = new TapePlayer { Id = id, You = you }; for (int i = 0; i < Done; i++) p.Places.Add(0); Players.Add(p); if (Done > 0) { Rank(); p.Before = p.Rank; } } p.Name = name; return p;
        }

        /// <summary>Books one song. Equal places share the points; whoever is not in it gets none.</summary>
        public void Book(IDictionary<string, int> places)
        {
            if (Over) return; int worth = Worth(Done); foreach (var p in Players) { int at; p.Before = p.Rank; if (!places.TryGetValue(p.Id, out at)) at = 0; p.Places.Add(at); p.Gain = PointsFor(at) * worth; p.Total += p.Gain; }
            Done++; Rank();
        }
        void Rank() { var t = Table(); for (int i = 0; i < t.Count; i++) t[i].Rank = i + 1; }

        /// <summary>Best first. Level on points: whoever did better in the last song, then you.</summary>
        public List<TapePlayer> Table()
        {
            var t = new List<TapePlayer>(Players);
            t.Sort((a, b) => a.Total != b.Total ? b.Total.CompareTo(a.Total) : a.Last != b.Last ? a.Last.CompareTo(b.Last) : Alone && a.You != b.You ? (a.You ? -1 : 1) : Players.IndexOf(a).CompareTo(Players.IndexOf(b)));
            return t;
        }
        public TapePlayer Champion { get { if (!Over || Players.Count == 0) return null; return Table()[0]; } }
        /// <summary>Points somebody can still win.</summary>
        public int Left { get { int n = 0; for (int i = Done; i < Songs.Count; i++) n += Points[0] * Worth(i); return n; } }

        // ---- making one

        static readonly TapeSong[][] Short = { new[] { TapeSong.Race, TapeSong.Bootleg, TapeSong.Race }, new[] { TapeSong.Race, TapeSong.Loud, TapeSong.Race }, new[] { TapeSong.Bootleg, TapeSong.Race, TapeSong.Loud }, new[] { TapeSong.Loud, TapeSong.Race, TapeSong.Bootleg }, new[] { TapeSong.Race, TapeSong.Loud, TapeSong.Bootleg } };
        static readonly TapeSong[][] Long = { new[] { TapeSong.Race, TapeSong.Bootleg, TapeSong.Loud, TapeSong.Race, TapeSong.Bootleg }, new[] { TapeSong.Race, TapeSong.Loud, TapeSong.Bootleg, TapeSong.Race, TapeSong.Loud }, new[] { TapeSong.Bootleg, TapeSong.Race, TapeSong.Loud, TapeSong.Bootleg, TapeSong.Race }, new[] { TapeSong.Loud, TapeSong.Race, TapeSong.Bootleg, TapeSong.Fight, TapeSong.Race } };

        /// <summary>A shuffled tape: no song twice in a row, no place twice while there are others.</summary>
        public static Mixtape Shuffle(int seed, int songs, string[] tracks, string[] maps, string[] loud)
        {
            var random = new Bag(seed); var tape = new Mixtape(); var recipes = songs >= 5 ? Long : Short; var recipe = recipes[random.Next(recipes.Length)]; var used = new List<string>();
            foreach (var s in recipe) { var song = s == TapeSong.Race ? tracks.Length > 0 ? s : TapeSong.Fight : maps.Length > 0 ? s : TapeSong.Race; if (song == TapeSong.Loud && loud.Length == 0) song = TapeSong.Fight; tape.Songs.Add(new TapeSlot(song, random.Pick(song == TapeSong.Race ? tracks : maps, used), random.Pick(loud, used))); }
            return tape;
        }
        sealed class Bag
        {
            uint state; internal Bag(int seed) { state = (uint)seed * 2654435761u + 0x9E3779B9u; if (state == 0) state = 1; for (int i = 0; i < 4; i++) Next(7); }
            internal int Next(int below) { state ^= state << 13; state ^= state >> 17; state ^= state << 5; return below <= 1 ? 0 : (int)(state % (uint)below); }
            internal string Pick(string[] from, List<string> used)
            {
                if (from == null || from.Length == 0) return null; int start = Next(from.Length); for (int i = 0; i < from.Length; i++) { string c = from[(start + i) % from.Length]; if (used.Contains(c)) continue; used.Add(c); return c; }
                string last = used.Count > 0 ? used[used.Count - 1] : null; for (int i = 0; i < from.Length; i++) { string c = from[(start + i) % from.Length]; if (c != last || from.Length == 1) { used.Add(c); return c; } } return from[start];
            }
        }

        // ---- as text: a room sends it, the wall remembers the last one

        static readonly string Letters = "RBLF";
        public string Write()
        {
            var s = new StringBuilder(); foreach (var slot in Songs) { if (s.Length > 0) s.Append(';'); s.Append(Letters[(int)slot.Song]).Append('|').Append(slot.Id); if (slot.Loud != null) s.Append('|').Append(slot.Loud); } return s.ToString();
        }
        /// <summary>Null for anything that is not a whole tape.</summary>
        public static Mixtape Read(string text)
        {
            if (string.IsNullOrEmpty(text) || text.Length > 400) return null; var tape = new Mixtape();
            foreach (var part in text.Split(';')) { var bits = part.Split('|'); int song = bits[0].Length == 1 ? Letters.IndexOf(bits[0][0]) : -1; if (song < 0 || bits.Length < 2 || bits.Length > 3 || bits[1].Length == 0 || (TapeSong)song == TapeSong.Loud != (bits.Length == 3)) return null; tape.Songs.Add(new TapeSlot((TapeSong)song, bits[1], bits.Length == 3 ? bits[2] : null)); }
            return tape.Songs.Count >= 1 && tape.Songs.Count <= MostSongs ? tape : null;
        }

        // ---- the whole thing with its standings: what the host of a room sends

        public void Save(BinaryWriter w)
        {
            w.Write(Write()); w.Write((byte)Done); w.Write((byte)Math.Min(Players.Count, MostPlayers));
            for (int i = 0; i < Players.Count && i < MostPlayers; i++)
            {
                var p = Players[i]; w.Write(p.Id); w.Write(p.Name ?? ""); w.Write((ushort)p.Total); w.Write((byte)p.Gain); w.Write((byte)p.Before); for (int k = 0; k < Done; k++) w.Write((byte)p.Places[k]);
            }
        }
        /// <summary>me: the player whose copy this is. Null for anything that does not add up; the ranks are worked out here.</summary>
        public static Mixtape Load(BinaryReader r, string me)
        {
            var tape = Read(r.ReadString()); if (tape == null) return null; tape.Alone = false; int done = r.ReadByte(), count = r.ReadByte(); if (done > tape.Songs.Count || count > MostPlayers) return null; tape.Done = done; int most = 0; for (int k = 0; k < done; k++) most += Points[0] * tape.Worth(k);
            for (int i = 0; i < count; i++)
            {
                string id = r.ReadString(), name = r.ReadString(); if (id.Length == 0 || id.Length > 64 || name.Length > 40 || tape.Find(id) != null) return null;
                var p = new TapePlayer { Id = id, Name = name, You = id == me, Total = r.ReadUInt16(), Gain = r.ReadByte(), Before = r.ReadByte() }; if (p.Total > most || p.Gain > p.Total || p.Before < 1 || p.Before > MostPlayers) return null;
                for (int k = 0; k < done; k++) p.Places.Add(Math.Min((int)r.ReadByte(), 99)); tape.Players.Add(p);
            }
            tape.Rank(); return tape;
        }
    }
}
