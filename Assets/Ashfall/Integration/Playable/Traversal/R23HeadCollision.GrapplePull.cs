#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Integration.Playable.Exclusion;
namespace Ashfall.Integration.Playable.Climbing
{
    public sealed partial class R23HeadCollision
    {
        const float PullRadius=.17f;
        // Round the bottom off above the floor. On supported slopes the foot
        // probe, not the bottom sphere overhanging the uphill side, owns support.
        public bool PullBodyClear(Vector3 feet,Vector3 eye)
        {
            if(!Ready||!Finite(feet)||!Finite(eye))return false;
            Vector3 bottom,top;PullColumn(feet,eye,out bottom,out top);
            EnsureBodyProxy(new R25BodyColumnRules());
            try{
                bodyCapsule.radius=PullRadius;bodyCapsule.height=(top-bottom).magnitude+2*PullRadius;bodyCapsule.direction=1;
                bodyProxy.transform.SetPositionAndRotation((bottom+top)*.5f,Quaternion.identity);
                bodyCapsule.enabled=true;Physics.SyncTransforms();
                int count=Physics.OverlapCapsuleNonAlloc(bottom,top,PullRadius,eyeOverlaps,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,QueryTriggerInteraction.Ignore);
                if(count==eyeOverlaps.Length)return false;
                for(int i=0;i<count;i++){
                    var c=eyeOverlaps[i];if(!Relevant(c)||c==bodyCapsule)continue;
                    Vector3 away;float depth;
                    if(Physics.ComputePenetration(bodyCapsule,bodyProxy.transform.position,Quaternion.identity,c,c.transform.position,c.transform.rotation,out away,out depth)&&depth>.0001f)return false;
                }
                return true;
            }finally{bodyCapsule.enabled=false;}
        }
        void PullColumn(Vector3 feet,Vector3 eye,out Vector3 bottom,out Vector3 top)
        {
            float rise=0;
            RaycastHit floor;
            if(Support(feet,eye,out floor)&&floor.point.y>=feet.y-.05f&&floor.point.y<=feet.y+.18f)
                rise=Mathf.Max(0,(floor.point.y-feet.y)+PullRadius*(1/floor.normal.y-1)+.003f);
            bottom=new Vector3(eye.x,feet.y+PullRadius+rise,eye.z);
            top=new Vector3(eye.x,Mathf.Max(bottom.y,eye.y-PullRadius),eye.z);
        }
    }
}
#endif
