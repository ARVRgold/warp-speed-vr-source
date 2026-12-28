#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Integration.Playable.Climbing;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        int grappleSlideSide;
        float climbFling;
        bool grappleCoasting;
        public bool ShowJetpackFuel
        {
            get{
                var rules=ReadTraversalRules==null?null:ReadTraversalRules();
                return Tracking&&!grounded&&!SourceGhostMotion&&!CarrierActive&&!Riding
                    &&(Climbing==null||!Climbing.LeftAnchored&&!Climbing.RightAnchored&&!Climbing.Mantling)
                    &&(rules==null||rules.Jetpack);
            }
        }
        public float JetpackFuel { get { return jetPack.Fuel; } }

        Vector3 SweptGrappleMotion(Vector3 requested,bool route,bool canMantle,out bool hitCeiling,out Vector3 lift)
        {
            lift=Vector3.zero;
            Vector3 feet=transform.position,eye=Head.transform.position,normal,contact;
            Vector3 wanted=GrappleFloorRequest(feet,eye,requested);
            Vector3 direct=HeadCollision.GrappleStep(feet,eye,wanted,out normal,out contact);
            hitCeiling=requested.y>0&&normal.y<-.1f;
            if(normal==Vector3.zero){grappleSlideSide=0;return direct;}

            Vector3 mantle;
            if(canMantle&&TryGrappleMantle(feet,eye,wanted,direct,normal,contact,out lift,out mantle)){
                grappleSlideSide=0;
                return mantle;
            }

            float budget=requested.magnitude;
            Vector3 tangent=Vector3.ProjectOnPlane(wanted,normal),nextNormal;
            bool walkable=normal.y>=ClimbingFloorNormal;
            if(route&&walkable&&tangent.sqrMagnitude>1e-8f)tangent=tangent.normalized*budget;
            Vector3 slide=HeadCollision.GrappleStep(feet,eye,GrappleFloorRequest(feet,eye,tangent),out nextNormal);
            if(!route||walkable||slide.sqrMagnitude>=budget*budget*.16f)return slide.sqrMagnitude>direct.sqrMagnitude*.25f?slide:direct;
            if(direct.sqrMagnitude>=budget*budget*.25f)return direct;

            // Head-on walls have no useful projection. Pick a clear side and
            // keep it until the anchor is directly reachable to avoid oscillation.
            Vector3 side=Vector3.Cross(Vector3.up,normal).normalized;
            if(side.sqrMagnitude<.5f)return direct;
            if(grappleSlideSide==0)grappleSlideSide=Vector3.Dot(tangent,side)<0?-1:1;
            Vector3 around=HeadCollision.GrappleStep(feet,eye,GrappleFloorRequest(feet,eye,side*(budget*grappleSlideSide*.8f)),out nextNormal);
            if(around.sqrMagnitude<budget*budget*.04f){
                Vector3 opposite=HeadCollision.GrappleStep(feet,eye,GrappleFloorRequest(feet,eye,-side*(budget*grappleSlideSide*.8f)),out nextNormal);
                if(opposite.sqrMagnitude>around.sqrMagnitude){around=opposite;grappleSlideSide=-grappleSlideSide;}
            }
            return around.sqrMagnitude>Mathf.Max(slide.sqrMagnitude,direct.sqrMagnitude)?around:slide.sqrMagnitude>direct.sqrMagnitude?slide:direct;
        }

        bool TryGrappleMantle(Vector3 feet,Vector3 eye,Vector3 wanted,Vector3 direct,Vector3 normal,Vector3 contact,out Vector3 lift,out Vector3 forward)
        {
            lift=forward=Vector3.zero;
            if(normal.y<-.1f||normal.y>=ClimbingFloorNormal||!bodyColumn.Walking(F(wanted)))return false;
            Vector3 intoWall=-Vector3.ProjectOnPlane(normal,Vector3.up).normalized;
            if(Vector3.Dot(wanted,intoWall)<=.0005f)return false;

            // Find the walkable top just inside the face that stopped the hull.
            Vector3 probe=contact+intoWall*.02f;
            probe.y=eye.y;
            RaycastHit floor;
            if(!HeadCollision.Support(feet,probe,out floor))return false;
            float rise=floor.point.y-feet.y;
            if(rise<=.005f||bodyColumn.RefuseWalkStep(true,rise,eye.y-feet.y))return false;

            // Use the walking step height, but verify both hulls on each leg.
            // Lift is a support correction and must never add launch velocity.
            Vector3 up=Vector3.up*(rise+.004f),blocked;
            Vector3 clear=HeadCollision.GrappleStep(feet,eye,up,out blocked);
            if((clear-up).sqrMagnitude>1e-8f)return false;
            Vector3 across=new Vector3(wanted.x,Mathf.Max(0,wanted.y-rise),wanted.z);
            Vector3 safe=HeadCollision.GrappleStep(feet+up,eye+up,across,out blocked);
            if(Vector3.Dot(safe-direct,intoWall)<=.0005f)return false;
            lift=up;
            forward=safe;
            return true;
        }

        const float ClimbingFloorNormal=R23HeadCollision.FloorNormal;
        Vector3 GrappleFloorRequest(Vector3 feet,Vector3 eye,Vector3 request)
        {
            // Follow a nearby descending ramp while skimming it. The actual
            // lowered proposal is always what both hulls sweep.
            request=HeadCollision.LandingMotion(feet,eye,request);
            if(request.y<=0&&FeetOnFloor(feet)){
                Vector3 flat=new Vector3(request.x,0,request.z);
                RaycastHit floor;
                if(flat.sqrMagnitude>1e-8f&&HeadCollision.Support(feet+flat,feet+flat+Vector3.up*.08f,out floor)){
                    float gap=floor.point.y-feet.y;
                    if(gap<-.003f&&gap>=-Mathf.Min(.20f,flat.magnitude))request.y=Mathf.Min(request.y,gap);
                }
            }
            bool held;
            return KeepFeetOnFloor(feet,request,out held);
        }

        // The motor already contains the last committed reel step. Use that velocity
        // once, and let each subsequent collision feed the next frame.
        bool ApplyGrappleCoast(Vector3 previous,bool otherOwner,bool glide,float dt,ref Vector3 velocity,ref Vector3 displacement)
        {
            if(otherOwner)grappleCoasting=false;
            if(!grappleCoasting)return false;
            if(grounded&&!glide&&!Jetting){
                Vector3 target=new Vector3(velocity.x,0,velocity.z);
                Vector3 flat=Vector3.MoveTowards(new Vector3(previous.x,0,previous.z),target,24f*dt);
                velocity=new Vector3(flat.x,velocity.y,flat.z);
                if(flat==target)grappleCoasting=false;
            }else if(glide||Jetting){
                Vector3 target=velocity;
                velocity=Vector3.MoveTowards(previous,target,20f*dt);
                if(velocity==target)grappleCoasting=false;
            }
            displacement=velocity*dt;
            return true;
        }

        bool TrackClimbFling(InputFrame frame,R23ClimbMotion climb,bool otherOwner,float dt)
        {
            if(!frame.Tracked||frame.Paused||SourceGhostMotion||otherOwner||climb.Climbing||climb.Mantling){climbFling=0;return false;}
            if(climb.Released&&climb.Launch&&climb.Velocity.y>0)climbFling=.45f;
            else climbFling=Mathf.Max(0,climbFling-dt);
            return climbFling>0;
        }
    }
}
#endif
