#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Warp Speed playtest 1: "it should be more obvious when the bots die". A punk death flash where a bot or another
    /// player dies, readable at 30-60 m: a spinning crimson/volt starburst that pops and fades in about 0.6 s,
    /// a volt shock ring that sweeps outward over 0.9 s, and a crimson "soul" pillar that rises out of the body, holds,
    /// and fades by 1.35 s, so the kill spot reads across the map. Sizes grow with distance from the viewer (base size about 3
    /// degrees of view, the star about 9 degrees across at full pop; 0.6 m base inside ~11 m). Pooled (6 bursts), three shared meshes, one shared additive material,
    /// colour and fade through one MaterialPropertyBlock; no per-frame allocation.
    /// </summary>
    public sealed class SpeedDeathBurst : MonoBehaviour
    {
        const int Capacity = 6, StarPoints = 14, RingSegments = 40;
        const float Life = 1.35f, StarLife = .6f, RingLife = .9f;
        static readonly int ColorId = Shader.PropertyToID("_Color");
        static SpeedDeathBurst instance;

        struct Burst
        {
            internal Transform Root, Star, Ring, Pillar;
            internal MeshRenderer StarRenderer, RingRenderer, PillarRenderer;
            internal float Age, Size, Spin;
            internal bool Live;
        }

        readonly Burst[] bursts = new Burst[Capacity];
        Mesh starMesh, ringMesh, pillarMesh;
        MaterialPropertyBlock block;
        int cursor;

        /// <summary>Total bursts spawned since start (diagnostics / smoke tests).</summary>
        public static int Spawned { get; private set; }

        /// <summary>Flash at a death. <paramref name="push"/> (the corpse's fling) tilts the pillar slightly along the throw.</summary>
        public static void Spawn(Vector3 at, Vector3 push)
        {
            if (!float.IsFinite(at.x) || !float.IsFinite(at.y) || !float.IsFinite(at.z)) return;
            if (instance == null)
            {
                var go = new GameObject("Warp Speed death bursts");
                instance = go.AddComponent<SpeedDeathBurst>();
                instance.Build();
            }
            instance.Begin(at, push);
            Spawned++;
        }

        void Build()
        {
            block = new MaterialPropertyBlock();
            starMesh = StarMesh();
            ringMesh = RingMesh();
            pillarMesh = PillarMesh();
            var material = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false);
            for (int i = 0; i < Capacity; i++)
            {
                var root = new GameObject("Death burst " + i).transform;
                root.SetParent(transform, false);
                var b = new Burst { Root = root };
                b.Star = Part(root, "Starburst", starMesh, material, out b.StarRenderer);
                b.Ring = Part(root, "Shock ring", ringMesh, material, out b.RingRenderer);
                b.Pillar = Part(root, "Soul pillar", pillarMesh, material, out b.PillarRenderer);
                root.gameObject.SetActive(false);
                bursts[i] = b;
            }
        }

        static Transform Part(Transform root, string name, Mesh mesh, Material material, out MeshRenderer renderer)
        {
            var go = new GameObject(name);
            go.transform.SetParent(root, false);
            renderer = SpeedGlowMaterials.Attach(go, mesh, material);
            return go.transform;
        }

        void Begin(Vector3 at, Vector3 push)
        {
            // Reuse a finished slot first, else the oldest.
            int slot = -1;
            for (int i = 0; i < Capacity; i++) if (!bursts[i].Live) { slot = i; break; }
            if (slot < 0) { slot = cursor; cursor = (cursor + 1) % Capacity; }
            ref var b = ref bursts[slot];
            b.Live = true;
            b.Age = 0f;
            b.Spin = Random.Range(0f, 360f);
            var viewer = Viewer();
            float distance = viewer != null ? Vector3.Distance(viewer.position, at) : 20f;
            b.Size = Mathf.Clamp(distance * .055f, .6f, 3.4f);
            b.Root.position = at;
            Vector3 lean = Vector3.ProjectOnPlane(push, Vector3.up) * .012f;
            b.Pillar.localRotation = Quaternion.FromToRotation(Vector3.up, (Vector3.up + Vector3.ClampMagnitude(lean, .35f)).normalized);
            b.Root.gameObject.SetActive(true);
            Present(ref b, viewer);
        }

        static Transform Viewer()
        {
            var camera = R26PhysicsScratch.MainCamera;
            return camera != null ? camera.transform : null;
        }

        void LateUpdate() => Advance(Mathf.Min(Time.deltaTime, .1f));

        void Advance(float dt)
        {
            if (!(dt > 0f)) return;
            Transform viewer = null;
            bool looked = false;
            for (int i = 0; i < Capacity; i++)
            {
                ref var b = ref bursts[i];
                if (!b.Live) continue;
                b.Age += dt;
                if (b.Age >= Life)
                {
                    b.Live = false;
                    b.Root.gameObject.SetActive(false);
                    continue;
                }
                if (!looked) { viewer = Viewer(); looked = true; }
                Present(ref b, viewer);
            }
        }

        void Present(ref Burst b, Transform viewer)
        {
            float t = b.Age / Life;
            Vector3 toViewer = viewer != null ? viewer.position - b.Root.position : Vector3.back;
            if (toViewer.sqrMagnitude < .0001f) toViewer = Vector3.back;
            float distance = toViewer.magnitude;
            Vector3 toward = toViewer / distance;
            Quaternion face = Quaternion.LookRotation(-toward, Vector3.up);
            // The flash sits a little above the corpse and slightly toward the viewer so the body and the ground it
            // lies on do not swallow its lower half; the pull is small (at most a quarter of the way) and the scale is
            // corrected so the on-screen size does not change.
            float pull = Mathf.Min(b.Size * 1.2f, distance * .25f), keep = (distance - pull) / distance;
            Vector3 flash = b.Root.position + Vector3.up * (b.Size * .35f) + toward * pull;

            // Starburst: pops to full size in ~.15 s while spinning, gone by StarLife.
            float s = Mathf.Clamp01(b.Age / StarLife);
            float pop = 1f - (1f - Mathf.Clamp01(b.Age / .15f)) * (1f - Mathf.Clamp01(b.Age / .15f));
            b.Star.SetPositionAndRotation(flash, face * Quaternion.Euler(0f, 0f, b.Spin + b.Age * 220f));
            b.Star.localScale = Vector3.one * (keep * b.Size * (.35f + .85f * pop + .25f * s));
            Tint(b.StarRenderer, 1f - s * s * s, s < 1f);

            // Shock ring: sweeps out to ~3.5x size, fading as it goes.
            float ringT = Mathf.Clamp01(b.Age / RingLife);
            float sweep = 1f - (1f - ringT) * (1f - ringT);
            b.Ring.SetPositionAndRotation(flash, face);
            b.Ring.localScale = Vector3.one * (keep * b.Size * (.4f + 3.1f * sweep));
            Tint(b.RingRenderer, (1f - ringT) * .95f, ringT < 1f);

            // Soul pillar: rises out of the body, turned about its own axis to face the viewer, fades over the burst.
            Vector3 flat = Vector3.ProjectOnPlane(toViewer, b.Pillar.up);
            if (flat.sqrMagnitude > .0001f) b.Pillar.rotation = Quaternion.LookRotation(-flat.normalized, b.Pillar.up);
            float rise = 1f - (1f - Mathf.Clamp01(b.Age / .4f)) * (1f - Mathf.Clamp01(b.Age / .4f));
            b.Pillar.localScale = new Vector3(b.Size * .6f, b.Size * (1.5f + 5.5f * rise), 1f);
            // Holds full strength for the first ~45% of the burst, then fades: the kill spot stays marked ~0.6 s.
            Tint(b.PillarRenderer, .95f * Mathf.Clamp01((1f - t) / .55f), true);
        }

        void Tint(MeshRenderer renderer, float alpha, bool on)
        {
            renderer.enabled = on && alpha > .003f;
            if (!renderer.enabled) return;
            block.SetColor(ColorId, new Color(alpha, alpha, alpha, alpha));
            renderer.SetPropertyBlock(block);
        }

        // ------------------------------------------------------------------ meshes (built once)

        static Mesh StarMesh()
        {
            // Fan: white-hot centre, alternating crimson and volt spikes, short dark-pink notches between them.
            int count = StarPoints * 2;
            var vertices = new Vector3[count + 1];
            var colors = new Color[count + 1];
            var triangles = new int[count * 3];
            vertices[0] = Vector3.zero;
            colors[0] = new Color(1f, .95f, .95f, 1f);
            for (int i = 0; i < count; i++)
            {
                float angle = i * Mathf.PI * 2f / count;
                bool spike = (i & 1) == 0;
                float radius = spike ? ((i & 3) == 0 ? 1f : .72f) : .24f;
                vertices[i + 1] = new Vector3(Mathf.Cos(angle) * radius, Mathf.Sin(angle) * radius, 0f);
                colors[i + 1] = spike ? ((i & 3) == 0 ? SpeedPalette.WithAlpha(SpeedPalette.Crimson, .9f) : SpeedPalette.WithAlpha(SpeedPalette.Volt, .85f))
                    : new Color(1f, .35f, .6f, .95f);
                int t = i * 3;
                triangles[t] = 0;
                triangles[t + 1] = i + 1;
                triangles[t + 2] = (i + 1) % count + 1;
            }
            return Finish("Warp Speed death starburst", vertices, colors, triangles);
        }

        static Mesh RingMesh()
        {
            var vertices = new Vector3[RingSegments * 2];
            var colors = new Color[RingSegments * 2];
            var triangles = new int[RingSegments * 6];
            Color inner = SpeedPalette.WithAlpha(SpeedPalette.Volt, 0f), outer = SpeedPalette.WithAlpha(SpeedPalette.Volt, 1f);
            for (int i = 0; i < RingSegments; i++)
            {
                float angle = i * Mathf.PI * 2f / RingSegments;
                Vector3 d = new Vector3(Mathf.Cos(angle), Mathf.Sin(angle), 0f);
                vertices[i * 2] = d * .78f;
                vertices[i * 2 + 1] = d;
                colors[i * 2] = inner;
                colors[i * 2 + 1] = outer;
                int next = (i + 1) % RingSegments, t = i * 6;
                triangles[t] = i * 2; triangles[t + 1] = i * 2 + 1; triangles[t + 2] = next * 2 + 1;
                triangles[t + 3] = i * 2; triangles[t + 4] = next * 2 + 1; triangles[t + 5] = next * 2;
            }
            return Finish("Warp Speed death ring", vertices, colors, triangles);
        }

        static Mesh PillarMesh()
        {
            // Unit-height column (0..1 up), soft edges, hot at the body and fading out at the top.
            Color edge = new Color(1f, .12f, .3f, 0f), core = new Color(1f, .3f, .5f, .95f), top = new Color(1f, .12f, .4f, 0f);
            var vertices = new[]
            {
                new Vector3(-.5f, 0f, 0f), new Vector3(0f, 0f, 0f), new Vector3(.5f, 0f, 0f),
                new Vector3(-.5f, 1f, 0f), new Vector3(0f, 1f, 0f), new Vector3(.5f, 1f, 0f),
            };
            var colors = new[] { edge, core, edge, edge, top, edge };
            var triangles = new[] { 0, 3, 4, 0, 4, 1, 1, 4, 5, 1, 5, 2 };
            return Finish("Warp Speed soul pillar", vertices, colors, triangles);
        }

        static Mesh Finish(string name, Vector3[] vertices, Color[] colors, int[] triangles)
        {
            var mesh = new Mesh { name = name };
            mesh.vertices = vertices;
            mesh.colors = colors;
            mesh.uv = new Vector2[vertices.Length]; // SpeedBoostGlow reads uv as pulse phase/weight: zero = steady.
            mesh.triangles = triangles;
            mesh.RecalculateBounds();
            return mesh;
        }

        void OnDestroy()
        {
            if (instance == this) instance = null;
            if (starMesh != null) Destroy(starMesh);
            if (ringMesh != null) Destroy(ringMesh);
            if (pillarMesh != null) Destroy(pillarMesh);
        }
    }
}
#endif
