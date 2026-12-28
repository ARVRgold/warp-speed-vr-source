#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// What HEAT looks like on the player: a four-arc gauge around each wrist, streaks and a shock ring for WARP,
    /// and the comfort edge that STEADY players get in fast flight. The glove glow itself is drawn by
    /// R27HandGrabGlow from <see cref="SpeedHeat.Glow"/>. No text, no particles: five small meshes.
    /// </summary>
    public sealed class HeatFx : MonoBehaviour
    {
        const int Arcs = 4, Cells = 7, Rings = 3;
        const float WristBack = .105f, WristRadius = .044f, BandWidth = .0085f, ArcDegrees = 82f; const int LampQuads = 5;
        const float StreakLength = 72f;
        static readonly int PhaseId = Shader.PropertyToID("_Phase"), StrengthId = Shader.PropertyToID("_Strength"), StretchId = Shader.PropertyToID("_Stretch"), ColorId = Shader.PropertyToID("_Color");

        R23VRRig rig;
        readonly Transform[] wrists = new Transform[2];
        readonly MeshRenderer[] wristRenderers = new MeshRenderer[2];
        Mesh gauge; Color[] gaugeColors;
        Transform streaks; MeshRenderer streakRenderer; Material streakMaterial;
        float phase, streakStrength, edge;
        readonly Transform[] rings = new Transform[Rings]; readonly MeshRenderer[] ringRenderers = new MeshRenderer[Rings];
        readonly float[] ringAge = new float[Rings]; readonly Color[] ringColour = new Color[Rings]; readonly float[] ringSize = new float[Rings];
        int nextRing; MaterialPropertyBlock block;
        Transform vignette; MeshRenderer vignetteRenderer;
        Vector3 streakForward = Vector3.forward;

        /// <summary>Set by tunnels and tubes (race tracks, ventilation shafts): STEADY narrows the view there too.</summary>
        public static bool InTube;

        public void Initialize(R23VRRig rig)
        {
            this.rig = rig;
            if (gauge != null) return;
            block = new MaterialPropertyBlock();
            BuildGauge(); BuildStreaks(); BuildRings(); BuildVignette();
            Hide();
        }

        void OnDisable() { Hide(); }
        void OnDestroy()
        {
            if (body != null) body.ForearmPosed -= Wear;
            if (gauge != null) Destroy(gauge);
            if (streakMaterial != null) Destroy(streakMaterial);
            for (int i = 0; i < 2; i++) if (wrists[i] != null) Destroy(wrists[i].gameObject);
            for (int i = 0; i < Rings; i++) if (rings[i] != null) Destroy(rings[i].gameObject);
            if (streaks != null) Destroy(streaks.gameObject);
            if (vignette != null) Destroy(vignette.gameObject);
        }

        void Hide()
        {
            for (int i = 0; i < 2; i++) if (wristRenderers[i] != null) wristRenderers[i].enabled = false;
            if (streakRenderer != null) streakRenderer.enabled = false;
            if (vignetteRenderer != null) vignetteRenderer.enabled = false;
            for (int i = 0; i < Rings; i++) if (ringRenderers[i] != null) ringRenderers[i].enabled = false;
            streakStrength = edge = 0f;
        }

        // ------------------------------------------------------------------ meshes

        void BuildGauge()
        {
            // A strap with four rows of seven lamps on it, one row for each quarter of the meter; the last lamp of a row is wider.
            const int Links = 40; int lamps = Arcs * Cells, quads = lamps * LampQuads + Links * 3;
            var v = new Vector3[quads * 4]; var t = new int[quads * 6]; gaugeColors = new Color[quads * 4]; var uv = new Vector2[quads * 4]; int n = 0;
            void Face(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color ink)
            {
                int i = n * 4, k = n * 6; v[i] = a; v[i + 1] = b; v[i + 2] = c; v[i + 3] = d; gaugeColors[i] = gaugeColors[i + 1] = gaugeColors[i + 2] = gaugeColors[i + 3] = ink;
                t[k] = i; t[k + 1] = i + 1; t[k + 2] = i + 2; t[k + 3] = i; t[k + 4] = i + 2; t[k + 5] = i + 3; n++;
            }
            Vector3 On(float turn, float r, float z) => new Vector3(Mathf.Cos(turn * Mathf.Deg2Rad) * r, Mathf.Sin(turn * Mathf.Deg2Rad) * r, z);
            for (int a = 0; a < Arcs; a++)
                for (int c = 0; c < Cells; c++)
                {
                    float start = 90f - a * 90f - (90f - ArcDegrees) * .5f, size = ArcDegrees / Cells, low = WristRadius, high = WristRadius + .0032f, w = BandWidth * (c == Cells - 1 ? .72f : .46f), top = w * .72f;
                    float d0 = start - (c + .06f) * size, d1 = start - (c + .84f) * size, e0 = start - (c + .20f) * size, e1 = start - (c + .70f) * size;
                    Face(On(e0, high, -top), On(e1, high, -top), On(e1, high, top), On(e0, high, top), Color.white);
                    Face(On(d0, low, -w), On(d1, low, -w), On(e1, high, -top), On(e0, high, -top), Color.white); Face(On(e0, high, top), On(e1, high, top), On(d1, low, w), On(d0, low, w), Color.white);
                    Face(On(d0, low, w), On(d0, low, -w), On(e0, high, -top), On(e0, high, top), Color.white); Face(On(d1, low, -w), On(d1, low, w), On(e1, high, top), On(e1, high, -top), Color.white);
                }
            Color strap = new Color(.12f, .08f, .15f), edge = new Color(.34f, .26f, .40f);
            for (int k = 0; k < Links; k++)
            {
                float d0 = -k * 360f / Links, d1 = -(k + 1) * 360f / Links, r = WristRadius - .0002f, inner = WristRadius - .006f, w = BandWidth;
                Face(On(d0, r, -w * .86f), On(d1, r, -w * .86f), On(d1, r, w * .86f), On(d0, r, w * .86f), strap);
                Face(On(d0, inner, -w), On(d1, inner, -w), On(d1, r, -w * .86f), On(d0, r, -w * .86f), edge); Face(On(d0, r, w * .86f), On(d1, r, w * .86f), On(d1, inner, w), On(d0, inner, w), edge);
            }
            gauge = new Mesh { name = "HEAT cuff" }; gauge.MarkDynamic();
            gauge.vertices = v; gauge.colors = gaugeColors; gauge.uv = uv; gauge.triangles = t; gauge.RecalculateBounds();
            for (int h = 0; h < 2; h++)
            {
                var go = new GameObject(h == 0 ? "HEAT cuff left" : "HEAT cuff right"); wrists[h] = go.transform;
                wrists[h].SetParent(transform, false);
                wristRenderers[h] = SpeedGlowMaterials.Attach(go, gauge, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque));
            }
        }

        void BuildStreaks()
        {
            const int Count = 96;
            var v = new Vector3[Count * 4]; var c = new Color[Count * 4]; var uv = new Vector2[Count * 4]; var t = new int[Count * 6];
            var rng = new System.Random(3030);
            for (int n = 0; n < Count; n++)
            {
                float a = (float)rng.NextDouble() * Mathf.PI * 2f, r = Mathf.Lerp(2.6f, 7.5f, Mathf.Sqrt((float)rng.NextDouble()));
                float half = Mathf.Lerp(.012f, .045f, (float)rng.NextDouble()) * (r / 4f), z = (float)rng.NextDouble();
                var radial = new Vector3(Mathf.Cos(a), Mathf.Sin(a)); var side = new Vector3(-radial.y, radial.x);
                double pick = rng.NextDouble();
                Color col = pick < .55 ? new Color(1f, .74f, .28f) : pick < .8 ? new Color(1f, .22f, .34f) : new Color(.9f, .95f, 1f);
                int i = n * 4;
                for (int k = 0; k < 4; k++)
                {
                    bool right = k == 1 || k == 2, far = k >= 2;
                    v[i + k] = radial * r + side * (right ? half : -half) + Vector3.forward * z;
                    uv[i + k] = new Vector2(far ? 1f : 0f, right ? 1f : 0f); c[i + k] = col;
                }
                int q = n * 6; t[q] = i; t[q + 1] = i + 1; t[q + 2] = i + 2; t[q + 3] = i; t[q + 4] = i + 2; t[q + 5] = i + 3;
            }
            var mesh = new Mesh { name = "WARP streaks" };
            mesh.vertices = v; mesh.colors = c; mesh.uv = uv; mesh.triangles = t; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 200f);
            var shader = Resources.Load<Shader>("SpeedWarpStreaks");
            if (shader == null || !shader.isSupported) { Debug.LogWarning("[SPEED] WARP streak shader missing"); return; }
            streakMaterial = new Material(shader) { name = "WARP streaks" };
            var go = new GameObject("WARP streaks"); streaks = go.transform; streaks.SetParent(transform, false);
            streakRenderer = SpeedGlowMaterials.Attach(go, mesh, streakMaterial);
        }

        void BuildRings()
        {
            var b = new SpeedMeshBuilder { Shade = false };
            const int N = 40;
            for (int i = 0; i < N; i++)
            {
                float a0 = i * Mathf.PI * 2f / N, a1 = (i + 1) * Mathf.PI * 2f / N;
                Vector3 d0 = new Vector3(Mathf.Cos(a0), Mathf.Sin(a0)), d1 = new Vector3(Mathf.Cos(a1), Mathf.Sin(a1));
                Color clear = new Color(1f, 1f, 1f, 0f), full = Color.white;
                b.QuadColors(d0 * .72f, d1 * .72f, d1 * .97f, d0 * .97f, clear, clear, full, full);
                b.QuadColors(d0 * .97f, d1 * .97f, d1, d0, full, full, clear, clear);
            }
            var mesh = b.Build("shock ring");
            for (int i = 0; i < Rings; i++)
            {
                var go = new GameObject("shock ring " + i); rings[i] = go.transform; rings[i].SetParent(transform, false); ringAge[i] = 9f;
                ringRenderers[i] = SpeedGlowMaterials.Attach(go, mesh, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive));
            }
        }

        void BuildVignette()
        {
            var b = new SpeedMeshBuilder { Shade = false };
            const int N = 48; float[] r = { .50f, .72f, 1f, 9f }; float[] alpha = { 0f, .55f, .97f, .97f };
            for (int i = 0; i < N; i++)
            {
                float a0 = i * Mathf.PI * 2f / N, a1 = (i + 1) * Mathf.PI * 2f / N;
                Vector3 d0 = new Vector3(Mathf.Cos(a0), Mathf.Sin(a0)), d1 = new Vector3(Mathf.Cos(a1), Mathf.Sin(a1));
                for (int k = 0; k < 3; k++)
                {
                    Color c0 = new Color(.01f, .008f, .015f, alpha[k]), c1 = new Color(.01f, .008f, .015f, alpha[k + 1]);
                    b.QuadColors(d0 * r[k], d1 * r[k], d1 * r[k + 1], d0 * r[k + 1], c0, c0, c1, c1);
                }
            }
            var go = new GameObject("STEADY comfort edge"); vignette = go.transform; vignette.SetParent(transform, false);
            vignetteRenderer = SpeedGlowMaterials.Attach(go, b.Build("comfort edge"), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.HudTransparent));
        }

        // ------------------------------------------------------------------ events

        public void Shock(Vector3 at, Vector3 normal, Color colour, float size)
        {
            int i = nextRing; nextRing = (nextRing + 1) % Rings;
            if (rings[i] == null) return;
            rings[i].SetPositionAndRotation(at, Quaternion.LookRotation(normal.sqrMagnitude > .01f ? normal : Vector3.up));
            ringAge[i] = 0f; ringColour[i] = colour; ringSize[i] = size;
        }

        public void WarpBurst(Vector3 at, Vector3 direction)
        {
            Shock(at, direction, new Color(1f, .8f, .35f, 1f), 9f);
            Shock(at + direction * 3f, direction, new Color(1f, .25f, .35f, 1f), 6f);
        }

        // ------------------------------------------------------------------ frame

        /// <param name="live">Alive and flying in a round with HEAT on.</param>
        /// <param name="round">A round is running at all (the comfort edge works without HEAT).</param>
        public void Step(float dt, bool live, bool round)
        {
            if (rig == null || rig.Head == null || gauge == null) return;
            Transform head = rig.Head.transform;
            Vector3 v = rig.MotionVelocity; float speed = v.magnitude; if (!float.IsFinite(speed)) { speed = 0f; v = Vector3.zero; }
            StepGauge(live);
            bool warp = live && SpeedHeat.Warping;

            if (streakRenderer != null)
            {
                streakStrength = Mathf.MoveTowards(streakStrength, warp ? 1f : 0f, dt * (warp ? 7f : 2.2f));
                streakRenderer.enabled = streakStrength > .01f && round;
                if (streakRenderer.enabled)
                {
                    phase = Mathf.Repeat(phase + speed * 1.25f * dt / StreakLength, 1f);
                    if (speed > 4f) streakForward = Vector3.Slerp(streakForward, v / speed, 1f - Mathf.Exp(-dt * 9f));
                    streaks.SetPositionAndRotation(head.position, Quaternion.LookRotation(streakForward));
                    streakMaterial.SetFloat(PhaseId, phase); streakMaterial.SetFloat(StrengthId, streakStrength);
                    streakMaterial.SetFloat(StretchId, Mathf.Clamp(speed * .10f, 2f, 9f));
                }
            }

            for (int i = 0; i < Rings; i++)
            {
                bool on = round && ringAge[i] < .55f;
                ringRenderers[i].enabled = on;
                if (!on) continue;
                ringAge[i] += dt; float k = Mathf.Clamp01(ringAge[i] / .55f), grow = 1f - (1f - k) * (1f - k) * (1f - k);
                rings[i].localScale = Vector3.one * Mathf.Lerp(.6f, ringSize[i], grow);
                Color c = ringColour[i]; c.a *= (1f - k) * (1f - k); block.SetColor(ColorId, c); ringRenderers[i].SetPropertyBlock(block);
            }

            float want = 0f;
            if (round && SpeedComfort.Steady)
            {
                want = Mathf.SmoothStep(0f, .8f, (speed - 45f) / 25f);
                if (warp) want = Mathf.Max(want, .9f);
                if (InTube && speed > 14f) want = Mathf.Max(want, .7f);
            }
            edge = Mathf.MoveTowards(edge, want, dt * 2.4f);
            vignetteRenderer.enabled = edge > .01f;
            if (edge > .01f)
            {
                // Two meters out, so both eyes agree on where the edge is.
                vignette.SetPositionAndRotation(head.position + head.forward * 2f, head.rotation);
                vignette.localScale = Vector3.one * Mathf.Lerp(6.4f, 2.7f, edge);
            }
        }

        // The body places the forearms after everything else has moved; the cuff goes on right then, just above the glove.
        readonly int[] wornFrame = { -9, -9 }; Appearance.R23PlayerAppearance body;
        void Dress() { if (body != null) return; var loop = rig.GetComponentInParent<R23PlayableLoop>(); if (loop == null || loop.Appearance == null) return; body = loop.Appearance; body.ForearmPosed += Wear; }
        void Wear(int hand, Vector3 wrist, Vector3 elbow, Vector3 right)
        {
            if (hand < 0 || hand > 1 || wrists[hand] == null) return; Vector3 along = wrist - elbow; if (along.sqrMagnitude < 1e-5f) return; along.Normalize(); Vector3 up = Vector3.Cross(along, right); if (up.sqrMagnitude < 1e-4f) up = Vector3.up;
            wornFrame[hand] = Time.frameCount; wrists[hand].SetPositionAndRotation(wrist - along * .036f, Quaternion.LookRotation(along, up)); wrists[hand].localScale = new Vector3(WornScale, WornScale, 1f);
        }
        const float WornScale = 1.16f;

        void StepGauge(bool live)
        {
            Dress();
            bool any = false;
            for (int h = 0; h < 2; h++)
            {
                Transform hand = h == 0 ? rig.Left : rig.Right;
                bool show = live && hand != null && hand.gameObject.activeInHierarchy && (h == 0 ? rig.LeftInput.Tracked : rig.RightInput.Tracked) && !rig.PilotSeated;
                wristRenderers[h].enabled = show;
                if (!show) continue;
                any = true;
                if (Time.frameCount - wornFrame[h] < 3) continue; // on the forearm, see Wear
                Quaternion point = hand.rotation * HandsWeapons.R23TrackedGripPose.LocalRotation;
                wrists[h].SetPositionAndRotation(hand.position - point * Vector3.forward * WristBack, point); wrists[h].localScale = Vector3.one;
            }
            if (!any) return;
            var meter = SpeedHeat.Meter; bool warp = meter.Warping;
            float fill = Mathf.Clamp01(meter.Shown01) * Arcs * Cells, time = Time.unscaledTime;
            bool ready = meter.Ready;
            for (int q = 0; q < Arcs * Cells; q++)
            {
                float lit = Mathf.Clamp01(fill - q); int arc = q / Cells;
                Color hot = warp ? Color.Lerp(new Color(1f, .8f, .35f), Color.white, .5f + .5f * Mathf.Sin(time * 24f + q))
                    : arc == 0 ? new Color(1f, .66f, .12f) : arc == 1 ? new Color(1f, .42f, .10f) : arc == 2 ? new Color(1f, .16f, .16f) : new Color(1f, .74f, .62f);
                if (ready) hot = Color.Lerp(hot, Color.white, .5f + .5f * Mathf.Sin(time * 9f - q * .35f));
                Color rest = arc == 0 ? new Color(.36f, .25f, .14f) : arc == 1 ? new Color(.36f, .19f, .13f) : arc == 2 ? new Color(.36f, .13f, .16f) : new Color(.36f, .27f, .28f), c = Color.Lerp(rest, hot, lit), rim = c * .62f; c.a = rim.a = 1f;
                for (int i = q * LampQuads * 4, k = 0; k < LampQuads * 4; k++) gaugeColors[i + k] = k < 4 ? c : rim;
            }
            gauge.colors = gaugeColors;
        }
    }
}
#endif
