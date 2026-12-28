#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Core;
using Ashfall.Modules.Climbing;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using UnityEngine;
namespace Ashfall.Integration.Playable.Climbing
{
    public struct R23ClimbMotion
    {
        public bool OwnsMotion,Climbing,Mantling,Released,Launch;
        public Vector3 Displacement,Velocity;
    }
    public struct R23ClimbAccepted
    {
        public Vector3 Velocity;public bool Grounded;
    }
    // No Update or hardware pump: the shared root supplies its sampled input once.
    // Native casts are read-only proposals. Root retains the ONLY CharacterController.Move.
    public sealed class R23VRClimbing:MonoBehaviour,IClimbCollision,IMovingClimbContacts
    {
        Transform root,head,left,right,map;CharacterController body;R23ClimbState state;
        readonly Vector3[] proxies=new Vector3[2];readonly bool[] hasProxy=new bool[2];
        bool refreshLeft,refreshRight;
        readonly World.R26CyberCar[] heldCars=new World.R26CyberCar[2];
        readonly uint[] generations=new uint[2];
        readonly Vector3[] carContacts=new Vector3[2];
        World.R26CyberCar grabCar;
        SpeedSkyRoadContact.Grip roadSample;
        readonly SpeedSkyRoadContact.Grip[] heldRoads = new SpeedSkyRoadContact.Grip[2];
        Vector3 contactTravel;
        int refreshed;
        bool lostCar;
        internal World.R26CyberCar HeldCar {get{return LeftAnchored&&heldCars[0]!=null?heldCars[0]:RightAnchored?heldCars[1]:null;}}
        public void BindContact(int hand,Float3 position)
        {
            heldCars[hand]=grabCar;
            heldRoads[hand]=roadSample;
            if(grabCar==null)return;
            carContacts[hand]=grabCar.transform.InverseTransformPoint(U(position));
            generations[hand]=grabCar.Generation;
        }
        public bool RefreshContact(int hand,ref Float3 anchor,out Float3 movement)
        {
            movement=new Float3();
            if (heldRoads[hand].Lost) { heldRoads[hand] = default; return false; }
            var car=heldCars[hand];
            if(ReferenceEquals(car,null)){refreshed++;return true;}
            if(car==null||!car.Solid||car.Generation!=generations[hand]){lostCar=true;return false;}
            Vector3 next=car.transform.TransformPoint(carContacts[hand]),delta=next-U(anchor);
            // A wall can stop the swept player while the car keeps going.
            if((next-(hand==0?left:right).position).sqrMagnitude>1f){lostCar=true;return false;}
            contactTravel+=delta;refreshed++;anchor=F(next);movement=F(delta);return true;
        }
        Vector3 sampledHead,sampledLeft,sampledRight;
        public float FlingPower=3;
        public Func<Collider,bool> AdditionalStaticTerrain;
        public R23HeadCollision HeadCollision;
        public bool LeftAnchored {get{return state!=null&&state.LeftAnchored;}}
        public bool RightAnchored {get{return state!=null&&state.RightAnchored;}}
        public bool Mantling {get{return state!=null&&state.Mantling;}}
        public Vector3 LeftAnchor {get{return state==null?Vector3.zero:U(state.LeftAnchor);}}
        public Vector3 RightAnchor {get{return state==null?Vector3.zero:U(state.RightAnchor);}}
        public Vector3 LeftContactProxy {get{return hasProxy[0]?proxies[0]:left==null?Vector3.zero:left.position;}}
        public Vector3 RightContactProxy {get{return hasProxy[1]?proxies[1]:right==null?Vector3.zero:right.position;}}
        public string Status {get;private set;}
        public void Initialize(Transform playerRoot,Transform headPose,Transform leftPose,Transform rightPose,CharacterController controller,Transform staticMapRoot)
        {
            if(root!=null)throw new InvalidOperationException("climbing already initialized");
            if(playerRoot==null||headPose==null||leftPose==null||rightPose==null||controller==null||staticMapRoot==null)throw new ArgumentException("live accepted rig/controller/map required");
            root=playerRoot;head=headPose;left=leftPose;right=rightPose;body=controller;map=staticMapRoot;state=new R23ClimbState(this);ResetMotion();
        }
        public void ResetMotion(){if(state!=null)state.Reset();hasProxy[0]=hasProxy[1]=false;refreshLeft=refreshRight=false;Status="Grip a wall with a free hand to climb";}
        public R23ClimbMotion Evaluate(InputFrame input,float seconds,bool leftTracked,bool rightTracked,bool leftFree,bool rightFree,Vector3 previousVelocity)
        {
            var result=new R23ClimbMotion{Velocity=previousVelocity};
            handGrabFree[0]=leftTracked&&leftFree;handGrabFree[1]=rightTracked&&rightFree;handGrabFrame=Time.frameCount;
            if(state==null||body==null||!body.enabled)return result;
            if(Single.IsNaN(seconds)||Single.IsInfinity(seconds)||seconds<=0||seconds>.1f){ResetMotion();return result;}
            if(!F(root.position).IsFinite||!F(head.position).IsFinite||!F(left.position).IsFinite||!F(right.position).IsFinite){ResetMotion();return result;}
            leftTracked&=Vector3.Distance(left.position,head.position)<=3;rightTracked&=Vector3.Distance(right.position,head.position)<=3;
            bool enabled=input.Tracked&&!input.Paused;
            refreshLeft=enabled&&leftTracked;refreshRight=enabled&&rightTracked;
            if(!refreshLeft)hasProxy[0]=false;if(!refreshRight)hasProxy[1]=false;
            Physics.SyncTransforms();
            input.HeadPosition=F(head.position);input.LeftHandPosition=F(left.position);input.RightHandPosition=F(right.position);
            var options=ClimbOptions.Default;options.Enabled=enabled;options.LeftTracked=leftTracked;options.RightTracked=rightTracked;
            options.LeftReserved=!leftFree;options.RightReserved=!rightFree;
            Vector3 leftProxy=refreshLeft?Proxy(0,left.position):left.position;Vector3 rightProxy=refreshRight?Proxy(1,right.position):right.position;options.LeftContact=F(leftFree?leftProxy:left.position);options.RightContact=F(rightFree?rightProxy:right.position);
            sampledHead=head.position;sampledLeft=left.position;sampledRight=right.position;
            options.FlingPower=FlingPower;options.StandingEyeHeight=Mathf.Clamp(head.position.y-root.position.y,.55f,2.2f);options.FloorNormalY=Mathf.Cos(65*Mathf.Deg2Rad);
            contactTravel=Vector3.zero;refreshed=0;lostCar=false;
            bool lostTracking=(LeftAnchored&&!leftTracked)||(RightAnchored&&!rightTracked);
            var step=state.Evaluate(input,F(root.position),seconds,options);
            if(contactTravel!=Vector3.zero||lostCar)state.ApplyCarrier(ref step,F(contactTravel/(Mathf.Max(1,refreshed)*seconds)),lostCar||lostTracking);
            result.OwnsMotion=step.OwnsMotion;result.Climbing=step.Climbing;result.Mantling=step.Mantling;result.Released=step.Released;result.Launch=step.Launch;result.Displacement=U(step.RootDisplacement);
            if(step.OwnsMotion)result.Velocity=U(step.Velocity);
            Status=!step.Accepted?"Climb: "+step.Reason:step.Climbing?(LeftAnchored&&RightAnchored?"Climbing with both hands":"Climbing | release grip to fling"):step.Launch?"Released fling":"Grip a wall with a free hand to climb";
            return result;
        }
        public R23ClimbAccepted AcceptMotion(Vector3 actualDisplacement,float seconds,bool grounded,bool ceiling)
        {
            bool acceptedGrounded=grounded;var velocity=state==null?new Float3():state.AcceptMotion(F(actualDisplacement),seconds,grounded,ceiling,out acceptedGrounded);
            // Evaluate sampled these world-space contacts before the sole root moved/turned.
            // Re-query at the accepted poses: translating cached contacts would carry a
            // wall contact through geometry, while leaving them stale trails free hands.
            bool movedHead=(head.position-sampledHead).sqrMagnitude>1e-12f;
            if(refreshLeft){if(movedHead||(left.position-sampledLeft).sqrMagnitude>1e-12f)Proxy(0,left.position);}else hasProxy[0]=false;
            if(refreshRight){if(movedHead||(right.position-sampledRight).sqrMagnitude>1e-12f)Proxy(1,right.position);}else hasProxy[1]=false;
            return new R23ClimbAccepted{Velocity=U(velocity),Grounded=acceptedGrounded};
        }
        public bool TryRayAnchor(Vector3 origin,Vector3 direction,float range,out RaycastHit hit)
        {
            Physics.SyncTransforms();
            return Nearest(origin,direction.normalized*range,out hit);
        }
        public bool AnchorAlive(Collider collider){return Geometry(collider);}
        // 1.0.4 hand glow: a free, tracked hand that is anchored, or within the grab overlap of climbable geometry.
        readonly bool[] handGrabFree=new bool[2];int handGrabFrame=-10;readonly Collider[] handGrabHits=new Collider[24];
        public bool HandGrabReady(int hand)
        {
            if(hand<0||hand>1||body==null||!body.enabled||(hand==0?left:right)==null)return false;
            // Evaluate only runs in XR; outside it (or when stale) test the hand itself.
            bool fresh=Time.frameCount-handGrabFrame<=2;
            if(fresh&&!handGrabFree[hand])return false;
            if(hand==0?LeftAnchored:RightAnchored)return true;
            Vector3 point=fresh?(hand==0?LeftContactProxy:RightContactProxy):(hand==0?left:right).position;
            int count=Physics.OverlapSphereNonAlloc(point,ClimbController.VrGrabRadius,handGrabHits,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,QueryTriggerInteraction.Ignore);
            for(int i=0;i<count;i++)if(Geometry(handGrabHits[i]))return true;
            return false;
        }
        const int QueryMask=Bots.R24RagdollRules.GameplayQueryMask;
        bool Geometry(Collider collider)
        {
            if(collider==null)return false;
            // Sky roads live on stand-from-above layer 22 but stay grabbable and mantle-able.
            bool road=collider.gameObject.layer==22&&collider.TryGetComponent<Speed.SkyRoads.SpeedSkyRoadContact>(out _);
            if(collider.gameObject.layer==2/*0.5.3: a pane nobody sees is no hold*/||collider.gameObject.layer==19||collider.gameObject.layer==20||collider.gameObject.layer==22&&!road||!collider.enabled||collider.isTrigger||!collider.gameObject.activeInHierarchy||collider is CharacterController||collider.transform.IsChildOf(root))return false;
            bool additional=AdditionalStaticTerrain!=null&&AdditionalStaticTerrain(collider);
            if(collider.attachedRigidbody!=null&&!additional&&!collider.TryGetComponent<World.R26CyberCar>(out _))return false;
            // Loaded actual map and the existing Activities source-grid BoxCollider panels.
            return road||additional||collider.transform.IsChildOf(map)||(collider.gameObject.layer==8&&collider is BoxCollider);
        }
        bool Nearest(Vector3 from,Vector3 motion,out RaycastHit closest)
        {
            closest=new RaycastHit();float distance=float.PositiveInfinity,length=motion.magnitude;
            if(length<.000001f)return false;
            RaycastHit[] hits;int n=R26PhysicsScratch.Raycast(from,motion/length,length,QueryMask,out hits);
            for(int i=0;i<n;i++){var hit=hits[i];if(Geometry(hit.collider)&&hit.distance<distance){distance=hit.distance;closest=hit;}}
            // hand_wall_r2 explicitly ray-tests back faces. A reversed native ray
            // supplies the opposite face without changing global Physics flags.
            n=R26PhysicsScratch.Raycast(from+motion,-motion/length,length,QueryMask,out hits);
            for(int i=0;i<n;i++){var hit=hits[i];if(Geometry(hit.collider)&&length-hit.distance<distance){distance=length-hit.distance;closest=hit;closest.distance=distance;}}
            return !float.IsPositiveInfinity(distance);
        }
        Vector3 Proxy(int index,Vector3 desired)
        {
            Vector3 eye=head.position,rawDesired=desired;RaycastHit hit;
            bool eyeBlocked=Nearest(eye,desired-eye,out hit);
            if(eyeBlocked)
            {Vector3 normal=hit.normal;if(Vector3.Dot(normal,eye-hit.point)<0)normal=-normal;desired=hit.point+normal*(.065f+.004f);}
            Vector3 start=hasProxy[index]?proxies[index]:eye;
            if(Vector3.Distance(start,eye)>Mathf.Max(1.2f,Vector3.Distance(eye,index==0?left.position:right.position)+.15f)||Vector3.Distance(start,index==0?left.position:right.position)>.75f||Nearest(eye,start-eye,out hit))start=eye;
            Vector3 current=start,remaining=desired-start;
            for(int pass=0;pass<3;pass++)
            {
                float length=remaining.magnitude;if(length<.000001f)break;
                Vector3 dir=remaining/length;float nearest=float.PositiveInfinity;Vector3 hitNormal=Vector3.zero;
                RaycastHit[] hits;int n=R26PhysicsScratch.SphereCast(current,.065f,dir,length,QueryMask,out hits);
                for(int i=0;i<n;i++){var contact=hits[i];if(Geometry(contact.collider)&&contact.distance<nearest){nearest=contact.distance;hitNormal=contact.normal;}}
                if(float.IsPositiveInfinity(nearest)){current+=remaining;break;}
                float step=Mathf.Max(0,nearest-.002f);
                current+=dir*step;
                remaining-=dir*step;
                if(hitNormal.sqrMagnitude<.0001f)break;
                if(Vector3.Dot(remaining,hitNormal)<0)remaining=Vector3.ProjectOnPlane(remaining,hitNormal);
            }
            if(!eyeBlocked&&(current-rawDesired).sqrMagnitude>.03f*.03f)
            {
                Vector3 shoulder=eye-Vector3.up*.20f+head.right*(index==0?-.18f:.18f);
                Vector3 reach=rawDesired-shoulder;float reachLen=reach.magnitude;
                bool shoulderBlocked=reachLen>.0001f&&Nearest(shoulder,reach,out _);
                if(!shoulderBlocked&&reachLen>.0001f)
                {
                    RaycastHit[] hits;int n=R26PhysicsScratch.SphereCast(shoulder,.045f,reach/reachLen,reachLen,QueryMask,out hits);
                    for(int i=0;i<n;i++)if(Geometry(hits[i].collider)){shoulderBlocked=true;break;}
                }
                if(!shoulderBlocked)current=rawDesired;
            }
            proxies[index]=current;hasProxy[index]=true;return current;
        }
        internal const float GrappleReach=ClimbController.VrGrabRadius-.04f;
        internal bool GrappleHandInReach(Vector3 hand,Collider anchor)
        {
            // Match the VR grab overlap with a small margin for the next tracking sample.
            Collider[] cols;int n=R26PhysicsScratch.OverlapSphere(hand,GrappleReach+.01f,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,out cols);
            for(int i=0;i<n;i++)if(cols[i]==anchor)return true;
            return false;
        }
        public bool TryGrab(Float3 point,float radius,out SurfaceHit hit)
        {
            hit=new SurfaceHit();
            grabCar = null;
            roadSample = default;
            Collider[] cols;int n=R26PhysicsScratch.OverlapSphere(U(point),radius,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,out cols);
            for(int i=0;i<n;i++){var collider=cols[i];if(!Geometry(collider)||collider.TryGetComponent<SpeedSkyRoadContact>(out _))continue;
            {
                // OverlapSphere performs the actual native mesh contact test. Source anchors the
                // tracked hand, not ClosestPoint (which cannot query a non-convex MeshCollider).
                collider.TryGetComponent(out grabCar);
                hit=new SurfaceHit{Point=point,Normal=new Float3(0,1,0),AuthoredClimbable=true};return true;
            }}
            var roads = SpeedSkyRoads.Active;
            if (roads != null && roads.TrySampleClimb(U(point), radius, out var roadHit, out var roadCollider) &&
                roadCollider.TryGetComponent<SpeedSkyRoadContact>(out var surface))
            {
                roadSample = surface.CaptureGrip();
                hit = new SurfaceHit { Point = F(roadHit.point), Normal = F(roadHit.normal), AuthoredClimbable = true };
                return true;
            }
            return false;
        }
        // Source release mantle requires its calibrated head-only convex collider. The current
        // playable root owns a full CharacterController capsule; no fake support/teleport route.
        public bool Raycast(Float3 from,Float3 to,QueryKind kind,out SurfaceHit hit)
        {
            hit=new SurfaceHit();if(HeadCollision==null)return false;
            RaycastHit native,road;bool any=HeadCollision.Ray(U(from),U(to),out native);
            // The head-collision ray skips layer 22, so release mantles also look for a sky-road deck.
            if(RoadRay(U(from),U(to),out road)&&(!any||road.distance<native.distance)){native=road;any=true;}
            if(!any)return false;hit=new SurfaceHit{Point=F(native.point),Normal=F(native.normal),AuthoredClimbable=true};return true;
        }
        static bool RoadRay(Vector3 from,Vector3 to,out RaycastHit hit)
        {
            hit=default;Vector3 motion=to-from;float length=motion.magnitude;if(!(length>.000001f))return false;
            return Physics.Raycast(from,motion/length,out hit,length,1<<22,QueryTriggerInteraction.Ignore)&&hit.collider!=null&&hit.collider.TryGetComponent<Speed.SkyRoads.SpeedSkyRoadContact>(out _);
        }
        public bool HeadMotionClear(Float3 headPoint,Float3 motion){return HeadCollision!=null&&HeadCollision.Clear(U(headPoint),U(motion));}
        public MotionResult SweepHead(Float3 headPoint,Float3 motion,float seconds,bool slide)
        {
            if(HeadCollision!=null){bool ceiling;Vector3 safe=HeadCollision.Sweep(U(headPoint),U(motion),slide,out ceiling);return new MotionResult(F(safe),F(safe/Mathf.Max(.001f,seconds)));}
            Vector3 total=Vector3.zero,remaining=U(motion),headOffset=U(headPoint)-head.position;
            Vector3 scale=body.transform.lossyScale;float radius=body.radius*Mathf.Max(Mathf.Abs(scale.x),Mathf.Abs(scale.z));float height=Mathf.Max(radius*2,body.height*Mathf.Abs(scale.y));
            float queryRadius=Mathf.Max(.005f,radius-body.skinWidth),half=Mathf.Max(0,height*.5f-radius);
            Vector3 center=body.transform.TransformPoint(body.center)+headOffset,up=body.transform.up;
            for(int pass=0;pass<(slide?4:1);pass++)
            {
                float length=remaining.magnitude;if(length<.000001f)break;
                RaycastHit closest=new RaycastHit();float nearest=float.PositiveInfinity;
                RaycastHit[] hits;int n=R26PhysicsScratch.CapsuleCast(center+total+up*half,center+total-up*half,queryRadius,remaining/length,length,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,out hits);
                for(int i=0;i<n;i++){var hit=hits[i];if(Geometry(hit.collider)&&hit.distance<nearest){nearest=hit.distance;closest=hit;}}
                if(float.IsPositiveInfinity(nearest)){total+=remaining;break;}
                Vector3 safe=remaining/length*Mathf.Max(0,nearest-.001f);total+=safe;remaining-=safe;
                if(!slide||Vector3.Dot(remaining,closest.normal)>=0)break;
                remaining=Vector3.ProjectOnPlane(remaining,closest.normal);
            }
            return new MotionResult(F(total),F(total/Mathf.Max(.001f,seconds)));
        }
        void OnDisable(){ResetMotion();}
        static Float3 F(Vector3 value){return new Float3(value.x,value.y,value.z);}static Vector3 U(Float3 value){return new Vector3(value.X,value.Y,value.Z);}
    }
}
#endif
