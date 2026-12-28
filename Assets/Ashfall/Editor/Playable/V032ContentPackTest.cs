#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using System.Threading;
using Ashfall.Integration.Playable;
using UnityEditor;
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// The content packs of 0.3.2 through the game's own reader: every file byte for byte, reads from many threads at once,
    /// files that stay in the app, and packs that are missing, cut off, old or renamed. Start with -contentPacks DIR.
    ///   tools/unity.sh -nographics -executeMethod Ashfall.Editor.Playable.V032ContentPackTest.Run -contentPacks DIR -packTestOutput DIR2
    /// </summary>
    public static class V032ContentPackTest
    {
        static int bad; static readonly StringBuilder report = new StringBuilder();
        static void Need(bool ok, string what) { if (!ok) bad++; report.AppendLine((ok ? "ok   " : "FAIL ") + what); Debug.Log((ok ? "ok   " : "FAIL ") + what); }

        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-packTestOutput"), folder = R23PlayableBuild.Argument("-contentPacks"); Directory.CreateDirectory(output);
            try { Test(folder); } catch (Exception e) { bad++; report.AppendLine("FAIL " + e); Debug.LogException(e); }
            report.AppendLine(bad == 0 ? "PASS" : bad + " failures"); File.WriteAllText(Path.Combine(output, "result.txt"), report.ToString()); EditorApplication.Exit(bad == 0 ? 0 : 1);
        }
        static void Again(string folder)
        {
            const BindingFlags F = BindingFlags.Static | BindingFlags.NonPublic; var type = typeof(ContentPacks);
            foreach (string field in new[] { "entries", "problem", "folder" }) type.GetField(field, F).SetValue(null, null); type.GetField("packCount", F).SetValue(null, 0);
            var args = Environment.GetCommandLineArgs(); Need(Array.IndexOf(args, "-contentPacks") >= 0, "started with -contentPacks");
            if (folder != Link) Swap = folder;
        }
        static string Swap { set { /* the folder named on the command line is a link this test points elsewhere */ System.Diagnostics.Process.Start("ln", "-sfn \"" + value + "\" \"" + Link + "\"").WaitForExit(); } }
        static string Link;
        static byte[] Wait(ContentRequest request, out string error)
        {
            request.SendWebRequest(); for (int i = 0; i < 20000 && !request.isDone; i++) Thread.Sleep(1);
            error = request.error; return request.result == UnityWebRequest.Result.Success ? request.downloadHandler.data : null;
        }
        static string Address(string name) { return new Uri(Application.streamingAssetsPath + "/PlayableR23/" + name).AbsoluteUri; }

        /// <summary>One app file with the packs in it (tools/one-file.py) instead of a folder of packs. Its pictures are made smaller for the headset, so the pack's own checksums are the measure, not the project's files.</summary>
        static bool Inside(string real) { return real.EndsWith(".apk", StringComparison.OrdinalIgnoreCase); }
        static bool Right(string real, string root, string name, byte[] data)
        {
            if (data == null) return false; if (!Inside(real)) return data.AsSpan().SequenceEqual(File.ReadAllBytes(root + name));
            const BindingFlags F = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic; var type = typeof(ContentPacks); object entry = type.GetMethod("Find", F).Invoke(null, new object[] { Address(name) });
            return (uint)type.GetMethod("Crc", F).Invoke(null, new object[] { data }) == (uint)entry.GetType().GetField("Crc", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic).GetValue(entry);
        }
        static void Test(string argument)
        {
            Link = argument; string real = Inside(argument) ? argument : Path.GetFullPath(File.ReadAllText(argument + ".real").Trim()); Again(real);
            var list = JsonUtility.FromJson<ContentPacks.PackList>(File.ReadAllText(Inside(real) ? real + ".packs.json" : Path.Combine(real, "packs.json")));
            Need(ContentPacks.Active && ContentPacks.Problem == null, "packs open: " + ContentPacks.Summary + " " + ContentPacks.Problem);
            Need(ContentPacks.Files == list.packs.Sum(p => p.files), ContentPacks.Files + " files listed");

            // Every file, eight reads in flight, compared with the project's own copy.
            string root = Application.streamingAssetsPath + "/PlayableR23/"; int same = 0, different = 0, left = 0; long bytes = 0; var clock = System.Diagnostics.Stopwatch.StartNew(); double reading = 0;
            var names = list.packs.SelectMany(p => p.folders).SelectMany(f => Directory.GetFiles(root + f, "*", SearchOption.AllDirectories)).Where(f => !f.EndsWith(".meta")).Select(f => f.Substring(root.Length).Replace('\\', '/')).ToArray();
            var open = typeof(ContentPacks).GetMethod("Find", BindingFlags.Static | BindingFlags.NonPublic);
            for (int i = 0; i < names.Length; i += 8)
            {
                var batch = names.Skip(i).Take(8).Where(n => { bool packed = open.Invoke(null, new object[] { Address(n) }) != null; if (!packed) left++; return packed; }).Select(n => (n, ContentRequest.Get(Address(n)))).ToArray();
                double start = clock.Elapsed.TotalSeconds; foreach (var b in batch) b.Item2.SendWebRequest();
                foreach (var b in batch) { string error; var data = Wait(b.Item2, out error); if (Right(real, root, b.n, data)) { same++; bytes += data.Length; } else { different++; Debug.LogError("pack file differs: " + b.n + " " + error); } b.Item2.Dispose(); }
                reading += clock.Elapsed.TotalSeconds - start;
            }
            Need(different == 0 && same == ContentPacks.Files, same + (Inside(real) ? " files read out of the app file, every checksum right, " : " files read back byte for byte, ") + (bytes >> 20) + " MB in " + reading.ToString("0.0") + " s; " + left + " desktop pictures not packed");
            Need(ContentPacks.ReadNow(root + "Maps/forge-index.json").Length > 100, "ReadNow reads a packed file"); Need(ContentPacks.ReadNow(root + "HandsWeapons/audio.json").Length > 100, "ReadNow reads a file in the app");

            // The surface the callers use.
            string why; var request = ContentRequest.Get(Address("Maps/forge-index.json")); Need(request.result != UnityWebRequest.Result.Success, "no result before it is sent"); Wait(request, out why);
            Need(request.downloadHandler.text.TrimStart().StartsWith("{") && why == null, "text of a packed file"); request.Dispose();
            request = ContentRequest.Get(Address("Maps/forge-index.json")); request.SendWebRequest(); request.Abort(); Need(request.isDone && request.result != UnityWebRequest.Result.Success && request.error != null, "an aborted read ends at once, without data"); request.Dispose();
            request = ContentRequest.Get(Address("Maps/forge-index.json")); var step = request.SendWebRequest() as IEnumerator; Need(step != null && !(step is IDisposable), "a hand driven loader cannot dispose the request through its wait"); while (step.MoveNext()) Thread.Sleep(1); Need(request.downloadHandler.data != null, "and the data is there when the wait ends"); request.Dispose();
            string picture = names.First(n => n.StartsWith("Appearance/") && n.EndsWith(".png")); var copy = ContentFile.Open(Address(picture)); step = (IEnumerator)copy.Ready; while (step.MoveNext()) Thread.Sleep(1);
            string local = copy.Url == null ? null : new Uri(copy.Url).LocalPath; Need(local != null && Right(real, root, picture, File.ReadAllBytes(local)), "a picture is copied out for the engine's decoder"); copy.Dispose(); Need(local != null && !File.Exists(local), "and removed after use");
            copy = ContentFile.Open(Address("HandsWeapons/audio.json")); Need(copy.Url == Address("HandsWeapons/audio.json"), "a file in the app passes straight through"); copy.Dispose();

            if (Inside(real)) return;
            // What can go wrong on a headset.
            string temp = Path.Combine(Path.GetTempPath(), "pack-test-" + System.Diagnostics.Process.GetCurrentProcess().Id);
            try
            {
                Action<string, Action<string>, string> broken = (what, damage, expect) =>
                {
                    if (Directory.Exists(temp)) Directory.Delete(temp, true); Directory.CreateDirectory(temp); foreach (string f in Directory.GetFiles(real)) File.Copy(f, Path.Combine(temp, Path.GetFileName(f)));
                    damage(temp); Again(temp); string problem = ContentPacks.Problem; Need(problem != null && problem.Contains(expect) && problem.Length <= 76, what + ": " + problem);
                };
                broken("a missing pack", d => File.Delete(d + "/outfits.pack"), "MISSING: OUTFITS");
                broken("a pack that was cut off", d => { using (var f = new FileStream(d + "/maps.pack", FileMode.Open)) f.SetLength(f.Length / 2); }, "MATCH: MAPS");
                broken("a pack from another version", d => { using (var f = new FileStream(d + "/outfits.pack", FileMode.Open)) { f.Position = f.Length - 3; f.WriteByte((byte)'x'); } }, "MATCH: OUTFITS");
                broken("all packs missing", d => { foreach (string f in Directory.GetFiles(d, "*.pack")) File.Delete(f); }, "MISSING: MAPS, GUNS, OUTFITS");
                broken("a damaged list", d => File.WriteAllText(d + "/packs.json", "{"), "COULD NOT BE READ");
            }
            finally { if (Directory.Exists(temp)) Directory.Delete(temp, true); Again(real); }
            Need(ContentPacks.Problem == null, "good again afterwards");
        }
    }
}
#endif
