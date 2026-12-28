#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Appearance
{
    // 0.5.6: a friend whose race a sword has just spoiled rolls about the way they fly. The body is posed upright as always and
    // turned as a whole afterwards; it is put straight again before it is posed the next time.
    public sealed partial class R23PlayerAppearance
    {
        float roll; Vector3 rollCentre, rollAxis; bool rolled; Transform rolledRoot; Vector3 straightAt; Quaternion straightTurn;
        /// <summary>The body has just been turned: whatever is not part of it (gloves, sword) turns along.</summary>
        internal Action<Quaternion, Vector3> Rolled;
        /// <summary>Degrees about an axis through a point of the world, for this frame. 0: upright.</summary>
        internal void SetRoll(float degrees, Vector3 centre, Vector3 axis) { roll = degrees; rollCentre = centre; rollAxis = axis; }
        void StandStraight()
        {
            if (!rolled) return; rolled = false;
            if (rolledRoot != null) { rolledRoot.localPosition = straightAt; rolledRoot.localRotation = straightTurn; }
            rolledRoot = null;
        }
        void RollOver()
        {
            if (roll == 0f || !RemoteMode || current == null || current.Root == null || !current.Root.activeSelf) return;
            rolledRoot = current.Root.transform; straightAt = rolledRoot.localPosition; straightTurn = rolledRoot.localRotation; rolled = true;
            var turn = Quaternion.AngleAxis(roll, rollAxis);
            rolledRoot.SetPositionAndRotation(rollCentre + turn * (rolledRoot.position - rollCentre), turn * rolledRoot.rotation);
            Rolled?.Invoke(turn, rollCentre);
        }
    }
}
#endif
