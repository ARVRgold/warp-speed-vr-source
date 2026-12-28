#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    // BOTMOVE: allocation-free views of traversal state for the movement recorder (WebState allocates).
    public sealed partial class R23VRRig
    {
        internal bool TryReadGrappleAnchor(int hand,out Vector3 anchor)
        {
            anchor=Vector3.zero;
            if(hand<0||hand>1||!webRopes[hand].Attached)return false;
            anchor=U(webRopes[hand].Anchor);return true;
        }
    }
}
#endif
