#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// Buttons in words (0.5.1). A goal, a slam or a spoken line that needs a button names it as a token in braces; every machine puts in its own player's: left-handed, right-handed, changed settings.
    /// "{grip}: TAKE THE GUN" is read as "GRIP: TAKE THE GUN". PitStage does it for every goal, slam and line of every floor; Keys(text) does it for signs.
    /// </summary>
    internal static class PitWords
    {
        /// <summary>All tokens there are, with the longest thing they can turn into (PitLab "words" counts letters with it).</summary>
        internal static readonly string[] Tokens = { "grip", "trigger", "fire", "jump", "wheel", "fists", "map", "build", "jet", "wings", "warp", "reload", "scoot", "hook", "stick", "turn" };

        /// <summary>right: the gun is in the right hand.</summary>
        internal static string Fill(string text, bool right)
        {
            if (string.IsNullOrEmpty(text) || text.IndexOf('{') < 0) return text; var s = new StringBuilder(text.Length + 24); for (int i = 0; i < text.Length; i++)
            {
                int end = text[i] == '{' ? text.IndexOf('}', i) : -1; string key = end < 0 ? null : One(text.Substring(i + 1, end - i - 1), right); if (key == null) { s.Append(text[i]); continue; } s.Append(key); i = end;
            }
            return s.ToString();
        }
        /// <summary>null: no such token.</summary>
        static string One(string name, bool right)
        {
            switch (name)
            {
                case "grip": return "GRIP"; // either hand
                case "trigger": return "TRIGGER"; // whatever is in the hand
                case "fire": return right ? "RIGHT TRIGGER" : "LEFT TRIGGER"; // the gun hand's
                case "jump": return right ? "PRESS X" : "PRESS A"; // under the thumb of the hand that does not shoot
                case "wheel": return right ? "HOLD A" : "HOLD X"; // under the thumb of the gun hand
                case "fists": return right ? "TAP A" : "TAP X";
                case "map": return right ? "LEFT TRIGGER" : "RIGHT TRIGGER"; // the free hand's
                case "hook": return right ? "LEFT TRIGGER" : "RIGHT TRIGGER"; // floors 9 and on: the hook sits in the free hand
                case "build": return right ? "HOLD RIGHT TRIGGER" : "HOLD LEFT TRIGGER"; // 0.5.1: the empty gun hand
                case "scoot": return right ? "HOLD X" : "HOLD A"; // the water scooter: always the jump button
                case "reload": return "CLICK RIGHT STICK"; case "stick": return "THE LEFT STICK"; case "turn": return "THE RIGHT STICK"; // the same for both hands
                case "jet": return Jet(right); case "wings": return Wide(right); case "warp": return Warp(); default: return null;
            }
        }
        /// <summary>The jump button sits under the thumb of the hand that does not shoot.</summary>
        static string Jet(bool right)
        {
            switch (SpeedControlsConfig.JetpackTrigger) { case SpeedJetpackTrigger.HoldOffHandGrip: return right ? "HOLD LEFT GRIP" : "HOLD RIGHT GRIP"; case SpeedJetpackTrigger.HoldSecondary: return right ? "HOLD Y" : "HOLD B"; case SpeedJetpackTrigger.LeftStickClick: return "PRESS LEFT STICK"; case SpeedJetpackTrigger.RightStickClick: return "PRESS RIGHT STICK"; default: return right ? "HOLD X" : "HOLD A"; }
        }
        static string Wide(bool right)
        {
            switch (SpeedControlsConfig.FlightTrigger) { case SpeedFlightTrigger.TPoseOnly: return "ARMS OUT WIDE"; case SpeedFlightTrigger.HoldY: return right ? "HOLD Y" : "HOLD B"; case SpeedFlightTrigger.TapYToggle: return right ? "TAP Y" : "TAP B"; case SpeedFlightTrigger.HoldOffHandGrip: return right ? "HOLD LEFT GRIP" : "HOLD RIGHT GRIP"; case SpeedFlightTrigger.HoldJump: return right ? "HOLD X" : "HOLD A"; case SpeedFlightTrigger.LeftStickClickToggle: return "PRESS LEFT STICK"; case SpeedFlightTrigger.AutoGlideInAir: return "SPREAD YOUR WINGS"; default: return right ? "ARMS OUT WIDE, OR Y" : "ARMS OUT WIDE, OR B"; }
        }
        static string Warp()
        {
            switch (SpeedControlsConfig.BoostChargeTrigger) { case SpeedBoostChargeTrigger.OffHandStickDoubleClick: return "LEFT STICK, TWO CLICKS"; case SpeedBoostChargeTrigger.EmptyOffHandGripTrigger: return "FREE GRIP AND TRIGGER"; case SpeedBoostChargeTrigger.BothGrips: return "BOTH GRIPS"; default: return "RIGHT STICK UP"; }
        }
    }

    internal abstract partial class PitScript
    {
        /// <summary>The words for buttons, the right ones for the player of this machine.</summary>
        protected internal virtual string Keys(string text) { var you = Me; return PitWords.Fill(text, you == null || you.Main == 1); }
    }
}
#endif
