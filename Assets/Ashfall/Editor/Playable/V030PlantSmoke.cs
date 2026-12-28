#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Text;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Unity.Profiling;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// The running record plant of HOT WAX (Speed/Plant/SpeedPlant.cs): starts a match there, lets it run, takes pictures at chosen moments
    /// of the bar and along the rail, shoots a record, and measures cost, garbage and draw calls.
    ///   tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V030PlantSmoke.Run -plantOutput &lt;dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V030PlantSmoke
    {
        const string Key = "Speed.V030PlantSmoke", MapId = "forge:hot-wax"; const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
        static IEnumerator running; static readonly StringBuilder report = new StringBuilder(); static string Out { get { return SessionState.GetString(Key, "."); } }
        static V030PlantSmoke() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false; string output = R23PlayableBuild.Argument("-plantOutput"); if (string.IsNullOrEmpty(output)) throw new Exception("-plantOutput <dir> required");
            Directory.CreateDirectory(output); SessionState.SetString(Key, output); SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return; if (state == PlayModeStateChange.EnteredPlayMode) { running = Exercise(); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode) { EditorApplication.update -= Pump; running = null; SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2); }
        }
        static void Pump() { if (running == null) return; bool more; try { more = running.MoveNext(); } catch (Exception e) { Debug.LogException(e); Finish(false, "exception: " + e.Message); return; } if (!more) running = null; }
        static void Note(string line) { report.AppendLine(line); Debug.Log("PLANT " + line); }
        static void Finish(bool pass, string why) { Note((pass ? "PASS " : "FAIL ") + why); try { File.WriteAllText(Path.Combine(Out, "result.txt"), report.ToString()); } catch (Exception) { } SessionState.SetBool(Key + ".pass", pass); running = null; EditorApplication.isPlaying = false; }

        static Camera Eye(R23PlayableLoop loop, Vector3 from, Vector3 to, float fov)
        {
            var camera = new GameObject("Plant camera").AddComponent<Camera>(); camera.CopyFrom(loop.Rig.Head); camera.enabled = false; camera.stereoTargetEye = StereoTargetEyeMask.None; camera.fieldOfView = fov; camera.aspect = 16f / 9f; var map = loop.Map.transform; Vector3 a = map.TransformPoint(from), b = map.TransformPoint(to); camera.transform.SetPositionAndRotation(a, Quaternion.LookRotation(b - a)); return camera;
        }
        static void Picture(R23PlayableLoop loop, string name, Vector3 from, Vector3 to, float fov = 59f)
        {
            var camera = Eye(loop, from, to, fov); const int W = 1600, H = 900; var rt = RenderTexture.GetTemporary(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4); var flat = RenderTexture.GetTemporary(W, H, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var was = RenderTexture.active;
            try { camera.targetTexture = rt; camera.Render(); Graphics.Blit(rt, flat); RenderTexture.active = flat; var pixels = new Texture2D(W, H, TextureFormat.RGB24, false); pixels.ReadPixels(new Rect(0, 0, W, H), 0, 0); pixels.Apply(); File.WriteAllBytes(Path.Combine(Out, name + ".png"), pixels.EncodeToPNG()); UnityEngine.Object.Destroy(pixels); }
            finally { RenderTexture.active = was; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt); RenderTexture.ReleaseTemporary(flat); UnityEngine.Object.Destroy(camera.gameObject); }
        }
        static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }

        static IEnumerator Exercise()
        {
            report.Length = 0; string root = Path.Combine(Out, "progress-root"); if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset();
            R23PlayableLoop loop = null; float until = Time.realtimeSinceStartup + 180f; while (Time.realtimeSinceStartup < until) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Finish(false, "boot: " + (loop == null ? "no loop" : loop.Failure)); yield break; }
            var request = typeof(R23PlayableLoop).GetMethod("RequestLocalMatch", Any); request.Invoke(loop, new object[] { R24PlayableMatchRules.ForPreset("team_respawn", MapId) }); until = Time.realtimeSinceStartup + 150f;
            while (Time.realtimeSinceStartup < until && !(loop.MatchActive && loop.Ready && loop.Map != null && loop.Map.MapId == MapId)) { if (loop.Failure != null) break; yield return null; }
            if (!loop.MatchActive) { Finish(false, "match did not start: " + loop.Failure); yield break; } loop.StartPlaying(); for (int i = 0; i < 5; i++) yield return null;
            var plant = SpeedPlant.Active; if (plant == null) { Finish(false, "no plant on " + loop.Map.MapId); yield break; } Note(SpeedPlant.State); var type = typeof(SpeedPlant);

            // It has to run by itself first, on the match clock.
            var ride = type.GetField("clock", Any); int heard = 0; Action<string, Vector3, float> ear = (n, at, vol) => { if (n == "tally_kick" || n == "jet_burst") heard++; }; SpeedModifierBus.OnSpeedSfxRequested += ear; Vector3 stood = plant.transform.position; plant.transform.position += loop.Rig.Head.transform.position - plant.transform.TransformPoint(V(0f, 1.65f, -6f)); double from = loop.MatchClock; float start = Time.realtimeSinceStartup; int frames = 0;
            while (Time.realtimeSinceStartup - start < 12f) { frames++; yield return null; }
            SpeedModifierBus.OnSpeedSfxRequested -= ear; plant.transform.position = stood; double ran = loop.MatchClock - from; Note("ran " + ran.ToString("0.0") + " s of match in " + frames + " frames, plant clock minus match clock " + ((double)ride.GetValue(plant) - loop.MatchClock).ToString("0.000") + ", sounds asked for " + heard + " (" + (heard / Math.Max(ran, .1)).ToString("0.00") + " a second), " + SpeedPlant.State);

            // Cost of one frame: time, garbage.
            var step = (Action<R23PlayableLoop, float, bool, bool>)Delegate.CreateDelegate(typeof(Action<R23PlayableLoop, float, bool, bool>), type.GetMethod("Step", Any)); for (int i = 0; i < 200; i++) step(loop, .0139f, false, false);
            var recorder = UnityEngine.Profiling.Recorder.Get("GC.Alloc"); recorder.FilterToCurrentThread(); recorder.enabled = false; recorder.enabled = true; for (int i = 0; i < 1000; i++) step(loop, .0139f, false, false); recorder.enabled = false; int garbage = recorder.sampleBlockCount; recorder.CollectFromAllThreads();
            var watch = Stopwatch.StartNew(); for (int i = 0; i < 2000; i++) step(loop, .0139f, false, false); watch.Stop(); double ms = watch.Elapsed.TotalMilliseconds / 2000; Note("one step " + ms.ToString("0.0000") + " ms on this computer, garbage allocations in 1000 steps " + garbage);

            // Draw calls: whole frames with and without it.
            var views = plant.GetComponentsInChildren<MeshRenderer>(); int tris = 0; foreach (var v in views) { tris += (int)(v.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3); Note("  draws " + v.name + ": " + v.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3 + " triangles, " + v.GetComponent<MeshFilter>().sharedMesh.vertexCount + " vertices, " + v.sharedMaterial.shader.name); }
            Note("renderers " + views.Length + ", triangles " + tris);

            // Pictures at chosen moments. The plant is set by hand here; the match clock takes it back on the next frame.
            var run = type.GetMethod("Run", Any); Action<double> At = t => { ride.SetValue(plant, t); run.Invoke(plant, new object[] { 0f, false, false }); };
            double bar = 4.8, zero = 20 * bar; Vector3 hall = V(.9f, 1.65f, -11.6f), up = V(-.9f, 3.4f, 4f), front = V(-1.1f, 1.75f, -8.3f), mouth = V(-3.75f, 1.9f, -8.75f);
            At(zero + 3.4); Picture(loop, "00-hall-open", hall, up); At(zero + .06); Picture(loop, "01-hall-first-blow", hall, up); At(zero + .6 * 4 + .1); Picture(loop, "02-hall-right-press-shut", hall, up);
            At(zero + 3.4); Picture(loop, "10-press-open", front, mouth); At(zero + 4.72); Picture(loop, "11-press-falling", front, mouth); At(zero + .03); Picture(loop, "12-press-shut", front, mouth); At(zero + .45); Picture(loop, "13-press-steam", front, mouth); At(zero + 1.5); Picture(loop, "14-press-rising", front, mouth);
            At(zero + 1.0); Picture(loop, "20-rail-start-echo", V(-11.2f, 1.65f, 4.4f), V(-14.5f, 3.6f, 8.6f)); Picture(loop, "21-rail-cooling-cutting", V(-21.2f, 1.65f, 13.4f), V(-16.4f, 3.5f, 15.6f)); Picture(loop, "22-rail-metal-plating", V(-9.4f, 1.65f, 17.6f), V(-8.6f, 3.6f, 20.65f));
            Picture(loop, "23-rail-black-wax", V(19.0f, 1.65f, 6.4f), V(21.85f, 3.6f, 3.0f)); Picture(loop, "24-rail-labels", V(11.0f, 1.65f, -21.3f), V(8.2f, 3.6f, -19.4f)); Picture(loop, "25-rail-sleeves-on", V(-17.1f, 1.65f, -18.2f), V(-13.2f, 3.5f, -19.35f)); Picture(loop, "26-rail-sleeves-loading", V(-13.4f, 1.65f, -8.6f), V(-16.85f, 3.6f, -5.6f)); Picture(loop, "27-hall-sleeves-off-and-hot", V(8.6f, 6.65f, -11.2f), V(3.2f, 7.4f, .6f));
            for (int i = 0; i < 4; i++) { At(zero + 1.0 + i * .3); Picture(loop, "28-travel-" + i, V(3.4f, 6.8f, -3.4f), V(1.6f, 7.2f, .65f), 45f); }
            // One black record from two places: the shine has to turn.
            At(zero + 1.0); for (int i = 0; i < 3; i++) Picture(loop, "29-shine-" + i, V(20.2f, 2.4f + i * .6f, 5.4f - i * 2.2f), V(21.85f, 3.68f, 3.2f), 40f);
            // Shoot one off its hook.
            var middle = type.GetMethod("Middle", Any); var lap = type.GetMethod("Lap", Any); var shots = (Vector4[])type.GetField("shot", Any).GetValue(plant); int aim = -1; float near = 99f; for (int i = 0; i < 197; i++) { Vector3 m = (Vector3)middle.Invoke(plant, new object[] { i, (double)lap.Invoke(plant, null) }); float d = (m - V(21.85f, 3.68f, 3.2f)).magnitude; if (d < near) { near = d; aim = i; } }
            Vector3 hand = plant.transform.InverseTransformPoint((loop.Rig.PrimaryHand == 0 ? loop.Rig.Left : loop.Rig.Right).position), target = (Vector3)middle.Invoke(plant, new object[] { aim, (double)lap.Invoke(plant, null) }); type.GetMethod("Hit", Any).Invoke(plant, new object[] { plant.transform.TransformPoint(hand + (target - hand) * 1.2f), null });
            Note("shot at record " + aim + ": " + SpeedPlant.State + ", slot " + shots[0]); for (int i = 0; i < 3; i++) { for (int k = 0; k < shots.Length; k++) if (shots[k].x >= 0f) shots[k].y = .08f + i * .22f; type.GetField("shotsSent", Any).SetValue(plant, true); At(zero + 1.0); Picture(loop, "30-shot-" + i, V(20.2f, 2.4f, 5.4f), V(21.85f, 3.2f, 3.2f), 50f); }

            var calls = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count"); var set = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count"); long[] sum = new long[2]; for (int pass = 0; pass < 2; pass++) { foreach (var v in views) v.enabled = pass == 0; for (int i = 0; i < 4; i++) yield return null; for (int i = 0; i < 10; i++) { sum[pass] += calls.LastValue; yield return null; } } foreach (var v in views) v.enabled = true; Note("draw calls a frame with it " + sum[0] / 10.0 + ", without it " + sum[1] / 10.0); calls.Dispose(); set.Dispose();

            // The still picture for a chip that cannot run the shaders.
            foreach (var v in views) v.enabled = false; type.GetMethod("Freeze", Any).Invoke(plant, null); Picture(loop, "40-without-shaders", hall, up); Note("fallback: " + SpeedPlant.State);
            bool good = views.Length <= 4 && garbage == 0 && ms < .15 && plant.Records() && ran > 5; Finish(good, "records on the belt, budget " + (good ? "kept" : "NOT kept"));
        }
        static bool Records(this SpeedPlant plant) { return SpeedPlant.State.Contains("records 197"); }
    }
}
#endif
