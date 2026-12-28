#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.AudioTraversal
{
    // AUDIO20 REMOTE-FOOTSTEPS. The same stride clock the local player uses (R23TraversalState), fed from motion that
    // is replicated or observed instead of read from the local rig: grounded flag, horizontal speed, vertical speed.
    // One instance per remote avatar or bot. No allocation after construction.
    public sealed class R26FootstepGait
    {
        readonly R23TraversalState state=new R23TraversalState();
        Vector3 last;bool have;float observed,previousVertical;
        public const float SprintSpeed=5.4f,MaxObserved=14f,SkateSpeed=16f;
        public float Speed{get;private set;}
        // Wave 7: downward speed (m/s) of the frame before the last Landing, for a louder thud after a dive.
        public float LastLandingSpeed{get;private set;}
        public void Reset(){state.Reset();have=false;observed=0;Speed=0;previousVertical=0;}
        // reported: the replicated velocity (zero if the source reports none); position: feet; call once per frame.
        public R23Footfall Tick(float seconds,Vector3 position,bool grounded,Vector3 reported,bool enabled)
        {
            if(float.IsNaN(seconds)||seconds<=0||!enabled){state.Reset();have=false;Speed=0;previousVertical=0;return R23Footfall.None;}
            seconds=Mathf.Min(seconds,.1f);
            float horizontal=new Vector2(reported.x,reported.z).magnitude;
            if(have){float dx=position.x-last.x,dz=position.z-last.z;float v=Mathf.Sqrt(dx*dx+dz*dz)/seconds;if(v>MaxObserved)v=0;observed+=(v-observed)*Mathf.Min(1,seconds*12);}
            last=position;have=true;
            // Reported velocity is the authority when present; otherwise fall back to what was actually seen moving.
            float speed=horizontal>.05f?horizontal:observed;Speed=speed;
            var frame=state.Tick(new R23TraversalSample{Enabled=true,Grounded=grounded,HorizontalSpeed=speed,VerticalSpeed=reported.y,Sprinting=speed>SprintSpeed,Crouched=false,Gliding=false,Climbing=false,HandAnchored=false},seconds);
            if(frame.Footfall==R23Footfall.Landing)LastLandingSpeed=Mathf.Max(0,-previousVertical);
            previousVertical=float.IsNaN(reported.y)?0:reported.y;
            // Wave 7: skating a sky road or a ground boost at 16+ m/s is a rush of wind, not a run of footsteps.
            if(speed>SkateSpeed&&frame.Footfall!=R23Footfall.Landing)return R23Footfall.None;
            return frame.Footfall;
        }
    }
}
#endif
