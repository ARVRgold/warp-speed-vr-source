#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    // r24 BUILDER: the eight primitive shapes, built in code. Every shape fills the box -0.5..0.5 on each axis, so a
    // piece's size is simply its scale. Templates are shared: chunk meshes copy their arrays, live pieces and
    // colliders use the Mesh objects. Nothing here comes from another game's assets.
    public sealed class R26BuilderTemplate
    {
        public Vector3[] Vertices, Normals; public int[] Triangles;
        public Vector2[] SourceUV; public Color32[] SourceColor; public ushort[] Tile;
        public Mesh Mesh, Collision;    // Collision is a lighter convex hull for round shapes (PhysX hull limits)
    }

    public static class R26BuilderMeshes
    {
        static readonly R26BuilderTemplate[] templates = new R26BuilderTemplate[R26BuilderRules.ShapeCount];
        static Mesh wireBox;

        public static Vector3 DefaultSize(R26BuilderShape shape)
        {
            switch (shape)
            {
                case R26BuilderShape.Ramp: return new Vector3(1, 1, 2);
                case R26BuilderShape.Roof: return new Vector3(2, 1, 2);
                case R26BuilderShape.Dome: return new Vector3(2, 1, 2);
                default: return Vector3.one;
            }
        }

        public static R26BuilderTemplate Get(R26BuilderShape shape)
        {
            int index = Mathf.Clamp((int)shape, 0, templates.Length - 1);
            if (templates[index] != null && templates[index].Mesh != null) return templates[index];
            var build = new Builder();
            switch ((R26BuilderShape)index)
            {
                case R26BuilderShape.Ramp: Ramp(build); break;
                case R26BuilderShape.Roof: Roof(build); break;
                case R26BuilderShape.Cylinder: Cylinder(build, 24); break;
                case R26BuilderShape.Cone: Cone(build, 24); break;
                case R26BuilderShape.Pyramid: Pyramid(build); break;
                case R26BuilderShape.Sphere: Sphere(build, 20, 12, false); break;
                case R26BuilderShape.Dome: Sphere(build, 20, 8, true); break;
                default: Cube(build); break;
            }
            var template = build.Finish("R26 builder " + R26BuilderRules.ShapeNames[index].ToLowerInvariant());
            if (index == (int)R26BuilderShape.Sphere || index == (int)R26BuilderShape.Dome)
            {
                var hull = new Builder(); Sphere(hull, 12, index == (int)R26BuilderShape.Dome ? 5 : 8, index == (int)R26BuilderShape.Dome);
                template.Collision = hull.Finish(template.Mesh.name + " hull").Mesh;
            }
            else template.Collision = template.Mesh;
            templates[index] = template; return template;
        }

        // Twelve box edges as thin line quads are not needed: a line-topology mesh draws them in one call.
        public static Mesh WireBox
        {
            get
            {
                if (wireBox != null) return wireBox;
                var v = new Vector3[8]; for (int i = 0; i < 8; i++) v[i] = new Vector3((i & 1) == 0 ? -.5f : .5f, (i & 2) == 0 ? -.5f : .5f, (i & 4) == 0 ? -.5f : .5f);
                wireBox = new Mesh { name = "R26 builder wire box", hideFlags = HideFlags.DontSave };
                wireBox.vertices = v; wireBox.SetIndices(new[] { 0, 1, 2, 3, 4, 5, 6, 7, 0, 2, 1, 3, 4, 6, 5, 7, 0, 4, 1, 5, 2, 6, 3, 7 }, MeshTopology.Lines, 0);
                wireBox.bounds = new Bounds(Vector3.zero, Vector3.one); return wireBox;
            }
        }

        sealed class Builder
        {
            readonly List<Vector3> vertices = new List<Vector3>(), normals = new List<Vector3>(); readonly List<int> triangles = new List<int>();
            // A flat convex face: the loop may wind either way, the outward normal decides.
            public void Face(Vector3 normal, params Vector3[] loop)
            {
                normal.Normalize(); int first = vertices.Count;
                foreach (var point in loop) { vertices.Add(point); normals.Add(normal); }
                for (int i = 1; i + 1 < loop.Length; i++) Triangle(first, first + i, first + i + 1, normal);
            }
            public int Vertex(Vector3 point, Vector3 normal) { vertices.Add(point); normals.Add(normal.normalized); return vertices.Count - 1; }
            // Unity draws a triangle from the side its cross product points to.
            public void Triangle(int a, int b, int c, Vector3 outward)
            {
                Vector3 cross = Vector3.Cross(vertices[b] - vertices[a], vertices[c] - vertices[a]);
                if (cross.sqrMagnitude < 1e-12f) return;
                triangles.Add(a); if (Vector3.Dot(cross, outward) >= 0) { triangles.Add(b); triangles.Add(c); } else { triangles.Add(c); triangles.Add(b); }
            }
            public void Quad(int a, int b, int c, int d, Vector3 outward) { Triangle(a, b, c, outward); Triangle(a, c, d, outward); }
            public R26BuilderTemplate Finish(string name)
            {
                var t = new R26BuilderTemplate { Vertices = vertices.ToArray(), Normals = normals.ToArray(), Triangles = triangles.ToArray() };
                var colors = new Color32[t.Vertices.Length]; var uv = new Vector2[t.Vertices.Length];
                for (int i = 0; i < colors.Length; i++) colors[i] = new Color32(255, 255, 255, 0);
                t.Mesh = new Mesh { name = name, hideFlags = HideFlags.DontSave };
                t.Mesh.vertices = t.Vertices; t.Mesh.normals = t.Normals; t.Mesh.colors32 = colors; t.Mesh.uv = uv; t.Mesh.triangles = t.Triangles;
                t.Mesh.bounds = new Bounds(Vector3.zero, Vector3.one); return t;
            }
        }

        const float H = .5f;
        static void Cube(Builder b)
        {
            b.Face(Vector3.up, new Vector3(-H, H, -H), new Vector3(-H, H, H), new Vector3(H, H, H), new Vector3(H, H, -H));
            b.Face(Vector3.down, new Vector3(-H, -H, -H), new Vector3(H, -H, -H), new Vector3(H, -H, H), new Vector3(-H, -H, H));
            b.Face(Vector3.right, new Vector3(H, -H, -H), new Vector3(H, H, -H), new Vector3(H, H, H), new Vector3(H, -H, H));
            b.Face(Vector3.left, new Vector3(-H, -H, -H), new Vector3(-H, -H, H), new Vector3(-H, H, H), new Vector3(-H, H, -H));
            b.Face(Vector3.forward, new Vector3(-H, -H, H), new Vector3(H, -H, H), new Vector3(H, H, H), new Vector3(-H, H, H));
            b.Face(Vector3.back, new Vector3(-H, -H, -H), new Vector3(-H, H, -H), new Vector3(H, H, -H), new Vector3(H, -H, -H));
        }
        // Wedge: low edge at -Z, full height at +Z.
        static void Ramp(Builder b)
        {
            b.Face(Vector3.down, new Vector3(-H, -H, -H), new Vector3(H, -H, -H), new Vector3(H, -H, H), new Vector3(-H, -H, H));
            b.Face(Vector3.forward, new Vector3(-H, -H, H), new Vector3(H, -H, H), new Vector3(H, H, H), new Vector3(-H, H, H));
            b.Face(new Vector3(0, 1, -1), new Vector3(-H, -H, -H), new Vector3(-H, H, H), new Vector3(H, H, H), new Vector3(H, -H, -H));
            b.Face(Vector3.left, new Vector3(-H, -H, -H), new Vector3(-H, -H, H), new Vector3(-H, H, H));
            b.Face(Vector3.right, new Vector3(H, -H, -H), new Vector3(H, H, H), new Vector3(H, -H, H));
        }
        // Gable: ridge along X at the top.
        static void Roof(Builder b)
        {
            b.Face(Vector3.down, new Vector3(-H, -H, -H), new Vector3(H, -H, -H), new Vector3(H, -H, H), new Vector3(-H, -H, H));
            b.Face(new Vector3(0, .5f, -1), new Vector3(-H, -H, -H), new Vector3(-H, H, 0), new Vector3(H, H, 0), new Vector3(H, -H, -H));
            b.Face(new Vector3(0, .5f, 1), new Vector3(-H, -H, H), new Vector3(H, -H, H), new Vector3(H, H, 0), new Vector3(-H, H, 0));
            b.Face(Vector3.left, new Vector3(-H, -H, -H), new Vector3(-H, -H, H), new Vector3(-H, H, 0));
            b.Face(Vector3.right, new Vector3(H, -H, -H), new Vector3(H, H, 0), new Vector3(H, -H, H));
        }
        static void Pyramid(Builder b)
        {
            var apex = new Vector3(0, H, 0);
            b.Face(Vector3.down, new Vector3(-H, -H, -H), new Vector3(H, -H, -H), new Vector3(H, -H, H), new Vector3(-H, -H, H));
            b.Face(new Vector3(0, .5f, -1), new Vector3(-H, -H, -H), apex, new Vector3(H, -H, -H));
            b.Face(new Vector3(0, .5f, 1), new Vector3(-H, -H, H), new Vector3(H, -H, H), apex);
            b.Face(new Vector3(-1, .5f, 0), new Vector3(-H, -H, -H), new Vector3(-H, -H, H), apex);
            b.Face(new Vector3(1, .5f, 0), new Vector3(H, -H, -H), apex, new Vector3(H, -H, H));
        }
        static Vector3 Ring(int i, int segments, float radius, float y) { float a = i * Mathf.PI * 2 / segments; return new Vector3(Mathf.Cos(a) * radius, y, Mathf.Sin(a) * radius); }
        static void Cap(Builder b, int segments, float y, Vector3 normal)
        {
            var loop = new Vector3[segments]; for (int i = 0; i < segments; i++) loop[i] = Ring(i, segments, H, y);
            b.Face(normal, loop);
        }
        static void Cylinder(Builder b, int segments)
        {
            for (int i = 0; i < segments; i++)
            {
                Vector3 n0 = Ring(i, segments, 1, 0), n1 = Ring(i + 1, segments, 1, 0);
                int a = b.Vertex(Ring(i, segments, H, -H), n0), c = b.Vertex(Ring(i, segments, H, H), n0), d = b.Vertex(Ring(i + 1, segments, H, H), n1), e = b.Vertex(Ring(i + 1, segments, H, -H), n1);
                b.Quad(a, c, d, e, n0 + n1);
            }
            Cap(b, segments, H, Vector3.up); Cap(b, segments, -H, Vector3.down);
        }
        static void Cone(Builder b, int segments)
        {
            // Side normal of a cone with radius .5 and height 1: (cos, .5, sin) before normalising.
            for (int i = 0; i < segments; i++)
            {
                Vector3 n0 = Ring(i, segments, 1, .5f), n1 = Ring(i + 1, segments, 1, .5f);
                int a = b.Vertex(Ring(i, segments, H, -H), n0), apex = b.Vertex(new Vector3(0, H, 0), n0 + n1), c = b.Vertex(Ring(i + 1, segments, H, -H), n1);
                b.Triangle(a, apex, c, n0 + n1);
            }
            Cap(b, segments, -H, Vector3.down);
        }
        // Full sphere, or its upper half stretched to fill the box (a dome with a flat base).
        static void Sphere(Builder b, int segments, int rings, bool dome)
        {
            var rows = new int[rings + 1][];
            for (int r = 0; r <= rings; r++)
            {
                float polar = dome ? Mathf.PI * .5f * r / rings : Mathf.PI * r / rings; // 0 at the top
                float y = Mathf.Cos(polar), radius = Mathf.Sin(polar); rows[r] = new int[segments + 1];
                for (int s = 0; s <= segments; s++)
                {
                    float a = s * Mathf.PI * 2 / segments; var unit = new Vector3(Mathf.Cos(a) * radius, y, Mathf.Sin(a) * radius);
                    // The dome maps height 0..1 to -0.5..0.5, so its normals lean by the same factor of two.
                    Vector3 point = dome ? new Vector3(unit.x * H, unit.y - H, unit.z * H) : unit * H, normal = dome ? new Vector3(unit.x * 2, unit.y, unit.z * 2) : unit;
                    rows[r][s] = b.Vertex(point, normal);
                }
            }
            for (int r = 0; r < rings; r++)
                for (int s = 0; s < segments; s++)
                {
                    float a = (s + .5f) * Mathf.PI * 2 / segments; float polar = (dome ? Mathf.PI * .5f : Mathf.PI) * (r + .5f) / rings;
                    var outward = new Vector3(Mathf.Cos(a) * Mathf.Sin(polar), Mathf.Cos(polar), Mathf.Sin(a) * Mathf.Sin(polar));
                    b.Quad(rows[r][s], rows[r][s + 1], rows[r + 1][s + 1], rows[r + 1][s], outward);
                }
            if (dome) Cap(b, segments, -H, Vector3.down);
        }

        // Appends one piece to chunk buffers, in the chunk's local space. Colour and finish ride in the vertices
        // (rgb = sRGB colour, a = glow; uv = metallic, smoothness) so every piece shares one material.
        public static void Append(R26BuilderPiece piece, Vector3 origin, List<Vector3> vertices, List<Vector3> normals, List<Color32> colors, List<Vector2> uv, List<int> triangles)
        {
            var template = Get(piece.Shape); int first = vertices.Count;
            Quaternion rotation = piece.Rotation; Vector3 size = piece.Size, centre = piece.Position - origin;
            var inverse = new Vector3(1 / Mathf.Max(size.x, 1e-4f), 1 / Mathf.Max(size.y, 1e-4f), 1 / Mathf.Max(size.z, 1e-4f));
            Color32 color = R26BuilderRules.PaletteColor(piece.color); Vector3 surface = R26BuilderRules.FinishSurface(piece.finish);
            color.a = (byte)Mathf.RoundToInt(surface.z * 255); var surfaceUv = new Vector2(surface.x, surface.y);
            for (int i = 0; i < template.Vertices.Length; i++)
            {
                vertices.Add(centre + rotation * Vector3.Scale(template.Vertices[i], size));
                normals.Add((rotation * Vector3.Scale(template.Normals[i], inverse)).normalized);
                colors.Add(color); uv.Add(surfaceUv);
            }
            for (int i = 0; i < template.Triangles.Length; i++) triangles.Add(first + template.Triangles[i]);
        }
    }
}
#endif
