#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Climbing;
using UnityEngine;

namespace Ashfall.Integration.Playable.Vehicles
{
    public sealed partial class R25ArmourPresentation
    {
        float nextSupportSample;
        Vector3 trackUp=Vector3.up;
        bool followingRemote;
        public Vector3 TrackPose(Vector3 at,float yaw,R23HeadCollision collision,bool remote)
        {
            float dt=Time.unscaledDeltaTime;
            if(remote&&followingRemote&&dt<.2f&&(at-transform.position).sqrMagnitude<4)
                at=Vector3.Lerp(transform.position,at,1-Mathf.Exp(-22*dt));
            followingRemote=remote;
            if(Time.unscaledTime>=nextSupportSample){
                nextSupportSample=Time.unscaledTime+.08f;
                float height;Vector3 up;
                trackUp=collision.TankSupport(at,yaw,out height,out up)?up:Vector3.up;
            }
            var upLocal=Quaternion.Euler(0,-yaw,0)*trackUp;
            hull.localRotation=Quaternion.Slerp(hull.localRotation,Quaternion.FromToRotation(Vector3.up,upLocal),1-Mathf.Exp(-14*dt));
            return at;
        }
    }
}
#endif
