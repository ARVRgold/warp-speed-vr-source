#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.SkyRoads;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        public SpeedSkyRoads SkyRoads { get; private set; }
        public SpeedBoostSystem SpeedBoosts { get; private set; }
        public SpeedAudioPlayer SpeedAudio { get; private set; }
        public SpeedVoice Voices { get; private set; }
        public SpeedHeat Heat { get; private set; }
        public SpeedLoud Loud { get; private set; }
        public SpeedHudOverlay SpeedHud { get; private set; }
        public SpeedFlightIndicators FlightIndicators { get; private set; }
        public SpeedKillstreakManager Killstreaks { get; private set; }
        public SpeedGliderVisuals Gliders { get; private set; }

        void InitializeSpeedSystems()
        {
            SpeedModifierBus.ResetMatch();

            SpeedAudio = new GameObject("SPEED audio player").AddComponent<SpeedAudioPlayer>();
            SpeedAudio.transform.SetParent(transform, false);
            Voices = new GameObject("SPEED voices").AddComponent<SpeedVoice>(); Voices.transform.SetParent(transform, false);
            if (UI != null) SpeedAudio.MasterVolume = Voices.MasterVolume = UI.Settings.SfxVolume;
            if (Rig != null && Rig.Head != null) SpeedAudio.Initialize(Rig.Head.transform);
            SpeedAudio.Preload(
                "boost_pad", "boost_ring", "boost_pickup", "heat_step", "heat_full", "warp_go", "warp_end", "warp_ram", "skyroad_harden",
                "again", "respawn_drop", "sticker_slap", "locked_thunk", "groove_lock", "warp_smash", "glider_open", "glider_fold", "momentum_hit", "track_surge", "jump_pad",
                "killstreak_ready", "uav_launch", "uav_ping",
                "fpv_launch", "fpv_explode", "ground_drone_deploy", "ground_drone_fire");

            SkyRoads = new GameObject("SPEED banked sky roadways").AddComponent<SpeedSkyRoads>();
            SkyRoads.transform.SetParent(transform, false);
            if (Rig != null) SkyRoads.Initialize(Rig);

            Heat = new GameObject("HEAT and WARP").AddComponent<SpeedHeat>();
            Heat.transform.SetParent(transform, false);
            Heat.Initialize(Rig);

            Loud = new GameObject("LOUD RULES").AddComponent<SpeedLoud>(); Loud.transform.SetParent(transform, false); Loud.Initialize(Rig);

            SpeedBoosts = new GameObject("SPEED boost pads, rings and pickups").AddComponent<SpeedBoostSystem>();
            SpeedBoosts.transform.SetParent(transform, false);
            if (Rig != null && Map != null)
            {
                SpeedBoosts.Initialize(Rig, Map.transform, Map.MapId);
                SpeedBoosts.CollectionEnabled = false;
            }

            Killstreaks = new GameObject("SPEED killstreaks (UAV, Ground Drone, FPV)").AddComponent<SpeedKillstreakManager>();
            Killstreaks.transform.SetParent(transform, false);
            if (Rig != null && Map != null)
                Killstreaks.Initialize(Rig, R26BotRuntime.Active, Map.transform);

            SpeedHud = new GameObject("SPEED VR HUD and speed lines").AddComponent<SpeedHudOverlay>();
            SpeedHud.transform.SetParent(transform, false);
            if (Rig != null)
            {
                SpeedHud.Initialize(Rig, UI);
                SpeedHud.Visible = false;
            }

            FlightIndicators = new GameObject("SPEED diegetic flight indicators").AddComponent<SpeedFlightIndicators>();
            FlightIndicators.transform.SetParent(transform, false);
            if (Rig != null)
            {
                FlightIndicators.Initialize(Rig);
                FlightIndicators.Visible = false;
            }

            Gliders = new GameObject("SPEED punk delta-wing gliders").AddComponent<SpeedGliderVisuals>();
            Gliders.transform.SetParent(transform, false);
            if (Rig != null)
            {
                Gliders.Initialize(Rig);
                Gliders.Visible = false;
            }
        }

        void OnSpeedMapLoaded(string mapId)
        {
            SpeedModifierBus.ResetMatch();
            if (SkyRoads != null) SkyRoads.ResetRoads();
            if (SpeedBoosts != null && Map != null)
            {
                SpeedBoosts.OnMapLoaded(Map.transform, mapId);
                SpeedBoosts.CollectionEnabled = false;
            }
            if (Killstreaks != null && Map != null)
                Killstreaks.OnMapLoaded(Map.transform);
            if (Gliders != null) Gliders.ResetGliders();
            if (SpeedAudio != null) SpeedAudio.StopAllLoops();
        }

        void StepSpeedSystems(float dt, bool hardware, bool blocked)
        {
            bool livePlay = Ready && roundStarted && !switchingMap && !blocked && (Lobby == null || !Lobby.Visible);
            bool alive = Gameplay != null && Gameplay.Health > 0f;
            SpeedModifierBus.LocalTeam = ActualMatchRules != null && ActualMatchRules.Teams > 0 ? LocalMatchTeam : -1;

            bool showOverlay = Ready && roundStarted && !switchingMap && (Lobby == null || !Lobby.Visible) && !SpeedColdOpen.On;
            if (SpeedHud != null)
                SpeedHud.Visible = showOverlay;
            if (FlightIndicators != null)
                FlightIndicators.Visible = showOverlay;

            // F1: LAN rounds score on the host and replicate rows; feed this player's kills/deaths to the bus.
            var lobby = LanSession != null ? LanSession.Lobby : null;
            StepLanKillBridge(lobby);
            if (Killstreaks != null)
                Killstreaks.NetworkUnavailable = lobby != null &&
                    (lobby.State == R24LanLobbyState.Connected || lobby.State == R24LanLobbyState.Connecting);
            // Item 13: sky roads stop bullets offline only (they are not networked; see SpeedSkyRoads.Networked).
            if (SkyRoads != null)
                SkyRoads.Networked = lobby != null && lobby.State != R24LanLobbyState.Offline;
            // Review: the UAV tow bar is a local collider; on a LAN host it would block guests' tracking and bot shots they cannot see.
            if (Killstreaks != null)
                Killstreaks.LanActive = lobby != null && lobby.State != R24LanLobbyState.Offline;

            if (Loud != null) Loud.Step(dt, MatchActive && !switchingMap ? ActualMatchRules : null, Map, livePlay && alive);
            if (Heat != null)
            {
                SpeedHeat.Racing = Heist != null;
                bool heats = Pit == null || Pit.Stage != null && Pit.Stage.Run != null && Pit.Stage.Run.Script is Ashfall.Integration.Playable.Speed.Pit.Floors.OnAir first && first.Heats; // level 0 teaches HEAT and WARP in one lap
                Heat.Step(dt, livePlay && alive && heats, heats && Ready && roundStarted && !switchingMap && (Lobby == null || !Lobby.Visible));
            }
            if (livePlay && alive) FlightLog.Step(dt, Rig); else FlightLog.Cut();
            SpeedRoomPlay.Step(this, dt, MatchActive && !switchingMap, livePlay && alive);
            SpeedRoomRoads.Step(this, dt);
            SpeedRush.Step(this, dt, MatchActive && !switchingMap);
            SpeedStorm.Step(this, dt, MatchActive && !switchingMap, livePlay && alive);
            SpeedPlant.Step(this, dt, MatchActive && !switchingMap, livePlay);
            SpeedMoon.Step(this, dt, MatchActive && !switchingMap, livePlay);
            SpeedBootleg.Step(this, dt, MatchActive && !switchingMap, livePlay && alive, 1 - ControlWeaponHand);
            if (SpeedShow.Current != null && MatchActive) SpeedShow.Current.Step(dt, livePlay && alive);
            if (SpeedBoosts != null)
            {
                SpeedBoosts.CollectionEnabled = Heist == null && Pit == null && livePlay && alive;
                // F1: right-stick-up Triple charge must not fire while the right stick zooms the AWP scope,
                // steers the weapon wheel or picks a team mark.
                SpeedBoosts.TurnStickBusy = (Gameplay != null && Gameplay.AwpScopeActive) ||
                    (WeaponWheel != null && WeaponWheel.Active) || (TeamMarks != null && TeamMarks.InputHeld) ||
                    BackpackOpen || PageBlocksGameplay || SpeedControlsConfig.PitchSource == SpeedPitchSource.RightStickY;
                SpeedBoosts.Step(dt);
            }

            if (SkyRoads != null && livePlay && alive)
                SkyRoads.Step(dt, R26BotRuntime.Active);

            // Warp Speed playtest 1: "if you die, your FPV drone dies too". Step may be skipped while dead (blocked), so
            // a drone in flight would freeze with the sticks still parked on it; end it here instead (a pause keeps it).
            if (Killstreaks != null && (!alive || !roundStarted || switchingMap))
                Killstreaks.EndFpvFlight();
            if (Killstreaks != null && livePlay && Pit == null && Heist == null)
            {
                Killstreaks.LeftGunHandFree = GunOnlyHand(0);
                Killstreaks.RightGunHandFree = GunOnlyHand(1);
                Killstreaks.Step(dt);
            }
            else if (Killstreaks != null && !alive)
                Killstreaks.StepDead(dt);

            if (Gliders != null)
            {
                Gliders.Visible = showOverlay;
                Gliders.Step(dt, R26BotRuntime.Active);
            }
        }

        // Warp Speed playtest 1: a hand that holds only its gun may also make the grip-at-ear killstreak gesture.
        // Grenades, food, paddles, the weapon wheel, team marks and the backpack keep the hand busy.
        bool GunOnlyHand(int hand)
        {
            if (Gameplay == null || !(hand == 0 ? Gameplay.LeftHandHeld : Gameplay.RightHandHeld)) return false;
            if (PaddleHands || BackpackOpen || (WeaponWheel != null && WeaponWheel.Active) || (TeamMarks != null && TeamMarks.InputHeld))
                return false;
            if (Consumables != null && (hand == 0 ? Consumables.LeftOccupied : Consumables.RightOccupied)) return false;
            return Explosives == null || !(hand == 0 ? Explosives.LeftOccupied : Explosives.RightOccupied);
        }

        // F2: while the FPV drone is piloted, both triggers belong to the drone (grip-tilt throttle), never to the gun or
        // to building. When the flight ends they stay blocked until both triggers are let go, so a throttle still squeezed
        // at detonation does not turn into a burst of gunfire.
        bool fpvTriggerHold;
        /// <summary>This hand holds the BOOTLEG tape.</summary>
        bool TapeHand(int hand) { return SpeedBootleg.InHand(hand) || Pit != null && Pit.HandBusy(hand); }
        bool FpvTriggersBlocked(float left, float right)
        {
            if (SpeedModifierBus.FpvControlActive) { fpvTriggerHold = true; return true; }
            if (fpvTriggerHold && !(left > .2f) && !(right > .2f)) fpvTriggerHold = false;
            return fpvTriggerHold;
        }

        // F1: LAN kill loop. LAN rounds score kills on the host (R24LanLobby.ApplyCombatDamageAt) and replicate
        // score rows to every peer. The offline scorer that raises SpeedModifierBus kill/death events does not
        // exist in LAN, so killstreaks, HEAT and their death resets never fired. This bridge turns increases
        // in this player's replicated Kills/Deaths into the same bus events, for hosts and guests alike.
        // A new actor or a drop (new round, rejoin) only re-baselines; it never raises events.
        string lanScoreActor;
        int lanScoreKills = -1, lanScoreDeaths = -1;
        void StepLanKillBridge(R24LanLobby lobby)
        {
            R24LanScoreRow row = null;
            if (lobby == null || localMatchScores != null ||
                (lobby.State != R24LanLobbyState.Hosting && lobby.State != R24LanLobbyState.Connected) ||
                !lobby.TryReadScore(lobby.OwnActor, out row) || row == null)
            {
                lanScoreActor = null;
                lanScoreKills = lanScoreDeaths = -1;
                return;
            }
            if (!string.Equals(lanScoreActor, row.Actor, System.StringComparison.Ordinal) ||
                row.Kills < lanScoreKills || row.Deaths < lanScoreDeaths)
            {
                lanScoreActor = row.Actor;
                lanScoreKills = row.Kills;
                lanScoreDeaths = row.Deaths;
                return;
            }
            if (row.Kills > lanScoreKills)
            {
                Vector3 at = Rig != null ? Rig.transform.position : Vector3.zero;
                int gained = Mathf.Min(row.Kills - lanScoreKills, 8);
                for (int i = 0; i < gained; i++)
                    SpeedModifierBus.RaiseKillConfirmed("player", "lan", at, false);
            }
            if (row.Deaths > lanScoreDeaths)
                SpeedModifierBus.RaisePlayerDeath("player");
            lanScoreKills = row.Kills;
            lanScoreDeaths = row.Deaths;
        }

        void ResetSpeedSystems(bool fullMatchReset)
        {
            if (fullMatchReset) SpeedModifierBus.ResetMatch();
            if (SkyRoads != null) SkyRoads.ResetRoads();
            if (SpeedBoosts != null) SpeedBoosts.ResetState(fullMatchReset);
            if (Gliders != null) Gliders.ResetGliders();
            if (SpeedAudio != null) SpeedAudio.StopAllLoops();
        }

        void DisposeSpeedSystems()
        {
            SpeedModifierBus.ResetMatch();
            if (SpeedAudio != null) SpeedAudio.StopAllLoops();
        }
    }
}
#endif
