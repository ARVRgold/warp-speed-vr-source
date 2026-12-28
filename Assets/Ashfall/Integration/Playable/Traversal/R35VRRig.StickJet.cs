#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    // 0.5.4: "you have to press the button and move the joystick at the same time" (playtest of Dec 27, 2026): X and the stick share one thumb.
    // A click of the left stick starts the jetpack, from the ground too; it burns until the stick is let go or clicked again, you stand, hold on to a wall, or the tank is empty.
    // With SPRINT on STICK CLICK the click sprints on the ground and flies in the air.
    public sealed partial class R23VRRig
    {
        bool stickJet,stickHeld;float stickAir,stickGround;
        public bool StickJetting{get{return stickJet;}}
        void StepStickJet(ref InputFrame frame,float dt)
        {
            bool click=LeftInput.Tracked&&LeftInput.Click,pressed=click&&!stickHeld;stickHeld=click;
            bool shared=SpeedControlsConfig.StickJets,own=SpeedControlsConfig.JetpackTrigger==SpeedJetpackTrigger.LeftStickClick;var rules=ReadTraversalRules==null?null:ReadTraversalRules();
            bool anchored=Climbing!=null&&(Climbing.LeftAnchored||Climbing.RightAnchored||Climbing.Mantling);
            if(!shared&&!own||!frame.Tracked||frame.Paused||!TraversalInputAllowed||GameplayBlocked||MenuLocomotion||SourceGhostMotion||CarrierActive||Riding||JetLocked||rules!=null&&!rules.Jetpack||anchored){stickJet=false;return;}
            bool pushed=frame.MoveX*frame.MoveX+frame.MoveY*frame.MoveY>.09f;
            if(pressed){if(stickJet)stickJet=false;else if(!grounded||gripSprint){stickJet=true;stickAir=stickGround=0;}}
            else if(stickJet&&!click&&!pushed)stickJet=false;
            if(!stickJet)return;
            if(grounded){stickGround+=dt;if(stickAir>.2f||stickGround>.3f){stickJet=false;return;}}else stickAir+=dt;
            if(jetPack.Fuel<=.01f&&!grounded){stickJet=false;return;}
            if(shared||grounded)frame.Jump=true;
        }
    }
}
#endif
