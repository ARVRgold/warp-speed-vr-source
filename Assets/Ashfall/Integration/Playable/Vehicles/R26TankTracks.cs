#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Climbing
{
    public sealed partial class R23HeadCollision
    {
        // Three road-wheel stations per track. Heights are relative to the root
        // so the plane fit retains precision far from the map origin.
        const float TrackX=1.14f, TrackZ=1.85f, TrackCos=.78747f; // 38 degrees plus .05 degree contact-fit tolerance
        readonly Vector3[] trackContacts=new Vector3[7];
        Vector3 trackRoot,trackNormal;
        float trackYaw,trackHeight;
        int trackFrame=-1,trackCount;
        bool trackSupported;
        BoxCollider tankQueryHull;
        readonly Collider[] tankInitialOverlaps=new Collider[24];
        readonly RaycastHit[] tankEscapeHits=new RaycastHit[24];
        Vector3 tankExit,tankExitFrom;
        bool tankHasExit;
        Vector3 failedExitCenter;
        Quaternion failedExitRotation;
        float retryExitAt;

        public bool TankSupport(Vector3 root,float yaw,out float height,out Vector3 normal)
        {
            if(trackFrame!=Time.frameCount||!trackRoot.Equals(root)||trackYaw!=yaw){
                trackFrame=Time.frameCount;trackRoot=root;trackYaw=yaw;
                trackSupported=FitTracks(root,yaw,trackContacts,out trackHeight,out trackNormal);
            }
            height=trackHeight;normal=trackNormal;return trackSupported;
        }

        bool FitTracks(Vector3 root,float yaw,Vector3[] contacts,out float height,out Vector3 normal)
        {
            var axes=Quaternion.Euler(0,yaw,0);
            height=3;normal=Vector3.up;
            RaycastHit center;
            bool centerHit=Physics.Raycast(root+Vector3.up*.4f,Vector3.down,out center,3.5f,TankMask,QueryTriggerInteraction.Ignore);
            int count=0;
            centerHit=centerHit&&center.normal.y>=.55f;
            if(centerHit)contacts[count++]=new Vector3(0,center.point.y-root.y,0);
            for(int side=-1;side<=1;side+=2)
                for(int wheel=-1;wheel<=1;wheel++){
                    float x=side*TrackX,z=wheel*TrackZ;
                    var p=root+axes*new Vector3(x,0,z);
                    RaycastHit hit;
                    if(!Physics.Raycast(p+Vector3.up*1.55f,Vector3.down,out hit,4.35f,TankMask,QueryTriggerInteraction.Ignore)||hit.normal.y<.55f)continue;
                    // A wheel hanging off a platform cannot pull the hull down
                    // towards a second deck below its suspension travel.
                    if(centerHit&&center.normal.y>=TrackCos){
                        var offset=p-root;
                        float planeY=center.point.y-(center.normal.x*offset.x+center.normal.z*offset.z)/center.normal.y;
                        if(hit.point.y<planeY-.45f)continue;
                    }
                    // A roof or ledge within the ray's height range is not a ramp.
                    // Trace the approach to an elevated wheel station above step height.
                    if(hit.point.y>(centerHit?center.point.y:root.y)+.38f){
                        var start=centerHit?center.point:root-Vector3.up*.55f;
                        RaycastHit face;
                        if(Physics.Linecast(start+Vector3.up*.38f,hit.point+Vector3.up*.05f,out face,TankMask,QueryTriggerInteraction.Ignore)&&face.normal.y<TrackCos)continue;
                    }
                    contacts[count++]=new Vector3(x,hit.point.y-root.y,z);
                }
            trackCount=count;
            if(centerHit){height=root.y-center.point.y;normal=center.normal;}
            if(count<3)return centerHit&&height<1.6f;
            Vector3 mean=Vector3.zero;
            for(int i=0;i<count;i++)mean+=contacts[i];
            mean/=count;
            float xx=0,zz=0,xz=0,xy=0,zy=0;
            for(int i=0;i<count;i++){
                var p=contacts[i]-mean;
                xx+=p.x*p.x;zz+=p.z*p.z;xz+=p.x*p.z;xy+=p.x*p.y;zy+=p.z*p.y;
            }
            float det=xx*zz-xz*xz;if(det<.01f)return centerHit&&height<1.6f;
            float sx=(xy*zz-zy*xz)/det,sz=(zy*xx-xy*xz)/det;
            normal=axes*new Vector3(-sx,1,-sz).normalized;
            // Translate the plane up to the highest wheel contact. This bridges
            // a concave seam and supports the belly at a convex crest.
            float intercept=float.NegativeInfinity;
            for(int i=0;i<count;i++){
                var p=contacts[i];
                intercept=Mathf.Max(intercept,p.y-sx*p.x-sz*p.z);
            }
            height=-intercept;
            return height<1.6f;
        }

        public Vector3 TankMotion(Vector3 root,float yaw,Vector3 desired)
        {
            float height;Vector3 normal;
            bool ground=TankSupport(root,yaw,out height,out normal);
            var q=Quaternion.Euler(0,yaw,0);
            if(ground)q=Quaternion.FromToRotation(Vector3.up,normal)*q;
            var center=root+q*(Vector3.up*.3f);
            TankRecovered=!TankClearAt(center,q);
            if(TankRecovered)return RecoverTank(root,center,q);
            tankHasExit=false;
            var across=new Vector3(desired.x,0,desired.z);
            if(!ground)return TankAirMotion(center,q,desired);
            if(across.sqrMagnitude<1e-10f)return TankSweep(center,q,desired);
            var direction=across.normalized;
            var local=Quaternion.Euler(0,-yaw,0)*direction;
            bool leadingSupport=false;
            for(int i=0;i<trackCount;i++){
                var station=trackContacts[i];
                if(station.x*local.x+station.z*local.z>.4f){leadingSupport=true;break;}
            }
            // Bridge a gap while the leading track still has purchase. At a
            // genuine drop, stop before the center of mass leaves the last deck.
            if(!leadingSupport&&!Physics.Raycast(root+across+direction*.15f+Vector3.up*.3f,Vector3.down,2.8f,TankMask,QueryTriggerInteraction.Ignore))
                return TankSweep(center,q,new Vector3(0,Mathf.Min(0,desired.y),0));
            float rise=-(normal.x*across.x+normal.z*across.z)/normal.y;
            if(normal.y<TrackCos&&rise>0)return TankSweep(center,q,new Vector3(0,Mathf.Min(0,desired.y),0));
            // Keep the swept hull tangent to the fitted support. Let the motor
            // spring settle height; lift only if the belly would hit terrain.
            desired.y=Mathf.Max(desired.y,rise-Mathf.Max(0,height-.50f));
            var direct=TankSweep(center,q,desired);
            if((direct-desired).sqrMagnitude<1e-8f)return direct;
            RaycastHit face;
            bool contact=Physics.BoxCast(center,TankHalf,desired.normalized,out face,q,desired.magnitude+TankSkin,TankMask,QueryTriggerInteraction.Ignore);
            bool steep=contact&&face.normal.y<TrackCos;
            if(!steep||face.normal.y<=.05f){
                var step=TankLiftedMotion(center,q,across,direct,TankStep+Mathf.Min(.12f,across.magnitude*.5f));
                if(Vector3.Dot(step-direct,across)>1e-9f)return step;
            }
            if(!steep)return direct;
            // Let the outer track run along an oblique wall or rock instead of
            // cancelling both tracks. Remove only the inward horizontal component.
            var side=new Vector3(face.normal.x,0,face.normal.z).normalized;
            var remaining=desired-direct;
            float into=Vector3.Dot(remaining,side);
            // The spring can press the back corner into a steep face while
            // the requested drive already points out of it. Keep that drive.
            var slide=remaining-side*Mathf.Min(0,into);
            slide.y=-(normal.x*slide.x+normal.z*slide.z)/normal.y;
            if(Vector3.Dot(slide,across)<=1e-9f)return direct;
            return direct+TankSweep(center+direct,q,slide);
        }

        static Vector3 TankAirMotion(Vector3 center,Quaternion q,Vector3 desired)
        {
            // A single track can still be in contact when the support plane ends
            // at a ledge. Sweep the remainder along the contact so a downward
            // gravity component cannot pin horizontal motion to the edge.
            var direct=TankSweep(center,q,desired);
            var remaining=desired-direct;
            RaycastHit hit;
            if(remaining.sqrMagnitude<1e-9f||!Physics.BoxCast(center,TankHalf,desired.normalized,out hit,q,desired.magnitude+TankSkin,TankMask,QueryTriggerInteraction.Ignore))return direct;
            var slide=Vector3.ProjectOnPlane(remaining,hit.normal);
            if(hit.normal.y<TrackCos)slide.y=Mathf.Min(0,slide.y);
            return direct+TankSweep(center+direct,q,slide);
        }

        public bool TankRecovered {get;private set;}

        Vector3 RecoverTank(Vector3 root,Vector3 center,Quaternion q)
        {
            // When a deep spawn requires more than a suspension stroke, follow
            // the clear exit in small increments while the rider's head sweep runs.
            if(tankHasExit&&(root-tankExitFrom).sqrMagnitude<.0004f&&TankClearAt(center+tankExit-root,q))
                return TankExitStep(root,tankExit);
            tankHasExit=false;
            if(Time.unscaledTime<retryExitAt&&center.Equals(failedExitCenter)&&q.Equals(failedExitRotation))return Vector3.zero;
            if(tankQueryHull==null){
                tankQueryHull=proxy.gameObject.AddComponent<BoxCollider>();
                tankQueryHull.enabled=false;tankQueryHull.size=2*TankHalf;
            }
            // PhysX needs a live native shape to compute separation. The query
            // proxy is on Ignore Raycast; release it before the head sweep runs.
            tankQueryHull.enabled=true;
            try{
                var correction=SeparateTank(center,q);
                if(correction.sqrMagnitude<1e-8f)correction=FindTankExit(center,q);
                if(correction.sqrMagnitude<1e-8f){
                    failedExitCenter=center;failedExitRotation=q;retryExitAt=Time.unscaledTime+.2f;
                }
                return TankExitStep(root,root+correction);
            }
            finally{tankQueryHull.enabled=false;}
        }

        Vector3 TankExitStep(Vector3 root,Vector3 exit)
        {
            var delta=exit-root;
            var step=Vector3.ClampMagnitude(delta,.14f);
            tankHasExit=(delta-step).sqrMagnitude>.000001f;
            tankExit=exit;tankExitFrom=root+step;
            return step;
        }

        Vector3 FindTankExit(Vector3 center,Quaternion q)
        {
            // ComputePenetration can miss back-facing triangles inside a closed
            // concave mesh. Only in that case search outwards for a free hull.
            int count=Physics.OverlapBoxNonAlloc(center,TankHalf,tankInitialOverlaps,q,TankMask,QueryTriggerInteraction.Ignore);
            if(count==0||count==tankInitialOverlaps.Length)return Vector3.zero;
            for(int ring=1;ring<=8;ring++){
                float radius=ring*.5f;
                for(int spoke=0;spoke<8;spoke++){
                    var dir=Quaternion.Euler(0,spoke*45,0)*Vector3.forward;
                    var end=center+dir*radius;
                    if(!TankClearAt(end,q)||Physics.Linecast(center,end,TankMask,QueryTriggerInteraction.Ignore))continue;
                    int hits=Physics.BoxCastNonAlloc(end,TankHalf,-dir,tankEscapeHits,q,radius,TankMask,QueryTriggerInteraction.Ignore);
                    if(hits==tankEscapeHits.Length)continue;
                    bool clear=true;
                    for(int i=0;i<hits&&clear;i++){
                        bool original=false;
                        for(int j=0;j<count;j++)original|=tankInitialOverlaps[j]==tankEscapeHits[i].collider;
                        clear=original;
                    }
                    if(clear)return end-center;
                }
            }
            return Vector3.zero;
        }

        Vector3 SeparateTank(Vector3 center,Quaternion q)
        {
            var correction=Vector3.zero;
            for(int pass=0;pass<8;pass++){
                var at=center+correction;
                int count=Physics.OverlapBoxNonAlloc(at,TankHalf,overlaps,q,TankMask,QueryTriggerInteraction.Ignore);
                if(count==0)return correction;
                if(count==overlaps.Length)break;
                // Resolve the deepest constraint first, then re-query at the
                // corrected pose. Simultaneous opposing triangles need separate passes.
                Vector3 axis=Vector3.zero;float deepest=0;
                for(int i=0;i<count;i++){
                    var c=overlaps[i];Vector3 away;float depth;
                    if(Physics.ComputePenetration(tankQueryHull,at,q,c,c.transform.position,c.transform.rotation,out away,out depth)&&depth>deepest){
                        axis=away;deepest=depth;
                    }
                }
                if(deepest<=0)break;
                correction+=axis*(deepest+TankSkin);
                if(correction.sqrMagnitude>2.25f)break;
            }
            // One-sided mesh contact may not produce a usable separation axis.
            // Check the roof sweep and a clear endpoint before lifting.
            return TankUnembed(center,q,1.25f);
        }
    }
}
#endif
