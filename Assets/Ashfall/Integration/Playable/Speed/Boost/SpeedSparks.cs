#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Pooled additive spark streaks drawn as one dynamic world-space mesh (the project ships without the
    /// ParticleSystem module). Each spark is a velocity-stretched quad facing the viewer.
    /// </summary>
    public sealed class SpeedSparks
    {
        const int Capacity = 160;
        readonly Vector3[] pos = new Vector3[Capacity], vel = new Vector3[Capacity];
        readonly float[] life = new float[Capacity], maxLife = new float[Capacity], size = new float[Capacity];
        readonly Color[] tint = new Color[Capacity];
        readonly Vector3[] verts = new Vector3[Capacity * 4];
        readonly Color[] colors = new Color[Capacity * 4];
        int next, alive;
        Mesh mesh;
        MeshRenderer renderer;
        Transform host;

        public void Attach(Transform parent)
        {
            if (host != null) return;
            var go = new GameObject("SPEED sparks");
            go.transform.SetParent(parent, false);
            host = go.transform;
            mesh = new Mesh { name = "SPEED sparks" };
            mesh.MarkDynamic();
            var tris = new int[Capacity * 6];
            for (int i = 0; i < Capacity; i++)
            {
                int v = i * 4, t = i * 6;
                tris[t] = v; tris[t + 1] = v + 1; tris[t + 2] = v + 2; tris[t + 3] = v; tris[t + 4] = v + 2; tris[t + 5] = v + 3;
            }
            mesh.vertices = verts;
            mesh.colors = colors;
            mesh.uv = new Vector2[Capacity * 4];
            mesh.triangles = tris;
            renderer = SpeedGlowMaterials.Attach(go, mesh, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false));
            renderer.enabled = false;
        }

        public void Destroy()
        {
            if (host != null) Object.Destroy(host.gameObject);
            if (mesh != null) Object.Destroy(mesh);
            host = null; mesh = null; renderer = null; alive = 0;
        }

        public void Emit(Vector3 position, Color color, int count, Vector3 baseVelocity)
        {
            if (host == null) return;
            for (int n = 0; n < count; n++)
            {
                int i = next; next = (next + 1) % Capacity;
                if (life[i] <= 0f) alive++;
                pos[i] = position + Random.insideUnitSphere * .25f;
                vel[i] = baseVelocity + Random.onUnitSphere * Random.Range(3f, 9f);
                maxLife[i] = life[i] = Random.Range(.35f, .8f);
                size[i] = Random.Range(.03f, .07f);
                tint[i] = Color.Lerp(color, Color.white, Random.value * .45f);
            }
        }

        public void Step(float dt, Vector3 viewer)
        {
            if (host == null) return;
            if (alive <= 0) { if (renderer.enabled) renderer.enabled = false; return; }
            alive = 0;
            Vector3 min = new Vector3(float.MaxValue, float.MaxValue, float.MaxValue), max = -min;
            for (int i = 0; i < Capacity; i++)
            {
                int v = i * 4;
                if (life[i] <= 0f) { verts[v] = verts[v + 1] = verts[v + 2] = verts[v + 3] = Vector3.zero; continue; }
                life[i] -= dt;
                if (life[i] <= 0f) { verts[v] = verts[v + 1] = verts[v + 2] = verts[v + 3] = Vector3.zero; continue; }
                alive++;
                vel[i] += Physics.gravity * .6f * dt;
                vel[i] *= 1f - Mathf.Min(1f, 1.8f * dt);
                pos[i] += vel[i] * dt;
                float k = life[i] / maxLife[i];
                Vector3 tail = pos[i] - vel[i] * .045f;
                Vector3 axis = pos[i] - tail;
                Vector3 toView = viewer - pos[i];
                Vector3 side = Vector3.Cross(axis.sqrMagnitude > 1e-6f ? axis : Vector3.up, toView);
                side = side.sqrMagnitude > 1e-8f ? side.normalized * size[i] * k : Vector3.right * size[i] * k;
                verts[v] = tail - side * .3f; verts[v + 1] = pos[i] - side; verts[v + 2] = pos[i] + side; verts[v + 3] = tail + side * .3f;
                Color c = tint[i]; c.a = k;
                Color t = c; t.a = 0f;
                colors[v] = t; colors[v + 3] = t; colors[v + 1] = c; colors[v + 2] = c;
                min = Vector3.Min(min, Vector3.Min(tail, pos[i]));
                max = Vector3.Max(max, Vector3.Max(tail, pos[i]));
            }
            renderer.enabled = alive > 0;
            if (alive <= 0) return;
            // Mesh lives in world space: keep the host at the origin, unrotated.
            host.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            host.localScale = Vector3.one;
            mesh.vertices = verts;
            mesh.colors = colors;
            var b = new Bounds((min + max) * .5f, max - min + Vector3.one);
            mesh.bounds = b;
        }
    }
}
#endif
