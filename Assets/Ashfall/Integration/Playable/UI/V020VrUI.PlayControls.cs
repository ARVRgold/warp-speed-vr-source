#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 PLAN step 8: zine controls that live outside the menu pages but are pointable during play (the end-of-match poster's
    /// PLAY AGAIN / CHANGE MAP / HOME). The owner holds each control every frame while it shows (a page rebuild clears the
    /// pointer list, so holding re-adds it) and releases it before destroying it. Held controls take the laser like the HUD
    /// START MATCH tab: the beam draws while it is on them and their press never reaches a gun.
    /// </summary>
    public sealed partial class R23VrUI
    {
        readonly HashSet<ZineControl> playControls = new HashSet<ZineControl>();

        /// <summary>Keeps a play-time control pointable (call every frame while it shows).</summary>
        public void HoldPlayControl(ZineControl control)
        {
            if (control == null) return;
            playControls.Add(control);
            if (!zineControls.Contains(control)) zineControls.Add(control);
        }

        /// <summary>Stops pointing at a play-time control (call before destroying it).</summary>
        public void ReleasePlayControl(ZineControl control)
        {
            if (control == null) return;
            playControls.Remove(control);
            zineControls.Remove(control);
            for (int h = 0; h < zineHovered.Length; h++) if (zineHovered[h] == control) zineHovered[h] = null;
            control.PointerExit();
        }

        bool IsPlayControl(ZineControl control) { return control != null && playControls.Contains(control); }

        /// <summary>
        /// 0.2.0 step 10 (backpack drop gesture): the backpack's bottom line always says how to drop. With no status it is the full
        /// how-to; a status (TOOK ..., FREE ONE SLOT ...) keeps the drop instruction after it instead of replacing it.
        /// </summary>
        public const string BackpackHowTo = "TAP TO TAKE  |  TO DROP: GRIP IT, PULL IT OFF THE CASE, LET GO  |  DRAG TO SCROLL", BackpackDropHint = "TO DROP: GRIP, PULL OFF THE CASE, LET GO";
        string LoadoutLine() { return string.IsNullOrEmpty(loadoutStatus) ? BackpackHowTo : loadoutStatus + "  |  " + BackpackDropHint; }

        /// <summary>The end poster's HOME (local matches only, after the match has ended: nothing to confirm).</summary>
        public void MatchEndHome() { Require(); SendHome(); }
    }
}
#endif
