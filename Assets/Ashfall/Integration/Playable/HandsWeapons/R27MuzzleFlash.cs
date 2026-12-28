#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 1.0.4 muzzle flash. Authored at the old rod's base size (radius .018 m, length .07 m)
    // so R23GunFeedback.PresentFlash keeps its per-gun scaling. Each new flash gets a random
    // roll, size, spike count and heat, and fades over its ~45 ms life.
    internal sealed class R27MuzzleFlash
    {
        const float R = .018f, L = .07f, Life = .045f;
        static readonly int FadeId = Shader.PropertyToID("_Fade"), SpikesId = Shader.PropertyToID("_Spikes"), HeatId = Shader.PropertyToID("_Heat"), LineId = Shader.PropertyToID("_LineLength"), TintId = Shader.PropertyToID("_Tint");
        readonly Transform node;
        readonly MeshRenderer renderer;
        readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        bool wasVisible;
        float started, roll, stretch = 1, girth = 1;
        // Warp Speed 0.1.0: flash, prongs, jet and spike line take the gun's tracer hue (R26TracerPalette.WarpHue).
        Color tint = new Color(1f, .66f, .14f, 1f);
        internal void Tint(Color hue) { tint = new Color(hue.r, hue.g, hue.b, 1f); }

        internal R27MuzzleFlash(Transform node)
        {
            this.node = node;
            renderer = node.GetComponent<MeshRenderer>();
        }

        internal static Material CreateMaterial()
        {
            var shader = Resources.Load<Shader>("R27MuzzleFlash");
            if (shader == null) throw new System.InvalidOperationException("R27MuzzleFlash shader missing");
            return new Material(shader) { name = "R27 muzzle flash", enableInstancing = true };
        }

        // Base scale (radius/.018, radius/.018, length/.07) comes from the caller.
        internal R27MuzzleSmoke Smoke = new R27MuzzleSmoke();

        internal void Present(bool visible, Vector3 baseScale)
        {
            Smoke.Advance();
            if (!visible)
            {
                wasVisible = false;
                if (node.gameObject.activeSelf) node.gameObject.SetActive(false);
                return;
            }
            float now = Time.unscaledTime;
            if (!wasVisible || !node.gameObject.activeSelf)
            {
                wasVisible = true;
                started = now;
                roll = Random.Range(0f, 360f);
                stretch = Random.Range(.85f, 1.3f);
                girth = Random.Range(.9f, 1.15f);
                block.SetFloat(SpikesId, Random.Range(4, 7));
                block.SetFloat(HeatId, Random.Range(.8f, 1.15f));
                Smoke.Emit(node.position + node.forward * (.03f * baseScale.z), node.forward, baseScale.x);
            }
            float age = now - started;
            float fade = age < .012f ? 1f : Mathf.Lerp(1f, .3f, Mathf.Clamp01((age - .012f) / (Life - .012f)));
            block.SetFloat(FadeId, fade);
            // The line runs one metre past the end of the jet (jet ends .62 local units out).
            float jetWorld = .6f * baseScale.z * stretch * Mathf.Max(1e-4f, node.parent != null ? node.parent.lossyScale.z : 1f);
            block.SetFloat(LineId, jetWorld + 1f);
            block.SetColor(TintId, tint);
            renderer.SetPropertyBlock(block);
            node.localRotation = Quaternion.Euler(0, 0, roll);
            node.localScale = new Vector3(baseScale.x * girth, baseScale.y * girth, baseScale.z * stretch);
            if (!node.gameObject.activeSelf) node.gameObject.SetActive(true);
        }

        internal static Mesh CreateMesh()
        {
            var positions = new List<Vector3>();
            var normals = new List<Vector3>();
            var uvs = new List<Vector4>();
            var triangles = new List<int>();

            // Forward flame cone along +Z.
            AxialQuad(positions, normals, uvs, triangles, new Vector3(0, 0, .004f), Vector3.forward, L * 2.3f, R * 1.45f, 0);
            // Four diagonal prongs, like a flash hider's side vents.
            for (int i = 0; i < 4; i++)
            {
                float a = (45f + 90f * i) * Mathf.Deg2Rad;
                var direction = new Vector3(Mathf.Cos(a) * .62f, Mathf.Sin(a) * .62f, 1f).normalized;
                AxialQuad(positions, normals, uvs, triangles, new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0) * R * .5f + Vector3.forward * .006f, direction, L * 1.15f, R * .62f, 1);
            }
            // Forward jet (~0.6 m at base scale) that runs into the first tracer dash.
            AxialQuad(positions, normals, uvs, triangles, new Vector3(0, 0, .02f), Vector3.forward, .6f, R * .42f, 3);
            // Tracer-style line from the jet's root, one metre past its tip (length set per flash in world metres).
            AxialQuad(positions, normals, uvs, triangles, new Vector3(0, 0, .02f), Vector3.forward, 0f, 0f, 4);
            // Face-on star burst at the muzzle.
            float s = R * 3.6f;
            int b = positions.Count;
            var corners = new[] { new Vector2(-1, -1), new Vector2(1, -1), new Vector2(1, 1), new Vector2(-1, 1) };
            foreach (var c in corners)
            {
                positions.Add(new Vector3(c.x * s, c.y * s, .012f));
                normals.Add(Vector3.forward);
                uvs.Add(new Vector4(c.x, c.y, 2, 0));
            }
            triangles.AddRange(new[] { b, b + 2, b + 1, b, b + 3, b + 2 });

            var mesh = new Mesh { name = "R27 muzzle flash" };
            mesh.SetVertices(positions);
            mesh.SetNormals(normals);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(triangles, 0);
            // Axial billboards widen in the vertex shader; keep the bounds generous.
            mesh.bounds = new Bounds(new Vector3(0, 0, 2f), new Vector3(.2f, .2f, 4.2f));
            return mesh;
        }

        static void AxialQuad(List<Vector3> positions, List<Vector3> normals, List<Vector4> uvs, List<int> triangles, Vector3 start, Vector3 axis, float length, float halfWidth, int part)
        {
            int b = positions.Count;
            for (int end = 0; end < 2; end++)
            for (int side = 0; side < 2; side++)
            {
                positions.Add(start + axis * (length * end));
                normals.Add(axis);
                uvs.Add(new Vector4(end, side == 0 ? -1 : 1, part, halfWidth));
            }
            triangles.AddRange(new[] { b, b + 2, b + 1, b + 1, b + 2, b + 3 });
        }
    }
}
#endif
