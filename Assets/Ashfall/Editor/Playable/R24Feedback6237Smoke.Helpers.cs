#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable;
using UnityEditor;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    // Small helpers several of the feedback checks share.
    public static partial class R24Feedback6237Smoke
    {
        static void C1Shader(Shader shader) { Need(shader != null, "Actual shader"); foreach (var e in ShaderUtil.GetShaderMessages(shader)) Need(e.severity.ToString() != "Error", e.message); }

        static bool ClearBotPlayerSpot(R23PlayableLoop loop, Vector3 candidate, out Vector3 supported)
        {
            supported = candidate; RaycastHit ground;
            if (!Physics.Raycast(candidate + Vector3.up * 2f, Vector3.down, out ground, 4f, (1 << 0) | (1 << 8), QueryTriggerInteraction.Ignore) || ground.normal.y < .7f) return false;
            supported = ground.point + Vector3.up * .04f; return loop.Rig.HeadCollision.Clear(supported + Vector3.up * 1.7088f, Vector3.zero);
        }
    }
}
#endif
