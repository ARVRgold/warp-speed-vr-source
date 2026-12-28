#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Warp Speed play-space edge: the one shared, visible look for collision a player can hit but no art shows
    /// (author rule 2026-12-12: nothing fully transparent, no invisible walls). A hand-tied cord net with wide
    /// holes in one loud ink per map, inked black around the edges. It draws itself in and then runs hot as a player
    /// closes in, so a 58 m/s flyer reads the edge a second or more before reaching it. Far away it is gone, so it never
    /// hides a sky or a monster, and tall striped poles with strings of bulbs mark the edge at every distance.
    ///
    /// Geometry: each collider's surface drawn <see cref="Inset"/> metres inside the collider (boxes shrink, one-
    /// sided meshes move against their normal). A player is stopped at the collider face and sees the fence just
    /// beyond it; any authored art within the inset sits in front of the fence and hides it, so collision that
    /// already has art needs no special case. One material, one mesh, one draw call per edge.
    ///
    /// Use: <see cref="FromLayer"/> after a map has built its colliders (the forge loader does this for every
    /// players-only collider), or <see cref="Build"/> with any colliders that mark a play-space edge.
    /// </summary>
    public sealed class SpeedPlayEdge : MonoBehaviour
    {
        public const float Inset = .25f;
        public const string ShaderName = "SpeedPlayEdge";
        static Material shared;
        static bool hooked;
        static readonly int EyeId = Shader.PropertyToID("_SpeedEdgeEye"), LitId = Shader.PropertyToID("_Lit"), InkId = Shader.PropertyToID("_Ink");

        Mesh mesh;
        public Mesh EdgeMesh { get { return mesh; } }
        public int ColliderCount { get; private set; }
        public int TriangleCount { get; private set; }
        public float AreaM2 { get; private set; }

        /// <summary>Draws the edge on every enabled, non-trigger collider under <paramref name="root"/> whose
        /// GameObject is on <paramref name="colliderLayer"/>. Returns null when there are none.</summary>
        public static SpeedPlayEdge FromLayer(Transform root, int colliderLayer, int drawLayer, string map = null)
        {
            if (root == null) return null;
            var found = new List<Collider>();
            foreach (var c in root.GetComponentsInChildren<Collider>(true))
                if (c.enabled && !c.isTrigger && c.gameObject.layer == colliderLayer) found.Add(c);
            return Build(root, found, drawLayer, map);
        }

        public static SpeedPlayEdge Build(Transform root, IList<Collider> colliders, int drawLayer, string map = null)
        {
            if (root == null || colliders == null || colliders.Count == 0) return null;
            var material = SharedMaterial();
            if (material == null) { Debug.LogWarning("SPEED edge: shader " + ShaderName + " missing; play-space edge not drawn"); return null; }
            var b = new Builder();
            int used = 0;
            Matrix4x4 toRoot = root.worldToLocalMatrix;
            foreach (var c in colliders)
            {
                if (c == null) continue;
                Matrix4x4 pose = toRoot * c.transform.localToWorldMatrix;
                if (c is BoxCollider box) { b.Box(pose, box.center, box.size); used++; }
                else if (c is MeshCollider meshCollider && meshCollider.sharedMesh != null && meshCollider.sharedMesh.isReadable)
                { b.Mesh(pose, meshCollider.sharedMesh); used++; }
            }
            if (b.Triangles == 0) return null;

            var node = new GameObject("Speed play edge");
            node.layer = drawLayer;
            node.transform.SetParent(root, false);
            var edge = node.AddComponent<SpeedPlayEdge>();
            edge.mesh = b.Finish("Speed play edge");
            edge.ColliderCount = used; edge.TriangleCount = b.Triangles; edge.AreaM2 = b.Area;
            node.AddComponent<MeshFilter>().sharedMesh = edge.mesh;
            var renderer = node.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off; renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
            material.SetColor(InkId, InkOf(map));
            UpdateLighting();
            Debug.Log("SPEED edge: " + used + " colliders, " + edge.TriangleCount + " triangles, " + Mathf.RoundToInt(edge.AreaM2) + " m2 under " + root.name);
            return edge;
        }

        // The ink that stands off each map's sky and ground and still belongs to its palette.
        internal static Color InkOf(string map)
        {
            switch (map)
            {
                case "forge:demo-arena": return new Color(1f, .22f, .56f);
                case "forge:cloudweir": return new Color(.95f, .27f, .20f);
                case "forge:last-berth": return new Color(.16f, .80f, .74f);
                case "forge:starwell": return new Color(1f, .45f, .06f);
                case "forge:stonewood": return new Color(.70f, .95f, .12f);
                case "forge:windseam": return new Color(.10f, .74f, .72f);
                case "forge:sodium-knot": return new Color(.62f, .90f, 1f);
                case "forge:lullaby": return new Color(1f, .80f, .16f);
                case "forge:amp-sky": return new Color(1f, .80f, .16f);
                case "forge:screamline": return new Color(1f, .22f, .56f);
                case "forge:relay": return new Color(.95f, .22f, .12f);
                default: return new Color(1f, .36f, .08f);
            }
        }

        static Material SharedMaterial()
        {
            if (shared != null) return shared;
            var shader = Resources.Load<Shader>(ShaderName);
            if (shader == null || !shader.isSupported) return null;
            shared = new Material(shader) { name = "Speed play edge", hideFlags = HideFlags.DontSave };
            if (!hooked) { RenderPipelineManager.beginCameraRendering += BeginCamera; hooked = true; }
            return shared;
        }

        // Heat and fog are measured from the camera that is rendering (head, spectator or capture camera).
        static void BeginCamera(ScriptableRenderContext context, Camera camera)
        {
            if (camera != null) Shader.SetGlobalVector(EyeId, camera.transform.position);
        }

        // Follows the map's ambient and sun so the rust sits in the scene; the ember lines are emissive and stay
        // visible on the darkest map.
        static void UpdateLighting()
        {
            if (shared == null) return;
            Color lit = RenderSettings.ambientMode == AmbientMode.Trilight
                ? (RenderSettings.ambientSkyColor + RenderSettings.ambientEquatorColor) * .5f
                : RenderSettings.ambientLight;
            lit *= Mathf.Max(.2f, RenderSettings.ambientIntensity);
            var sun = RenderSettings.sun;
            if (sun != null && sun.isActiveAndEnabled) lit += sun.color * sun.intensity * .45f;
            float luma = lit.r * .3f + lit.g * .59f + lit.b * .11f;
            if (luma < .3f) lit = luma > .001f ? lit * (.3f / luma) : new Color(.3f, .3f, .3f);
            if (luma > 1.25f) lit *= 1.25f / luma;
            lit.a = 1;
            shared.SetColor(LitId, lit);
        }

        void LateUpdate() { UpdateLighting(); }

        void OnDestroy() { if (mesh != null) Destroy(mesh); }

        sealed class Builder
        {
            readonly List<Vector3> positions = new List<Vector3>();
            readonly List<Vector2> metres = new List<Vector2>();
            readonly List<int> indices = new List<int>();
            internal int Triangles { get { return indices.Count / 3; } }
            internal float Area;

            // Each face of a box moved Inset (at most 45% of the box's thickness there) along its own inward normal,
            // keeping its full width and height so the fence reaches the collider's edges. Outward winding.
            internal void Box(Matrix4x4 pose, Vector3 center, Vector3 size)
            {
                Vector3 h = size * .5f, i = new Vector3(h.x - Mathf.Min(Inset, size.x * .45f), h.y - Mathf.Min(Inset, size.y * .45f), h.z - Mathf.Min(Inset, size.z * .45f));
                for (int axis = 0; axis < 3; axis++)
                    for (int side = -1; side <= 1; side += 2)
                    {
                        int u = (axis + 1) % 3, v = (axis + 2) % 3;
                        Vector3 o = Vector3.zero; o[axis] = side * i[axis];
                        Vector3 du = Vector3.zero; du[u] = h[u];
                        Vector3 dv = Vector3.zero; dv[v] = h[v];
                        // cross(du, dv) points along +axis; flip the order for the negative face.
                        Vector3 a = center + o - du - dv, b = center + o + du - dv, c = center + o + du + dv, d = center + o - du + dv;
                        a = pose.MultiplyPoint3x4(a); b = pose.MultiplyPoint3x4(b); c = pose.MultiplyPoint3x4(c); d = pose.MultiplyPoint3x4(d);
                        if (side > 0) Quad(a, b, c, d); else Quad(a, d, c, b);
                    }
            }

            // A collision mesh as cooked: the runtime keeps a two-sided mesh's reversed triangles in the same
            // index list, so drawing every triangle front-facing shows the side a player can stand on. One-sided
            // triangles move Inset against their normal (into the solid); two-sided sheets stay in place.
            internal void Mesh(Matrix4x4 pose, Mesh source)
            {
                var v = source.vertices; var t = source.triangles;
                var seen = new HashSet<long>();
                bool twoSided = false;
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    long key = Key(t[i], t[i + 1], t[i + 2]);
                    if (seen.Contains(Key(t[i], t[i + 2], t[i + 1]))) { twoSided = true; break; }
                    seen.Add(key);
                }
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    Vector3 a = pose.MultiplyPoint3x4(v[t[i]]), b = pose.MultiplyPoint3x4(v[t[i + 1]]), c = pose.MultiplyPoint3x4(v[t[i + 2]]);
                    Vector3 n = Vector3.Cross(b - a, c - a);
                    if (n.sqrMagnitude < 1e-10f) continue;
                    if (!twoSided) { Vector3 shift = -n.normalized * Inset; a += shift; b += shift; c += shift; }
                    Triangle(a, b, c);
                }
            }

            static long Key(int a, int b, int c)
            {
                // Rotation-invariant key for a winding: start at the smallest index.
                if (b < a && b < c) { int s = a; a = b; b = c; c = s; }
                else if (c < a && c < b) { int s = a; a = c; c = b; b = s; }
                return ((long)a << 42) ^ ((long)b << 21) ^ c;
            }

            void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d) { Triangle(a, b, c); Triangle(a, c, d); }

            // In Unity a triangle whose plain cross(b - a, c - a) points at the viewer is clockwise, i.e. front
            // facing (FORMAT.md section 4). Every vertex carries face-plane metres for the pattern:
            // walls use (distance along the wall, height), floors and ceilings use (x, z).
            void Triangle(Vector3 a, Vector3 b, Vector3 c)
            {
                Vector3 n = Vector3.Cross(b - a, c - a);
                float twice = n.magnitude; if (twice < 1e-6f) return;
                n /= twice; Area += twice * .5f;
                int at = positions.Count;
                positions.Add(a); positions.Add(b); positions.Add(c);
                if (Mathf.Abs(n.y) < .7f)
                {
                    var tangent = new Vector2(n.z, -n.x).normalized;
                    metres.Add(new Vector2(a.x * tangent.x + a.z * tangent.y, a.y));
                    metres.Add(new Vector2(b.x * tangent.x + b.z * tangent.y, b.y));
                    metres.Add(new Vector2(c.x * tangent.x + c.z * tangent.y, c.y));
                }
                else { metres.Add(new Vector2(a.x, a.z)); metres.Add(new Vector2(b.x, b.z)); metres.Add(new Vector2(c.x, c.z)); }
                indices.Add(at); indices.Add(at + 1); indices.Add(at + 2);
            }

            internal Mesh Finish(string name)
            {
                var m = new Mesh { name = name };
                m.indexFormat = positions.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16;
                m.SetVertices(positions); m.SetUVs(0, metres); m.SetTriangles(indices, 0);
                m.RecalculateBounds(); m.UploadMeshData(true);
                return m;
            }
        }
    }
}
#endif
