using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    public enum SpeedBoostKind
    {
        None = 0,
        NitroCanister = 1,
        PhantomOverdrive = 2,
        ShockSurge = 3,
        TripleCharge = 4,
        BoostPad = 5,
        SkyRing = 6,
        TrackSurge = 8,
    }

    public enum SpeedKillstreakKind
    {
        None = 0,
        Uav = 1,
        GroundDrone = 2,
        FpvDrone = 3,
    }

    public struct SpeedTargetInfo
    {
        public int BotIndex;
        public string Id;
        public int Team;
        public Vector3 Position;
        public Vector3 HeadPosition;
        public Vector3 Velocity;
        public bool Alive;
    }

    public struct SpeedTrailSample
    {
        public int EmitterId;
        public int Team;
        public int PatternId;
        public Color PrimaryColor;
        public Color AccentColor;
        public Vector3 Feet;
        public Vector3 LeftHand;
        public Vector3 RightHand;
        public Vector3 Velocity;
        public bool Flying;
        /// <summary>Longer pieces, so the same slots hold a longer road (0: normal).</summary>
        public float Stretch;
        /// <summary>What the road is made of (SpeedSkyRoads.RoadKind) and how it glows, 0 to 1.</summary>
        public int Kind; public float Glow;
        /// <summary>A bike's road, or somebody who falls: no glider over it. Glider: which one it is, when we know.</summary>
        public bool NoWing; public string Glider;
        /// <summary>Whose stickers are on the wing: bit 0 TREBLE to bit 4 REED.</summary>
        public int Stickers;
        /// <summary>Degrees of a spin out in a race (0.5.6), 0: none.</summary>
        public float Spin;
    }

    /// <summary>
    /// Shared lightweight event & state bus connecting SPEED's flight physics,
    /// banked sky roadways, Mario Kart boost systems, COD-style killstreaks, bots, audio, and HUD.
    /// </summary>
    public static class SpeedModifierBus
    {
        // Flight & speed modifiers (written by SpeedBoostSystem, read by FlightMachine/R23VRRig/R23VRActivities)
        public static float SpeedMultiplier = 1f;
        public static float FlightThrustBonus = 0f;
        public static float FlightMaxSpeedBonus = 0f;
        public static float DragScale = 1f;

        // Telemetry (written by Flight/Rig, read by HUD/SkyRoads/Audio)
        public static float AirSpeedMps = 0f;
        public static float PitchAngleDeg = 0f;
        public static float FlightBankDeg = 0f;
        public static float FlightVerticalSpeedMps = 0f;
        public static bool IsGliding = false;
        public static float ControllerSpanMeters = 1.2f;

        // Sky-track & momentum (written by R23VRRig, read by SpeedBoostSystem / bot combat / melee)
        public static bool OnSkyTrack = false;
        /// <summary>Local player's active team index (-1 in FFA) for team-colored trails & indicators.</summary>
        public static int LocalTeam = 0;
        /// <summary>Player-dealt damage scale from current speed: 1.0x at walking pace up to 2.0x at 34+ m/s.</summary>
        public static float MomentumDamageMultiplier = 1f;

        // Boost HUD state (written by SpeedBoostSystem, read by SpeedHudOverlay)
        public static float ActiveBoostRemaining = 0f;
        public static float ActiveBoostDuration = 1f;
        public static SpeedBoostKind ActiveBoostKind = SpeedBoostKind.None;
        public static string ActiveBoostLabel = string.Empty;
        public static int BoostCharges = 0;

        // Killstreak HUD & world state (written by SpeedKillstreakManager / UAV, read by TacticalMap & HUD)
        public static bool UavActive = false;
        public static float UavRemaining = 0f;
        public static int CurrentKillstreak = 0;
        public static SpeedKillstreakKind ReadyKillstreak = SpeedKillstreakKind.None;
        public static string ReadyKillstreakLabel = string.Empty;
        public static string ActiveKillstreakLabel = string.Empty;
        public static bool FpvControlActive = false;

        // Events
        public static event Action<Vector3, float> OnVelocityImpulseRequested;
        public static event Action<string, string, Vector3, bool> OnKillConfirmed;
        public static event Action<string> OnPlayerDeath;
        public static event Action<string, Vector3, float> OnSpeedSfxRequested;
        public static event Action OnMatchReset;

        public static void RaiseVelocityImpulse(Vector3 direction, float speedDelta)
        {
            OnVelocityImpulseRequested?.Invoke(direction, speedDelta);
        }

        public static void RaiseKillConfirmed(string killerId, string victimId, Vector3 victimPos, bool isHeadshot)
        {
            OnKillConfirmed?.Invoke(killerId, victimId, victimPos, isHeadshot);
        }

        public static void RaisePlayerDeath(string victimId)
        {
            OnPlayerDeath?.Invoke(victimId);
        }

        public static void RaiseSfx(string clipName, Vector3 worldPos, float volume = 1f)
        {
            if (SpeedRoomStage.Rolling) SpeedRoomStage.Sound(clipName, worldPos, volume);
            OnSpeedSfxRequested?.Invoke(clipName, worldPos, volume);
        }

        public static void ResetMatch()
        {
            SpeedMultiplier = 1f;
            FlightThrustBonus = 0f;
            FlightMaxSpeedBonus = 0f;
            DragScale = 1f;
            AirSpeedMps = 0f;
            PitchAngleDeg = 0f;
            IsGliding = false;
            OnSkyTrack = false;
            MomentumDamageMultiplier = 1f;
            ActiveBoostRemaining = 0f;
            ActiveBoostDuration = 1f;
            ActiveBoostKind = SpeedBoostKind.None;
            ActiveBoostLabel = string.Empty;
            BoostCharges = 0;
            UavActive = false;
            UavRemaining = 0f;
            CurrentKillstreak = 0;
            ReadyKillstreak = SpeedKillstreakKind.None;
            ReadyKillstreakLabel = string.Empty;
            ActiveKillstreakLabel = string.Empty;
            FpvControlActive = false;
            OnMatchReset?.Invoke();
        }
    }
}
