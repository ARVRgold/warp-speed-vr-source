#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    /// <summary>One frame of a piloted seat: where the seated eye is, which way the seat faces, the craft's velocity.</summary>
    public struct R23PilotSeatPose
    {
        /// <summary>World position of the seated eye (the player's captured head lands here).</summary>
        public Vector3 Eye;
        /// <summary>World yaw of the seat, degrees. The seat never pitches or rolls: the player's head is never tilted.</summary>
        public float Yaw;
        /// <summary>The craft's world velocity (handed to the player's own motor on release).</summary>
        public Vector3 Velocity;
        /// <summary>Last frame of the ride: the rig writes this pose, then releases the player with <see cref="Velocity"/>.</summary>
        public bool Release;
    }

    /// <summary>
    /// Warp Speed stream V: a seat the rig rides while a killstreak aircraft is piloted (the ULTRALIGHT). Unlike the
    /// team-launch carrier it keeps <see cref="CarrierActive"/> false, so the round keeps stepping, LAN raw tracking
    /// keeps publishing the pilot's pose and bots keep targeting the pilot's head. The aircraft integrates its flight
    /// inside <see cref="ReadPilotSeat"/> (called from Advance with this frame's step), so the cockpit and the head
    /// are placed in the same frame and never drift apart. Yaw follows the craft; pitch and roll never touch the head.
    /// </summary>
    public sealed partial class R23VRRig
    {
        /// <summary>Set by the piloted aircraft; called once per Advance with the step in seconds. Null = no seat.</summary>
        public System.Func<float, R23PilotSeatPose?> ReadPilotSeat;
        public bool PilotSeated { get; private set; }
        Vector3 pilotHeadAnchor;
        // Warp Speed review: the craft's velocity while seated, so MotionVelocity (bot aim lead, LAN presence) is not zero.
        Vector3 pilotSeatVelocity;
        float pilotHeadYaw;

        bool TryAdvancePilotSeat(float seconds)
        {
            R23PilotSeatPose? candidate = ReadPilotSeat == null ? null : ReadPilotSeat(seconds);
            if (!candidate.HasValue)
            {
                if (PilotSeated) EndPilotSeat(Vector3.zero);
                return false;
            }
            var seat = candidate.Value;
            pilotSeatVelocity = seat.Velocity.x - seat.Velocity.x == 0f && seat.Velocity.y - seat.Velocity.y == 0f && seat.Velocity.z - seat.Velocity.z == 0f ? seat.Velocity : Vector3.zero;
            if (!(seat.Eye.x - seat.Eye.x == 0f && seat.Eye.y - seat.Eye.y == 0f && seat.Eye.z - seat.Eye.z == 0f) || float.IsNaN(seat.Yaw) || float.IsInfinity(seat.Yaw))
            {
                if (PilotSeated) EndPilotSeat(Vector3.zero);
                return false;
            }
            Vector3 headLocal = transform.InverseTransformPoint(Head.transform.position);
            if (!PilotSeated)
            {
                // Boarding: the head as it is now becomes the seated eye, facing the way the player faces.
                PilotSeated = true;
                pilotHeadAnchor = headLocal;
                Vector3 look = Quaternion.Inverse(transform.rotation) * Head.transform.forward;
                pilotHeadYaw = look.x * look.x + look.z * look.z > .0001f ? Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg : 0f;
                if (Climbing != null) Climbing.ResetMotion();
                if (Activities != null) Activities.ResetCarrierMotion();
            }
            else
            {
                // The anchor re-centres slowly (seconds), so leaning out to look over the side still works.
                pilotHeadAnchor = Vector3.Lerp(pilotHeadAnchor, headLocal, 1f - Mathf.Exp(-Mathf.Max(0f, seconds) / 4f));
            }
            var rotation = Quaternion.Euler(0f, seat.Yaw - pilotHeadYaw, 0f);
            Vector3 before = transform.position;
            body.enabled = false;
            try { transform.SetPositionAndRotation(seat.Eye - rotation * pilotHeadAnchor, rotation); }
            finally { body.enabled = true; }
            motor.SetVelocity(new Ashfall.Core.Float3());
            grounded = false; ceiling = false;
            DistanceMoved += Vector3.Distance(before, transform.position);
            previousSourceHead = Head.transform.position; haveSourceHead = true;
            if (seat.Release) EndPilotSeat(seat.Velocity);
            return true;
        }

        void EndPilotSeat(Vector3 velocity)
        {
            PilotSeated = false;
            bool finite = velocity.x - velocity.x == 0f && velocity.y - velocity.y == 0f && velocity.z - velocity.z == 0f;
            if (motor != null) motor.SetVelocity(finite ? F(velocity) : new Ashfall.Core.Float3());
            grounded = false; ceiling = false; haveSourceHead = false;
            RequestHeadRecovery(Ashfall.Integration.Playable.Exclusion.R25RecoveryReason.CarrierExit, false);
        }
    }
}
#endif
