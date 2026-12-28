#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What stands along the cold open: the hoops, the glowing rail, and the speaker stack in the sea in front of the sun.</summary>
    sealed class ColdStage : MonoBehaviour
    {
        sealed class Ring { internal Transform Body; internal Renderer Skin; internal Vector3 At, Way; internal float S, Age = -1f; }
        readonly List<Ring> rings = new List<Ring>(); readonly List<Mesh> meshes = new List<Mesh>(); MaterialPropertyBlock paint; float radius, clock, hazeAt, open; Renderer rail, portal, beat; Mesh stack; Color[] ink, seen; Vector3 stackAt; Color haze; float thick;
        internal bool Open;

        internal static ColdStage Create(Transform parent, ColdRoute way, float radius)
        {
            var c = new GameObject("Cold open stage").AddComponent<ColdStage>(); c.transform.SetParent(parent, false); c.radius = radius; c.paint = new MaterialPropertyBlock(); c.haze = RenderSettings.fogColor; c.thick = RenderSettings.fog ? RenderSettings.fogDensity : .0017f; c.BuildRings(way); c.BuildRail(way); c.BuildStack(way.World(ColdRoute.Speaker)); return c;
        }
        void OnDestroy() { foreach (var m in meshes) if (m != null) Destroy(m); }
        Mesh Keep(Mesh m) { meshes.Add(m); return m; }
        Renderer Glow(string name, Mesh mesh, SpeedGlowMaterials.Mode mode = SpeedGlowMaterials.Mode.Additive) { var go = new GameObject(name); go.transform.SetParent(transform, false); return SpeedGlowMaterials.Attach(go, Keep(mesh), SpeedGlowMaterials.Get(mode)); }

        void BuildRings(ColdRoute way)
        {
            var b = new SpeedMeshBuilder { Shade = false }; b.Torus(Vector3.zero, Quaternion.identity, radius, .24f, 52, 6, Color.white); b.Torus(Vector3.zero, Quaternion.identity, radius * .9f, .07f, 52, 4, Color.white); var hoop = Keep(b.Build("Cold hoop"));
            for (int i = 0; i < ColdRoute.Stops.Length; i++)
            {
                if (!ColdRoute.Stops[i].Ring) continue; float s = way.Of(i); var go = new GameObject("Cold hoop " + rings.Count); go.transform.SetParent(transform, false); Vector3 at = way.At(s) + Vector3.up, dir = way.Way(s); go.transform.SetPositionAndRotation(at, Quaternion.LookRotation(dir)); rings.Add(new Ring { Body = go.transform, At = at, Way = dir, S = s, Skin = SpeedGlowMaterials.Attach(go, hoop, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive)) });
            }
        }
        void BuildRail(ColdRoute way)
        {
            var b = new SpeedMeshBuilder { Shade = false }; float from = way.Of(ColdRoute.RailFrom), to = way.Of(ColdRoute.RailTo); Color gold = new Color(1f, .72f, .16f, 1f), pink = new Color(1f, .18f, .58f, 1f);
            for (float s = from; s < to; s += 2f)
            {
                Vector3 a = way.At(s) + Vector3.down * .35f, c = way.At(Mathf.Min(to, s + 2f)) + Vector3.down * .35f, d0 = way.Way(s), d1 = way.Way(Mathf.Min(to, s + 2f)), r0 = Vector3.Cross(Vector3.up, d0).normalized, r1 = Vector3.Cross(Vector3.up, d1).normalized; float ends = Mathf.Clamp01((s - from) / 24f) * Mathf.Clamp01((to - s) / 24f); Color edge = gold; edge.a = ends; Color sheet = pink; sheet.a = .34f * ends;
                b.QuadColors(a - r0 * 1.3f, a + r0 * 1.3f, c + r1 * 1.3f, c - r1 * 1.3f, sheet, sheet, sheet, sheet); for (int k = -1; k <= 1; k++) { float w = k == 0 ? .07f : .11f, at = k * 1.3f; b.QuadColors(a + r0 * (at - w), a + r0 * (at + w), c + r1 * (at + w), c + r1 * (at - w), edge, edge, edge, edge); }
                if (((int)((s - from) / 2f)) % 5 == 0) { Color arrow = Color.white; arrow.a = .8f * ends; b.Chevron(a + Vector3.up * .03f, r0, d0, Vector3.Cross(d0, r0).normalized, 1.7f, 1.0f, .30f, 0f, arrow); }
            }
            rail = Glow("Rail", b.Build("Cold rail"));
        }

        // Two cabinets on top of each other, standing in the sea; the upper cone is the way out.
        void BuildStack(Vector3 at)
        {
            stackAt = at; var b = new SpeedMeshBuilder { Shade = true }; Color wood = new Color(.085f, .065f, .075f), trim = new Color(.42f, .36f, .33f), cone = new Color(.16f, .12f, .13f); Cabinet(b, Vector3.zero, 29f, 20f, 26f, wood, trim, cone, true); Cabinet(b, new Vector3(0f, -66f, -1.5f), 36f, 26f, 30f, wood, trim, cone, false);
            stack = Keep(b.Build("Cold stack")); stack.MarkDynamic(); ink = stack.colors; seen = new Color[ink.Length]; var go = new GameObject("Speaker stack"); go.transform.SetParent(transform, false); go.transform.SetPositionAndRotation(at, Quaternion.LookRotation(Vector3.right)); SpeedGlowMaterials.Attach(go, stack, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque));
            var p = new SpeedMeshBuilder { Shade = false }; Color core = new Color(1f, .96f, .88f, 1f), rim = new Color(1f, .30f, .55f, .55f); for (int i = 0; i < 48; i++) { float a0 = i * Mathf.PI / 24f, a1 = (i + 1) * Mathf.PI / 24f; Vector3 d0 = new Vector3(Mathf.Cos(a0), Mathf.Sin(a0)), d1 = new Vector3(Mathf.Cos(a1), Mathf.Sin(a1)); p.QuadColors(Vector3.zero, Vector3.zero, d1 * 5f, d0 * 5f, core, core, core, core); p.QuadColors(d0 * 5f, d1 * 5f, d1 * 9f, d0 * 9f, core, core, rim, rim); }
            var hole = new GameObject("Way out"); hole.transform.SetParent(go.transform, false); hole.transform.localPosition = new Vector3(0f, 0f, -9.6f); portal = SpeedGlowMaterials.Attach(hole, Keep(p.Build("Cold way out")), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive));
            var r = new SpeedMeshBuilder { Shade = false }; r.Torus(Vector3.zero, Quaternion.identity, 21.5f, .45f, 72, 5, Color.white); r.Torus(new Vector3(0f, -66f, -1.5f), Quaternion.identity, 27.6f, .45f, 72, 5, Color.white); var halo = new GameObject("Beat"); halo.transform.SetParent(go.transform, false); halo.transform.localPosition = new Vector3(0f, 0f, .6f); beat = SpeedGlowMaterials.Attach(halo, Keep(r.Build("Cold beat")), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive));
        }
        /// <summary>Front at z 0, looking along +z: a square baffle with a round hole, the cone going back, and the box behind.</summary>
        static void Cabinet(SpeedMeshBuilder b, Vector3 c, float half, float hole, float depth, Color wood, Color trim, Color cone, bool through)
        {
            const int N = 64; for (int i = 0; i < N; i++)
            {
                float a0 = i * Mathf.PI * 2f / N, a1 = (i + 1) * Mathf.PI * 2f / N; Vector3 d0 = new Vector3(Mathf.Cos(a0), Mathf.Sin(a0)), d1 = new Vector3(Mathf.Cos(a1), Mathf.Sin(a1)); Vector3 q0 = d0 * (half / Mathf.Max(Mathf.Abs(d0.x), Mathf.Abs(d0.y))), q1 = d1 * (half / Mathf.Max(Mathf.Abs(d1.x), Mathf.Abs(d1.y)));
                b.Quad(c + d0 * hole, c + d1 * hole, c + q1, c + q0, wood); float[] r = { hole + 1.1f, hole - .4f, hole - 2.2f, hole * .72f, hole * .40f }, z = { .2f, 1.1f, -.6f, -5.2f, -9.8f }; Color[] shade = { trim, trim * .8f, cone * 1.5f, cone * 1.15f, cone * .7f };
                for (int k = 0; k < 4; k++) { shade[k].a = shade[k + 1].a = 1f; b.QuadColors(c + d0 * r[k] + Vector3.forward * z[k], c + d1 * r[k] + Vector3.forward * z[k], c + d1 * r[k + 1] + Vector3.forward * z[k + 1], c + d0 * r[k + 1] + Vector3.forward * z[k + 1], shade[k], shade[k], shade[k + 1], shade[k + 1]); }
            }
            if (!through) b.Sphere(c + new Vector3(0f, 0f, -11.5f), hole * .42f, 7, 20, cone * 1.9f + Color.black * 1f); Vector3 m = c + new Vector3(0f, 0f, -depth * .5f);
            b.Box(m + Vector3.up * (half - .4f), new Vector3(half * 2f, .8f, depth), Quaternion.identity, trim); b.Box(m - Vector3.up * (half - .4f), new Vector3(half * 2f, .8f, depth), Quaternion.identity, trim); b.Box(m + Vector3.right * (half - .4f), new Vector3(.8f, half * 2f, depth), Quaternion.identity, wood); b.Box(m - Vector3.right * (half - .4f), new Vector3(.8f, half * 2f, depth), Quaternion.identity, wood);
            for (int x = -1; x <= 1; x += 2) for (int y = -1; y <= 1; y += 2) { b.Box(c + new Vector3(x * (half - 2.4f), y * (half - 2.4f), .3f), new Vector3(4.6f, 4.6f, 1.4f), Quaternion.identity, trim); b.Box(c + new Vector3(x * (hole * .78f + 1.6f), y * (hole * .78f + 1.6f), .4f), new Vector3(1.3f, 1.3f, 1f), Quaternion.Euler(0f, 0f, 45f), trim); }
        }

        /// <summary>Which hoop you went through between two frames (the hoop's number), or -1. One you flew past is gone, without a sound.</summary>
        internal int Pass(Vector3 was, Vector3 now, float s, ColdRoute way)
        {
            for (int i = 0; i < rings.Count; i++) { var r = rings[i]; if (r.Age >= 0f || s < r.S - 1f) continue; Vector3 off = now - r.At; off -= r.Way * Vector3.Dot(off, r.Way); r.Age = 0f; if (off.magnitude < radius * 1.3f) return i; } return -1;
        }

        internal void Step(float dt, Vector3 eye, float s, bool ready)
        {
            clock += dt; float pulse = Mathf.Exp(-Mathf.Repeat(clock * 2.13f, 1f) * 4.5f); int next = -1; for (int i = 0; i < rings.Count; i++) if (rings[i].Age < 0f) { next = i; break; }
            for (int i = 0; i < rings.Count; i++)
            {
                var r = rings[i]; if (r.Body == null) continue; if (r.Age >= 0f) r.Age += dt; float size = r.Age >= 0f ? 1f + r.Age * 2.4f : i == next ? 1f + .05f * pulse : .92f; r.Body.localScale = Vector3.one * size; r.Body.Rotate(0f, 0f, 24f * dt, Space.Self);
                Color c = r.Age >= 0f || i == next ? new Color(1f, .74f, .14f) : new Color(1f, .22f, .58f); if (i == next && r.Age < 0f) c = Color.Lerp(c, Color.white, .45f * pulse); c.a = r.Age >= 0f ? Mathf.Clamp01(1f - r.Age * 3f) : i == next ? 1f : i <= next + 2 ? .75f : .45f; paint.SetColor("_Color", c); r.Skin.SetPropertyBlock(paint); if (r.Age > .5f) { Destroy(r.Body.gameObject); r.Body = null; }
            }
            Color hot = Color.white * (1.0f + .5f * pulse); hot.a = .75f + .25f * pulse; paint.SetColor("_Color", hot); rail.SetPropertyBlock(paint); Color ring = Color.Lerp(new Color(1f, .22f, .58f), new Color(1f, .78f, .2f), ready ? 1f : 0f); ring.a = .25f + .75f * pulse; paint.SetColor("_Color", ring); beat.SetPropertyBlock(paint); beat.transform.localScale = Vector3.one * (1f + .02f * pulse);
            open = Mathf.MoveTowards(open, Open ? 1f : ready ? .55f : .12f, dt * (Open ? 1.6f : .7f)); portal.transform.localScale = Vector3.one * (.55f + open * 1.15f + .05f * pulse); Color light = Color.white; light.a = Mathf.Clamp01(.25f + open + .2f * pulse); paint.SetColor("_Color", light); portal.SetPropertyBlock(paint);
            // The glow shader knows no fog, so the air between you and the stack is painted in.
            if ((hazeAt -= dt) > 0f) return; hazeAt = .08f; float far = Vector3.Distance(eye, stackAt), air = 1f - Mathf.Exp(-thick * far); for (int i = 0; i < ink.Length; i++) { seen[i] = Color.Lerp(ink[i], haze, air); seen[i].a = 1f; } stack.colors = seen;
        }
    }

    /// <summary>Black or white over everything, kept through the change back to the menu.</summary>
    sealed class ColdCurtain : MonoBehaviour
    {
        Transform head; MeshRenderer sheet; Mesh mesh; MaterialPropertyBlock paint; Color ink; float alpha, from, to, over, age; bool fading, leaving;
        internal static ColdCurtain Create(Transform head)
        {
            var c = new GameObject("Cold open curtain").AddComponent<ColdCurtain>(); c.head = head; c.transform.SetParent(head, false); c.transform.localPosition = new Vector3(0f, 0f, .32f); var b = new SpeedMeshBuilder { Shade = false }; b.Quad(new Vector3(-2f, -2f, 0f), new Vector3(2f, -2f, 0f), new Vector3(2f, 2f, 0f), new Vector3(-2f, 2f, 0f), Color.white); c.mesh = b.Build("Curtain"); c.sheet = SpeedGlowMaterials.Attach(c.gameObject, c.mesh, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.HudTransparent)); c.sheet.sortingOrder = 90; c.paint = new MaterialPropertyBlock(); return c;
        }
        internal float Alpha { get { return alpha; } }
        internal void Set(Color color, float a) { fading = false; ink = color; alpha = a; Paint(); }
        internal void Fade(Color color, float a, float b, float seconds) { ink = color; from = a; to = b; over = Mathf.Max(.01f, seconds); age = 0f; fading = true; alpha = a; Paint(); }
        internal void Leave(float seconds = .4f) { leaving = true; Fade(ink, alpha, 0f, seconds); }
        void Paint() { Color c = ink; c.a = alpha; paint.SetColor("_Color", c); sheet.SetPropertyBlock(paint); sheet.enabled = alpha > .003f; }
        void LateUpdate() { if (!fading) return; age += Mathf.Min(.05f, Time.unscaledDeltaTime); float k = Mathf.Clamp01(age / over); alpha = Mathf.Lerp(from, to, k * k * (3f - 2f * k)); Paint(); if (k < 1f) return; fading = false; if (leaving) Destroy(gameObject); }
        void OnDestroy() { if (mesh != null) Destroy(mesh); }
    }

    /// <summary>Very few words, very big, in front of you.</summary>
    sealed class ColdWords : MonoBehaviour
    {
        const float Far = 3f; Transform head, paper; TextMeshPro big, small; Vector3 facing; float age, until; bool on;
        internal static ColdWords Create(Transform parent, Transform head) { var w = new GameObject("Cold open words").AddComponent<ColdWords>(); w.transform.SetParent(parent, false); w.head = head; w.facing = Vector3.left; return w; }
        internal void Say(string word, string under, Color ink, float seconds)
        {
            Off(); on = true; age = 0f; until = seconds; paper = new GameObject("Words").transform; paper.SetParent(transform, false); if (word != null) { big = ZineText.Create(paper, "Big", word, ZineFont.Marker, 6.4f, Far, ink, 3.6f, TextAlignmentOptions.Center, false, 0f, true); big.transform.localPosition = new Vector3(0f, .14f, 0f); }
            if (under != null) { small = ZineText.Create(paper, "Small", under, ZineFont.BarlowBold, 1.6f, Far, ZineTheme.PaperShown, 3.2f, TextAlignmentOptions.Center, false, 0f, true); small.ForceMeshUpdate(); Vector3 at = new Vector3(0f, word != null ? -.21f : -.62f, 0f); small.transform.localPosition = at + Vector3.back * .004f; small.renderer.sortingOrder = 12; var strip = TornMesh.Attach(paper, "Tape", TornMesh.Get(new Vector2(small.preferredWidth + .16f, .175f), 77, ZineEdge.Tape, ZineTheme.Toner), ZineMaterials.HudTape, 0f, 11); strip.transform.localPosition = at; strip.transform.localRotation = Quaternion.Euler(0f, 0f, -.8f); } facing = head.forward; Follow(1f);
        }
        internal void Off() { on = false; if (paper != null) Destroy(paper.gameObject); paper = null; big = small = null; }
        internal void Step(float dt)
        {
            if (!on || paper == null) return; age += dt; if (age > until) { Off(); return; } Follow(1f - Mathf.Exp(-3.5f * dt)); float k = Mathf.Clamp01(age / .14f); if (big != null) big.transform.localScale = Vector3.one * (Mathf.Lerp(1.7f, 1f, k * k) * (1f + .03f * Mathf.Exp(-Mathf.Repeat(age * 2.13f, 1f) * 4f)));
        }
        void Follow(float ease) { Vector3 f = head.forward; f.y = Mathf.Clamp(f.y, -.5f, .4f); f.Normalize(); facing = Vector3.Slerp(facing, f, ease).normalized; paper.SetPositionAndRotation(head.position + facing * Far, Quaternion.LookRotation(facing)); }
    }
}
#endif
