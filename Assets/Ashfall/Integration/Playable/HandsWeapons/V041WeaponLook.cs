#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>0.4.1, editor only: pictures of what is in the hand. Started by V041WeaponLookRun (Editor/Playable) with -look sights|wheel.</summary>
    public static partial class V041WeaponLook
    {
        public static readonly StringBuilder Report = new StringBuilder(); public static int Failures; static Camera eye; static Transform stage; static Material wall;
        static void Need(bool ok, string what) { Report.AppendLine((ok ? "ok   " : "FAIL ") + what); if (!ok) Failures++; }
        public static IEnumerator Run(string jobs, string output, string only)
        {
            Report.Clear(); Failures = 0; stage = new GameObject("V041 look").transform; var sun = new GameObject("Sun").AddComponent<Light>(); sun.type = LightType.Directional; sun.intensity = 1.3f; sun.transform.rotation = Quaternion.Euler(48, -32, 0); RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(.55f, .57f, .62f);
            eye = new GameObject("Eye").AddComponent<Camera>(); eye.enabled = false; eye.nearClipPlane = .02f; eye.farClipPlane = 300; eye.clearFlags = CameraClearFlags.SolidColor; eye.stereoTargetEye = StereoTargetEyeMask.None;
            float until = Time.realtimeSinceStartup + 40; bool started = R26WeaponSkins.Host != null; while (started && !R26WeaponSkins.Loaded && R26WeaponSkins.Failure == null && Time.realtimeSinceStartup < until) yield return null; Need(R26WeaponSkins.Loaded, "weapon skins loaded");
            R26WeaponSkins.TextureReleaseDelay = .05f;
            foreach (var job in jobs.Split(','))
            {
                if (job == "sights") yield return Sights(output, only); else if (job == "wheel") yield return Wheel(output); else if (job == "scopes") Scopes(output); else if (job == "hands") yield return Ashfall.Integration.Playable.Speed.Pit.V041HandsLook.Go(eye, output, Need); else Need(false, "job " + job);
            }
        }
        static Texture2D Take(int w, int h, Color back)
        {
            eye.backgroundColor = back; eye.aspect = (float)w / h; var target = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.Default, RenderTextureReadWrite.Default, 4); eye.targetTexture = target; eye.Render(); RenderTexture.active = target;
            var picture = new Texture2D(w, h, TextureFormat.RGB24, false); picture.ReadPixels(new Rect(0, 0, w, h), 0, 0); picture.Apply(); eye.targetTexture = null; RenderTexture.active = null; RenderTexture.ReleaseTemporary(target); return picture;
        }
        static void Sheet(List<Texture2D> tiles, int columns, string file)
        {
            if (tiles.Count == 0) return; int w = tiles[0].width, h = tiles[0].height, rows = (tiles.Count + columns - 1) / columns; var sheet = new Texture2D(columns * w, rows * h, TextureFormat.RGB24, false);
            for (int i = 0; i < tiles.Count; i++) { sheet.SetPixels32(i % columns * w, (rows - 1 - i / columns) * h, w, h, tiles[i].GetPixels32()); UnityEngine.Object.Destroy(tiles[i]); }
            sheet.Apply(); File.WriteAllBytes(file, sheet.EncodeToJPG(92)); UnityEngine.Object.Destroy(sheet);
        }

        // ---------- the marks in the two scopes on bright, sky and dark, and the MP9 laser on a far wall ----------
        static void Scopes(string output)
        {
            var tiles = new List<Texture2D>(); var backs = new[] { Color.white, new Color(.45f, .68f, .95f), new Color(.05f, .06f, .10f) }; eye.transform.SetPositionAndRotation(new Vector3(0, 50, 0), Quaternion.identity); var p = eye.transform.position;
            foreach (var name in new[] { "R23SprScope", "R24AwpScope" }) foreach (var back in backs)
                {
                    var shader = Resources.Load<Shader>(name); Need(shader != null && shader.isSupported, name + " shader"); if (shader == null) continue; bool spr = name == "R23SprScope"; var mat = new Material(shader); var view = new Texture2D(256, 256, TextureFormat.RGB24, false); var dots = new Color[256 * 256];
                    for (int i = 0; i < dots.Length; i++) { int x = i % 256, y = i / 256; dots[i] = y < 70 ? Color.Lerp(back, new Color(.5f, .5f, .48f), .45f) : (x / 32 + y / 32) % 2 == 0 ? back : back * .93f; } view.SetPixels(dots); view.Apply();
                    var quad = GameObject.CreatePrimitive(PrimitiveType.Quad); UnityEngine.Object.DestroyImmediate(quad.GetComponent<Collider>()); quad.GetComponent<MeshRenderer>().sharedMaterial = mat;
                    if (spr)
                    {
                        const float size = .034f, lens = .12f; quad.transform.position = p + Vector3.forward * lens; quad.transform.localScale = new Vector3(size, size, 1); mat.SetTexture("_OpticalLeft", view); mat.SetTexture("_OpticalRight", view); mat.SetFloat("_Closed", 0); mat.SetFloat("_Magnification", R23SprScopeMath.Magnification); mat.SetFloat("_RoundAperture", 1); mat.SetFloat("_PackVignette", 1); mat.SetFloat("_ReticleAspect", 1);
                        foreach (var set in new[] { "_CaptureRight", "_OpticRight" }) mat.SetVector(set, Vector3.right); foreach (var set in new[] { "_CaptureUp", "_OpticUp" }) mat.SetVector(set, Vector3.up); foreach (var set in new[] { "_CaptureForward", "_OpticForward" }) mat.SetVector(set, Vector3.forward);
                        float reach = lens + R23SprScopeMath.ReticleDepth, half = size * .5f * reach / lens; mat.SetVector("_ReticleCenter", p + Vector3.forward * reach); mat.SetVector("_ReticleHalfExtent", new Vector4(half, half, 0, 0)); float t = size * .5f / lens / R23SprScopeMath.Magnification * 1.1f; mat.SetVector("_TangentLeft", new Vector4(t, t, 0, 0)); mat.SetVector("_TangentRight", new Vector4(t, t, 0, 0)); eye.fieldOfView = 26;
                    }
                    else { quad.transform.position = p + Vector3.forward; mat.SetTexture("_OpticalView", view); mat.SetVector("_ViewRight", Vector3.right); mat.SetFloat("_AngularScale", 1f / 3); mat.SetFloat("_HighZoom", 0); eye.fieldOfView = 42; }
                    tiles.Add(Take(700, 700, new Color(.3f, .3f, .32f))); UnityEngine.Object.DestroyImmediate(quad); UnityEngine.Object.Destroy(mat); UnityEngine.Object.Destroy(view);
                }
            var rail = new GameObject("Laser").transform; rail.position = p; var laser = new R23Mp9Laser(rail); foreach (var back in backs)
            {
                var far = GameObject.CreatePrimitive(PrimitiveType.Quad); UnityEngine.Object.DestroyImmediate(far.GetComponent<Collider>()); far.transform.position = p + Vector3.forward * 25; far.transform.localScale = new Vector3(14, 9, 1); var paint = new Material(Shader.Find("Universal Render Pipeline/Unlit")); paint.SetColor("_BaseColor", back * .9f); far.GetComponent<MeshRenderer>().sharedMaterial = paint;
                laser.Present(p + new Vector3(.12f, -.16f, .5f), p + new Vector3(0, 0, 25), p, Vector3.right, true); Need(laser.Visible, "laser on"); eye.fieldOfView = 28; tiles.Add(Take(700, 700, new Color(.3f, .3f, .32f))); UnityEngine.Object.DestroyImmediate(far); UnityEngine.Object.Destroy(paint);
            }
            laser.Dispose(); UnityEngine.Object.Destroy(rail.gameObject); Sheet(tiles, 3, Path.Combine(output, "scopes.jpg"));
        }

        // ---------- every sight, in every skin, from the eye that aims and from the side ----------
        static IEnumerator Sights(string output, string only)
        {
            var scales = new Dictionary<string, float> { { "mk18", .92f }, { "m1014", 1 }, { "mp5", .684f }, { "mp9", 1 }, { "rfb", .8f }, { "akm", .945f }, { "cx4", .855f }, { "fal", 1.037875f }, { "s85", 1.12f }, { "magnum", .84f }, { "hyper2", 1 } };
            foreach (var pair in scales)
            {
                string id = pair.Key; float scale = pair.Value; if (!string.IsNullOrEmpty(only) && Array.IndexOf(only.Split('+'), id) < 0) continue; string was = R26WeaponSkins.Selected(id);
                var model = new GameObject("Look " + id).transform; model.SetParent(stage, false); model.localScale = Vector3.one * scale; var visuals = new R23Visuals(); var data = R26WeaponSkins.ProfileData(id);
                foreach (var art in data.arts)
                {
                    var node = new GameObject(art.name).transform; node.SetParent(model, false); yield return visuals.Load(art.name, node); if (art.parts == null) continue; // the parts in their rest places, as in the menu pictures
                    foreach (var part in art.parts) if (part.offset != null && part.offset.Length == 3) foreach (var r in node.GetComponentsInChildren<MeshRenderer>(true)) if (r.name.EndsWith("/" + part.index, StringComparison.Ordinal)) r.transform.localPosition = new Vector3(part.offset[0], part.offset[1], part.offset[2]);
                }
                var bore = new GameObject("Bore").transform; bore.SetParent(stage, false); bore.position = new Vector3(0, (id == "magnum" ? .065f : .045f) * scale, .5f); R23ReflexOptic optic = null;
                if (id == "mk18") (optic = model.gameObject.AddComponent<R23ReflexOptic>()).Initialize(scale, bore);
                else if (id == "m1014") (optic = model.gameObject.AddComponent<R23ReflexOptic>()).Initialize(1, bore, .139f);
                else if (id == "mp5") (optic = model.gameObject.AddComponent<R23ReflexOptic>()).Initialize(scale, bore, .1562321866f, .75f);
                else if (id == "mp9") (optic = model.gameObject.AddComponent<R23ReflexOptic>()).Initialize(scale, bore, .1180628157f, .75f);
                else if (id == "akm") (optic = model.gameObject.AddComponent<R23ReflexOptic>()).InitializeAkRings();
                else if (id == "cx4") (optic = model.gameObject.AddComponent<R23ReflexOptic>()).InitializeCx4Rings(bore);
                else if (id == "hyper2") (optic = model.gameObject.AddComponent<R23ReflexOptic>()).InitializeWindow(bore, new Vector3(0f, 0.128f, 0.112f), new Vector2(0.038f, 0.038f));
                else if (id == "magnum") { var mount = new GameObject("Magnum dual ring sight").transform; mount.SetParent(model, false); optic = mount.gameObject.AddComponent<R23ReflexOptic>(); optic.InitializeCx4Rings(bore, .118f, .480f, .065f, .110f, .295f); optic.Wear("magnum"); }
                else { model.gameObject.AddComponent<SourceCatalog5Optics>().Initialize(id, scale, bore); optic = model.GetComponent<R23ReflexOptic>(); }
                R23ReflexOptic.Bind(model, id, bore); var tiles = new List<Texture2D>(); int skins = 0;
                foreach (var option in R26WeaponSkins.Options(id))
                {
                    if (!R26WeaponSkins.Select(id, option.Id)) continue; skins++; for (int i = 0; i < 4; i++) yield return null;
                    var middle = optic.Window != null ? optic.Window.position : optic.RearReference.position; var front = optic.FrontReference; var line = front != null ? (front.position - middle).normalized : Vector3.forward;
                    // From the eye: 25 pixels to a degree, as in the headset.
                    eye.fieldOfView = 24; eye.transform.SetPositionAndRotation(middle - line * .34f, Quaternion.LookRotation(line)); tiles.Add(Take(600, 600, new Color(.93f, .93f, .90f))); tiles.Add(Take(600, 600, new Color(.045f, .045f, .06f))); tiles.Add(Take(600, 600, new Color(.42f, .66f, .95f)));
                    eye.fieldOfView = 26; var off = new Vector3(-.26f, .17f, -.30f); eye.transform.SetPositionAndRotation(middle + off + new Vector3(0, -.015f, .02f), Quaternion.LookRotation(-off)); tiles.Add(Take(600, 600, new Color(.50f, .52f, .55f)));
                }
                Sheet(tiles, 4, Path.Combine(output, "sights-" + id + ".jpg")); Need(skins > 0, id + ": " + skins + " skins drawn"); R26WeaponSkins.Select(id, was); UnityEngine.Object.Destroy(model.gameObject); UnityEngine.Object.Destroy(bore.gameObject); visuals.Dispose(); yield return Tidy();
            }
        }
        static IEnumerator Tidy() { float until = Time.realtimeSinceStartup + .4f; while (Time.realtimeSinceStartup < until) yield return null; yield return Resources.UnloadUnusedAssets(); GC.Collect(); }

        // ---------- the held-A wheel with the guns in the skins they wear ----------
        static IEnumerator Wheel(string output)
        {
            var head = new GameObject("Head").transform; head.SetParent(stage, false); head.position = new Vector3(0, 1.6f, 0); var wheel = new GameObject("Wheel").AddComponent<Ashfall.Integration.Playable.Input.R23WeaponWheel>(); wheel.Initialize(head, (id, hand) => true); Need(wheel.Ready, "wheel ready " + wheel.Failure);
            var hands = new[] { new[] { "mk18", "akm", "spr", "magnum", "knife" }, new[] { "m1014", "mp5", "p90", "matadors", "gl40" }, new[] { "m60", "awp", "px4", "cx4", "frag" } }; var tiles = new List<Texture2D>(); int least = 99; float worst = 0;
            for (int turn = 0; turn < 6; turn++)
            {
                var ids = hands[turn % 3]; var was = new Dictionary<string, string>(); var slots = new List<Ashfall.Integration.Playable.Input.R23WeaponWheelSlot>();
                foreach (var id in ids) { var options = R26WeaponSkins.Options(id); was[id] = R26WeaponSkins.Selected(id); if (options.Count > 0) R26WeaponSkins.Select(id, options[turn < 3 ? 0 : Mathf.Min(options.Count - 1, 2)].Id); }
                for (int i = 0; i < ids.Length; i++) slots.Add(new Ashfall.Integration.Playable.Input.R23WeaponWheelSlot("fixture/" + ids[i], ids[i].ToUpperInvariant(), ids[i], "", true, 1 + (i + turn) % 5));
                wheel.SetInventorySlots(5, slots.ToArray()); int want = 0; foreach (var id in ids) if (R26WeaponSkins.IsSkinnable(id)) want++;
                float began = Time.realtimeSinceStartup, last = began, slow = 0; while (wheel.RealPictures < want && Time.realtimeSinceStartup < began + 40) { yield return null; float now = Time.realtimeSinceStartup; slow = Mathf.Max(slow, now - last); last = now; }
                Need(wheel.RealPictures == want, "wheel " + turn + ": " + wheel.RealPictures + " of " + want + " real pictures, " + wheel.DrawnIcons + " icons, in " + (Time.realtimeSinceStartup - began).ToString("0.0") + " s, slowest frame " + (slow * 1000).ToString("0") + " ms"); worst = Mathf.Max(worst, slow); least = Mathf.Min(least, wheel.RealPictures);
                var aim = new Ray(head.position, Vector3.forward); wheel.Step(.05f, false, true, aim, Vector3.zero); for (int i = 0; i < 40 && !wheel.Active; i++) wheel.Step(.05f, true, true, aim, Vector3.zero); Need(wheel.Active, "wheel open"); wheel.Step(.05f, true, true, new Ray(head.position, (wheel.FixtureSectorPoint(0) - head.position).normalized), Vector3.zero); yield return null;
                eye.transform.SetPositionAndRotation(head.position, Quaternion.LookRotation(wheel.Center - head.position)); eye.fieldOfView = 50; tiles.Add(Take(1000, 1000, turn % 2 == 0 ? new Color(.35f, .40f, .47f) : new Color(.75f, .77f, .80f))); wheel.Cancel(); foreach (var pair in was) R26WeaponSkins.Select(pair.Key, pair.Value); yield return Tidy();
            }
            Sheet(tiles, 3, Path.Combine(output, "wheel.jpg")); Report.AppendLine("     slowest frame while pictures are made: " + (worst * 1000).ToString("0") + " ms, " + R26WeaponSkinThumbnails.PictureCount + " pictures kept"); UnityEngine.Object.Destroy(wheel.gameObject);
        }
    }
}
#endif
