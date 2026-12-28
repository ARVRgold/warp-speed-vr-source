#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        bool preMatchKitOpen;

        bool ShouldShowPreMatchKit()
        {
            if (LanMapHostOnly || MatchRulesLocked) return false;
            var rules = DisplayMatchRules;
            if (rules != null && rules.MagnumMap) return false;
            return true;
        }

        void OpenPreMatchLoadout() { OpenPreMatchLoadout(0); }

        void OpenPreMatchLoadout(int slot)
        {
            preMatchKitOpen = true;
            if (titleRoot != null) titleRoot.gameObject.SetActive(false);
            ResetGearSheet();
            gearSlot = Mathf.Clamp(slot, 0, 2);
            GearView(GearSlotItem(gearSlot));
            Build();
        }

        void ClosePreMatchLoadout()
        {
            preMatchKitOpen = false;
            Build();
        }

        void LaunchWithSelectedLoadout(bool useCustomKit)
        {
            preMatchKitOpen = false;
            SpeedStartingLoadout.Enabled = useCustomKit;
            if (!LanMapHostOnly && !MatchRulesLocked)
            {
                var rules = DisplayMatchRules;
                var next = useCustomKit
                    ? SpeedStartingLoadout.ApplyTo(rules)
                    : SpeedStartingLoadout.RemoveFrom(rules);
                if (!ReferenceEquals(next, rules))
                    PublishMatchRules(next.WithMap(MatchMapId()));
            }
            RequestMatchStart();
        }

        // 0.2.0 (PLAN step 6): the pre-match kit is the GEAR clipboard sheet with a DROP IN tear (V020VrUI.Gear.cs); the
        // R23 three-card page and its backpack grids (which overflowed past 18 primaries) are gone.
        bool BuildPreMatchLoadoutPage()
        {
            if (!preMatchKitOpen) return false;
            BuildGearSheet(true);
            PublishWeaponViewed(GearViewed());
            return true;
        }
    }
}
#endif
