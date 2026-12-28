#if UNITY_6000_0_OR_NEWER
using System.IO;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // The rivals as they look: eight of the cast, each riding a flying instrument. One mesh and one printed sheet per rival, made by
    // tools/speed-models/racer_band.py. Local +Z forward, +Y up, about 2.6 units long before Scale; the Flame child sits at FlameAt.
    internal sealed partial class SkyjackRacers
    {
        const string BandRoot = "SkyjackBand/";
        internal static readonly string[] BandIds = { "treble", "bass", "alto", "tenor", "reed", "conductor", "feedback", "encore" };
        static readonly Vector3[] BandFlames =
        {
            new Vector3(0, .00f, -1.05f), new Vector3(0, -.02f, -1.10f), new Vector3(0, .20f, -1.12f), new Vector3(0, .10f, -1.14f),
            new Vector3(0, .00f, -1.16f), new Vector3(0, .02f, -1.10f), new Vector3(0, -.06f, -1.16f), new Vector3(0, .00f, -1.10f)
        };
        // How far over its craft each rider's head reaches, before Scale: the name stands above it.
        static readonly float[] BandHeights = { 1.45f, 1.45f, 1.10f, 1.10f, .85f, 1.75f, 1.75f, 1.10f };
        static readonly Mesh[] bandMeshes = new Mesh[8];
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void ForgetBand() { System.Array.Clear(bandMeshes, 0, bandMeshes.Length); }

        static int BandLook(int look) => Mathf.Clamp(look, 0, BandIds.Length - 1);
        /// <summary>Where the exhaust leaves the craft (local, before Scale).</summary>
        internal static Vector3 FlameAt(int look) => BandFlames[BandLook(look)];
        static float TagHeight(int look) => BandHeights[BandLook(look)] * Scale + .75f;

        static Mesh BandMesh(int look)
        {
            if (bandMeshes[look] != null) return bandMeshes[look];
            var data = Resources.Load<TextAsset>(BandRoot + BandIds[look]);
            using (var reader = new BinaryReader(new MemoryStream(data.bytes, false)))
            {
                if (reader.ReadInt32() != 0x53363252 || reader.ReadInt32() != 2 || reader.ReadInt32() != 1) throw new InvalidDataException("rival header " + BandIds[look]);
                Encoding.ASCII.GetString(reader.ReadBytes(reader.ReadInt32())); reader.ReadInt32();
                return bandMeshes[look] = SpeedGliderModels.ReadMesh(reader, "rival " + BandIds[look]);
            }
        }

        // Rider and craft in the light of this course.
        Transform Flyer(int look, string name, Vector3 at)
        {
            look = BandLook(look);
            var skin = new Material(Resources.Load<Shader>("SkyjackBand")) { name = "Rival " + BandIds[look], hideFlags = HideFlags.DontSave, enableInstancing = true };
            skin.mainTexture = Resources.Load<Texture2D>(BandRoot + BandIds[look]);
            skin.SetColor("_Mist", mat.GetColor("_Mist")); skin.SetColor("_Zenith", mat.GetColor("_Zenith")); skin.SetVector("_Sun", mat.GetVector("_Sun")); skin.SetVector("_MistRange", mat.GetVector("_MistRange"));
            Vector3 jet = FlameAt(look); skin.SetVector("_Jet", new Vector4(jet.x, jet.y, jet.z + .06f, .42f));
            skins.Add(skin);
            var g = new GameObject(name); g.transform.SetParent(root, false); g.transform.localPosition = at; g.transform.localScale = Vector3.one * Scale;
            g.AddComponent<MeshFilter>().sharedMesh = BandMesh(look);
            var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = skin; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false;
            return g.transform;
        }
        // Fire cut out of paper: seven tongues around a bright core, all pointing back.
        static Mesh fire;
        static Transform Fire(Transform body, int look)
        {
            if (fire == null)
            {
                var m = new SpeedMeshBuilder { Shade = false }; Color hot = SpeedPalette.Hex(0xFF, 0xF3, 0xC4), gold = SpeedPalette.Hex(0xFF, 0xC2, 0x29), red = SpeedPalette.Hex(0xFF, 0x3A, 0x1E);
                Vector3 At(float turn, float r, float z) => new Vector3(Mathf.Cos(turn * 2 * Mathf.PI) * r, Mathf.Sin(turn * 2 * Mathf.PI) * r, -z);
                for (int k = 0; k < 7; k++)
                {
                    float a = k / 7f, long_ = k % 2 == 0 ? .52f : .36f; Vector3 tip = At(a + .02f, .17f, long_);
                    m.QuadColors(At(a - .07f, .13f, 0), At(a, .20f, .04f), tip, tip, gold, gold, red, red); m.QuadColors(At(a, .20f, .04f), At(a + .07f, .13f, 0), tip, tip, gold, gold, red, red); m.QuadColors(At(a + .07f, .13f, 0), At(a - .07f, .13f, 0), tip, tip, hot, hot, red, red);
                    Vector3 end = new Vector3(0, 0, -.62f); m.QuadColors(At(a, .10f, 0), At((k + 1) / 7f, .10f, 0), end, end, gold, gold, hot, hot);
                }
                fire = m.Build("Rival fire");
            }
            var g = new GameObject("Flame"); g.transform.SetParent(body, false); g.transform.localPosition = FlameAt(look);
            SpeedGlowMaterials.Attach(g, fire, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque));
            return g.transform;
        }
        readonly System.Collections.Generic.List<Material> skins = new System.Collections.Generic.List<Material>();
    }
}
#endif
