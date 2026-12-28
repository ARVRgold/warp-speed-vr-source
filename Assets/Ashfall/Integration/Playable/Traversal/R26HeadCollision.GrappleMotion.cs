#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.Climbing
{
    public sealed partial class R23HeadCollision
    {
        // The rig commits a single translation. Each candidate must therefore
        // sweep that straight segment, even when another candidate found a slide.
        public Vector3 GrappleStep(Vector3 feet,Vector3 eye,Vector3 wanted,out Vector3 normal)
        {
            Vector3 contact;
            return GrappleStep(feet,eye,wanted,out normal,out contact);
        }

        public Vector3 GrappleStep(Vector3 feet,Vector3 eye,Vector3 wanted,out Vector3 normal,out Vector3 contact)
        {
            normal=contact=Vector3.zero;
            if(!Ready||!Finite(feet)||!Finite(eye)||!Finite(wanted)||wanted.sqrMagnitude<1e-10f||!HeadClear(eye)||!PullBodyClear(feet,eye))return Vector3.zero;
            Vector3 bottom,top;PullColumn(feet,eye,out bottom,out top);
            float length=wanted.magnitude;Vector3 direction=wanted/length;
            float distance=length;
            bool old=Physics.queriesHitBackfaces;
            try{
                Physics.queriesHitBackfaces=true;
                RaycastHit hit;
                if(NearestBodyHit(bottom,top,direction,length+.009f,PullRadius,out hit,true)&&hit.distance-.009f<distance){
                    distance=Mathf.Max(0,hit.distance-.009f);normal=hit.normal;contact=hit.point;
                }
                Pose(eye);
                if(Nearest(eye,wanted,out hit)&&hit.distance-Margin<distance){
                    distance=Mathf.Max(0,hit.distance-Margin);normal=hit.normal;contact=hit.point;
                }
            }finally{EndQuery();Physics.queriesHitBackfaces=old;}
            Vector3 safe=direction*distance;
            if(HeadClear(eye+safe)&&PullBodyClear(feet+safe,eye+safe))return safe;
            // Grazing meshes sometimes disagree with the capsule cast at TOI.
            // Search only the already swept ray. An invalid endpoint stays invalid.
            float lo=0,hi=distance;
            for(int i=0;i<7;i++){
                float mid=(lo+hi)*.5f;Vector3 end=direction*mid;
                if(HeadClear(eye+end)&&PullBodyClear(feet+end,eye+end))lo=mid;else hi=mid;
            }
            if(normal==Vector3.zero){normal=-direction;contact=eye+safe;}
            return direction*lo;
        }
    }
}
#endif
