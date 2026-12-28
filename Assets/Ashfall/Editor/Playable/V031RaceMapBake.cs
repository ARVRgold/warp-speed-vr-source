#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.1: the race tracks as the map sheet shows them, from above at a slant (a roller coaster drawn on a park map), so that a track that
    /// flies over itself never hides itself. Writes per track DIR/raw/track-ID.color.png, .shape.bin and .json (the view, the line, gold, hazards);
    /// tools/map-prints/print.py makes the prints and prints.json from them.
    /// Run: -executeMethod Ashfall.Editor.Playable.V031RaceMapBake.Run -raceMapOutput DIR [-raceMapOnly id,id]
    /// </summary>
    [InitializeOnLoad]
    public static class V031RaceMapBake
    {
        [Serializable] sealed class Raw { public string id; public float yaw, pitch, length, left, bottom, right, top; public int width, height; public float[] line, golds, hazards; }
        // Which way the sheet looks at each track: degrees around, degrees down. Chosen so that the ribbon fills the sheet and hides itself least (tools/map-prints/view.py).
        static readonly Dictionary<string, Vector2> Views = new Dictionary<string, Vector2>
        {
            { "soundhole", new Vector2(100, 50) }, { "tape-deck", new Vector2(130, 50) }, { "ghost-train", new Vector2(70, 38) }, { "underpass", new Vector2(270, 50) },
            { "scrapheap", new Vector2(105, 50) }, { "static", new Vector2(240, 50) }, { "sunken-cost", new Vector2(300, 44) }, { "conga-line", new Vector2(250, 38) }, { "knight-shift", new Vector2(165, 38) }, { "star-jar", new Vector2(150, 50) }, { "windfall", new Vector2(270, 44) }, { "ceasefire", new Vector2(155, 44) },
        };
        /// <summary>Sheet width over height.</summary>
        public const float Aspect = 1.5f;
        const int Wide = 2048; const string Key = "WarpSpeed.V031RaceMapBake";
        static IEnumerator work; static float deadline; static int lastFrame = -1;

        static V031RaceMapBake() { EditorApplication.playModeStateChanged += Changed; }
        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-raceMapOutput"); if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-raceMapOutput DIR required");
            Directory.CreateDirectory(output); foreach (var f in new[] { "success.txt", "error.txt" }) if (File.Exists(Path.Combine(output, f))) File.Delete(Path.Combine(output, f));
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); R23PlayableBuild.Xr().InitManagerOnStart = false; SessionState.SetString(Key, output); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, ""); if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode) { deadline = Time.realtimeSinceStartup + 900; work = Bake(output); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode) { EditorApplication.update -= Pump; SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(File.Exists(Path.Combine(output, "success.txt")) ? 0 : 2); }
        }
        static void Pump()
        {
            string output = SessionState.GetString(Key, "");
            try
            {
                if (Time.realtimeSinceStartup > deadline) throw new Exception("900 second bake deadline");
                if (Time.frameCount == lastFrame) return; lastFrame = Time.frameCount;
                if (work != null && !work.MoveNext()) { work = null; EditorApplication.isPlaying = false; }
            }
            catch (Exception e) { File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString()); Debug.LogException(e); work = null; EditorApplication.isPlaying = false; }
        }

        static IEnumerator Bake(string output)
        {
            SkyjackTest.LoadCourses();
            string only = R23PlayableBuild.Argument("-raceMapOnly", ""); var wanted = string.IsNullOrEmpty(only) ? null : new HashSet<string>(only.Split(','));
            string raw = Path.Combine(output, "raw"); Directory.CreateDirectory(raw);
            var view = new GameObject("Bake view camera").AddComponent<Camera>(); view.enabled = false; var parent = new GameObject("Bake").transform; int done = 0;
            foreach (var id in SkyjackMapBench.Ids())
            {
                if (wanted != null && !wanted.Contains(id)) continue;
                var bench = SkyjackMapBench.Load(id, parent, view);
                while (!bench.Ready) { if (bench.Failure != null) throw new Exception(id + ": " + bench.Failure); yield return null; }
                for (int i = 0; i < 4; i++) yield return null;
                One(id, bench, raw); done++;
                bench.Drop(); yield return null; yield return null;
            }
            File.WriteAllText(Path.Combine(output, "success.txt"), done + " tracks\n");
        }

        static readonly string[] Lid = { "cloud", "belly", "flash", "flat" };
        static void One(string id, SkyjackMapBench bench, string raw)
        {
            var root = bench.Root; Vector2 v; if (!Views.TryGetValue(id, out v)) v = new Vector2(120, 50);
            string over = R23PlayableBuild.Argument("-raceMapView", ""); if (over.Length > 0) { var q = over.Split(':'); if (q[0] == id) v = new Vector2(float.Parse(q[1]), float.Parse(q[2])); }
            var look = Quaternion.Euler(v.y, v.x, 0); Vector3 right = look * Vector3.right, up = look * Vector3.up, ahead = look * Vector3.forward;
            var line = bench.Line(4); float x0 = float.MaxValue, x1 = float.MinValue, y0 = float.MaxValue, y1 = float.MinValue;
            for (int i = 0; i < line.Length; i += 3) { var p = new Vector3(line[i], line[i + 1], line[i + 2]); float x = Vector3.Dot(p, right), y = Vector3.Dot(p, up); x0 = Mathf.Min(x0, x); x1 = Mathf.Max(x1, x); y0 = Mathf.Min(y0, y); y1 = Mathf.Max(y1, y); }
            // The ribbon takes 88 % of the width, or 80 % of the height; the rest is scenery, the name and the torn edge.
            float width = Mathf.Max((x1 - x0) / .88f, (y1 - y0) / .80f * Aspect), height = width / Aspect; var c = new Vector2((x0 + x1) * .5f, (y0 + y1) * .5f);
            var log = new List<string> { id + " view " + v + " " + width.ToString("0") + " x " + height.ToString("0") + " m; undressed " + string.Join(",", new HashSet<string>(bench.Undress())) };
            foreach (var b in root.GetComponentsInChildren<MonoBehaviour>(true)) if (b.GetType().Name == "R27ForgeRuntime") b.enabled = false;
            var all = root.GetComponentsInChildren<Renderer>(); var names = new List<string>();
            foreach (var r in all) if (r.forceRenderingOff) r.forceRenderingOff = false;
            foreach (var r in all)
            {
                // A sky dome or a painted horizon closes over the track: not part of a map.
                var b = r.bounds; if (b.size.y > 260 && Mathf.Max(b.size.x, b.size.z) > 1500) { r.enabled = false; names.Add("SKY " + r.name + " " + b.size); }
            }
            // STATIC lies under a lid of cloud: a map lifts it off, with the cloud's black rims.
            if (id.StartsWith("static", StringComparison.Ordinal)) foreach (var r in all) if (r.enabled && r.sharedMaterial != null && Array.IndexOf(Lid, r.sharedMaterial.name) >= 0) { r.enabled = false; names.Add("LID " + r.name); }
            V031RaceMapShots.HideGlows(all, names); log.Add("hidden: " + string.Join(", ", names));
            foreach (var r in all) if (r.enabled && r.bounds.size.magnitude > 900) log.Add("big: " + r.name + " " + r.bounds.center + " " + r.bounds.size + " " + (r.sharedMaterial == null ? "" : r.sharedMaterial.name + " " + r.sharedMaterial.shader.name));
            var eye = root.position + right * c.x + up * c.y - ahead * (3000 - Vector3.Dot(ahead, new Vector3(line[0], line[1], line[2])));
            int h = Mathf.RoundToInt(Wide / Aspect); V031RaceMapShots.Take(Path.Combine(raw, "track-" + id), root, all, eye, look, width, height, 6000, Wide, h);
            File.WriteAllText(Path.Combine(raw, "track-" + id + ".json"), JsonUtility.ToJson(new Raw { id = id, yaw = v.x, pitch = v.y, length = bench.Length, left = c.x - width * .5f, right = c.x + width * .5f, bottom = c.y - height * .5f, top = c.y + height * .5f, width = Wide, height = h, line = line, golds = bench.Golds(), hazards = bench.Hazards() }));
            File.WriteAllLines(Path.Combine(raw, "track-" + id + ".log"), log); Debug.Log("RACE MAP " + string.Join("\n", log));
        }
    }
}
#endif
