#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>SPEED palette shared by boost pads, rings, pickups and the HUD.</summary>
    public static class SpeedPalette
    {
        public static readonly Color Volt = Hex(0xC8, 0xFF, 0x00);
        public static readonly Color Crimson = Hex(0xFF, 0x1E, 0x56);
        public static readonly Color Violet = Hex(0x8A, 0x3F, 0xFC);
        public static readonly Color Cyan = Hex(0x00, 0xF5, 0xD4);
        public static readonly Color Gold = Hex(0xFF, 0xC4, 0x1A);
        public static readonly Color Orange = Hex(0xFF, 0x6A, 0x1A);
        public static readonly Color Ink = Hex(0x12, 0x10, 0x18);
        public static readonly Color Steel = Hex(0x3A, 0x3A, 0x46);

        public static Color Hex(int r, int g, int b, float a = 1f) { return new Color(r / 255f, g / 255f, b / 255f, a); }
        public static Color WithAlpha(Color c, float a) { c.a = a; return c; }
    }

    /// <summary>Materials for SPEED procedural meshes. Every variant uses a Resources shader so it is always in the build.</summary>
    public static class SpeedGlowMaterials
    {
        public enum Mode { Opaque, Transparent, Additive, HudTransparent, HudAdditive }

        static readonly Dictionary<int, Material> cache = new Dictionary<int, Material>();
        static Shader shader;
        static bool ownShader;

        public static Material Get(Mode mode, bool cullBack = false, float pulseAmp = 0f, float pulseSpeed = 6f)
        {
            int key = ((int)mode * 2 + (cullBack ? 1 : 0)) * 100000 + Mathf.RoundToInt(pulseAmp * 100f) * 100 + Mathf.RoundToInt(pulseSpeed * 4f);
            Material m;
            if (cache.TryGetValue(key, out m) && m != null) return m;
            m = Create(mode, cullBack, pulseAmp, pulseSpeed);
            cache[key] = m;
            return m;
        }

        static Material Create(Mode mode, bool cullBack, float pulseAmp, float pulseSpeed)
        {
            if (shader == null)
            {
                shader = Resources.Load<Shader>("SpeedBoostGlow");
                ownShader = shader != null && shader.isSupported;
                if (!ownShader) shader = Resources.Load<Shader>("R23VrUi");
                if (shader == null) shader = Shader.Find("Universal Render Pipeline/Unlit");
                if (shader == null) shader = Shader.Find("Sprites/Default");
            }
            var m = new Material(shader) { name = "SPEED glow " + mode, enableInstancing = true };
            bool hud = mode == Mode.HudTransparent || mode == Mode.HudAdditive;
            bool additive = mode == Mode.Additive || mode == Mode.HudAdditive;
            bool opaque = mode == Mode.Opaque;
            SetFloat(m, "_ZTest", hud ? (float)CompareFunction.Always : (float)CompareFunction.LessEqual);
            SetFloat(m, "_ZWrite", opaque ? 1f : 0f);
            SetFloat(m, "_Cull", cullBack ? (float)CullMode.Back : (float)CullMode.Off);
            SetFloat(m, "_SrcBlend", opaque ? (float)BlendMode.One : additive ? (float)BlendMode.SrcAlpha : (float)BlendMode.SrcAlpha);
            SetFloat(m, "_DstBlend", opaque ? (float)BlendMode.Zero : additive ? (float)BlendMode.One : (float)BlendMode.OneMinusSrcAlpha);
            SetFloat(m, "_PulseAmp", pulseAmp);
            SetFloat(m, "_PulseSpeed", pulseSpeed);
            if (!ownShader) SetFloat(m, "_Font", 0f);
            m.color = Color.white;
            m.renderQueue = hud ? (additive ? 3595 : 3590) : opaque ? 2450 : additive ? 3010 : 3000;
            return m;
        }

        static void SetFloat(Material m, string name, float value) { if (m.HasProperty(name)) m.SetFloat(name, value); }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache()
        {
            foreach (var m in cache.Values) if (m != null) Object.Destroy(m);
            cache.Clear();
            shader = null;
        }

        public static MeshRenderer Attach(GameObject go, Mesh mesh, Material material, int layer = -1)
        {
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = material;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.lightProbeUsage = LightProbeUsage.Off;
            r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            r.allowOcclusionWhenDynamic = false;
            if (layer >= 0) go.layer = layer;
            return r;
        }
    }

    /// <summary>Small procedural mesh builder with vertex colours and baked fake lighting (meshes are unlit).</summary>
    public sealed class SpeedMeshBuilder
    {
        readonly List<Vector3> verts = new List<Vector3>();
        readonly List<Color> colors = new List<Color>();
        readonly List<Vector2> uvs = new List<Vector2>();
        readonly List<int> tris = new List<int>();
        static readonly Vector3 Light = new Vector3(.35f, .85f, .4f).normalized;

        /// <summary>When true, triangle colours get baked lambert + rim shading for a solid 3-D read.</summary>
        public bool Shade = true;
        public float Ambient = .58f;
        /// <summary>uv.x = pulse phase, uv.y = pulse weight for subsequently added geometry.</summary>
        public Vector2 Pulse = Vector2.zero;

        public int VertexCount { get { return verts.Count; } }

        Color ShadeColor(Color c, Vector3 n)
        {
            if (!Shade) return c;
            float lambert = Mathf.Max(0f, Vector3.Dot(n, Light));
            float k = Ambient + (1f - Ambient) * lambert;
            return new Color(Mathf.Min(1f, c.r * k + .04f), Mathf.Min(1f, c.g * k + .04f), Mathf.Min(1f, c.b * k + .04f), c.a);
        }

        public void Tri(Vector3 a, Vector3 b, Vector3 c, Color color)
        {
            Vector3 n = Vector3.Cross(b - a, c - a);
            n = n.sqrMagnitude > 1e-12f ? n.normalized : Vector3.up;
            Color s = ShadeColor(color, n);
            int i = verts.Count;
            verts.Add(a); verts.Add(b); verts.Add(c);
            colors.Add(s); colors.Add(s); colors.Add(s);
            uvs.Add(Pulse); uvs.Add(Pulse); uvs.Add(Pulse);
            tris.Add(i); tris.Add(i + 1); tris.Add(i + 2);
        }

        public void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color color)
        {
            Tri(a, b, c, color);
            Tri(a, c, d, color);
        }

        /// <summary>Unshaded quad with per-corner colours (for gradients, halos and HUD).</summary>
        public void QuadColors(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color ca, Color cb, Color cc, Color cd)
        {
            int i = verts.Count;
            verts.Add(a); verts.Add(b); verts.Add(c); verts.Add(d);
            colors.Add(ca); colors.Add(cb); colors.Add(cc); colors.Add(cd);
            uvs.Add(Pulse); uvs.Add(Pulse); uvs.Add(Pulse); uvs.Add(Pulse);
            tris.Add(i); tris.Add(i + 1); tris.Add(i + 2);
            tris.Add(i); tris.Add(i + 2); tris.Add(i + 3);
        }

        public void Box(Vector3 center, Vector3 size, Quaternion rotation, Color color)
        {
            Vector3 h = size * .5f;
            Vector3[] p = new Vector3[8];
            for (int i = 0; i < 8; i++)
                p[i] = center + rotation * new Vector3((i & 1) == 0 ? -h.x : h.x, (i & 2) == 0 ? -h.y : h.y, (i & 4) == 0 ? -h.z : h.z);
            Quad(p[0], p[2], p[3], p[1], color); // -z
            Quad(p[4], p[5], p[7], p[6], color); // +z
            Quad(p[0], p[4], p[6], p[2], color); // -x
            Quad(p[1], p[3], p[7], p[5], color); // +x
            Quad(p[2], p[6], p[7], p[3], color); // +y
            Quad(p[0], p[1], p[5], p[4], color); // -y
        }

        /// <summary>Frustum along local +Y from baseCenter (radius r0) to baseCenter+axis*height (radius r1). r1 = 0 gives a cone.</summary>
        public void Frustum(Vector3 baseCenter, Quaternion rotation, float r0, float r1, float height, int segments, Color side, Color cap, bool capBottom = true, bool capTop = true)
        {
            Vector3 up = rotation * Vector3.up;
            Vector3 top = baseCenter + up * height;
            for (int i = 0; i < segments; i++)
            {
                float a0 = i * Mathf.PI * 2f / segments, a1 = (i + 1) * Mathf.PI * 2f / segments;
                Vector3 d0 = rotation * new Vector3(Mathf.Cos(a0), 0, Mathf.Sin(a0));
                Vector3 d1 = rotation * new Vector3(Mathf.Cos(a1), 0, Mathf.Sin(a1));
                Vector3 b0 = baseCenter + d0 * r0, b1 = baseCenter + d1 * r0;
                Vector3 t0 = top + d0 * r1, t1 = top + d1 * r1;
                if (r1 > 1e-4f) Quad(b0, t0, t1, b1, side); else Tri(b0, top, b1, side);
                if (capBottom && r0 > 1e-4f) Tri(baseCenter, b0, b1, cap);
                if (capTop && r1 > 1e-4f) Tri(top, t1, t0, cap);
            }
        }

        public void Sphere(Vector3 center, float radius, int lat, int lon, Color color)
        {
            for (int y = 0; y < lat; y++)
            {
                float v0 = Mathf.PI * y / lat, v1 = Mathf.PI * (y + 1) / lat;
                for (int x = 0; x < lon; x++)
                {
                    float u0 = Mathf.PI * 2f * x / lon, u1 = Mathf.PI * 2f * (x + 1) / lon;
                    Vector3 a = center + radius * Dir(v0, u0), b = center + radius * Dir(v0, u1);
                    Vector3 c = center + radius * Dir(v1, u1), d = center + radius * Dir(v1, u0);
                    if (y == 0) Tri(a, c, d, color);
                    else if (y == lat - 1) Tri(a, b, c, color);
                    else Quad(a, b, c, d, color);
                }
            }
        }

        static Vector3 Dir(float polar, float azimuth)
        {
            return new Vector3(Mathf.Sin(polar) * Mathf.Cos(azimuth), Mathf.Cos(polar), Mathf.Sin(polar) * Mathf.Sin(azimuth));
        }

        public void Octahedron(Vector3 center, float radius, float heightScale, Color color, Color accent)
        {
            Vector3 top = center + Vector3.up * radius * heightScale, bottom = center - Vector3.up * radius * heightScale;
            Vector3[] ring = { center + Vector3.right * radius, center + Vector3.forward * radius, center - Vector3.right * radius, center - Vector3.forward * radius };
            for (int i = 0; i < 4; i++)
            {
                Vector3 a = ring[i], b = ring[(i + 1) % 4];
                Tri(top, b, a, (i & 1) == 0 ? color : accent);
                Tri(bottom, a, b, (i & 1) == 0 ? accent : color);
            }
        }

        /// <summary>Torus in the local XY plane (normal +Z) of the given rotation.</summary>
        public void Torus(Vector3 center, Quaternion rotation, float radius, float tube, int segments, int tubeSegments, Color color)
        {
            for (int i = 0; i < segments; i++)
            {
                float a0 = i * Mathf.PI * 2f / segments, a1 = (i + 1) * Mathf.PI * 2f / segments;
                for (int j = 0; j < tubeSegments; j++)
                {
                    float b0 = j * Mathf.PI * 2f / tubeSegments, b1 = (j + 1) * Mathf.PI * 2f / tubeSegments;
                    Vector3 p00 = center + rotation * TorusPoint(a0, b0, radius, tube), p10 = center + rotation * TorusPoint(a1, b0, radius, tube);
                    Vector3 p11 = center + rotation * TorusPoint(a1, b1, radius, tube), p01 = center + rotation * TorusPoint(a0, b1, radius, tube);
                    Quad(p00, p10, p11, p01, color);
                }
            }
        }

        static Vector3 TorusPoint(float a, float b, float radius, float tube)
        {
            float r = radius + tube * Mathf.Cos(b);
            return new Vector3(r * Mathf.Cos(a), r * Mathf.Sin(a), tube * Mathf.Sin(b));
        }

        /// <summary>Flat chevron ("^" pointing along forward) lying in the plane spanned by right/forward.</summary>
        public void Chevron(Vector3 center, Vector3 right, Vector3 forward, Vector3 normal, float width, float depth, float arm, float lift, Color color)
        {
            Vector3 tip = center + forward * (depth * .5f) + normal * lift;
            Vector3 leftEnd = center - right * (width * .5f) - forward * (depth * .5f) + normal * lift;
            Vector3 rightEnd = center + right * (width * .5f) - forward * (depth * .5f) + normal * lift;
            Vector3 back = -forward * arm;
            Quad(leftEnd, tip, tip + back, leftEnd + back, color);
            Quad(tip, rightEnd, rightEnd + back, tip + back, color);
        }

        public Mesh Build(string name)
        {
            var mesh = new Mesh { name = name };
            if (verts.Count > 65000) mesh.indexFormat = IndexFormat.UInt32;
            mesh.SetVertices(verts);
            mesh.SetColors(colors);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            return mesh;
        }

        public void Clear() { verts.Clear(); colors.Clear(); uvs.Clear(); tris.Clear(); Pulse = Vector2.zero; }
    }

    /// <summary>Deterministic helpers for scattering boost infrastructure over an arbitrary Forge map.</summary>
    public static class SpeedMapScan
    {
        public static int StableSeed(string mapId, int salt)
        {
            unchecked
            {
                uint h = 2166136261u;
                string s = string.IsNullOrEmpty(mapId) ? "speed-default" : mapId;
                for (int i = 0; i < s.Length; i++) { h ^= s[i]; h *= 16777619u; }
                h ^= (uint)salt * 0x9E3779B9u;
                h ^= h >> 15; h *= 0x2C1B3C6Du; h ^= h >> 12;
                return (int)(h & 0x7FFFFFFF);
            }
        }

        public static float Range(System.Random rng, float min, float max) { return min + (float)rng.NextDouble() * (max - min); }

        /// <summary>Robust play-area bounds: union of solid collider bounds, with XZ trimmed to the collider-centre spread (ignores huge kill planes / sky domes).</summary>
        public static bool ComputeBounds(Transform mapRoot, out Bounds bounds, List<Collider> scratch)
        {
            bounds = new Bounds();
            scratch.Clear();
            if (mapRoot != null) mapRoot.GetComponentsInChildren(false, scratch);
            var xs = new List<float>(); var zs = new List<float>();
            float minY = float.MaxValue, maxY = float.MinValue;
            for (int i = 0; i < scratch.Count; i++)
            {
                var c = scratch[i];
                if (c == null || !c.enabled || c.isTrigger) continue;
                Bounds b = c.bounds;
                if (b.size.x > 4000f || b.size.z > 4000f || !IsFinite(b.center)) continue;
                xs.Add(b.center.x); zs.Add(b.center.z);
                xs.Add(b.min.x); xs.Add(b.max.x); zs.Add(b.min.z); zs.Add(b.max.z);
                minY = Mathf.Min(minY, b.min.y); maxY = Mathf.Max(maxY, b.max.y);
            }
            if (xs.Count < 3)
            {
                var renderers = mapRoot != null ? mapRoot.GetComponentsInChildren<Renderer>(false) : new Renderer[0];
                foreach (var r in renderers)
                {
                    Bounds b = r.bounds;
                    if (b.size.x > 4000f || b.size.z > 4000f || !IsFinite(b.center)) continue;
                    xs.Add(b.min.x); xs.Add(b.max.x); zs.Add(b.min.z); zs.Add(b.max.z);
                    minY = Mathf.Min(minY, b.min.y); maxY = Mathf.Max(maxY, b.max.y);
                }
            }
            if (xs.Count < 2) return false;
            xs.Sort(); zs.Sort();
            float x0 = Percentile(xs, .02f), x1 = Percentile(xs, .98f), z0 = Percentile(zs, .02f), z1 = Percentile(zs, .98f);
            Vector3 center = new Vector3((x0 + x1) * .5f, (minY + maxY) * .5f, (z0 + z1) * .5f);
            Vector3 size = new Vector3(Mathf.Min(900f, Mathf.Max(20f, x1 - x0)), Mathf.Max(4f, maxY - minY), Mathf.Min(900f, Mathf.Max(20f, z1 - z0)));
            bounds = new Bounds(center, size);
            return true;
        }

        static float Percentile(List<float> sorted, float p)
        {
            int i = Mathf.Clamp(Mathf.RoundToInt(p * (sorted.Count - 1)), 0, sorted.Count - 1);
            return sorted[i];
        }

        public static bool IsFinite(Vector3 v) { return !(float.IsNaN(v.x) || float.IsNaN(v.y) || float.IsNaN(v.z) || float.IsInfinity(v.x) || float.IsInfinity(v.y) || float.IsInfinity(v.z)); }

        /// <summary>True if the collider belongs to the map (or no map root is known) and not to the player rig.</summary>
        public static bool Accept(Collider c, Transform mapRoot, Transform exclude)
        {
            if (c == null) return false;
            if (exclude != null && c.transform.IsChildOf(exclude)) return false;
            return mapRoot == null || c.transform.IsChildOf(mapRoot);
        }

        public static bool DropToSurface(Vector3 xz, Bounds bounds, Transform mapRoot, Transform exclude, out RaycastHit hit)
        {
            Vector3 origin = new Vector3(xz.x, bounds.max.y + 6f, xz.z);
            if (Physics.Raycast(origin, Vector3.down, out hit, bounds.size.y + 40f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore))
                return Accept(hit.collider, mapRoot, exclude) && IsFinite(hit.point);
            return false;
        }

        /// <summary>Clear distance along dir from origin, capped at max.</summary>
        public static float Clearance(Vector3 origin, Vector3 dir, float max)
        {
            RaycastHit h;
            if (Physics.Raycast(origin, dir, out h, max, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return h.distance;
            return max;
        }

        public static bool SphereFree(Vector3 center, float radius)
        {
            return !Physics.CheckSphere(center, radius, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
        }

        /// <summary>Named spawn anchors inside the map ("spawn" in the object name), used to bias pad placement deterministically.</summary>
        public static List<Vector3> FindSpawnAnchors(Transform mapRoot, int max)
        {
            var result = new List<Vector3>();
            if (mapRoot == null) return result;
            var all = mapRoot.GetComponentsInChildren<Transform>(true);
            for (int i = 0; i < all.Length && result.Count < max; i++)
                if (all[i].name.IndexOf("spawn", System.StringComparison.OrdinalIgnoreCase) >= 0) result.Add(all[i].position);
            return result;
        }

        public static float ClosestDistanceToSegment(Vector3 p, Vector3 a, Vector3 b)
        {
            Vector3 ab = b - a;
            float len2 = ab.sqrMagnitude;
            if (len2 < 1e-8f) return Vector3.Distance(p, a);
            float t = Mathf.Clamp01(Vector3.Dot(p - a, ab) / len2);
            return Vector3.Distance(p, a + ab * t);
        }
    }

    /// <summary>Per-frame player sample shared by pads, rings and pickups.</summary>
    public struct SpeedPlayerProbe
    {
        public bool Valid;
        public Vector3 Head, BodyCenter, PreviousBodyCenter, Feet, Velocity;
        public bool LeftTracked, RightTracked;
        public Vector3 LeftHand, RightHand;
    }
}
#endif
