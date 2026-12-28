#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Profiling;
using UnityEditorInternal;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// What a frame is spent on, out of a recorded profile: tools/profile.sh starts a development build with a recording and calls this.
    /// -ashfallProfiles a.raw,b.raw -ashfallProfileOut folder [-ashfallProfileSkip frames]. For each recording a table: average milliseconds and garbage a frame, by marker.
    /// </summary>
    public static class V052ProfileDump
    {
        sealed class Row { public double Self, Total, Garbage, Calls, Most; public int Frames; }
        public static void Run()
        {
            try
            {
                string outDir = R23PlayableBuild.Argument("-ashfallProfileOut"); int skip = int.Parse(R23PlayableBuild.Argument("-ashfallProfileSkip", "0"), CultureInfo.InvariantCulture); Directory.CreateDirectory(outDir);
                var kept = typeof(EditorWindow).Assembly.GetType("UnityEditorInternal.ProfilerUserSettings") ?? typeof(EditorWindow).Assembly.GetTypes().FirstOrDefault(x => x.Name == "ProfilerUserSettings"); kept?.GetProperty("frameCount", System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic)?.SetValue(null, 2000);
                foreach (string file in R23PlayableBuild.Argument("-ashfallProfiles").Split(','))
                {
                    ProfilerDriver.ClearAllFrames(); if (!ProfilerDriver.LoadProfile(file, false)) { Debug.LogError("PROFILE cannot read " + file); continue; }
                    int first = ProfilerDriver.firstFrameIndex + skip, last = ProfilerDriver.lastFrameIndex; var text = new StringBuilder(); string name = Path.GetFileNameWithoutExtension(file);
                    text.AppendLine(name + ": frames " + first + " to " + last);
                    foreach (string thread in new[] { "Main Thread", "Render Thread" }) Dump(text, thread, first, last);
                    File.WriteAllText(Path.Combine(outDir, name + ".txt"), text.ToString()); Debug.Log("PROFILE " + name + " " + (last - first + 1) + " frames");
                }
                EditorApplication.Exit(0);
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(2); }
        }
        static int Thread(int frame, string wanted)
        {
            for (int i = 0; i < 200; i++) using (var raw = ProfilerDriver.GetRawFrameDataView(frame, i)) { if (raw == null || !raw.valid) return -1; if (raw.threadName == wanted) return i; }
            return -1;
        }
        static void Dump(StringBuilder text, string thread, int first, int last)
        {
            var self = new Dictionary<string, Row>(); var paths = new Dictionary<string, Row>(); int frames = 0; double all = 0, garbage = 0; var ids = new List<int>(); var times = new List<double>();
            for (int f = first; f <= last; f++)
            {
                int index = Thread(f, thread); if (index < 0) continue;
                using (var view = ProfilerDriver.GetHierarchyFrameDataView(f, index, HierarchyFrameDataView.ViewModes.MergeSamplesWithTheSameName, HierarchyFrameDataView.columnDontSort, false))
                {
                    if (view == null || !view.valid) continue; frames++; double ms = view.GetItemColumnDataAsDouble(view.GetRootItemID(), HierarchyFrameDataView.columnTotalTime); all += ms; times.Add(ms);
                    garbage += view.GetItemColumnDataAsDouble(view.GetRootItemID(), HierarchyFrameDataView.columnGcMemory); Walk(view, view.GetRootItemID(), "", 0, self, paths, f);
                }
            }
            if (frames == 0) { text.AppendLine("== " + thread + ": nothing"); return; }
            times.Sort(); text.AppendLine().AppendLine("== " + thread + ": " + frames + " frames, " + N(all / frames) + " ms a frame (middle " + N(times[times.Count / 2]) + ", slowest hundredth from " + N(times[(int)(times.Count * .99)]) + "), garbage " + N(garbage / frames / 1024) + " KB a frame");
            text.AppendLine("-- by marker: own ms a frame | whole ms | calls | garbage B | most in one frame ms");
            foreach (var r in self.OrderByDescending(p => p.Value.Self).Take(110)) text.AppendLine(Line(r, frames));
            text.AppendLine("-- garbage by marker"); foreach (var r in self.Where(p => p.Value.Garbage > 0).OrderByDescending(p => p.Value.Garbage).Take(40)) text.AppendLine(Line(r, frames));
            text.AppendLine("-- garbage by place"); foreach (var r in paths.Where(p => p.Value.Garbage / frames >= 24).OrderByDescending(p => p.Value.Garbage).Take(90)) text.AppendLine((r.Value.Garbage / frames).ToString("0", CultureInfo.InvariantCulture).PadLeft(8) + "  " + string.Join(" > ", r.Key.Split(new[] { " > " }, StringSplitOptions.None).Reverse().Take(5).Reverse()));
            text.AppendLine("-- tree, whole ms, from .01 ms"); foreach (var r in paths.Where(p => p.Value.Total / frames >= .01).OrderBy(p => p.Key, StringComparer.Ordinal)) text.AppendLine(Line(r, frames));
        }
        static string N(double v) { return v.ToString("0.000", CultureInfo.InvariantCulture); }
        static string Line(KeyValuePair<string, Row> r, int frames) { var v = r.Value; return N(v.Self / frames).PadLeft(8) + N(v.Total / frames).PadLeft(9) + (v.Calls / frames).ToString("0.0", CultureInfo.InvariantCulture).PadLeft(8) + (v.Garbage / frames).ToString("0", CultureInfo.InvariantCulture).PadLeft(8) + N(v.Most).PadLeft(9) + "  " + r.Key; }
        static void Walk(HierarchyFrameDataView view, int id, string path, int depth, Dictionary<string, Row> self, Dictionary<string, Row> paths, int frame)
        {
            var children = new List<int>(); view.GetItemChildren(id, children);
            foreach (int child in children)
            {
                string name = view.GetItemName(child); double own = view.GetItemColumnDataAsDouble(child, HierarchyFrameDataView.columnSelfTime), whole = view.GetItemColumnDataAsDouble(child, HierarchyFrameDataView.columnTotalTime), waste = view.GetItemColumnDataAsDouble(child, HierarchyFrameDataView.columnGcMemory), calls = view.GetItemColumnDataAsDouble(child, HierarchyFrameDataView.columnCalls);
                var grand = new List<int>(); view.GetItemChildren(child, grand); foreach (int g in grand) if (view.GetItemName(g) != "GC.Alloc") waste -= view.GetItemColumnDataAsDouble(g, HierarchyFrameDataView.columnGcMemory); if (name == "GC.Alloc") waste = 0; // whoever asked for the memory carries it
                Add(self, name, own, whole, waste, calls); string here = path.Length == 0 ? name : path + " > " + name; if (depth < 9 || waste > 0) Add(paths, here, own, whole, waste, calls); Walk(view, child, here, depth + 1, self, paths, frame);
            }
        }
        static void Add(Dictionary<string, Row> to, string key, double own, double whole, double waste, double calls) { Row r; if (!to.TryGetValue(key, out r)) to[key] = r = new Row(); r.Self += own; r.Total += whole; r.Garbage += Math.Max(0, waste); r.Calls += calls; r.Frames++; r.Most = Math.Max(r.Most, whole); }
    }
}
#endif
