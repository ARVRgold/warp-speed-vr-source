#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Networking
{
    // 0.5.6: a friend who was cut in a race spins out. The headset over there says where head and hands are, as always; the roll
    // is added here, last of all, and taken back before the next frame is worked out.
    public sealed partial class R24LanRemoteAvatar
    {
        /// <summary>Degrees left of this friend's spin out (0: flying straight).</summary>
        internal float Spin { get; private set; }
        bool handsTurned; Vector3 leftWas, rightWas; Quaternion leftTurnWas, rightTurnWas;
        void Upright()
        {
            if (!handsTurned) return; handsTurned = false;
            left.localPosition = leftWas; left.localRotation = leftTurnWas; right.localPosition = rightWas; right.localRotation = rightTurnWas;
        }
        void RollWith(Appearance.R23PlayerAppearance body)
        {
            if (body.Rolled == null) body.Rolled = TurnHands;
            Vector3 way = V(target.Velocity); if (way.sqrMagnitude < 4f) way = head.forward;
            body.SetRoll(Spin, head.position - Vector3.up * .5f, way.normalized);
        }
        void TurnHands(Quaternion turn, Vector3 centre)
        {
            leftWas = left.localPosition; rightWas = right.localPosition; leftTurnWas = left.localRotation; rightTurnWas = right.localRotation; handsTurned = true;
            left.SetPositionAndRotation(centre + turn * (left.position - centre), turn * left.rotation);
            right.SetPositionAndRotation(centre + turn * (right.position - centre), turn * right.rotation);
        }
    }
}
#endif
