#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Unintrusive, fighter-jet-inspired diegetic VR flight indicators that fade in ONLY while airborne/gliding:
    /// 1. Velocity Vector / Flight Path Marker (-(o)-) projected along your actual 3D momentum vector so you
    ///    instantly see where you're going vs where you're looking (angle-of-attack), tilted by wing bank.
    /// 2. Ultra-thin peripheral Energy Arc (left) and Climb/Dive Vertical Speed chevron (right), tucked at ±21°
    ///    outside gun sights.
    /// 3. Diegetic translucent wingtip vortex streamers trailing off both hands/controllers while gliding.
    /// </summary>
    public sealed class SpeedFlightIndicators : MonoBehaviour
    {
        public bool Visible = true;

        const int HudLayer = 5;
        const int VortexPoints = 14;
        const float MarkerDistance = 1.25f;

        R23VRRig rig;
        Transform hudRoot, fpmNode, energyFill, vsiNeedle, bracketsRoot;
        MeshRenderer fpmRenderer, energyFillRenderer, energyBackRenderer, vsiRenderer, vsiTickRenderer;
        MaterialPropertyBlock block;

        // Diegetic world-space wingtip vortex ribbons off left & right hands
        Transform vortexRoot;
        Mesh leftVortexMesh, rightVortexMesh;
        MeshRenderer leftVortexRenderer, rightVortexRenderer;
        readonly Vector3[] leftTrail = new Vector3[VortexPoints];
        readonly Vector3[] rightTrail = new Vector3[VortexPoints];
        readonly Vector3[] vVerts = new Vector3[VortexPoints * 2];
        readonly Color[] vColors = new Color[VortexPoints * 2];
        int vortexCount;
        float vortexSampleTimer;
        float fade;

        public void Initialize(R23VRRig vrRig)
        {
            rig = vrRig;
        }

        void OnDestroy()
        {
            if (hudRoot != null) Destroy(hudRoot.gameObject);
            if (vortexRoot != null) Destroy(vortexRoot.gameObject);
            if (leftVortexMesh != null) Destroy(leftVortexMesh);
            if (rightVortexMesh != null) Destroy(rightVortexMesh);
        }

        void LateUpdate()
        {
            if (rig == null || rig.Head == null)
            {
                if (hudRoot != null) hudRoot.gameObject.SetActive(false);
                if (vortexRoot != null) vortexRoot.gameObject.SetActive(false);
                return;
            }
            if (hudRoot == null) Build();

            float dt = Mathf.Clamp(Time.deltaTime, 0f, .1f);
            bool active = Visible && isActiveAndEnabled && !rig.GameplayBlocked;
            bool airborne = active && !rig.Supported && (SpeedModifierBus.IsGliding || SpeedModifierBus.AirSpeedMps > 6.5f);
            float targetFade = airborne ? (SpeedModifierBus.IsGliding ? 1f : .55f) : 0f;
            fade = Mathf.MoveTowards(fade, targetFade, dt * (targetFade > fade ? 5.5f : 3.5f));

            bool showHud = fade > .01f;
            if (hudRoot.gameObject.activeSelf != showHud) hudRoot.gameObject.SetActive(showHud);
            if (showHud) UpdateFlightHud();

            bool showVortex = active && SpeedModifierBus.IsGliding && SpeedModifierBus.AirSpeedMps > 7f;
            UpdateVortices(dt, showVortex);
        }

        void Build()
        {
            block = new MaterialPropertyBlock();
            var hudMat = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.HudTransparent, false);

            hudRoot = new GameObject("SPEED Flight HUD").transform;
            hudRoot.gameObject.layer = HudLayer;
            hudRoot.SetParent(rig.Head.transform, false);
            hudRoot.localPosition = Vector3.zero;
            hudRoot.localRotation = Quaternion.identity;

            // 1. Fighter-jet Flight Path Marker (-(o)-) with subtle bank wings
            fpmNode = new GameObject("FlightPathMarker").transform;
            fpmNode.gameObject.layer = HudLayer;
            fpmNode.SetParent(hudRoot, false);
            fpmRenderer = SpeedGlowMaterials.Attach(fpmNode.gameObject, BuildFpmMesh(), hudMat, HudLayer);

            // 2. Peripheral Energy Arc (left) & Climb/Dive VSI needle (right) at ±21° periphery
            bracketsRoot = new GameObject("FlightBrackets").transform;
            bracketsRoot.gameObject.layer = HudLayer;
            bracketsRoot.SetParent(hudRoot, false);
            bracketsRoot.localPosition = new Vector3(0f, -.02f, 1.15f);
            bracketsRoot.localRotation = Quaternion.identity;

            // Left Energy backing track (thin vertical curve at x = -0.43m)
            var trackMesh = BuildBarMesh(.0065f, .24f);
            var eBack = Child(bracketsRoot, "EnergyBack", new Vector3(-.43f, 0f, .002f));
            energyBackRenderer = SpeedGlowMaterials.Attach(eBack.gameObject, trackMesh, hudMat, HudLayer);

            var fillUnit = BuildUnitBarMesh(.008f, .24f);
            energyFill = Child(bracketsRoot, "EnergyFill", new Vector3(-.43f, -.12f, 0f));
            energyFillRenderer = SpeedGlowMaterials.Attach(energyFill.gameObject, fillUnit, hudMat, HudLayer);

            // Right VSI zero-horizon tick & sliding climb/dive chevron (at x = +0.43m)
            var tickGo = Child(bracketsRoot, "VsiTick", new Vector3(.43f, 0f, .002f));
            vsiTickRenderer = SpeedGlowMaterials.Attach(tickGo.gameObject, BuildTickMesh(), hudMat, HudLayer);

            vsiNeedle = Child(bracketsRoot, "VsiChevron", new Vector3(.43f, 0f, 0f));
            vsiRenderer = SpeedGlowMaterials.Attach(vsiNeedle.gameObject, BuildVsiChevronMesh(), hudMat, HudLayer);

            // 3. World-space translucent wingtip vortex streamers
            vortexRoot = new GameObject("SPEED Wingtip Vortices").transform;
            var vortexMat = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Transparent, false);
            leftVortexMesh = InitRibbonMesh("LeftWingtipVortex");
            rightVortexMesh = InitRibbonMesh("RightWingtipVortex");
            var lGo = new GameObject("LeftVortex"); lGo.transform.SetParent(vortexRoot, false);
            var rGo = new GameObject("RightVortex"); rGo.transform.SetParent(vortexRoot, false);
            leftVortexRenderer = SpeedGlowMaterials.Attach(lGo, leftVortexMesh, vortexMat);
            rightVortexRenderer = SpeedGlowMaterials.Attach(rGo, rightVortexMesh, vortexMat);
            vortexRoot.gameObject.SetActive(false);
        }

        void UpdateFlightHud()
        {
            float speed = SpeedModifierBus.AirSpeedMps;
            float vy = SpeedModifierBus.FlightVerticalSpeedMps;
            float bank = SpeedModifierBus.FlightBankDeg;

            // Energy-state color: amber/violet stall warning (<11 m/s) -> volt cruise (12-32 m/s) -> hot crimson zoom (>34 m/s)
            Color stateColor;
            if (speed < 11.2f)
            {
                float pulse = .65f + .35f * Mathf.Sin(Time.time * 11f);
                stateColor = Color.Lerp(SpeedPalette.Violet, SpeedPalette.Gold, pulse);
            }
            else if (speed < 33f)
            {
                float t = Mathf.Clamp01((speed - 11.2f) / 21.8f);
                stateColor = Color.Lerp(SpeedPalette.Volt, SpeedPalette.Cyan, t * .35f);
            }
            else
            {
                float t = Mathf.Clamp01((speed - 33f) / 24f);
                stateColor = Color.Lerp(SpeedPalette.Volt, SpeedPalette.Crimson, t);
            }

            // Project Flight Path Marker along actual 3D velocity vector in head-local space
            Vector3 vel = rig.MotionVelocity;
            Vector3 localDir = vel.sqrMagnitude > 1f
                ? rig.Head.transform.InverseTransformDirection(vel.normalized)
                : Vector3.forward;
            if (localDir.z < .25f) localDir = new Vector3(localDir.x, localDir.y, .25f).normalized;
            // Clamp inside comfortable peripheral cone so it never disappears abruptly
            localDir.x = Mathf.Clamp(localDir.x, -.42f, .42f);
            localDir.y = Mathf.Clamp(localDir.y, -.32f, .32f);
            localDir.Normalize();

            fpmNode.localPosition = localDir * MarkerDistance;
            fpmNode.localRotation = Quaternion.LookRotation(localDir, Vector3.up) * Quaternion.Euler(0f, 0f, -bank * .55f);
            Tint(fpmRenderer, SpeedPalette.WithAlpha(stateColor, .72f * fade));

            // Left Energy bar fill (0..62 m/s)
            float energyFrac = Mathf.Clamp01(speed / 62f);
            energyFill.localScale = new Vector3(1f, Mathf.Max(.03f, energyFrac), 1f);
            Tint(energyBackRenderer, new Color(.94f, .91f, .86f, .16f * fade));
            Tint(energyFillRenderer, SpeedPalette.WithAlpha(stateColor, .68f * fade));

            // Right Climb/Dive vertical rate chevron (-28..+28 m/s)
            float vsiNorm = Mathf.Clamp(vy / 28f, -1f, 1f);
            vsiNeedle.localPosition = new Vector3(.43f, vsiNorm * .115f, 0f);
            vsiNeedle.localRotation = Quaternion.Euler(0f, 0f, vy >= 0f ? 0f : 180f);
            Color vsiColor = vy >= 1.5f ? SpeedPalette.Volt : (vy <= -4f ? SpeedPalette.Crimson : SpeedPalette.Cyan);
            Tint(vsiTickRenderer, new Color(.94f, .91f, .86f, .24f * fade));
            Tint(vsiRenderer, SpeedPalette.WithAlpha(vsiColor, .72f * fade));
        }

        void UpdateVortices(float dt, bool emit)
        {
            if (!emit)
            {
                if (vortexCount > 0) { vortexCount = 0; leftVortexMesh.Clear(false); rightVortexMesh.Clear(false); }
                if (vortexRoot.gameObject.activeSelf) vortexRoot.gameObject.SetActive(false);
                return;
            }
            if (!vortexRoot.gameObject.activeSelf) vortexRoot.gameObject.SetActive(true);

            vortexSampleTimer += dt;
            if (vortexCount == 0 || vortexSampleTimer >= .018f)
            {
                vortexSampleTimer = 0f;
                int shift = Mathf.Min(vortexCount, VortexPoints - 1);
                for (int i = shift; i > 0; i--)
                {
                    leftTrail[i] = leftTrail[i - 1];
                    rightTrail[i] = rightTrail[i - 1];
                }
                leftTrail[0] = rig.LeftHandWorld;
                rightTrail[0] = rig.RightHandWorld;
                vortexCount = Mathf.Min(vortexCount + 1, VortexPoints);
            }
            else if (vortexCount > 0)
            {
                leftTrail[0] = rig.LeftHandWorld;
                rightTrail[0] = rig.RightHandWorld;
            }

            if (vortexCount < 2) return;
            float speed = SpeedModifierBus.AirSpeedMps;
            float boostT = Mathf.Clamp01((speed - 14f) / 36f);
            Color tipColor = Color.Lerp(SpeedPalette.Volt, SpeedPalette.Crimson, boostT);
            float baseWidth = Mathf.Lerp(.018f, .052f, boostT);
            float baseAlpha = Mathf.Lerp(.18f, .52f, boostT);
            Vector3 eye = rig.Head.transform.position;

            UpdateOneRibbon(leftVortexMesh, leftTrail, vortexCount, eye, tipColor, baseWidth, baseAlpha);
            UpdateOneRibbon(rightVortexMesh, rightTrail, vortexCount, eye, tipColor, baseWidth, baseAlpha);
        }

        void UpdateOneRibbon(Mesh mesh, Vector3[] pts, int count, Vector3 eye, Color color, float maxWidth, float maxAlpha)
        {
            for (int i = 0; i < count; i++)
            {
                Vector3 p = pts[i];
                Vector3 tangent = i == 0 ? (pts[0] - pts[1]) : (i == count - 1 ? (pts[i - 1] - pts[i]) : (pts[i - 1] - pts[i + 1]));
                if (tangent.sqrMagnitude < .00001f) tangent = Vector3.forward;
                Vector3 toEye = eye - p;
                Vector3 side = Vector3.Cross(tangent, toEye);
                if (side.sqrMagnitude < .00001f) side = Vector3.up;
                side.Normalize();

                float frac = (float)i / (count - 1);
                float w = maxWidth * (1f - frac * .85f);
                float a = maxAlpha * (1f - frac) * (1f - frac);
                Color c = new Color(color.r, color.g, color.b, a);
                vVerts[i * 2] = p - side * w;
                vVerts[i * 2 + 1] = p + side * w;
                vColors[i * 2] = c;
                vColors[i * 2 + 1] = c;
            }
            for (int i = count; i < VortexPoints; i++)
            {
                Vector3 last = pts[count - 1];
                vVerts[i * 2] = last;
                vVerts[i * 2 + 1] = last;
                vColors[i * 2] = Color.clear;
                vColors[i * 2 + 1] = Color.clear;
            }
            mesh.vertices = vVerts;
            mesh.colors = vColors;
            mesh.RecalculateBounds();
        }

        static Mesh InitRibbonMesh(string name)
        {
            var m = new Mesh { name = name };
            m.MarkDynamic();
            var verts = new Vector3[VortexPoints * 2];
            var cols = new Color[VortexPoints * 2];
            var uvs = new Vector2[VortexPoints * 2];
            var tris = new int[(VortexPoints - 1) * 6];
            for (int i = 0; i < VortexPoints - 1; i++)
            {
                int v = i * 2, t = i * 6;
                tris[t] = v; tris[t + 1] = v + 2; tris[t + 2] = v + 1;
                tris[t + 3] = v + 1; tris[t + 4] = v + 2; tris[t + 5] = v + 3;
            }
            m.vertices = verts;
            m.colors = cols;
            m.uv = uvs;
            m.triangles = tris;
            return m;
        }

        static Mesh BuildFpmMesh()
        {
            // Razor-thin fighter-jet velocity vector: central ring + left/right horizon wings + top fin
            var b = new SpeedMeshBuilder { Shade = false };
            const int segs = 16;
            float rIn = .014f, rOut = .0185f;
            for (int i = 0; i < segs; i++)
            {
                float a0 = i * Mathf.PI * 2f / segs, a1 = (i + 1) * Mathf.PI * 2f / segs;
                Vector3 i0 = new Vector3(Mathf.Cos(a0) * rIn, Mathf.Sin(a0) * rIn, 0f);
                Vector3 o0 = new Vector3(Mathf.Cos(a0) * rOut, Mathf.Sin(a0) * rOut, 0f);
                Vector3 o1 = new Vector3(Mathf.Cos(a1) * rOut, Mathf.Sin(a1) * rOut, 0f);
                Vector3 i1 = new Vector3(Mathf.Cos(a1) * rIn, Mathf.Sin(a1) * rIn, 0f);
                b.Quad(i0, o0, o1, i1, Color.white);
            }
            // Left wing, right wing, top tail fin
            float th = .0024f;
            b.Quad(new Vector3(-.052f, -th, 0), new Vector3(-.052f, th, 0), new Vector3(-rOut, th, 0), new Vector3(-rOut, -th, 0), Color.white);
            b.Quad(new Vector3(rOut, -th, 0), new Vector3(rOut, th, 0), new Vector3(.052f, th, 0), new Vector3(.052f, -th, 0), Color.white);
            b.Quad(new Vector3(-th, rOut, 0), new Vector3(-th, .036f, 0), new Vector3(th, .036f, 0), new Vector3(th, rOut, 0), Color.white);
            return b.Build("SPEED FPM");
        }

        static Mesh BuildBarMesh(float w, float h)
        {
            var b = new SpeedMeshBuilder { Shade = false };
            b.Quad(new Vector3(-w * .5f, -h * .5f, 0), new Vector3(-w * .5f, h * .5f, 0), new Vector3(w * .5f, h * .5f, 0), new Vector3(w * .5f, -h * .5f, 0), Color.white);
            return b.Build("SPEED Energy Track");
        }

        static Mesh BuildUnitBarMesh(float w, float h)
        {
            var b = new SpeedMeshBuilder { Shade = false };
            b.Quad(new Vector3(-w * .5f, 0f, 0), new Vector3(-w * .5f, h, 0), new Vector3(w * .5f, h, 0), new Vector3(w * .5f, 0f, 0), Color.white);
            return b.Build("SPEED Energy Fill");
        }

        static Mesh BuildTickMesh()
        {
            var b = new SpeedMeshBuilder { Shade = false };
            // Thin vertical scale line + center zero-horizon tick
            b.Quad(new Vector3(-.0018f, -.12f, 0), new Vector3(-.0018f, .12f, 0), new Vector3(.0018f, .12f, 0), new Vector3(.0018f, -.12f, 0), Color.white);
            b.Quad(new Vector3(-.018f, -.002f, 0), new Vector3(-.018f, .002f, 0), new Vector3(.018f, .002f, 0), new Vector3(.018f, -.002f, 0), Color.white);
            return b.Build("SPEED VSI Scale");
        }

        static Mesh BuildVsiChevronMesh()
        {
            var b = new SpeedMeshBuilder { Shade = false };
            // Small crisp upward triangle arrow
            b.Quad(new Vector3(-.013f, -.008f, 0), new Vector3(0f, .013f, 0), new Vector3(.013f, -.008f, 0), new Vector3(0f, -.002f, 0), Color.white);
            return b.Build("SPEED VSI Chevron");
        }

        static Transform Child(Transform parent, string name, Vector3 local)
        {
            var t = new GameObject(name).transform;
            t.gameObject.layer = HudLayer;
            t.SetParent(parent, false);
            t.localPosition = local;
            return t;
        }

        void Tint(Renderer r, Color c)
        {
            if (r == null) return;
            block.Clear();
            block.SetColor("_Color", c);
            r.SetPropertyBlock(block);
        }
    }
}
#endif
