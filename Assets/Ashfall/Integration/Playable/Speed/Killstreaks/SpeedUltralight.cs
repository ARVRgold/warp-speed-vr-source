#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Vehicles;
using UnityEngine;
using UnityEngine.InputSystem;
using Object = UnityEngine.Object;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Warp Speed stream V (playtest-1 item 24): the ULTRALIGHT killstreak, which replaces the FPV drone at 6 kills. You
    /// sit in the cockpit of a gyro-gondola ultralight that forms around you where you stand (on its skids, then lifts
    /// off) or catches you mid-flight with your velocity. The gondola you sit in only ever yaws; the frame, wings and
    /// ducted rotors above it bank and pitch. It flies with momentum (set-speed throttle, dives gain speed, climbs bleed
    /// it, sideslip drifts) and drops to a hover below ~8 m/s, where pitch becomes climb/descend so you can stop and
    /// shoot. Twin chin cannons follow the gun hand inside a 40 degree cone and hit bots (offline and LAN host, through
    /// the killstreak damage funnel). 450 HP airframe that bots' rounds can hit (R26BotCombat); they also shoot the pilot
    /// in the open cage. 40 s of cells on the dash. Exit: pull the overhead handle or make the killstreak gesture (grip
    /// at ear); exiting keeps the craft's momentum (a mid-air exit is a launch). If you die it pops with you.
    /// No per-frame allocations: strings are rebuilt once a second, pools are fixed.
    /// </summary>
    internal sealed class SpeedUltralight
    {
        // Flight (m, s, degrees).
        const float Duration = 40f, WarnSeconds = 8f, MaxHealth = 450f;
        const float Gravity = 9.81f, FullThrust = 12f, AirBrake = 9f, SpeedGain = .55f, MaxSetSpeed = 46f, SetSpeedRate = 16f;
        const float TopSpeed = 64f, HoverBelow = 8f, HoverClimb = 7f, SlipSeconds = .45f, LiftOffSeconds = .9f, LiftOffClimb = 3.4f;
        const float AngleTurnRate = 70f, AcroTurnRate = 110f, AnglePathLimit = 35f, AcroPathLimit = 80f, AcroPitchRate = 70f;
        // Gun.
        const float FireInterval = .1f, RoundDamage = 24f, Range = 180f, ConeDegrees = 40f, TracerSpeed = 520f, TracerLength = 10f;
        // Body.
        const float HullRadius = .5f, DuctRadius = .6f, Skin = .03f, ExitPop = 5.5f, WreckSeconds = 1.1f, BoundsMargin = 20f, CeilingAboveMap = 60f;
        const int TerrainMask = R26BotWorldUnity.Mask;
        const string WeaponName = "ULTRALIGHT";

        // Gondola-space anchors (metres), matching tools/speed-vehicles/ultralight_model.py.
        internal static readonly Vector3 Eye = new Vector3(0, 1.43f, 0), Hub = new Vector3(0, 1.95f, -.05f);
        internal static readonly Vector3 TurretPivot = new Vector3(0, .205f, .985f), RotorInDuct = new Vector3(0, .062f, 0);
        static readonly Vector3 HullLow = new Vector3(0, .52f, .3f), HullHigh = new Vector3(0, 1.6f, -.15f);
        static readonly Vector3 HandleRest = new Vector3(0, 1.71f, .38f);
        internal static readonly Vector3[] Ducts =
        {
            new Vector3(-1.45f, 1.95f, 1.25f), new Vector3(1.45f, 1.95f, 1.25f),
            new Vector3(-1.45f, 1.95f, -1.5f), new Vector3(1.45f, 1.95f, -1.5f),
        };
        static readonly Vector3[] Muzzles = { new Vector3(-.064f, -.012f, .70f), new Vector3(.064f, -.012f, .70f) };
        // Airframe hit volumes for bot rounds (gondola space): keel, spine, ducts, wing lobes. The open cage is not one:
        // rounds there reach the pilot. A box covers the drilled side panels (they shield the pilot's legs).
        static readonly Vector4[] Airframe =
        {
            new Vector4(0, .33f, -.25f, .38f), new Vector4(0, .33f, .35f, .38f), new Vector4(0, .36f, .9f, .30f),
            new Vector4(0, 1.95f, -1.9f, .25f), new Vector4(0, 1.95f, -.9f, .25f), new Vector4(0, 1.95f, .3f, .25f),
            new Vector4(-1.45f, 1.95f, 1.25f, .62f), new Vector4(1.45f, 1.95f, 1.25f, .62f),
            new Vector4(-1.45f, 1.95f, -1.5f, .62f), new Vector4(1.45f, 1.95f, -1.5f, .62f),
            new Vector4(-.75f, 1.9f, -.15f, .45f), new Vector4(.75f, 1.9f, -.15f, .45f),
            new Vector4(-2.6f, 1.88f, .9f, .45f), new Vector4(2.6f, 1.88f, .9f, .45f),
            new Vector4(-2.6f, 1.88f, -1.1f, .45f), new Vector4(2.6f, 1.88f, -1.1f, .45f),
            new Vector4(-2.95f, 1.88f, -.1f, .35f), new Vector4(2.95f, 1.88f, -.1f, .35f),
        };
        static readonly Vector3 PanelMin = new Vector3(-.44f, .43f, -.47f), PanelMax = new Vector3(.44f, .91f, .9f);
        static readonly Vector3 BoundCentre = new Vector3(0, 1.2f, 0);
        const float BoundRadius = 3.7f;
        static readonly Color Volt = new Color(.84f, 1f, .2f), Pink = new Color(1f, .16f, .52f), Dark = new Color(.06f, .06f, .07f);

        enum Phase { Flying, Releasing, Wreck, Gone }

        internal static SpeedUltralight Active { get; private set; }

        readonly SpeedDroneVisuals visuals;
        readonly R23VRRig rig;
        readonly System.Func<float, R23PilotSeatPose?> seatReader;
        readonly System.Action<Vector3, float> impulseHandler;
        readonly Transform root, frame, turret;
        readonly Transform[] ducts = new Transform[4], rotors = new Transform[4];
        readonly Renderer[] cells = new Renderer[8];
        readonly Transform[] flashes = new Transform[2];
        readonly LineRenderer laser, reticle;
        readonly LineRenderer[] tracers = new LineRenderer[10];
        readonly Vector3[] tracerFrom = new Vector3[10], tracerDir = new Vector3[10];
        readonly float[] tracerLength = new float[10], tracerAge = new float[10];
        readonly AudioSource source;
        readonly bool hasBounds;
        readonly Bounds bounds;
        readonly R26EjectHandleState ejectHandle = new R26EjectHandleState();
        R26VehicleEjectHandleView ejectView;

        Phase phase;
        Vector3 position, velocity, releaseVelocity, aimDirection;
        float yaw, yawRate, speed, setSpeed, pathAngle, pathCommand, liftOff, pendingBoost;
        float health = MaxHealth, age, lastHitAt = -1f, phaseAge, fireCooldown, flashTime, warnBeep;
        float bank, framePitch, rotorAngle, throttleShown, ductTilt;
        int barrel, nextTracer, litShown = -1, colourShown = -1, hudSeconds = -1, hudHull = -1;
        bool aimReady, gripActive, blownUp;
        bool throttleLatched = true, turnLatched = true, bankLatched = true, pitchLatched = true;
        float neutralPitch, neutralRoll, neutralPush;
        string hudLabel = string.Empty;

        internal Vector3 Position => position;
        /// <summary>True while someone sits in it (sticks and triggers belong to the aircraft).</summary>
        internal bool Seated => phase == Phase.Flying || phase == Phase.Releasing;
        /// <summary>True while bot rounds can strike the airframe.</summary>
        internal bool Alive => phase == Phase.Flying && health > 0f;
        internal string HudLabel => hudLabel;
        internal int RoundsFired { get; private set; }

        internal static bool TrySpawn(SpeedDroneVisuals visuals, R23VRRig rig, Bounds? mapBounds, AudioClip buzz, out SpeedUltralight craft)
        {
            craft = null;
            if (rig == null || rig.Head == null || !SpeedUltralightArt.Ready) return false;
            var head = rig.Head.transform;
            Vector3 eye = head.position;
            Vector3 forward = Vector3.ProjectOnPlane(head.forward, Vector3.up);
            if (forward.sqrMagnitude < .01f) forward = Vector3.ProjectOnPlane(head.up, Vector3.up);
            if (forward.sqrMagnitude < .01f) forward = Vector3.forward;
            forward.Normalize();
            float yaw = Mathf.Atan2(forward.x, forward.z) * Mathf.Rad2Deg;
            var seat = Quaternion.Euler(0, yaw, 0);
            Vector3 right = seat * Vector3.right;
            Vector3 v = rig.MotionVelocity;
            if (!(v.sqrMagnitude < 1e6f)) v = Vector3.zero;
            // Warp Speed playtest 1: never deploy high in the air. On (or just above) the ground it sits on its skids
            // under you; in flight it catches you where you are.
            bool ground = Physics.Raycast(eye + Vector3.up * .05f, Vector3.down, out var floor, 2.6f, TerrainMask, QueryTriggerInteraction.Ignore)
                && floor.normal.y > .55f && v.y < 3f;
            Vector3 basis = ground ? floor.point : eye - Eye;
            for (int i = 0; i < 5; i++)
            {
                Vector3 offset = i == 1 ? right * 1.3f : i == 2 ? -right * 1.3f : i == 3 ? -forward * 1.4f : i == 4 ? Vector3.up * 1.2f : Vector3.zero;
                if (ground && i == 4) continue;
                Vector3 g = basis + offset;
                if (ground && i > 0)
                {
                    if (!Physics.Raycast(g + Vector3.up * 1.6f, Vector3.down, out var spot, 3.2f, TerrainMask, QueryTriggerInteraction.Ignore) || spot.normal.y < .55f) continue;
                    g = spot.point;
                }
                if (!Clear(g, seat)) continue;
                // Never form through a wall: the new seat must be in plain sight of the eye.
                if (i > 0 && Physics.Linecast(eye, g + Eye, TerrainMask, QueryTriggerInteraction.Ignore)) continue;
                craft = new SpeedUltralight(visuals, rig, g, yaw, ground ? Vector3.zero : v, ground, mapBounds, buzz);
                return true;
            }
            return false;
        }

        static bool Clear(Vector3 g, Quaternion seat)
        {
            Vector3 lift = Vector3.up * .06f;
            return !Physics.CheckCapsule(g + seat * HullLow + lift, g + seat * HullHigh, HullRadius - .04f, TerrainMask, QueryTriggerInteraction.Ignore)
                && !Physics.CheckSphere(g + seat * Hub, .4f, TerrainMask, QueryTriggerInteraction.Ignore);
        }

        SpeedUltralight(SpeedDroneVisuals visuals, R23VRRig rig, Vector3 at, float yaw, Vector3 v, bool grounded, Bounds? mapBounds, AudioClip buzz)
        {
            this.visuals = visuals;
            this.rig = rig;
            position = at;
            this.yaw = yaw;
            velocity = v;
            speed = Mathf.Min(v.magnitude, TopSpeed);
            setSpeed = Mathf.Min(new Vector2(v.x, v.z).magnitude, MaxSetSpeed);
            pathAngle = pathCommand = speed > HoverBelow ? Mathf.Clamp(Mathf.Asin(Mathf.Clamp(v.y / Mathf.Max(speed, .01f), -1f, 1f)) * Mathf.Rad2Deg, -AnglePathLimit, AnglePathLimit) : 0f;
            liftOff = grounded ? LiftOffSeconds : 0f;
            aimDirection = Quaternion.Euler(0, yaw, 0) * Vector3.forward;
            hasBounds = mapBounds.HasValue;
            if (hasBounds) bounds = mapBounds.Value;

            root = visuals.Node("WARP ULTRALIGHT");
            root.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0));
            SpeedUltralightArt.Add(root, "Gyro gondola", "gondola");
            SpeedUltralightArt.Add(root, "Gondola lamps", "glow");
            turret = visuals.Node("Chin cannon pivot", root);
            turret.localPosition = TurretPivot;
            SpeedUltralightArt.Add(turret, "Chin cannons", "turret");
            frame = visuals.Node("Gimballed frame", root);
            frame.localPosition = Hub;
            SpeedUltralightArt.Add(frame, "Spine, arms and moth wings", "frame");
            SpeedUltralightArt.Add(frame, "Wingtip lamps", "frameglow");
            for (int i = 0; i < 4; i++)
            {
                ducts[i] = visuals.Node("Ducted rotor pod", frame);
                ducts[i].localPosition = Ducts[i] - Hub;
                SpeedUltralightArt.Add(ducts[i], "Duct", "duct");
                SpeedUltralightArt.Add(ducts[i], "Duct lamps", "ductglow");
                rotors[i] = visuals.Node("Rotor", ducts[i]);
                rotors[i].localPosition = RotorInDuct;
                rotors[i].localRotation = Quaternion.Euler(0, i * 37f, 0);
                SpeedUltralightArt.Add(rotors[i], "Rotor blades", "rotor");
            }
            // Dash fuel cells (CELLS in ultralight_model.py): drained one by one over the 40 s.
            for (int i = 0; i < cells.Length; i++)
            {
                cells[i] = visuals.Part(root, "Fuel cell", PrimitiveType.Cube, visuals.Green,
                    new Vector3(-.14f + i * .04f, 1.028f, .632f), new Vector3(.026f, .012f, .040f), new Vector3(-32f, 0, 0)).GetComponent<Renderer>();
            }
            for (int i = 0; i < 2; i++)
            {
                flashes[i] = visuals.Part(turret, "Muzzle flash", PrimitiveType.Sphere, visuals.Effects, Muzzles[i] + new Vector3(0, 0, .06f), Vector3.one * .16f);
                visuals.Tint(flashes[i].GetComponent<Renderer>(), SpeedDroneVisuals.Amber * 2.2f, .9f);
                flashes[i].gameObject.SetActive(false);
            }
            // Craft-local, so it rides with the cockpit even when the seat moves after the gun step in a frame.
            laser = visuals.Line(root, "Gun laser", visuals.Effects, .008f, 2);
            laser.useWorldSpace = false;
            visuals.Tint(laser, Volt, .28f);
            var reticleNode = visuals.Node("Gun reticle", root);
            reticle = visuals.Ring(reticleNode, "Reticle ring", visuals.Overlay, 1f);
            reticle.useWorldSpace = false;
            reticleNode.gameObject.SetActive(false);   // shown by the gun step once it has an aim point
            for (int i = 0; i < tracers.Length; i++)
            {
                tracers[i] = visuals.Line(root, "Cannon tracer", visuals.Effects, .14f, 2);
                tracers[i].useWorldSpace = true;
                tracers[i].endWidth = .05f;
                tracers[i].enabled = false;
            }

            source = root.gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.loop = true;
            source.spatialBlend = .35f;
            source.rolloffMode = AudioRolloffMode.Logarithmic;
            source.minDistance = 4f;
            source.maxDistance = 90f;
            source.dopplerLevel = 0f;
            source.volume = .32f;
            StartBuzz(buzz);

            seatReader = Seat;
            rig.ReadPilotSeat = seatReader;
            impulseHandler = OnImpulse;
            SpeedModifierBus.OnVelocityImpulseRequested += impulseHandler;
            Present(0f);
            Active = this;
        }

        internal void StartBuzz(AudioClip clip)
        {
            if (clip == null || source == null || source.isPlaying || phase != Phase.Flying) return;
            source.clip = clip;
            source.Play();
        }

        void OnImpulse(Vector3 direction, float speedDelta)
        {
            // Boost pads, rings and pickups the pilot flies through push the craft along its nose.
            if (phase == Phase.Flying && speedDelta > 0f && !float.IsInfinity(speedDelta)) pendingBoost += speedDelta * .6f;
        }

        // ------------------------------------------------------------------ rig seat (called from R23VRRig.Advance)

        R23PilotSeatPose? Seat(float dt)
        {
            if (phase == Phase.Releasing)
            {
                phase = Phase.Wreck;
                phaseAge = 0f;
                if (ReferenceEquals(rig.ReadPilotSeat, seatReader)) rig.ReadPilotSeat = null;
                return new R23PilotSeatPose { Eye = position + Eye, Yaw = yaw, Velocity = releaseVelocity, Release = true };
            }
            if (phase != Phase.Flying) return null;
            if (!rig.Paused && !rig.GameplayBlocked && dt > 0f) Fly(Mathf.Min(dt, .05f));
            Present(dt);
            return new R23PilotSeatPose { Eye = position + Eye, Yaw = yaw, Velocity = velocity };
        }

        void Fly(float dt)
        {
            ReadPilot(out float throttle, out float turn, out float pitchUp);
            bool acro = SpeedControlsConfig.DroneFlightMode == SpeedDroneFlightMode.Acro;
            float hover = Mathf.Clamp01((HoverBelow + 3f - speed) / 6f);
            hover = hover * hover * (3f - 2f * hover);

            // The throttle always acts from the current speed: back off after a climb or push on after a dive and it
            // bites at once instead of first winding the set speed through the gap.
            if (throttle < 0f && setSpeed > speed) setSpeed = speed;
            else if (throttle > 0f && setSpeed < speed) setSpeed = Mathf.Min(speed, MaxSetSpeed);
            setSpeed = Mathf.Clamp(setSpeed + throttle * SetSpeedRate * dt, 0f, MaxSetSpeed);
            throttleShown = throttle;
            if (liftOff > 0f) liftOff -= dt;

            float turnRate = turn * (acro ? AcroTurnRate : AngleTurnRate);
            yawRate = Mathf.Lerp(yawRate, turnRate, 1f - Mathf.Exp(-dt / .15f));
            yaw = Mathf.Repeat(yaw + yawRate * dt, 360f);

            float limit = acro ? AcroPathLimit : AnglePathLimit;
            if (acro) pathCommand = Mathf.MoveTowards(Mathf.Clamp(pathCommand + pitchUp * AcroPitchRate * dt, -limit, limit), 0f, hover * 90f * dt);
            else pathCommand = pitchUp * limit * (1f - hover);
            pathAngle = Mathf.Lerp(pathAngle, pathCommand, 1f - Mathf.Exp(-dt / .35f));

            float sinPath = Mathf.Sin(pathAngle * Mathf.Deg2Rad);
            float accel = Mathf.Clamp(SpeedGain * (setSpeed - speed), -AirBrake, FullThrust) - Gravity * sinPath * (1f - hover);
            if (throttle < -.1f) accel = Mathf.Min(accel, AirBrake * throttle);   // stick held back = air brake, not a slow coast
            speed = Mathf.Clamp(speed + accel * dt + pendingBoost, 0f, TopSpeed);
            pendingBoost = 0f;

            Vector3 target = Quaternion.Euler(-pathAngle, yaw, 0f) * Vector3.forward * speed;
            target.y += liftOff > 0f ? LiftOffClimb : pitchUp * HoverClimb * hover;
            velocity = Vector3.Lerp(velocity, target, 1f - Mathf.Exp(-dt / SlipSeconds));

            if (hasBounds)
            {
                Vector3 min = bounds.min - new Vector3(BoundsMargin, 0, BoundsMargin), max = bounds.max + new Vector3(BoundsMargin, 0, BoundsMargin);
                float ceiling = bounds.max.y + CeilingAboveMap;
                if (position.x < min.x && velocity.x < 0f) velocity.x = 0f;
                if (position.x > max.x && velocity.x > 0f) velocity.x = 0f;
                if (position.z < min.z && velocity.z < 0f) velocity.z = 0f;
                if (position.z > max.z && velocity.z > 0f) velocity.z = 0f;
                if (position.y > ceiling && velocity.y > 0f) velocity.y = 0f;
            }

            float impact = Move(dt);
            if (impact > 6f)
            {
                // Scrapes hurt the airframe but a crash alone never destroys it (the helicopter's crash floor rule).
                health = Mathf.Max(Mathf.Min(health, 1f), health - R25VehicleKinds.ImpactDamage(impact) * .6f);
                speed = Mathf.Min(speed, velocity.magnitude);
                SpeedModifierBus.RaiseSfx("momentum_hit", position + Eye, Mathf.Clamp01(.35f + impact * .03f));
                Haptic(-1, Mathf.Clamp01(.3f + impact * .04f), .12f);
            }
        }

        float Move(float dt)
        {
            float impact = 0f;
            var seat = Quaternion.Euler(0, yaw, 0);
            Vector3 delta = velocity * dt;
            if (Physics.CheckCapsule(position + seat * HullLow, position + seat * HullHigh, HullRadius - .06f, TerrainMask, QueryTriggerInteraction.Ignore))
            {
                // Started inside something (a moving build, a spawn edge): rise out of it rather than freeze.
                position += delta + Vector3.up * (3f * dt);
                return 0f;
            }
            for (int i = 0; i < 3 && delta.sqrMagnitude > 1e-8f; i++)
            {
                float distance = delta.magnitude;
                Vector3 direction = delta / distance;
                if (!Sweep(seat, direction, distance + Skin, out var hit))
                {
                    position += delta;
                    break;
                }
                float travel = Mathf.Max(0f, hit.distance - Skin);
                position += direction * travel;
                float into = Vector3.Dot(velocity, hit.normal);
                if (into < 0f)
                {
                    impact = Mathf.Max(impact, -into);
                    velocity -= hit.normal * into * (-into > 6f ? 1.25f : 1f);
                }
                delta = Vector3.ProjectOnPlane(delta - direction * travel, hit.normal);
            }
            return impact;
        }

        // Gondola capsule plus one capsule through each duct pair, so the ducts (which reach 1.9 m ahead of the seat,
        // at eye height) stop at walls too. The thin wing lobes beyond them are not swept and may graze geometry.
        bool Sweep(Quaternion seat, Vector3 direction, float distance, out RaycastHit nearest)
        {
            nearest = default;
            bool found = false;
            for (int shape = 0; shape < 3; shape++)
            {
                Vector3 a = shape == 0 ? HullLow : Ducts[shape * 2 - 2], b = shape == 0 ? HullHigh : Ducts[shape * 2 - 1];
                float radius = shape == 0 ? HullRadius : DuctRadius;
                if (!Physics.CapsuleCast(position + seat * a, position + seat * b, radius, direction, out var hit, distance, TerrainMask, QueryTriggerInteraction.Ignore))
                    continue;
                if (found && hit.distance >= nearest.distance) continue;
                nearest = hit;
                found = true;
            }
            return found;
        }

        void ReadPilot(out float throttle, out float turn, out float pitchUp)
        {
            throttle = turn = pitchUp = 0f;
            if (!rig.DisplayRunning)
            {
                var kb = Keyboard.current;
                if (kb == null || !Application.isFocused) return;
                throttle = (kb.wKey.isPressed ? 1f : 0f) - (kb.sKey.isPressed ? 1f : 0f);
                turn = (kb.dKey.isPressed ? 1f : 0f) - (kb.aKey.isPressed ? 1f : 0f);
                pitchUp = (kb.upArrowKey.isPressed ? 1f : 0f) - (kb.downArrowKey.isPressed ? 1f : 0f);
                return;
            }
            var left = rig.LeftInput;
            var right = rig.RightInput;
            bool both = left.Tracked && right.Tracked && left.Grip > .55f && right.Grip > .55f;
            var mode = SpeedControlsConfig.DroneControlMode;
            if (mode == SpeedDroneControlMode.BothGripsTilt || (mode == SpeedDroneControlMode.Either && both))
            {
                // Handlebars: squeeze both grips; tilt both forward/back = pitch, roll them (or raise one hand) = turn,
                // push both hands forward / pull back from the squeeze pose = raise / lower the set speed.
                if (!both || rig.Left == null || rig.Right == null || rig.Head == null) { gripActive = false; return; }
                var head = rig.Head.transform;
                Vector3 headForward = Vector3.ProjectOnPlane(head.forward, Vector3.up);
                if (headForward.sqrMagnitude < .01f) headForward = rig.transform.forward;
                headForward.Normalize();
                float pitch = (Mathf.Asin(Mathf.Clamp(rig.Left.forward.y, -1f, 1f)) + Mathf.Asin(Mathf.Clamp(rig.Right.forward.y, -1f, 1f))) * .5f;
                float roll = -(rig.Left.right.y + rig.Right.right.y) * .5f * .65f + (rig.Left.position.y - rig.Right.position.y) * 1.4f * .65f;
                float push = Vector3.Dot((rig.Left.position + rig.Right.position) * .5f - head.position, headForward);
                if (!gripActive) { gripActive = true; neutralPitch = pitch; neutralRoll = roll; neutralPush = push; }
                pitchUp = Expo((pitch - neutralPitch) / .5f);
                turn = Expo((roll - neutralRoll) / .5f);
                throttle = Expo((push - neutralPush) / .16f);
            }
            else
            {
                // Mode 2: left Y set speed, left X yaw, right Y pitch (push = nose up; INVERT GLIDE ANGLE = push nose down), right X bank-turn. Each axis
                // stays at zero until its stick has come back near the centre once (a stick still held from running
                // or flying must not throw the craft on deploy).
                gripActive = false;
                float lx = Unlatch(ref turnLatched, Finite(left.StickX)), ly = Unlatch(ref throttleLatched, Finite(left.StickY));
                float rx = Unlatch(ref bankLatched, Finite(right.StickX)), ry = Unlatch(ref pitchLatched, Finite(right.StickY));
                throttle = Expo(ly);
                turn = Mathf.Clamp(Expo(lx) + Expo(rx), -1f, 1f);
                pitchUp = Expo(ry);
            }
            if (SpeedControlsConfig.InvertPitch) pitchUp = -pitchUp;
        }

        static float Finite(float value) => float.IsFinite(value) ? value : 0f;

        static float Unlatch(ref bool latched, float value)
        {
            if (latched && Mathf.Abs(value) < .2f) latched = false;
            return latched ? 0f : value;
        }

        static float Expo(float v, float expo = .35f)
        {
            float s = Mathf.Sign(v);
            float a = Mathf.Abs(Mathf.Clamp(v, -1f, 1f));
            if (a < .06f) return 0f;
            a = (a - .06f) / .94f;
            return s * (a * (1f - expo) + a * a * a * expo);
        }

        void Present(float dt)
        {
            root.SetPositionAndRotation(position, Quaternion.Euler(0, yaw, 0));
            float hover = Mathf.Clamp01((HoverBelow + 3f - speed) / 6f);
            float k = dt > 0f ? 1f - Mathf.Exp(-dt / .2f) : 1f;
            // Only the frame banks and pitches; the gondola (and the pilot's head) stays level.
            bank = Mathf.Lerp(bank, Mathf.Clamp(yawRate / AcroTurnRate, -1f, 1f) * 38f * (.35f + .65f * (1f - hover)), k);
            framePitch = Mathf.Lerp(framePitch, pathAngle * .7f, k);
            frame.localRotation = Quaternion.Euler(-framePitch, 0f, 0f) * Quaternion.Euler(0f, 0f, -bank);
            ductTilt = Mathf.Lerp(ductTilt, Mathf.Clamp(4f + 38f * speed / MaxSetSpeed + throttleShown * 10f, -10f, 60f), k);
            rotorAngle = Mathf.Repeat(rotorAngle + dt * (900f + 700f * Mathf.Clamp01(speed / MaxSetSpeed) + 300f * Mathf.Abs(throttleShown)), 360f);
            for (int i = 0; i < 4; i++)
            {
                ducts[i].localRotation = Quaternion.Euler(ductTilt, 0f, 0f);
                rotors[i].localRotation = Quaternion.Euler(0f, (i % 2 == 0 ? rotorAngle : -rotorAngle) + i * 37f, 0f);
            }
            if (source != null) source.pitch = .52f + .34f * Mathf.Clamp01(speed / MaxSetSpeed) + .12f * Mathf.Abs(throttleShown);
        }

        // ------------------------------------------------------------------ per frame (SpeedKillstreakManager.Step)

        /// <summary>Gun, exit handle, cells, timers, wreck. Returns false once the craft is gone.</summary>
        internal bool Step(float dt, R26BotRuntime bots, List<SpeedTargetInfo> targets)
        {
            age += dt;
            phaseAge += dt;
            StepTracers(dt);
            switch (phase)
            {
                case Phase.Flying:
                    // The rig stopped asking for the seat (disabled, or another system took it): end cleanly.
                    if (!ReferenceEquals(rig.ReadPilotSeat, seatReader)) { phase = Phase.Wreck; phaseAge = 0f; break; }
                    if (health <= 0f) { blownUp = true; Release(ExitPop + 1.5f); return true; }
                    if (age >= Duration) { Release(1.5f); return true; }
                    StepGun(dt, bots, targets);
                    StepHandle(dt);
                    StepCells();
                    float left = Duration - age;
                    if (left <= WarnSeconds)
                    {
                        warnBeep -= dt;
                        if (warnBeep <= 0f) { warnBeep = 1f; SpeedModifierBus.RaiseSfx("uav_ping", position + Eye, .45f); }
                    }
                    UpdateHud();
                    return true;
                case Phase.Releasing:
                    // The rig takes the release on its next Advance; if it never does, finish anyway.
                    if (phaseAge > .3f) { phase = Phase.Wreck; phaseAge = 0f; if (ReferenceEquals(rig.ReadPilotSeat, seatReader)) rig.ReadPilotSeat = null; }
                    return true;
                case Phase.Gone:
                    return false;
            }
            // Wreck: the empty craft falls away from the launched pilot, then pops (harmless).
            HideGun();
            velocity += Vector3.down * Gravity * dt;
            velocity *= Mathf.Exp(-.4f * dt);
            Move(dt);
            bank = Mathf.MoveTowards(bank, 55f, 60f * dt);
            Present(dt);
            if (phaseAge >= (blownUp ? .3f : WreckSeconds))
            {
                visuals.Explosion(position + Vector3.up * 1.2f, blownUp ? 5f : 3.2f);
                SpeedModifierBus.RaiseSfx("fpv_explode", position + Vector3.up * 1.2f, blownUp ? .9f : .5f);
                phase = Phase.Gone;
                return false;
            }
            return true;
        }

        void Release(float pop)
        {
            if (phase != Phase.Flying) return;
            var seat = Quaternion.Euler(0, yaw, 0);
            // Exiting keeps the craft's momentum (a mid-air exit is a launch). Parked or creeping, step out to the side.
            releaseVelocity = velocity.magnitude < 4f ? seat * new Vector3(3.2f, 0f, 0f) + Vector3.up * 4f : velocity + Vector3.up * pop;
            phase = Phase.Releasing;
            phaseAge = 0f;
            hudLabel = string.Empty;
            if (source != null) source.Stop();
            HideGun();
            SpeedModifierBus.RaiseSfx("glider_open", position + Eye, .6f);
            Haptic(-1, .6f, .1f);
        }

        /// <summary>Pilot asked to leave (handle, killstreak gesture, keyboard X).</summary>
        internal void Exit() => Release(ExitPop);

        /// <summary>The pilot died or the match reset: the seat ends now and the craft pops where it is (no damage).</summary>
        internal void Abort()
        {
            if (phase == Phase.Gone) return;
            bool seated = phase == Phase.Flying;
            phase = Phase.Gone;
            if (ReferenceEquals(rig.ReadPilotSeat, seatReader)) rig.ReadPilotSeat = null;
            if (seated && root != null)
            {
                visuals.Explosion(position + Vector3.up * 1.2f, 3.2f);
                SpeedModifierBus.RaiseSfx("fpv_explode", position + Vector3.up * 1.2f, .6f);
            }
        }

        internal void TakeDamage(float amount)
        {
            if (phase != Phase.Flying || !(amount > 0f) || float.IsInfinity(amount)) return;
            health -= amount;
            if (age - lastHitAt > .09f)
            {
                lastHitAt = age;
                Haptic(-1, .35f, .04f);
                SpeedModifierBus.RaiseSfx("momentum_hit", position + Eye, .22f);
            }
        }

        // ------------------------------------------------------------------ gun

        void StepGun(float dt, R26BotRuntime bots, List<SpeedTargetInfo> targets)
        {
            int hand = rig.PrimaryHand == 0 ? 0 : 1;
            var input = hand == 0 ? rig.LeftInput : rig.RightInput;
            var node = hand == 0 ? rig.Left : rig.Right;
            Vector3 wanted;
            bool trigger;
            if (!rig.DisplayRunning)
            {
                wanted = rig.Head.transform.forward;
                var kb = Keyboard.current;
                trigger = kb != null && Application.isFocused && kb.fKey.isPressed;
            }
            else
            {
                if (!input.Tracked || node == null) { aimReady = false; HideGun(); return; }
                bool aimTracked = hand == 0 ? rig.LeftAimTracked : rig.RightAimTracked;
                wanted = (aimTracked ? (hand == 0 ? rig.LeftAimRotation : rig.RightAimRotation) : node.rotation) * Vector3.forward;
                trigger = input.Trigger > .55f;
            }
            // Clamp to a 40 degree cone around the nose (seat frame: yaw only).
            var seat = Quaternion.Euler(0, yaw, 0);
            Vector3 local = Quaternion.Inverse(seat) * wanted;
            float cos = Mathf.Cos(ConeDegrees * Mathf.Deg2Rad);
            if (!(local.sqrMagnitude > .0001f)) local = Vector3.forward;
            local.Normalize();
            if (local.z < cos)
            {
                Vector2 radial = new Vector2(local.x, local.y);
                if (radial.sqrMagnitude < 1e-6f) radial = Vector2.right;
                radial.Normalize();
                float sin = Mathf.Sin(ConeDegrees * Mathf.Deg2Rad);
                local = new Vector3(radial.x * sin, radial.y * sin, cos);
            }
            Vector3 target = seat * local;
            aimDirection = aimReady ? Vector3.Slerp(aimDirection, target, 1f - Mathf.Exp(-dt / .045f)).normalized : target;
            aimReady = true;
            turret.rotation = Quaternion.LookRotation(aimDirection, Vector3.up);

            Vector3 muzzle = turret.TransformPoint(0f, -.012f, .70f);
            float reach = Physics.Raycast(muzzle, aimDirection, out var hit, Range, TerrainMask, QueryTriggerInteraction.Ignore) ? hit.distance : 45f;
            reach = Mathf.Clamp(reach, 3f, 120f);
            Vector3 point = muzzle + aimDirection * reach;
            laser.enabled = true;
            laser.SetPosition(0, root.InverseTransformPoint(muzzle));
            laser.SetPosition(1, root.InverseTransformPoint(point));
            var ring = reticle.transform.parent;
            ring.gameObject.SetActive(true);
            ring.SetPositionAndRotation(point, Quaternion.LookRotation(aimDirection) * Quaternion.Euler(90f, 0f, 0f));
            ring.localScale = Vector3.one * Mathf.Max(.12f, reach * .022f);
            reticle.widthMultiplier = Mathf.Max(.012f, reach * .0024f);

            flashTime -= dt;
            if (flashTime <= 0f) { flashes[0].gameObject.SetActive(false); flashes[1].gameObject.SetActive(false); }
            fireCooldown -= dt;
            if (!trigger) { fireCooldown = Mathf.Max(0f, fireCooldown); return; }
            if (fireCooldown > 0f) return;
            if (bots != null) bots.CollectLiveTargets(targets);
            else targets.Clear();
            for (int shots = 0; shots < 2 && fireCooldown <= 0f; shots++)
            {
                Shoot(bots, targets);
                fireCooldown += FireInterval;
            }
        }

        void Shoot(R26BotRuntime bots, List<SpeedTargetInfo> targets)
        {
            barrel = 1 - barrel;
            RoundsFired++;
            Vector3 muzzle = turret.TransformPoint(Muzzles[barrel]);
            Vector3 direction = aimDirection;
            float limit = Range;
            if (Physics.Raycast(muzzle, direction, out var hit, Range, TerrainMask, QueryTriggerInteraction.Ignore)) limit = hit.distance;
            if (SkyRoads.SpeedSkyRoads.RaycastRoads(muzzle, direction, limit, out float road, out _)) limit = road;   // item 13: trails stop rounds
            int struck = -1;
            bool headshot = false;
            float best = limit;
            for (int i = 0; i < targets.Count; i++)
            {
                var t = targets[i];
                if (!t.Alive) continue;
                Vector3 feet = t.Position, skull = t.HeadPosition;
                float body = Entry(muzzle, direction, feet + Vector3.up * .9f, .42f);
                body = Mathf.Min(body, Entry(muzzle, direction, feet + Vector3.up * 1.3f, .32f));
                float head = Entry(muzzle, direction, skull, .19f);
                float entry = Mathf.Min(body, head);
                if (entry >= best) continue;
                best = entry;
                struck = t.BotIndex;
                headshot = head <= body;
            }
            Vector3 end = muzzle + direction * best;
            if (struck >= 0 && bots != null) bots.ApplyKillstreakDamage(struck, RoundDamage, end, WeaponName, headshot);
            SpawnTracer(muzzle, direction, best);
            flashes[barrel].gameObject.SetActive(true);
            flashes[barrel].localRotation = Quaternion.Euler(0f, 0f, age * 2200f);
            flashTime = .045f;
            SpeedModifierBus.RaiseSfx("ground_drone_fire", muzzle, .5f);
        }

        static float Entry(Vector3 origin, Vector3 direction, Vector3 centre, float radius)
            => R26RemoteAimVolumes.SphereEntry(origin.x, origin.y, origin.z, direction.x, direction.y, direction.z, centre.x, centre.y, centre.z, radius);

        void SpawnTracer(Vector3 from, Vector3 direction, float length)
        {
            int i = nextTracer;
            nextTracer = (nextTracer + 1) % tracers.Length;
            tracerFrom[i] = from;
            tracerDir[i] = direction;
            tracerLength[i] = Mathf.Max(.5f, length);
            tracerAge[i] = 0f;
            visuals.Tint(tracers[i], (barrel == 0 ? Pink : Volt) * 1.8f, .9f);
            tracers[i].enabled = true;
            tracers[i].SetPosition(0, from);
            tracers[i].SetPosition(1, from);
        }

        void StepTracers(float dt)
        {
            for (int i = 0; i < tracers.Length; i++)
            {
                if (!tracers[i].enabled) continue;
                tracerAge[i] += dt;
                float headAt = Mathf.Min(tracerLength[i], tracerAge[i] * TracerSpeed);
                float tailAt = Mathf.Max(0f, tracerAge[i] * TracerSpeed - TracerLength);
                if (tailAt >= tracerLength[i]) { tracers[i].enabled = false; continue; }
                tracers[i].SetPosition(0, tracerFrom[i] + tracerDir[i] * tailAt);
                tracers[i].SetPosition(1, tracerFrom[i] + tracerDir[i] * headAt);
            }
        }

        void HideGun()
        {
            if (laser != null) laser.enabled = false;
            if (reticle != null) reticle.transform.parent.gameObject.SetActive(false);
            for (int i = 0; i < flashes.Length; i++) if (flashes[i] != null) flashes[i].gameObject.SetActive(false);
            if (ejectView != null) ejectView.Show(Vector3.zero, Vector3.forward, 0f, false, false);
        }

        // ------------------------------------------------------------------ exit handle, cells, HUD

        void StepHandle(float dt)
        {
            if (!rig.DisplayRunning || rig.Left == null || rig.Right == null) return;
            if (ejectView == null) ejectView = R26VehicleEjectHandleView.Create(root, "Ultralight eject handle");
            bool lok = rig.LeftInput.Tracked, rok = rig.RightInput.Tracked;
            Vector3 l = root.InverseTransformPoint(rig.Left.position), r = root.InverseTransformPoint(rig.Right.position);
            bool eject = ejectHandle.Step(dt, HandleRest.x, HandleRest.y, HandleRest.z,
                new R26SeatHand(lok, l.x, l.y, l.z, rig.LeftInput.Grip), new R26SeatHand(rok, r.x, r.y, r.z, rig.RightInput.Grip));
            int hand = ejectHandle.Hand;
            if (ejectHandle.GrabbedNow) { Haptic(hand, .35f, .05f); ejectView.Click(1.7f); }
            if (ejectHandle.HapticSteps > 0) Haptic(hand, .15f, .03f);
            if (ejectHandle.CrossedThreshold || eject) { Haptic(hand, 1f, .08f); ejectView.Click(1f); }
            ejectView.Show(root.TransformPoint(HandleRest), root.forward, ejectHandle.Pull, ejectHandle.Grabbed, !eject);
            if (eject) Exit();
        }

        /// <summary>True while a hand is on (or reaching for) the overhead handle: its grip belongs to the handle.</summary>
        internal bool HandleBusy(int hand) => ejectHandle.Grabbed && ejectHandle.Hand == hand;

        void StepCells()
        {
            float fraction = Mathf.Clamp01((Duration - age) / Duration);
            int lit = Mathf.CeilToInt(fraction * cells.Length);
            bool blinkOff = Duration - age <= WarnSeconds && Mathf.Repeat(age * 3f, 1f) > .55f;
            if (blinkOff) lit = Mathf.Max(0, lit - 1);
            int colour = Mathf.Clamp(Mathf.CeilToInt(health / MaxHealth * 4f), 0, 4);
            if (lit == litShown && colour == colourShown) return;
            litShown = lit;
            colourShown = colour;
            Color on = Color.Lerp(Pink, Volt, colour / 4f) * 1.6f;
            for (int i = 0; i < cells.Length; i++) visuals.Tint(cells[i], i < lit ? on : Dark);
        }

        void UpdateHud()
        {
            int seconds = Mathf.CeilToInt(Mathf.Max(0f, Duration - age));
            int hull = Mathf.Clamp(Mathf.CeilToInt(health / MaxHealth * 20f) * 5, 0, 100);
            if (seconds == hudSeconds && hull == hudHull) return;
            hudSeconds = seconds;
            hudHull = hull;
            hudLabel = "ULTRALIGHT " + seconds + "s  HULL " + hull + "%";
        }

        static void Haptic(int hand, float amplitude, float seconds)
        {
            for (int i = 0; i < 2; i++)
            {
                if (hand >= 0 && i != hand) continue;
                var device = UnityEngine.XR.InputDevices.GetDeviceAtXRNode(i == 0 ? UnityEngine.XR.XRNode.LeftHand : UnityEngine.XR.XRNode.RightHand);
                if (device.isValid) device.SendHapticImpulse(0u, amplitude, seconds);
            }
        }

        // ------------------------------------------------------------------ bot rounds (R26BotCombat bullet loop)

        /// <summary>
        /// Distance along a bot round (unit direction) to the airframe, if it strikes it before <paramref name="limit"/>.
        /// The open cockpit is not airframe: rounds through it reach the pilot's own hit volumes.
        /// </summary>
        internal bool AirframeEntry(Vector3 from, Vector3 direction, float limit, out float entry)
        {
            entry = float.PositiveInfinity;
            if (!Alive) return false;
            var inverse = Quaternion.Inverse(Quaternion.Euler(0, yaw, 0));
            Vector3 o = inverse * (from - position), d = inverse * direction;
            if (SphereEntryLocal(o, d, BoundCentre, BoundRadius) > limit && (o - BoundCentre).sqrMagnitude > BoundRadius * BoundRadius) return false;
            float best = limit;
            for (int i = 0; i < Airframe.Length; i++)
            {
                var s = Airframe[i];
                float e = SphereEntryLocal(o, d, new Vector3(s.x, s.y, s.z), s.w);
                if (e < best) best = e;
            }
            float box = BoxEntry(o, d, PanelMin, PanelMax);
            if (box < best) best = box;
            if (!(best < limit)) return false;
            entry = best;
            return true;
        }

        static float SphereEntryLocal(Vector3 o, Vector3 d, Vector3 c, float r)
            => R26RemoteAimVolumes.SphereEntry(o.x, o.y, o.z, d.x, d.y, d.z, c.x, c.y, c.z, r);

        static float BoxEntry(Vector3 o, Vector3 d, Vector3 min, Vector3 max)
        {
            float near = 0f, far = float.PositiveInfinity;
            for (int axis = 0; axis < 3; axis++)
            {
                float origin = o[axis], dir = d[axis], lo = min[axis], hi = max[axis];
                if (Mathf.Abs(dir) < 1e-7f)
                {
                    if (origin < lo || origin > hi) return float.PositiveInfinity;
                    continue;
                }
                float t0 = (lo - origin) / dir, t1 = (hi - origin) / dir;
                if (t0 > t1) { float swap = t0; t0 = t1; t1 = swap; }
                near = Mathf.Max(near, t0);
                far = Mathf.Min(far, t1);
                if (near > far) return float.PositiveInfinity;
            }
            return near;
        }

        internal void Dispose()
        {
            if (phase != Phase.Gone) Abort();
            if (ReferenceEquals(rig.ReadPilotSeat, seatReader)) rig.ReadPilotSeat = null;
            SpeedModifierBus.OnVelocityImpulseRequested -= impulseHandler;
            if (Active == this) Active = null;
            if (root != null)
            {
                root.gameObject.SetActive(false);
                Object.Destroy(root.gameObject);
            }
        }
    }
}
#endif
