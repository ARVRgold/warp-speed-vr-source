#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>Edge styles: torn paper, cut tape (straight sides, ragged ends), clean (stamps, bars).</summary>
    public enum ZineEdge { Torn, Tape, Clean }

    /// <summary>
    /// Seeded torn-edge outlines (DESIGN §11): opaque geometry instead of alpha-blended quads, 12-40 vertices per edge,
    /// stable per seed, cached by (size, seed, edge, colour). Shadow = the same outline offset 6 mm down-right and 1 mm
    /// behind, in <see cref="ZineTheme.Shadow"/>. All meshes are centred on the origin in the XY plane, facing -Z
    /// (towards a viewer looking down +Z), like the R23 quads.
    /// </summary>
    public static class TornMesh
    {
        struct Key
        {
            public int W, H, Seed, Edge, Colour, Bottom;
            public override int GetHashCode() { unchecked { return ((((W * 397) ^ H) * 397 ^ Seed) * 397 ^ Edge) * 397 ^ Colour ^ (Bottom << 3); } }
            public override bool Equals(object o) { var k = (Key)o; return k.W == W && k.H == H && k.Seed == Seed && k.Edge == Edge && k.Colour == Colour && k.Bottom == Bottom; }
        }
        static readonly Dictionary<Key, Mesh> cache = new Dictionary<Key, Mesh>();
        static Mesh unitQuad;

        public static int CachedMeshes { get { return cache.Count; } }

        /// <summary>A sheet / tape / strip outline filled with one colour. <paramref name="bottom"/> (optional) gives a vertical gradient.</summary>
        public static Mesh Get(Vector2 size, int seed, ZineEdge edge, Color colour, Color? bottom = null)
        {
            var key = new Key
            {
                W = Mathf.RoundToInt(size.x * 10000f), H = Mathf.RoundToInt(size.y * 10000f), Seed = seed, Edge = (int)edge,
                Colour = ((Color32)colour).GetHashCode(), Bottom = bottom.HasValue ? ((Color32)bottom.Value).GetHashCode() : 0
            };
            Mesh mesh;
            if (cache.TryGetValue(key, out mesh) && mesh != null) return mesh;
            mesh = Build(size, seed, edge, colour, bottom ?? colour);
            cache[key] = mesh;
            return mesh;
        }

        /// <summary>A plain unit quad (1 x 1, centred) with white vertex colour for bars and fills scaled by transform.</summary>
        public static Mesh UnitQuad()
        {
            if (unitQuad != null) return unitQuad;
            unitQuad = new Mesh { name = "Zine unit quad" };
            unitQuad.vertices = new[] { new Vector3(-.5f, -.5f, 0), new Vector3(.5f, -.5f, 0), new Vector3(.5f, .5f, 0), new Vector3(-.5f, .5f, 0) };
            unitQuad.uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
            unitQuad.colors = new[] { Color.white, Color.white, Color.white, Color.white };
            unitQuad.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            unitQuad.RecalculateBounds();
            return unitQuad;
        }

        static Mesh Build(Vector2 size, int seed, ZineEdge edge, Color top, Color bottom)
        {
            var rng = new System.Random(seed * 7919 + 17);
            float hw = size.x * .5f, hh = size.y * .5f;
            float shortSide = Mathf.Min(size.x, size.y);
            // Tear depth: about 3 % of the short side, between 1 mm and 6 mm.
            float tear = edge == ZineEdge.Clean ? 0f : Mathf.Clamp(shortSide * .03f, .001f, .006f);
            var outline = new List<Vector2>();
            // Bottom edge (left to right), right edge (bottom to top), top edge (right to left), left edge (top to bottom).
            Edge(outline, new Vector2(-hw, -hh), new Vector2(hw, -hh), new Vector2(0, 1), edge == ZineEdge.Torn ? tear : 0f, size.x, rng);
            Edge(outline, new Vector2(hw, -hh), new Vector2(hw, hh), new Vector2(-1, 0), edge != ZineEdge.Clean ? tear * (edge == ZineEdge.Tape ? 1.4f : 1f) : 0f, size.y, rng);
            Edge(outline, new Vector2(hw, hh), new Vector2(-hw, hh), new Vector2(0, -1), edge == ZineEdge.Torn ? tear : 0f, size.x, rng);
            Edge(outline, new Vector2(-hw, hh), new Vector2(-hw, -hh), new Vector2(1, 0), edge != ZineEdge.Clean ? tear * (edge == ZineEdge.Tape ? 1.4f : 1f) : 0f, size.y, rng);

            int n = outline.Count;
            var vertices = new Vector3[n + 1];
            var colours = new Color[n + 1];
            var uvs = new Vector2[n + 1];
            vertices[0] = Vector3.zero; colours[0] = Color.Lerp(bottom, top, .5f); uvs[0] = new Vector2(.5f, .5f);
            for (int i = 0; i < n; i++)
            {
                var p = outline[i];
                vertices[i + 1] = new Vector3(p.x, p.y, 0f);
                float t = size.y > 0f ? Mathf.Clamp01((p.y + hh) / size.y) : .5f;
                colours[i + 1] = Color.Lerp(bottom, top, t);
                uvs[i + 1] = new Vector2(size.x > 0f ? (p.x + hw) / size.x : .5f, t);
            }
            // Fan from the centre; the outline is star-shaped about the centre because tears only cut inward.
            var triangles = new int[n * 3];
            for (int i = 0; i < n; i++)
            {
                triangles[i * 3] = 0;
                triangles[i * 3 + 1] = 1 + (i + 1) % n;
                triangles[i * 3 + 2] = 1 + i;
            }
            var mesh = new Mesh { name = "Zine " + edge + " " + size.x.ToString("F3") + "x" + size.y.ToString("F3") + " #" + seed };
            mesh.vertices = vertices; mesh.colors = colours; mesh.uv = uvs; mesh.triangles = triangles;
            mesh.RecalculateBounds();
            return mesh;
        }

        /// <summary>Adds points from a (inclusive) toward b (exclusive), pushed inward by up to <paramref name="depth"/>.</summary>
        static void Edge(List<Vector2> outline, Vector2 a, Vector2 b, Vector2 inward, float depth, float length, System.Random rng)
        {
            int count = depth <= 0f ? 1 : Mathf.Clamp(Mathf.RoundToInt(length / .012f), 12, 40);
            for (int i = 0; i < count; i++)
            {
                float t = (float)i / count;
                var p = Vector2.Lerp(a, b, t);
                if (depth > 0f && i > 0)
                {
                    // Two octaves: long wavy tear plus small fibres.
                    float d = depth * (.35f + .45f * (float)rng.NextDouble() + .2f * Mathf.Sin(t * 17f + (float)rng.NextDouble()));
                    p += inward * Mathf.Clamp(d, 0f, depth);
                }
                outline.Add(p);
            }
        }

        /// <summary>0.5.2: a mesh or material made for one card goes when the card goes (they piled up with every page).</summary>
        public static void Owns(Component card, UnityEngine.Object made) { card.gameObject.AddComponent<Belonging>().Thing = made; }
        sealed class Belonging : MonoBehaviour { public UnityEngine.Object Thing; void OnDestroy() { if (Thing != null) Destroy(Thing); } }

        /// <summary>
        /// Adds a mesh child with the given cached mesh and material. Returns its transform (local z = <paramref name="z"/>;
        /// negative z is toward the viewer).
        /// </summary>
        public static MeshRenderer Attach(Transform parent, string name, Mesh mesh, Material material, float z = 0f, int sortingOrder = 0)
        {
            var go = new GameObject(name);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = new Vector3(0, 0, z);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = material;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
            r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            r.sortingOrder = sortingOrder;
            return r;
        }

        /// <summary>A torn sheet with its offset shadow behind it: the shadow is 6 mm down-right (scaled for HUD distance).</summary>
        public static MeshRenderer Sheet(Transform parent, string name, Vector2 size, int seed, ZineEdge edge, Color colour, Material material, float shadowOffset = .006f, int sortingOrder = 0)
        {
            if (shadowOffset > 0f)
            {
                var shadow = Attach(parent, name + " shadow", Get(size, seed, edge, ZineTheme.Shadow), material, .001f, sortingOrder - 1);
                shadow.transform.localPosition = new Vector3(shadowOffset, -shadowOffset, .001f);
            }
            return Attach(parent, name, Get(size, seed, edge, colour), material, 0f, sortingOrder);
        }

        public static void ClearCache()
        {
            foreach (var m in cache.Values) if (m != null) Object.Destroy(m);
            cache.Clear();
        }
    }

    /// <summary>Shared zine materials: one world (opaque, depth tested), one HUD tape (blended, ZTest always), one photo per texture.</summary>
    public static class ZineMaterials
    {
        static Material world, hudTape, hudInk;
        static Shader shader;

        static Shader PaperShader()
        {
            if (shader == null) shader = Resources.Load<Shader>("Zine/ZinePaper");
            if (shader == null) throw new MissingReferenceException("Resources/Zine/ZinePaper.shader missing");
            return shader;
        }

        /// <summary>Opaque, depth-tested paper for world menus (wall, stand, hand).</summary>
        public static Material World
        {
            get
            {
                if (world != null) return world;
                world = new Material(PaperShader()) { name = "Zine world paper", renderQueue = 2000 };
                return world;
            }
        }

        /// <summary>Head-locked tape: blended (tape colours carry 92 % alpha), no depth test, queue 4010.</summary>
        public static Material HudTape
        {
            get
            {
                if (hudTape != null) return hudTape;
                hudTape = Blended("Zine HUD tape", ZineFonts.HudTapeQueue);
                return hudTape;
            }
        }

        /// <summary>Head-locked opaque inks drawn over the tape (bars, ticks, stamps), queue 4011.</summary>
        public static Material HudInk
        {
            get
            {
                if (hudInk != null) return hudInk;
                hudInk = Blended("Zine HUD ink", ZineFonts.HudTapeQueue + 1);
                return hudInk;
            }
        }

        static Material Blended(string name, int queue)
        {
            var m = new Material(PaperShader()) { name = name, renderQueue = queue };
            m.SetFloat("_ZTest", (float)UnityEngine.Rendering.CompareFunction.Always);
            m.SetFloat("_ZWrite", 0f);
            m.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            return m;
        }

        /// <summary>A photo material (halftone-capable). The caller owns and destroys it.</summary>
        public static Material Photo(Texture texture, float halftone)
        {
            var m = new Material(PaperShader()) { name = "Zine photo " + (texture != null ? texture.name : "none"), renderQueue = 2000 };
            m.mainTexture = texture;
            m.SetFloat("_Halftone", halftone);
            m.SetColor("_HalftonePaper", ZineTheme.PaperShown);
            m.SetColor("_HalftoneInk", ZineTheme.Toner);
            m.SetFloat("_Backdrop", 1f);
            return m;
        }
    }
}
#endif
