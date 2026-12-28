#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>The five zine faces (DESIGN §4). Anton: headings, big numbers, codes. Barlow Condensed: every label, row
    /// and HUD line. Permanent Marker: hand-written scrawls only, never a number the player acts on.</summary>
    public enum ZineFont { Anton, Barlow, BarlowSemiBold, BarlowBold, Marker }

    /// <summary>Static SDF font assets baked by ZineFontBuilder into UI/Zine/Resources/Zine.</summary>
    public static class ZineFonts
    {
        public const string Anton = "Anton SDF", BarlowMedium = "BarlowCondensed-Medium SDF", BarlowSemiBold = "BarlowCondensed-SemiBold SDF",
            BarlowBold = "BarlowCondensed-Bold SDF", Marker = "PermanentMarker SDF", HudSuffix = " HUD";
        /// <summary>Render queues: HUD tape 4010-4011, HUD text 4012 (both before the death grey at 4050, which dims the whole band).</summary>
        public const int HudTapeQueue = 4010, HudTextQueue = 4012;

        static readonly Dictionary<ZineFont, TMP_FontAsset> assets = new Dictionary<ZineFont, TMP_FontAsset>();
        static readonly Dictionary<ZineFont, Material> hud = new Dictionary<ZineFont, Material>();

        public static string AssetName(ZineFont font)
        {
            switch (font)
            {
                case ZineFont.Anton: return Anton;
                case ZineFont.BarlowSemiBold: return BarlowSemiBold;
                case ZineFont.BarlowBold: return BarlowBold;
                case ZineFont.Marker: return Marker;
                default: return BarlowMedium;
            }
        }

        public static TMP_FontAsset Get(ZineFont font)
        {
            TMP_FontAsset asset;
            if (assets.TryGetValue(font, out asset) && asset != null) return asset;
            asset = Resources.Load<TMP_FontAsset>("Zine/" + AssetName(font));
            if (asset == null) throw new MissingReferenceException("Zine font asset missing: Resources/Zine/" + AssetName(font) + " (run ZineFontBuilder)");
            assets[font] = asset;
            return asset;
        }

        /// <summary>Head-locked text: TextMeshPro/Mobile/Distance Field Overlay (no depth test) at <see cref="HudTextQueue"/>.</summary>
        public static Material HudMaterial(ZineFont font)
        {
            Material m;
            if (hud.TryGetValue(font, out m) && m != null) return m;
            m = Resources.Load<Material>("Zine/" + AssetName(font) + HudSuffix);
            if (m == null) throw new MissingReferenceException("Zine HUD material missing for " + AssetName(font));
            m.renderQueue = HudTextQueue;
            hud[font] = m;
            return m;
        }

        /// <summary>Capital height as a fraction of the TextMeshPro em (TMP 3D: em = fontSize x 0.1 world units).</summary>
        public static float CapRatio(TMP_FontAsset asset)
        {
            var face = asset.faceInfo;
            float cap = face.capLine > 0 ? face.capLine : face.ascentLine * .72f;
            return cap / Mathf.Max(1f, face.pointSize) * Mathf.Max(.0001f, face.scale);
        }
    }

    /// <summary>
    /// Creates 3D TextMeshPro text sized by capital height in degrees at a zone distance. There is no silent shrinking
    /// (the old FitText): text that does not fit wraps or ends in an ellipsis, and the editor logs a warning naming it.
    /// </summary>
    public static class ZineText
    {
        public const int UiLayer = 5;

        /// <summary>
        /// <paramref name="width"/> and <paramref name="height"/> are the text box in local metres. Height 0 = one line.
        /// <paramref name="hud"/> selects the head-locked overlay material.
        /// </summary>
        public static TextMeshPro Create(Transform parent, string name, string value, ZineFont font, float capDegrees, float distance,
            Color color, float width, TextAlignmentOptions align = TextAlignmentOptions.Center, bool wrap = false, float height = 0f, bool hud = false)
        {
            var go = new GameObject(name);
            go.layer = parent != null ? parent.gameObject.layer : UiLayer;
            go.transform.SetParent(parent, false);
            var text = go.AddComponent<TextMeshPro>();
            var asset = ZineFonts.Get(font);
            text.font = asset;
            if (hud) text.fontSharedMaterial = ZineFonts.HudMaterial(font);
            text.richText = false;
            text.parseCtrlCharacters = false;
            text.enableAutoSizing = false;
            text.textWrappingMode = wrap ? TextWrappingModes.Normal : TextWrappingModes.NoWrap;
            text.overflowMode = TextOverflowModes.Ellipsis;
            text.alignment = align;
            text.color = color;
            text.extraPadding = false;
            SetCap(text, capDegrees, distance);
            // One line box = the face's own line height (Anton and Marker are much taller than Barlow); a box shorter
            // than that makes TMP truncate the whole line.
            float line = text.fontSize * .1f * asset.faceInfo.lineHeight / Mathf.Max(1f, asset.faceInfo.pointSize) * 1.05f;
            text.rectTransform.sizeDelta = new Vector2(Mathf.Max(.001f, width), height > 0f ? height : line);
            text.rectTransform.pivot = new Vector2(.5f, .5f);
            var renderer = go.GetComponent<MeshRenderer>();
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            Set(text, value);
            return text;
        }

        /// <summary>Sets the TMP font size so capitals subtend <paramref name="capDegrees"/> at <paramref name="distance"/> (local units, parent scale 1).</summary>
        public static void SetCap(TextMeshPro text, float capDegrees, float distance)
        {
            float cap = ZineTheme.Deg(capDegrees, distance);
            text.fontSize = cap / (.1f * ZineFonts.CapRatio(text.font));
        }

        /// <summary>Capital height of this text in world metres (includes parent scale).</summary>
        public static float CapMetres(TMP_Text text)
        {
            return text.fontSize * .1f * ZineFonts.CapRatio(text.font) * Mathf.Abs(text.transform.lossyScale.y);
        }

        /// <summary>Sets the text if it changed. In the editor, an overflow is reported instead of being hidden.</summary>
        public static void Set(TMP_Text text, string value)
        {
            value = value ?? string.Empty;
            if (text.text == value) return;
            text.text = value;
#if UNITY_EDITOR
            if (value.Length > 0)
            {
                text.ForceMeshUpdate();
                if (text.isTextTruncated)
                    Debug.LogWarning("Zine text overflows its box (" + text.name + "): \"" + value + "\"", text);
            }
#endif
        }
    }
}
#endif
