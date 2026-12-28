using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Speed;

static class MixtapeTests
{
    internal static void Run(Action<bool, string> check)
    {
        string[] tracks = { "soundhole", "ghost_train", "tape_deck" }, maps = { "forge:screamline", "forge:amp-sky", "forge:no-vacancy", "forge:backstage" }, loud = { "katanas", "low_gravity", "glass" };
        var kinds = new HashSet<TapeSong>();
        for (int seed = 0; seed < 400; seed++) foreach (int n in new[] { 3, 5 })
        {
            var t = Mixtape.Shuffle(seed, n, tracks, maps, loud); check(t.Songs.Count == n, "tape has " + n + " songs"); var seen = new HashSet<string>(); int races = 0;
            for (int i = 0; i < n; i++)
            {
                var s = t.Songs[i]; kinds.Add(s.Song); check(i == 0 || t.Songs[i - 1].Song != s.Song, "never the same song twice in a row"); if (s.Song == TapeSong.Race) races++;
                check(Array.IndexOf(s.Song == TapeSong.Race ? tracks : maps, s.Id) >= 0, "place fits the song"); check(seen.Add(s.Id), "no place twice"); check((s.Song == TapeSong.Loud) == (s.Loud != null), "only loud songs carry a rule");
            }
            check(races >= 1 && races < n, "a tape races and fights"); var back = Mixtape.Read(t.Write()); check(back != null && back.Write() == t.Write(), "a tape survives being sent");
            check(Mixtape.Shuffle(seed, n, tracks, maps, loud).Write() == t.Write(), "same seed, same tape");
        }
        check(kinds.Count == 4, "every kind of song turns up");
        var one = Mixtape.Shuffle(3, 5, new[] { "soundhole" }, new[] { "forge:screamline" }, new string[0]); check(one.Songs.Count == 5 && one.Songs.TrueForAll(s => s.Id != null && s.Song != TapeSong.Loud), "a new player with one track and one map still gets a tape");
        foreach (string bad in new[] { null, "", "X|a", "R", "R|", "L|forge:x", "R|a|b", "R|a;R|a;R|a;R|a;R|a;R|a" }) check(Mixtape.Read(bad) == null, "refuses " + bad);

        var tape = Mixtape.Shuffle(1, 3, tracks, maps, loud); tape.Join("player", "YOU", true); foreach (string n in new[] { "TREBLE", "BASS", "ALTO" }) tape.Join(n, n);
        Func<string, Dictionary<string, int>> places = text => { var d = new Dictionary<string, int>(); foreach (var p in text.Split(' ')) { var b = p.Split('='); d[b[0]] = int.Parse(b[1]); } return d; };
        tape.Book(places("player=2 TREBLE=1 BASS=3 ALTO=4")); check(tape.Find("player").Total == 8 && tape.Find("TREBLE").Total == 10 && tape.Find("ALTO").Total == 5, "10, 8, 6, 5"); check(tape.Find("player").Rank == 2 && !tape.Over, "second after one song");
        tape.Book(places("player=1 TREBLE=2 BASS=3")); check(tape.Find("player").Total == 18 && tape.Find("TREBLE").Total == 18, "level"); check(tape.Table()[0].You && tape.Find("player").Before == 2, "level on points: the last song decides"); check(tape.Find("ALTO").Gain == 0 && tape.Find("ALTO").Places[1] == 0, "whoever left gets nothing");
        check(tape.Left == 20, "the last one is worth 20"); tape.Book(places("player=3 TREBLE=4 BASS=1 ALTO=2")); check(tape.Find("BASS").Total == 6 + 6 + 20, "the last song counts double"); check(tape.Over && tape.Champion.Name == "BASS", "nobody is out of it: BASS wins from third"); int had = tape.Find("BASS").Total; tape.Book(places("BASS=1")); check(tape.Find("BASS").Total == had, "a finished tape stays finished");
        // A room sends the whole sheet: the copy of every member shows the same table, with that member as "you".
        var room = Mixtape.Shuffle(5, 3, tracks, maps, loud); room.Alone = false; foreach (string n in new[] { "host", "guest", "botmove/0" }) room.Join(n, n.ToUpperInvariant()); room.Book(places("host=2 guest=1 botmove/0=3")); room.Book(places("host=1 guest=2 botmove/0=3"));
        room.Join("late", "LATE"); check(room.Find("late").Rank == 4 && room.Find("late").Places.Count == 2, "somebody who comes late starts at the bottom");
        Func<Mixtape, string, Mixtape> send = (from, me) => { using (var m = new System.IO.MemoryStream()) { from.Save(new System.IO.BinaryWriter(m)); m.Position = 0; return Mixtape.Load(new System.IO.BinaryReader(m), me); } }; Func<Mixtape, string> read = t => { string s = t.Write() + t.Done; foreach (var p in t.Table()) s += "/" + p.Id + p.Total + "+" + p.Gain + " " + p.Before + ">" + p.Rank + ":" + string.Join(",", p.Places); return s; };
        foreach (string me in new[] { "host", "guest", "late" }) { var copy = send(room, me); check(copy != null && read(copy) == read(room) && copy.Find(me).You && copy.Find("botmove/0").You == false, "the sheet of " + me); }
        check(room.Find("host").Total == 18 && room.Find("guest").Total == 18 && room.Table()[0].Id == "host" && send(room, "guest").Table()[0].Id == "host", "level: everybody sees the same leader");
        using (var m = new System.IO.MemoryStream()) { room.Save(new System.IO.BinaryWriter(m)); var bytes = m.ToArray(); int refused = 0; for (int cut = 0; cut < bytes.Length; cut++) { try { if (Mixtape.Load(new System.IO.BinaryReader(new System.IO.MemoryStream(bytes, 0, cut)), "x") == null) refused++; } catch (System.IO.EndOfStreamException) { refused++; } } check(refused == bytes.Length, "half a sheet is no sheet"); }
        check(Mixtape.PointsFor(9) == 1 && Mixtape.PointsFor(0) == 0, "eighth and later get one");
    }
}
