#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.1.0 (playtest 2, item 12) moved the killstreak down into the HUD; 0.2.0 (PLAN step 2) puts it in the STREAK
    /// piece of the CUT &amp; PASTE band: tallies toward the next reward, the reward name, and when ready the piece turns
    /// gold with the real deploy input ("hand to ear + grip" by default) plus a slam at +9°. SpeedHudOverlay feeds the
    /// strings; the band reads the streak counts from SpeedModifierBus.
    /// </summary>
    public sealed partial class R23VrUI
    {
        string shownKillstreakCaption = "";

        public bool KillstreakHudVisible { get { return HudBandShown && hudBand.SegmentVisible(Zine.ZineHudBand.Streak) && shownKillstreakCaption.Length > 0; } }
        /// <summary>The STREAK piece's text: label, reward and the input hint or progress note.</summary>
        public string KillstreakHudCaption { get { return hudBand == null || shownKillstreakCaption.Length == 0 ? "" : (hudBand.StreakCaption + " " + hudBand.StreakHint).Trim(); } }

        /// <summary>Progress ("STREAK 1/2 -> UAV"), ready prompt ("[GRIP AT EAR] UAV") and live streak; empty parts skipped.</summary>
        public void SetKillstreakHud(string progress, string ready, string active)
        {
            progress = progress ?? string.Empty; ready = ready ?? string.Empty; active = active ?? string.Empty;
            shownKillstreakCaption = ready.Length > 0 ? ready : progress.Length > 0 ? progress : active;
            if (hudBand != null) hudBand.SetStreakFeed(progress, ready, active);
        }
    }
}
#endif
