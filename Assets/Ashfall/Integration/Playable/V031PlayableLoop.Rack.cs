#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable
{
    // THE RACK while playing (UI/V031VrUI.Rack.cs): what a gun taken there does right now.
    public sealed partial class R23PlayableLoop
    {
        /// <summary>What RackTaken says when the gun is in your hands now (the rack stamps it on the gun).</summary>
        internal const string RackInHands = "In your hands.";

        /// <summary>The kit has just changed. Returns a few words for the sheet, or "" when nothing is running.</summary>
        string RackTaken(string id)
        {
            if (!Ready || !roundStarted || Lobby != null && Lobby.Visible) return "";
            if (Pit != null) return "Not down here. You take what you find.";
            if (Heist != null)
            {
                ArmRacer(); // 0.5.5: a race has blades and pedals, no guns
                return R24Holds(id) ? RackInHands : "Yours outside the race.";
            }
            if (ActualMatchRules != null) return SwapInMatch(id);
            // Warm-up: hands only, the map's own things stay where they are.
            int gun = R23HandsWeapons.WeaponCatalogIndex(SpeedStartingLoadout.Primary), side = R23HandsWeapons.WeaponCatalogIndex(SpeedStartingLoadout.Sidearm);
            if (gun < 0 || !Gameplay.ConfigureLocalMatchLoadout(side >= 0 ? new[] { gun, side } : new[] { gun })) return "";
            string family = Networking.R24LanLoadout.Family(SpeedStartingLoadout.Primary);
            if (family != null) Gameplay.ApplyReserveSupply("speed-rack/" + (++speedStartKitSerial).ToString(System.Globalization.CultureInfo.InvariantCulture), family, 240);
            Gameplay.SelectWeapon(R24Holds(id) ? id : SpeedStartingLoadout.Primary);
            return RackInHands;
        }

        /// <summary>0.4.1 ("I clicked swap gun, but it never swapped the gun"): while a match of your own runs the gun changes at once, with fresh magazines.</summary>
        string SwapInMatch(string id)
        {
            var rules = ActualMatchRules;
            if (LanRoundBound || LanSession != null && LanSession.Lobby != null || !MatchActive) return "From your next match.";
            bool mine = DeathKitAllowed(); // also true when this match started with the kit you had a second ago
            if (!mine && (rules.MagnumMap || rules.Loadout == "custom" || rules.Loadout == "pistols" || rules.Loadout == "swords")) return "This show picks the guns. Yours from the next one.";
            if (!rules.ItemEnabled(id)) return "Not allowed in this one. Yours from the next.";
            var next = SpeedStartingLoadout.ApplyTo(rules);
            if (!ReferenceEquals(next, rules)) TakeKitRules(rules, next);
            ownKitItems = next.StartItems;
            if (!(Gameplay.Health > 0f)) return "From your next life.";
            ResetRespawnLoadout(next); GrantSpeedStartKitInHand(); if (R24Holds(id)) Gameplay.SelectWeapon(id);
            UnityEngine.Debug.Log("ASHFALL RACK in match " + rules.StartItems + " -> " + next.StartItems + " holding " + Gameplay.ActiveWeaponId);
            return Gameplay.ActiveWeaponId == id ? RackInHands : "In your kit.";
        }

        /// <summary>The match goes on under the same rules with another kit: whoever remembers its rules is told, or a show would start over.</summary>
        void TakeKitRules(R24PlayableMatchRules old, R24PlayableMatchRules next)
        {
            ActualMatchRules = next; SpeedMixtape.KitChanged(old, next); SpeedBootleg.KitChanged(old, next); SpeedGigRun.KitChanged(old, next);
        }

        bool R24Holds(string id) { return System.Array.IndexOf(Gameplay.OwnedWeaponActionIds, id) >= 0; }

    }
}
#endif
