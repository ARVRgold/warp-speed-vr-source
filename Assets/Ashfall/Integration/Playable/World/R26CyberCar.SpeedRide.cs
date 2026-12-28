using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    // Warp Speed playtest 1: "you should be able to grab the UAV and ride it". The climbing system already carries a
    // hand anchored on a moving R26CyberCar (R23VRClimbing.TryGrab/RefreshContact) and adds the car's velocity when
    // the hand lets go (R23ClimbState.ApplyCarrier). The UAV's tow bar is the same kind of body: one kinematic
    // compound under the map root, moved smoothly every frame. Id 0 means "not a traffic car", so LAN presence never
    // pins the rider to a traffic slot.
    public sealed partial class R26CyberCar
    {
        /// <summary>Builds a small rideable body from boxes (local centres and sizes) and makes it solid at once.</summary>
        internal void InitializeRide(Vector3[] centers, Vector3[] sizes)
        {
            Id = 0;
            chassis = gameObject.AddComponent<Rigidbody>();
            chassis.isKinematic = true;
            chassis.useGravity = false;
            chassis.interpolation = RigidbodyInterpolation.None;
            for (int i = 0; i < centers.Length && i < sizes.Length; i++)
            {
                var box = gameObject.AddComponent<BoxCollider>();
                box.center = centers[i];
                box.size = sizes[i];
            }
            solid = true;
            chassis.detectCollisions = true;
            Generation++;
        }

        /// <summary>Moves the ride along its path. Continuous motion never bumps Generation, so a hand stays on.</summary>
        internal void Ride(Vector3 position, Quaternion rotation)
        {
            transform.SetPositionAndRotation(position, rotation);
        }

        /// <summary>Lets go of every rider (their grip is lost) and stops colliding; used when the UAV leaves.</summary>
        internal void EndRide()
        {
            if (!solid) return;
            solid = false;
            if (chassis != null) chassis.detectCollisions = false;
            foreach (var box in GetComponents<BoxCollider>()) box.enabled = false;
            Generation++;
        }
    }
}
