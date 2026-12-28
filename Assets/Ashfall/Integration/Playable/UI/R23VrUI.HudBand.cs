#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 2): the gameplay HUD is the CUT &amp; PASTE band (<see cref="ZineHudBand"/>). The old R23 combat
    /// HUD rows, the compact score, the Waves badge and banner, the ghost notice, the warm-up line and the killstreak
    /// row no longer build geometry; their public setters feed the band instead, so callers and tests keep one API.
    /// The band is built once (not per page) and shown only on the gameplay page.
    /// </summary>
    public sealed partial class R23VrUI
    {
        ZineHudBand hudBand;

        /// <summary>The gameplay HUD band (null until the first gameplay page).</summary>
        public ZineHudBand HudBand { get { return hudBand; } }

        void EnsureHudBand()
        {
            if (hudBand != null || view == null) return;
            hudBand = ZineHudBand.Create(view.transform, view.GetComponentInParent<R23VRRig>());
        }

        void SetHudBandActive(bool on)
        {
            on &= !Playable.Speed.SpeedColdOpen.On && !Playable.Speed.SpeedMixtape.BoardUp; if (on) EnsureHudBand();
            if (hudBand != null && hudBand.gameObject.activeSelf != on) hudBand.gameObject.SetActive(on);
        }

        /// <summary>The cold open shows no numbers, and the MIXTAPE standings stand alone.</summary>
        internal void RefreshHudBand() { SetHudBandActive(Page == R23UiPage.Playing && !InMenuCity); }

        /// <summary>0.2.0: the menu city (lobby) is showing. The HUD band belongs to warm-up and matches only.</summary>
        bool InMenuCity { get { var loop = GetComponentInParent<R23PlayableLoop>(); return loop != null && loop.Lobby != null && loop.Lobby.Visible; } }

        bool HudBandShown { get { return hudBand != null && hudBand.gameObject.activeInHierarchy && Page == R23UiPage.Playing; } }

        void DestroyHudBand()
        {
            if (hudBand != null) Destroy(hudBand.gameObject);
            hudBand = null;
        }
    }
}
#endif
