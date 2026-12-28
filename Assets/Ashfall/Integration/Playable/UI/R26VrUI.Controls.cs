#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        const int ControlsSettingsPage = 6;

        void BuildControlsSettings()
        {
            title.text = "WARP SPEED VR / CONTROLLER MAPPING";

            // One-tap presets across the top
            AddButton(panel, "DEFAULT", -.36f, .49f, .21f, .052f, delegate { SpeedControlsConfig.ApplyPreset(0); Build(); }, .019f);
            AddButton(panel, "1-HAND", -.12f, .49f, .21f, .052f, delegate { SpeedControlsConfig.ApplyPreset(1); Build(); }, .019f);
            AddButton(panel, "STICK PILOT", .12f, .49f, .21f, .052f, delegate { SpeedControlsConfig.ApplyPreset(2); Build(); }, .019f);
            AddButton(panel, "PRO WING", .36f, .49f, .21f, .052f, delegate { SpeedControlsConfig.ApplyPreset(3); Build(); }, .019f);

            // Flight & weapon triggers (rows .060 apart; F1 added TRIPLE BOOST and AIM WITHOUT STEERING)
            var bFlight = AddButton(panel, "FLY TRIGGER    " + SpeedControlsConfig.FlightTriggerLabel(), 0f, .422f, .92f, .052f,
                delegate { SpeedControlsConfig.CycleFlightTrigger(1); Build(); }, .020f);
            SetButtonStyle(bFlight, Hex(R25Theme.RaisedSelected), Hex(R25Theme.Teal));

            var bPitch = AddButton(panel, "GLIDE ANGLE    " + SpeedControlsConfig.PitchSourceLabel(), 0f, .362f, .92f, .052f,
                delegate { SpeedControlsConfig.CyclePitchSource(1); Build(); }, .020f);
            SetButtonStyle(bPitch, Hex(R25Theme.RaisedSelected), Hex(R25Theme.Text));

            var bInvert = AddButton(panel, "INVERT GLIDE ANGLE    " + (SpeedControlsConfig.InvertPitch ? "ON" : "OFF"), 0f, .302f, .92f, .048f,
                delegate { SpeedControlsConfig.ToggleInvertPitch(); Build(); }, .019f);
            SetButtonStyle(bInvert, Hex(R25Theme.Raised), Hex(SpeedControlsConfig.InvertPitch ? R25Theme.EmberHot : R25Theme.Text));
            bInvert.Help = "OFF: look, tilt or push the stick up to climb. ON: flipped, like a flight sim (push forward to dive). Also flips the ULTRALIGHT.";

            var bBank = AddButton(panel, "GLIDE BANK / STEER    " + SpeedControlsConfig.BankSourceLabel(), 0f, .242f, .92f, .052f,
                delegate { SpeedControlsConfig.CycleBankSource(1); Build(); }, .020f);
            SetButtonStyle(bBank, Hex(R25Theme.RaisedSelected), Hex(R25Theme.Text));

            var bAim = AddButton(panel, "AIM WITHOUT STEERING (TRIGGER HELD)    " + (SpeedControlsConfig.AimLockFlight ? "ON" : "OFF"), 0f, .182f, .92f, .048f,
                delegate { SpeedControlsConfig.ToggleAimLockFlight(); Build(); }, .019f);
            SetButtonStyle(bAim, Hex(R25Theme.Raised), Hex(SpeedControlsConfig.AimLockFlight ? R25Theme.Teal : R25Theme.Text));
            bAim.Help = "While a trigger is held in a glide, looking around no longer turns your flight path. Bank with your hands or the stick.";

            var bJet = AddButton(panel, "JETPACK BUTTON    " + SpeedControlsConfig.JetpackTriggerLabel(), 0f, .122f, .92f, .052f,
                delegate { SpeedControlsConfig.CycleJetpackTrigger(1); Build(); }, .020f);
            SetButtonStyle(bJet, Hex(R25Theme.RaisedSelected), Hex(R25Theme.Text));

            var bStreak = AddButton(panel, "KILLSTREAK TRIGGER    " + SpeedControlsConfig.KillstreakTriggerLabel(), 0f, .062f, .92f, .052f,
                delegate { SpeedControlsConfig.CycleKillstreakTrigger(1); Build(); }, .020f);
            SetButtonStyle(bStreak, Hex(R25Theme.RaisedSelected), Hex(R25Theme.EmberHot));

            var bTriple = AddButton(panel, "WARP    " + SpeedControlsConfig.BoostChargeTriggerLabel(), 0f, .002f, .92f, .052f,
                delegate { SpeedControlsConfig.CycleBoostChargeTrigger(1); Build(); }, .020f);
            SetButtonStyle(bTriple, Hex(R25Theme.RaisedSelected), Hex(R25Theme.EmberHot));

            // FPV Drone Killstreak Acro / Angle + Thumbsticks / Both-Grips Tilt controls!
            var bDroneMode = AddButton(panel, "FPV DRONE MODE    " + SpeedControlsConfig.DroneFlightModeLabel(), 0f, -.058f, .92f, .052f,
                delegate { SpeedControlsConfig.CycleDroneFlightMode(); Build(); }, .020f);
            SetButtonStyle(bDroneMode, Hex(R25Theme.RaisedSelected), Hex(R25Theme.Teal));

            var bDroneCtrl = AddButton(panel, "FPV DRONE CONTROLS    " + SpeedControlsConfig.DroneControlModeLabel(), 0f, -.118f, .92f, .052f,
                delegate { SpeedControlsConfig.CycleDroneControlMode(1); Build(); }, .020f);
            SetButtonStyle(bDroneCtrl, Hex(R25Theme.RaisedSelected), Hex(R25Theme.Teal));

            // Pitch & Bank sensitivity sliders
            AddGraphicsSlider(
                () => "GLIDE ANGLE SENSITIVITY    " + Mathf.RoundToInt(SpeedControlsConfig.PitchSensitivity * 100f) + "%",
                () => Mathf.InverseLerp(0.5f, 2.0f, SpeedControlsConfig.PitchSensitivity),
                f => { SpeedControlsConfig.PitchSensitivity = Mathf.Lerp(0.5f, 2.0f, f); RefreshSettingsRows(); },
                -.205f);

            AddGraphicsSlider(
                () => "BANK / TURN SENSITIVITY    " + Mathf.RoundToInt(SpeedControlsConfig.BankSensitivity * 100f) + "%",
                () => Mathf.InverseLerp(0.5f, 2.0f, SpeedControlsConfig.BankSensitivity),
                f => { SpeedControlsConfig.BankSensitivity = Mathf.Lerp(0.5f, 2.0f, f); RefreshSettingsRows(); },
                -.315f);

            AddButton(panel, "RESET CONTROLLER DEFAULTS", 0f, -.415f, .92f, .052f,
                delegate { SpeedControlsConfig.ApplyPreset(0); Build(); }, .021f);

            // Binding conflict check: any two actions that share a physical input in the same situation.
            string conflicts = SpeedControlsConfig.ConflictSummary(Settings.GripSprint);
            if (conflicts.Length > 0)
                Text(panel, conflicts, new Vector3(0f, -.495f, -.025f), .0175f, 1.16f, Hex(R25Theme.DangerText));
            else
                Text(panel, "No button conflicts. Killstreak: empty hand to your ear, squeeze grip. Triple boost: flick the right stick up.",
                    new Vector3(0f, -.495f, -.025f), .0165f, 1.16f, Hex(R25Theme.TextDim));

            RefreshSettingsRows();
            AddButton(panel, "BACK TO SETTINGS", 0f, -.615f, .92f, .076f,
                delegate { settingsPage = -1; Build(); }, .025f);
        }
    }
}
#endif
