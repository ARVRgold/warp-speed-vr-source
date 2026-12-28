#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Networking;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        void ActorGrappleCue(int hand,string name,Vector3 wrist)
        {
            traversalView.Cue(name,wrist);
            if(GrappleHands!=null)GrappleHands.RecordGrappleCue(hand,name);
        }
        internal R26ActorAudio TraversalSoundState()
        {
            var state=new R26ActorAudio();
            state.Jet=(byte)(Mathf.RoundToInt(Mathf.Clamp01(jetPack.Power)*15)|(jetPack.Fuel<=.2f?16:0));
            for(int hand=0;hand<2;hand++){
                if(!webRopes[hand].Attached||webRopes[hand].FlightRemaining>0)continue;
                float pull=hand==0?LeftInput.Trigger:RightInput.Trigger;
                if(pull>.1f)state.Reel|=(byte)(Mathf.Clamp(Mathf.RoundToInt(pull*15),2,15)<<(4*hand));
            }
            return state;
        }
        internal Traversal.R25TraversalPresentation LocalTraversalView{get{return traversalView;}}
    }
}
#endif
