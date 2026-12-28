#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    /// <summary>
    /// What the riffs look like: jagged arcs, torn-paper starbursts like the ones on a gig poster, rings that run along the
    /// ground, and a sniper's thin red line. One mesh, one draw call, rebuilt only while something is burning.
    /// </summary>
    public sealed class SpeedNightFx : MonoBehaviour
    {
        struct Arc { public Vector3 A, B; public Color Colour; public float Age, Life, Width; public int Seed; }
        struct Burst { public Vector3 At, Normal; public Color Colour; public float Age, Life, Size; public int Seed; public bool Flat; }
        struct Line { public Vector3 A, B; public Color Colour; public float Width; }

        const int MaxArcs = 40, MaxBursts = 26;
        readonly List<Arc> arcs = new List<Arc>(MaxArcs); readonly List<Burst> bursts = new List<Burst>(MaxBursts); readonly List<Line> lines = new List<Line>(12);
        readonly List<Vector3> v = new List<Vector3>(3000); readonly List<Color> c = new List<Color>(3000); readonly List<int> t = new List<int>(6000);
        Mesh mesh; MeshRenderer view; Transform eye; int seed;

        public static SpeedNightFx Active { get; private set; }
        /// <summary>The one that draws, made on the spot when nobody has one yet.</summary>
        public static SpeedNightFx Need(Transform head, Transform parent)
        {
            if (Active != null) return Active;
            var fx = new GameObject("WARP fx").AddComponent<SpeedNightFx>(); fx.transform.SetParent(parent, false); fx.Initialize(head); return fx;
        }

        public void Initialize(Transform head)
        {
            eye = head; Active = this;
            if (mesh != null) return;
            mesh = new Mesh { name = "Night riffs", indexFormat = UnityEngine.Rendering.IndexFormat.UInt16 }; mesh.MarkDynamic();
            view = SpeedGlowMaterials.Attach(gameObject, mesh, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive)); view.enabled = false;
        }
        void OnDestroy() { if (Active == this) Active = null; if (mesh != null) Destroy(mesh); }

        /// <summary>Lightning from one point to another.</summary>
        public void Zap(Vector3 a, Vector3 b, Color colour, float life = .24f, float width = .05f)
        {
            if (SpeedRoomStage.Rolling) SpeedRoomStage.Zap(a, b, colour, life, width); if (arcs.Count >= MaxArcs) arcs.RemoveAt(0);
            arcs.Add(new Arc { A = a, B = b, Colour = colour, Life = life, Width = width, Seed = ++seed });
        }
        /// <summary>A spiky star facing you.</summary>
        public void Star(Vector3 at, float size, Color colour, float life = .34f)
        {
            if (SpeedRoomStage.Rolling) SpeedRoomStage.Star(at, size, colour, life); if (bursts.Count >= MaxBursts) bursts.RemoveAt(0);
            bursts.Add(new Burst { At = at, Colour = colour, Life = life, Size = size, Seed = ++seed });
        }
        /// <summary>A ring that runs outward along a surface.</summary>
        public void Ring(Vector3 at, Vector3 normal, float radius, Color colour, float life = .42f)
        {
            if (SpeedRoomStage.Rolling) SpeedRoomStage.Ring(at, normal, radius, colour, life); if (bursts.Count >= MaxBursts) bursts.RemoveAt(0);
            bursts.Add(new Burst { At = at, Normal = normal.sqrMagnitude > .01f ? normal.normalized : Vector3.up, Colour = colour, Life = life, Size = radius, Seed = ++seed, Flat = true });
        }
        /// <summary>A line for this frame only.</summary>
        public void Beam(Vector3 a, Vector3 b, Color colour, float width) { if (SpeedRoomStage.Rolling) SpeedRoomStage.Beam(a, b, colour, width); if (lines.Count < 12) lines.Add(new Line { A = a, B = b, Colour = colour, Width = width }); }
        /// <summary>A soft round light for this frame only.</summary>
        public void Glow(Vector3 at, float size, Color colour) { if (SpeedRoomStage.Rolling) SpeedRoomStage.Glow(at, size, colour); if (glows.Count < 40) glows.Add(new Burst { At = at, Size = size, Colour = colour }); }
        readonly List<Burst> glows = new List<Burst>(40);
        public void Clear() { glows.Clear(); arcs.Clear(); bursts.Clear(); lines.Clear(); }

        static float Rand(int s, int i) { unchecked { uint h = (uint)(s * 374761393 + i * 668265263); h = (h ^ h >> 13) * 1274126177; return ((h ^ h >> 16) & 0xffff) / 65535f; } }

        void LateUpdate()
        {
            Draw(Mathf.Min(.05f, Time.deltaTime));
        }

        internal void Draw(float dt)
        {
            if (mesh == null) return;
            for (int i = arcs.Count - 1; i >= 0; i--) { var a = arcs[i]; a.Age += dt; if (a.Age >= a.Life) arcs.RemoveAt(i); else arcs[i] = a; }
            for (int i = bursts.Count - 1; i >= 0; i--) { var b = bursts[i]; b.Age += dt; if (b.Age >= b.Life) bursts.RemoveAt(i); else bursts[i] = b; }
            bool any = arcs.Count + bursts.Count + lines.Count + glows.Count > 0;
            if (!any) { if (view.enabled) { view.enabled = false; mesh.Clear(); } return; }
            v.Clear(); c.Clear(); t.Clear(); Vector3 from = eye != null ? eye.position : Vector3.zero;
            foreach (var a in arcs) ArcMesh(a, from);
            foreach (var b in bursts) if (b.Flat) RingMesh(b, from); else StarMesh(b, from);
            foreach (var l in lines) Strip(l.A, l.B, l.Width, l.Width, l.Colour, l.Colour, from);
            lines.Clear();
            foreach (var g in glows)
            {
                Vector3 z = from - g.At; if (z.sqrMagnitude < .04f) continue; float ease = Ease(z.magnitude, g.Size); z.Normalize(); Vector3 x = Vector3.Cross(Vector3.up, z); x = x.sqrMagnitude > .01f ? x.normalized : Vector3.right; Vector3 y = Vector3.Cross(z, x);
                int n = v.Count; if (n > 60000) break; Color heart = g.Colour; heart.a *= ease; Color rim = heart; rim.a = 0f; Color mid = heart; mid.a *= .4f;
                v.Add(g.At); c.Add(heart);
                for (int k = 0; k < 24; k++) { float a = (k % 12) / 12f * 6.2832f; v.Add(g.At + (x * Mathf.Cos(a) + y * Mathf.Sin(a) * 1.35f) * g.Size * (k < 12 ? .42f : 1f)); c.Add(k < 12 ? mid : rim); }
                for (int k = 0; k < 12; k++) { int m = (k + 1) % 12; t.Add(n); t.Add(n + 1 + k); t.Add(n + 1 + m); t.Add(n + 1 + k); t.Add(n + 13 + k); t.Add(n + 13 + m); t.Add(n + 1 + k); t.Add(n + 13 + m); t.Add(n + 1 + m); }
            }
            glows.Clear();
            mesh.Clear(); mesh.SetVertices(v); mesh.SetColors(c); mesh.SetTriangles(t, 0, false); mesh.bounds = new Bounds(from, Vector3.one * 2000f);
            transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            view.enabled = true;
        }

        /// <summary>A light may surprise you but never blind you: one that would fill the view is only a shimmer.</summary>
        static float Ease(float distance, float size) { return Mathf.Clamp(distance / Mathf.Max(.05f, size * 1.1f), .16f, 1f); }

        void Strip(Vector3 a, Vector3 b, float wa, float wb, Color ca, Color cb, Vector3 from)
        {
            Vector3 along = b - a, side = Vector3.Cross(along, from - (a + b) * .5f); if (side.sqrMagnitude < 1e-8f) return; side.Normalize();
            int n = v.Count; if (n > 60000) return;
            Color ea = ca, eb = cb; ea.a = eb.a = 0f;
            // A bright spine that fades to both sides.
            v.Add(a - side * wa); v.Add(a); v.Add(a + side * wa); v.Add(b - side * wb); v.Add(b); v.Add(b + side * wb);
            c.Add(ea); c.Add(ca); c.Add(ea); c.Add(eb); c.Add(cb); c.Add(eb);
            t.Add(n); t.Add(n + 3); t.Add(n + 4); t.Add(n); t.Add(n + 4); t.Add(n + 1); t.Add(n + 1); t.Add(n + 4); t.Add(n + 5); t.Add(n + 1); t.Add(n + 5); t.Add(n + 2);
        }

        void ArcMesh(Arc a, Vector3 from)
        {
            float k = 1f - a.Age / a.Life, length = Vector3.Distance(a.A, a.B); int steps = Mathf.Clamp(Mathf.CeilToInt(length / 1.1f), 3, 14), jump = a.Seed + (int)(a.Age / .045f) * 17;
            Vector3 along = length > .01f ? (a.B - a.A) / length : Vector3.up, side = Vector3.Cross(along, Mathf.Abs(along.y) < .9f ? Vector3.up : Vector3.right).normalized, up = Vector3.Cross(side, along);
            Vector3 last = a.A; float amp = Mathf.Min(.75f, .16f * length);
            for (int i = 1; i <= steps; i++)
            {
                float f = i / (float)steps, swing = i == steps ? 0f : amp * Mathf.Sin(f * Mathf.PI);
                Vector3 p = Vector3.Lerp(a.A, a.B, f) + side * ((Rand(jump, i * 2) - .5f) * 2f * swing) + up * ((Rand(jump, i * 2 + 1) - .5f) * 2f * swing);
                Color glow = a.Colour; glow.a = .55f * k; Color core = Color.Lerp(a.Colour, Color.white, .7f); core.a = k;
                Strip(last, p, a.Width * 3.4f, a.Width * 3.4f, glow, glow, from); Strip(last, p, a.Width, a.Width, core, core, from);
                last = p;
            }
        }

        void StarMesh(Burst b, Vector3 from)
        {
            float k = b.Age / b.Life, grow = 1f - (1f - k) * (1f - k) * (1f - k), fade = (1f - k) * (1f - k);
            Vector3 toEye = from - b.At; if (toEye.sqrMagnitude < .01f) return; fade *= Ease(toEye.magnitude, b.Size); toEye.Normalize();
            Vector3 x = Vector3.Cross(Vector3.up, toEye); x = x.sqrMagnitude > .01f ? x.normalized : Vector3.right; Vector3 y = Vector3.Cross(toEye, x);
            const int spikes = 11; float turn = Rand(b.Seed, 90) * 6.283f;
            for (int layer = 0; layer < 2; layer++)
            {
                float size = b.Size * (layer == 0 ? 1f : .52f) * Mathf.Lerp(.35f, 1f, grow); int n = v.Count; if (n > 60000) return;
                Color mid = layer == 0 ? b.Colour : Color.Lerp(b.Colour, Color.white, .8f), rim = b.Colour; mid.a = (layer == 0 ? .55f : .95f) * fade; rim.a = (layer == 0 ? .20f : .55f) * fade;
                v.Add(b.At + toEye * .1f * layer); c.Add(mid);
                for (int i = 0; i < spikes * 2; i++)
                {
                    float a = turn + (i + (Rand(b.Seed, i + 40) - .5f) * .6f) / (spikes * 2) * 6.2832f, r = size * (i % 2 == 0 ? .62f + .38f * Rand(b.Seed, i) : .26f + .08f * Rand(b.Seed, i));
                    v.Add(b.At + toEye * .1f * layer + (x * Mathf.Cos(a) + y * Mathf.Sin(a)) * r); c.Add(rim);
                }
                for (int i = 0; i < spikes * 2; i++) { t.Add(n); t.Add(n + 1 + i); t.Add(n + 1 + (i + 1) % (spikes * 2)); }
            }
        }

        /// <summary>A wave that rolls over your head thins out right where you are, instead of filling the view.</summary>
        static float Past(Vector3 at, Vector3 from, float size) { return Mathf.Clamp((Vector3.Distance(at, from) - .3f) / Mathf.Clamp(size * .5f, .8f, 3f), .05f, 1f); }

        void RingMesh(Burst b, Vector3 from)
        {
            float k = b.Age / b.Life, r = b.Size * (1f - (1f - k) * (1f - k)), fade = 1f - k, w = Mathf.Lerp(.8f, .2f, k) * Mathf.Min(.7f, .14f * b.Size);
            Vector3 x = Vector3.Cross(b.Normal, Mathf.Abs(b.Normal.y) < .9f ? Vector3.up : Vector3.right).normalized, y = Vector3.Cross(b.Normal, x);
            const int cells = 30; int n = v.Count; if (n > 60000) return;
            Color inner = b.Colour, rim = Color.Lerp(b.Colour, Color.white, .6f); inner.a = 0f; rim.a = .5f * fade;
            for (int i = 0; i < cells; i++)
            {
                float a = i / (float)cells * 6.2832f; Vector3 d = x * Mathf.Cos(a) + y * Mathf.Sin(a);
                float tooth = i % 2 == 0 ? 1.07f : .95f;
                Vector3 crest = b.At + d * r + b.Normal * .1f; float thin = Past(crest, from, b.Size); Color edge = rim; edge.a *= thin;
                v.Add(b.At + d * Mathf.Max(0f, r - w)); c.Add(inner);
                v.Add(crest); c.Add(edge);
                v.Add(b.At + d * (r * tooth + w * .3f) + b.Normal * (.25f + .3f * w * fade)); Color o = b.Colour; o.a = .15f * fade * thin; c.Add(o);
            }
            for (int i = 0; i < cells; i++)
            {
                int p = n + i * 3, q = n + (i + 1) % cells * 3;
                t.Add(p); t.Add(q); t.Add(q + 1); t.Add(p); t.Add(q + 1); t.Add(p + 1);
                t.Add(p + 1); t.Add(q + 1); t.Add(q + 2); t.Add(p + 1); t.Add(q + 2); t.Add(p + 2);
            }
        }
    }
}
#endif
