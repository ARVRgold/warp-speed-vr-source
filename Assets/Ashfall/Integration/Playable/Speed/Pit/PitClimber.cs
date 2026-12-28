#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using UnityEngine;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>Does a person really get there with the powers? The hands and buttons of PitWalker for places one cannot walk to: grips the wall and pulls, lets go to fling, holds the jetpack's button, spreads the wings, pulls the builder's trigger. All of it through the game's own input, one hand full of gun.</summary>
    internal sealed class PitClimber
    {
        enum Act { Walk, Reach, Pull, Fly } Act act; float t, clock, built, stuckDown; bool spent; Vector3 look, grip, along; bool leap;
        internal string Doing = "";
        internal void Step(R23PlayableLoop loop, PitSelf you, Vector3 to, PitPowers can, bool build, float dt)
        {
            var rig = loop.Rig; int free = rig.PrimaryHand == 0 ? 1 : 0; var head = rig.Head.transform; var d = to - you.Feet; var flat = PitNav.Flat(d); float far = flat.magnitude; bool ground = rig.SmokeGrounded, jet = false, wings = false, jump = false; clock += dt; t += dt;
            if (far > .4f) look = look == Vector3.zero ? flat.normalized : Vector3.Slerp(look, flat.normalized, 1f - Mathf.Exp(-9f * dt)); if (look == Vector3.zero) look = PitNav.Flat(you.Look).normalized; look.y = 0f; look.Normalize(); var right = Vector3.Cross(Vector3.up, look); float yaw = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg, pitch = 0f, stick = far > .3f ? Mathf.Clamp(far, .35f, 1f) : 0f;
            Vector3? hand = null; bool hold = false, pull = false; int mask = you.Run.Floor.Mask; Doing = "walks";
            if (build) { stick = 0f; built += dt; pull = built % 1.6f > .5f && built % 1.6f < 1.1f; Doing = "builds"; pitch = -4f; free = 1 - free; if (you.Tools.Held != null) { you.Tools.Tap(); pull = false; } /* 0.5.1: the gun hand builds, empty */ hand = head.position + look * .45f + right * (free == 0 ? -.2f : .2f) + Vector3.down * .3f; }
            else if ((can & PitPowers.Jet) != 0)
            {
                bool up = d.y > (ground ? .5f : .1f); wings = (can & PitPowers.Glide) != 0 && !ground && far > 4f && d.y < 3f; jet = up && (!ground || rig.JetpackFuel > .7f || far > 3f) || !ground && !wings && far > 2f && d.y > -1.5f; if (ground && up && rig.JetpackFuel <= .7f) stick = 0f; if (ground || rig.JetpackFuel > .45f) spent = false; else if (rig.JetpackFuel < .02f) spent = true; if (spent && !Floors.OnAir.Stubborn) jet = false; /* empty: let go until there is something in it again */ if (up && d.y > 1.2f && !wings && !Floors.OnAir.Stubborn) { float high = Mathf.Min(d.y + 1f, 4f); if (Physics.Raycast(head.position, Vector3.up, high, mask, QueryTriggerInteraction.Ignore)) stick = -1f; else if (!ground && Physics.Raycast(head.position + look * 1.3f, Vector3.up, high, mask, QueryTriggerInteraction.Ignore)) stick = 0f; } /* looks up: out from under a roof first, then up past its edge */ if (wings) pitch = Mathf.Clamp(Mathf.Atan2(d.y, far) * Mathf.Rad2Deg, -35f, 20f); Doing = jet && wings ? "burns" : wings ? "glides" : jet ? "jets" : "walks";
            }
            else if ((can & PitPowers.Glide) != 0 && !ground && far > 6f) { wings = true; pitch = Mathf.Clamp(Mathf.Atan2(d.y, far) * Mathf.Rad2Deg, -35f, 10f); Doing = "glides"; }
            else if ((can & PitPowers.Climb) != 0)
            {
                RaycastHit hit; bool wall = Physics.Raycast(you.Feet + Vector3.up * .5f, look, out hit, .85f, mask, QueryTriggerInteraction.Ignore) || Physics.Raycast(head.position + Vector3.down * .3f, look, out hit, .85f, mask, QueryTriggerInteraction.Ignore), hole = ground && far > 2.2f && !Physics.Raycast(you.Feet + look * .75f + Vector3.up * .3f, Vector3.down, 1.4f, mask, QueryTriggerInteraction.Ignore);
                if (act == Act.Walk && (wall && d.y > .35f || hole) || act == Act.Fly && t > .3f && wall && rig.MotionVelocity.y < 1.5f && d.y > .2f) { leap = hole; Vector3 at; if (Hold(head.position, look, right, free, mask, leap, out at)) { act = Act.Reach; t = 0f; grip = at; along = leap ? (-look * .85f + Vector3.down * .55f).normalized : Vector3.down; } else if (hole) { jump = true; act = Act.Fly; t = 0f; Doing = "jumps"; } }
                if (act == Act.Reach) { stick = 0f; hand = grip; Doing = "reaches"; if (t > .1f) { act = Act.Pull; t = 0f; grip -= head.position; } }
                else if (act == Act.Pull) { stick = 0f; hold = true; hand = head.position + grip + along * (2.3f * Mathf.Max(0f, t - .05f)); Doing = "pulls"; if (t > .46f) { act = Act.Fly; t = 0f; hold = false; } }
                else if (act == Act.Fly) { Doing = "flies"; if (t > .25f && ground) act = Act.Walk; if (t > 3f) act = Act.Walk; }
            }
            if (ground && act == Act.Walk && stick > 0f && !build && you.Run.Script is Floors.OnAir && Hurdle(you.Feet, look, mask)) { jump = true; stick = 1f; Doing = "jumps"; } if (ground && Late(you)) jump = true; if (ground && jet && !jump) { if ((stuckDown += dt) > .5f) { jet = false; if (stuckDown > .6f && rig.JetpackFuel > .7f) stuckDown = 0f; } } else stuckDown = 0f; /* landed with the button still down: let go, wait for the tank and press again, as anybody would */ if (build) jump = jet = false; else if (you.Tools.Held == null && Doing != "builds" && you.Tools.Bag.Exists(c => PitTools.Shoots(c.What))) you.Tools.Tap(); rig.SmokeSqueeze = wings && you.Run.Script is Floors.OnAir race && race.Heats && SpeedHeat.Live && SpeedHeat.Meter.Ready; /* both grips: WARP */ rig.SmokePowers(yaw, pitch, free, hand, hold, pull, jet || jump, wings, stick, dt);
        }
        /// <summary>A ring or a plug on the floor is about to arrive: jump. Three of four are seen in time.</summary>
        internal static bool Late(PitSelf you) { if ((int)(you.Run.Clock / 1.7f) % 4 == 0) return false; foreach (var f in you.Run.Foes) { bool low; if (!f.Dead && f.Brain.Due(you, out low) < .14f && low) return true; } return false; }
        /// <summary>Something knee-high right ahead with nothing over it: level 0's pipes.</summary>
        static bool Hurdle(Vector3 feet, Vector3 look, int mask) { RaycastHit hit; return Physics.Raycast(feet + Vector3.up * .3f, look, out hit, .95f, mask, QueryTriggerInteraction.Ignore) && !Physics.Raycast(feet + Vector3.up * .95f, look, 1.6f, mask, QueryTriggerInteraction.Ignore); }
        /// <summary>Something solid within the reach of an arm: ahead and high for climbing; anything at all, first of all low, for a throw across a gap.</summary>
        static bool Hold(Vector3 head, Vector3 look, Vector3 right, int free, int mask, bool any, out Vector3 at)
        {
            RaycastHit hit; at = head; for (int i = 0; i < 9; i++) { var from = head + Vector3.up * (.4f - i * .15f); if (Physics.Raycast(from, look, out hit, 1f, mask, QueryTriggerInteraction.Ignore) && (hit.point - head).magnitude < 1.2f) { at = hit.point - look * .06f; return true; } }
            if (!any) return false; for (int i = 0; i < 24; i++) { var way = Quaternion.AngleAxis(i * 45f, Vector3.up) * look + Vector3.down * (.1f + .55f * (i / 8)); if (Physics.Raycast(head + Vector3.down * .35f, way.normalized, out hit, 1.15f, mask, QueryTriggerInteraction.Ignore)) { at = hit.point - way.normalized * .06f; return true; } } return false;
        }
    }
}

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        /// <summary>SmokeBody with a free hand of its own: where it is, whether it grips or pulls its trigger; the jetpack's and the wings' button as the settings have them.</summary>
        internal bool SmokeSqueeze; internal void SmokePowers(float yaw, float pitch, int free, Vector3? hand, bool grip, bool trigger, bool jet, bool wings, float stickY, float seconds)
        {
            if (UnityEngine.XR.XRSettings.isDeviceActive) throw new System.InvalidOperationException("Smoke body requires XR disabled");
            if (enabled) enabled = false; SpeedModifierBus.OnVelocityImpulseRequested -= QueueFlightImpulse; SpeedModifierBus.OnVelocityImpulseRequested += QueueFlightImpulse; Tracking = SessionFocused = DisplayRunning = true; TraversalInputAllowed = true; var head = Head.transform;
            head.localPosition = new Vector3(0f, 1.7f, 0f); head.localRotation = Quaternion.Euler(-pitch, Mathf.DeltaAngle(transform.eulerAngles.y, yaw), 0f); var look = head.rotation; var hold = look * Quaternion.Inverse(HandsWeapons.R23TrackedGripPose.LocalRotation); bool wide = wings && SpeedControlsConfig.AllowsTPoseFlight;
            Left.SetPositionAndRotation(head.position + look * (wide ? new Vector3(-.78f, -.2f, .05f) : new Vector3(-.19f, -.24f, .34f)), hold); Right.SetPositionAndRotation(head.position + look * (wide ? new Vector3(.78f, -.2f, .05f) : new Vector3(.17f, -.20f, .38f)), hold); if (hand.HasValue && !wide) (free == 0 ? Left : Right).position = hand.Value;
            if (!input.LeftReady) { stickY = 0f; jet = grip = trigger = false; } bool button = wings && !wide; HandSample Side(int i) { bool mine = i == free; return new HandSample { Tracked = true, Primary = mine && jet && SpeedControlsConfig.JetpackTrigger == SpeedJetpackTrigger.JumpButton, Secondary = mine && button, Grip = mine && grip || SmokeSqueeze ? 1f : 0f, Trigger = mine && trigger ? 1f : 0f, StickY = i == 0 ? stickY : 0f, Position = F(transform.InverseTransformPoint((i == 0 ? Left : Right).position)) }; }
            LeftInput = Side(0); RightInput = Side(1); LeftAimTracked = RightAimTracked = true; LeftAimPosition = Left.position; RightAimPosition = Right.position; LeftAimRotation = RightAimRotation = look;
            if (UseSourceHeadHull && !CarrierActive) SynchronizeSourceHead(); if (Calibration != null) Calibration.Tick(true, true, false, seconds);
            Advance(R23InputProjection.Sample(true, true, F(transform.InverseTransformPoint(head.position)), LeftInput, RightInput, MotionPaused, PrimaryHand, ReservePrimaryMarkTurn, gripSprint), seconds); TickHeadRecovery(); Physics.SyncTransforms();
        }
    }
}
#endif
