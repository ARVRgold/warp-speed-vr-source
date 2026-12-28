#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 1.0.4: a free glove glows faintly light blue while it is within grab range of something
    // climbable (the same 18 cm overlap the climb grab uses). Reader set by R23PlayableLoop.
    public sealed partial class R23HandsWeapons
    {
        internal System.Func<int, bool> HandGrabReady;
        /// <summary>0.3.0 BOOTLEG: this hand is closed around the strap of the tape.</summary>
        internal System.Func<int, bool> HandHoldsStrap;
        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
        static readonly Color GrabGlowColor = new Color(.62f, .9f, 1.35f, 1f); // light blue, a touch over white
        readonly float[] grabGlowLevels = new float[2];
        readonly bool[] grabGlowApplied = new bool[2];
        readonly List<Renderer>[] grabGlowRenderers = { new List<Renderer>(), new List<Renderer>() };
        readonly Transform[] grabGlowRoots = new Transform[2];
        MaterialPropertyBlock grabGlowBlock; // created lazily: Unity forbids it in a MonoBehaviour field initializer
        static readonly int GlowStrengthId = Shader.PropertyToID("_Strength"), GlowTintId = Shader.PropertyToID("_Tint");
        static readonly Color GrabRimColor = new Color(.45f, .82f, 1.15f, 1f);
        // 0.3.0: HEAT lights both gloves, gun or no gun; a grab glow on a free hand still wins over it.
        readonly float[] heatGlowLevels = new float[2];
        readonly Material[] grabGlowMaterials = new Material[2];
        int grabGlowFrame = -1, grabGlowRescan;
        bool grabGlowUnsupported;

        // Not FeedbackAllowed: that needs a drawn gun, and climbing usually happens with it holstered.
        bool GlowAllowed { get { return Ready && !gameplayPaused && hadFocus && isActiveAndEnabled && Health > 0; } }
        internal float GrabGlowLevel(int hand) { return hand < 0 || hand > 1 ? 0 : grabGlowLevels[hand]; }

        // Tints the glove's own lit material toward light blue through a property block (no keyword), so it
        // shows on every glove material the appearance system supplies, plus the additive R27HandGlow pass.
        void PresentGrabGlow()
        {
            if (grabGlowFrame == Time.frameCount) return;
            if (grabGlowBlock == null) grabGlowBlock = new MaterialPropertyBlock();
            grabGlowFrame = Time.frameCount;
            float dt = Mathf.Clamp(Time.unscaledDeltaTime, 0, .1f);
            bool rescan = ++grabGlowRescan >= 30;
            if (rescan) grabGlowRescan = 0;
            for (int hand = 0; hand < 2; hand++)
            {
                var root = hand == 0 ? leftVisual : rightVisual;
                if (root == null) continue;
                bool free = !(hand == 0 ? LeftHandOccupied : RightHandOccupied);
                bool want = HandGrabReady != null && GlowAllowed && free && root.gameObject.activeInHierarchy && HandGrabReady(hand);
                grabGlowLevels[hand] = Mathf.MoveTowards(grabGlowLevels[hand], want ? 1 : 0, dt * 10f);
                float heat = GlowAllowed && root.gameObject.activeInHierarchy ? Speed.SpeedHeat.Glow : 0f;
                heatGlowLevels[hand] = Mathf.MoveTowards(heatGlowLevels[hand], heat, dt * 5f);
                var list = grabGlowRenderers[hand];
                if (rescan || grabGlowRoots[hand] != root || list.Count == 0)
                {
                    if (grabGlowApplied[hand]) ClearGrabGlow(list);
                    grabGlowApplied[hand] = false;
                    grabGlowRoots[hand] = root;
                    list.Clear();
                    root.GetComponentsInChildren(true, list);
                    list.RemoveAll(r => r == null || r is LineRenderer || r is TrailRenderer);
                }
                float level = grabGlowLevels[hand], hot = heatGlowLevels[hand];
                if (level <= .001f && hot <= .02f)
                {
                    if (grabGlowApplied[hand])
                    {
                        ClearGrabGlow(list); grabGlowApplied[hand] = false;
                        if (grabGlowMaterials[hand] != null) grabGlowMaterials[hand].SetFloat(GlowStrengthId, 0f); // a ghost may still hold the pass
                    }
                    continue;
                }
                // Additive light-blue pass (the glove texture is dark, so a base tint alone barely shows).
                // 0.1.0: Unity draws an unsupported shader as flat magenta, so the extra pass is only added when
                // this device supports it; otherwise the free glove keeps just the base-colour tint below.
                if (grabGlowMaterials[hand] == null && !grabGlowUnsupported)
                {
                    var shader = Resources.Load<Shader>("R27HandGlow");
                    if (shader != null && shader.isSupported) grabGlowMaterials[hand] = new Material(shader) { name = "R27 hand grab glow " + hand };
                    else
                    {
                        grabGlowUnsupported = true;
                        Debug.LogWarning("R27 hand grab glow: shader " + (shader == null ? "missing" : "unsupported on this device") + "; tint only");
                    }
                }
                var glow = grabGlowMaterials[hand];
                Color tint = Color.Lerp(Speed.SpeedHeat.Colour, GrabRimColor, level);
                if (glow != null) { glow.SetFloat(GlowStrengthId, Mathf.Max(level * .45f, hot * .8f * (1f - level))); glow.SetColor(GlowTintId, tint); }
                float k = Mathf.Max(.2f * level, .3f * hot * (1f - level));
                Color baseTint = Color.Lerp(Speed.SpeedHeat.Colour, GrabGlowColor, level);
                for (int i = 0; i < list.Count; i++)
                {
                    var renderer = list[i];
                    if (renderer == null) continue;
                    var shared = renderer.sharedMaterials;
                    if (glow != null && (shared.Length == 0 || shared[shared.Length - 1] != glow))
                    {
                        var grown = new Material[shared.Length + 1];
                        shared.CopyTo(grown, 0);
                        grown[shared.Length] = glow;
                        renderer.sharedMaterials = grown;
                        shared = grown;
                    }
                    for (int m = 0; m < shared.Length; m++)
                    {
                        if (shared[m] == glow) continue;
                        var material = shared[m];
                        if (material == null || !material.HasProperty(BaseColorId)) continue;
                        Color baseColor = material.GetColor(BaseColorId);
                        grabGlowBlock.Clear();
                        grabGlowBlock.SetColor(BaseColorId, Color.Lerp(baseColor, baseTint, k));
                        renderer.SetPropertyBlock(grabGlowBlock, m);
                    }
                }
                grabGlowApplied[hand] = true;
            }
        }

        void ClearGrabGlow(List<Renderer> list)
        {
            for (int i = 0; i < list.Count; i++)
            {
                var renderer = list[i];
                if (renderer == null) continue;
                var shared = renderer.sharedMaterials;
                int count = shared.Length;
                if (count > 0 && shared[count - 1] != null && shared[count - 1].name.StartsWith("R27 hand grab glow", System.StringComparison.Ordinal))
                {
                    var shrunk = new Material[count - 1];
                    System.Array.Copy(shared, shrunk, shrunk.Length);
                    renderer.sharedMaterials = shrunk;
                    count--;
                }
                for (int m = 0; m < count; m++) renderer.SetPropertyBlock(null, m);
            }
        }
    }
}
#endif
