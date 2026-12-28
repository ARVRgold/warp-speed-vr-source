#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.World;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// The left-trigger map prints, step 1 of 2 (0.3.1: in color). For every forge map: load it, measure its content bounds (the tight box around its
    /// solids and its play-space fence, inside the authored play bounds) plus an 8 % margin, and photograph that box from straight above, north up:
    /// DIR/raw/SLUG.color.png, SLUG.shape.bin (normal, height) and SLUG.json (the rectangle, the fence). Step 2 inks them:
    /// tools/map-prints/print.py DIR writes Input/Resources/V020MapPrints/SLUG.png and prints.json. Never done at runtime (DESIGN 9).
    /// Run: -executeMethod Ashfall.Editor.Playable.V020MapPrintBake.Run -mapPrintReport DIR [-mapPrintOnly forge:slug,...]
    /// </summary>
    [InitializeOnLoad]
    public static class V020MapPrintBake
    {
        public const int LongSide = 1024;
        /// <summary>Total margin added to the content box (DESIGN §9: content bounds plus 8 %), split evenly per side.</summary>
        public const float Margin = .08f;
        const string Key = "WarpSpeed.V020MapPrintBake";
        static IEnumerator work; static object waiting; static int lastFrame = -1; static float deadline;
        static readonly StringBuilder report = new StringBuilder();

        static V020MapPrintBake() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            var output = R23PlayableBuild.Argument("-mapPrintReport");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-mapPrintReport <dir> required");
            Directory.CreateDirectory(output);
            foreach (var f in new[] { "success.txt", "error.txt" }) if (File.Exists(Path.Combine(output, f))) File.Delete(Path.Combine(output, f));
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            R23PlayableBuild.Xr().InitManagerOnStart = false;
            SessionState.SetString(Key, output);
            EditorApplication.isPlaying = true;
        }

        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, "");
            if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode)
            { deadline = Time.realtimeSinceStartup + 900; work = Bake(output); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                EditorApplication.update -= Pump; work = null;
                SessionState.EraseString(Key);
                R23PlayableBuild.Xr().InitManagerOnStart = true;
                EditorApplication.Exit(File.Exists(Path.Combine(output, "success.txt")) ? 0 : 2);
            }
        }

        static void Pump()
        {
            string output = SessionState.GetString(Key, "");
            try
            {
                if (Time.realtimeSinceStartup > deadline) throw new Exception("900 second bake deadline");
                if (Time.frameCount == lastFrame) return;
                lastFrame = Time.frameCount;
                var delay = waiting as CustomYieldInstruction;
                if (delay != null && delay.keepWaiting) return;
                if (work != null)
                {
                    if (!work.MoveNext()) { work = null; EditorApplication.isPlaying = false; }
                    else waiting = work.Current;
                }
            }
            catch (Exception e)
            {
                File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString());
                Debug.LogException(e); work = null; EditorApplication.isPlaying = false;
            }
        }

        static IEnumerator Bake(string output)
        {
            var only = R23PlayableBuild.Argument("-mapPrintOnly");
            var wanted = string.IsNullOrEmpty(only) ? null : new HashSet<string>(only.Split(','));
            while (!R27ForgeCatalog.Loaded) { if (R27ForgeCatalog.Count < 0) break; yield return null; }
            var viewCamera = new GameObject("Print bake view camera").AddComponent<Camera>();
            viewCamera.enabled = false;
            int done = 0;
            foreach (var id in R27ForgeCatalog.Ids)
            {
                if (wanted != null && !wanted.Contains(id)) continue;
                var go = new GameObject("Print bake map " + id);
                var map = go.AddComponent<R23PlayableMap>();
                map.BindViewCamera(viewCamera);
                map.Load(id);
                while (!map.IsLoaded) { if (map.LoadError != null) throw new Exception(id + ": " + map.LoadError); yield return null; }
                yield return null;
                Physics.SyncTransforms();
                BakeOne(id, map, output);
                done++;
                UnityEngine.Object.Destroy(go);
                yield return null;
                yield return null;
            }
            File.WriteAllText(Path.Combine(output, "bake-report.txt"), report.ToString());
            File.WriteAllText(Path.Combine(output, "success.txt"), done + " forge maps photographed\n");
        }

        static void BakeOne(string id, R23PlayableMap map, string output)
        {
            var g = R27ForgeCatalog.Gameplay(id);
            if (g == null) throw new Exception(id + ": no gameplay data");
            var root = map.transform;
            // Authored play bounds in map-local Unity X/Z.
            Rect play = Rect.MinMaxRect(g.MinX, g.MinZ, g.MaxX, g.MaxZ);
            // Chunks hidden by distance would vanish from a single top-down shot: show every chunk for the capture.
            foreach (var b in root.GetComponentsInChildren<MonoBehaviour>(true)) if (b.GetType().Name == "R27ForgeRuntime") b.enabled = false;
            var hidden = new List<Renderer>();
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                if (r.forceRenderingOff && r.name.StartsWith("R23 chunk ", StringComparison.Ordinal)) r.forceRenderingOff = false;
                // The fence is printed as chain-link below; its rust haze would only smear the print.
                if (r.GetComponent<Ashfall.Integration.Playable.Speed.SpeedPlayEdge>() != null && r.enabled) { r.enabled = false; hidden.Add(r); }
            }
            // 0.2.1 campaign maps close the sky with a lid (and River a net) far above the streets, merged into the same chunks as
            // the town; from above that is all a print would show (v021 prints/LOG.md). Their installed campaign-map.json gives the
            // heights: the shot camera stays below the lowest of them, so the near plane cuts the lid and net away. Campaign shaders
            // may write alpha 0, so only the magenta clear colour counts as void there.
            float ceiling = CampaignCeiling(id);
            campaignPrint = !float.IsPositiveInfinity(ceiling);

            // Content: every visible solid plus the fence, clipped to the play bounds. Backdrops much larger than the
            // play area (sky shells, sea planes) do not count.
            float minX = float.PositiveInfinity, minZ = float.PositiveInfinity, maxX = float.NegativeInfinity, maxZ = float.NegativeInfinity, minY = float.PositiveInfinity, maxY = float.NegativeInfinity;
            float limit = Mathf.Max(play.width, play.height) * 1.5f;
            int solids = 0;
            foreach (var r in root.GetComponentsInChildren<Renderer>())
            {
                if (!r.enabled || r.forceRenderingOff || (r.gameObject.layer != 0)) continue;
                var b = Local(root, r.bounds);
                if (b.size.x > limit || b.size.z > limit) continue;
                if (!Overlaps(b, play)) continue;
                Grow(b, ref minX, ref minZ, ref maxX, ref maxZ); minY = Mathf.Min(minY, b.min.y); maxY = Mathf.Max(maxY, b.max.y); solids++;
            }
            // Maps made of rooms keep players-only boxes inside their walls: those are not a fence.
            // SHAFT hangs coins and a skeleton king in the air, players-only too.
            var fence = g.Close || id == "forge:shaft" ? new List<Segment>() : FenceSegments(root);
            foreach (var s in fence) { Grow(new Bounds(s.a, Vector3.zero), ref minX, ref minZ, ref maxX, ref maxZ); Grow(new Bounds(s.b, Vector3.zero), ref minX, ref minZ, ref maxX, ref maxZ); }
            if (solids == 0) { minX = play.xMin; maxX = play.xMax; minZ = play.yMin; maxZ = play.yMax; minY = -10; maxY = 50; }
            // Shot() puts the camera 10 m above maxY: keep it CeilingSlack below the campaign ceiling.
            if (campaignPrint) maxY = Mathf.Min(maxY, ceiling - CeilingSlack - 10f);
            minX = Mathf.Max(minX, play.xMin); maxX = Mathf.Min(maxX, play.xMax); minZ = Mathf.Max(minZ, play.yMin); maxZ = Mathf.Min(maxZ, play.yMax);
            if (maxX - minX < 4f || maxZ - minZ < 4f) { minX = play.xMin; maxX = play.xMax; minZ = play.yMin; maxZ = play.yMax; }
            // Tighten to what actually prints: one probe render of the box, then the bounding box of drawn pixels (a sea plane or
            // a sky shell can make the renderer bounds as big as the play area while the map itself is a small island).
            var probe = Shot(root, Rect.MinMaxRect(minX, minZ, maxX, maxZ), minY, maxY, out int pw, out int ph);
            int x0 = pw, y0 = ph, x1 = -1, y1 = -1;
            for (int y = 0; y < ph; y++) for (int x = 0; x < pw; x++) if (Solid(probe[y * pw + x])) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
            if (x1 >= x0 && y1 >= y0)
            {
                float sx = (maxX - minX) / pw, sz = (maxZ - minZ) / ph;
                float nx0 = minX + x0 * sx, nx1 = minX + (x1 + 1) * sx, nz0 = minZ + y0 * sz, nz1 = minZ + (y1 + 1) * sz;
                foreach (var s in fence) foreach (var q in new[] { s.a, s.b })
                    if (q.x >= minX && q.x <= maxX && q.z >= minZ && q.z <= maxZ) { nx0 = Mathf.Min(nx0, q.x); nx1 = Mathf.Max(nx1, q.x); nz0 = Mathf.Min(nz0, q.z); nz1 = Mathf.Max(nz1, q.z); }
                minX = nx0; maxX = nx1; minZ = nz0; maxZ = nz1;
            }
            // DESIGN §9: the sheet's aspect is the content bounds plus 8 %: 4 % of each dimension on each side.
            float padX = (maxX - minX) * Margin * .5f, padZ = (maxZ - minZ) * Margin * .5f;
            var rect = Rect.MinMaxRect(minX - padX, minZ - padZ, maxX + padX, maxZ + padZ);
            // The two raw pictures (color, shape) and what the print shop needs to know: tools/map-prints/print.py inks them.
            bool landscape = rect.width >= rect.height; int w = landscape ? Wide : Mathf.RoundToInt(Wide * rect.width / rect.height), h = landscape ? Mathf.RoundToInt(Wide * rect.height / rect.width) : Wide;
            var names = new List<string>(); var all = root.GetComponentsInChildren<Renderer>(); hidden.AddRange(V031RaceMapShots.HideGlows(all, names));
            string raw = Path.Combine(output, "raw"); Directory.CreateDirectory(raw); string slug = V020MapPrints.Slug(id); float top = maxY + 10f;
            V031RaceMapShots.Take(Path.Combine(raw, slug), root, all, root.TransformPoint(new Vector3(rect.center.x, top, rect.center.y)), Quaternion.LookRotation(root.TransformDirection(Vector3.down), root.TransformDirection(Vector3.forward)), rect.width, rect.height, top - minY + 20f, w, h);
            foreach (var r in hidden) if (r != null) r.enabled = true;
            var lines = new List<float>(); foreach (var s in fence) { lines.Add(s.a.x); lines.Add(s.a.z); lines.Add(s.b.x); lines.Add(s.b.z); }
            File.WriteAllText(Path.Combine(raw, slug + ".json"), JsonUtility.ToJson(new Raw { id = id, left = rect.xMin, right = rect.xMax, bottom = rect.yMin, top = rect.yMax, width = w, height = h, ground = root.position.y, manifestSha256 = map.ManifestSha256, fence = lines.ToArray() }));
            string line = id + " play=" + Fmt(play) + " content=" + Fmt(Rect.MinMaxRect(minX, minZ, maxX, maxZ)) + " print=" + Fmt(rect) + " px=" + w + "x" + h + " aspect=" + (rect.width / rect.height).ToString("0.###") + " solids=" + solids + " fenceSegments=" + fence.Count + " fenceBox=" + FenceBox(fence) +
                (campaignPrint ? " campaignCeiling=" + ceiling.ToString("0.#") + " shotTop=" + top.ToString("0.#") : "") + " hidden=" + string.Join(",", new HashSet<string>(names));
            report.AppendLine(line); Debug.Log("V020 map print: " + line);
        }
        [Serializable] sealed class Raw { public string id, manifestSha256; public float left, right, bottom, top, ground; public int width, height; public float[] fence; }
        const int Wide = 2048;

        // One orthographic, north-up shot of a map-local rectangle (the runtime capture's method, cropped), long side LongSide px.
        static Color32[] Shot(Transform root, Rect rect, float minY, float maxY, out int w, out int h)
        {
            if (rect.width >= rect.height) { w = LongSide; h = Mathf.Max(64, Mathf.RoundToInt(LongSide * rect.height / rect.width)); }
            else { h = LongSide; w = Mathf.Max(64, Mathf.RoundToInt(LongSide * rect.width / rect.height)); }
            var camGo = new GameObject("Print bake ortho camera");
            var target = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32) { name = "Print bake" };
            Texture2D shot = null;
            bool fog = RenderSettings.fog;
            try
            {
                target.Create();
                var cam = camGo.AddComponent<Camera>();
                cam.enabled = false; cam.GetUniversalAdditionalCameraData().allowXRRendering = false;
                cam.orthographic = true; cam.aspect = rect.width / rect.height; cam.orthographicSize = rect.height * .5f;
                float top = (float.IsInfinity(maxY) ? 50f : maxY) + 10f, bottom = float.IsInfinity(minY) ? -50f : minY;
                cam.nearClipPlane = .1f; cam.farClipPlane = top - bottom + 20f;
                cam.cullingMask = 1; cam.allowHDR = false; cam.allowMSAA = false;
                cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(1, 0, 1, 0);
                cam.targetTexture = target;
                camGo.transform.position = root.TransformPoint(new Vector3(rect.center.x, top, rect.center.y));
                camGo.transform.rotation = Quaternion.LookRotation(root.TransformDirection(Vector3.down), root.TransformDirection(Vector3.forward));
                RenderSettings.fog = false;
                cam.Render();
                var active = RenderTexture.active;
                RenderTexture.active = target;
                shot = new Texture2D(w, h, TextureFormat.RGBA32, false);
                shot.ReadPixels(new Rect(0, 0, w, h), 0, 0);
                shot.Apply();
                RenderTexture.active = active;
                return shot.GetPixels32();
            }
            finally
            {
                RenderSettings.fog = fog;
                UnityEngine.Object.Destroy(camGo);
                target.Release(); UnityEngine.Object.Destroy(target);
                if (shot != null) UnityEngine.Object.Destroy(shot);
            }
        }
        static bool Solid(Color32 c) { bool magenta = c.r > 240 && c.g < 16 && c.b > 240; return (campaignPrint || c.a > 127) && !magenta; }
        static bool campaignPrint;
        /// <summary>The campaign print camera stays this far below the lowest ceiling (lid or net underside).</summary>
        const float CeilingSlack = 10f;
        [Serializable] sealed class CampaignCeilingFile { public CeilingRow ceiling; }
        [Serializable] sealed class CeilingRow { public float lid, netUnderside; }
        // Lowest sky closure of an installed campaign map (StreamingAssets/PlayableR23/Maps/<slug>/campaign-map.json), or +inf.
        static float CampaignCeiling(string id)
        {
            string path = Path.Combine(Application.streamingAssetsPath, "PlayableR23", "Maps", id.Replace(':', '-'), "campaign-map.json");
            if (!File.Exists(path)) return float.PositiveInfinity;
            var c = JsonUtility.FromJson<CampaignCeilingFile>(File.ReadAllText(path));
            if (c == null || c.ceiling == null || c.ceiling.lid <= 0) return float.PositiveInfinity;
            return c.ceiling.netUnderside > 0 ? Mathf.Min(c.ceiling.lid, c.ceiling.netUnderside) : c.ceiling.lid;
        }
        struct Segment { public Vector3 a, b; }

        // The play-space fence: the vertical faces of every players-only collider (what SpeedPlayEdge draws), as XZ segments.
        static List<Segment> FenceSegments(Transform root)
        {
            var list = new List<Segment>();
            foreach (var c in root.GetComponentsInChildren<Collider>(true))
            {
                if (!c.enabled || c.isTrigger || c.gameObject.layer != R23PlayableMap.PlayerOnlyLayer) continue;
                var pose = root.worldToLocalMatrix * c.transform.localToWorldMatrix;
                if (c is BoxCollider box)
                {
                    var e = box.size * .5f; var o = box.center;
                    var p = new Vector3[4];
                    p[0] = pose.MultiplyPoint3x4(o + new Vector3(-e.x, -e.y, -e.z)); p[1] = pose.MultiplyPoint3x4(o + new Vector3(e.x, -e.y, -e.z));
                    p[2] = pose.MultiplyPoint3x4(o + new Vector3(e.x, -e.y, e.z)); p[3] = pose.MultiplyPoint3x4(o + new Vector3(-e.x, -e.y, e.z));
                    for (int i = 0; i < 4; i++) list.Add(new Segment { a = p[i], b = p[(i + 1) % 4] });
                }
                else if (c is MeshCollider mc && mc.sharedMesh != null && mc.sharedMesh.isReadable)
                {
                    var v = mc.sharedMesh.vertices; var t = mc.sharedMesh.triangles;
                    for (int i = 0; i + 2 < t.Length; i += 3)
                    {
                        var a = pose.MultiplyPoint3x4(v[t[i]]); var b = pose.MultiplyPoint3x4(v[t[i + 1]]); var d = pose.MultiplyPoint3x4(v[t[i + 2]]);
                        var n = Vector3.Cross(b - a, d - a);
                        if (n.sqrMagnitude < 1e-8f || Mathf.Abs(n.normalized.y) > .5f) continue;
                        list.Add(new Segment { a = a, b = b }); list.Add(new Segment { a = b, b = d }); list.Add(new Segment { a = d, b = a });
                    }
                }
            }
            return list;
        }

        static Bounds Local(Transform root, Bounds world)
        {
            var c = world.center; var e = world.extents;
            var b = new Bounds(root.InverseTransformPoint(c), Vector3.zero);
            for (int i = 0; i < 8; i++)
                b.Encapsulate(root.InverseTransformPoint(c + new Vector3((i & 1) == 0 ? -e.x : e.x, (i & 2) == 0 ? -e.y : e.y, (i & 4) == 0 ? -e.z : e.z)));
            return b;
        }
        static string FenceBox(List<Segment> fence)
        {
            if (fence.Count == 0) return "-";
            float a = float.PositiveInfinity, b = float.PositiveInfinity, c = float.NegativeInfinity, d = float.NegativeInfinity;
            foreach (var s in fence) foreach (var q in new[] { s.a, s.b }) { a = Mathf.Min(a, q.x); b = Mathf.Min(b, q.z); c = Mathf.Max(c, q.x); d = Mathf.Max(d, q.z); }
            return Fmt(Rect.MinMaxRect(a, b, c, d));
        }
        static bool Overlaps(Bounds b, Rect r) { return b.max.x >= r.xMin && b.min.x <= r.xMax && b.max.z >= r.yMin && b.min.z <= r.yMax; }
        static void Grow(Bounds b, ref float minX, ref float minZ, ref float maxX, ref float maxZ)
        { minX = Mathf.Min(minX, b.min.x); minZ = Mathf.Min(minZ, b.min.z); maxX = Mathf.Max(maxX, b.max.x); maxZ = Mathf.Max(maxZ, b.max.z); }
        static float Luma(Color32 c) { return (c.r * .2126f + c.g * .7152f + c.b * .0722f) / 255f; }
        static string Fmt(Rect r) { return "[" + r.xMin.ToString("0.#") + "," + r.yMin.ToString("0.#") + " .. " + r.xMax.ToString("0.#") + "," + r.yMax.ToString("0.#") + "]"; }
        static Color32 Hex(int rgb) { return new Color32((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb, 255); }
    }
}
#endif
