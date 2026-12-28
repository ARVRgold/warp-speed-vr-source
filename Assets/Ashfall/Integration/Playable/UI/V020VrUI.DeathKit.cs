#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 b3 (FEEDBACK item 4): while respawning in a local match that uses the player's own kit, the death screen (the R23
    /// match-life page: RESPAWNING, the countdown, HOME) comes up instead of the HUD-only notice and adds a CHANGE KIT card. It opens
    /// the gear sheet on its KIT slots (OUTFITS, PAINT and MAP'S OWN KIT are off there); respawn waits while that sheet is open, BACK
    /// returns to the death screen, and the loop gives the new kit on respawn (V020PlayableLoop.DeathKit.cs). Other deaths (LAN
    /// rounds, revive, results, warm-up) are unchanged.
    /// </summary>
    public sealed partial class R23VrUI
    {
        bool deathKitOpen;

        /// <summary>Set by the loop: a local match that started this player with their own kit is running.</summary>
        public Func<bool> DeathKitAllowed;

        /// <summary>Respawning (not downed, not results) in a match the loop allows.</summary>
        bool DeathKitAvailable
        {
            get { return localMatchLife == "respawning" && !localMatchResults && DeathKitAllowed != null && DeathKitAllowed(); }
        }

        public bool DeathKitOffered { get { return Page == R23UiPage.Dead && !homeConfirm && DeathKitAvailable; } }

        public bool DeathKitOpen { get { return deathKitOpen && Page == R23UiPage.Dead; } }

        public void OpenDeathKit()
        {
            if (!DeathKitOffered) return;
            deathKitOpen = true;
            ResetGearSheet();
            GearView(SpeedStartingLoadout.Primary);
            Build();
        }

        void CloseDeathKit()
        {
            deathKitOpen = false;
            Build();
        }

        bool BuildDeathKitPage()
        {
            if (!deathKitOpen) return false;
            if (!DeathKitOffered) { deathKitOpen = false; return false; }
            BuildGearSheet(false);
            LiftWallAbove(-21.5f); // 0.2.1: the death page hangs nearer than the wall; scroll1/gear1 had its BACK at -23.8 deg
            return true;
        }
    }
}
#endif
