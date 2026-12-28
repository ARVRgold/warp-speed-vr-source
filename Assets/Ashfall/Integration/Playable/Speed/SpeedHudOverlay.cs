#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// World-space SPEED overlay attached lazily to the rig head. 0.2.0 (PLAN step 2): the SPEED console (boost bar,
    /// momentum badge, Triple/Rush charges, killstreak lines) is retired; its readouts live in the CUT &amp; PASTE HUD band
    /// (UI/Zine/ZineHudBand.cs: SPEED and STREAK pieces), which also fixes the console's alpha-0 edge fade and the
    /// always-drawn empty boost bar. This component keeps the peripheral speed lines (above 24 m/s or during any
    /// boost) and feeds the killstreak strings to the band through <see cref="UI.R23VrUI.SetKillstreakHud"/>.
    /// Reads only <see cref="SpeedModifierBus"/> and the rig.
    /// </summary>
    public sealed class SpeedHudOverlay : MonoBehaviour
    {
        /// <summary>Speed (m/s) above which the band shows the momentum damage multiplier.</summary>
        public const float MomentumBadgeSpeed = 10f;
        public bool Visible = true;
        public bool SpeedLinesEnabled = true;
        /// <summary>Speed (m/s) where peripheral speed lines start.</summary>
        public float SpeedLineThreshold = 24f;
        public float SpeedLineMaxAlpha = .36f;

        const int HudLayer = 5;
        const int StreakCount = 36;

        R23VRRig rig;
        UI.R23VrUI ui;
        Transform root;
        MeshRenderer linesRenderer; Mesh linesMesh;
        Vector3[] lineVerts; Color[] lineColors;
        float[] streakAngle, streakRate, streakOffset, streakLength, streakWidth;
        float lineIntensity, linePhase;
        int shownStreak = -1, shownActiveSeconds = -1;
        string shownActive, shownStreakLabel = string.Empty, shownActiveText = string.Empty;

        public void Initialize(R23VRRig vrRig)
        {
            rig = vrRig;
        }

        /// <summary>Routes the killstreak progress, ready prompt and live streak to the HUD band.</summary>
        public void Initialize(R23VRRig vrRig, UI.R23VrUI combatHud)
        {
            rig = vrRig;
            ui = combatHud;
        }

        void OnDestroy()
        {
            if (ui != null) ui.SetKillstreakHud(null, null, null);
            if (root != null) Destroy(root.gameObject);
            if (linesMesh != null) Destroy(linesMesh);
        }

        void LateUpdate()
        {
            if (rig == null || rig.Head == null) { if (root != null) root.gameObject.SetActive(false); return; }
            if (root == null) Build();
            bool show = Visible && isActiveAndEnabled;
            if (root.gameObject.activeSelf != show) root.gameObject.SetActive(show);
            if (!show) { if (ui != null) ui.SetKillstreakHud(null, null, null); return; }
            if (ui != null) FeedKillstreak();
            UpdateSpeedLines(Time.deltaTime);
        }

        void Build()
        {
            root = new GameObject("SPEED HUD").transform;
            root.gameObject.layer = HudLayer;
            root.SetParent(rig.Head.transform, false);
            root.localPosition = Vector3.zero;
            root.localRotation = Quaternion.identity;
            BuildSpeedLines();
        }

        float CurrentSpeed()
        {
            float s = SpeedModifierBus.AirSpeedMps;
            if (rig != null) s = Mathf.Max(s, rig.MotionVelocity.magnitude);
            return float.IsNaN(s) ? 0f : s;
        }

        /// <summary>Progress, ready prompt and live streak for the band's STREAK piece (strings cached; no per-frame allocation).</summary>
        void FeedKillstreak()
        {
            int streak = SpeedModifierBus.CurrentKillstreak;
            if (streak != shownStreak) { shownStreak = streak; shownStreakLabel = SpeedKillstreakManager.ProgressLabel(streak); }
            int activeSeconds = SpeedModifierBus.UavActive ? Mathf.CeilToInt(SpeedModifierBus.UavRemaining) : -1;
            string activeLabel = SpeedModifierBus.ActiveKillstreakLabel ?? string.Empty;
            if (activeSeconds != shownActiveSeconds || activeLabel != shownActive)
            {
                shownActiveSeconds = activeSeconds; shownActive = activeLabel;
                string uav = activeSeconds >= 0 ? "UAV " + activeSeconds + "s" : string.Empty;
                shownActiveText = uav.Length > 0 && activeLabel.Length > 0 && activeLabel.IndexOf("UAV", System.StringComparison.OrdinalIgnoreCase) < 0 ? uav + "  " + activeLabel : uav.Length > 0 ? uav : activeLabel;
            }
            ui.SetKillstreakHud(shownStreakLabel, ReadyLabel(), shownActiveText);
        }

        /// <summary>"[GRIP AT EAR] UAV": the ready streak with its deploy input. Both strings are cached upstream (no per-frame allocation).</summary>
        static string ReadyLabel()
        {
            if (SpeedModifierBus.FpvControlActive) return SpeedKillstreakManager.DetonatePrompt;
            if (SpeedModifierBus.ReadyKillstreak == SpeedKillstreakKind.None) return string.Empty;
            return SpeedModifierBus.ReadyKillstreakLabel ?? string.Empty;
        }

        // ------------------------------------------------------------------ speed lines

        void BuildSpeedLines()
        {
            var go = new GameObject("SPEED speed lines");
            go.layer = HudLayer;
            go.transform.SetParent(root, false);
            linesMesh = new Mesh { name = "SPEED speed lines" };
            linesMesh.MarkDynamic();
            lineVerts = new Vector3[StreakCount * 4];
            lineColors = new Color[StreakCount * 4];
            var tris = new int[StreakCount * 6];
            var uvs = new Vector2[StreakCount * 4];
            for (int i = 0; i < StreakCount; i++)
            {
                int v = i * 4, t = i * 6;
                tris[t] = v; tris[t + 1] = v + 1; tris[t + 2] = v + 2; tris[t + 3] = v; tris[t + 4] = v + 2; tris[t + 5] = v + 3;
            }
            linesMesh.vertices = lineVerts;
            linesMesh.colors = lineColors;
            linesMesh.uv = uvs;
            linesMesh.triangles = tris;
            linesMesh.bounds = new Bounds(new Vector3(0, 0, 1f), new Vector3(4f, 4f, 2f));
            linesRenderer = SpeedGlowMaterials.Attach(go, linesMesh, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.HudAdditive, false), HudLayer);
            linesRenderer.enabled = false;
            var rng = new System.Random(1337);
            streakAngle = new float[StreakCount]; streakRate = new float[StreakCount]; streakOffset = new float[StreakCount];
            streakLength = new float[StreakCount]; streakWidth = new float[StreakCount];
            for (int i = 0; i < StreakCount; i++)
            {
                streakAngle[i] = (i + (float)rng.NextDouble() * .7f) / StreakCount * Mathf.PI * 2f;
                streakRate[i] = .8f + (float)rng.NextDouble() * .7f;
                streakOffset[i] = (float)rng.NextDouble();
                streakLength[i] = .6f + (float)rng.NextDouble() * .4f;
                streakWidth[i] = .0045f + (float)rng.NextDouble() * .004f;
            }
        }

        void UpdateSpeedLines(float dt)
        {
            if (linesRenderer == null) return;
            float speed = CurrentSpeed();
            float target = SpeedLinesEnabled ? Mathf.Clamp01((speed - SpeedLineThreshold) / 22f) : 0f;
            if (SpeedLinesEnabled && SpeedModifierBus.ActiveBoostKind != SpeedBoostKind.None && SpeedModifierBus.ActiveBoostRemaining > 0f)
                target = Mathf.Max(target, .25f + .35f * Mathf.Clamp01(SpeedModifierBus.ActiveBoostRemaining / Mathf.Max(.01f, SpeedModifierBus.ActiveBoostDuration)));
            lineIntensity = Mathf.MoveTowards(lineIntensity, target, dt * (target > lineIntensity ? 3f : 1.5f));
            bool on = lineIntensity > .01f;
            if (linesRenderer.enabled != on) linesRenderer.enabled = on;
            if (!on) return;
            linePhase += dt * (1.1f + speed / 28f);
            const float z = .9f, inner = .64f;
            for (int i = 0; i < StreakCount; i++)
            {
                float u = Mathf.Repeat(linePhase * streakRate[i] + streakOffset[i], 1f);
                float r0 = inner + u * .55f;
                float r1 = r0 + (.1f + .26f * lineIntensity) * streakLength[i];
                float a = streakAngle[i];
                Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                Vector2 p = new Vector2(-d.y, d.x) * streakWidth[i];
                int v = i * 4;
                lineVerts[v] = new Vector3(d.x * r0 - p.x * .3f, d.y * r0 - p.y * .3f, z);
                lineVerts[v + 1] = new Vector3(d.x * r1 - p.x, d.y * r1 - p.y, z);
                lineVerts[v + 2] = new Vector3(d.x * r1 + p.x, d.y * r1 + p.y, z);
                lineVerts[v + 3] = new Vector3(d.x * r0 + p.x * .3f, d.y * r0 + p.y * .3f, z);
                float alpha = SpeedLineMaxAlpha * lineIntensity * Mathf.Sin(u * Mathf.PI);
                Color c = (i & 1) == 0 ? SpeedPalette.Crimson : SpeedPalette.Volt;
                Color tail = c; tail.a = 0f;
                Color head = c; head.a = alpha;
                lineColors[v] = tail; lineColors[v + 3] = tail;
                lineColors[v + 1] = head; lineColors[v + 2] = head;
            }
            linesMesh.vertices = lineVerts;
            linesMesh.colors = lineColors;
        }
    }
}
#endif
