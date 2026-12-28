// The save file through every upgrade from the first 0.3.0 build on, and through a power cut (release criteria of the 0.3.0 spec).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using Ashfall.Integration.Playable.Progression;

static class SaveTests
{
    /// <summary>profiles/*.json are saves written by the builds of those days. Load, play an event, save, load: nothing may be lost.</summary>
    public static void Upgrades(Action<bool, string> check, ProgressionCatalog catalog, string profiles)
    {
        var files = Directory.GetFiles(profiles, "*.json"); check(files.Length >= 5, "saves of earlier builds to try: " + files.Length);
        foreach (string file in files.OrderBy(f => f))
        {
            string name = Path.GetFileNameWithoutExtension(file), root = Path.Combine(Path.GetTempPath(), "speed-upgrade-test-" + Guid.NewGuid().ToString("N"));
            try
            {
                var now = new DateTime(2027, 1, 5, 12, 0, 0, DateTimeKind.Utc); var store = new ProgressionStore(root); Directory.CreateDirectory(store.Folder); File.Copy(file, store.ProfilePath);
                var before = ProgressionJson.Obj(ProgressionJson.Parse(File.ReadAllText(file))); var p = store.Load(now); check(store.LoadedFrom == "file", name + " loads: " + store.LoadedFrom);
                long xp = ProgressionJson.Long(before, "xp", -1); check(p.Xp == xp, name + " keeps its XP: " + p.Xp);
                var open = ProgressionJson.Obj(before, "unlocked"); var ids = open == null ? new List<string>() : open.Keys.ToList();
                var s = new ProgressionService(catalog, p) { LocalNow = () => now.ToLocalTime(), UtcNow = () => now, SkinCount = w => 3 }; s.CatchUp();
                foreach (string id in ids) check(s.Profile.IsUnlocked(id), name + " keeps " + id);
                s.Award(new ProgressionEvent { Kind = ProgressionEvent.Match, Mode = "team_respawn", Finished = true, Win = true, Kills = 9, ActiveSeconds = 300 }); check(s.Profile.Xp > xp, name + " still earns"); check(store.Save(s.Profile), name + " saves");
                var q = store.Load(now); check(q.Xp == s.Profile.Xp && store.LoadedFrom == "file", name + " comes back"); Kept(before, q.Root, name, check);
            }
            finally { try { Directory.Delete(root, true); } catch (Exception) { } }
        }
    }
    /// <summary>Every field of the old file is still there, and no count went down.</summary>
    static void Kept(Dictionary<string, object> was, Dictionary<string, object> now, string path, Action<bool, string> check)
    {
        foreach (var pair in was)
        {
            object v; string at = path + "/" + pair.Key; if (!now.TryGetValue(pair.Key, out v)) { check(false, at + " is gone"); continue; }
            var old = ProgressionJson.Obj(pair.Value); if (old != null) { var next = ProgressionJson.Obj(v); check(next != null, at + " is still a table"); if (next != null) Kept(old, next, at, check); continue; }
            if (path.EndsWith("/counters", StringComparison.Ordinal)) check(ProgressionJson.Num(now, pair.Key, -1) >= ProgressionJson.Num(was, pair.Key, 0), at + " did not go down");
        }
    }

    /// <summary>A child process saves without pause and is killed at a random moment, again and again. What is there afterwards is always a whole save, never older than the last one it finished.</summary>
    public static void PowerCuts(Action<bool, string> check, string catalogPath)
    {
        string root = Path.Combine(Path.GetTempPath(), "speed-kill-test-" + Guid.NewGuid().ToString("N")); var random = new Random(7); int mid = 0; long last = 0; const int Cuts = 12;
        try
        {
            for (int i = 0; i < Cuts; i++)
            {
                var info = new ProcessStartInfo(Environment.ProcessPath) { RedirectStandardOutput = true, UseShellExecute = false }; string self = typeof(SaveTests).Assembly.Location;
                if (Path.GetFileNameWithoutExtension(Environment.ProcessPath) == "dotnet") info.ArgumentList.Add(self); info.ArgumentList.Add(catalogPath); info.ArgumentList.Add("save-forever"); info.ArgumentList.Add(root);
                long done = last; using (var child = Process.Start(info))
                {
                    string line = child.StandardOutput.ReadLine(); check(line == "go", "the saving process starts: " + line); Thread.Sleep(random.Next(15, 90)); child.Kill(); while ((line = child.StandardOutput.ReadLine()) != null) { long n; if (long.TryParse(line, out n)) done = Math.Max(done, n); }
                    child.WaitForExit();
                }
                var store = new ProgressionStore(root); if (File.Exists(store.TempPath)) mid++; var p = store.Load(DateTime.UtcNow);
                check(store.LoadedFrom == "file" || store.LoadedFrom == "tmp" || store.LoadedFrom == "bak", "cut " + i + ": a save is there (" + store.LoadedFrom + ")"); check(p.Xp >= done, "cut " + i + ": nothing finished was lost (" + p.Xp + " of " + done + ")"); last = p.Xp;
            }
            check(last > Cuts, "the process really saved: " + last); Console.WriteLine("power cuts: " + Cuts + ", in the middle of a write: " + mid + ", saves made: " + last);
        }
        finally { try { Directory.Delete(root, true); } catch (Exception) { } }
    }
    public static int SaveForever(string root)
    {
        var store = new ProgressionStore(root); var p = store.Load(DateTime.UtcNow); Console.WriteLine("go"); Console.Out.Flush(); string ballast = new string('x', 60000);
        for (; ; ) { p.Xp++; p.Root["ballast"] = ballast; if (!store.Save(p)) return 1; Console.WriteLine(p.Xp); Console.Out.Flush(); }
    }
}
