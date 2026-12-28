#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    // 0.2.0 b3 (FEEDBACK item 4): the death screen has a CHANGE KIT card that opens the gear sheet's KIT slots, and the kit picked
    // there is the one the player respawns with. Only for a local (offline or bot) match that starts the player with their own
    // kit: a LAN round's start_items are the host's single rule for every player, so a per-player respawn kit there would need
    // its own wire field (not in this change). The death itself still resets the inventory to the old kit
    // (R26PlayableLoop.DeathDrops); on respawn the match rules take the new kit and the inventory is reset to it.
    public sealed partial class R23PlayableLoop
    {
        string ownKitItems; bool deathKitWired;

        void InitializeDeathKit()
        {
            if (deathKitWired || UI == null) return;
            deathKitWired = true;
            UI.DeathKitAllowed = DeathKitAllowed; UI.RackTaken = RackTaken;
        }

        /// <summary>True while a local match runs that started this player with their own kit (the kit may have changed since).</summary>
        bool DeathKitAllowed()
        {
            var rules = ActualMatchRules;
            if (rules == null || !MatchActive || LanRoundBound || LanSession != null && LanSession.Lobby != null) return false;
            if (rules.MagnumMap || rules.Loadout != "custom" || !SpeedStartingLoadout.Enabled) return false;
            if (SpeedStartingLoadout.Matches(rules)) { ownKitItems = rules.StartItems; return true; }
            return ownKitItems == rules.StartItems;
        }

        /// <summary>Respawn waits while the death screen's KIT sheet is open (BACK returns to the death screen and respawns).</summary>
        bool DeathKitHolds() { return UI != null && UI.DeathKitOpen; }

        /// <summary>On a local respawn: a kit changed on the death screen becomes the match's kit and the inventory is reset to it.</summary>
        void ApplyDeathKit()
        {
            var rules = ActualMatchRules;
            if (rules == null || ownKitItems == null || ownKitItems != rules.StartItems || !DeathKitAllowed()) return;
            var next = SpeedStartingLoadout.ApplyTo(rules);
            if (ReferenceEquals(next, rules) || next.StartItems == rules.StartItems) return;
            TakeKitRules(rules, next); ownKitItems = next.StartItems;
            ResetRespawnLoadout(next);
            GrantSpeedStartKitInHand();
            Debug.Log("ASHFALL DEATH KIT respawn kit " + rules.StartItems + " -> " + next.StartItems);
        }
    }
}
#endif
