#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 1.0.4: a little muzzle smoke. Each shot leaves one soft grey puff at the muzzle that drifts
    // up and a little forward, grows and fades over ~0.7 s. One world-space mesh per gun feedback.
    internal sealed class R27MuzzleSmoke
    {
        const int Capacity = 12;
        const float Life = .7f;
        struct Puff { public Vector3 Position, Velocity; public float Born, Size, Spin; public bool Live; }
        readonly Puff[] puffs = new Puff[Capacity];
        readonly Vector3[] vertices = new Vector3[Capacity * 4];
        readonly Vector4[] uvs = new Vector4[Capacity * 4];
        GameObject node;
        Mesh mesh;
        MeshRenderer renderer;
        int cursor, live;
        float lastAdvance = -1;
        static Material material;

        internal void Emit(Vector3 position, Vector3 forward, float scale)
        {
            Ensure();
            if (mesh == null) return;
            var puff = new Puff
            {
                Position = position,
                Velocity = forward * Random.Range(.25f, .45f) + Vector3.up * Random.Range(.08f, .16f) + Random.insideUnitSphere * .05f,
                Born = Time.unscaledTime,
                Size = .035f * Mathf.Clamp(scale, .6f, 1.5f) * Random.Range(.85f, 1.2f),
                Spin = Random.Range(0f, 6.28f),
                Live = true
            };
            puffs[cursor] = puff;
            cursor = (cursor + 1) % Capacity;
            live = Capacity;
        }

        internal void Advance()
        {
            if (mesh == null || live == 0) return;
            float now = Time.unscaledTime;
            if (now == lastAdvance) return;
            float dt = lastAdvance < 0 ? 0 : Mathf.Clamp(now - lastAdvance, 0, .1f);
            lastAdvance = now;
            int alive = 0;
            for (int i = 0; i < Capacity; i++)
            {
                ref var p = ref puffs[i];
                float age = now - p.Born;
                float alpha = 0, size = 0;
                if (p.Live && age < Life)
                {
                    p.Velocity *= Mathf.Exp(-dt * 3.5f);
                    p.Velocity += Vector3.up * (.12f * dt);
                    p.Position += p.Velocity * dt;
                    float t = age / Life;
                    size = p.Size * (1 + t * 2.6f);
                    alpha = .22f * Mathf.Clamp01(age / .03f) * (1 - t) * (1 - t);
                    alive++;
                }
                else p.Live = false;
                for (int c = 0; c < 4; c++)
                {
                    vertices[i * 4 + c] = p.Position;
                    float x = c == 0 || c == 3 ? -1 : 1, y = c < 2 ? -1 : 1;
                    uvs[i * 4 + c] = new Vector4(x, y, size, alpha);
                }
            }
            live = alive;
            mesh.SetVertices(vertices);
            mesh.SetUVs(0, uvs);
            if (renderer != null) renderer.enabled = alive > 0;
        }

        internal void Hide()
        {
            for (int i = 0; i < Capacity; i++) puffs[i].Live = false;
            live = 0;
            if (renderer != null) renderer.enabled = false;
        }

        void Ensure()
        {
            if (mesh != null) return;
            if (material == null)
            {
                var shader = Resources.Load<Shader>("R27MuzzleSmoke");
                if (shader == null) return;
                material = new Material(shader) { name = "R27 muzzle smoke" };
            }
            node = new GameObject("R27 muzzle smoke");
            node.layer = 18;
            mesh = new Mesh { name = "R27 muzzle smoke puffs" };
            mesh.MarkDynamic();
            mesh.SetVertices(vertices);
            mesh.SetUVs(0, uvs);
            var indices = new int[Capacity * 6];
            for (int i = 0; i < Capacity; i++)
            {
                int b = i * 4, k = i * 6;
                indices[k] = b; indices[k + 1] = b + 1; indices[k + 2] = b + 2; indices[k + 3] = b; indices[k + 4] = b + 2; indices[k + 5] = b + 3;
            }
            mesh.SetTriangles(indices, 0);
            mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 100000f);
            node.AddComponent<MeshFilter>().sharedMesh = mesh;
            renderer = node.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.enabled = false;
        }

        internal void Dispose()
        {
            if (node != null) Object.Destroy(node);
            if (mesh != null) Object.Destroy(mesh);
            node = null; mesh = null;
        }
    }
}
#endif
