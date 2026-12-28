#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    // A grip belongs to a particular segment, even when the box has already been reused.
    internal sealed class SpeedSkyRoadContact : MonoBehaviour
    {
        internal BoxCollider Box { get; private set; }
        uint generation;

        internal void Initialize()
        {
            Box = gameObject.AddComponent<BoxCollider>();
            Box.contactOffset = .005f;
            Box.enabled = false;
        }

        internal void Harden(Vector3 center, Quaternion rotation, Vector3 halfSize)
        {
            transform.SetPositionAndRotation(center, rotation);
            Box.size = halfSize * 2f;
            Box.enabled = true;
        }

        internal void Recycle()
        {
            Box.enabled = false;
            generation++;
        }

        internal Grip CaptureGrip() => new Grip(this);

        internal readonly struct Grip
        {
            readonly SpeedSkyRoadContact surface;
            readonly uint generation;

            internal Grip(SpeedSkyRoadContact surface)
            {
                this.surface = surface;
                generation = surface.generation;
            }

            internal bool Lost => !ReferenceEquals(surface, null) &&
                (surface == null || surface.generation != generation || !surface.Box.enabled ||
                 !surface.gameObject.activeInHierarchy);
        }
    }
}
#endif
