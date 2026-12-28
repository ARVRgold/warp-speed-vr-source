#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Menu card pictures for the weapon-skin picker. Each gun is assembled in its rest pose (the same art files and part
    // offsets the game uses), then rendered once per skin by a private camera that only sees layer 29. The rig stays
    // inactive except during its own render, so it never shows in the world or the headset.
    // Kept cheap: each picture is a plain 240 x 150 colour texture (141 KB; the anti-aliased target with depth is a
    // shared temporary), a painted skin's full maps are held only while its picture renders, and a gun's rig is taken
    // down (meshes and its share of the original textures) once its queued pictures are done.
    public static class R26WeaponSkinThumbnails
    {
        public const int Width = 240, Height = 150;
        internal const int PictureLayer = 29;
        const int Layer = PictureLayer;
        sealed class Rig { public Transform Root, TwinRoot; public R23Visuals Visuals; public readonly List<Part> Parts = new List<Part>(); public Bounds Bounds; public bool Ready, Failed, Sight; }
        sealed class Part { public MeshFilter Filter, TwinFilter; public MeshRenderer Renderer, TwinRenderer; public Mesh Original; public Material Material; public string Art; public int Index; }
        static readonly Dictionary<string, Rig> rigs = new Dictionary<string, Rig>(StringComparer.Ordinal);
        static readonly Dictionary<string, RenderTexture> pictures = new Dictionary<string, RenderTexture>(StringComparer.Ordinal);
        static readonly Queue<string> pending = new Queue<string>();
        static readonly HashSet<string> queued = new HashSet<string>(StringComparer.Ordinal);
        static Camera camera; static bool pumping;
        public static event Action Changed;

        // The picture for this gun in this skin, or null while it is still being made (Changed fires when it is ready).
        public static Texture Picture(string profile, string skin)
        {
            if (!R26WeaponSkins.IsSkinnable(profile)) return null;
            return Ask(profile, skin, profile + "|" + skin, false);
        }
        // 0.4.1: the same gun cut out (a clear background, colors already multiplied by alpha), for the wheel. A picture made before the gun's
        // sight was known is made once more when it is; until then the old one stays.
        public const int CutWidth = 320, CutHeight = 160;
        const string CutMark = "#cut"; static readonly HashSet<string> sightless = new HashSet<string>(StringComparer.Ordinal);
        public static Texture Cut(string profile, string skin)
        {
            if (!R26WeaponSkins.IsSkinnable(profile)) return null; string key = profile + "|" + skin + CutMark;
            return Ask(profile, skin, key, sightless.Contains(key) && R26WeaponSkins.SightOf(profile, out _, out _));
        }
        static Texture Ask(string profile, string skin, string key, bool again)
        {
            RenderTexture picture; bool ready = pictures.TryGetValue(key, out picture) && picture != null && picture.IsCreated();
            if (ready && !again) return picture;
            R26WeaponSkins.PictureMapsAvailable(profile, skin, out bool failed);
            if (failed) return ready ? picture : null;
            if (queued.Add(key)) pending.Enqueue(key);
            if (!pumping) { pumping = true; R26WeaponSkins.Host.StartCoroutine(Pump()); }
            return ready ? picture : null;
        }
        public static int PictureCount { get { return pictures.Count; } }
        public static int RigCount { get { return rigs.Count; } }

        static IEnumerator Pump()
        {
            try
            {
                while (pending.Count > 0)
                {
                    while (!R26WeaponSkins.Loaded) { if (R26WeaponSkins.Failure != null) yield break; yield return null; }
                    string key = pending.Peek(); string profile = key.Substring(0, key.IndexOf('|')), skin = key.Substring(key.IndexOf('|') + 1); if (skin.EndsWith(CutMark, StringComparison.Ordinal)) skin = skin.Substring(0, skin.Length - CutMark.Length);
                    Rig rig; if (!rigs.TryGetValue(profile, out rig)) { rig = new Rig(); rigs[profile] = rig; yield return Build(profile, rig); }
                    if (rig.Ready)
                    {
                        // A painted skin's maps are loaded for the render (streamed on the Quest) and let go afterwards.
                        R26WeaponSkins.HoldTextures(profile, skin, true);
                        try
                        {
                            float until = Time.realtimeSinceStartup + 20;
                            bool failed;
                            while (!R26WeaponSkins.PictureMapsAvailable(profile, skin, out failed) && !failed && Time.realtimeSinceStartup < until)
                                yield return null;
                            if (R26WeaponSkins.PictureMapsAvailable(profile, skin, out failed))
                                try { Render(rig, profile, skin, key); } catch (Exception error) { Debug.LogWarning("Weapon skin picture " + key + ": " + error.Message); }
                        }
                        finally { R26WeaponSkins.HoldTextures(profile, skin, false); }
                    }
                    pending.Dequeue(); queued.Remove(key);
                    bool more = false; foreach (var next in pending) if (next.StartsWith(profile + "|", StringComparison.Ordinal)) more = true;
                    if (!more && rig.Ready) { Dispose(profile); if (Changed != null) Changed(); } // a failed rig stays, so it is not retried every frame
                    yield return null;
                }
            }
            finally { pumping = false; }
        }

        static void Dispose(string profile)
        {
            Rig rig; if (!rigs.TryGetValue(profile, out rig)) return;
            rigs.Remove(profile);
            if (rig.Visuals != null) rig.Visuals.Dispose();
            if (rig.Root != null) UnityEngine.Object.Destroy(rig.Root.gameObject);
        }

        static IEnumerator Build(string profile, Rig rig)
        {
            var data = R26WeaponSkins.ProfileData(profile); if (data == null || data.arts == null) { rig.Failed = true; yield break; }
            rig.Root = new GameObject("R26 weapon skin picture rig " + profile) { hideFlags = HideFlags.HideAndDontSave }.transform;
            UnityEngine.Object.DontDestroyOnLoad(rig.Root.gameObject); rig.Root.gameObject.SetActive(false);
            rig.Root.position = new Vector3(0, 4000, 0); rig.Root.rotation = Quaternion.Euler(0, -90, 0); // muzzle to the right, right side to camera
            rig.Visuals = new R23Visuals(R26WeaponSkins.ExplosiveProfile(profile) ? "Explosives" : "HandsWeapons") { SkinRegistration = false };
            foreach (var art in data.arts)
            {
                var node = new GameObject(art.name).transform; node.SetParent(rig.Root, false);
                var load = rig.Visuals.Load(art.name, node); var stack = new Stack<IEnumerator>(); stack.Push(load);
                while (stack.Count > 0)
                {
                    object value; bool more;
                    try { more = stack.Peek().MoveNext(); value = more ? stack.Peek().Current : null; }
                    catch (Exception error) { Debug.LogWarning("Weapon skin picture rig " + profile + ": " + error.Message); rig.Failed = true; yield break; }
                    if (!more) { stack.Pop(); continue; }
                    var nested = value as IEnumerator; if (nested != null) stack.Push(nested); else yield return value;
                }
                var offsets = new Dictionary<int, Vector3>();
                if (art.parts != null) foreach (var part in art.parts) if (part.offset != null && part.offset.Length == 3) offsets[part.index] = new Vector3(part.offset[0], part.offset[1], part.offset[2]);
                foreach (var renderer in node.GetComponentsInChildren<MeshRenderer>(true))
                {
                    int slash = renderer.name.LastIndexOf('/'); int index; if (slash < 0 || !int.TryParse(renderer.name.Substring(slash + 1), out index)) continue;
                    string part = renderer.name.Substring(0, slash);
                    // Spent shell caps and open-chamber mouths are hidden at rest in game; leave them out of the picture.
                    if (part.StartsWith("SpentShellCap", StringComparison.Ordinal) || part.StartsWith("OpenChamberMouth", StringComparison.Ordinal)) { renderer.enabled = false; continue; }
                    Vector3 offset; if (offsets.TryGetValue(index, out offset)) renderer.transform.localPosition = offset;
                    renderer.gameObject.layer = Layer; renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false;
                    var filter = renderer.GetComponent<MeshFilter>();
                    rig.Parts.Add(new Part { Filter = filter, Renderer = renderer, Original = filter.sharedMesh, Material = renderer.sharedMaterial, Art = art.name, Index = index });
                }
            }
            // Code-built parts (the MK18 charging handle, the grapple gun), built as the game builds them. The MK18 handle
            // has no mesh of its own here: as before, the ORIGINAL picture does not show the cube, a skin's picture shows
            // the skin's handle.
            foreach (var code in R26WeaponSkins.CodeArtsOf(profile))
            {
                var host = new GameObject(code.Host).transform; host.SetParent(rig.Root, false); code.BuildForPicture(host);
                foreach (Transform child in host)
                {
                    var renderer = child.GetComponent<MeshRenderer>(); var filter = child.GetComponent<MeshFilter>(); int index;
                    if (renderer == null || filter == null || !code.Match(child, out index)) continue;
                    child.gameObject.layer = Layer; renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false;
                    rig.Parts.Add(new Part { Filter = filter, Renderer = renderer, Original = filter.sharedMesh, Material = renderer.sharedMaterial, Art = code.Art, Index = index });
                }
            }
            // The red dot sight, once the gun in the hand has said where it sits (R41SightHousing). It has a mesh per skin and none of its own.
            string sightArt; Matrix4x4 sightPose;
            if (R26WeaponSkins.SightOf(profile, out sightArt, out sightPose))
            {
                var at = new GameObject(sightArt + "/0") { layer = Layer }.transform; at.SetParent(rig.Root, false); at.localPosition = sightPose.GetColumn(3); at.localRotation = sightPose.rotation; at.localScale = sightPose.lossyScale;
                var filter = at.gameObject.AddComponent<MeshFilter>(); var renderer = at.gameObject.AddComponent<MeshRenderer>(); renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false;
                rig.Parts.Add(new Part { Filter = filter, Renderer = renderer, Art = sightArt, Index = 0 }); rig.Sight = true;
            }
            if (profile == "matadors" || profile == "uzis")
            {
                rig.TwinRoot = new GameObject("Paired weapon").transform;
                rig.TwinRoot.SetParent(rig.Root, false);
                foreach (var part in rig.Parts)
                {
                    var twin = new GameObject(part.Renderer.name) { layer = Layer };
                    twin.transform.SetParent(rig.TwinRoot, false);
                    twin.transform.SetPositionAndRotation(part.Filter.transform.position, part.Filter.transform.rotation);
                    twin.transform.localScale = part.Filter.transform.lossyScale;
                    part.TwinFilter = twin.AddComponent<MeshFilter>();
                    part.TwinRenderer = twin.AddComponent<MeshRenderer>();
                    part.TwinRenderer.shadowCastingMode = ShadowCastingMode.Off;
                    part.TwinRenderer.receiveShadows = false;
                }
            }
            rig.Visuals.ReleaseLoadedBytes();
            bool found = false; var bounds = new Bounds();
            foreach (var part in rig.Parts) { if (part.Original == null) continue; var b = part.Renderer.bounds; if (!found) { bounds = b; found = true; } else bounds.Encapsulate(b); }
            rig.Bounds = bounds; rig.Ready = found;
        }

        static void Render(Rig rig, string profile, string skin, string key)
        {
            EnsureCamera(); bool cut = key.EndsWith(CutMark, StringComparison.Ordinal); int width = cut ? CutWidth : Width, height = cut ? CutHeight : Height; camera.backgroundColor = cut ? Color.clear : new Color(.18f, .19f, .205f, 1);
            if (cut && !rig.Sight) sightless.Add(key); else sightless.Remove(key);
            rig.Root.rotation = Quaternion.Euler(0,-90,0);
            bool sourceScope=profile=="spr" && R26WeaponSkins.ImportedWindow(skin,out _,out _);
            Vector3 view = new Vector3(.24f, .30f, 1f).normalized;
            Quaternion facing = Quaternion.LookRotation(-view, Vector3.up);
            Quaternion worldToView = Quaternion.Inverse(facing);
            Bounds viewBounds = new Bounds(); bool framed = false;
            foreach (var part in rig.Parts)
            {
                Mesh mesh; Material material = null;
                if (skin != R26WeaponSkins.OriginalId && R26WeaponSkins.TryGetSkinMesh(skin, part.Art, part.Index, part.Filter.transform, out mesh)) material = R26WeaponSkins.MaterialFor(skin, profile, true);
                else mesh = part.Original;
                part.Filter.sharedMesh = mesh; part.Renderer.sharedMaterial = material ?? part.Material;
                part.Renderer.enabled = mesh != null && part.Renderer.sharedMaterial != null && !(sourceScope && part.Art=="spr-scope");
                if (part.TwinRenderer != null)
                {
                    part.TwinFilter.sharedMesh = mesh;
                    part.TwinRenderer.sharedMaterial = part.Renderer.sharedMaterial;
                    part.TwinRenderer.enabled = part.Renderer.enabled;
                }
                if (part.Renderer.enabled && mesh.vertexCount > 0)
                    IncludePart(part.Filter, rig.Root.position, worldToView, ref viewBounds, ref framed);
            }
            if (!framed) return;
            if (rig.TwinRoot != null)
            {
                // Stagger the pair in the card so both grips and both muzzle tips are distinguishable.
                var stagger = new Vector3(viewBounds.size.x * .33f, viewBounds.size.y * .68f, viewBounds.size.z + .02f);
                rig.TwinRoot.localPosition = rig.Root.InverseTransformDirection(facing * stagger);
                rig.TwinRoot.localScale = Vector3.one;
                foreach (var part in rig.Parts)
                    if (part.TwinRenderer.enabled && part.TwinFilter.sharedMesh.vertexCount > 0)
                        IncludePart(part.TwinFilter, rig.Root.position, worldToView, ref viewBounds, ref framed);
            }
            // Fit the actual swapped parts in camera space. An orthographic catalog view keeps
            // the muzzle and stock equally legible and leaves the same safety margin on tall props.
            camera.orthographic = true;
            camera.aspect = (float)width / height;
            camera.orthographicSize = Mathf.Max(.001f, Mathf.Max(viewBounds.extents.x / camera.aspect, viewBounds.extents.y) * 1.065f);
            float distance = viewBounds.extents.z + 1f;
            camera.transform.SetPositionAndRotation(rig.Root.position + facing * viewBounds.center + view * distance, facing);
            camera.nearClipPlane = .1f;
            camera.farClipPlane = distance + viewBounds.extents.z + 1f;
            // Rendered anti-aliased with depth into a shared temporary, then resolved into the picture.
            bool fresh = !pictures.TryGetValue(key, out var target) || target == null;
            if (fresh) target = new RenderTexture(width, height, 0, RenderTextureFormat.ARGB32) { name = "R26 weapon skin picture " + key, hideFlags = HideFlags.DontSave };
            RenderTexture work = null;
            try
            {
                if (!target.IsCreated() && !target.Create()) throw new InvalidOperationException("Cannot allocate weapon picture");
                work = RenderTexture.GetTemporary(new RenderTextureDescriptor(width, height, RenderTextureFormat.ARGB32, 24) { msaaSamples = 4, sRGB = target.sRGB });
                camera.targetTexture = work;
                rig.Root.gameObject.SetActive(true);
                camera.Render();
                Graphics.Blit(work, target);
            }
            catch
            {
                target.Release();
                if (fresh) UnityEngine.Object.Destroy(target);
                throw;
            }
            finally
            {
                rig.Root.gameObject.SetActive(false);
                camera.targetTexture = null;
                if (work != null) RenderTexture.ReleaseTemporary(work);
            }
            if (!fresh) return;
            pictures[key] = target;
        }

        static void IncludePart(MeshFilter filter, Vector3 origin, Quaternion worldToView, ref Bounds bounds, ref bool framed)
        {
            var local = filter.sharedMesh.bounds;
            var frame = filter.transform.localToWorldMatrix;
            for (int i = 0; i < 8; i++)
            {
                var direction = new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1);
                var corner = local.center + Vector3.Scale(local.extents, direction);
                var point = worldToView * (frame.MultiplyPoint3x4(corner) - origin);
                if (!framed) { bounds = new Bounds(point, Vector3.zero); framed = true; }
                else bounds.Encapsulate(point);
            }
        }

        static void EnsureCamera()
        {
            if (camera != null) return;
            var go = new GameObject("R26 weapon skin picture camera") { hideFlags = HideFlags.HideAndDontSave };
            UnityEngine.Object.DontDestroyOnLoad(go);
            camera = go.AddComponent<Camera>(); camera.enabled = false; camera.cullingMask = 1 << Layer; camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.18f, .19f, .205f, 1); camera.fieldOfView = 22; camera.stereoTargetEye = StereoTargetEyeMask.None; camera.allowHDR = false; camera.allowMSAA = true;
            var data = camera.GetUniversalAdditionalCameraData(); data.allowXRRendering = false; data.renderPostProcessing = false; data.renderShadows = false; data.requiresDepthTexture = false; data.requiresColorTexture = false;
        }
    }
}
#endif
