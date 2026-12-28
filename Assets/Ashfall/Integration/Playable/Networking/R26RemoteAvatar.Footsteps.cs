#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.AudioTraversal;using Ashfall.Modules.HealthStates;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    // AUDIO20 REMOTE-FOOTSTEPS: footsteps for a replicated player, driven only by replicated motion
    // (Supported flag, Velocity, Riding/Gliding/Jetting, Tracked) and the avatar's own visibility and life.
    public sealed partial class R24LanRemoteAvatar
    {
        R26FootstepGait gait;R23TraversalAudio stepAudio;float stepCalm;
        public int FootfallsPlayed{get;private set;}
        /// <summary>0.5.4: a friend beside you at home or in THE PIT walks 7 dB quieter; in a match a step tells where somebody is and stays as loud as it was.</summary>
        internal void BindFootsteps(R23TraversalAudio audio,bool calm=false){stepAudio=audio;stepCalm=calm?7:0;}
        void TickFootsteps(float seconds)
        {
            if(stepAudio==null)stepAudio=R23TraversalAudio.Local; // Wave 7: bots bind here too
            if(stepAudio==null||target==null)return;if(gait==null)gait=new R26FootstepGait();
            bool walking=Visible&&target.Tracked&&!target.Riding&&!target.Gliding&&!target.Diving&&!target.Jetting&&remoteLife==LifeState.Alive;
            var kind=gait.Tick(seconds,transform.position,target.Supported,V(target.Velocity),walking);
            if(kind!=R23Footfall.None&&stepAudio.PlayRemoteFootfall(transform.position,kind,1,Actor,kind==R23Footfall.Landing?gait.LastLandingSpeed:0,stepCalm))FootfallsPlayed++;
        }
    }
}
#endif
