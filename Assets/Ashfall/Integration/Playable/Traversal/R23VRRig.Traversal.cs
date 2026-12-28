#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Integration.Playable.Activities;
using Ashfall.Integration.Playable.Climbing;
using Ashfall.Integration.Playable.Traversal;
using UnityEngine;
using UnityEngine.XR;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        readonly R25JetPack jetPack=new R25JetPack();
        readonly R25WebRope[] webRopes={new R25WebRope(),new R25WebRope()};
        readonly Collider[] webColliders=new Collider[2];
        readonly Vector3[] webNormals=new Vector3[2];
        readonly R25GrappleInput[] grappleInput={new R25GrappleInput(),new R25GrappleInput()};
        public HandsWeapons.R23HandsWeapons GrappleHands;
        int grappleShotHand=-1;
        public int TakeGrappleShot(){int hand=grappleShotHand;grappleShotHand=-1;return hand;}
        public void StopGrappleShot(int hand){if(hand>=0&&hand<2){DetachGrappleRope(hand);webPlayerTether[hand]=true;}}
        internal void ClearInactiveGrappleAim(int activeHand){for(int i=0;i<2;i++)if(i!=activeHand)webPlayerTether[i]=false;}
        public delegate bool GrapplePlayerAim(Vector3 from,Vector3 direction,float limit,out Vector3 target);
        public GrapplePlayerAim ReadGrapplePlayerAim;
        readonly bool[] webPlayerAim=new bool[2],webPlayerTether=new bool[2];
        void DetachGrappleRope(int hand)
        {
            webRopes[hand].Detach();webColliders[hand]=null;webNormals[hand]=Vector3.zero;
            webHaveHand[hand]=webAim[hand]=webCandidateValid[hand]=webPlayerAim[hand]=false;
        }
        readonly Vector3[] webPreviousHand=new Vector3[2];
        readonly bool[] webHaveHand=new bool[2];
        readonly bool[] webAim=new bool[2];
        readonly Vector3[] webCandidate=new Vector3[2];
        readonly bool[] webCandidateValid=new bool[2];
        bool traversalOwned,traversalRearm;
        R25TraversalPresentation traversalView;
        public System.Func<Match.R24PlayableMatchRules> ReadTraversalRules;
        public bool TraversalInputAllowed=true;
        public bool Jetting {get{return jetPack.Power>0;}}
        // Afterburner power handed to the airplane solver this frame (jetpack held while gliding).
        public float JetAfterburnerPower {get{return jetAfterburnerPower;}}
        float jetAfterburnerPower;
        public R25WebState WebState {get{return new R25WebState(webRopes[0].Attached,webRopes[0].Attached?webRopes[0].Anchor:new Float3(),webRopes[1].Attached,webRopes[1].Attached?webRopes[1].Anchor:new Float3());}}
        public void CancelTraversal()
        {
            grappleShotHand=-1;jetPack.Cancel();jetAfterburnerPower=0;traversalOwned=false;traversalRearm=true;
            grappleCoasting=false;grappleSlideSide=0;climbFling=0;
            for(int i=0;i<2;i++){DetachGrappleRope(i);webPlayerTether[i]=false;grappleInput[i].Cancel();}
            if(traversalView!=null)traversalView.Hide();
        }
        bool EvaluateTraversal(InputFrame frame,float dt,bool climb,bool anchored,Vector3 previous,float heading,out Vector3 displacement,out Vector3 velocity)
        {
            traversalSeconds=dt;displacement=Vector3.zero;velocity=previous;traversalOwned=false;jetAfterburnerPower=0;
            bool blocked=!TraversalInputAllowed||!frame.Tracked||frame.Paused||GameplayBlocked||MenuLocomotion||SourceGhostMotion||CarrierActive;
            var rules=ReadTraversalRules==null?null:ReadTraversalRules();
            if(blocked){CancelTraversal();return false;}
            if(traversalRearm){if(frame.Jump||!RaceWings&&(LeftInput.Trigger>.2f||RightInput.Trigger>.2f))return false;traversalRearm=false;}
            if(traversalView==null){traversalView=gameObject.AddComponent<R25TraversalPresentation>();traversalView.Initialize();}
            for(int i=0;i<2;i++){
                Vector3 aim=Vector3.zero;Quaternion rotation=Quaternion.identity;
                float trigger=i==0?LeftInput.Trigger:RightInput.Trigger;
                bool equipped=GrappleHands!=null&&GrappleHands.TryReadGrappleMuzzle(i,out aim,out rotation);
                bool free=equipped&&!climb&&(i==0?!LeftObjectiveGripReserved&&input.LeftReady&&LeftInput.Tracked:!RightObjectiveGripReserved&&input.RightReady&&RightInput.Tracked);
                bool held=grappleInput[i].Held;bool fire=grappleInput[i].Step(free&&(rules==null||rules.GrappleGun),trigger);
                if(held&&!grappleInput[i].Held){
                    if(grappleInput[i].Aiming&&webRopes[i].Attached&&webHaveHand[i]&&previous.sqrMagnitude>.04f)grappleCoasting=true;
                    grappleShotHand=3;webPlayerTether[i]=false;grappleSlideSide=0;
                }
                if(fire)grappleShotHand=i+4;
                Vector3 wrist=aim;
                webAim[i]=grappleInput[i].Aiming;
                RaycastHit hit=new RaycastHit();Vector3 direction=rotation*Vector3.forward;
                bool terrain=webAim[i]&&Climbing!=null&&Climbing.TryRayAnchor(aim,direction,45,out hit);
                Vector3 playerPoint=Vector3.zero;
                bool player=webAim[i]&&ReadGrapplePlayerAim!=null&&ReadGrapplePlayerAim(aim,direction,terrain?hit.distance:45,out playerPoint);
                webPlayerAim[i]=player;
                webCandidate[i]=player?playerPoint:hit.point;
                bool valid=player||terrain&&hit.distance>=2.5f;
                if(fire){
                    grappleSlideSide=0;
                    if(player)ActorGrappleCue(i,"shoot",wrist);
                    else if(valid&&webRopes[i].Fire(F(wrist),F(hit.point))){
                        webColliders[i]=hit.collider;webNormals[i]=Vector3.Dot(hit.normal,wrist-hit.point)<0?-hit.normal:hit.normal;
                        ActorGrappleCue(i,"shoot",wrist);
                    }
                }
                bool was=webRopes[i].Attached;float flight=webRopes[i].FlightRemaining;
                webRopes[i].Tick(dt,grappleInput[i].Held,Climbing!=null&&Climbing.AnchorAlive(webColliders[i]),false);
                if(was&&!webRopes[i].Attached){DetachGrappleRope(i);ActorGrappleCue(i,"release",wrist);}
                if(webRopes[i].Attached&&flight>0&&webRopes[i].FlightRemaining<=0){ActorGrappleCue(i,"attach",wrist);TraversalHaptic(i,.25f);}
                if(webRopes[i].Attached&&webRopes[i].FlightRemaining<=0){
                    Vector3 toward=(Head.transform.position-wrist).normalized;
                    Vector3 local=transform.InverseTransformPoint(wrist);
                    float tug=webHaveHand[i]?Vector3.Dot(transform.TransformVector(local-webPreviousHand[i])/dt,toward):0;
                    displacement=ReelToHandReach(i,U(webRopes[i].Reel(F(Head.transform.position),trigger,tug,dt)));
                    velocity=displacement/dt;
                    if(webRopes[i].Zipped)ActorGrappleCue(i,"zip-loop",wrist);
                    webPreviousHand[i]=local;webHaveHand[i]=true;traversalOwned=true;
                    TraversalHaptic(i,Mathf.Clamp01(trigger)*.09f);
                }else webHaveHand[i]=false;
                webCandidateValid[i]=valid;
            }
            var travel=R23TravelHeading.Resolve(heading,0,frame.MoveX,frame.MoveY);
            // Glide intent (T-pose or button-fly) hands jet thrust to the airplane solver instead of overwriting velocity.
            bool glide=(FlightArmsSpread||ButtonGlideActive)&&(Activities==null||!Activities.PadLaunchActive);
            Vector3 dir=glide?U(travel.Forward):U(travel.Direction);
            bool jetHeld;
            switch (Ashfall.Integration.Playable.Speed.SpeedControlsConfig.JetpackTrigger)
            {
                case Ashfall.Integration.Playable.Speed.SpeedJetpackTrigger.HoldOffHandGrip:
                    jetHeld = LeftInput.Tracked && LeftInput.Grip > 0.55f; break;
                case Ashfall.Integration.Playable.Speed.SpeedJetpackTrigger.HoldSecondary:
                    jetHeld = (LeftInput.Tracked && LeftInput.Secondary) || (RightInput.Tracked && RightInput.Secondary); break;
                case Ashfall.Integration.Playable.Speed.SpeedJetpackTrigger.LeftStickClick:
                    jetHeld = stickJet; break;
                case Ashfall.Integration.Playable.Speed.SpeedJetpackTrigger.RightStickClick:
                    jetHeld = RightInput.Tracked && RightInput.Click; break;
                default:
                    jetHeld = frame.Jump; break;
            }
            Vector3 j=U(jetPack.Step(dt,!JetLocked&&(rules==null||rules.Jetpack)&&!climb&&!traversalOwned,grounded,anchored,jetHeld,glide,F(previous),F(dir),(rules==null?Mathf.Max(2.5f,tuning.WalkMultiplier):tuning.WalkMultiplier)*Ashfall.Modules.Player.PlayerTuning.WalkSpeed*(12f/6.5f)));
            if(Jetting&&jetPack.GlideAfterburner){jetAfterburnerPower=jetPack.Power;TraversalHaptic(PrimaryHand==0?1:0,.055f);}
            else if(Jetting){velocity=j;displacement=j*dt;traversalOwned=true;TraversalHaptic(PrimaryHand==0?1:0,.045f);}
            return traversalOwned;
        }
        Vector3 ReelToHandReach(int gunHand,Vector3 displacement)
        {
            bool left=gunHand==1;
            if(left?LeftHandOccupied||LeftObjectiveGripReserved||!input.LeftReady||!LeftInput.Tracked:RightHandOccupied||RightObjectiveGripReserved||!input.RightReady||!RightInput.Tracked)return displacement;
            Vector3 hand=left?Left.position:Right.position;
            if((hand-Head.transform.position).sqrMagnitude>1.5f*1.5f)return displacement;
            float fraction=R25WebRope.ReachFraction(F(hand),webRopes[gunHand].Anchor,F(webNormals[gunHand]),F(displacement),R23VRClimbing.GrappleReach);
            Vector3 shortened=displacement*fraction;
            // A ray hit's plane extends past its edges. Stop only for real contact with the hooked collider.
            return fraction<1&&Climbing.GrappleHandInReach(hand+shortened,webColliders[gunHand])?shortened:displacement;
        }
        void PresentTraversal()
        {
            if(traversalView==null||traversalRearm)return;
            for(int i=0;i<2;i++){Vector3 origin=Vector3.zero;Quaternion rotation=Quaternion.identity;bool shown=GrappleHands!=null&&GrappleHands.TryReadGrappleMuzzle(i,out origin,out rotation);if(!shown)origin=i==0?Left.position:Right.position;traversalView.Web(i,origin,U(webRopes[i].Anchor),webRopes[i].Attached,webRopes[i].FlightRemaining,Vector3.Distance(origin,U(webRopes[i].Anchor)),webCandidateValid[i]&&!webRopes[i].Attached&&!webPlayerTether[i],webCandidate[i],i==0?LeftInput.Trigger:RightInput.Trigger,webPlayerAim[i]);}
            traversalView.Jet(Head.transform.position,Head.transform.rotation,Jetting,jetPack.Power,jetPack.Fuel,PrimaryHand==0?Right:Left);
        }
        Vector3 SweptTraversalMotion(Vector3 requested,out bool hitCeiling,out Vector3 lift)
        {
            // Jet cruise keeps flight momentum: the sweep cap only guards against runaway values.
            requested=Vector3.ClampMagnitude(requested,(Jetting?JetSweepCap:R25WebRope.MaxReelSpeed)*traversalSeconds);
            bool route=!Jetting;
            if(route)foreach(var rope in webRopes)if(rope.Attached&&(U(rope.Anchor)-Head.transform.position).sqrMagnitude<1.21f){route=false;break;}
            return SweptGrappleMotion(requested,route,!Jetting,out hitCeiling,out lift);
        }
        float traversalSeconds;
        const float JetSweepCap=110f;
        static Float3 TraversalAccepted(Vector3 physical,float dt,float cap)
        {return R25WebRope.Accept(F(physical),dt,Mathf.Min(R25WebRope.MaxReelSpeed,cap));}
        static void TraversalHaptic(int hand,float strength){var device=InputDevices.GetDeviceAtXRNode(hand==0?XRNode.LeftHand:XRNode.RightHand);if(device.isValid)device.SendHapticImpulse(0,strength,.04f);}
    }
}
#endif
