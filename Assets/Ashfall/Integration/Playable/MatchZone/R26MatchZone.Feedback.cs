#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.XR;

namespace Ashfall.Integration.Playable.MatchZone
{
    public sealed partial class R24MatchZone
    {
        bool hostOwnsDamage=true;
        void DrawVignette()
        {
            // The head-anchored bounds keep this draw in the camera's culling volume.
            // The shader expands the same quad to the clip rectangle of each eye.
            var pose=Matrix4x4.TRS(head.transform.position+head.transform.forward*(head.nearClipPlane+.1f),head.transform.rotation,Vector3.one);
            Graphics.DrawMesh(quad,pose,vignetteMaterial,0,head,0,null,UnityEngine.Rendering.ShadowCastingMode.Off,false,null,false);
            LastDrawCalls++;
        }
        public void SetDamageAuthority(bool authority){hostOwnsDamage=authority;}
        public void PlayDamageTick()
        {
            if(!viewEnabled)return;
            PulseZoneHand(XRNode.LeftHand);
            PulseZoneHand(XRNode.RightHand);
        }
        static void PulseZoneHand(XRNode hand)
        {
            var device=InputDevices.GetDeviceAtXRNode(hand);
            HapticCapabilities capabilities;
            if(device.isValid&&device.TryGetHapticCapabilities(out capabilities)&&capabilities.supportsImpulse&&capabilities.numChannels>0)
                device.SendHapticImpulse(0,.35f,.12f);
        }
    }
}
#endif
