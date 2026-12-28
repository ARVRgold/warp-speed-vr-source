#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Props of 0.3.0 that are not part of a map: speaker stacks, the boss bikes, the BOOTLEG tape, locks, stage lights. Baked by
    /// tools/speed-models/build_v030_props.py in the gliders' format and shaded like them. While a prop has no art yet, plain
    /// shapes of the right size stand in, so everything can be played and tested.
    /// </summary>
    public static class SpeedProps
    {
        internal sealed class Kind { internal string Id; internal readonly List<string> Names = new List<string>(); internal readonly List<Mesh> Meshes = new List<Mesh>(); internal Material Look, Faded; internal bool Painted; }
        const string Root = "SpeedProps/";
        static readonly Dictionary<string, Kind> kinds = new Dictionary<string, Kind>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { kinds.Clear(); }

        /// <summary>There is a model of that name (a friend's headset asked for it).</summary>
        internal static bool Has(string id) { return kinds.ContainsKey(id) || Resources.Load<TextAsset>(Root + id) != null; }

        public static SpeedProp Create(string id, Transform parent)
        {
            Kind kind; if (!kinds.TryGetValue(id, out kind) || kind.Meshes.Count == 0 || kind.Meshes[0] == null) { kind = Load(id) ?? StandIn(id); kinds[id] = kind; }
            return new SpeedProp(kind, parent);
        }

        static Kind Load(string id)
        {
            var data = Resources.Load<TextAsset>(Root + id); var albedo = Resources.Load<Texture2D>(Root + id + "-albedo"); var mask = Resources.Load<Texture2D>(Root + id + "-mask");
            var shader = Resources.Load<Shader>("SpeedGliders/SpeedGlider"); if (data == null || albedo == null || mask == null || shader == null || !shader.isSupported) return null;
            var kind = new Kind { Id = id, Painted = true };
            try
            {
                using (var reader = new BinaryReader(new MemoryStream(data.bytes, false)))
                {
                    if (reader.ReadInt32() != 0x53363252 || reader.ReadInt32() != 2) throw new InvalidDataException("prop header");
                    int parts = reader.ReadInt32(); if (parts < 1 || parts > 16) throw new InvalidDataException("prop parts");
                    for (int s = 0; s < parts; s++)
                    {
                        int length = reader.ReadInt32(); if (length < 1 || length > 16) throw new InvalidDataException("prop part name");
                        string name = Encoding.ASCII.GetString(reader.ReadBytes(length)); if (reader.ReadInt32() != 0) throw new InvalidDataException("prop part " + name);
                        kind.Names.Add(name); kind.Meshes.Add(SpeedGliderModels.ReadMesh(reader, id + " " + name));
                    }
                }
            }
            catch (Exception error) when (error is IOException || error is InvalidDataException) { Debug.LogWarning("WARP prop unavailable for " + id + ": " + error.Message); return null; }
            kind.Look = Paint(shader, albedo, mask, id); kind.Faded = Paint(shader, albedo, mask, id + " faded");
            kind.Faded.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha); kind.Faded.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha); kind.Faded.SetOverrideTag("RenderType", "Transparent"); kind.Faded.renderQueue = (int)RenderQueue.Transparent;
            return kind;
        }
        static Material Paint(Shader shader, Texture albedo, Texture mask, string name)
        {
            var m = new Material(shader) { name = "WARP prop " + name, hideFlags = HideFlags.DontSave, enableInstancing = true }; m.SetTexture("_AlbedoTex", albedo); m.SetTexture("_MaskTex", mask); return m;
        }

        // ---- shapes until the art is there
        static Kind StandIn(string id)
        {
            var kind = new Kind { Id = id, Look = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque, false), Faded = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Transparent, false) };
            var black = SpeedPalette.Ink * 1.6f; black.a = 1f; var bone = SpeedPalette.Hex(0xD8, 0xCF, 0xB8); var red = SpeedPalette.Hex(0xB4, 0x1C, 0x2C); var steel = SpeedPalette.Steel; var lit = SpeedPalette.Hex(0xFF, 0xF4, 0xD8);
            Action<string, Action<SpeedMeshBuilder>> part = (name, draw) => { var b = new SpeedMeshBuilder(); draw(b); kind.Names.Add(name); kind.Meshes.Add(b.Build("Prop " + id + " " + name)); };
            Action<SpeedMeshBuilder, Vector3, float> cone = (b, at, r) => { b.Frustum(at, Quaternion.Euler(90, 0, 0), r, r * .9f, .05f, 18, steel, steel); b.Frustum(at + Vector3.forward * .055f, Quaternion.Euler(90, 0, 0), r * .82f, r * .3f, -.10f, 18, black, bone); };
            switch (id)
            {
                case "speaker_stack":
                    part("Low", b => { b.Box(new Vector3(0, .95f, 0), new Vector3(2f, 1.75f, 1.1f), Quaternion.identity, black); for (int i = 0; i < 4; i++) cone(b, new Vector3(i % 2 == 0 ? -.46f : .46f, .55f + i / 2 * .82f, .56f), .36f); });
                    part("High", b => { b.Box(new Vector3(0, 2.7f, 0), new Vector3(1.94f, 1.66f, 1.04f), Quaternion.identity, black); for (int i = 0; i < 4; i++) cone(b, new Vector3(i % 2 == 0 ? -.45f : .45f, 2.32f + i / 2 * .8f, .53f), .35f); });
                    part("Head", b => { b.Box(new Vector3(0, 3.86f, 0), new Vector3(1.7f, .6f, .8f), Quaternion.identity, red); b.Box(new Vector3(0, 3.84f, .41f), new Vector3(1.5f, .3f, .02f), Quaternion.identity, bone); });
                    part("Cone", b => cone(b, Vector3.zero, .3f)); part("Plank", b => b.Box(Vector3.zero, new Vector3(1.1f, .34f, .04f), Quaternion.identity, black)); part("Grille", b => b.Torus(Vector3.zero, Quaternion.Euler(90, 0, 0), .42f, .03f, 14, 5, steel));
                    part("Wreck", b => { b.Box(new Vector3(0, .3f, 0), new Vector3(2f, .5f, 1.1f), Quaternion.Euler(0, 0, 5f), black); b.Box(new Vector3(.4f, .72f, .1f), new Vector3(1f, .2f, .7f), Quaternion.Euler(16f, 24f, -20f), red); });
                    break;
                case "riot_bike": case "thief_bike":
                    float k = id == "riot_bike" ? 1.24f : 1f; var paint = id == "riot_bike" ? red : SpeedPalette.Hex(0x4B, 0x8F, 0x7A);
                    part("Body", b => { b.Box(new Vector3(0, .12f, -.15f) * k, new Vector3(.44f, .34f, 1.7f) * k, Quaternion.identity, paint); b.Box(new Vector3(0, .31f, -.35f) * k, new Vector3(.36f, .10f, .8f) * k, Quaternion.identity, black); b.Box(new Vector3(0, .42f, -.95f) * k, new Vector3(.5f, .3f, .3f) * k, Quaternion.Euler(-24, 0, 0), steel); });
                    part("Fork", b => { b.Box(new Vector3(0, .55f, .56f), new Vector3(.88f, .05f, .05f), Quaternion.identity, steel); b.Box(new Vector3(0, .26f, .78f) * k, new Vector3(.16f, .5f, .12f) * k, Quaternion.Euler(-28, 0, 0), steel); b.Frustum(new Vector3(0, .46f, .86f) * k, Quaternion.Euler(90, 0, 0), .20f * k, .30f * k, .22f * k, 20, bone, black); });
                    if (id == "riot_bike") part("Lamp", b => { b.Shade = false; b.Frustum(new Vector3(0, .46f, 1.085f) * k, Quaternion.Euler(90, 0, 0), .27f * k, .24f * k, .02f, 24, lit, lit); });
                    part("PodL", b => b.Sphere(new Vector3(-.42f, .02f, .9f) * k, .15f * k, 7, 10, steel)); part("PodR", b => b.Sphere(new Vector3(.42f, .02f, .9f) * k, .15f * k, 7, 10, steel));
                    break;
                case "bootleg_tape":
                    part("Case", b => { b.Box(Vector3.zero, new Vector3(.62f, .40f, .12f), Quaternion.identity, SpeedPalette.Gold); b.Box(new Vector3(0, .02f, .062f), new Vector3(.42f, .16f, .01f), Quaternion.identity, black); });
                    part("ReelL", b => b.Torus(new Vector3(-.12f, .02f, .07f), Quaternion.Euler(90, 0, 0), .055f, .014f, 12, 5, bone)); part("ReelR", b => b.Torus(new Vector3(.12f, .02f, .07f), Quaternion.Euler(90, 0, 0), .055f, .014f, 12, 5, bone));
                    break;
                case "heist_lock":
                    part("Case", b => b.Box(new Vector3(0, .75f, -.05f), new Vector3(1f, 1.5f, .4f), Quaternion.identity, steel)); part("Bulb", b => { b.Shade = false; b.Frustum(new Vector3(0, .4f, .2f), Quaternion.identity, .13f, .13f, .8f, 14, SpeedPalette.Crimson, lit); }); part("Door", b => b.Box(new Vector3(-.3f, .75f, .2f), new Vector3(.3f, 1.3f, .04f), Quaternion.identity, black));
                    break;
                case "heist_core":
                    part("Case", b => { b.Frustum(new Vector3(0, -.13f, 0), Quaternion.identity, .20f, .20f, .26f, 18, steel, black); b.Box(new Vector3(.24f, 0, 0), new Vector3(.05f, .2f, .06f), Quaternion.identity, black); b.Box(new Vector3(-.24f, 0, 0), new Vector3(.05f, .2f, .06f), Quaternion.identity, black); }); part("Reel", b => { b.Shade = false; b.Torus(Vector3.zero, Quaternion.identity, .205f, .012f, 20, 5, SpeedPalette.Cyan); });
                    break;
                case "heist_jet":
                    var hull = SpeedPalette.Hex(0xC9, 0xBE, 0xA4); part("Body", b => { b.Frustum(new Vector3(0, .1f, -3f), Quaternion.Euler(90, 0, 0), .55f, 1.05f, 3.6f, 12, black, black); b.Frustum(new Vector3(0, .1f, .6f), Quaternion.Euler(90, 0, 0), 1.05f, .55f, 3f, 12, hull, red); b.Box(new Vector3(0, .15f, -.4f), new Vector3(5f, .16f, 1.5f), Quaternion.identity, black); b.Box(new Vector3(0, -.45f, 2.9f), new Vector3(1.5f, .5f, .9f), Quaternion.identity, steel); b.Box(new Vector3(0, .95f, -2.6f), new Vector3(.12f, 1.1f, 1.1f), Quaternion.Euler(-18, 0, 0), red); b.Box(new Vector3(0, .75f, 1.5f), new Vector3(.9f, .5f, 1.5f), Quaternion.Euler(8, 0, 0), black); });
                    part("Lamp", b => { b.Shade = false; b.Frustum(new Vector3(0, -.55f, 3.38f), Quaternion.Euler(90, 0, 0), .34f, .30f, .02f, 18, lit, lit); });
                    for (int s = -1; s <= 1; s += 2) { float x = s * 2.6f; string n = s < 0 ? "L" : "R"; part("Engine" + n, b => b.Frustum(new Vector3(x, .1f, -1.4f), Quaternion.Euler(90, 0, 0), .66f, .80f, 2.2f, 16, red, black)); part("Flame" + n, b => { b.Shade = false; b.Frustum(new Vector3(x, .1f, -1.42f), Quaternion.Euler(-90, 0, 0), .58f, .1f, .5f, 14, SpeedPalette.Hex(0xFF, 0x8A, 0x2A), lit); }); part("Gun" + n, b => b.Frustum(new Vector3(s * .95f, -.45f, 2.4f), Quaternion.Euler(90, 0, 0), .10f, .08f, 1.3f, 8, steel, black)); }
                    break;
                case "stage_light":
                    part("Clamp", b => b.Box(new Vector3(0, -.05f, 0), new Vector3(.2f, .1f, .2f), Quaternion.identity, black)); part("Yoke", b => { b.Box(new Vector3(-.3f, -.35f, 0), new Vector3(.05f, .5f, .12f), Quaternion.identity, steel); b.Box(new Vector3(.3f, -.35f, 0), new Vector3(.05f, .5f, .12f), Quaternion.identity, steel); b.Box(new Vector3(0, -.12f, 0), new Vector3(.65f, .05f, .12f), Quaternion.identity, steel); });
                    part("Head", b => { b.Frustum(new Vector3(0, -.5f, -.25f), Quaternion.Euler(90, 0, 0), .20f, .26f, .5f, 18, black, black); b.Shade = false; b.Frustum(new Vector3(0, -.5f, .255f), Quaternion.Euler(90, 0, 0), .24f, .22f, .02f, 18, lit, lit); });
                    break;
                default: part("Case", b => b.Box(new Vector3(0, .5f, 0), Vector3.one, Quaternion.identity, steel)); break;
            }
            return kind;
        }
    }

    /// <summary>One prop in the world: rigid parts you can turn, hide or throw, with a heat and a white-hot state.</summary>
    public sealed class SpeedProp : IDisposable
    {
        static readonly int PrimaryId = Shader.PropertyToID("_Primary"), AccentId = Shader.PropertyToID("_Accent"), StateId = Shader.PropertyToID("_State");
        readonly SpeedProps.Kind kind; readonly GameObject root; readonly Transform[] parts; readonly MeshRenderer[] renderers; readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        Color primary = Color.white, accent = Color.white; float heat, warp, alpha = 1f, thump; bool faded, dirty = true;

        internal SpeedProp(SpeedProps.Kind kind, Transform parent)
        {
            this.kind = kind; root = new GameObject("WARP prop " + kind.Id); if (parent != null) { root.layer = parent.gameObject.layer; root.transform.SetParent(parent, false); }
            parts = new Transform[kind.Names.Count]; renderers = new MeshRenderer[parts.Length];
            for (int i = 0; i < parts.Length; i++) { var go = new GameObject(kind.Names[i]) { layer = root.layer }; go.transform.SetParent(root.transform, false); renderers[i] = SpeedGlowMaterials.Attach(go, kind.Meshes[i], kind.Look); parts[i] = go.transform; }
            Apply();
        }
        public Transform Root { get { return root.transform; } }
        public bool Painted { get { return kind.Painted; } }
        public bool Gone { get { return root == null; } }
        int Slot(string name) { return kind.Names.IndexOf(name); }
        public Transform Part(string name) { int i = Slot(name); return i < 0 ? null : parts[i]; }
        public Mesh Mesh(string name) { int i = Slot(name); return i < 0 ? null : kind.Meshes[i]; }
        public Material Look { get { return kind.Look; } }
        public void Show(string name, bool on) { int i = Slot(name); if (i >= 0 && parts[i] != null && parts[i].gameObject.activeSelf != on) parts[i].gameObject.SetActive(on); }
        /// <summary>Turns a part about a hinge in prop space.</summary>
        public void Turn(string name, Vector3 hinge, Quaternion turn) { int i = Slot(name); if (i < 0) return; parts[i].localPosition = hinge - turn * hinge; parts[i].localRotation = turn; }
        public void Tint(Color a, Color b) { primary = a; accent = b; dirty = true; }
        /// <summary>heat 0 to 1 glows ember to orange, hot 0 to 1 burns white, beat pumps the cones, fade 1 is solid.</summary>
        public void Glow(float heat01, float hot01, float beat = 0f, float fade = 1f)
        {
            if (heat == heat01 && warp == hot01 && thump == beat && alpha == fade && !dirty) return;
            heat = heat01; warp = hot01; thump = beat; alpha = fade; Apply();
        }
        void Apply()
        {
            dirty = false; if (root == null) return;
            bool fade = alpha < .985f; if (fade != faded) { faded = fade; foreach (var r in renderers) r.sharedMaterial = fade ? kind.Faded : kind.Look; }
            if (!kind.Painted) return;
            block.SetVector(PrimaryId, new Vector4(primary.r, primary.g, primary.b, heat)); block.SetVector(AccentId, new Vector4(accent.r, accent.g, accent.b, warp)); block.SetVector(StateId, new Vector4(alpha, 0f, 0f, thump));
            foreach (var r in renderers) r.SetPropertyBlock(block);
        }
        public void Dispose() { if (root == null) return; if (Application.isPlaying) UnityEngine.Object.Destroy(root); else UnityEngine.Object.DestroyImmediate(root); }
    }
}
#endif
