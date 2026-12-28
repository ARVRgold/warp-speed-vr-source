#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.Activities
{
    // 0.2.0 ASSETS: every build box becomes a welded scrap panel. A square-tube frame runs round the edge of the box's
    // big face (flush with the box outline, 1.5 cm proud of both faces) and walls get a diagonal brace. Visual only: no
    // colliders, so placement, hits, health and networking are unchanged. The frame sits under the panel root, so the
    // tier / damage tint and the hit flash (MaterialPropertyBlock in ReconcileStructure) colour it with the slab. Its
    // rust-and-steel finish is generated here (no asset), meshes are shared per box size.
    internal static class V020BuildArt
    {
        const float Tube = .09f, Brace = .07f, Proud = .015f;
        static Material material;
        static readonly Dictionary<long, Mesh> meshes = new Dictionary<long, Mesh>();

        internal static void AddFrame(Transform panelRoot, Vector3 boxCenter, Vector3 half, bool wall)
        {
            var mat = Material(); if (mat == null) return;
            var go = new GameObject("V020 scrap frame") { layer = 8 };
            go.transform.SetParent(panelRoot, false); go.transform.position = boxCenter; go.transform.rotation = panelRoot.rotation;
            go.AddComponent<MeshFilter>().sharedMesh = FrameMesh(half, wall);
            var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
        }

        static Material Material()
        {
            if (material != null) return material;
            var shader = Shader.Find("Universal Render Pipeline/Lit"); if (shader == null) shader = Shader.Find("Standard"); if (shader == null) return null;
            material = new Material(shader) { name = "V020 build frame" };
            var tex = FrameTexture();
            material.SetTexture("_BaseMap", tex); material.SetTexture("_MainTex", tex);
            material.SetColor("_BaseColor", Color.white); material.SetFloat("_Metallic", .55f); material.SetFloat("_Smoothness", .3f); material.SetFloat("_Glossiness", .3f);
            material.SetColor("_EmissionColor", Color.black); material.EnableKeyword("_EMISSION"); material.enableInstancing = true;
            return material;
        }

        // Mill-scale steel with rust blooms and dark pits; the tier tint (white / blue / orange) turns it raw, blued or primed.
        static Texture2D FrameTexture()
        {
            // 256 px: the 128 px first pass read as blocky "pixel camo" at 1:1 (verify3 build-wall-corner-1to1)
            const int n = 256; var t = new Texture2D(n, n, TextureFormat.RGBA32, true) { name = "V020 build frame finish", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 4 };
            var px = new Color32[n * n]; var steel = new Color(.40f, .39f, .37f); var rust = new Color(.42f, .21f, .10f); var dark = new Color(.13f, .09f, .07f);
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float u = x / (float)n, v = y / (float)n;
                float a = Tile(u, v, 3) * .5f + Tile(u, v, 7) * .3f + Tile(u, v, 17) * .15f + Tile(u, v, 41) * .05f;
                float pit = Tile(u, v, 19) * .6f + Tile(u, v, 43) * .4f;
                float grain = Tile(u, v, 97) - .5f;
                var c = Color.Lerp(steel, rust, Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.40f, .68f, a)));
                c = Color.Lerp(c, dark, .45f * Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.58f, .86f, pit)));
                c *= 1 + .12f * grain; c.a = 1;
                px[y * n + x] = c;
            }
            t.SetPixels32(px); t.Apply(true, true); return t;
        }

        // Tileable value noise (periodic in u and v) so the finish repeats without seams along long tubes.
        static float Tile(float u, float v, int cells)
        {
            float x = u * cells, y = v * cells; int x0 = Mathf.FloorToInt(x), y0 = Mathf.FloorToInt(y); float fx = x - x0, fy = y - y0;
            fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
            float a = Hash(x0, y0, cells), b = Hash(x0 + 1, y0, cells), c = Hash(x0, y0 + 1, cells), d = Hash(x0 + 1, y0 + 1, cells);
            return Mathf.Lerp(Mathf.Lerp(a, b, fx), Mathf.Lerp(c, d, fx), fy);
        }

        static float Hash(int x, int y, int period)
        {
            x = ((x % period) + period) % period; y = ((y % period) + period) % period;
            uint h = (uint)(x * 374761393 + y * 668265263 + period * 2246822519u); h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16;
            return (h & 0xffff) / 65535f;
        }

        static Mesh FrameMesh(Vector3 half, bool wall)
        {
            long key = Mathf.RoundToInt(half.x * 1000) + 10000L * Mathf.RoundToInt(half.y * 1000) + 100000000L * Mathf.RoundToInt(half.z * 1000) + (wall ? 1000000000000L : 0);
            Mesh mesh; if (meshes.TryGetValue(key, out mesh) && mesh != null) return mesh;
            // thin axis = the slab's thickness; a, b span the big face
            int thin = half.x <= half.y && half.x <= half.z ? 0 : half.y <= half.z ? 1 : 2;
            int ai = thin == 0 ? 2 : 0, bi = thin == 1 ? 2 : 1;
            Vector3 A = Axis(ai), B = Axis(bi), W = Axis(thin);
            float ha = half[ai], hb = half[bi], depth = half[thin] + Proud, w = Mathf.Min(Tube, Mathf.Min(ha, hb));
            var v = new List<Vector3>(); var nrm = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            // long rails along a at both b edges, short rails along b between them
            Box(v, nrm, uv, tri, B * (hb - w / 2), A, B, W, new Vector3(ha, w / 2, depth));
            Box(v, nrm, uv, tri, -B * (hb - w / 2), A, B, W, new Vector3(ha, w / 2, depth));
            if (hb - w > .01f)
            {
                Box(v, nrm, uv, tri, A * (ha - w / 2), B, A, W, new Vector3(hb - w, w / 2, depth));
                Box(v, nrm, uv, tri, -A * (ha - w / 2), B, A, W, new Vector3(hb - w, w / 2, depth));
            }
            if (wall && ha > .5f && hb > .5f)
            {
                // one diagonal brace, corner to corner inside the frame, a little less proud than the frame
                Vector2 p0 = new Vector2(-ha + w, -hb + w), p1 = new Vector2(ha - w, hb - w); Vector2 d = p1 - p0; float len = d.magnitude; d /= len;
                Vector3 along = A * d.x + B * d.y, across = Vector3.Cross(W, along).normalized;
                Box(v, nrm, uv, tri, Vector3.zero, along, across, W, new Vector3(len / 2 - Brace * .35f, Brace / 2, half[thin] + Proud * .6f));
            }
            mesh = new Mesh { name = "V020 scrap frame " + key };
            mesh.SetVertices(v); mesh.SetNormals(nrm); mesh.SetUVs(0, uv); mesh.SetTriangles(tri, 0); mesh.RecalculateBounds(); mesh.UploadMeshData(true);
            meshes[key] = mesh; return mesh;
        }

        static Vector3 Axis(int i) { return i == 0 ? Vector3.right : i == 1 ? Vector3.up : Vector3.forward; }

        // Oriented box: centre c, unit axes (x along the tube), half extents h. UVs run along the tube at 2 repeats per metre.
        static void Box(List<Vector3> v, List<Vector3> n, List<Vector2> uv, List<int> t, Vector3 c, Vector3 x, Vector3 y, Vector3 z, Vector3 h)
        {
            Vector3[] ax = { x, y, z };
            for (int f = 0; f < 6; f++)
            {
                int k = f >> 1; float s = (f & 1) == 0 ? 1 : -1;
                Vector3 normal = ax[k] * s, u = ax[(k + 1) % 3], w = ax[(k + 2) % 3];
                float hu = h[(k + 1) % 3], hw = h[(k + 2) % 3];
                Vector3 o = c + normal * h[k]; int start = v.Count;
                Vector3[] corners = { o - u * hu - w * hw, o + u * hu - w * hw, o + u * hu + w * hw, o - u * hu + w * hw };
                foreach (var p in corners)
                {
                    v.Add(p); n.Add(normal);
                    Vector3 q = p - c; uv.Add(new Vector2(Vector3.Dot(q, x) * 2f + c.magnitude, (Vector3.Dot(q, y) + Vector3.Dot(q, z)) * 2f));
                }
                // Unity front faces wind clockwise as seen from outside (along -normal)
                if (Vector3.Dot(Vector3.Cross(u, w), normal) > 0) { t.Add(start); t.Add(start + 1); t.Add(start + 2); t.Add(start); t.Add(start + 2); t.Add(start + 3); }
                else { t.Add(start); t.Add(start + 2); t.Add(start + 1); t.Add(start); t.Add(start + 3); t.Add(start + 2); }
            }
        }
    }
}
#endif
