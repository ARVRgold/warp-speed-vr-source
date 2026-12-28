#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Traversal;
using Ashfall.Modules.Player;
using UnityEngine;
using UnityEngine.XR;
using UnityEngine.XR.OpenXR;
using Ashfall.Integration.Playable.Activities;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.Climbing;
using Ashfall.Integration.Playable.Calibration;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Modules.Flight;
using InputDevice=UnityEngine.XR.InputDevice;
namespace Ashfall.Integration.Playable
{
    [DefaultExecutionOrder(-200)]
    public sealed partial class R23VRRig:MonoBehaviour
    {
        public Camera Head {get;private set;}
        public Transform TrackingOrigin {get;private set;}
        public Transform Left {get;private set;}
        public Transform Right {get;private set;}
        public bool Tracking {get;private set;}
        public bool DisplayRunning {get;private set;}
        public bool Paused {get;private set;}
        public float DistanceMoved {get;private set;}
        public string TrackingStatus {get;private set;}
        public HandSample LeftInput {get;private set;}
        public HandSample RightInput {get;private set;}
        public bool SessionFocused {get;private set;}
        // Keep the once-sampled aim-to-grip relation, rather than freezing a
        // world point before locomotion moves the controller's parent.
        Vector3 leftAimInGrip,rightAimInGrip;
        Quaternion leftAimRotationInGrip=Quaternion.identity,rightAimRotationInGrip=Quaternion.identity;
        public Vector3 LeftAimPosition {get{return Left==null?Vector3.zero:Left.TransformPoint(leftAimInGrip);}private set{leftAimInGrip=Left==null?Vector3.zero:Left.InverseTransformPoint(value);}}
        public Vector3 RightAimPosition {get{return Right==null?Vector3.zero:Right.TransformPoint(rightAimInGrip);}private set{rightAimInGrip=Right==null?Vector3.zero:Right.InverseTransformPoint(value);}}
        public Quaternion LeftAimRotation {get{return Left==null?Quaternion.identity:Left.rotation*leftAimRotationInGrip;}private set{leftAimRotationInGrip=Left==null?Quaternion.identity:Quaternion.Inverse(Left.rotation)*value;}}
        public Quaternion RightAimRotation {get{return Right==null?Quaternion.identity:Right.rotation*rightAimRotationInGrip;}private set{rightAimRotationInGrip=Right==null?Quaternion.identity:Quaternion.Inverse(Right.rotation)*value;}}
        public bool LeftAimTracked {get;private set;}public bool RightAimTracked {get;private set;}
        public bool GameplayBlocked;
        R23PlayableLoop playableOwner;
        // Menu walking keeps gameplay blocked; only the existing walk/turn and
        // source collision/support path may advance in the standalone lobby.
        public bool MenuLocomotion;
        internal bool MotionPaused {get{return Paused||GameplayBlocked&&!MenuLocomotion;}}
        public bool ReservePrimaryMarkTurn;
        // Root refreshes source rack/menu eligibility in BeforeHandInteractions.
        public bool ConstructionInputAllowed=true;
        public bool RightHandOccupied;
        public bool LeftHandOccupied;
        public bool LeftObjectiveGripReserved,RightObjectiveGripReserved;
        public bool LeftInputReady {get{return input.LeftReady;}}
        public bool RightInputReady {get{return input.RightReady;}}
        // Resolve the original fresh objective grip before the same hand can
        // acquire a wall anchor. The root dispatches the selected target later.
        public System.Action BeforeHandInteractions;
        // Source equipped-item movement is separate from the user's saved walk setting.
        public System.Func<float> ReadItemMovementMultiplier;
        public int PrimaryHand=1;
        // Native source-hull movement, mantle, climb/glide and authored-pad fixtures passed.
        public bool UseSourceHeadHull=true;
        public R23HeadCollision HeadCollision {get;private set;}
        public R23VRActivities Activities;
        public R23VRClimbing Climbing;
        public R23VerticalCalibration Calibration;
        public CharacterController Body {get{return body;}}
        public Vector3 MotionVelocity {get{return PilotSeated?pilotSeatVelocity:motor==null?Vector3.zero:U(motor.Velocity);}}
        public bool Supported {get{return grounded;}}
        public Vector3 FeetWorld => transform.position;
        // Y-to-fly with hands together publishes a synthesized, banked wingspan so sky roads,
        // wingtip trails and gliders read as a full airplane even while shooting two-handed.
        public Vector3 LeftHandWorld => virtualWings ? virtualLeftWing : RealLeftHandWorld;
        public Vector3 RightHandWorld => virtualWings ? virtualRightWing : RealRightHandWorld;
        Vector3 RealLeftHandWorld => useTrackedFlightHands && Left != null ? Left.position : DesktopHand(-1f);
        Vector3 RealRightHandWorld => useTrackedFlightHands && Right != null ? Right.position : DesktopHand(1f);
        public bool FlightArmsSpread { get; private set; }
        public bool IsGliding { get; private set; }

        bool useTrackedFlightHands;
        float desktopBankDegrees;
        Vector3 flightImpulse;
        // F1 (B4): ground locomotion re-targets walk speed every frame, so a boost-pad surge used to last one
        // frame. The horizontal part of a grounded impulse is kept here and decays over about a second.
        Vector3 groundCarry;
        const float GroundCarrySeconds = .45f;
        // F1: while a trigger is held in a glide, head yaw/roll no longer steer (SpeedControlsConfig.AimLockFlight).
        bool flightAimLock;
        float flightAimLockYaw;
        float HeadPitchRadians => Mathf.Asin(Mathf.Clamp(Head.transform.forward.y, -1f, 1f));

        float ComputeFlightPitchRadians(InputFrame frame)
        {
            float headPitch = Head != null ? Mathf.Asin(Mathf.Clamp(Head.transform.forward.y, -1f, 1f)) : 0f;
            float leftPitch = (LeftInput.Tracked && Left != null) ? Mathf.Asin(Mathf.Clamp(Left.forward.y, -1f, 1f)) : headPitch;
            float rightPitch = (RightInput.Tracked && Right != null) ? Mathf.Asin(Mathf.Clamp(Right.forward.y, -1f, 1f)) : headPitch;
            float raw;
            switch (SpeedControlsConfig.PitchSource)
            {
                case SpeedPitchSource.LeftHandPitch:
                    raw = leftPitch;
                    break;
                case SpeedPitchSource.RightHandPitch:
                    raw = rightPitch;
                    break;
                case SpeedPitchSource.BothHandsPitch:
                    raw = (leftPitch + rightPitch) * 0.5f;
                    break;
                case SpeedPitchSource.LeftStickY:
                    raw = (float.IsFinite(frame.MoveY) ? Mathf.Clamp(frame.MoveY, -1f, 1f) : 0f) * (60f * Mathf.Deg2Rad);
                    break;
                case SpeedPitchSource.RightStickY:
                    raw = (float.IsFinite(RightInput.StickY) ? Mathf.Clamp(RightInput.StickY, -1f, 1f) : 0f) * (60f * Mathf.Deg2Rad);
                    break;
                case SpeedPitchSource.HeadAndHandsBlend:
                    raw = headPitch * 0.5f + ((leftPitch + rightPitch) * 0.5f) * 0.5f;
                    break;
                default:
                    raw = headPitch;
                    break;
            }
            // Sticks are un-inverted (push up = climb) since the author playtest of 2026-12-09; INVERT GLIDE ANGLE gives
            // the flight-sim feel (push forward = dive), and flips head/hand pitch the same way.
            if (SpeedControlsConfig.InvertPitch) raw = -raw;
            return Mathf.Clamp(raw * SpeedControlsConfig.PitchSensitivity, -68f * Mathf.Deg2Rad, 62f * Mathf.Deg2Rad);
        }

        Vector3 DesktopHand(float side)
        {
            Vector3 forward = Head != null ? Vector3.ProjectOnPlane(Head.transform.forward, Vector3.up) : transform.forward;
            if (forward.sqrMagnitude < .001f) forward = transform.forward;
            Vector3 right = Vector3.Cross(Vector3.up, forward).normalized;
            Vector3 bankedRight = Quaternion.AngleAxis(desktopBankDegrees, forward) * right;
            Vector3 center = Head != null ? Head.transform.position - Vector3.up * .35f : FeetWorld + Vector3.up * 1.3f;
            return center + bankedRight * (.70f * side);
        }

        void QueueFlightImpulse(Vector3 direction, float speedDelta)
        {
            if (motor == null || GameplayBlocked || MotionPaused || !F(direction).IsFinite ||
                !float.IsFinite(speedDelta) || direction.sqrMagnitude < .000001f) return;
            flightImpulse += direction.normalized * speedDelta;
        }

        // Aim lock: holding either trigger while gliding freezes the yaw the flight machine steers toward at the
        // current flight path, so looking around to aim neither turns nor (with HeadRoll banking) banks you.
        // Head pitch still sets the glide angle; the move stick and hand banking still steer.
        bool ResolveFlightAimLock(InputFrame frame, Vector3 velocity)
        {
            // Never in a race (0.5.5, "This is where I sometimes kind of randomly go sideways"): the trigger was held at a bend, and the flight went straight on.
            if (RaceWings || !SpeedControlsConfig.AimLockFlight || !IsGliding || grounded || MenuLocomotion || !(frame.TriggerLeft || frame.TriggerRight))
                return false;
            if (!(velocity.x * velocity.x + velocity.z * velocity.z > 4f)) return false;
            flightAimLockYaw = Mathf.Atan2(velocity.x, velocity.z);
            return float.IsFinite(flightAimLockYaw);
        }

        // A wall or ledge that stops the body also stops the carried surge.
        // Only what the collision removed along the carry direction trims it, so steering against the surge
        // (the player's own walk) does not cancel it.
        void ClampGroundCarry(Vector3 plannedDisplacement, Vector3 acceptedDisplacement, float seconds)
        {
            float carried = groundCarry.magnitude;
            if (!(carried > .01f) || !(seconds > 0f)) { groundCarry = Vector3.zero; return; }
            float lost = Vector3.Dot((plannedDisplacement - acceptedDisplacement) / seconds, groundCarry / carried);
            if (!float.IsFinite(lost)) { groundCarry = Vector3.zero; return; }
            if (lost > .05f) groundCarry *= Mathf.Max(0f, carried - lost) / carried;
        }

        void PublishFlightTelemetry(bool gliding)
        {
            Vector3 accepted = MotionVelocity;
            float speed = grounded ? 0f : accepted.magnitude;
            SpeedModifierBus.AirSpeedMps = speed;
            SpeedModifierBus.PitchAngleDeg = speed > .001f ?
                Mathf.Asin(Mathf.Clamp(accepted.y / speed, -1f, 1f)) * Mathf.Rad2Deg : 0f;
            SpeedModifierBus.FlightVerticalSpeedMps = grounded ? 0f : accepted.y;
            float handDiff = LeftHandWorld.y - RightHandWorld.y;
            SpeedModifierBus.FlightBankDeg = Mathf.Clamp(handDiff / .36f, -1f, 1f) * 50f;
            IsGliding = gliding && !grounded;
            SpeedModifierBus.IsGliding = IsGliding;
            SpeedModifierBus.ControllerSpanMeters = Vector3.Distance(LeftHandWorld, RightHandWorld);
            // Momentum damage: 1.0x standing/walking, rising linearly to 2.0x at 34+ m/s.
            float momentumSpeed = accepted.magnitude;
            SpeedModifierBus.MomentumDamageMultiplier = float.IsFinite(momentumSpeed)
                ? 1f + Mathf.Clamp((momentumSpeed - MomentumDamageFloor) / MomentumDamageSpan, 0f, Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.MomentumCap - 1f) : 1f;
            if (!grounded) SpeedModifierBus.OnSkyTrack = false;
        }
        const float MomentumDamageFloor = 6f, MomentumDamageSpan = 28f;

        // ---- SPEED Y-to-fly: hold Y, or tap Y to latch, while airborne. Landing, a wall grab,
        // menus or a second tap end it. T-pose glide is unchanged.
        public const float VirtualWingspan = 1.55f, GlideTapSeconds = .3f;
        public bool ButtonGlideActive { get; private set; }
        bool buttonGlideLatched, buttonGlidePressValid, buttonGlidePressUnlatched, priorGlideButton, virtualWings;
        float buttonGlidePressSeconds, virtualWingBank, glideCarry; const float GlideCarrySeconds = .15f;
        Vector3 virtualLeftWing, virtualRightWing;

        void ResetButtonGlide()
        {
            buttonGlideLatched = buttonGlidePressValid = buttonGlidePressUnlatched = airGlide = airGlideFold = false;
            buttonGlidePressSeconds = 0f; virtualWingBank = 0f;
            ButtonGlideActive = virtualWings = false;
        }

        // 0.4.1 ("should flying just always be on? There is no reason to toggle it off in race mode"): in a race the wings open by
        // themselves as soon as you are in the air, whatever your FLY TRIGGER says. Holding Y folds them for whoever wants to drop.
        // Whoever holds Y out of habit, from the ground or in the first second, simply flies. A tap folds nothing (killstreaks can sit
        // on a double tap), and with the jet on Y it is the jet and nothing else.
        public const float RaceWingsAfter = .12f, RaceFoldAfter = 1f, RaceFoldHold = .18f;
        public bool RaceWings;
        public bool RaceFolded { get; private set; }
        bool raceFoldFree; float raceAir, raceFoldHeld;
        bool StepRaceWings(float seconds)
        {
            bool y = LeftInput.Tracked && LeftInput.Secondary && SpeedControlsConfig.JetpackTrigger != SpeedJetpackTrigger.HoldSecondary; raceAir += seconds; raceFoldHeld = y ? raceFoldHeld + seconds : 0f;
            if (!y) raceFoldFree = raceAir >= RaceFoldAfter;
            RaceFolded = y && raceFoldFree && raceFoldHeld >= RaceFoldHold;
            return raceAir >= RaceWingsAfter && !RaceFolded;
        }

        void StepButtonGlide(DeviceSample sample, InputFrame frame, float seconds)
        {
            var trig = RaceWings ? SpeedFlightTrigger.AutoGlideInAir : SpeedControlsConfig.FlightTrigger;
            bool climbing = Climbing != null && (Climbing.LeftAnchored || Climbing.RightAnchored || Climbing.Mantling);
            bool eligible = !GlideLocked && sample.IsXr && frame.Tracked && !frame.Paused && !MotionPaused && !GameplayBlocked && !MenuLocomotion &&
                !grounded && !climbing && !BeingGrappled && !Riding && !SourceGhostMotion && Head != null &&
                (Activities == null || !Activities.BuildActive);

            bool button = false;
            bool allowHold = true;
            bool allowTapToggle = true;
            switch (trig)
            {
                case SpeedFlightTrigger.TPoseOnly:
                    button = false; allowHold = allowTapToggle = false;
                    break;
                case SpeedFlightTrigger.HoldY:
                    button = LeftInput.Tracked && LeftInput.Secondary; allowTapToggle = false;
                    break;
                case SpeedFlightTrigger.TapYToggle:
                    button = LeftInput.Tracked && LeftInput.Secondary; allowHold = false;
                    break;
                case SpeedFlightTrigger.HoldOffHandGrip:
                    button = LeftInput.Tracked && LeftInput.Grip > 0.55f; allowTapToggle = false;
                    break;
                case SpeedFlightTrigger.HoldJump:
                    button = frame.Jump; allowTapToggle = false;
                    break;
                case SpeedFlightTrigger.LeftStickClickToggle:
                    button = LeftInput.Tracked && LeftInput.Click; allowHold = false;
                    break;
                case SpeedFlightTrigger.AutoGlideInAir:
                    button = false;
                    break;
                default: // TPoseOrY
                    button = LeftInput.Tracked && LeftInput.Secondary;
                    break;
            }

            StepAirSpawn(eligible, sample.IsXr, seconds);
            // Holding the glide button while a road (or the ground) carries you: the wings open again when you leave it, no second press needed.
            if (!eligible)
            {
                ResetButtonGlide(); priorGlideButton = button; raceAir = raceFoldHeld = 0f; raceFoldFree = RaceFolded = false;
                glideCarry = grounded && button && (trig == SpeedFlightTrigger.HoldY || trig == SpeedFlightTrigger.TPoseOrY) ? GlideCarrySeconds : 0f; return;
            }
            if (!button) glideCarry = 0f;
            else if (glideCarry > 0f && (glideCarry -= seconds) <= 0f && !buttonGlidePressValid) { buttonGlidePressValid = true; buttonGlidePressSeconds = 1f; buttonGlidePressUnlatched = false; }
            if (trig == SpeedFlightTrigger.AutoGlideInAir)
            {
                ButtonGlideActive = !RaceWings || StepRaceWings(seconds);
            }
            else if (trig == SpeedFlightTrigger.TPoseOnly)
            {
                ButtonGlideActive = false;
            }
            else
            {
                bool pressed = button && !priorGlideButton, released = !button && priorGlideButton;
                priorGlideButton = button;
                if (airGlide) airGlideAge += seconds;
                if (pressed)
                {
                    bool take = airGlide && (allowHold || airGlideAge < AirGlideTapSeconds); // wings opened for you: your first press takes them over
                    buttonGlidePressValid = true; buttonGlidePressSeconds = 0f; buttonGlidePressUnlatched = buttonGlideLatched && !take; buttonGlideLatched = take && !allowHold;
                    airGlideFold = airGlide && airGlideAge >= AirGlideTapSeconds; airGlide = false;
                }
                if (button && buttonGlidePressValid) buttonGlidePressSeconds += seconds;
                if (released && buttonGlidePressValid)
                {
                    if (allowTapToggle && !buttonGlidePressUnlatched && !airGlideFold && (buttonGlidePressSeconds <= GlideTapSeconds || !allowHold)) buttonGlideLatched = true;
                    buttonGlidePressValid = buttonGlidePressUnlatched = airGlideFold = false;
                }
                bool held = allowHold && button && buttonGlidePressValid && !buttonGlidePressUnlatched;
                ButtonGlideActive = buttonGlideLatched || held;
            }

            bool customBank = SpeedControlsConfig.BankSource != SpeedBankSource.HandsAndStick || Mathf.Abs(SpeedControlsConfig.BankSensitivity - 1f) > 0.02f;
            virtualWings = (ButtonGlideActive && !FlightArmsSpread) || ((ButtonGlideActive || FlightArmsSpread) && customBank);
            if (!virtualWings) { virtualWingBank = 0f; return; }
            Vector3 forward = Vector3.ProjectOnPlane(Head.transform.forward, Vector3.up);
            if (forward.sqrMagnitude < .001f) forward = Vector3.ProjectOnPlane(transform.forward, Vector3.up);
            forward.Normalize();
            Vector3 right = Vector3.Cross(Vector3.up, forward).normalized;

            float tilt = 0f, tiltL = 0f, tiltR = 0f; int hands = 0;
            if (LeftInput.Tracked && Left != null) { tiltL = -Left.right.y; hands++; }
            if (RightInput.Tracked && Right != null) { tiltR = -Right.right.y; hands++; }
            tilt = hands > 0 ? (tiltL + tiltR) / hands : 0f;
            // In a race one hand swings a blade or points an item: only two hands that lean the same way bank you.
            if (RaceWings && hands == 2 && (tiltL * tiltR <= 0f || Mathf.Min(Mathf.Abs(tiltL), Mathf.Abs(tiltR)) < .15f)) tilt = 0f;
            float roll = Mathf.Sign(tilt) * Mathf.Clamp01((Mathf.Abs(tilt) - .15f) / .48f);
            float stickL = float.IsFinite(frame.MoveX) ? frame.MoveX : 0f;
            float stickR = float.IsFinite(RightInput.StickX) ? RightInput.StickX : 0f;
            float headRoll = Head != null && !flightAimLock ? Mathf.Clamp(-Head.transform.right.y * 2.2f, -1f, 1f) : 0f;

            float rawBank;
            switch (SpeedControlsConfig.BankSource)
            {
                case SpeedBankSource.HandsTiltOnly: rawBank = roll; break;
                case SpeedBankSource.HeadRoll: rawBank = headRoll; break;
                case SpeedBankSource.LeftStickX: rawBank = stickL; break;
                case SpeedBankSource.RightStickX: rawBank = stickR; break;
                default: rawBank = roll + stickL * .85f; break;
            }
            float target = Mathf.Clamp(rawBank * SpeedControlsConfig.BankSensitivity, -1f, 1f);
            virtualWingBank = Mathf.MoveTowards(virtualWingBank, target, 3.6f * seconds);
            Vector3 bankedRight = Quaternion.AngleAxis(-virtualWingBank * 34f, forward) * right;
            Vector3 center = Head.transform.position - Vector3.up * .35f;
            virtualLeftWing = center - bankedRight * (VirtualWingspan * .5f);
            virtualRightWing = center + bankedRight * (VirtualWingspan * .5f);
        }

        // ---- SPEED sky-track steering assist: sticky, controllable running down banked sky roads.
        const float TrackDirectionBlend = .30f, TrackLateralBlend = .6f, TrackCenterGain = 2.2f, TrackStrafeRelease = .65f;
        void ApplySkyTrackAssist(InputFrame frame, ref Vector3 velocity, ref Vector3 displacement, float seconds)
        {
            var roads = Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.Active;
            Vector3 trackForward, trackCenter, trackRight; float halfWidth;
            if (roads == null || !roads.TryQueryTrackBelow(FeetWorld, velocity, out trackForward, out trackCenter, out trackRight, out halfWidth))
            { SpeedModifierBus.OnSkyTrack = false; return; }
            SpeedModifierBus.OnSkyTrack = true;
            Vector3 along = Vector3.ProjectOnPlane(trackForward, Vector3.up);
            if (along.sqrMagnitude < .01f) return;
            along.Normalize();
            Vector3 side = Vector3.Cross(Vector3.up, along);
            Vector3 flat = new Vector3(velocity.x, 0f, velocity.z);
            float speed = flat.magnitude;
            float strafe = float.IsFinite(frame.MoveX) ? Mathf.Abs(frame.MoveX) : 1f;
            // Only while running forward along the track and not deliberately strafing off it.
            if (speed < .5f || Vector3.Dot(flat, along) < .5f * speed || strafe >= TrackStrafeRelease) return;
            Vector3 nudged = Vector3.Slerp(flat / speed, along, TrackDirectionBlend) * speed;
            float offset = Vector3.Dot(FeetWorld - trackCenter, side);
            float lateral = Vector3.Dot(nudged, side);
            float desired = Mathf.Clamp(-offset * TrackCenterGain, -2.5f, 2.5f);
            Vector3 steered = nudged + side * ((Mathf.Lerp(lateral, desired, TrackLateralBlend)) - lateral);
            if (steered.sqrMagnitude < .0001f) return;
            steered = steered.normalized * speed;
            velocity = new Vector3(steered.x, velocity.y, steered.z);
            displacement = new Vector3(steered.x * seconds, displacement.y, steered.z * seconds);
        }
        public bool CrouchFloorValid {get;private set;}
        public float CrouchFloorY {get;private set;}
        public InputFrame LastFrame {get;private set;}
        public float Stamina {get{return motor==null?0:motor.SprintStamina;}}
        public float StaminaMaximum {get{return motor==null?0:motor.StaminaMaximum;}}
        public int SprintTier {get{return motor==null?0:motor.SprintTier;}}
        public Vector3 LocomotionAnchorPosition {get{return transform.position-artificialOriginOffset;}}
        public float RefillStamina(){return motor==null?0:motor.RestoreStamina(Mathf.Min(6,Mathf.Max(0,StaminaMaximum-Stamina)));}
        public event System.Action MenuPressed;
        public event System.Action PingPressed;
        public bool TryLaunchPad(Vector3 normal,float speed)
        {
            if(BeingGrappled||Riding||motor==null||Activities==null||!LastFrame.Tracked||LastFrame.Paused||!new Float3(normal.x,normal.y,normal.z).IsFinite||float.IsNaN(speed)||float.IsInfinity(speed)||speed<=0||speed>1000)return false;
            Vector3 velocity;
            if(!Activities.TryLaunchPad(normal,speed,true,Climbing!=null&&(Climbing.LeftAnchored||Climbing.RightAnchored),Climbing!=null&&Climbing.Mantling,out velocity))return false;
            SpeedModifierBus.RaiseSfx("jump_pad", FeetWorld, 0.78f);
            grappleCoasting=false;motor.SetVelocity(F(velocity));grounded=false;ceiling=false;return true;
        }
        readonly Ashfall.Modules.Player.PlayerInput input=new Ashfall.Modules.Player.PlayerInput();
        readonly MovementHeading movementHeading=new MovementHeading();
        // Grip -> pointing direction when the aim pose is not tracked (measured on headset recordings: 60 deg down the grip's X axis).
        static readonly Quaternion GripToPointing=Quaternion.Euler(60f,0f,0f);
#if UNITY_ANDROID && !UNITY_EDITOR
        XRDisplaySubsystem configuredDisplay;
        internal static readonly Diagnostics.FrameGuard Guard=new Diagnostics.FrameGuard();
        // Setting FOVEATION on AUTO: full detail while frames arrive on time; a coarser edge of the view while they do not. ON and OFF stand still.
        void TickFrameGuard(XRDisplaySubsystem d)
        {
            if(Diagnostics.Foveation.Changed){Diagnostics.Foveation.Changed=false;Guard.Restart();d.foveatedRenderingLevel=Diagnostics.Foveation.Base;Debug.Log("ASHFALL foveation "+Diagnostics.Foveation.Word);}
            float hertz;if(!SessionFocused||!d.TryGetDisplayRefreshRate(out hertz))return;
            Diagnostics.FrameLog.Frame(d,hertz,Mathf.RoundToInt((Diagnostics.Foveation.Guarded?Guard.Level:Diagnostics.Foveation.Base)*Diagnostics.FrameGuard.Steps));
            if(!Diagnostics.Foveation.Guarded||!Guard.Tick(Time.unscaledDeltaTime,hertz))return;
            d.foveatedRenderingLevel=Guard.Level;
            Debug.Log("ASHFALL frame guard step "+Guard.Step);
        }
#endif
        readonly List<XRDisplaySubsystem> displays=new List<XRDisplaySubsystem>();
        readonly List<XRInputSubsystem> inputs=new List<XRInputSubsystem>();
        CharacterController body;Locomotion motor;PlayerTuning tuning;long tick;bool handHeading,gripSprint; bool GripRuns => gripSprint && Ashfall.Integration.Playable.Speed.SpeedControlsConfig.JetpackTrigger != Ashfall.Integration.Playable.Speed.SpeedJetpackTrigger.HoldOffHandGrip; /* one grip, one job: sprint moves to the stick click while the jetpack sits there (0.5.5) */ internal float StickHeading; /* where forward on the stick leads, radians */
        bool ceiling,grounded,floorRequested,menuHeld,menuArmed,pingHeld,pingArmed,lastLoggedBlock;float nextInputLog;float firstFocus=-1;
        Vector3 spawn;Quaternion spawnRotation;
        Vector3 artificialOriginOffset;
        Vector3 previousSourceHead,previousPhysicalHead;bool haveSourceHead,havePhysicalHead;
        sealed class Speed:IPlayerSettingsPort
        {
            readonly R23VRRig owner;public Speed(R23VRRig owner){this.owner=owner;}
            public ForwardReference ForwardReference{get{return ForwardReference.Head;}}
            public float GroundSpeedGain(float source)
            {
                float itemGain=owner.ReadItemMovementMultiplier==null?1:owner.ReadItemMovementMultiplier();
                if(float.IsNaN(itemGain)||float.IsInfinity(itemGain)||itemGain<=0||itemGain>4)itemGain=1;
                var map=owner.playableOwner?.Map;
                float groundGain=owner.grounded&&map!=null?map.GroundSpeedMultiplier(owner.transform.position):1;
                float boost = owner.grounded && !owner.MenuLocomotion ? SpeedModifierBus.SpeedMultiplier : 1f;
                if (!float.IsFinite(boost) || boost <= 0f) boost = 1f;
                return source*itemGain*groundGain*boost;
            }
        }
        public void Initialize(Vector3 location,Vector3 lookAt)
        {
            playableOwner=GetComponentInParent<R23PlayableLoop>();
            spawn=location;Vector3 facing=lookAt-location;facing.y=0;spawnRotation=facing.sqrMagnitude>.01f?Quaternion.LookRotation(facing):Quaternion.identity;
            body=gameObject.AddComponent<CharacterController>();body.height=1.75f;body.radius=.25f;body.center=new Vector3(0,.875f,0);body.skinWidth=.025f;body.stepOffset=.25f;body.minMoveDistance=0;body.slopeLimit=65;
            gameObject.layer=10;
            Physics.IgnoreLayerCollision(10,World.R23PlayableMap.FootProbeOnlyLayer,true);Physics.IgnoreLayerCollision(2,World.R23PlayableMap.FootProbeOnlyLayer,true);
            var origin=new GameObject("Tracking origin").transform;origin.SetParent(transform,false);
            TrackingOrigin=origin;
            var camera=new GameObject("Head");camera.tag="MainCamera";camera.layer=10;camera.transform.SetParent(origin,false);camera.transform.localPosition=new Vector3(0,1.65f,0);
            Head=camera.AddComponent<Camera>();Head.nearClipPlane=.04f;Head.farClipPlane=2500;Head.backgroundColor=new Color(.36f,.44f,.56f);
            camera.AddComponent<AudioListener>();
            Left=new GameObject("Left tracked controller").transform;Left.SetParent(origin,false);Left.gameObject.layer=10;
            Right=new GameObject("Right tracked controller").transform;Right.SetParent(origin,false);Right.gameObject.layer=10;
            HeadCollision=new GameObject("R23 head collision queries").AddComponent<R23HeadCollision>();HeadCollision.transform.SetParent(transform,false);HeadCollision.Initialize(transform,Head.transform);
            tuning=new PlayerTuning();motor=new Locomotion(tuning);motor.Settings=new Speed(this);
            InitializeExclusion();ResetPose();Application.onBeforeRender+=TrackLatePoses;
        }
        // Fresh render-time tracking can arrive after Update's safe head sweep.
        // Reuse the same source constraint before hands/UI/body render callbacks;
        // never tick locomotion/input or alter any raw tracked local pose here.
        void TrackLatePoses(){if(!isActiveAndEnabled)return;TrackPoses();TickMenuPlacement();SynchronizeLateSourceHead();}
        void SynchronizeLateSourceHead()
        {
            if(!Tracking||!UseSourceHeadHull||CarrierActive||PilotSeated||Head==null||HeadCollision==null||!HeadCollision.Ready||!haveSourceHead)return;
            Vector3 referenceHead=havePhysicalHead?previousPhysicalHead:previousSourceHead;
            if((Head.transform.position-referenceHead).sqrMagnitude<=.0000000001f)return;
            SynchronizeSourceHead();
#if UNITY_EDITOR
            LateHeadCollisionQueries++;
#endif
        }
#if UNITY_EDITOR
        public string AdvanceTrace="";public bool CaptureAdvanceTrace;
        public int LateHeadCollisionQueries {get;private set;}
        public void SmokeLateHeadCollision(){if(XRSettings.isDeviceActive)throw new System.InvalidOperationException("Late-head fixture requires XR disabled");SynchronizeLateSourceHead();}
#endif
        void TrackPoses()
        {
#if UNITY_EDITOR
            if (HeadclipProbeOwnsTracking) return;
#endif
            // Application.onBeforeRender also invokes disabled subscribers.
            // A disabled rig must not overwrite owned poses between frames.
            if(!isActiveAndEnabled||Head==null)return;
            Vector3 p;Quaternion q;
            Tracking=R23VerticalCalibration.TryReadNativeTrackedHeadPose(out p,out q);
            if(Tracking)Head.transform.SetLocalPositionAndRotation(p,q);
            Pose(InputDevices.GetDeviceAtXRNode(XRNode.LeftHand),Left);
            Pose(InputDevices.GetDeviceAtXRNode(XRNode.RightHand),Right);
        }
        static void Pose(InputDevice device,Transform node)
        {Vector3 p;Quaternion q;if(device.isValid&&device.TryGetFeatureValue(CommonUsages.devicePosition,out p))node.localPosition=p;if(device.isValid&&device.TryGetFeatureValue(CommonUsages.deviceRotation,out q))node.localRotation=q;}
        HandSample Hand(InputDevice device,Transform node)
        {
            bool tracked,primary,secondary,click,menu;float grip,trigger;Vector2 axis;
            device.TryGetFeatureValue(CommonUsages.isTracked,out tracked);device.TryGetFeatureValue(CommonUsages.primaryButton,out primary);device.TryGetFeatureValue(CommonUsages.secondaryButton,out secondary);device.TryGetFeatureValue(CommonUsages.primary2DAxisClick,out click);device.TryGetFeatureValue(CommonUsages.menuButton,out menu);
            device.TryGetFeatureValue(CommonUsages.grip,out grip);device.TryGetFeatureValue(CommonUsages.trigger,out trigger);device.TryGetFeatureValue(CommonUsages.primary2DAxis,out axis);
            return new HandSample{Tracked=device.isValid&&tracked,Primary=primary,Secondary=secondary,Click=click,Menu=menu,Grip=grip,Trigger=trigger,StickX=axis.x,StickY=axis.y,Position=F(transform.InverseTransformPoint(node.position))};
        }
        void Update()
        {
#if UNITY_EDITOR
            if (HeadclipProbeOwnsTracking) return;
#endif
            if(body==null)return;
            displays.Clear();SubsystemManager.GetSubsystems(displays);DisplayRunning=false;foreach(var d in displays){
                if(!d.running)continue;
                DisplayRunning=true;
#if UNITY_ANDROID && !UNITY_EDITOR
                if(configuredDisplay!=d){
                    d.foveatedRenderingFlags=XRDisplaySubsystem.FoveatedRenderingFlags.None;
                    d.foveatedRenderingLevel=Diagnostics.Foveation.Base;
                    configuredDisplay=d;
                    Debug.Log("ASHFALL Quest fixed foveation "+d.foveatedRenderingLevel);
                    Guard.Restart();
                }
                TickFrameGuard(d);
#endif
            }
#if UNITY_ANDROID && !UNITY_EDITOR
            if(!DisplayRunning)configuredDisplay=null;
#endif
            if(!floorRequested&&DisplayRunning){inputs.Clear();SubsystemManager.GetSubsystems(inputs);foreach(var i in inputs)floorRequested|=i.TrySetTrackingOriginMode(TrackingOriginModeFlags.Floor);}
            TrackPoses();TickMenuPlacement();
            if(UseSourceHeadHull&&Tracking&&!CarrierActive&&!PilotSeated)SynchronizeSourceHead();
            if(Climbing!=null)Climbing.HeadCollision=UseSourceHeadHull?HeadCollision:null;
            if(Calibration!=null)Calibration.HeadCollision=UseSourceHeadHull?HeadCollision:null;
            SessionFocused=DisplayRunning&&OpenXRUtility.IsSessionFocused;
            if(Calibration!=null&&Time.unscaledDeltaTime>0)Calibration.Tick(Tracking,SessionFocused,false,Mathf.Min(Time.unscaledDeltaTime,.1f));
            var left=Hand(InputDevices.GetDeviceAtXRNode(XRNode.LeftHand),Left);var right=Hand(InputDevices.GetDeviceAtXRNode(XRNode.RightHand),Right);
            Vector3 aimPosition;Quaternion aimRotation;
            LeftAimTracked=Ashfall.Integration.Playable.Input.R23ControllerAimInput.TryReadAim(XRNode.LeftHand,out aimPosition,out aimRotation);LeftAimPosition=TrackingOrigin.TransformPoint(aimPosition);LeftAimRotation=TrackingOrigin.rotation*aimRotation;
            RightAimTracked=Ashfall.Integration.Playable.Input.R23ControllerAimInput.TryReadAim(XRNode.RightHand,out aimPosition,out aimRotation);RightAimPosition=TrackingOrigin.TransformPoint(aimPosition);RightAimRotation=TrackingOrigin.rotation*aimRotation;
            bool menu=left.Menu||Ashfall.Integration.Playable.Input.R23ControllerAimInput.TryReadMenu(XRNode.LeftHand);
            if(!SessionFocused||!Tracking){menuArmed=false;menuHeld=true;}else if(!menu){menuArmed=true;menuHeld=false;}else{if(menuArmed&&!menuHeld&&MenuPressed!=null)MenuPressed();menuHeld=true;}
            // The desktop mirror can lose focus while the OpenXR session still
            // owns headset input. XR focus is the gameplay authority here.
            SessionFocused=DisplayRunning&&OpenXRUtility.IsSessionFocused;
            bool focused=SessionFocused&&Tracking;
            SampleDualTouch(ref left,ref right,focused);
            LeftInput=left;RightInput=right;
            TrackingStatus=!DisplayRunning?"Connect your headset through Quest Link / OpenXR":!Tracking?"Put on your headset":Paused?"Paused":"";
            input.Ownership.Dominant=PrimaryHand==0?DominantHand.Left:DominantHand.Right;
            var sample=R23InputProjection.Sample(focused,Tracking,F(transform.InverseTransformPoint(Head.transform.position)),left,right,MotionPaused,PrimaryHand,ReservePrimaryMarkTurn,GripRuns);
            Advance(sample,Mathf.Min(Time.unscaledDeltaTime,.1f));TickHeadRecovery();TickAudioWatch();
            bool ping=R23InputProjection.PingHeld(left,right,PrimaryHand);bool pingReady=(Activities==null||!Activities.BuildActive)&&focused&&!GameplayBlocked&&(PrimaryHand==0?input.RightReady&&right.Tracked:input.LeftReady&&left.Tracked);
            if(!pingReady){pingArmed=false;pingHeld=true;}else if(!ping){pingArmed=true;pingHeld=false;}else{if(pingArmed&&!pingHeld&&PingPressed!=null)PingPressed();pingHeld=true;}
            if(SessionFocused&&firstFocus<0)firstFocus=Time.realtimeSinceStartup;
            if((firstFocus>=0&&Time.realtimeSinceStartup-firstFocus<60||!GameplayBlocked||lastLoggedBlock!=GameplayBlocked)&&Time.realtimeSinceStartup>=nextInputLog)
            {
                nextInputLog=Time.realtimeSinceStartup+2;lastLoggedBlock=GameplayBlocked;
                string status="L "+(left.Tracked?"tracked":"missing")+" "+left.StickX.ToString("F2")+","+left.StickY.ToString("F2")+" grip "+left.Grip.ToString("F2")+" | R "+(right.Tracked?"tracked":"missing")+" grip "+right.Grip.ToString("F2")+" | "+(SessionFocused?"XR focused":"XR unfocused");
                Debug.LogFormat(LogType.Log,LogOption.NoStacktrace,this,"R23 XR input {0} | aim {1}/{2} | armed {3}/{4} | menu {5} | move {6},{7} | root {8} rawhead {9} origin {10} bodycenter {11} grounded {12} collisions {13}",status,LeftAimTracked,RightAimTracked,input.LeftReady,input.RightReady,GameplayBlocked,LastFrame.MoveX.ToString("F2"),LastFrame.MoveY.ToString("F2"),transform.position,Head.transform.localPosition,TrackingOrigin.localPosition,body.center,grounded,body.detectCollisions);
            }
        }
        void ApplyMotorTurn(MotionStep step,bool heldClimb=false)
        {
            if(!step.OwnsYaw||step.YawRadians==0)return;
            Vector3 prior=transform.position;Quaternion priorRotation=transform.rotation;
            Vector3 pivot=Head.transform.position;transform.RotateAround(pivot,Vector3.up,step.YawRadians*Mathf.Rad2Deg);
            // Yaw about the already-swept spherical eye cannot introduce a new head overlap.
            bool stationaryEye=heldClimb&&UseSourceHeadHull&&R23HeadCollision.FullEyeSafety&&(Head.transform.position-pivot).sqrMagnitude<.000001f;
            if(!stationaryEye&&Ashfall.Integration.Playable.Expansion.R25Features.HeadClearance&&!HeadCollision.HeadClear(Head.transform.position))
            {transform.SetPositionAndRotation(prior,priorRotation);LogClearance("turn-refused",.001f);}
            artificialOriginOffset+=transform.position-prior;
        }
        void Advance(DeviceSample sample,float seconds)
        {
            if(seconds<=0||float.IsNaN(seconds)||float.IsInfinity(seconds))return;
            if(Climbing!=null)Climbing.HeadCollision=UseSourceHeadHull?HeadCollision:null;
            var hands=playableOwner==null?null:playableOwner.Gameplay;
            input.PreserveWalkOnHandReacquire=hands!=null&&hands.HasWeapon&&hands.ActiveWeaponId=="spr"||playableOwner!=null&&playableOwner.Pit!=null; // THE PIT: fists stay closed while they punch
            var frame=input.Read(++tick,seconds,sample);
            if (SpeedModifierBus.FpvControlActive)
            {
                bool bothGrips = sample.Left.Tracked && sample.Right.Tracked && sample.Left.Grip > 0.55f && sample.Right.Grip > 0.55f;
                if (SpeedControlsConfig.DroneControlMode != SpeedDroneControlMode.BothGripsTilt && !bothGrips)
                {
                    // Thumbsticks are piloting the FPV drone in Mode 2; keep the player's body parked safely.
                    frame.MoveX = frame.MoveY = 0f;
                    frame.TurnX = frame.TurnY = 0f;
                }
            }
            StepStickJet(ref frame,seconds);
            if(MenuLocomotion){frame.Jump=frame.Sprint=frame.GripLeft=frame.GripRight=frame.TriggerLeft=frame.TriggerRight=frame.Reload=frame.Ping=false;if(Activities!=null)Activities.CancelPreview();}
            LastFrame=frame;
            useTrackedFlightHands = sample.IsXr && ((sample.Left.Tracked && sample.Right.Tracked) || FlightPosesInferred());
            Vector3 handSpan = RealRightHandWorld - RealLeftHandWorld;
            FlightArmsSpread = !GlideLocked && !RaceFolded && SpeedControlsConfig.AllowsTPoseFlight && useTrackedFlightHands &&
                handSpan.x * handSpan.x + handSpan.z * handSpan.z >= R26FreefallTuning.GlideSpread * R26FreefallTuning.GlideSpread;
            if(TryAdvancePilotSeat(seconds)||TryAdvanceCarrier())
            {
                flightImpulse = Vector3.zero;groundCarry=Vector3.zero;
                ResetButtonGlide();SpeedModifierBus.OnSkyTrack=false;
                ClearGrapplePull();CancelVehicle();CancelTraversal();if(Activities!=null)Activities.CancelPreview();
                PublishFlightTelemetry(false);
                return;
            }
            CarryCyberRoof(frame.Tracked&&!frame.Paused);CarryMoon(frame.Tracked&&!frame.Paused);
            LeftObjectiveGripReserved=RightObjectiveGripReserved=false;
            if(BeforeHandInteractions!=null)BeforeHandInteractions();
            Float3 previousVelocity=motor.Velocity;
            if(!frame.Tracked||frame.Paused)movementHeading.Reset();
            // Controller heading follows where the left controller POINTS (aim pose). The grip pose's forward runs along the handle
            // (pinky to thumb, ~60 deg up when held level), so its flat projection was backwards ~1/4 of the time (playtest-1 bug).
            Quaternion leftPoint=LeftAimTracked?LeftAimRotation:Left.rotation*GripToPointing;
            float heading=movementHeading.Read(handHeading?ForwardReference.Hand:ForwardReference.Head,sample.IsXr,input.LeftReady&&sample.Left.Tracked,F(Head.transform.forward),F(leftPoint*Vector3.forward),F(leftPoint*Vector3.up),transform.eulerAngles.y*Mathf.Deg2Rad);StickHeading=heading;
            flightAimLock=ResolveFlightAimLock(frame,U(previousVelocity));
            StepButtonGlide(sample,frame,seconds);
            var step=motor.Step(frame,new MotionEnvironment{Grounded=grounded,CeilingBlocked=ceiling,IsXr=sample.IsXr,HeadingRadians=heading},seconds);
            desktopBankDegrees = Mathf.MoveTowards(desktopBankDegrees,
                Mathf.Clamp(-step.YawRadians * Mathf.Rad2Deg / seconds * .2f, -40f, 40f), 150f * seconds);
            Vector3 impulse = step.OwnsMotion && !MenuLocomotion ? flightImpulse : Vector3.zero;
            flightImpulse = Vector3.zero;
            Vector3 displacement=U(step.Displacement),proposedVelocity=U(step.Velocity);
            Vector3 bikeDisplacement,bikeVelocity;bool vehicle=EvaluateVehicle(frame,seconds,out bikeDisplacement,out bikeVelocity);
            if(vehicle){displacement=bikeDisplacement;proposedVelocity=bikeVelocity;}
            Vector3 pullDelta=Vector3.zero,pullVelocity=Vector3.zero;bool pull=!vehicle&&(EvaluatePitCarry(frame,seconds,out pullDelta,out pullVelocity)||EvaluatePitHook(frame,seconds,out pullDelta,out pullVelocity)||EvaluatePitFloat(frame,seconds,U(previousVelocity)+impulse,handHeading&&LeftInput.Tracked?leftPoint*Vector3.forward:Head.transform.forward,out pullDelta,out pullVelocity)||EvaluatePitSwim(frame,seconds,U(previousVelocity)+impulse,handHeading&&LeftInput.Tracked?leftPoint*Vector3.forward:Head.transform.forward,out pullDelta,out pullVelocity)||EvaluateGrapplePull(frame,seconds,out pullDelta,out pullVelocity));if(pull){displacement=pullDelta;proposedVelocity=pullVelocity;}
            var climb=new R23ClimbMotion();bool exclusionFlight=false, exclusionFlightOwnsSupport=false, gliding=false;bool evaluatedClimb=!pull&&!vehicle&&Climbing!=null&&sample.IsXr&&!MenuLocomotion;
            bool continuingGrip=evaluatedClimb&&!Climbing.Mantling&&((Climbing.LeftAnchored&&frame.GripLeft&&sample.Left.Tracked)||(Climbing.RightAnchored&&frame.GripRight&&sample.Right.Tracked));
            if(continuingGrip)ApplyMotorTurn(step,true);
            if(evaluatedClimb)
            {
                climb=Climbing.Evaluate(frame,seconds,sample.Left.Tracked,sample.Right.Tracked,!LeftHandOccupied&&!LeftObjectiveGripReserved,!RightHandOccupied&&!RightObjectiveGripReserved,U(previousVelocity));
                if(climb.OwnsMotion){displacement=climb.Displacement;proposedVelocity=climb.Velocity;}
            }
            jetAfterburnerPower=0; // PitWarm: warm air of THE PIT lifts a burning jetpack too; every other push still stops at it
            Vector3 traversalDisplacement=Vector3.zero,traversalVelocity=Vector3.zero;bool traversal=!pull&&!vehicle&&EvaluateTraversal(frame,seconds,climb.OwnsMotion,climb.Climbing,U(previousVelocity)+(PitWarm?impulse:Vector3.zero),heading+(step.OwnsYaw?step.YawRadians:0),out traversalDisplacement,out traversalVelocity);if(traversal){displacement=traversalDisplacement;proposedVelocity=traversalVelocity;}
            PitWarm=false;bool externalMotion = climb.OwnsMotion || traversal || vehicle || pull;
            Vector3 priorFlightVelocity = U(previousVelocity) + (externalMotion ? Vector3.zero : impulse);
            if(Activities!=null&&sample.IsXr&&!MenuLocomotion)
            {
                // Source applies this tick's turn before resolving both walking and glide heading.
                var travel=R23TravelHeading.Resolve(flightAimLock?flightAimLockYaw:heading,step.OwnsYaw?step.YawRadians:0,frame.MoveX,frame.MoveY);GlideEntryFacts(ref frame,U(travel.Direction));
                Vector3? overrideL = virtualWings ? virtualLeftWing : ((GlideLocked || !SpeedControlsConfig.AllowsTPoseFlight) && Head != null ? Head.transform.position : (Vector3?)null);
                Vector3? overrideR = virtualWings ? virtualRightWing : ((GlideLocked || !SpeedControlsConfig.AllowsTPoseFlight) && Head != null ? Head.transform.position : (Vector3?)null);
                var flight=Activities.EvaluateMotion(frame,seconds,grounded,ceiling,priorFlightVelocity,U(step.Velocity),U(travel.Direction),input.LeftReady&&input.RightReady,externalMotion,climb.Mantling,U(travel.Forward),step.OwnsYaw&&step.YawRadians!=0,ComputeFlightPitchRadians(frame),
                    ButtonGlideActive,overrideL,overrideR,traversal?0f:jetAfterburnerPower);
                gliding=flight.Mode==Ashfall.Modules.Flight.FlightMode.Glide;exclusionFlight=flight.OwnsMotion;exclusionFlightOwnsSupport=flight.OwnsMotion&&flight.Mode!=Ashfall.Modules.Flight.FlightMode.Air;if(flight.OwnsMotion&&!climb.OwnsMotion&&!traversal&&!vehicle&&!pull){displacement=flight.Displacement;proposedVelocity=flight.Velocity;}
                var constructionFrame=frame;
                // Building uses the source .55 trigger threshold, independently of
                // the locomotion InputFrame's .5 projection. No tracked pose changes.
                constructionFrame.TriggerLeft=input.LeftReady&&sample.Left.Tracked&&R23BuildInputRules.Pressed(sample.Left.Trigger);
                constructionFrame.TriggerRight=input.RightReady&&sample.Right.Tracked&&R23BuildInputRules.Pressed(sample.Right.Trigger);
                // R4/R5: on every vehicle the empty right trigger fires its gun instead of building.
                if(pull||SourceGhostMotion||!ConstructionInputAllowed||SpeedModifierBus.FpvControlActive||climb.Mantling||vehicle&&Riding||UseSourceHeadHull&&HeadCollision!=null&&!HeadCollision.Clear(Head.transform.position,Vector3.zero))constructionFrame.Paused=true;
                Activities.TickConstruction(constructionFrame,
                    R23BuildInputRules.HandFree(input.LeftReady,sample.Left.Tracked,LeftHandOccupied,LeftObjectiveGripReserved,(Climbing!=null&&Climbing.LeftAnchored)),
                    R23BuildInputRules.HandFree(input.RightReady,sample.Right.Tracked,RightHandOccupied,RightObjectiveGripReserved,(Climbing!=null&&Climbing.RightAnchored)),
                    sample.Left.Primary,sample.Right.Primary,PrimaryHand,sample.Left.Secondary||sample.Right.Secondary);
            }
            bool coast=ApplyGrappleCoast(priorFlightVelocity,vehicle||pull||climb.OwnsMotion||traversal&&!Jetting||!frame.Tracked||frame.Paused||!step.OwnsMotion,gliding,seconds,ref proposedVelocity,ref displacement);
            bool walkingCarry=grounded&&step.OwnsMotion&&!externalMotion&&!exclusionFlight&&!coast&&!MenuLocomotion;
            if(walkingCarry&&groundCarry.sqrMagnitude>1e-4f)
            {
                // Earlier pads' surge, decaying (about 11% left after 1 s). Leaving the ground hands it to the
                // motor's own velocity, so the carry itself is only kept while walking.
                groundCarry*=Mathf.Exp(-seconds/GroundCarrySeconds);
                proposedVelocity+=groundCarry;
                displacement+=groundCarry*seconds;
            }
            else groundCarry=Vector3.zero;
            if (!externalMotion && !exclusionFlight && (!coast || grounded))
            {
                proposedVelocity += impulse;
                displacement += impulse * seconds;
                if(walkingCarry)groundCarry+=new Vector3(impulse.x,0f,impulse.z);
            }
            if(grounded&&step.OwnsMotion&&!externalMotion&&!exclusionFlight&&!coast&&!MenuLocomotion)ApplySkyTrackAssist(frame,ref proposedVelocity,ref displacement,seconds);
            else SpeedModifierBus.OnSkyTrack=false;
            bool fling=TrackClimbFling(frame,climb,traversal||vehicle||pull||gliding||coast,seconds);
            PrepareHeadRootMotion(climb.OwnsMotion||traversal||vehicle||pull||coast||exclusionFlightOwnsSupport,step.Jumped);
            Vector3 headLocal=transform.InverseTransformPoint(Head.transform.position);
            float height=Mathf.Clamp(headLocal.y+.18f,.6f,2.5f);body.height=height;body.center=new Vector3(headLocal.x,height*.5f,headLocal.z);
            if(!step.OwnsMotion&&!pull){PresentTraversal();if(Tracking&&!UseSourceHeadHull)body.Move(Vector3.zero);if(evaluatedClimb)Climbing.AcceptMotion(Vector3.zero,seconds,grounded,ceiling);PublishFlightTelemetry(false);return;}
            // Turn around the measured head, leaving all tracked local poses intact.
            if(!continuingGrip&&!climb.Mantling)ApplyMotorTurn(step);
            Vector3 before=transform.position,supportCorrection=Vector3.zero;
            if(UseSourceHeadHull)
            {
                // Source climb motion sweeps only the head. Raising an anchored hand
                // must lower the head immediately, even while logical feet cross
                // the standing floor plane; locomotion still uses landing support.
                RaycastHit crouchFloor;CrouchFloorValid=HeadCollision.Support(transform.position,Head.transform.position,out crouchFloor);
                if(CrouchFloorValid)CrouchFloorY=crouchFloor.point.y;
                Vector3 requested=climb.OwnsMotion||traversal||vehicle||pull||coast?displacement:HeadCollision.LandingMotion(transform.position,Head.transform.position,displacement);
                if(climb.Climbing&&!climb.Mantling&&CrouchFloorValid)requested.y=R23GrabCrouchLimit.DownwardMotion(Head.transform.position.y,CrouchFloorY,R23CalibrationState.TargetEye,requested.y);bool exclusionWalk=ExclusionWalkFrame(climb.OwnsMotion||traversal||vehicle||pull||coast||exclusionFlight,requested);if(exclusionWalk){requested=CrouchWalk(requested);requested=WalkBodyColumn(requested);}
                bool standingWalk=grounded&&!climb.OwnsMotion&&!traversal&&!vehicle&&!pull&&requested.y<=0&&!gliding&&(MenuLocomotion||Activities==null||!Activities.PadLaunchActive);
                if(vehicle)requested=VehicleChassisMotion(requested);
                Vector3 safe=coast?SweptGrappleMotion(requested,false,true,out ceiling,out supportCorrection):pull&&(swimming||hooking)?SweptSwimMotion(requested,out ceiling,out supportCorrection):pull?SweptPullMotion(requested,out ceiling,out supportCorrection):traversal?SweptTraversalMotion(requested,out ceiling,out supportCorrection):VerifiedHeadMotion(Head.transform.position,requested,true,standingWalk,out ceiling,true);
                bool feetHeld=false;if(!coast&&!vehicle&&!climb.Climbing&&!traversal&&!pull)safe=KeepFeetOnFloor(transform.position,safe,out feetHeld);
                if(fling&&ceiling&&requested.y>0&&safe.y>.001f){
                    bool blocked;
                    safe=VerifiedHeadMotion(Head.transform.position,safe,false,false,out blocked);
                    // A real ascending tangent keeps its accepted vertical speed.
                    // A flat ceiling still blocks ascent and clears the launch.
                    if(!blocked&&safe.y>.001f)ceiling=false;
                }
                body.enabled=false;
                if(supportCorrection.y>0){transform.position+=supportCorrection;TraceLocomotion("grapple-mantle");}
                transform.position+=safe;body.enabled=true;TraceLocomotion("motor-sweep");
#if UNITY_EDITOR
                if(CaptureAdvanceTrace)AdvanceTrace="before="+before.ToString("F3")+" requested="+requested.ToString("F3")+" safe="+safe.ToString("F3")+" afterSafe="+transform.position.ToString("F3")+" walk="+exclusionWalk+" standing="+standingWalk;
#endif
                float supportEyeHeight=Head.transform.position.y-transform.position.y;Vector3 correction;grounded=false;
                if(coast)grounded=safe.y<=.0001f&&FeetOnFloor(transform.position);
                else if(!climb.OwnsMotion&&!traversal&&!vehicle&&!pull&&(MenuLocomotion||Activities==null||!Activities.PadLaunchActive)&&displacement.y<=0&&ResolveVerifiedSupport(transform.position,Head.transform.position,proposedVelocity,seconds,Mathf.Clamp(Head.transform.position.y-transform.position.y-bodyColumn.ChinBelowEye,.45f,2.2f)+.0025f,false,out correction,gliding))
                {if(RefuseWalkStep(exclusionWalk,correction.y,before,supportEyeHeight))correction=Vector3.zero;else{body.enabled=false;transform.position+=correction;body.enabled=true;}grounded=true;supportCorrection=correction;TraceLocomotion("support");}
                else{RefuseBlockedSupport(exclusionWalk,before);if(feetHeld&&!climb.OwnsMotion&&!traversal&&!pull)grounded=true;}
            }
            else
            {
                CollisionFlags flags=body.Move(displacement);grounded=body.isGrounded||(flags&CollisionFlags.Below)!=0;ceiling=(flags&CollisionFlags.Above)!=0;
            }
            if(!MenuLocomotion&&Activities!=null&&Activities.PadLaunchActive&&!ceiling)grounded=false;
            // Support elevation is a positional correction, never launch energy.
            // Original player._resolve_support explicitly publishes velocity.y=0.
            Vector3 acceptedPhysical=transform.position-before-supportCorrection;
            motor.SetVelocity(R23RootVelocity.Accept(F(transform.position-before),F(supportCorrection),seconds,grounded,ceiling));DistanceMoved+=Vector3.Distance(before,transform.position);
            if(groundCarry.sqrMagnitude>1e-4f)ClampGroundCarry(displacement,acceptedPhysical,seconds);
            if(evaluatedClimb){var accepted=Climbing.AcceptMotion(acceptedPhysical,seconds,grounded,ceiling);if(climb.OwnsMotion){motor.SetVelocity(F(accepted.Velocity));grounded=accepted.Grounded;}}
            RememberCyberRoof(grounded&&!climb.OwnsMotion&&!vehicle&&!pull&&!traversal&&!step.Jumped);RememberMoon(grounded&&!climb.OwnsMotion&&!vehicle&&!pull&&!traversal&&!step.Jumped);
            if(pull&&!AcceptPitCarry()&&!AcceptPitHook(acceptedPhysical,seconds)&&!AcceptPitSwim(acceptedPhysical,seconds))AcceptGrapplePull(displacement,acceptedPhysical,seconds,supportCorrection.y);
            if(vehicle){AcceptVehicleVelocity(F(acceptedPhysical/seconds));grounded=false;}
            if(traversal&&!Jetting){
                motor.SetVelocity(TraversalAccepted(acceptedPhysical,seconds,proposedVelocity.magnitude));
                grounded=FeetOnFloor(transform.position);
            }else if(traversal&&Jetting&&!coast)grounded=false;
            if(Activities!=null&&!MenuLocomotion)Activities.AcceptMotion(traversal||vehicle||pull?U(motor.Velocity)*seconds:acceptedPhysical,seconds,grounded,ceiling,traversal||vehicle||pull);
            PublishFlightTelemetry(gliding);
            PresentTraversal();if(UseSourceHeadHull&&Head!=null){previousPhysicalHead=Head.transform.position;havePhysicalHead=true;if((!Ashfall.Integration.Playable.Climbing.R23HeadCollision.FullEyeSafety||!HeadClearanceBlocked)&&(!Ashfall.Integration.Playable.Expansion.R25Features.HeadClearance||HeadCollision.HeadClear(Head.transform.position))){previousSourceHead=Head.transform.position;haveSourceHead=true;}}
        }
        void SynchronizeSourceHead()
        {
            if(Ashfall.Integration.Playable.Expansion.R25Features.HeadClearance){SynchronizeClearanceHead();return;}Vector3 desired=Head.transform.position;
            if(haveSourceHead)
            {bool hitCeiling;Vector3 actual=HeadCollision.Sweep(previousSourceHead,desired-previousSourceHead,false,out hitCeiling,false,true);TrackingOrigin.position+=previousSourceHead+actual-desired;}
            // Source recenters logical feet beneath the safe head by applying equal
            // and opposite root/origin translations. Raw tracked local poses survive.
            Vector3 recenter=Head.transform.position-transform.position;recenter.y=0;Vector3 origin=TrackingOrigin.position;
            body.enabled=false;transform.position+=recenter;artificialOriginOffset+=recenter;TrackingOrigin.position=origin;body.enabled=true;
            previousSourceHead=Head.transform.position;haveSourceHead=true;
        }
        // Focused native smoke uses the same input/motor/controller path. It does
        // not constitute a real headset/controller tracking test.
        public void SmokeMove(Vector2 axis,float seconds)
        {Advance(new DeviceSample{Focused=true,MoveX=axis.x,MoveY=axis.y,HeadPosition=F(Head.transform.localPosition)},seconds);}
        public void SmokeXrMove(Vector2 axis,float seconds)
        {
            var left=new HandSample{Tracked=true,Position=F(Left.localPosition),StickX=axis.x,StickY=axis.y};
            var right=new HandSample{Tracked=true,Position=F(Right.localPosition)};
            Advance(R23InputProjection.Sample(true,true,F(Head.transform.localPosition),left,right,false,PrimaryHand,false,GripRuns),seconds);
        }
        public void SmokeXrHands(float leftGrip,float rightTrigger,float seconds)
        {
            var left=new HandSample{Tracked=true,Position=F(transform.InverseTransformPoint(Left.position)),Grip=leftGrip};
            var right=new HandSample{Tracked=true,Position=F(transform.InverseTransformPoint(Right.position)),Trigger=rightTrigger};
            Advance(R23InputProjection.Sample(true,true,F(transform.InverseTransformPoint(Head.transform.position)),left,right,false,PrimaryHand,false,GripRuns),seconds);
        }
#if UNITY_EDITOR || UNITY_STANDALONE
        // XR-off native fixtures publish hand input through the same public
        // samples consumed by Root.Update, after the ordinary motor smoke frame.
        public void SmokeMenuMove(Vector2 axis,float turn,float seconds)
        {
            if(XRSettings.isDeviceActive)throw new System.InvalidOperationException("Simulated menu motion requires XR disabled");
            var left=new HandSample{Tracked=true,StickX=axis.x,StickY=axis.y};var right=new HandSample{Tracked=true,StickX=turn};LeftInput=left;RightInput=right;
            Advance(R23InputProjection.Sample(true,true,F(transform.InverseTransformPoint(Head.transform.position)),left,right,MotionPaused,PrimaryHand,false,GripRuns),seconds);
        }
        public void SmokeTrackedHands(HandSample left,HandSample right)
        {
            if(XRSettings.isDeviceActive)throw new System.InvalidOperationException("Simulated hands require XR disabled");
            LeftInput=left;RightInput=right;
            LeftAimTracked=left.Tracked;RightAimTracked=right.Tracked;
            LeftAimPosition=Left.position;RightAimPosition=Right.position;
            LeftAimRotation=Left.rotation;RightAimRotation=Right.rotation;
        }
#endif
        public void ResetPose()
        {
            ReadPilotSeat=null;PilotSeated=false; // Warp Speed review: a teleport/respawn ends any piloted seat (the craft sees its reader gone and wrecks).
            if(menuSpawnActive&&MenuWorld!=null&&MenuWorld.Visible){EnterMenuPlacement();return;}
            ClearGrapplePull();CancelTraversal();if(body==null)return;ResetRampCrouch();body.enabled=false;transform.SetPositionAndRotation(spawn,spawnRotation);body.enabled=true;
            // Map spawns name physical feet. Stage-space HMD X/Z can be nonzero
            // even while standing still: move the origin, never raw tracked poses.
            if(TrackingOrigin!=null&&Head!=null){Vector3 p=TrackingOrigin.localPosition;p.x=-Head.transform.localPosition.x;p.z=-Head.transform.localPosition.z;TrackingOrigin.localPosition=p;}
            motor.ResetMotion();input.Disarm();movementHeading.Reset();grounded=false;ceiling=false;Paused=false;CrouchFloorValid=false;
            haveSourceHead=false;havePhysicalHead=false;RequestHeadRecovery(Ashfall.Integration.Playable.Exclusion.R25RecoveryReason.Respawn,true);
            artificialOriginOffset=Vector3.zero;
            flightImpulse = Vector3.zero;groundCarry=Vector3.zero;
            FlightArmsSpread = false;
            ResetButtonGlide();SpeedModifierBus.OnSkyTrack=false;
            PublishFlightTelemetry(false);
        }
        public void SetSpawn(Vector3 location,Vector3 lookAt)
        {if(TryEnterMenuSpawn(location))return;menuSpawnActive=false;spawn=location;Vector3 forward=lookAt-location;forward.y=0;spawnRotation=forward.sqrMagnitude>.01f?Quaternion.LookRotation(forward):Quaternion.identity;ResetPose();}
        public void DisarmMotion(){ClearGrapplePull();CancelVehicle();CancelTraversal();if(motor!=null)motor.ResetMotion();flightImpulse=Vector3.zero;groundCarry=Vector3.zero;ResetButtonGlide();SpeedModifierBus.OnSkyTrack=false;input.Disarm();movementHeading.Reset();}
        // player.initialize_vertical_combat_system sets _last_head AFTER origin
        // translation: do not resweep calibration as physical room-scale motion.
        public void AcceptCalibratedTrackingOrigin()
        {if(menuSpawnActive&&MenuWorld!=null&&MenuWorld.Visible){EnterMenuPlacement();return;}DisarmMotion();if(Head!=null&&CrouchOwnsHeight)ApplyCrouchOrigin(StandingOriginY());if(Head!=null){if(Ashfall.Integration.Playable.Expansion.R25Features.HeadClearance&&haveSourceHead){bool hit;Vector3 desired=Head.transform.position;Vector3 safe=VerifiedHeadMotion(previousSourceHead,desired-previousSourceHead,false,false,out hit);TrackingOrigin.position+=previousSourceHead+safe-desired;}previousSourceHead=previousPhysicalHead=Head.transform.position;haveSourceHead=havePhysicalHead=true;}RequestHeadRecovery(Ashfall.Integration.Playable.Exclusion.R25RecoveryReason.Calibration,false);}

        public void ApplySettings(R23UiSettings value)
        {
            if(value==null||tuning==null)return;
            tuning.WalkMultiplier=value.WalkMultiplier;tuning.Turning=value.Turning==R23Turning.Snap?TurnStyle.Snap:TurnStyle.Smooth;
            tuning.SnapRadians=value.SnapDegrees*Mathf.Deg2Rad;tuning.SmoothRadiansPerSecond=value.SmoothDegreesPerSecond*Mathf.Deg2Rad;
            gripSprint=value.GripSprint;handHeading=value.Forward==R23Forward.LeftController;motor.Settings=new Speed(this);input.Disarm();movementHeading.Reset();
            AudioListener.volume=value.MasterVolume*Networking.VoiceDuck.Gain;
            // R5: the r4 "pause at zero" experiment is withdrawn (playtest 4: silent game).
            if(AudioListener.pause)AudioListener.pause=false;
            Debug.LogFormat(LogType.Log,LogOption.NoStacktrace,this,"R26 audio master={0:F2} sfx={1:F2} music={2:F2} ambience={3:F2}",value.MasterVolume,value.SfxVolume,value.MusicVolume,value.AmbienceVolume);
        }
        void OnApplicationFocus(bool focused){if(!focused&&!SessionFocused){input.Disarm();movementHeading.Reset();}LogAudioState(focused?"focus":"unfocus");}
        void OnApplicationPause(bool paused){if(paused)Diagnostics.FrameLog.Close();LogAudioState(paused?"pause":"resume");audioLastDsp=-1;audioStallSince=-1;}
        // R7 (playtest 6 silent game): on the headset the game's audio output
        // stream was seen to stop and not restart after a pause/resume. While
        // focused, a DSP clock that stops advancing for 1.5 s means the output
        // died: reset it (at most every 10 s) and restart looping sounds.
        double audioLastDsp=-1;float audioStallSince=-1,nextAudioReset;
        public int AudioOutputResets {get;private set;}
        void TickAudioWatch()
        {
            if(!SessionFocused||AudioListener.pause||Time.timeScale<=0){audioLastDsp=-1;audioStallSince=-1;return;}
            double dsp=UnityEngine.AudioSettings.dspTime;float now=Time.realtimeSinceStartup;
            if(audioLastDsp>=0&&dsp<=audioLastDsp)
            {
                if(audioStallSince<0)audioStallSince=now;
                else if(now-audioStallSince>1.5f&&now>=nextAudioReset){nextAudioReset=now+10;audioStallSince=-1;ResetAudioOutput();}
            }
            else audioStallSince=-1;
            audioLastDsp=dsp;
        }
        void ResetAudioOutput()
        {
            var loops=new List<AudioSource>();
            foreach(var source in FindObjectsByType<AudioSource>())if(source!=null&&source.isPlaying&&source.loop)loops.Add(source);
            bool ok=UnityEngine.AudioSettings.Reset(UnityEngine.AudioSettings.GetConfiguration());
            int restarted=0;foreach(var source in loops)if(source!=null&&source.isActiveAndEnabled){source.Play();restarted++;}
            AudioOutputResets++;audioLastDsp=-1;
            Debug.LogFormat(LogType.Warning,LogOption.NoStacktrace,this,"R27 audio output stalled: reset={0} loopsRestarted={1} resets={2}",ok,restarted,AudioOutputResets);
        }
        void LogAudioState(string reason)
        {
            var config=UnityEngine.AudioSettings.GetConfiguration();
            Debug.LogFormat(LogType.Log,LogOption.NoStacktrace,this,"R27 audio {0} dsp={1:F3} rate={2} buffer={3} listenerVolume={4:F2} listenerPaused={5} focused={6}",reason,UnityEngine.AudioSettings.dspTime,config.sampleRate,config.dspBufferSize,AudioListener.volume,AudioListener.pause,SessionFocused);
        }
        void OnEnable() { SpeedModifierBus.OnVelocityImpulseRequested += QueueFlightImpulse; }
        void OnDisable(){SpeedModifierBus.OnVelocityImpulseRequested -= QueueFlightImpulse;flightImpulse=Vector3.zero;groundCarry=Vector3.zero;flightAimLock=false;FlightArmsSpread=false;ResetButtonGlide();SpeedModifierBus.OnSkyTrack=false;PublishFlightTelemetry(false);DisposeMenuPlacement();ClearGrapplePull();CancelVehicle();CancelTraversal();input.Disarm();movementHeading.Reset();}
        void OnDestroy(){if(dualTouch!=null)dualTouch.Dispose();DisposeMenuPlacement();Application.onBeforeRender-=TrackLatePoses;}
        static Float3 F(Vector3 p){return new Float3(p.x,p.y,p.z);}static Vector3 U(Float3 p){return new Vector3(p.X,p.Y,p.Z);}
    }
}
#endif

namespace Ashfall.Integration.Playable
{
    // Pure SI feedback policy shared by the actual motor and CPU regression cases.
    // Native collision still supplies accepted displacement/support/ceiling flags.
    public static class R23RootVelocity
    {
        public static Ashfall.Core.Float3 Accept(Ashfall.Core.Float3 total,Ashfall.Core.Float3 support,float seconds,bool grounded,bool ceiling)
        {
            if(!total.IsFinite||!support.IsFinite||float.IsNaN(seconds)||float.IsInfinity(seconds)||seconds<=0||seconds>.1f)throw new System.ArgumentException("accepted root motion");
            var velocity=new Ashfall.Core.Float3((total.X-support.X)/seconds,(total.Y-support.Y)/seconds,(total.Z-support.Z)/seconds);
            if(grounded||(ceiling&&velocity.Y>0))velocity=new Ashfall.Core.Float3(velocity.X,0,velocity.Z);
            if(!velocity.IsFinite||System.Math.Abs(velocity.X)>10000||System.Math.Abs(velocity.Y)>10000||System.Math.Abs(velocity.Z)>10000)throw new System.ArgumentException("accepted root velocity");
            return velocity;
        }
    }
}
