#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.World;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.Speed
{
    public sealed class SpeedKillstreakManager : MonoBehaviour
    {
        // 0.2.0 (FEEDBACK-b3 item 8): UAV moved from 2 to 3 kills ("a slightly later killstreak"); GROUND DRONE 4 and ULTRALIGHT 6 unchanged.
        static readonly int[] Thresholds = { 0, 3, 4, 6 };
        /// <summary>Kills needed for each ladder slot (index = <see cref="SpeedKillstreakKind"/>; slot 0 unused). The HUD reads this.</summary>
        public static int UnlockKills(int slot) { return slot > 0 && slot < Thresholds.Length ? Thresholds[slot] : 0; }
        public static int LadderLength { get { return Thresholds.Length; } }
        /// <summary>The progression catalog id of a ladder slot.</summary>
        public static string StreakUnlockId(int slot) { return slot == 1 ? "streak:uav" : slot == 2 ? "streak:ground_drone" : slot == 3 ? "streak:ultralight" : null; }
        // Warp Speed stream V: slot 3 (6 kills) is the ULTRALIGHT cockpit; it replaced the FPV drone (playtest-1 item 24).
        static readonly string[] Labels = { "", "UAV", "GROUND DRONE", "ULTRALIGHT" };
        readonly int[] earned = new int[Thresholds.Length];
        readonly List<SpeedTargetInfo> targets = new List<SpeedTargetInfo>(R26BotRuntime.MaximumBots);

        R23VRRig rig;
        R26BotRuntime bots;
        Transform arena;
        SpeedDroneVisuals visuals;
        SpeedUavDrone uav;
        SpeedGroundDrone ground;
        SpeedUltralight ultralight;
        AudioClip fpvBuzz;
        Coroutine buzzLoad;
        int kills;
        bool subscribed;
        bool clickHeld = true;
        bool tapButtonHeld;
        float lastTapTime = -10f;
        // F1: "grip at ear" deploy gesture, one tracker per hand.
        sealed class EarGrip { internal bool Armed, NeedRelease = true; internal float Held; }
        readonly EarGrip[] ear = { new EarGrip(), new EarGrip() };
        const float EarGripHoldSeconds = .12f;
        int earHand = -1;
        /// <summary>
        /// Warp Speed playtest 1: "grip at ear only works with the left hand". The gun hand was always "occupied", so a
        /// right-handed player could only call streaks with the left. Set each frame by R23PlayableLoop: true when that
        /// hand holds only its gun (no grenade, food, paddles, wheel or backpack). A gun hand's grip has no gun job,
        /// so it may make the gesture too (with its trigger released).
        /// </summary>
        public bool LeftGunHandFree, RightGunHandFree;
        // Cached HUD strings (no per-frame concatenation on Quest).
        SpeedKillstreakKind publishedReady = (SpeedKillstreakKind)(-1);
        int publishedRevision = -1;
        string readyLabel = string.Empty;

        /// <summary>
        /// F1: true for a LAN guest. Guests have no host message that applies killstreak damage, and their bot
        /// runtime holds no targets, so killstreaks are neither earned nor shown there (LAN hosts keep them:
        /// host drones hurt host bots through the lobby). Set by R23PlayableLoop each frame.
        /// </summary>
        public bool NetworkUnavailable
        {
            get => networkUnavailable;
            set
            {
                if (networkUnavailable == value) return;
                networkUnavailable = value;
                if (value) ResetMatch();
            }
        }
        bool networkUnavailable;
        /// <summary>Any LAN lobby (hosting or joined): local-only rides such as the UAV tow bar are not built.</summary>
        public bool LanActive { get; set; }

        public void Initialize(R23VRRig rig, R26BotRuntime bots, Transform mapRoot)
        {
            this.rig = rig;
            this.bots = bots;
            OnMapLoaded(mapRoot);
            Subscribe();
        }

        public void OnMapLoaded(Transform mapRoot)
        {
            ResetMatch();
            arena = mapRoot;
        }

        void OnEnable() => Subscribe();

        void Subscribe()
        {
            if (rig == null || !isActiveAndEnabled || subscribed) return;
            SpeedModifierBus.OnKillConfirmed += OnKill;
            SpeedModifierBus.OnPlayerDeath += OnDeath;
            SpeedModifierBus.OnMatchReset += ResetMatch;
            subscribed = true;
            if (fpvBuzz == null) buzzLoad = StartCoroutine(LoadBuzz());
        }

        void OnDisable()
        {
            if (subscribed)
            {
                SpeedModifierBus.OnKillConfirmed -= OnKill;
                SpeedModifierBus.OnPlayerDeath -= OnDeath;
                SpeedModifierBus.OnMatchReset -= ResetMatch;
                subscribed = false;
                ResetMatch();
            }
            if (buzzLoad == null) return;
            StopCoroutine(buzzLoad);
            buzzLoad = null;
        }

        void OnDestroy()
        {
            if (fpvBuzz != null) Destroy(fpvBuzz);
        }

        IEnumerator LoadBuzz()
        {
            string path = Application.streamingAssetsPath + "/PlayableR23/SpeedAudio/fpv_buzz.wav";
            if (!path.Contains("://")) path = new Uri(path).AbsoluteUri;
            using (var request = UnityWebRequestMultimedia.GetAudioClip(path, AudioType.WAV))
            {
                yield return request.SendWebRequest();
                if (request.result == UnityWebRequest.Result.Success)
                {
                    fpvBuzz = DownloadHandlerAudioClip.GetContent(request);
                    ultralight?.StartBuzz(fpvBuzz);
                }
            }
            buzzLoad = null;
        }

        void ResetMatch()
        {
            kills = 0;
            Array.Clear(earned, 0, earned.Length);
            uav?.Dispose();
            ground?.Dispose();
            ultralight?.Dispose();
            uav = null;
            ground = null;
            ultralight = null;
            visuals?.Dispose();
            visuals = null;
            targets.Clear();
            clickHeld = true;
            for (int i = 0; i < ear.Length; i++) { ear[i].Armed = false; ear[i].NeedRelease = true; }
            Publish();
        }

        void OnKill(string killer, string victim, Vector3 position, bool headshot)
        {
            if (killer != "player" || victim == "player" || arena == null || networkUnavailable) return;
            kills++;
            int unlock = Array.IndexOf(Thresholds, kills);
            // 0.3.0: a killstreak progression has not opened is never earned (GROUND DRONE level 5, ULTRALIGHT level 11).
            if (unlock > 0 && !Progression.ProgressionRuntime.IsUnlocked(StreakUnlockId(unlock))) unlock = 0;
            if (unlock > 0) { earned[unlock]++; Progression.ProgressionRuntime.NoteStreakEarned(); }
            Publish();
            if (unlock > 0 && rig.Head != null)
                SpeedModifierBus.RaiseSfx("killstreak_ready", rig.Head.transform.position, .9f);
        }

        void OnDeath(string victim)
        {
            if (victim != "player") return;
            kills = 0;
            EndFpvFlight();
            Publish();
        }

        /// <summary>
        /// Warp Speed playtest 1: "if you die, your FPV drone dies too" (now the ULTRALIGHT). The aircraft pops where it
        /// is (no damage), the seat ends and the sticks and triggers return to the player.
        /// Safe to call every frame; does nothing without a live aircraft.
        /// </summary>
        public void EndFpvFlight()
        {
            if (ultralight == null) return;
            var flight = ultralight;
            ultralight = null;
            flight.Abort();
            flight.Dispose();
            Publish();
        }

        /// <summary>Called by the loop while the local player is dead (Step is not): ends a piloted aircraft and lets its pop finish.</summary>
        public void StepDead(float dt)
        {
            EndFpvFlight();
            if (dt > 0) visuals?.Step(Mathf.Min(dt, .1f));
        }

        public void Step(float dt)
        {
            if (!subscribed || arena == null || rig == null || rig.Head == null || !(dt > 0)) return;
            // Avoid tunneling after a loading stall. Flight and ground movement
            // also sweep their bodies along each step.
            dt = Mathf.Min(dt, .1f);
            visuals?.Step(dt);
            bots = bots != null ? bots : R26BotRuntime.Active;
            if (uav != null && !uav.Step(dt, rig, bots, targets))
            {
                uav.Dispose();
                uav = null;
            }
            if (ground != null && !ground.Step(dt, bots, targets))
            {
                ground.Dispose();
                ground = null;
            }
            if (ultralight != null && !ultralight.Step(dt, bots, targets))
            {
                ultralight.Dispose();
                ultralight = null;
            }
            Publish();

            if (!rig.DisplayRunning)
            {
                var keyboard = Keyboard.current;
                if (keyboard == null || !Application.isFocused || rig.GameplayBlocked || rig.Paused) return;
                if (keyboard.digit1Key.wasPressedThisFrame) DeploySpecific(SpeedKillstreakKind.Uav);
                else if (keyboard.digit2Key.wasPressedThisFrame) DeploySpecific(SpeedKillstreakKind.GroundDrone);
                else if (keyboard.digit3Key.wasPressedThisFrame) DeploySpecific(SpeedKillstreakKind.FpvDrone);
                else if (keyboard.xKey.wasPressedThisFrame) TryDeployReadyKillstreak();
                return;
            }

            // Customizable VR killstreak trigger from SpeedControlsConfig.
            // F1: the default is the grip-at-ear gesture, which shares nothing with sprint (L-stick click),
            // reload (R-stick click), jump, jetpack, fly (Y), the weapon wheel (A) or team marks (B).
            var mode = SpeedControlsConfig.KillstreakTrigger;
            bool fpvLive = ultralight != null && ultralight.Seated;
            // While the thumbsticks fly the ULTRALIGHT, their clicks are part of piloting (a hard throttle push
            // clicks the left stick), so stick-click triggers are ignored and the ear gesture exits instead.
            bool sticksPiloting = fpvLive && SticksPiloting();
            bool earFired = StepEarGesture(dt);
            var left = rig.LeftInput;
            var right = rig.RightInput;
            bool triggerFired = mode == SpeedKillstreakTrigger.HandToEarGrip ? earFired : fpvLive && earFired;
            switch (mode)
            {
                case SpeedKillstreakTrigger.HandToEarGrip:
                case SpeedKillstreakTrigger.Off:
                    break;
                case SpeedKillstreakTrigger.RightStickClick:
                    triggerFired |= !sticksPiloting && right.Tracked && right.Click && !clickHeld;
                    clickHeld = right.Tracked && right.Click;
                    break;
                case SpeedKillstreakTrigger.DoubleTapY:
                case SpeedKillstreakTrigger.DoubleTapB:
                    bool btn = mode == SpeedKillstreakTrigger.DoubleTapY ? (left.Tracked && left.Secondary) : (right.Tracked && right.Secondary);
                    if (btn && !tapButtonHeld)
                    {
                        float nowT = Time.unscaledTime;
                        if (nowT - lastTapTime <= 0.35f) { triggerFired = true; lastTapTime = -10f; }
                        else lastTapTime = nowT;
                    }
                    tapButtonHeld = btn;
                    break;
                case SpeedKillstreakTrigger.GripPlusLeftClick:
                    bool combo = left.Tracked && left.Grip > 0.55f && left.Click;
                    triggerFired |= !sticksPiloting && combo && !clickHeld;
                    clickHeld = combo;
                    break;
                default: // LeftStickClick
                    triggerFired |= !sticksPiloting && left.Tracked && left.Click && !clickHeld;
                    clickHeld = left.Tracked && left.Click;
                    break;
            }
            if (!triggerFired) return;
            if (!CanDeploy || !rig.Tracking || !rig.SessionFocused || rig.Riding ||
                (rig.Activities != null && rig.Activities.BuildActive)) return;
            if (!fpvLive && HighestReady() == SpeedKillstreakKind.None)
            {
                // Nothing else to call: the same gesture blows up the ground drone that is out.
                if (ground != null && ground.Alive) { ground.CallOff(bots); Haptic(earFired ? earHand : -1); }
                return;
            }
            if (TryDeployReadyKillstreak()) Haptic(earFired ? earHand : -1);
        }

        bool SticksPiloting()
        {
            var control = SpeedControlsConfig.DroneControlMode;
            if (control == SpeedDroneControlMode.BothGripsTilt) return false;
            if (control == SpeedDroneControlMode.Thumbsticks) return true;
            var l = rig.LeftInput;
            var r = rig.RightInput;
            return !(l.Tracked && r.Tracked && l.Grip > 0.55f && r.Grip > 0.55f);
        }

        /// <summary>
        /// Either hand beside its own ear, grip squeezed there and held for a moment. The squeeze must start inside
        /// the zone (a grip carried in from elsewhere never fires), and the hand must be free: empty or holding only
        /// its gun (trigger released), never a grenade, food, paddles or a menu, and not anchored on a climb.
        /// </summary>
        bool StepEarGesture(float dt)
        {
            bool fired = false;
            for (int hand = 0; hand < 2; hand++)
            {
                var input = hand == 0 ? rig.LeftInput : rig.RightInput;
                var node = hand == 0 ? rig.Left : rig.Right;
                var g = ear[hand];
                float grip = input.Tracked ? input.Grip : 0f;
                if (grip < .3f) g.NeedRelease = false;
                bool gunOnly = hand == 0 ? LeftGunHandFree : RightGunHandFree;
                bool occupied = (hand == 0 ? rig.LeftHandOccupied : rig.RightHandOccupied) && !gunOnly;
                bool anchored = rig.Climbing != null && (hand == 0 ? rig.Climbing.LeftAnchored : rig.Climbing.RightAnchored);
                // A gun hand must not be squeezing its trigger: a pistol held up by the head while firing never counts.
                bool triggerClear = !gunOnly || !(input.Trigger > .35f);
                bool zone = input.Tracked && node != null && !occupied && !anchored && triggerClear && AtEar(node.position, hand);
                if (!g.Armed)
                {
                    if (zone && !g.NeedRelease && grip > .6f) { g.Armed = true; g.Held = 0f; }
                    else if (grip > .6f) g.NeedRelease = true;
                }
                else if (!zone || grip < .45f) g.Armed = false;
                else
                {
                    g.Held += dt;
                    if (g.Held >= EarGripHoldSeconds)
                    {
                        g.Armed = false;
                        g.NeedRelease = true;
                        if (!fired) earHand = hand;
                        fired = true;
                    }
                }
            }
            return fired;
        }

        /// <summary>Head-local box beside the ear on that hand's own side (metres): out .06–.30, down .22 to up .14, back .22 to forward .08.</summary>
        bool AtEar(Vector3 handWorld, int hand)
        {
            Vector3 p = rig.Head.transform.InverseTransformPoint(handWorld);
            float outward = hand == 0 ? -p.x : p.x;
            return outward >= .06f && outward <= .30f && p.y >= -.22f && p.y <= .14f && p.z >= -.22f && p.z <= .08f;
        }

        static void Haptic(int hand)
        {
            for (int i = 0; i < 2; i++)
            {
                if (hand >= 0 && i != hand) continue;
                var device = UnityEngine.XR.InputDevices.GetDeviceAtXRNode(i == 0 ? UnityEngine.XR.XRNode.LeftHand : UnityEngine.XR.XRNode.RightHand);
                if (device.isValid) device.SendHapticImpulse(0u, .7f, .09f);
            }
        }

        bool CanDeploy => subscribed && arena != null && rig != null && rig.Head != null &&
            !rig.GameplayBlocked && !rig.Paused && !rig.SourceGhostMotion;

        public bool TryDeployReadyKillstreak()
        {
            return DeploySpecific(ultralight != null && ultralight.Seated ? SpeedKillstreakKind.FpvDrone : HighestReady());
        }

        public bool DeploySpecific(SpeedKillstreakKind kind)
        {
            int index = (int)kind;
            if (!CanDeploy || index <= 0 || index >= earned.Length) return false;
            bots = bots != null ? bots : R26BotRuntime.Active;
            if (kind == SpeedKillstreakKind.FpvDrone && ultralight != null)
            {
                // The killstreak gesture (or keyboard X) while seated: leave the cockpit, keeping its momentum.
                if (!ultralight.Seated) return false;
                ultralight.Exit();
                Publish();
                return true;
            }
            if (earned[index] == 0 || IsActive(kind)) return false;

            var head = rig.Head.transform;
            string cue;
            Vector3 cuePosition;
            float volume;
            if (visuals == null) visuals = new SpeedDroneVisuals();
            switch (kind)
            {
                case SpeedKillstreakKind.Uav:
                    var map = arena.GetComponentInParent<R23PlayableMap>();
                    uav = new SpeedUavDrone(visuals, map != null ? map.Bounds : new Bounds(arena.position, new Vector3(100, 0, 100)), LanActive ? null : arena);
                    cue = "uav_launch";
                    cuePosition = head.position;
                    volume = .8f;
                    break;
                case SpeedKillstreakKind.GroundDrone:
                    if (!SpeedGroundDrone.TrySpawn(visuals, head, out ground)) return false;
                    cue = "ground_drone_deploy";
                    cuePosition = ground.Position;
                    volume = .85f;
                    break;
                case SpeedKillstreakKind.FpvDrone:
                    // ULTRALIGHT: forms around the player (on its skids, or catching a flight), never high above.
                    var mapRoot = arena.GetComponentInParent<R23PlayableMap>();
                    if (!SpeedUltralight.TrySpawn(visuals, rig, mapRoot != null ? mapRoot.Bounds : (Bounds?)null, fpvBuzz, out ultralight)) return false;
                    FlightLog.NoteUltralight();
                    cue = "fpv_launch";
                    cuePosition = ultralight.Position + Vector3.up * 1.4f;
                    volume = .9f;
                    break;
                default:
                    return false;
            }
            earned[index]--;
            Publish();
            SpeedModifierBus.RaiseSfx(cue, cuePosition, volume);
            return true;
        }

        /// <summary>ROADIE (a riff): a ground drone that does not cost a killstreak. False when one is out or there is no room.</summary>
        public bool LendGroundDrone()
        {
            const int slot = (int)SpeedKillstreakKind.GroundDrone;
            if (!CanDeploy || ground != null) return false;
            earned[slot]++;
            if (DeploySpecific(SpeedKillstreakKind.GroundDrone)) return true;
            earned[slot]--; return false;
        }

        bool IsActive(SpeedKillstreakKind kind)
        {
            switch (kind)
            {
                case SpeedKillstreakKind.Uav: return uav != null;
                case SpeedKillstreakKind.GroundDrone: return ground != null;
                case SpeedKillstreakKind.FpvDrone: return ultralight != null;
                default: return false;
            }
        }

        SpeedKillstreakKind HighestReady()
        {
            if (networkUnavailable) return SpeedKillstreakKind.None;
            for (int i = earned.Length - 1; i > 0; i--)
                if (earned[i] > 0 && !IsActive((SpeedKillstreakKind)i)) return (SpeedKillstreakKind)i;
            return SpeedKillstreakKind.None;
        }

        static int promptRevision = -1;
        static string deployPrompt = string.Empty, detonatePrompt = string.Empty;

        /// <summary>Dynamic VR deploy prompt matching the user's Controller Mapping setting (cached per settings revision).</summary>
        public static string DeployPrompt { get { RefreshPrompts(); return deployPrompt; } }

        /// <summary>HUD line while piloting the ULTRALIGHT. The overhead handle and the grip-at-ear gesture always exit; double-tap Y/B also do when chosen.</summary>
        public static string DetonatePrompt { get { RefreshPrompts(); return detonatePrompt; } }

        static void RefreshPrompts()
        {
            int revision = SpeedControlsConfig.Revision;
            if (revision == promptRevision) return;
            promptRevision = revision;
            deployPrompt = "[" + SpeedControlsConfig.KillstreakPromptTag() + "] ";
            var mode = SpeedControlsConfig.KillstreakTrigger;
            detonatePrompt = "[PULL HANDLE] " + (mode == SpeedKillstreakTrigger.DoubleTapY || mode == SpeedKillstreakTrigger.DoubleTapB ? deployPrompt : "[GRIP AT EAR] ") + "EXIT";
        }

        /// <summary>"STREAK 1/3 -> UAV" while building toward the next unlock (shown from 0 kills so the ladder is visible); "STREAK n" past the last one.</summary>
        public static string ProgressLabel(int kills)
        {
            for (int i = 1; i < Thresholds.Length; i++)
                if (kills < Thresholds[i]) return "STREAK " + kills + "/" + Thresholds[i] + " -> " + Labels[i];
            return kills > 0 ? "STREAK " + kills : string.Empty;
        }

        void Publish()
        {
            var ready = HighestReady();
            SpeedModifierBus.CurrentKillstreak = kills;
            SpeedModifierBus.ReadyKillstreak = ready;
            int revision = SpeedControlsConfig.Revision;
            if (ready != publishedReady || revision != publishedRevision)
            {
                publishedReady = ready;
                publishedRevision = revision;
                readyLabel = ready == SpeedKillstreakKind.None ? string.Empty : DeployPrompt + Labels[(int)ready];
            }
            SpeedModifierBus.ReadyKillstreakLabel = readyLabel;
            SpeedModifierBus.ActiveKillstreakLabel = ultralight != null && ultralight.Seated ? ultralight.HudLabel : ground != null ? Labels[2] : uav != null ? Labels[1] : "";
            SpeedModifierBus.FpvControlActive = ultralight != null && ultralight.Seated;
            SpeedModifierBus.UavActive = uav != null;
            SpeedModifierBus.UavRemaining = uav?.Remaining ?? 0;
        }
    }
}
#endif
