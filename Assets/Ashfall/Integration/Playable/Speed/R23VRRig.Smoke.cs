#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        /// <summary>
        /// Editor smokes with XR off: one frame of a body that is really there. Without it the rig counts as "headset off" and nothing
        /// moves it: no impulse, no gravity, no pad.
        /// </summary>
        public void SmokeBody(float yaw, float pitch, bool glide, bool jet, bool jump, float stickY, float seconds, float stickX = 0f)
        {
            if (UnityEngine.XR.XRSettings.isDeviceActive) throw new System.InvalidOperationException("Smoke body requires XR disabled");
            // Switching the rig's own loop off also makes it deaf to pushes (pads, roads, water, WARP): listen again.
            if (enabled) enabled = false; SpeedModifierBus.OnVelocityImpulseRequested -= QueueFlightImpulse; SpeedModifierBus.OnVelocityImpulseRequested += QueueFlightImpulse; Tracking = SessionFocused = DisplayRunning = true; TraversalInputAllowed = true; var head = Head.transform;
            head.localPosition = new Vector3(0f, 1.7f, 0f); head.localRotation = Quaternion.Euler(-pitch, Mathf.DeltaAngle(transform.eulerAngles.y, yaw), 0f); var look = head.rotation; var hold = look * Quaternion.Inverse(HandsWeapons.R23TrackedGripPose.LocalRotation); // a fist that points where you look
            Left.SetPositionAndRotation(head.position + look * new Vector3(-.19f, -.24f, .34f), hold); Right.SetPositionAndRotation(head.position + look * new Vector3(.17f, -.20f, .38f), hold);
            // Like a hand: after a teleport or a pause the stick must be let go once before it counts again.
            bool rest = !input.LeftReady; if (rest) { stickY = stickX = 0f; jet = false; glide &= !grounded; }
            LeftInput = new HandSample { Tracked = true, Primary = jet, Secondary = glide, StickX = stickX, StickY = stickY, Position = F(transform.InverseTransformPoint(Left.position)) };
            RightInput = new HandSample { Tracked = true, Primary = jump, Position = F(transform.InverseTransformPoint(Right.position)) };
            LeftAimTracked = RightAimTracked = true; LeftAimPosition = Left.position; RightAimPosition = Right.position; LeftAimRotation = RightAimRotation = look;
            if (UseSourceHeadHull && !CarrierActive) SynchronizeSourceHead(); if (Calibration != null) Calibration.Tick(true, true, false, seconds);
            Advance(R23InputProjection.Sample(true, true, F(transform.InverseTransformPoint(head.position)), LeftInput, RightInput, MotionPaused, PrimaryHand, ReservePrimaryMarkTurn, gripSprint), seconds); TickHeadRecovery(); Physics.SyncTransforms();
        }
        public bool SmokeGrounded { get { return grounded; } }
        /// <summary>Why the body does or does not walk.</summary>
        public string SmokeState { get { return "stick " + LastFrame.MoveY.ToString("0.0") + " armed " + input.LeftReady + " paused " + MotionPaused + " blocked " + GameplayBlocked + " grounded " + grounded+ " mult " + (ReadItemMovementMultiplier == null ? 1f : ReadItemMovementMultiplier()).ToString("0.00") + " v " + MotionVelocity.ToString("F1") + " at " + FeetWorld.ToString("F1"); } }
    }
}
#endif
