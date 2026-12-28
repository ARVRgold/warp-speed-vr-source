using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Safety;

static class SafetyTests
{
    static int checks, failed; static readonly DateTime Now = new DateTime(2026, 12, 23, 20, 15, 30, DateTimeKind.Utc);
    static void Check(bool ok, string what) { checks++; if (!ok) { failed++; Console.WriteLine("FAIL " + what); } }
    static string Id(int n) { return "player-" + n.ToString("0000"); }
    static SafetyReport Report(int n, SafetyReason why = SafetyReason.Threats, string room = "ABC123")
    {
        return new SafetyReport { Id = Guid.NewGuid().ToString("N"), When = Now, Reason = why, ReporterId = "local-0123456789abcdef", ReporterName = "Me", ReportedId = Id(n), ReportedName = "Them " + n, Room = room, PublicRoom = true, Map = "forge:hull", Mode = "TEAM DEATHMATCH", Build = "0.3.2" };
    }
    static void InFolder(Action<string> test) { string root = Path.Combine(Path.GetTempPath(), "speed-safety-" + Guid.NewGuid().ToString("N")); try { test(root); } finally { try { Directory.Delete(root, true); } catch (Exception) { } } }

    static int Main()
    {
        Ids(); Names(); InFolder(Blocks); InFolder(People); InFolder(Outbox); InFolder(Damage); InFolder(PowerCut); Delivery();
        Console.WriteLine((failed == 0 ? "PASS " : "FAILED " + failed + " of ") + checks + " checks"); return failed == 0 ? 0 : 1;
    }

    static void Ids()
    {
        foreach (string good in new[] { "local-0123456789abcdef0123456789abcdef", "aB3dE6gH9jK2mN5pQ8sT1vW4yZ7_", new string('x', 64) }) Check(SafetyRules.ValidId(good), "a good id: " + good);
        foreach (string bad in new[] { null, "", "short", new string('x', 65), "has space 123", "umlaut-äöü-123", "slash/../../up", "<b>tag</b>12", "line\nbreak-12", "quote\"1234567" }) Check(!SafetyRules.ValidId(bad), "a bad id: " + bad);
        string a = SafetyRules.NewLocalId(), b = SafetyRules.NewLocalId(); Check(a != b && SafetyRules.ValidId(a) && a.StartsWith("local-"), "new ids differ and are valid");
        Check(SafetyRules.CopyId(a, 0) == a && SafetyRules.CopyId(a, 1) == a + "-2" && SafetyRules.CopyId(a, 2) == a + "-3", "the second game on one PC gets another id");
        string full = new string('x', 64); Check(SafetyRules.ValidId(SafetyRules.CopyId(full, 1)) && SafetyRules.CopyId(full, 1) != full, "also when the id has the full length");
    }
    static void Names()
    {
        Check(SafetyRules.Name("  Ann\n\u0007a ") == "Anna", "control characters go"); Check(SafetyRules.Name("") == "PLAYER" && SafetyRules.Name(null) == "PLAYER" && SafetyRules.Name("\u0001") == "PLAYER", "never empty");
        Check(SafetyRules.Name(new string('a', 40)).Length == 24, "24 at most"); Check(SafetyRules.Name("x\uD83D") == "x" && SafetyRules.Name("\uDE00x") == "x", "no half characters"); Check(SafetyRules.Name("A\uD83D\uDE00B") == "A\uD83D\uDE00B", "whole ones stay");
        Check(SafetyRules.Name(new string('a', 23) + "\uD83D\uDE00") == new string('a', 23), "a pair that does not fit is dropped whole"); Check(SafetyRules.Name("Zoë 世界") == "Zoë 世界", "other alphabets stay");
        Check(SafetyRules.Ago(Now.AddSeconds(-20), Now) == "JUST NOW" && SafetyRules.Ago(Now.AddMinutes(-12), Now) == "12 MIN AGO" && SafetyRules.Ago(Now.AddHours(-1), Now) == "1 HOUR AGO" && SafetyRules.Ago(Now.AddHours(-30), Now) == "YESTERDAY" && SafetyRules.Ago(Now.AddDays(-5), Now) == "5 DAYS AGO" && SafetyRules.Ago(Now.AddDays(3), Now) == "JUST NOW", "how long ago");
    }
    static void Blocks(string root)
    {
        var book = new SafetyBook(root, Now); Check(book.Blocked.Count == 0 && !book.IsBlocked(Id(1)) && !book.IsBlocked(null) && book.SetAside == 0, "a new book is empty"); int r = book.Revision;
        Check(book.Block(Id(1), "Rude\n One", Now) && book.IsBlocked(Id(1)) && book.Revision > r, "block"); r = book.Revision; Check(book.Block(Id(1), "Again", Now) && book.Blocked.Count == 1 && book.Revision == r, "twice is once"); Check(!book.Block("bad id", "x", Now), "no id, no block"); book.Block(Id(2), "Two", Now);
        var again = new SafetyBook(root, Now); Check(again.IsBlocked(Id(1)) && again.IsBlocked(Id(2)) && !again.IsBlocked(Id(3)) && again.Blocked[0].Id == Id(2) && again.Blocked[1].Name == "Rude One", "blocks last, newest first"); Check(again.Unblock(Id(1)) && !again.Unblock(Id(1)) && !again.IsBlocked(Id(1)), "unblock"); Check(!new SafetyBook(root, Now).IsBlocked(Id(1)), "unblock lasts");
        for (int i = 10; again.Blocked.Count < SafetyRules.MostBlocked; i++) again.Block(Id(i), "n", Now); Check(!again.Block(Id(9999), "late", Now) && !again.IsBlocked(Id(9999)) && again.IsBlocked(Id(2)), "a full list refuses and keeps the old ones"); Check(new SafetyBook(root, Now).Blocked.Count == 500, "500 load again");
        var memory = new SafetyBook(null, Now); Check(memory.Block(Id(1), "x", Now) && memory.IsBlocked(Id(1)) && memory.LastError == null, "without a folder it lives in memory");
    }
    static void People(string root)
    {
        var book = new SafetyBook(root, Now); for (int i = 0; i < 25; i++) book.Meet(Id(i), "P" + i, Now.AddMinutes(i)); Check(book.Recent.Count == 20 && book.Recent[0].Id == Id(24) && book.Recent[19].Id == Id(5), "the last twenty, newest first");
        book.Meet(Id(10), "Renamed", Now.AddMinutes(30)); Check(book.Recent.Count == 20 && book.Recent[0].Name == "Renamed" && book.Recent.Count(p => p.Id == Id(10)) == 1, "met again: once, on top, new name"); book.Meet("no", "x", Now); Check(book.Recent.Count == 20, "no id, no entry");
        string file = Path.Combine(root, "safety", "recent.json"); File.Delete(file); book.Meet(Id(10), "Renamed", Now.AddMinutes(30).AddSeconds(20)); Check(!File.Exists(file), "no write every second"); book.Meet(Id(10), "Renamed", Now.AddMinutes(32)); Check(File.Exists(file), "a write after a minute");
        var again = new SafetyBook(root, Now); Check(again.Recent.Count == 20 && again.Recent[0].Name == "Renamed" && again.Recent[0].When == Now.AddMinutes(32), "people last");
    }
    static void Outbox(string root)
    {
        var book = new SafetyBook(root, Now); var r = Report(1); Check(book.Add(r) == SafetyFiled.Filed, "filed"); Check(book.Add(Report(1)) == SafetyFiled.Already, "the same again counts once"); Check(book.Add(Report(1, SafetyReason.Cheating)) == SafetyFiled.Filed && book.Add(Report(1, SafetyReason.Threats, "OTHER")) == SafetyFiled.Filed, "another reason or room is another report");
        var me = Report(1); me.ReportedId = me.ReporterId; Check(book.Add(me) == SafetyFiled.Refused, "nobody reports themselves"); var odd = Report(1); odd.ReportedId = "x"; Check(book.Add(odd) == SafetyFiled.Refused, "no id, no report");
        var d = ProgressionJson.Obj(ProgressionJson.Parse(ProgressionJson.Write(r.Save()))); Check(string.Join(",", d.Keys) == "id,utc,reason,reporterId,reporterName,reportedId,reportedName,room,publicRoom,map,mode,build", "these fields and nothing else: " + string.Join(",", d.Keys));
        var same = SafetyReport.Read(d); Check(same != null && same.Id == r.Id && same.When == Now && same.Reason == r.Reason && same.ReportedName == r.ReportedName && same.PublicRoom && same.Map == r.Map && same.Mode == r.Mode && same.Build == r.Build && same.Room == r.Room, "reads back"); Check(r.Key.Length <= 50 && r.Key.All(c => char.IsLetterOrDigit(c) && c < 128 || c == '_'), "a key the service takes: " + r.Key);
        foreach (SafetyReason why in Enum.GetValues(typeof(SafetyReason))) Check(SafetyReport.Read(Report(3, why).Save()).Reason == why, "reason " + why);
        var again = new SafetyBook(root, Now); Check(again.Waiting.Count == 3 && again.Waiting[0].Id == r.Id, "waiting reports last"); again.Accepted(r.Id); Check(new SafetyBook(root, Now).Waiting.Count == 2, "an accepted one is gone for good"); Check(again.Add(Report(1)) == SafetyFiled.Already, "and is not sent twice in one evening");
        for (int i = 100; again.Waiting.Count < 50; i++) again.Add(Report(i)); string oldest = again.Waiting[0].Id; Check(again.Add(Report(999)) == SafetyFiled.Full && again.Waiting[0].Id == oldest && again.Waiting.Count == 50, "a full outbox refuses and loses nothing");
    }
    static void Damage(string root)
    {
        string dir = Path.Combine(root, "safety"); Directory.CreateDirectory(dir); var good = Report(1);
        foreach (string text in new[] { "", "{", "null", "[]", "{\"rows\":7}", "\0\0\0\0", "{\"version\":1,\"rows\":[" })
        {
            foreach (string f in Directory.GetFiles(dir)) File.Delete(f); foreach (string n in new[] { "blocked", "recent", "outbox" }) File.WriteAllText(Path.Combine(dir, n + ".json"), text);
            var b = new SafetyBook(root, Now); Check(b.Blocked.Count == 0 && b.Recent.Count == 0 && b.Waiting.Count == 0 && b.SetAside == 3, "damaged text starts empty: " + text.Replace('\0', '0')); var kept = Directory.GetFiles(dir, "blocked.damaged-*"); Check(kept.Length == 1 && File.ReadAllText(kept[0]) == text, "and is kept aside"); Check(b.Block(Id(1), "x", Now) && new SafetyBook(root, Now).IsBlocked(Id(1)) && new SafetyBook(root, Now).SetAside == 0, "the next save is whole");
        }
        foreach (string f in Directory.GetFiles(dir)) File.Delete(f); var rows = new List<object> { new SafetyBook(null, Now), 5d, good.Save(), new Dictionary<string, object> { { "id", "../../x" } } }; rows.RemoveAt(0); File.WriteAllText(Path.Combine(dir, "outbox.json"), ProgressionJson.Write(new Dictionary<string, object> { { "rows", rows } }));
        var c = new SafetyBook(root, Now); Check(c.Waiting.Count == 1 && c.Waiting[0].Id == good.Id && c.SetAside == 1, "readable reports survive damaged neighbors");
        // The folder is a file: nothing can be saved, the game goes on.
        string blocker = Path.Combine(root, "asfile"); Directory.CreateDirectory(blocker); File.WriteAllText(Path.Combine(blocker, "safety"), "x"); var stuck = new SafetyBook(blocker, Now); Check(stuck.Block(Id(1), "x", Now) && stuck.IsBlocked(Id(1)) && stuck.LastError != null, "a folder that cannot be written: blocks work for the session");
    }
    static void PowerCut(string root)
    {
        var book = new SafetyBook(root, Now); book.Block(Id(1), "x", Now); string path = Path.Combine(root, "safety", "blocked.json"); File.Move(path, path + ".tmp"); Check(new SafetyBook(root, Now).IsBlocked(Id(1)), "stopped between delete and rename: the new text counts");
        book.Block(Id(2), "y", Now); File.WriteAllText(path + ".tmp", "{\"ro"); var again = new SafetyBook(root, Now); Check(again.IsBlocked(Id(1)) && again.IsBlocked(Id(2)) && again.SetAside == 0, "stopped while writing: the old text counts");
    }

    sealed class Sink : IReportSink { public readonly List<SafetyReport> Got = new List<SafetyReport>(); public readonly List<Action<bool>> Open = new List<Action<bool>>(); public string Mode = "yes"; public int Asked; public void Send(SafetyReport r, Action<bool> answer) { Asked++; if (Mode == "throw") throw new InvalidOperationException(); if (Mode == "later") { Got.Add(r); Open.Add(answer); return; } if (Mode == "yes") Got.Add(r); answer(Mode == "yes"); } }
    sealed class Picky : IReportSink { public string Bad; public void Send(SafetyReport r, Action<bool> answer) { answer(r.Id != Bad); } }
    static void Delivery()
    {
        var book = new SafetyBook(null, Now); var sink = new Sink(); var post = new SafetyPost(book, sink); post.Tick(0); post.Wake(); post.Tick(1); Check(sink.Asked == 0, "nothing to send, nobody asked");
        for (int i = 0; i < 3; i++) book.Add(Report(i)); post.Tick(2); Check(sink.Asked == 0, "no reason, no try"); post.Wake(); post.Tick(3); Check(sink.Got.Count == 3 && book.Waiting.Count == 0 && post.Accepted == 3 && post.Rounds == 1, "one round empties the outbox, oldest first");
        sink.Mode = "no"; book.Add(Report(10)); book.Add(Report(11)); post.Wake(); post.Tick(30); Check(sink.Asked == 3, "not twice in a minute"); post.Tick(63.5); Check(sink.Asked == 4 && book.Waiting.Count == 2, "after the minute: a refusal ends the round, nothing is lost"); for (double t = 64; t < 400; t++) post.Tick(t); Check(sink.Asked == 4, "and waits for the next reason");
        sink.Mode = "throw"; post.Wake(); post.Tick(401); Check(book.Waiting.Count == 2 && !post.Busy, "a sink that throws loses nothing"); for (int i = 0; i < 100; i++) { post.Wake(); post.Tick(402 + i * .5); } Check(sink.Asked == 5, "a hundred wakes in a minute: no try");
        sink.Mode = "later"; post.Wake(); post.Tick(500); Check(post.Busy && sink.Asked == 6, "asked"); post.Tick(520); Check(sink.Asked == 6, "one at a time"); post.Tick(546); Check(!post.Busy && book.Waiting.Count == 2, "no answer in 45 seconds: given up, kept"); var late = sink.Open[0]; late(true); Check(book.Waiting.Count == 1 && sink.Asked == 6, "a late yes still counts and starts nothing"); late(true); Check(book.Waiting.Count == 1, "twice yes is once");
        var two = new SafetyBook(null, Now); var bad = Report(70); two.Add(bad); for (int i = 71; i < 75; i++) two.Add(Report(i)); var picky = new Picky { Bad = bad.Id }; var slow = new SafetyPost(two, picky); for (int i = 0; i < 3; i++) { slow.Wake(); slow.Tick(i * 61); } Check(two.Waiting.Count == 1 && two.Waiting[0].Id == bad.Id, "one report the service refuses does not hold up the others");
        post.Wake(); post.Tick(700); for (int i = 12; i < 40; i++) book.Add(Report(i)); double clock = 700; while (post.Busy && clock < 900) { clock += 3; post.Tick(clock); sink.Open[sink.Open.Count - 1](true); } Check(book.Waiting.Count == 0 && clock > 760, "a long round is not cut off by the clock");
    }
}
