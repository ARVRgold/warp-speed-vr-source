using UnityEngine;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Modules.Player;

namespace Ashfall.Integration.Playable
{
    // THE GREEN ROOM's moon carries whoever stands on it (Speed/Moon/SpeedMoon.cs), the way a car's roof does in R26VRRig.CyberRoof.cs.
    public sealed partial class R23VRRig
    {
        SpeedMoon moon;Vector3 moonFeet,moonAt;
        void RememberMoon(bool supported)
        {
            moon=null;var m=SpeedMoon.Active;if(!supported||m==null)return;
            Vector3 feet=transform.position;if(!m.Under(feet,.35f))return;
            RaycastHit hit;
            if(!Physics.Raycast(feet+Vector3.up*.20f,Vector3.down,out hit,.32f,(1<<0)|(1<<SpeedMoon.Layer),QueryTriggerInteraction.Ignore)||hit.normal.y<.95f||!m.Owns(hit.collider))return;
            moon=m;moonFeet=feet;moonAt=m.transform.position;
        }
        void CarryMoon(bool active)
        {
            var m=moon;moon=null;if(HeadCollision!=null)HeadCollision.RoadsPass=active&&m!=null;if(!active||m==null||(transform.position-moonFeet).sqrMagnitude>.25f)return;
            Vector3 delta=m.transform.position-moonAt;if(delta.sqrMagnitude>1f||delta==Vector3.zero)return;
            if(!UseSourceHeadHull){body.Move(delta);return;}
            bool overhead;
            var safe=VerifiedHeadMotion(Head.transform.position,delta,true,false,out overhead,true);
            body.enabled=false;transform.position+=safe;body.enabled=true;
            previousSourceHead=Head.transform.position;
        }
        /// <summary>For the tests: the player stands on the moon and rides with it.</summary>
        internal bool OnMoon{get{return moon!=null;}}
#if UNITY_EDITOR
        /// <summary>For the tests, once a frame: a headset at standing height and two quiet hands, so that the body moves without a real one. Afterwards `enabled` goes back on.</summary>
        internal void StandForTest(float seconds)
        {
            if(UnityEngine.XR.XRSettings.isDeviceActive)throw new System.InvalidOperationException("a headset is on");
            enabled=false;Tracking=SessionFocused=DisplayRunning=true;Paused=false;Head.transform.localPosition=new Vector3(0f,1.65f,0f);
            Left.position=transform.TransformPoint(-.25f,1.1f,.35f);Right.position=transform.TransformPoint(.25f,1.1f,.35f);Left.rotation=Right.rotation=transform.rotation;
            LeftInput=new HandSample{Tracked=true,Position=F(transform.InverseTransformPoint(Left.position))};RightInput=new HandSample{Tracked=true,Position=F(transform.InverseTransformPoint(Right.position))};
            if(UseSourceHeadHull&&!CarrierActive)SynchronizeSourceHead();
            Advance(R23InputProjection.Sample(true,true,F(transform.InverseTransformPoint(Head.transform.position)),LeftInput,RightInput,MotionPaused,PrimaryHand),seconds);
        }
#endif
    }
}
