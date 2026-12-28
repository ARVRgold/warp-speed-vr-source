#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (FEEDBACK-b3 item 7): "Can you make the Start Match button always appear above your HUD when you are in the
    /// lobby?" A head-locked tear tab sits just above the HUD band (centre 20.6° below the view, 15° x 3.2°) during the
    /// warm-up / free roam on the map only (band shown, no match, no campaign objective, no waves). Since 0.2.1 the main
    /// menu (menu-city lobby) has no tab or hit target, and while the tactical map is open the tab and its hit target go
    /// away (it drew over the sheet's legend; a partial hold is cancelled) and come back on close in warm-up. The host
    /// (or an offline player) holds the trigger on it for 0.35 s (a tear tab: a stray squeeze cannot start a match);
    /// it runs the same start as every other START control (<see cref="RequestStart"/>: pre-match kit, then
    /// <see cref="RequestMatchStart"/>). Guests see a greyed WAITING FOR HOST tab. The laser shows only while it is on the
    /// tab during play, and a press on it never reaches the gun. Drawn with the HUD materials (no depth test).
    /// </summary>
    public sealed partial class R23VrUI
    {
        public const float HudStartWidth = 15f, HudStartHeight = 3.2f;
        const int HudStartSortingLift = 1000;
        public const float HudStartLobbyPitch = ZineTheme.HudBandCentre;
        /// <summary>Centre pitch of the tab: 0.6° above the band's top edge.</summary>
        public const float HudStartPitch = ZineTheme.HudBandTop + .6f + HudStartHeight * .5f;
        public const string HudWaitingLabel = "WAITING FOR HOST";

        ZineTearTab hudStart;
        Transform hudStartRoot;
        string hudStartCaption;
        R23PlayableLoop hudStartLoop; R26MatchEndCelebration matchEnd;

        /// <summary>The START MATCH / WAITING FOR HOST tab while it shows (captures and tests).</summary>
        public ZineTearTab HudStartTab { get { return hudStart != null && hudStart.gameObject.activeInHierarchy ? hudStart : null; } }
        public string HudStartCaption { get { return HudStartTab == null ? "" : hudStartCaption; } }

        bool HudStartWanted(out string caption, out bool enabled)
        {
            caption = ""; enabled = false;
            if (!initialized || view == null || pauseRoundActive) return false;
            // v0.2.1: warm-up / free roam only. The main menu (menu-city lobby) no longer gets this tab or its hit target;
            // it starts from its own posters (PLAY NOW, setlist START).
            bool warmupPlay = Page == R23UiPage.Playing && HudBandShown && !hudBand.StoryOrWaves && !hudBand.Downed;
            if (!warmupPlay) return false;
            // v0.2.1: the tactical map sheet hangs low in view and the tab drew over its legend strip (v021/map/LOG.md).
            if (hudStartLoop == null) hudStartLoop = GetComponentInParent<R23PlayableLoop>();
            if (hudStartLoop != null && hudStartLoop.TacticalMapOpen) return false;
            // 0.3.1: a race is not a warm-up, and posters have their own buttons.
            if (hudStartLoop != null && (hudStartLoop.Heist != null || hudStartLoop.Pit != null || hudStartLoop.WeaponWheel != null && hudStartLoop.WeaponWheel.Active /* it lay across the open wheel */) || SpeedPosters.Open) return false;
            // 0.3.0: the results poster has its own buttons; two START tabs on top of each other help nobody.
            if (hudStartLoop != null && matchEnd == null) matchEnd = hudStartLoop.GetComponent<R26MatchEndCelebration>();
            if (matchEnd != null && matchEnd.Visible) return false;
            if (RoomGuest) { caption = HudWaitingLabel; return InRoomUi; }
            if (!LobbyStartAvailable) return false;
            caption = StartActionLabel; enabled = true;
            return true;
        }

        /// <summary>Shows, hides and re-parents the tab (every frame from LateUpdate; cheap when nothing changes).</summary>
        public void SyncHudStart()
        {
            string caption; bool enabled;
            if (!HudStartWanted(out caption, out enabled))
            {
                if (hudStart != null)
                {
                    zineControls.Remove(hudStart);
                    if (hudStart.gameObject.activeSelf)
                    {
                        // Cancel a partial tear hold on either hand so it cannot resume or commit when the tab returns.
                        hudStart.Pointer(0, false, false); hudStart.Pointer(1, false, false);
                        hudStart.PointerExit(); hudStart.gameObject.SetActive(false);
                    }
                }
                return;
            }
            if (hudStart == null || hudStartCaption != caption) BuildHudStart(caption);
            // With the band: ride its lagged pivot so the two move together. Without it (menu city): the head.
            var parent = HudBandShown ? hudBand.Root : view.transform;
            if (hudStartRoot.parent != parent)
            {
                hudStartRoot.SetParent(parent, false);
                // No band (menu-city lobby): sit in the band's own slot, just under the home wall's bottom edge (~-22.5 deg),
                // instead of on top of the wall's PLAY NOW (r6 capture).
                var rot = Quaternion.Euler(-(HudBandShown ? HudStartPitch : HudStartLobbyPitch), 0f, 0f);
                hudStartRoot.localRotation = rot;
                hudStartRoot.localPosition = rot * new Vector3(0f, 0f, ZineTheme.HudDistance);
                hudStartRoot.localScale = Vector3.one;
            }
            if (!hudStart.gameObject.activeSelf) hudStart.gameObject.SetActive(true);
            if (hudStart.Interactable != enabled) hudStart.SetInteractable(enabled, "");
            if (!zineControls.Contains(hudStart)) zineControls.Add(hudStart);
        }

        void BuildHudStart(string caption)
        {
            if (hudStart != null) { zineControls.Remove(hudStart); Destroy(hudStart.gameObject); }
            if (hudStartRoot == null)
            {
                hudStartRoot = new GameObject("V020 HUD start match").transform;
                hudStartRoot.gameObject.layer = ZineText.UiLayer;
            }
            // Anton caps at this height run ~1.07 deg a letter and the caption box is 88% of the tab: size to the caption so
            // WAITING FOR HOST / ENTER WARM-UP never ellipsize (r4 capture showed 'WAITING FOR ...' at a fixed 15 deg).
            float widthDeg = Mathf.Max(HudStartWidth, caption.Length * 1.25f + 1.5f);
            var size = new Vector2(ZineTheme.Deg(widthDeg, ZineTheme.HudDistance), ZineTheme.Deg(HudStartHeight, ZineTheme.HudDistance));
            hudStart = ZineTearTab.Create(hudStartRoot, caption, size, ZineZone.Hud, false, 707);
            hudStart.Activated += OnHudStart;
            hudStartCaption = caption;
            UseHudMaterials(hudStart.transform);
        }

        void OnHudStart()
        {
            if (RoomGuest || !LobbyStartAvailable) return;
            preMatchKitOpen = false;
            RequestMatchStart(); // rules agent's lobby API (v020/rules/LOG.md item 12): starts directly, no pre-match kit detour
        }

        /// <summary>World-menu paper and text become the HUD's no-depth-test materials, so walls never hide the tab.</summary>
        static void UseHudMaterials(Transform root)
        {
            // Sorting order outranks render queue in the transparent pass: the menu-city home wall sorts at 100+ (LayerHomeWall), so
            // without the lift its paper draws over the tab even though the tab is on the no-depth HUD queue (r4 lobby-city capture).
            foreach (var r in root.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (r.sharedMaterial == ZineMaterials.World) r.sharedMaterial = ZineMaterials.HudInk;
                r.sortingOrder += HudStartSortingLift;
            }
            foreach (var t in root.GetComponentsInChildren<TextMeshPro>(true))
                foreach (ZineFont f in Enum.GetValues(typeof(ZineFont)))
                    if (t.font == ZineFonts.Get(f)) { t.fontSharedMaterial = ZineFonts.HudMaterial(f); break; }
        }
    }
}
#endif
