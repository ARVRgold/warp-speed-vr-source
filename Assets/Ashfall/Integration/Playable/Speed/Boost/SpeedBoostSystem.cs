#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The SPEED factor: timed boosts (pads, sky rings, pickups, Triple charges) and HEAT steps (0.3.0, which
    /// replaced KILL RUSH), combined every frame into <see cref="SpeedModifierBus"/> speed, thrust, max-airspeed and drag modifiers.
    /// Impulses are requested through <see cref="SpeedModifierBus.RaiseVelocityImpulse"/>; the flight/rig
    /// owner applies them. Call <see cref="Initialize"/> once, <see cref="OnMapLoaded"/> after each map load,
    /// and <see cref="Step"/> every frame (if nobody calls Step in a frame, LateUpdate steps itself once).
    /// </summary>
    public sealed class SpeedBoostSystem : MonoBehaviour
    {
        // ---- Triple charge tuning.
        public const int MaxBoostCharges = 3;
        public const float TripleImpulse = 18f, TripleDuration = 2.5f, TripleSpeedMult = 1.45f;

        // ---- TRACK SURGE: running on any hardened sky road. Refreshed while on the track; carries ~1 s after leaving.
        public const float TrackSurgeSpeedMult = 1.68f, TrackSurgeHold = 1.05f, TrackSurgeSparkInterval = .11f, TrackSurgeCueCooldown = 2.5f;

        /// <summary>Ids treated as the local player for kill/death events (case-insensitive). "player" is always local.</summary>
        public string LocalPlayerId = "player";
        /// <summary>Clamp for the combined speed multiplier (strongest timed boost x HEAT).</summary>
        public float MaxCombinedSpeedMultiplier = 2.4f;
        /// <summary>Gate for pads, rings and pickups (e.g. false in lobby / while dead).</summary>
        public bool CollectionEnabled = true;
        public bool AllowDesktopKey = true;
        public bool AllowStickDoubleClick = true;
        public bool AllowGripTrigger = true;
        /// <summary>Set by the loop each frame: the turn stick is busy (AWP scope zoom, weapon wheel, team marks), so a flick up is not a boost.</summary>
        public bool TurnStickBusy;

        public R23VRRig Rig { get; private set; }
        public Transform MapRoot { get; private set; }
        public string MapId { get; private set; }
        public SpeedBoostPads Pads { get; private set; }
        public SpeedBoostPickups Pickups { get; private set; }
        /// <summary>Total boost events this match (pads + rings + pickups + charges), for smoke checks.</summary>
        public int BoostsTriggered { get; private set; }

        sealed class Boost
        {
            public SpeedBoostKind Kind; public string Label;
            public float Remaining, Duration, SpeedMult, Thrust, MaxSpeed, Drag;
            public int Serial;
        }

        readonly List<Boost> boosts = new List<Boost>();
        int serial, lastSteppedFrame = -1, buildRetries;
        float buildRetryTimer, chargeCooldown, lastOffClick = -10f;
        bool initialized, subscribed, hadMapRoot, offClickHeld, offTriggerHeld, stickUpHeld = true;
        Vector3 previousBodyCenter; bool havePrevious;
        Transform infrastructure;
        readonly SpeedSparks sparks = new SpeedSparks();
        float trackSparkTimer, trackCueCooldown;

        // ------------------------------------------------------------------ lifecycle

        public void Initialize(R23VRRig rig, Transform mapRoot, string mapId)
        {
            Rig = rig;
            if (Pads == null) Pads = new SpeedBoostPads();
            if (Pickups == null) Pickups = new SpeedBoostPickups();
            Subscribe();
            initialized = true;
            OnMapLoaded(mapRoot, mapId);
        }

        public void OnMapLoaded(Transform mapRoot, string mapId)
        {
            MapRoot = mapRoot;
            MapId = string.IsNullOrEmpty(mapId) ? (mapRoot != null ? mapRoot.name : "speed-default") : mapId;
            hadMapRoot = mapRoot != null;
            havePrevious = false;
            buildRetries = 0;
            RebuildInfrastructure();
        }

        void RebuildInfrastructure()
        {
            if (Pads == null) return;
            Pads.Clear();
            Pickups.Clear();
            if (infrastructure == null)
            {
                // Scene-level root: boost objects are world-space and must not follow this component's transform.
                infrastructure = new GameObject("SPEED boost infrastructure").transform;
            }
            if (MapRoot == null) return;
            Physics.SyncTransforms();
            Transform exclude = Rig != null ? Rig.transform : null;
            // A forge map may ask for more boosts than the stock counts (gameplay.json "boostDensity", 1..3). Read
            // from the loaded map at build time, so a late retry sees the same value as the first build.
            float density = 1f;
            var playable = MapRoot.GetComponent<World.R23PlayableMap>();
            var forge = playable != null ? playable.ForgeGameplay : null;
            if (forge != null) density = forge.BoostDensity;
            SpeedHeat.SetMap(forge);
            // Rooms and corridors get their own authored pads: a boost strip that lines up with a wall is no fun.
            bool close = forge != null && forge.Close && !forge.closeQuarters.boosts;
            if (!close) Pads.Build(MapRoot, MapId, exclude, infrastructure, density);
            Pickups.Build(MapRoot, MapId, exclude, infrastructure, Pads);
            // Colliders of a freshly streamed map can arrive a moment late: retry a few times if nothing landed.
            buildRetryTimer = !close && Pads.PadCount + Pickups.Count == 0 && buildRetries < 3 ? 1f : 0f;
            Debug.Log("[SPEED] Boost infrastructure for '" + MapId + "': " + Pads.PadCount + " pads, " + Pads.RingCount + " sky rings, " + Pickups.Count + " pickups" +
                (Pads.Density > 1f ? ", " + Pads.JumpPadCount + " jump pads, boost density " + Pads.Density.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture) : ""));
        }

        void OnEnable() { if (initialized) Subscribe(); }
        void OnDisable() { Unsubscribe(); }

        void OnDestroy()
        {
            Unsubscribe();
            if (Pads != null) Pads.Clear();
            if (Pickups != null) Pickups.Clear();
            sparks.Destroy();
            if (infrastructure != null) Destroy(infrastructure.gameObject);
        }

        void Subscribe()
        {
            if (subscribed) return;
            SpeedModifierBus.OnPlayerDeath += HandleDeath;
            SpeedModifierBus.OnMatchReset += HandleMatchReset;
            subscribed = true;
        }

        void Unsubscribe()
        {
            if (!subscribed) return;
            SpeedModifierBus.OnPlayerDeath -= HandleDeath;
            SpeedModifierBus.OnMatchReset -= HandleMatchReset;
            subscribed = false;
        }

        bool IsLocal(string id)
        {
            if (string.IsNullOrEmpty(id)) return false;
            return string.Equals(id, "player", System.StringComparison.OrdinalIgnoreCase)
                || string.Equals(id, "local", System.StringComparison.OrdinalIgnoreCase)
                || !string.IsNullOrEmpty(LocalPlayerId) && string.Equals(id, LocalPlayerId, System.StringComparison.OrdinalIgnoreCase);
        }

        // ------------------------------------------------------------------ events

        void HandleDeath(string victimId)
        {
            if (!string.IsNullOrEmpty(victimId) && !IsLocal(victimId)) return;
            ResetState(false);
        }

        void HandleMatchReset()
        {
            ResetState(true);
            if (Pickups != null) Pickups.RespawnAll();
        }

        /// <summary>Clears boosts and charges. Does not touch killstreak or telemetry fields.</summary>
        public void ResetState(bool matchReset)
        {
            boosts.Clear();
            SpeedModifierBus.BoostCharges = 0;
            if (matchReset) BoostsTriggered = 0;
            havePrevious = false;
            Combine(0f);
        }

        // ------------------------------------------------------------------ boosts

        /// <summary>
        /// Start (or refresh, per kind) a timed boost and optionally request an instant velocity impulse.
        /// speedMult/thrustBonus/maxSpeedBonus/dragScale are the modifiers while active (they fade over the last 0.4 s).
        /// </summary>
        public void TriggerBoost(SpeedBoostKind kind, Vector3 impulseDir, float impulseSpeed, float duration, float speedMult, float thrustBonus, float maxSpeedBonus, float dragScale, string label)
        {
            if (kind == SpeedBoostKind.None) return;
            if (duration > 0f) AddOrRefresh(kind, string.IsNullOrEmpty(label) ? SpeedBoostPickups.Label(kind) : label, duration, speedMult, thrustBonus, maxSpeedBonus, dragScale);
            if (impulseSpeed > 0f) RaiseImpulse(impulseDir, impulseSpeed);
            if (kind != SpeedBoostKind.TripleCharge) SpeedHeat.Earn(HeatEvent.Boost);
            BoostsTriggered++;
            Combine(0f);
        }

        void AddOrRefresh(SpeedBoostKind kind, string label, float duration, float speedMult, float thrust, float maxSpeed, float drag)
        {
            Boost b = null;
            for (int i = 0; i < boosts.Count; i++) if (boosts[i].Kind == kind) { b = boosts[i]; break; }
            if (b == null) { b = new Boost { Kind = kind }; boosts.Add(b); }
            b.Label = label; b.Remaining = duration; b.Duration = Mathf.Max(.01f, duration);
            b.SpeedMult = Mathf.Max(0f, speedMult); b.Thrust = thrust; b.MaxSpeed = maxSpeed; b.Drag = float.IsNaN(drag) ? 1f : Mathf.Max(0f, drag);
            b.Serial = ++serial;
        }

        static void RaiseImpulse(Vector3 dir, float speed)
        {
            if (speed <= 0f || dir.sqrMagnitude < 1e-6f || !SpeedMapScan.IsFinite(dir)) return;
            SpeedModifierBus.RaiseVelocityImpulse(dir.normalized, speed);
        }

        /// <summary>Apply a collected pickup's effect (called by <see cref="SpeedBoostPickups"/>; public for tests and network replays).</summary>
        public void ApplyPickup(SpeedBoostKind kind, Vector3 itemPos)
        {
            switch (kind)
            {
                case SpeedBoostKind.NitroCanister:
                    TriggerBoost(kind, ForwardDir(false), 14f, 4.5f, 1.55f, 16f, 12f, .8f, "NITRO");
                    break;
                case SpeedBoostKind.PhantomOverdrive:
                    TriggerBoost(kind, Vector3.zero, 0f, 6.5f, 1.42f, 8f, 14f, .40f, "OVERDRIVE");
                    break;
                case SpeedBoostKind.ShockSurge:
                    Vector3 f = ForwardDir(false); f.y = 0f;
                    if (f.sqrMagnitude < 1e-4f) f = Vector3.forward;
                    TriggerBoost(kind, f.normalized * .75f + Vector3.up * .65f, 24f, 3.0f, 1.35f, 10f, 20f, 0f, "SHOCK SURGE");
                    break;
                case SpeedBoostKind.TripleCharge:
                    SpeedModifierBus.BoostCharges = MaxBoostCharges;
                    BoostsTriggered++;
                    break;
            }
        }

        /// <summary>Consume one stored Triple charge: +18 m/s surge toward the gaze and a 2.5 s 1.45x turbo. False if none stored.</summary>
        public bool TrySpendTripleCharge()
        {
            if (SpeedModifierBus.BoostCharges <= 0 || chargeCooldown > 0f) return false;
            SpeedModifierBus.BoostCharges--;
            chargeCooldown = .25f;
            Vector3 dir = ForwardDir(true);
            TriggerBoost(SpeedBoostKind.TripleCharge, dir, TripleImpulse, TripleDuration, TripleSpeedMult, 12f, 10f, .85f, "TRIPLE x" + (SpeedModifierBus.BoostCharges + 1));
            SpeedModifierBus.RaiseSfx("boost_triple", PlayerPosition(), .9f);
            Sparks(PlayerPosition() + dir * 1.2f + Vector3.up * .8f, SpeedPalette.Gold, 16, dir * 10f);
            return true;
        }

        // ------------------------------------------------------------------ frame

        public void Step(float dt)
        {
            if (!initialized || lastSteppedFrame == Time.frameCount) return;
            lastSteppedFrame = Time.frameCount;
            dt = Mathf.Clamp(dt, 0f, .1f);
            chargeCooldown = Mathf.Max(0f, chargeCooldown - dt);

            // Map unloaded underneath us: drop the infrastructure until the next OnMapLoaded.
            if (hadMapRoot && MapRoot == null) { hadMapRoot = false; Pads.Clear(); Pickups.Clear(); }
            if (buildRetryTimer > 0f && MapRoot != null)
            {
                buildRetryTimer -= dt;
                if (buildRetryTimer <= 0f) { buildRetries++; RebuildInfrastructure(); }
            }

            for (int i = boosts.Count - 1; i >= 0; i--)
            {
                boosts[i].Remaining -= dt;
                if (boosts[i].Remaining <= 0f) boosts.RemoveAt(i);
            }

            var probe = Probe();
            bool collect = CollectionEnabled && probe.Valid && Rig != null && !Rig.GameplayBlocked && !Rig.Paused;
            Pads.Step(dt, ref probe, this, collect);
            Pickups.Step(dt, ref probe, this, collect);
            if (probe.Valid) { previousBodyCenter = probe.BodyCenter; havePrevious = true; }

            PollChargeInput();
            StepTrackSurge(dt, probe);
            Combine(dt);
            sparks.Step(dt, probe.Valid ? probe.Head : transform.position);
        }

        void StepTrackSurge(float dt, SpeedPlayerProbe probe)
        {
            trackCueCooldown = Mathf.Max(0f, trackCueCooldown - dt);
            bool onTrack = SpeedModifierBus.OnSkyTrack && probe.Valid && Rig != null && !Rig.GameplayBlocked && !Rig.Paused && !Rig.MenuLocomotion;
            if (!onTrack) { trackSparkTimer = 0f; return; }
            Boost surge = null;
            for (int i = 0; i < boosts.Count; i++) if (boosts[i].Kind == SpeedBoostKind.TrackSurge) { surge = boosts[i]; break; }
            if (surge == null)
            {
                // Entry: label it once (newer boosts keep the HUD label afterwards), small cue.
                AddOrRefresh(SpeedBoostKind.TrackSurge, "TRACK SURGE", TrackSurgeHold, TrackSurgeSpeedMult, 0f, 0f, 1f);
                BoostsTriggered++;
                if (trackCueCooldown <= 0f) { SpeedModifierBus.RaiseSfx("track_surge", probe.Feet, .52f); trackCueCooldown = TrackSurgeCueCooldown; }
            }
            else surge.Remaining = surge.Duration = TrackSurgeHold;
            // Grinding sparks off the heels while surging.
            trackSparkTimer -= dt;
            Vector3 flat = new Vector3(probe.Velocity.x, 0f, probe.Velocity.z);
            if (trackSparkTimer <= 0f && flat.sqrMagnitude > 4f)
            {
                trackSparkTimer = TrackSurgeSparkInterval;
                Sparks(probe.Feet + Vector3.up * .05f, (Time.frameCount & 1) == 0 ? SpeedPalette.Volt : SpeedPalette.Crimson, 3, -flat * .35f + Vector3.up * 1.2f);
            }
        }

        void LateUpdate()
        {
            if (initialized && lastSteppedFrame != Time.frameCount) Step(Time.deltaTime);
        }

        public static float RideThrust, RideTop;
        /// <summary>Editor smokes fly thousands of steps inside one frame; the per-frame guard would skip them.</summary>
        public void TestStep(float dt) { lastSteppedFrame = -1; Step(dt); }

        void Combine(float dt)
        {
            float mult = 1f, thrust = 0f, maxSpeed = 0f, drag = 1f;
            Boost primary = null;
            for (int i = 0; i < boosts.Count; i++)
            {
                var b = boosts[i];
                if (primary == null || b.Serial > primary.Serial) primary = b;
                float fade = Mathf.Clamp01(b.Remaining / .4f);
                mult = Mathf.Max(mult, Mathf.Lerp(1f, b.SpeedMult, fade));
                thrust = Mathf.Max(thrust, b.Thrust * fade);
                maxSpeed = Mathf.Max(maxSpeed, b.MaxSpeed * fade);
                drag = Mathf.Min(drag, Mathf.Lerp(1f, b.Drag, fade));
            }
            if (SpeedHeat.Live)
            {
                mult *= SpeedHeat.SpeedMult;
                thrust += SpeedHeat.Thrust;
                maxSpeed += SpeedHeat.Top;
                drag = Mathf.Min(drag, SpeedHeat.Drag);
            }
            // Riding a groove in a race (SkyjackRun.Grooves).
            thrust += RideThrust; maxSpeed += RideTop;
            SpeedModifierBus.SpeedMultiplier = Mathf.Min(MaxCombinedSpeedMultiplier, mult);
            SpeedModifierBus.FlightThrustBonus = thrust;
            SpeedModifierBus.FlightMaxSpeedBonus = maxSpeed;
            SpeedModifierBus.DragScale = Mathf.Clamp01(drag);
            if (primary != null)
            {
                SpeedModifierBus.ActiveBoostKind = primary.Kind;
                SpeedModifierBus.ActiveBoostLabel = primary.Label;
                SpeedModifierBus.ActiveBoostRemaining = Mathf.Max(0f, primary.Remaining);
                SpeedModifierBus.ActiveBoostDuration = primary.Duration;
            }
            else
            {
                SpeedModifierBus.ActiveBoostKind = SpeedBoostKind.None;
                SpeedModifierBus.ActiveBoostLabel = string.Empty;
                SpeedModifierBus.ActiveBoostRemaining = 0f;
                SpeedModifierBus.ActiveBoostDuration = 1f;
            }
        }

        // Both grips, squeezed together and held for a moment. A hand that hangs on a wall, a grip that was already closed around the front of
        // a gun and the wheel do not count: it has to be a squeeze of its own. The fill shows on the visor (WarpPrompt.Fill) and in both hands.
        internal const float SqueezeTogether = .5f, SqueezeHold = .28f;
        readonly bool[] gripDown = new bool[2]; readonly float[] gripSince = new float[2]; float squeezeFor; bool squeezeSpoiled;
        bool Squeezed(bool on)
        {
            float now = Time.unscaledTime; for (int i = 0; i < 2; i++)
            {
                var h = i == 0 ? Rig.LeftInput : Rig.RightInput; bool down = h.Tracked && h.Grip > (gripDown[i] ? .4f : .65f); if (down && !gripDown[i]) gripSince[i] = now; gripDown[i] = down;
            }
            if (!gripDown[0] || !gripDown[1]) { squeezeSpoiled = false; squeezeFor = 0f; WarpPrompt.Fill = 0f; return false; }
            if (!on || TurnStickBusy && SpeedControlsConfig.PitchSource != SpeedPitchSource.RightStickY || SpeedModifierBus.FpvControlActive || Rig.Climbing != null && (Rig.Climbing.LeftAnchored || Rig.Climbing.RightAnchored) || Mathf.Abs(gripSince[0] - gripSince[1]) > SqueezeTogether) squeezeSpoiled = true;
            bool ready = SpeedHeat.Live && SpeedHeat.Meter.Ready || SpeedModifierBus.BoostCharges > 0; if (squeezeSpoiled || !ready) { squeezeFor = 0f; WarpPrompt.Fill = 0f; return false; }
            float was = squeezeFor; squeezeFor += Time.unscaledDeltaTime; WarpPrompt.Fill = Mathf.Clamp01(squeezeFor / SqueezeHold); if ((int)(was * 18f) != (int)(squeezeFor * 18f)) SpeedHeat.Haptic(.25f + .5f * WarpPrompt.Fill, .04f);
            if (squeezeFor < SqueezeHold) return false; squeezeSpoiled = true; WarpPrompt.Fill = 0f; return true;
        }

        void PollChargeInput()
        {
            if (Rig != null && (Rig.GameplayBlocked || Rig.Paused || Rig.MenuLocomotion)) { offClickHeld = offTriggerHeld = false; stickUpHeld = squeezeSpoiled = true; squeezeFor = 0f; WarpPrompt.Fill = 0f; return; }
            bool fire = false;
            var kb = Keyboard.current;
            if (AllowDesktopKey && kb != null && kb.fKey.wasPressedThisFrame) fire = true;
            if (Rig != null)
            {
                var mode = SpeedControlsConfig.BoostChargeTrigger;
                bool offIsLeft = Rig.PrimaryHand != 0;
                var off = offIsLeft ? Rig.LeftInput : Rig.RightInput;
                // F1 default: flick the turn stick (always the right stick) straight up. Nothing else in play uses
                // right-stick up; the AWP scope zoom, the weapon wheel (A), team marks (B), the builder and FPV
                // piloting do use that stick, so it is ignored while any of them owns it.
                var turn = Rig.RightInput;
                bool up = turn.Tracked && turn.StickY > .65f && turn.StickY > Mathf.Abs(turn.StickX) * 1.3f; // .85 with less than .45 to the side was too strict for real thumbs
                if ((mode == SpeedBoostChargeTrigger.TurnStickUp || mode == SpeedBoostChargeTrigger.BothGrips) && up && !stickUpHeld)
                {
                    bool busy = TurnStickBusy || SpeedModifierBus.FpvControlActive || turn.Primary || turn.Secondary ||
                        (Rig.Activities != null && Rig.Activities.BuildActive);
                    if (!busy) fire = true;
                }
                if (up) stickUpHeld = true;
                else if (!turn.Tracked || turn.StickY < .35f) stickUpHeld = false;
                if (Squeezed(mode == SpeedBoostChargeTrigger.BothGrips)) fire = true;
                if (off.Tracked)
                {
                    // Legacy option: double-click the off-hand stick (the first click also changes sprint tier).
                    if (off.Click && !offClickHeld)
                    {
                        if (mode == SpeedBoostChargeTrigger.OffHandStickDoubleClick && AllowStickDoubleClick && Time.unscaledTime - lastOffClick <= .38f) { fire = true; lastOffClick = -10f; }
                        else lastOffClick = Time.unscaledTime;
                    }
                    // Legacy option: empty off-hand grip + trigger squeeze (never while that hand holds something or climbs).
                    bool occupied = offIsLeft ? Rig.LeftHandOccupied : Rig.RightHandOccupied;
                    bool anchored = Rig.Climbing != null && (offIsLeft ? Rig.Climbing.LeftAnchored : Rig.Climbing.RightAnchored);
                    bool squeeze = off.Trigger > .8f;
                    if (mode == SpeedBoostChargeTrigger.EmptyOffHandGripTrigger && AllowGripTrigger && squeeze && !offTriggerHeld && off.Grip > .75f && !occupied && !anchored) fire = true;
                    offTriggerHeld = squeeze;
                }
                offClickHeld = off.Tracked && off.Click;
            }
            if (fire && SpeedHeat.Active != null && SpeedHeat.Active.TryWarp(ForwardDir(true))) { chargeCooldown = .4f; return; }
            if (fire && TrySpendTripleCharge())
            {
                var device = UnityEngine.XR.InputDevices.GetDeviceAtXRNode(UnityEngine.XR.XRNode.RightHand);
                if (device.isValid) device.SendHapticImpulse(0u, .55f, .07f);
            }
        }

        // ------------------------------------------------------------------ player probe

        SpeedPlayerProbe Probe()
        {
            var p = new SpeedPlayerProbe();
            if (Rig == null || Rig.Head == null) return p;
            p.Valid = true;
            p.Head = Rig.Head.transform.position;
            var body = Rig.Body;
            if (body != null && body.enabled)
            {
                Bounds b = body.bounds;
                p.Feet = new Vector3(b.center.x, b.min.y, b.center.z);
                p.BodyCenter = b.center;
            }
            else
            {
                p.Feet = Rig.transform.position;
                p.BodyCenter = Vector3.Lerp(p.Feet, p.Head, .55f);
            }
            p.Velocity = Rig.MotionVelocity;
            p.PreviousBodyCenter = havePrevious && (previousBodyCenter - p.BodyCenter).sqrMagnitude < 25f * 25f ? previousBodyCenter : p.BodyCenter;
            p.LeftTracked = Rig.LeftInput.Tracked && Rig.Left != null;
            p.RightTracked = Rig.RightInput.Tracked && Rig.Right != null;
            if (p.LeftTracked) p.LeftHand = Rig.Left.position;
            if (p.RightTracked) p.RightHand = Rig.Right.position;
            return p;
        }

        Vector3 PlayerPosition()
        {
            if (Rig != null && Rig.Head != null) return Rig.Head.transform.position + Vector3.down * .6f;
            return transform.position;
        }

        /// <summary>Boost direction: current velocity when moving, otherwise the gaze (downward pitch limited so surges never spike into the floor).</summary>
        Vector3 ForwardDir(bool preferGaze)
        {
            Vector3 v = Rig != null ? Rig.MotionVelocity : Vector3.zero;
            Vector3 gaze = Rig != null && Rig.Head != null ? Rig.Head.transform.forward : transform.forward;
            if (gaze.y < -.17f) { gaze.y = -.17f; }
            gaze = gaze.sqrMagnitude > 1e-6f ? gaze.normalized : Vector3.forward;
            if (preferGaze || v.sqrMagnitude < 16f) return gaze;
            return v.normalized;
        }

        // ------------------------------------------------------------------ sparks

        /// <summary>Procedural additive spark burst (pooled streak mesh).</summary>
        public void Sparks(Vector3 position, Color color, int count, Vector3 baseVelocity)
        {
            if (infrastructure == null) infrastructure = new GameObject("SPEED boost infrastructure").transform;
            sparks.Attach(infrastructure);
            sparks.Emit(position, color, count, baseVelocity);
        }
    }
}
#endif
