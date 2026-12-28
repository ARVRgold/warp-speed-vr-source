#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // Flat-shaded vertex-colour mesh builder for the Speed/Skyjack shader (alpha 0 = sky, < .5 = water, else lit colour).
    internal sealed class SkyjackMesh
    {
        static readonly Vector3 X = Vector3.right, Y = Vector3.up, Z = Vector3.forward;
        readonly Transform root;
        readonly Material mat;
        readonly List<Mesh> owned;
        readonly List<Vector3> vertices = new List<Vector3>();
        readonly List<Color32> colours = new List<Color32>();
        readonly List<int> indices = new List<int>();
        // Where a vertex lies on its face, in metres from the middle, and half the size of the face: the shader draws ink along the edges.
        // Half a size of 0 = no line there (the seams of a round thing are not edges).
        readonly List<Vector4> marks = new List<Vector4>();
        // What solid faces are printed with, next to their color: nothing, wood grain running along z or upward, or scales.
        internal const byte Plain = 255, GrainZ = 244, GrainY = 232, Scales = 220, Light = 208;
        internal byte Print = Plain;
        internal readonly Dictionary<int, byte> Printed = new Dictionary<int, byte>(); // the same by color: every wood gets its grain
        internal bool Ink = true;
        // > 0: boxes and prisms that would sit inside the flight corridor (this many metres around the line) are skipped.
        internal float Carve;
        internal int Carved;

        internal SkyjackMesh(Transform root, Material mat, List<Mesh> owned) { this.root = root; this.mat = mat; this.owned = owned; }

        internal static Color32 Tint(int color, float shade, byte mode = 255) =>
            new Color32((byte)Mathf.Min(255, (color >> 16) * shade), (byte)Mathf.Min(255, ((color >> 8) & 255) * shade), (byte)Mathf.Min(255, (color & 255) * shade), mode);

        internal void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, int color, float shade = 1, byte mode = 255)
        {
            int n = vertices.Count;
            vertices.Add(a); vertices.Add(b); vertices.Add(c); vertices.Add(d);
            var tint = Tint(color, shade, mode != 255 ? mode : Print == Plain && Printed.TryGetValue(color, out byte wood) ? wood : Print);
            for (int i = 0; i < 4; i++) { colours.Add(tint); marks.Add(default); }
            indices.Add(n); indices.Add(n + 1); indices.Add(n + 2); indices.Add(n); indices.Add(n + 2); indices.Add(n + 3);
        }

        // The same with ink along its edges: a-b and d-c are `wide` long, a-d and b-c `tall`; 0 leaves the two edges across it without a line.
        void Lined(Vector3 a, Vector3 b, Vector3 c, Vector3 d, int color, float shade, byte mode, float wide, float tall)
        {
            int n = marks.Count; Quad(a, b, c, d, color, shade, mode); if (!Ink || mode != 255) return;
            float u = wide * .5f, v = tall * .5f; marks[n] = new Vector4(-u, -v, u, v); marks[n + 1] = new Vector4(u, -v, u, v); marks[n + 2] = new Vector4(u, v, u, v); marks[n + 3] = new Vector4(-u, v, u, v);
        }

        /// <summary>A face that knows where it lies on a longer surface: u runs along a-b, v along a-d, in scales.</summary>
        internal void Scaled(Vector3 a, Vector3 b, Vector3 c, Vector3 d, int color, float shade, Vector2 from, Vector2 to)
        {
            int n = marks.Count; Quad(a, b, c, d, color, shade, Scales);
            marks[n] = new Vector4(from.x, from.y, 0, 0); marks[n + 1] = new Vector4(to.x, from.y, 0, 0); marks[n + 2] = new Vector4(to.x, to.y, 0, 0); marks[n + 3] = new Vector4(from.x, to.y, 0, 0);
        }

        internal void Tri(Vector3 a, Vector3 b, Vector3 c, int color, float shade = 1)
        {
            int n = vertices.Count;
            vertices.Add(a); vertices.Add(b); vertices.Add(c);
            var tint = Tint(color, shade, Print == Plain && Printed.TryGetValue(color, out byte wood) ? wood : Print);
            for (int i = 0; i < 3; i++) { colours.Add(tint); marks.Add(default); }
            indices.Add(n); indices.Add(n + 1); indices.Add(n + 2);
        }

        /// <summary>A shape cut from paper, seen from both sides: its color, an ink line around it and a cream edge around that. `cut` runs
        /// counterclockwise in metres; star = seen from its middle (a star), otherwise from its first corner (anything a pair of scissors
        /// can cut in one go from there).</summary>
        internal void Paper(Vector3 at, Quaternion q, Vector2[] cut, int color, bool star = false, float ink = .035f, float edge = .045f)
        {
            PaperLayer(at, q, cut, ink + edge, 0, 0xf4ecd8, star);
            for (int s = -1; s <= 1; s += 2) { PaperLayer(at, q, cut, ink, s * ink * .35f, 0x171416, star); PaperLayer(at, q, cut, 0, s * ink * .7f, color, star); }
        }

        void PaperLayer(Vector3 at, Quaternion q, Vector2[] cut, float grow, float z, int color, bool star)
        {
            int n = cut.Length; var p = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                Vector2 a = (cut[i] - cut[(i + n - 1) % n]).normalized, b = (cut[(i + 1) % n] - cut[i]).normalized, o = new Vector2(a.y + b.y, -a.x - b.x);
                float l = o.magnitude; o = l > .05f ? o / l * Mathf.Min(2.2f, 2 / l) : new Vector2(a.y, -a.x);
                Vector2 c = cut[i] + o * grow; p[i] = at + q * new Vector3(c.x, c.y, z);
            }
            if (star) for (int i = 0; i < n; i++) Tri(at + q * new Vector3(0, 0, z), p[i], p[(i + 1) % n], color);
            else for (int i = 1; i < n - 1; i++) Tri(p[0], p[i], p[i + 1], color);
        }

        // Legacy: box rolled about Z.
        internal void Box(Vector3 p, Vector3 size, int c, float roll = 0, byte mode = 255) => Box(p, size, c, Quaternion.AngleAxis(roll, Z), mode);

        internal void Box(Vector3 p, Vector3 size, int c, Quaternion q, byte mode = 255) => Box(p, size, c, q, mode, true);

        // ends = false: the two ends along x touch the next piece of the same thing, so there is no line there.
        void Box(Vector3 p, Vector3 size, int c, Quaternion q, byte mode, bool ends)
        {
            if (Carve > 0 && SkyjackTrack.Intrudes(p, q, size * .5f, Carve)) { Carved++; return; }
            Vector3 a = q * X * size.x * .5f, b = q * Y * size.y * .5f, d = q * Z * size.z * .5f;
            // Fake sun from above and slightly right: top brightest, underside darkest.
            float wx = ends ? size.x : 0, wy = size.y, wz = size.z;
            Lined(p - a - b - d, p + a - b - d, p + a + b - d, p - a + b - d, c, Shade(-d), mode, wx, wy);
            Lined(p - a - b + d, p + a - b + d, p + a + b + d, p - a + b + d, c, Shade(d), mode, wx, wy);
            Lined(p - a + b - d, p + a + b - d, p + a + b + d, p - a + b + d, c, Shade(b), mode, wx, wz);
            Lined(p - a - b - d, p + a - b - d, p + a - b + d, p - a - b + d, c, Shade(-b), mode, wx, wz);
            Lined(p - a - b - d, p - a + b - d, p - a + b + d, p - a - b + d, c, Shade(-a), mode, wy, wz);
            Lined(p + a - b - d, p + a + b - d, p + a + b + d, p + a - b + d, c, Shade(a), mode, wy, wz);
        }

        static readonly Vector3 Sun = new Vector3(.35f, .85f, -.4f).normalized;
        static float Shade(Vector3 n)
        {
            if (n.sqrMagnitude < 1e-8f) return .8f;
            return .52f + .48f * Mathf.Clamp01(Vector3.Dot(n.normalized, Sun) * .5f + .5f);
        }

        // Prism (cylinder) from a to b with radius r. Caps optional.
        internal void Prism(Vector3 a, Vector3 b, float r, int sides, int color, bool caps = true, float r2 = -1)
        {
            if (r2 < 0) r2 = r;
            Vector3 axis = b - a;
            if (axis.sqrMagnitude < 1e-6f) return;
            Quaternion q = Quaternion.LookRotation(axis.normalized, Mathf.Abs(Vector3.Dot(axis.normalized, Y)) > .95f ? Z : Y);
            if (Carve > 0 && SkyjackTrack.Intrudes((a + b) * .5f, q, new Vector3(Mathf.Max(r, r2), Mathf.Max(r, r2), axis.magnitude * .5f), Carve)) { Carved++; return; }
            for (int i = 0; i < sides; i++)
            {
                float a0 = 360f * i / sides, a1 = 360f * (i + 1) / sides;
                Vector3 u = q * (Quaternion.AngleAxis(a0, Z) * Y), v = q * (Quaternion.AngleAxis(a1, Z) * Y);
                float shade = Shade(u + v);
                Lined(a + u * r, a + v * r, b + v * r2, b + u * r2, color, shade, 255, 0, axis.magnitude);
                if (caps)
                {
                    Tri(a, a + v * r, a + u * r, color, Shade(-axis));
                    Tri(b, b + u * r2, b + v * r2, color, Shade(axis));
                }
            }
        }

        // Ring of boxes in the XY plane of q (normal = q*Z).
        internal void Ring(Vector3 centre, Quaternion q, float r, float width, float depth, int color, int count = 32, float gap = 0)
        {
            for (int i = 0; i < count; i++)
            {
                float a = 360f * i / count;
                Quaternion local = q * Quaternion.AngleAxis(a, Z);
                Box(centre + local * Y * r, new Vector3(2 * r * Mathf.Tan(Mathf.PI / count) * (1 - gap) + .02f, width, depth), color, local, 255, gap > 0);
            }
        }

        // Flat annulus (or disc when inner = 0) in the XY plane of q. Two-sided via Cull Off.
        internal void Disc(Vector3 centre, Quaternion q, float inner, float outer, int color, int count = 32, float shade = 1, byte mode = 255)
        {
            for (int i = 0; i < count; i++)
            {
                Vector3 u = q * (Quaternion.AngleAxis(360f * i / count, Z) * Y), v = q * (Quaternion.AngleAxis(360f * (i + 1) / count, Z) * Y);
                int n = marks.Count; Lined(centre + u * inner, centre + u * outer, centre + v * outer, centre + v * inner, color, shade, mode, outer - inner, 0);
                if (inner <= 0 && Ink && mode == 255) { marks[n] = marks[n + 3] = new Vector4(0, 0, outer, 0); marks[n + 1] = marks[n + 2] = new Vector4(outer, 0, outer, 0); } // a full disc has one edge
            }
        }

        // Shallow cone (cymbal, bell flare): from radius r0 at centre plane to r1 offset by depth along q*Z.
        internal void Cone(Vector3 centre, Quaternion q, float r0, float r1, float depth, int color, int count = 32, int color2 = -1)
        {
            Vector3 n = q * Z;
            for (int i = 0; i < count; i++)
            {
                Vector3 u = q * (Quaternion.AngleAxis(360f * i / count, Z) * Y), v = q * (Quaternion.AngleAxis(360f * (i + 1) / count, Z) * Y);
                Lined(centre + u * r0, centre + u * r1 + n * depth, centre + v * r1 + n * depth, centre + v * r0,
                    color2 >= 0 && i % 2 == 1 ? color2 : color, Shade(u + v + n * .6f), 255, new Vector2(r1 - r0, depth).magnitude, 0);
            }
        }

        internal int VertexCount => vertices.Count;

        internal Transform Bake(string name, Vector3 at, Transform parent = null)
        {
            var m = new Mesh { name = name };
            if (vertices.Count > 65535) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            m.SetVertices(vertices); m.SetColors(colours); m.SetUVs(0, marks); m.SetTriangles(indices, 0);
            m.RecalculateBounds();
            vertices.Clear(); colours.Clear(); marks.Clear(); indices.Clear(); owned.Add(m);
            var g = new GameObject(name);
            g.transform.SetParent(parent != null ? parent : root, false); g.transform.localPosition = at;
            g.AddComponent<MeshFilter>().sharedMesh = m;
            var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false;
            return g.transform;
        }

        // Rebuild an existing dynamic mesh in place (trails).
        internal void Into(Mesh m)
        {
            m.Clear();
            m.SetVertices(vertices); m.SetColors(colours); m.SetUVs(0, marks); m.SetTriangles(indices, 0);
            m.RecalculateBounds();
            vertices.Clear(); colours.Clear(); marks.Clear(); indices.Clear();
        }
    }
}
#endif
