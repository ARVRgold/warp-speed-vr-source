#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable.Vehicles;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.0 PLAN step 10 (DESIGN: "Vehicles catalog: photo cards as for guns"): renders the three catalog vehicles (tank, helicopter,
    /// hoverbike) from their production presentations, empty (no rider), three-quarter front view, flat day light, into
    /// UI/Resources/R23SourceUI/vehicle_&lt;kind&gt;.png (384 x 256 RGBA). Alpha comes from rendering each pose over black and over white
    /// (alpha = 1 - (white - black)), so it does not depend on the pipeline keeping camera alpha. Imported with the revive icon's
    /// texture settings. Evidence: a contact sheet on the zine dark panel colour in -v020VehiclePhotoOutput.
    /// Run: -executeMethod Ashfall.Editor.Playable.V020VehiclePhotos.Run -v020VehiclePhotoOutput &lt;dir&gt;
    /// </summary>
    public static class V020VehiclePhotos
    {
        public const string Folder = "Assets/Ashfall/Integration/Playable/UI/Resources/R23SourceUI";
        static int Width = 384, Height = 256;

        public static void Run()
        {
            try
            {
                string output = R23PlayableBuild.Argument("-v020VehiclePhotoOutput");
                if (String.IsNullOrEmpty(output)) throw new Exception("-v020VehiclePhotoOutput required");
                Directory.CreateDirectory(output); if (R23PlayableBuild.Argument("-v020VehicleViews") == "yes") { Width = 960; Height = 640; }
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var cam = new GameObject("Photo camera").AddComponent<Camera>();
                cam.nearClipPlane = .05f; cam.farClipPlane = 200; cam.clearFlags = CameraClearFlags.SolidColor; cam.fieldOfView = 26; cam.aspect = Width / (float)Height;
                var key = new GameObject("Key").AddComponent<Light>(); key.type = LightType.Directional; key.intensity = 1.8f; key.transform.rotation = Quaternion.Euler(42, -35, 0);
                RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(.62f, .64f, .70f);
                var sheet = new Texture2D(Width * 3, Height, TextureFormat.RGBA32, false);
                int column = 0;
                foreach (string kind in new[] { "tank", "helicopter", "hoverbike" })
                {
                    var go = new GameObject("Catalog photo " + kind);
                    if (kind == "hoverbike") { var p = go.AddComponent<R25BikePresentation>(); p.Initialize(); p.Show(Vector3.zero, 0, 0, 0, 300, false, -1, true, ""); }
                    else if (kind == "tank") { var p = go.AddComponent<R25ArmourPresentation>(); p.Initialize(); p.Show(Vector3.zero, 0, 0, 0, 1800, 0, false, true, -1); }
                    else { var p = go.AddComponent<R25HelicopterPresentation>(); p.Initialize(); p.Show(Vector3.zero, 0, 0, 0, 600, false, true, -1, false, 0); }
                    // No labels or lines in a photo (no text on vehicles either).
                    foreach (var r in go.GetComponentsInChildren<Renderer>(true)) if (r.GetComponent<TextMesh>() != null || r is LineRenderer) r.enabled = false;
                    Bounds bounds = new Bounds(); bool any = false;
                    foreach (var r in go.GetComponentsInChildren<Renderer>())
                        if (r.enabled && r.gameObject.activeInHierarchy) { if (!any) { bounds = r.bounds; any = true; } else bounds.Encapsulate(r.bounds); }
                    if (!any) throw new Exception("No visible renderers for " + kind);
                    // Three-quarter front view (vehicle forward is +z): fit the bounding sphere in the vertical field of view with 8 % margin.
                    float radius = bounds.extents.magnitude;
                    float distance = radius * 1.08f / Mathf.Sin(cam.fieldOfView * .5f * Mathf.Deg2Rad);
                    Vector3 dir = new Vector3(.78f, .42f, 1f).normalized;
                    cam.transform.position = bounds.center + dir * distance; cam.transform.LookAt(bounds.center);
                    if (R23PlayableBuild.Argument("-v020VehicleViews") == "yes")
                    {
                        int view = 0; foreach (var d in new[] { new Vector3(.78f, .42f, 1f), new Vector3(0, .12f, 1f), new Vector3(1f, .1f, 0), new Vector3(-.7f, .5f, -1f), new Vector3(.05f, 1f, -.2f) })
                        { cam.transform.position = bounds.center + d.normalized * distance; cam.transform.LookAt(bounds.center); var shot = Render(cam, new Color(.36f, .34f, .42f)); File.WriteAllBytes(Path.Combine(output, kind + "-" + view++ + ".png"), shot.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(shot); }
                        UnityEngine.Object.DestroyImmediate(go); continue;
                    }
                    // The sphere around a vehicle leaves half the card empty, so aim at what was printed and close in on it (three times, as the aim turns the camera).
                    float opening = cam.fieldOfView;
                    for (int pass = 0; pass < 3; pass++) CloseIn(cam);
                    var black = Render(cam, Color.black); var white = Render(cam, Color.white);
                    cam.fieldOfView = opening;
                    var photo = new Texture2D(Width, Height, TextureFormat.RGBA32, false);
                    var b = black.GetPixels(); var w = white.GetPixels(); var o = new Color[b.Length];
                    for (int i = 0; i < b.Length; i++)
                    {
                        float a = Mathf.Clamp01(1f - ((w[i].r - b[i].r) + (w[i].g - b[i].g) + (w[i].b - b[i].b)) / 3f);
                        o[i] = a < .004f ? new Color(0, 0, 0, 0) : new Color(Mathf.Clamp01(b[i].r / a), Mathf.Clamp01(b[i].g / a), Mathf.Clamp01(b[i].b / a), a);
                    }
                    photo.SetPixels(o); photo.Apply();
                    string path = Folder + "/vehicle_" + kind + ".png";
                    File.WriteAllBytes(path, photo.EncodeToPNG());
                    var panel = new Color(14 / 255f, 11 / 255f, 20 / 255f, 1);
                    for (int y = 0; y < Height; y++) for (int x = 0; x < Width; x++) { var c = o[y * Width + x]; sheet.SetPixel(column * Width + x, y, Color.Lerp(panel, new Color(c.r, c.g, c.b, 1), c.a)); }
                    column++;
                    UnityEngine.Object.DestroyImmediate(black); UnityEngine.Object.DestroyImmediate(white); UnityEngine.Object.DestroyImmediate(photo); UnityEngine.Object.DestroyImmediate(go);
                    Import(path);
                    Debug.Log("V020 VEHICLE PHOTO " + kind + " -> " + path + " radius=" + radius.ToString("F2"));
                }
                sheet.Apply(); File.WriteAllBytes(Path.Combine(output, "vehicle-photos-on-panel.png"), sheet.EncodeToPNG());
                File.WriteAllText(Path.Combine(output, "success.txt"), "3 catalog vehicle photos written to " + Folder + " (vehicle_tank, vehicle_helicopter, vehicle_hoverbike)\n");
                EditorSceneManager.CloseScene(scene, true);
                EditorApplication.Exit(0);
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(2); }
        }

        /// <summary>Turns the camera to the middle of what it sees and narrows the lens until that fills 94 % of the card one way.</summary>
        static void CloseIn(Camera cam)
        {
            var black = Render(cam, Color.black); var white = Render(cam, Color.white); var b = black.GetPixels(); var w = white.GetPixels();
            int x0 = Width, x1 = -1, y0 = Height, y1 = -1;
            for (int i = 0; i < b.Length; i++)
            {
                if (1f - (w[i].g - b[i].g) < .35f) continue;
                int x = i % Width, y = i / Width; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
            }
            UnityEngine.Object.DestroyImmediate(black); UnityEngine.Object.DestroyImmediate(white);
            if (x1 < 0) return;
            float fill = Mathf.Max((x1 - x0 + 1f) / Width, (y1 - y0 + 1f) / Height) / .94f;
            var ray = cam.ViewportPointToRay(new Vector3((x0 + x1 + 1f) * .5f / Width, (y0 + y1 + 1f) * .5f / Height, 0));
            cam.transform.rotation = Quaternion.LookRotation(ray.direction, Vector3.up);
            cam.fieldOfView = Mathf.Clamp(2f * Mathf.Atan(Mathf.Tan(cam.fieldOfView * .5f * Mathf.Deg2Rad) * fill) * Mathf.Rad2Deg, 2f, 60f);
        }

        static Texture2D Render(Camera cam, Color background)
        {
            cam.backgroundColor = background;
            const int Over = 4; int W = Width * Over, H = Height * Over; // drawn four times as large, then averaged: smooth edges without the driver's help
            var rt = RenderTexture.GetTemporary(W, H, 24, RenderTextureFormat.ARGB32);
            cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt;
            var large = new Texture2D(W, H, TextureFormat.RGBA32, false);
            large.ReadPixels(new Rect(0, 0, W, H), 0, 0); var from = large.GetPixels32(); UnityEngine.Object.DestroyImmediate(large);
            cam.targetTexture = null; RenderTexture.active = null; RenderTexture.ReleaseTemporary(rt);
            var to = new Color32[Width * Height];
            for (int y = 0; y < Height; y++) for (int x = 0; x < Width; x++)
            {
                int r = 0, g = 0, b = 0, a = 0;
                for (int v = 0; v < Over; v++) for (int u = 0; u < Over; u++) { var c = from[(y * Over + v) * W + x * Over + u]; r += c.r; g += c.g; b += c.b; a += c.a; }
                const int n = Over * Over; to[y * Width + x] = new Color32((byte)(r / n), (byte)(g / n), (byte)(b / n), (byte)(a / n));
            }
            var pixels = new Texture2D(Width, Height, TextureFormat.RGBA32, false); pixels.SetPixels32(to); pixels.Apply();
            return pixels;
        }

        /// <summary>Same importer settings as the other source UI icons (the revive icon), so it reads as RGBA without mipmaps or compression surprises.</summary>
        static void Import(string path)
        {
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
            var reference = AssetImporter.GetAtPath(Folder + "/backpack_r23_revive.png") as TextureImporter;
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (reference == null || importer == null) throw new Exception("Texture importer missing for " + path);
            var settings = new TextureImporterSettings(); reference.ReadTextureSettings(settings); importer.SetTextureSettings(settings);
            importer.textureCompression = reference.textureCompression; importer.maxTextureSize = reference.maxTextureSize;
            foreach (var platform in new[] { "Android", "Standalone" })
            {
                var s = reference.GetPlatformTextureSettings(platform); s.name = platform; importer.SetPlatformTextureSettings(s);
            }
            importer.SaveAndReimport();
        }
    }
}
#endif
