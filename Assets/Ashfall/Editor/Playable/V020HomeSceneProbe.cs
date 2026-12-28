#if UNITY_EDITOR
using System;
using System.Collections;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;
using Ashfall.Integration.Playable;

namespace Ashfall.Editor.Playable
{
    /// <summary>0.2.0 diagnostic: boots the real lobby scene and lists every renderer that overlaps the home wall posters on screen.</summary>
    public static class V020HomeSceneProbe
    {
        const string Key = "Ashfall.V020HomeSceneProbe";
        static IEnumerator work; static float deadline; static int lastFrame = -1; static object waiting;
        static V020HomeSceneProbe() { EditorApplication.playModeStateChanged += Changed; }
        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-homeProbeOutput");
            if (String.IsNullOrEmpty(output) || Directory.Exists(output)) { EditorApplication.Exit(2); return; }
            Directory.CreateDirectory(output);
            R23PlayableBuild.Prepare();
            R23PlayableBuild.Xr().InitManagerOnStart = false;
            SessionState.SetString(Key, output);
            EditorApplication.isPlaying = true;
        }
        [InitializeOnLoadMethod] static void Hook() { EditorApplication.playModeStateChanged -= Changed; EditorApplication.playModeStateChanged += Changed; }
        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "").Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode) { deadline = Time.realtimeSinceStartup + 150; work = Probe(); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                EditorApplication.update -= Pump; work = null;
                string output = SessionState.GetString(Key, ""); SessionState.EraseString(Key);
                R23PlayableBuild.Xr().InitManagerOnStart = true; AssetDatabase.SaveAssets();
                EditorApplication.Exit(File.Exists(Path.Combine(output, "probe.txt")) ? 0 : 2);
            }
        }
        static void Pump()
        {
            try
            {
                if (Time.realtimeSinceStartup > deadline) throw new Exception("probe deadline");
                if (Time.frameCount == lastFrame) return; lastFrame = Time.frameCount;
                var delay = waiting as CustomYieldInstruction; if (delay != null && delay.keepWaiting) return;
                if (work != null) { if (!work.MoveNext()) { work = null; EditorApplication.isPlaying = false; } else waiting = work.Current; }
            }
            catch (Exception e)
            {
                File.WriteAllText(Path.Combine(SessionState.GetString(Key, ""), "error.txt"), e.ToString());
                work = null; EditorApplication.isPlaying = false;
            }
        }
        static string PathOf(Transform t) { var s = t.name; while (t.parent != null) { t = t.parent; s = t.name + "/" + s; } return s; }
        static IEnumerator Probe()
        {
            R23PlayableLoop loop = null;
            while (loop == null || !loop.Ready) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && loop.Failure != null) throw new Exception(loop.Failure); yield return null; }
            yield return new WaitForSecondsRealtime(6);
            var cam = loop.Rig.Head; cam.fieldOfView = 90;
            var sb = new StringBuilder();
            Transform poster = null;
            foreach (var t in loop.UI.GetComponentsInChildren<Transform>(true)) if (t.name == "Circuit poster") poster = t;
            if (poster == null) { sb.AppendLine("no Circuit poster"); File.WriteAllText(Path.Combine(SessionState.GetString(Key, ""), "probe.txt"), sb.ToString()); yield break; }
            float posterDist = Vector3.Distance(cam.transform.position, poster.position);
            var pr = poster.GetComponentInChildren<Renderer>().bounds;
            foreach (var r in poster.GetComponentsInChildren<Renderer>()) pr.Encapsulate(r.bounds);
            Rect screen = ScreenRect(cam, pr);
            sb.AppendLine("camera " + cam.transform.position + " fwd " + cam.transform.forward + " poster " + poster.position + " dist " + posterDist.ToString("F3") + " screen " + screen);
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>())
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy) continue;
                if (r.transform.IsChildOf(poster)) continue;
                Rect s = ScreenRect(cam, r.bounds);
                if (!s.Overlaps(screen)) continue;
                var m = r.sharedMaterial;
                float d = Vector3.Distance(cam.transform.position, r.bounds.ClosestPoint(cam.transform.position));
                sb.AppendLine(string.Format("{0} | {1} | layer {2} | shader {3} | queue {4} | sort {5} | near {6:F2} | size {7}",
                    PathOf(r.transform), r.GetType().Name, r.gameObject.layer, m != null && m.shader != null ? m.shader.name : "-", m != null ? m.renderQueue : -1, r.sortingOrder, d, r.bounds.size));
            }
            // Ablation: switch each overlapping renderer off alone and count changed pixels inside the poster's screen rect.
            var basePix = Grab(cam, screen, Path.Combine(SessionState.GetString(Key, ""), "base.png"));
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>())
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy || r.transform.IsChildOf(poster)) continue;
                if (!ScreenRect(cam, r.bounds).Overlaps(screen)) continue;
                r.enabled = false; var pix = Grab(cam, screen, null); r.enabled = true;
                int changed = 0; for (int i = 0; i < pix.Length; i++) { var a = basePix[i]; var c = pix[i]; if (Mathf.Abs(a.r - c.r) + Mathf.Abs(a.g - c.g) + Mathf.Abs(a.b - c.b) > 24) changed++; }
                if (changed > 20) sb.AppendLine("ABLATE " + changed + " px changed without " + PathOf(r.transform));
            }
            sb.AppendLine("poster lossyScale " + poster.lossyScale.ToString("F4") + " rot " + poster.rotation.eulerAngles + " cam near " + cam.nearClipPlane + " far " + cam.farClipPlane + " depth " + cam.depthTextureMode + " allowHDR " + cam.allowHDR + " msaa " + cam.allowMSAA);
            foreach (var r in poster.GetComponentsInChildren<Renderer>())
            {
                if (!r.enabled) continue;
                r.enabled = false; var pix = Grab(cam, screen, r.name.EndsWith("paper shadow") ? Path.Combine(SessionState.GetString(Key, ""), "no-shadow.png") : null); r.enabled = true;
                int changed = 0; for (int i = 0; i < pix.Length; i++) { var a = basePix[i]; var c = pix[i]; if (Mathf.Abs(a.r - c.r) + Mathf.Abs(a.g - c.g) + Mathf.Abs(a.b - c.b) > 24) changed++; }
                sb.AppendLine("CHILD " + changed + " px without " + PathOf(r.transform) + " z " + poster.InverseTransformPoint(r.transform.position).z.ToString("F4") + " queue " + (r.sharedMaterial != null ? r.sharedMaterial.renderQueue : -1) + " sort " + r.sortingOrder);
            }
            float near = cam.nearClipPlane; cam.nearClipPlane = .3f; Grab(cam, screen, Path.Combine(SessionState.GetString(Key, ""), "near03.png")); cam.nearClipPlane = near;
            File.WriteAllText(Path.Combine(SessionState.GetString(Key, ""), "probe.txt"), sb.ToString());
        }
        static Color32[] Grab(Camera cam, Rect vp, string save)
        {
            const int W = 1600, H = 1000;
            var rt = RenderTexture.GetTemporary(W, H, 24); var prev = cam.targetTexture; var act = RenderTexture.active;
            cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt;
            var tex = new Texture2D(W, H, TextureFormat.RGB24, false); tex.ReadPixels(new Rect(0, 0, W, H), 0, 0); tex.Apply();
            cam.targetTexture = prev; RenderTexture.active = act; RenderTexture.ReleaseTemporary(rt);
            if (save != null) File.WriteAllBytes(save, tex.EncodeToPNG());
            int x0 = Mathf.Clamp((int)(vp.xMin * W), 0, W - 1), y0 = Mathf.Clamp((int)(vp.yMin * H), 0, H - 1), x1 = Mathf.Clamp((int)(vp.xMax * W), 1, W), y1 = Mathf.Clamp((int)(vp.yMax * H), 1, H);
            var all = tex.GetPixels32(); var outp = new Color32[(x1 - x0) * (y1 - y0)]; int k = 0;
            for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) outp[k++] = all[y * W + x];
            UnityEngine.Object.DestroyImmediate(tex); return outp;
        }
        static Rect ScreenRect(Camera cam, Bounds b)
        {
            float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue; bool any = false;
            for (int i = 0; i < 8; i++)
            {
                var c = b.center + Vector3.Scale(b.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                var v = cam.WorldToViewportPoint(c); if (v.z <= 0) continue; any = true;
                x0 = Mathf.Min(x0, v.x); y0 = Mathf.Min(y0, v.y); x1 = Mathf.Max(x1, v.x); y1 = Mathf.Max(y1, v.y);
            }
            return any ? Rect.MinMaxRect(x0, y0, x1, y1) : new Rect(-10, -10, 0, 0);
        }
    }
}
#endif
