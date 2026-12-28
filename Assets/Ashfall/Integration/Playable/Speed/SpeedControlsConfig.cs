#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    public enum SpeedFlightTrigger
    {
        TPoseOrY = 0,
        TPoseOnly = 1,
        HoldY = 2,
        TapYToggle = 3,
        HoldOffHandGrip = 4,
        HoldJump = 5,
        LeftStickClickToggle = 6,
        AutoGlideInAir = 7,
    }

    public enum SpeedPitchSource
    {
        HeadPitch = 0,
        LeftHandPitch = 1,
        RightHandPitch = 2,
        BothHandsPitch = 3,
        LeftStickY = 4,
        RightStickY = 5,
        HeadAndHandsBlend = 6,
    }

    public enum SpeedBankSource
    {
        HandsAndStick = 0,
        HandsTiltOnly = 1,
        HeadRoll = 2,
        LeftStickX = 3,
        RightStickX = 4,
    }

    public enum SpeedJetpackTrigger
    {
        JumpButton = 0,
        HoldOffHandGrip = 1,
        HoldSecondary = 2,
        LeftStickClick = 3,
        RightStickClick = 4,
    }

    public enum SpeedKillstreakTrigger
    {
        LeftStickClick = 0,
        RightStickClick = 1,
        DoubleTapY = 2,
        DoubleTapB = 3,
        GripPlusLeftClick = 4,
        Off = 5,
        /// <summary>Default since F1: put an empty hand beside your ear and squeeze its grip ("call it in").
        /// Uses no button that sprint, jump, jetpack, fly, reload, the weapon wheel or team marks already own.</summary>
        HandToEarGrip = 6,
    }

    /// <summary>How WARP (and a stored Triple boost charge) is set off.</summary>
    public enum SpeedBoostChargeTrigger
    {
        /// <summary>Default until 0.4.0: flick the turn (right) stick straight up.</summary>
        TurnStickUp = 0,
        OffHandStickDoubleClick = 1,
        EmptyOffHandGripTrigger = 2,
        Off = 3,
        /// <summary>Default since 0.4.1: squeeze both grips and hold them for a moment. The stick flick works as well.</summary>
        BothGrips = 4,
    }

    public enum SpeedDroneFlightMode
    {
        Angle = 0,
        Acro = 1,
    }

    public enum SpeedDroneControlMode
    {
        Either = 0,
        Thumbsticks = 1,
        BothGripsTilt = 2,
    }

    /// <summary>
    /// Persistent, highly customizable VR controller mapping for SPEED flight, glide pitch/angle,
    /// banking, jetpack, and killstreak activation. Saved in PlayerPrefs and applied live.
    /// </summary>
    public static class SpeedControlsConfig
    {
        const string KFlight = "speed.ctrl.flight";
        const string KPitch = "speed.ctrl.pitch";
        const string KInvert = "speed.ctrl.invert_pitch";
        const string KPitchSens = "speed.ctrl.pitch_sens";
        const string KBank = "speed.ctrl.bank";
        const string KBankSens = "speed.ctrl.bank_sens";
        const string KJet = "speed.ctrl.jetpack";
        const string KStreak = "speed.ctrl.killstreak";
        const string KDroneMode = "speed.ctrl.drone_mode";
        const string KDroneCtrl = "speed.ctrl.drone_ctrl";
        const string KCharge = "speed.ctrl.triple";
        const string KAimLock = "speed.ctrl.aim_lock";
        const string KVersion = "speed.ctrl.version";
        // Version 2 (F1 fix pass): killstreak deploy moved off the stick clicks that sprint and reload own.
        // Version 3 (2026-12-09 playtest): stick glide angle is un-inverted (push up = climb), so every saved INVERT is reset to OFF.
        // Version 4 (0.4.1, playtest of 2026-12-24: "I flicked the right stick up like ten times"): WARP is both grips; a saved stick flick moves along.
        const int CurrentVersion = 4;

        static bool loaded;
        static SpeedFlightTrigger flightTrigger = SpeedFlightTrigger.TPoseOrY;
        static SpeedPitchSource pitchSource = SpeedPitchSource.HeadPitch;
        static bool invertPitch;
        static float pitchSensitivity = 1f;
        static SpeedBankSource bankSource = SpeedBankSource.HandsAndStick;
        static float bankSensitivity = 1f;
        static SpeedJetpackTrigger jetpackTrigger = SpeedJetpackTrigger.JumpButton;
        static SpeedKillstreakTrigger killstreakTrigger = SpeedKillstreakTrigger.HandToEarGrip;
        static SpeedBoostChargeTrigger chargeTrigger = SpeedBoostChargeTrigger.BothGrips;
        static bool aimLockFlight = true;
        static int revision;
        static SpeedDroneFlightMode droneFlightMode = SpeedDroneFlightMode.Angle;
        static SpeedDroneControlMode droneControlMode = SpeedDroneControlMode.Either;

        public static SpeedFlightTrigger FlightTrigger { get { Load(); return flightTrigger; } set { Load(); flightTrigger = value; Save(); } }
        public static SpeedPitchSource PitchSource { get { Load(); return pitchSource; } set { Load(); pitchSource = value; Save(); } }
        public static bool InvertPitch { get { Load(); return invertPitch; } set { Load(); invertPitch = value; Save(); } }
        public static float PitchSensitivity { get { Load(); return pitchSensitivity; } set { Load(); pitchSensitivity = Mathf.Clamp(value, 0.5f, 2.0f); Save(); } }
        public static SpeedBankSource BankSource { get { Load(); return bankSource; } set { Load(); bankSource = value; Save(); } }
        public static float BankSensitivity { get { Load(); return bankSensitivity; } set { Load(); bankSensitivity = Mathf.Clamp(value, 0.5f, 2.0f); Save(); } }
        public static SpeedJetpackTrigger JetpackTrigger { get { Load(); return jetpackTrigger; } set { Load(); jetpackTrigger = value; Save(); } }
        public static SpeedKillstreakTrigger KillstreakTrigger { get { Load(); return killstreakTrigger; } set { Load(); killstreakTrigger = value; Save(); } }
        public static SpeedDroneFlightMode DroneFlightMode { get { Load(); return droneFlightMode; } set { Load(); droneFlightMode = value; Save(); } }
        public static SpeedDroneControlMode DroneControlMode { get { Load(); return droneControlMode; } set { Load(); droneControlMode = value; Save(); } }
        public static SpeedBoostChargeTrigger BoostChargeTrigger { get { Load(); return chargeTrigger; } set { Load(); chargeTrigger = value; Save(); } }
        /// <summary>While a trigger is held in a glide, head-look no longer yaws the flight path (and HEAD ROLL bank is held level).</summary>
        public static bool AimLockFlight { get { Load(); return aimLockFlight; } set { Load(); aimLockFlight = value; Save(); } }
        /// <summary>Bumps on every change, so cached prompt strings know when to rebuild.</summary>
        public static int Revision { get { Load(); return revision; } }

        /// <summary>0.5.4: the jump button and a click of the left stick both start the jetpack, as long as nothing else sits on that click.</summary>
        public static bool StickJets => JetpackTrigger == SpeedJetpackTrigger.JumpButton && FlightTrigger != SpeedFlightTrigger.LeftStickClickToggle && KillstreakTrigger != SpeedKillstreakTrigger.LeftStickClick &&
            KillstreakTrigger != SpeedKillstreakTrigger.GripPlusLeftClick && BoostChargeTrigger != SpeedBoostChargeTrigger.OffHandStickDoubleClick;

        public static bool AllowsTPoseFlight => FlightTrigger == SpeedFlightTrigger.TPoseOrY || FlightTrigger == SpeedFlightTrigger.TPoseOnly;

        public static void CycleFlightTrigger(int dir = 1) => FlightTrigger = (SpeedFlightTrigger)(((int)FlightTrigger + (dir < 0 ? -1 : 1) + 8) % 8);
        public static void CyclePitchSource(int dir = 1) => PitchSource = (SpeedPitchSource)(((int)PitchSource + (dir < 0 ? -1 : 1) + 7) % 7);
        public static void ToggleInvertPitch() => InvertPitch = !InvertPitch;
        public static void CycleBankSource(int dir = 1) => BankSource = (SpeedBankSource)(((int)BankSource + (dir < 0 ? -1 : 1) + 5) % 5);
        public static void CycleJetpackTrigger(int dir = 1) => JetpackTrigger = (SpeedJetpackTrigger)(((int)JetpackTrigger + (dir < 0 ? -1 : 1) + 5) % 5);
        public static void CycleKillstreakTrigger(int dir = 1) => KillstreakTrigger = (SpeedKillstreakTrigger)(((int)KillstreakTrigger + (dir < 0 ? -1 : 1) + 7) % 7);
        public static void CycleBoostChargeTrigger(int dir = 1) => BoostChargeTrigger = (SpeedBoostChargeTrigger)(((int)BoostChargeTrigger + (dir < 0 ? -1 : 1) + 5) % 5);
        public static void ToggleAimLockFlight() => AimLockFlight = !AimLockFlight;
        public static void CycleDroneFlightMode() => DroneFlightMode = DroneFlightMode == SpeedDroneFlightMode.Angle ? SpeedDroneFlightMode.Acro : SpeedDroneFlightMode.Angle;
        public static void CycleDroneControlMode(int dir = 1) => DroneControlMode = (SpeedDroneControlMode)(((int)DroneControlMode + (dir < 0 ? -1 : 1) + 3) % 3);

        public static void ApplyPreset(int index)
        {
            Load();
            switch (index)
            {
                case 1: // One-hand pilot
                    flightTrigger = SpeedFlightTrigger.TapYToggle;
                    pitchSource = SpeedPitchSource.LeftHandPitch;
                    invertPitch = false;
                    pitchSensitivity = 1.15f;
                    bankSource = SpeedBankSource.LeftStickX;
                    bankSensitivity = 1.1f;
                    jetpackTrigger = SpeedJetpackTrigger.JumpButton;
                    killstreakTrigger = SpeedKillstreakTrigger.HandToEarGrip;
                    chargeTrigger = SpeedBoostChargeTrigger.BothGrips;
                    break;
                case 2: // Stick pilot
                    flightTrigger = SpeedFlightTrigger.TapYToggle;
                    pitchSource = SpeedPitchSource.LeftStickY;
                    invertPitch = false;
                    pitchSensitivity = 1.0f;
                    bankSource = SpeedBankSource.LeftStickX;
                    bankSensitivity = 1.0f;
                    // Was HOLD OFF-HAND GRIP, which also grabs walls mid-air (climb). Jump button keeps grips free.
                    jetpackTrigger = SpeedJetpackTrigger.JumpButton;
                    killstreakTrigger = SpeedKillstreakTrigger.HandToEarGrip;
                    chargeTrigger = SpeedBoostChargeTrigger.BothGrips;
                    break;
                case 3: // Pro wing
                    flightTrigger = SpeedFlightTrigger.TPoseOnly;
                    pitchSource = SpeedPitchSource.BothHandsPitch;
                    invertPitch = false;
                    pitchSensitivity = 1.1f;
                    bankSource = SpeedBankSource.HandsTiltOnly;
                    bankSensitivity = 1.15f;
                    jetpackTrigger = SpeedJetpackTrigger.JumpButton;
                    killstreakTrigger = SpeedKillstreakTrigger.HandToEarGrip;
                    chargeTrigger = SpeedBoostChargeTrigger.BothGrips;
                    break;
                default: // SPEED Default
                    flightTrigger = SpeedFlightTrigger.TPoseOrY;
                    pitchSource = SpeedPitchSource.HeadPitch;
                    invertPitch = false;
                    pitchSensitivity = 1.0f;
                    bankSource = SpeedBankSource.HandsAndStick;
                    bankSensitivity = 1.0f;
                    jetpackTrigger = SpeedJetpackTrigger.JumpButton;
                    killstreakTrigger = SpeedKillstreakTrigger.HandToEarGrip;
                    chargeTrigger = SpeedBoostChargeTrigger.BothGrips;
                    aimLockFlight = true;
                    break;
            }
            Save();
        }

        public static string FlightTriggerLabel()
        {
            switch (FlightTrigger)
            {
                case SpeedFlightTrigger.TPoseOnly: return "T-POSE ARMS ONLY";
                case SpeedFlightTrigger.HoldY: return "HOLD Y (OFF-HAND)";
                case SpeedFlightTrigger.TapYToggle: return "TAP Y (TOGGLE)";
                case SpeedFlightTrigger.HoldOffHandGrip: return "HOLD OFF-HAND GRIP";
                case SpeedFlightTrigger.HoldJump: return "HOLD JUMP (A / X)";
                case SpeedFlightTrigger.LeftStickClickToggle: return "L-STICK CLICK (TOGGLE)";
                case SpeedFlightTrigger.AutoGlideInAir: return "AUTO-GLIDE IN AIR";
                default: return "T-POSE OR Y BUTTON";
            }
        }

        public static string PitchSourceLabel()
        {
            switch (PitchSource)
            {
                case SpeedPitchSource.LeftHandPitch: return "LEFT HAND PITCH";
                case SpeedPitchSource.RightHandPitch: return "RIGHT HAND PITCH";
                case SpeedPitchSource.BothHandsPitch: return "BOTH HANDS PITCH";
                case SpeedPitchSource.LeftStickY: return "LEFT STICK Y";
                case SpeedPitchSource.RightStickY: return "RIGHT STICK Y";
                case SpeedPitchSource.HeadAndHandsBlend: return "HEAD + HANDS BLEND";
                default: return "HEAD PITCH (LOOK)";
            }
        }

        public static string BankSourceLabel()
        {
            switch (BankSource)
            {
                case SpeedBankSource.HandsTiltOnly: return "HANDS TILT ONLY";
                case SpeedBankSource.HeadRoll: return "HEAD ROLL";
                case SpeedBankSource.LeftStickX: return "LEFT STICK X";
                case SpeedBankSource.RightStickX: return "RIGHT STICK X";
                default: return "HANDS + STICK";
            }
        }

        /// <summary>The button by its letter (0.5.5: "Why isn't there a setting for Jetpack by pressing X?"; the row said JUMP BUTTON). It sits under the thumb of the hand that does not shoot.</summary>
        public static string JetpackTriggerLabel(bool right = true)
        {
            switch (JetpackTrigger)
            {
                case SpeedJetpackTrigger.HoldOffHandGrip: return right ? "HOLD LEFT GRIP" : "HOLD RIGHT GRIP";
                case SpeedJetpackTrigger.HoldSecondary: return "HOLD Y / B";
                case SpeedJetpackTrigger.LeftStickClick: return "L-STICK CLICK";
                case SpeedJetpackTrigger.RightStickClick: return "R-STICK CLICK";
                default: return (right ? "HOLD X" : "HOLD A") + (StickJets ? " OR L-STICK CLICK" : "");
            }
        }

        public static string KillstreakTriggerLabel()
        {
            switch (KillstreakTrigger)
            {
                case SpeedKillstreakTrigger.RightStickClick: return "R-STICK CLICK";
                case SpeedKillstreakTrigger.DoubleTapY: return "DOUBLE-TAP Y";
                case SpeedKillstreakTrigger.DoubleTapB: return "DOUBLE-TAP B";
                case SpeedKillstreakTrigger.GripPlusLeftClick: return "GRIP + L-CLICK";
                case SpeedKillstreakTrigger.HandToEarGrip: return "HAND TO EAR + GRIP";
                case SpeedKillstreakTrigger.Off: return "OFF";
                default: return "L-STICK CLICK";
            }
        }

        public static string KillstreakPromptTag()
        {
            switch (KillstreakTrigger)
            {
                case SpeedKillstreakTrigger.RightStickClick: return "R-STICK CLICK";
                case SpeedKillstreakTrigger.DoubleTapY: return "2x Y";
                case SpeedKillstreakTrigger.DoubleTapB: return "2x B";
                case SpeedKillstreakTrigger.GripPlusLeftClick: return "GRIP + L-CLICK";
                case SpeedKillstreakTrigger.HandToEarGrip: return "GRIP AT EAR";
                case SpeedKillstreakTrigger.Off: return "OFF";
                default: return "L-STICK CLICK";
            }
        }

        public static string BoostChargeTriggerLabel()
        {
            switch (BoostChargeTrigger)
            {
                case SpeedBoostChargeTrigger.OffHandStickDoubleClick: return "OFF-HAND STICK DOUBLE-CLICK";
                case SpeedBoostChargeTrigger.EmptyOffHandGripTrigger: return "EMPTY OFF-HAND GRIP + TRIGGER";
                case SpeedBoostChargeTrigger.Off: return "OFF";
                case SpeedBoostChargeTrigger.BothGrips: return "HOLD BOTH GRIPS";
                default: return "R-STICK FLICK UP";
            }
        }

        /// <summary>The WARP move in plain words, for the HUD.</summary>
        public static string WarpMove()
        {
            switch (BoostChargeTrigger)
            {
                case SpeedBoostChargeTrigger.OffHandStickDoubleClick: return "DOUBLE-CLICK THE FREE HAND'S STICK";
                case SpeedBoostChargeTrigger.EmptyOffHandGripTrigger: return "FREE HAND: GRIP AND TRIGGER";
                case SpeedBoostChargeTrigger.BothGrips: return "HOLD BOTH GRIPS";
                default: return "FLICK THE RIGHT STICK UP";
            }
        }

        public static string BoostChargePromptTag()
        {
            switch (BoostChargeTrigger)
            {
                case SpeedBoostChargeTrigger.OffHandStickDoubleClick: return "2x L-CLICK";
                case SpeedBoostChargeTrigger.EmptyOffHandGripTrigger: return "GRIP+TRIGGER";
                case SpeedBoostChargeTrigger.Off: return "OFF";
                case SpeedBoostChargeTrigger.BothGrips: return "BOTH GRIPS";
                default: return "R-STICK UP";
            }
        }

        // ---------------------------------------------------------------- binding conflicts

        [Flags]
        enum Pin
        {
            None = 0, LClick = 1, RClick = 2, Y = 4, B = 8, Jump = 16, OffGrip = 32, OffTrigger = 64,
            RStickY = 128, LStickY = 256, LStickX = 512, RStickX = 1024, GunTrigger = 2048,
        }
        // Ground-only and air-only actions may share a button (jump on the ground, jetpack in the air).
        const int Ground = 1, Air = 2, Anywhere = 3;
        static readonly Pin[] PinOrder = { Pin.LClick, Pin.RClick, Pin.Y, Pin.B, Pin.Jump, Pin.OffGrip, Pin.OffTrigger, Pin.RStickY, Pin.LStickY, Pin.LStickX, Pin.RStickX, Pin.GunTrigger };
        static readonly string[] PinNames = { "L-STICK CLICK", "R-STICK CLICK", "Y", "B", "JUMP BUTTON", "OFF-HAND GRIP", "OFF-HAND TRIGGER", "R-STICK UP/DOWN", "L-STICK UP/DOWN", "L-STICK LEFT/RIGHT", "R-STICK LEFT/RIGHT", "GUN-HAND TRIGGER" };
        static readonly string[] ActionNames = new string[14];
        static readonly Pin[] ActionPins = new Pin[14];
        static readonly int[] ActionContexts = new int[14];
        static readonly bool[] ActionFixed = new bool[14];
        static int cachedConflictRevision = -1, cachedConflictGrip = -1;
        static string cachedConflicts = string.Empty;
        static readonly System.Text.StringBuilder conflictText = new System.Text.StringBuilder(160);

        /// <summary>
        /// Human-readable list of actions that share a physical input in the same situation (ground, air or both),
        /// for the Controls page. Empty when the mapping is clean. Cached until a setting changes.
        /// </summary>
        public static string ConflictSummary(bool gripSprint)
        {
            Load(); if (jetpackTrigger == SpeedJetpackTrigger.HoldOffHandGrip) gripSprint = false; // sprint has moved to the stick then
            int grip = gripSprint ? 1 : 0;
            if (cachedConflictRevision == revision && cachedConflictGrip == grip) return cachedConflicts;
            cachedConflictRevision = revision; cachedConflictGrip = grip;
            int n = 0;
            // Fixed game bindings (not remappable here).
            Add(ref n, "SPRINT", gripSprint ? Pin.OffGrip : Pin.LClick, Ground, true);
            Add(ref n, "RELOAD", Pin.RClick, Anywhere, true);
            Add(ref n, "JUMP", Pin.Jump, Ground, true);
            Add(ref n, "TEAM MARKS", Pin.B, Anywhere, true);
            Add(ref n, "GRAB / CLIMB", Pin.OffGrip, Anywhere, true);
            Add(ref n, "BUILD", Pin.GunTrigger, Anywhere, true); Add(ref n, "MAP", Pin.OffTrigger, Anywhere, true);
            Add(ref n, "TURN", Pin.RStickX, Anywhere, true);
            // Remappable SPEED actions.
            Add(ref n, "FLY", FlightPins(flightTrigger), Air, false);
            Add(ref n, "JETPACK", JetPins(jetpackTrigger), Air, false);
            Add(ref n, "KILLSTREAK", StreakPins(killstreakTrigger), Anywhere, false);
            Add(ref n, "WARP", ChargePins(chargeTrigger), Anywhere, false);
            Add(ref n, "GLIDE ANGLE", pitchSource == SpeedPitchSource.RightStickY ? Pin.RStickY : pitchSource == SpeedPitchSource.LeftStickY ? Pin.LStickY : Pin.None, Air, false);
            Add(ref n, "GLIDE BANK", bankSource == SpeedBankSource.RightStickX ? Pin.RStickX : Pin.None, Air, false);
            conflictText.Length = 0;
            int lines = 0, hidden = 0;
            for (int a = 0; a < n; a++)
                for (int b = a + 1; b < n; b++)
                {
                    if (ActionFixed[a] && ActionFixed[b]) continue;
                    Pin shared = ActionPins[a] & ActionPins[b];
                    if (shared == Pin.None || (ActionContexts[a] & ActionContexts[b]) == 0) continue;
                    if (lines >= 3) { hidden++; continue; }
                    if (lines > 0) conflictText.Append('\n');
                    conflictText.Append("CONFLICT: ").Append(ActionNames[b]).Append(" + ").Append(ActionNames[a]).Append(" share ").Append(PinName(shared));
                    lines++;
                }
            if (hidden > 0) conflictText.Append("  (+").Append(hidden).Append(" more)");
            cachedConflicts = conflictText.ToString();
            return cachedConflicts;
        }

        static void Add(ref int n, string name, Pin pins, int context, bool isFixed)
        {
            ActionNames[n] = name; ActionPins[n] = pins; ActionContexts[n] = context; ActionFixed[n] = isFixed; n++;
        }

        static string PinName(Pin shared)
        {
            for (int i = 0; i < PinOrder.Length; i++) if ((shared & PinOrder[i]) != 0) return PinNames[i];
            return "a button";
        }

        static Pin FlightPins(SpeedFlightTrigger t)
        {
            switch (t)
            {
                case SpeedFlightTrigger.TPoseOrY: case SpeedFlightTrigger.HoldY: case SpeedFlightTrigger.TapYToggle: return Pin.Y;
                case SpeedFlightTrigger.HoldOffHandGrip: return Pin.OffGrip;
                case SpeedFlightTrigger.HoldJump: return Pin.Jump;
                case SpeedFlightTrigger.LeftStickClickToggle: return Pin.LClick;
                default: return Pin.None;
            }
        }

        static Pin JetPins(SpeedJetpackTrigger t)
        {
            switch (t)
            {
                case SpeedJetpackTrigger.HoldOffHandGrip: return Pin.OffGrip;
                case SpeedJetpackTrigger.HoldSecondary: return Pin.Y | Pin.B;
                case SpeedJetpackTrigger.LeftStickClick: return Pin.LClick;
                case SpeedJetpackTrigger.RightStickClick: return Pin.RClick;
                default: return Pin.Jump;
            }
        }

        static Pin StreakPins(SpeedKillstreakTrigger t)
        {
            switch (t)
            {
                case SpeedKillstreakTrigger.LeftStickClick: return Pin.LClick;
                case SpeedKillstreakTrigger.RightStickClick: return Pin.RClick;
                case SpeedKillstreakTrigger.DoubleTapY: return Pin.Y;
                case SpeedKillstreakTrigger.DoubleTapB: return Pin.B;
                case SpeedKillstreakTrigger.GripPlusLeftClick: return Pin.OffGrip | Pin.LClick;
                default: return Pin.None; // HandToEarGrip is a gesture zone, Off is nothing
            }
        }

        static Pin ChargePins(SpeedBoostChargeTrigger t)
        {
            switch (t)
            {
                case SpeedBoostChargeTrigger.TurnStickUp: return Pin.RStickY;
                case SpeedBoostChargeTrigger.OffHandStickDoubleClick: return Pin.LClick;
                case SpeedBoostChargeTrigger.EmptyOffHandGripTrigger: return Pin.OffGrip | Pin.OffTrigger;
                default: return Pin.None;
            }
        }

        public static string DroneFlightModeLabel() =>
            DroneFlightMode == SpeedDroneFlightMode.Acro ? "ACRO (FULL RATE)" : "ANGLE (AUTO-LEVEL)";

        public static string DroneControlModeLabel()
        {
            switch (DroneControlMode)
            {
                case SpeedDroneControlMode.Thumbsticks: return "THUMBSTICKS (MODE 2)";
                case SpeedDroneControlMode.BothGripsTilt: return "BOTH GRIPS + TILT";
                default: return "STICKS OR BOTH GRIPS";
            }
        }

        static void Load()
        {
            if (loaded) return;
            loaded = true;
            try
            {
                flightTrigger = (SpeedFlightTrigger)Mathf.Clamp(PlayerPrefs.GetInt(KFlight, 0), 0, 7);
                pitchSource = (SpeedPitchSource)Mathf.Clamp(PlayerPrefs.GetInt(KPitch, 0), 0, 6);
                invertPitch = PlayerPrefs.GetInt(KInvert, 0) != 0;
                pitchSensitivity = Mathf.Clamp(PlayerPrefs.GetFloat(KPitchSens, 1f), 0.5f, 2.0f);
                bankSource = (SpeedBankSource)Mathf.Clamp(PlayerPrefs.GetInt(KBank, 0), 0, 4);
                bankSensitivity = Mathf.Clamp(PlayerPrefs.GetFloat(KBankSens, 1f), 0.5f, 2.0f);
                jetpackTrigger = (SpeedJetpackTrigger)Mathf.Clamp(PlayerPrefs.GetInt(KJet, 0), 0, 4);
                killstreakTrigger = (SpeedKillstreakTrigger)Mathf.Clamp(PlayerPrefs.GetInt(KStreak, (int)SpeedKillstreakTrigger.HandToEarGrip), 0, 6);
                droneFlightMode = (SpeedDroneFlightMode)Mathf.Clamp(PlayerPrefs.GetInt(KDroneMode, 0), 0, 1);
                droneControlMode = (SpeedDroneControlMode)Mathf.Clamp(PlayerPrefs.GetInt(KDroneCtrl, 0), 0, 2);
                chargeTrigger = (SpeedBoostChargeTrigger)Mathf.Clamp(PlayerPrefs.GetInt(KCharge, (int)SpeedBoostChargeTrigger.BothGrips), 0, 4);
                aimLockFlight = PlayerPrefs.GetInt(KAimLock, 1) != 0;
                if (PlayerPrefs.GetInt(KVersion, 0) < CurrentVersion)
                {
                    // The old default (L-stick click) and the old presets (R-stick click) collide with sprint and reload.
                    if (killstreakTrigger == SpeedKillstreakTrigger.LeftStickClick || killstreakTrigger == SpeedKillstreakTrigger.RightStickClick)
                        killstreakTrigger = SpeedKillstreakTrigger.HandToEarGrip;
                    if (PlayerPrefs.GetInt(KVersion, 0) < 3) invertPitch = false;
                    if (chargeTrigger == SpeedBoostChargeTrigger.TurnStickUp) chargeTrigger = SpeedBoostChargeTrigger.BothGrips;
                    Save();
                }
            }
            catch (Exception) { }
        }

        static void Save()
        {
            try
            {
                PlayerPrefs.SetInt(KFlight, (int)flightTrigger);
                PlayerPrefs.SetInt(KPitch, (int)pitchSource);
                PlayerPrefs.SetInt(KInvert, invertPitch ? 1 : 0);
                PlayerPrefs.SetFloat(KPitchSens, pitchSensitivity);
                PlayerPrefs.SetInt(KBank, (int)bankSource);
                PlayerPrefs.SetFloat(KBankSens, bankSensitivity);
                PlayerPrefs.SetInt(KJet, (int)jetpackTrigger);
                PlayerPrefs.SetInt(KStreak, (int)killstreakTrigger);
                PlayerPrefs.SetInt(KDroneMode, (int)droneFlightMode);
                PlayerPrefs.SetInt(KDroneCtrl, (int)droneControlMode);
                PlayerPrefs.SetInt(KCharge, (int)chargeTrigger);
                PlayerPrefs.SetInt(KAimLock, aimLockFlight ? 1 : 0);
                PlayerPrefs.SetInt(KVersion, CurrentVersion);
                PlayerPrefs.Save();
            }
            catch (Exception) { }
            revision++;
        }
    }
}
#endif
