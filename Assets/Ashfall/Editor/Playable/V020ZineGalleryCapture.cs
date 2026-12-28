#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using System.Reflection;
using System.Text;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.0 UI step 1 verification: a component gallery (every zine component in every state: idle, hover, pressed,
    /// disabled, chosen) on the STAND at 0.65 m, and the same kit at WALL distance, rendered at Quest 3 per-eye
    /// resolution (2064 x 2208, 96° vertical), plus ZineSizeCheck on each. Run:
    ///   tools/unity.sh -executeMethod Ashfall.Editor.Playable.V020ZineGalleryCapture.Run -zineGalleryOutput &lt;new folder&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V020ZineGalleryCapture
    {
        const string Key = "WarpSpeed.V020ZineGallery";
        public const int Width = 2064, Height = 2208;
        public const float VerticalFov = 96f;
        static V020ZineGalleryCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-zineGalleryOutput");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-zineGalleryOutput required");
            Directory.CreateDirectory(output);
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            DetachTrailSmoke();
            SessionState.SetString(Key, output);
            EditorApplication.isPlaying = true;
        }

        internal static void DetachTrailSmoke()
        {
            // V010TrailBuildSmoke's play-mode hook takes over every play session (see V010HudEvidence); detach it.
            var trail = typeof(V020ZineGalleryCapture).Assembly.GetType("Ashfall.Editor.Playable.V010TrailBuildSmoke");
            var hook = trail == null ? null : trail.GetMethod("Changed", BindingFlags.Static | BindingFlags.NonPublic);
            if (hook != null) EditorApplication.playModeStateChanged -= (Action<PlayModeStateChange>)Delegate.CreateDelegate(typeof(Action<PlayModeStateChange>), hook);
        }

        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, "");
            if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode)
                EditorApplication.delayCall += () =>
                {
                    try { Capture(output); }
                    catch (Exception e) { File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString()); Debug.LogException(e); }
                    EditorApplication.isPlaying = false;
                };
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                SessionState.EraseString(Key);
                EditorApplication.Exit(File.Exists(Path.Combine(output, "success.txt")) ? 0 : 2);
            }
        }

        internal static Camera Eye(string name, Color background)
        {
            var eye = new GameObject(name).AddComponent<Camera>();
            eye.enabled = false;
            eye.clearFlags = CameraClearFlags.SolidColor;
            eye.backgroundColor = background;
            eye.fieldOfView = VerticalFov;
            eye.aspect = (float)Width / Height;
            eye.nearClipPlane = .02f;
            eye.farClipPlane = 200f;
            eye.stereoTargetEye = StereoTargetEyeMask.None;
            return eye;
        }

        static void Capture(string output)
        {
            var report = new StringBuilder();
            int failures = 0;
            foreach (var zone in new[] { ZineZone.Stand, ZineZone.Wall })
            {
                var eye = Eye("Gallery eye", new Color(.07f, .07f, .09f));
                var root = BuildGallery(zone);
                Snap(root);
                Save(eye, Path.Combine(output, "gallery-" + zone.ToString().ToLowerInvariant() + ".png"));
                failures += ZineSizeCheck.Check(root, eye.transform.position, report, true);
                UnityEngine.Object.DestroyImmediate(root.gameObject);
                UnityEngine.Object.DestroyImmediate(eye.gameObject);
            }
            File.WriteAllText(Path.Combine(output, "size-check.txt"), report.ToString());
            File.WriteAllText(Path.Combine(output, "meshes.txt"), "Torn mesh cache entries: " + TornMesh.CachedMeshes + "\n");
            if (failures == 0) File.WriteAllText(Path.Combine(output, "success.txt"), "Zine gallery: 8 components x 5 states at STAND and WALL; ZineSizeCheck PASS.\n");
            else File.WriteAllText(Path.Combine(output, "error.txt"), failures + " size/visibility failures; see size-check.txt\n");
        }

        static void Snap(Transform root)
        {
            Canvas.ForceUpdateCanvases();
            foreach (var t in root.GetComponentsInChildren<TMPro.TMP_Text>(true)) t.ForceMeshUpdate();
        }

        static readonly ZineState[] States = { ZineState.Idle, ZineState.Hover, ZineState.Pressed, ZineState.Disabled, ZineState.Chosen };

        /// <summary>Rows of components, five state columns, laid out in degrees at the zone distance.</summary>
        static Transform BuildGallery(ZineZone zone)
        {
            float d = ZineTheme.Distance(zone);
            Func<float, float> deg = a => ZineTheme.Deg(a, d);
            var root = new GameObject("Zine gallery " + zone).transform;
            root.gameObject.layer = ZineText.UiLayer;
            // Items are placed on a sphere of the zone radius, each facing the eye at the origin, so the size check
            // measures every component at its design distance (a flat 70° sheet would push the corners 30 % farther).

            float colPitch = 14.5f, x0 = -colPitch * 2f + 3f, top = 26f, rowPitch = 7.2f;
            var header = ZineText.Create(root, "Title", "CUT & PASTE COMPONENTS · " + zone.ToString().ToUpperInvariant() + " " + d.ToString("F2") + " M", ZineFont.Anton, 2.2f, d, ZineTheme.PaperShown, deg(70f));
            Place(header.transform, 0f, top + 6f, d);
            string[] names = { "IDLE", "HOVER", "PRESSED", "DISABLED", "CHOSEN" };
            for (int c = 0; c < 5; c++)
            {
                var h = ZineText.Create(root, "Column " + names[c], names[c], ZineFont.BarlowBold, ZineTheme.MenuText, d, ZineTheme.Gold, deg(11f));
                Place(h.transform, x0 + c * colPitch, top + 1.2f, d);
            }
            string[] rows = { "CHIP", "TEAR TAB", "STICKER", "TAPE SLIDER", "LANE", "PHOTO CARD", "INDEX TAB", "STAMP" };
            var photo = Resources.Load<Texture2D>("R24OutfitThumbnails/000");
            for (int r = 0; r < rows.Length; r++)
            {
                float y = top - 3.2f - r * rowPitch - (r >= 6 ? 4.5f : 0f);
                if (r == 5) y -= 2.2f;
                var label = ZineText.Create(root, "Row " + rows[r], rows[r], ZineFont.BarlowBold, ZineTheme.MenuText, d, ZineTheme.PaperShown, deg(9f), TMPro.TextAlignmentOptions.Right);
                Place(label.transform, -40f, y, d);
                for (int c = 0; c < 5; c++)
                {
                    int seed = r * 10 + c + 1;
                    ZineControl control = null;
                    switch (r)
                    {
                        case 0: control = ZineChip.Create(root, "SETTINGS", new Vector2(deg(9f), deg(3.4f)), zone, seed); break;
                        case 1: control = ZineTearTab.Create(root, "PLAY NOW", new Vector2(deg(10.5f), deg(4.6f)), zone, c == 2, seed); break;
                        case 2: control = ZineSticker.Create(root, "TEAMS", new Vector2(deg(9f), deg(4.4f)), zone, ZineTheme.Gold, "ON", seed); break;
                        case 3: control = ZineTapeSlider.Create(root, "VOLUME", new Vector2(deg(13f), deg(5.4f)), zone, 0f, 1f, .1f, .6f, seed); break;
                        case 4: control = ZineLane.Create(root, "BOTS", new Vector2(deg(14f), deg(3.6f)), zone, new[] { "EASY", "NORMAL", "HARD" }, 1, seed); break;
                        case 5: control = ZinePhotoCard.Create(root, "OUTFIT", c == 3 ? null : photo, ZineFamily.Rifle, new Vector2(deg(11f), deg(9.5f)), zone, "WEARING", seed); break;
                        case 6: control = ZineIndexTab.Create(root, "OUTFITS", new Vector2(deg(10f), deg(3.4f)), zone, seed); break;
                    }
                    if (r == 7)
                    {
                        // Stamps are always printed on paper.
                        var paper = new GameObject("Stamp paper").transform;
                        paper.gameObject.layer = root.gameObject.layer; paper.SetParent(root, false);
                        TornMesh.Sheet(paper, "Paper", new Vector2(deg(12f), deg(5f)), seed, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, deg(.25f));
                        Place(paper, x0 + c * colPitch, y, d + .002f);
                        var stamp = ZineStamp.Create(root, new[] { "DONE", "IN", "MVP", "WEARING", "ON" }[c], zone, ZineTheme.RowTitle, seed);
                        var spin = stamp.transform.localRotation;
                        Place(stamp.transform, x0 + c * colPitch, y, d);
                        stamp.transform.rotation *= spin;
                        continue;
                    }
                    Place(control.transform, x0 + c * colPitch, y, d);
                    control.DisabledReason = r == 1 ? "WAITING FOR HOST" : "LOCKED IN THIS MODE";
                    control.ShowState(States[c], States[c] == ZineState.Disabled && (r == 0 || r == 1));
                    if (r == 1 && States[c] == ZineState.Pressed) ((ZineTearTab)control).ShowHold(.6f);
                }
            }
            // Text-size ladder: the zone's floor, menu, HUD-label and row-title sizes, so the size check covers them.
            float ly = -39.5f;
            var ladder = new[] { (ZineTheme.FloorText, "1.0° FLOOR · caption", ZineFont.BarlowSemiBold), (ZineTheme.MenuText, "1.3° MENU · Barlow Bold", ZineFont.BarlowBold),
                (ZineTheme.RowTitle, "2.0° ROW TITLE · ANTON", ZineFont.Anton), (ZineTheme.RowTitle, "scrawl · marker", ZineFont.Marker) };
            for (int i = 0; i < ladder.Length; i++)
            {
                var t = ZineText.Create(root, "Ladder " + i, ladder[i].Item2, ladder[i].Item3, ladder[i].Item1, d, ZineTheme.PaperShown, deg(30f));
                Place(t.transform, (i % 2 == 0 ? -17f : 19f), ly - (i / 2) * 3.8f, d);
            }
            return root;
        }

        /// <summary>Puts <paramref name="t"/> at azimuth/elevation (degrees) on a sphere of radius <paramref name="d"/> round the origin, facing it.</summary>
        internal static void Place(Transform t, float azimuth, float elevation, float d)
        {
            var dir = Quaternion.Euler(-elevation, azimuth, 0f) * Vector3.forward;
            t.position = dir * d;
            t.rotation = Quaternion.LookRotation(dir, Vector3.up);
        }

        internal static void Save(Camera eye, string path, int width = Width, int height = Height)
        {
            var target = RenderTexture.GetTemporary(width, height, 24, RenderTextureFormat.Default, RenderTextureReadWrite.Default, 4);
            eye.targetTexture = target;
            eye.Render();
            RenderTexture.active = target;
            var pixels = new Texture2D(width, height, TextureFormat.RGB24, false);
            pixels.ReadPixels(new Rect(0, 0, width, height), 0, 0);
            pixels.Apply();
            File.WriteAllBytes(path, pixels.EncodeToPNG());
            eye.targetTexture = null;
            RenderTexture.active = null;
            RenderTexture.ReleaseTemporary(target);
            UnityEngine.Object.DestroyImmediate(pixels);
        }
    }
}
#endif
