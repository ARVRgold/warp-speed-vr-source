#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Input;
using Ashfall.Modules.Player;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        public R24TacticalMap TacticalMap {get;private set;}
        public bool TacticalMapOpen {get{return TacticalMap!=null&&TacticalMap.Opened;}}
        public bool TacticalMapHostEnabled {get{return Ashfall.Integration.Playable.Match.R26HostSettings.TacticalMap;}}
        public Networking.R26ProximityVoice Voice {get;private set;}
        public R26FistGesture Fists {get;private set;}
        void InitializeTacticalMap()
        {
            TacticalMap=new GameObject("Source support-trigger tactical map").AddComponent<R24TacticalMap>();TacticalMap.transform.SetParent(transform,false);TacticalMap.Initialize(this);
            Voice=new GameObject("R26 proximity voice").AddComponent<Networking.R26ProximityVoice>();Voice.transform.SetParent(transform,false);Voice.Initialize(this);
            // FIST: the build gate is computed in BeforeHandInteractions (PrepareTrackedObjectiveGrips), so a dominant-hand fist
            // closes it right after, in the same rig tick, before construction reads it.
            Fists=new R26FistGesture();var prepare=Rig.BeforeHandInteractions;
            Rig.BeforeHandInteractions=delegate{if(prepare!=null)prepare();StepFists();if(Fists.Hand(ControlWeaponHand))Rig.ConstructionInputAllowed=false;GuardMapLaserHand();};
        }
        void StepFists()
        {
            var left=Rig.LeftInput;var right=Rig.RightInput;var climbing=Rig.Climbing;
            Fists.Step(left.Tracked&&!(Gameplay.DualSingleActive&&Gameplay.LeftHandHeld)?left.Grip:0,left.Tracked?left.Trigger:0,climbing!=null&&climbing.LeftAnchored,right.Tracked&&!(Gameplay.DualSingleActive&&Gameplay.RightHandHeld)?right.Grip:0,right.Tracked?right.Trigger:0,climbing!=null&&climbing.RightAnchored);
        }
        // The support trigger opens the map only when it has no independent item.
        // Dominant-hand weapons/items and two-hand weapon support remain usable.
        // TACMAP-LASER: left/right are the root's frame samples; while the map laser owns the dominant trigger it is zeroed here,
        // before StepItemInput, so the gun (or grenade/consumable) in that hand never sees it.
        public void StepTacticalMap(HandSample left,HandSample right,bool hardware){StepTacticalMap(ref left,ref right,hardware);}
        public void StepTacticalMap(ref HandSample left,ref HandSample right,bool hardware)
        {
            if(TacticalMap==null)return;int support=1-ControlWeaponHand;var sample=support==0?left:right;
            bool handReady=support==0?Rig.LeftInputReady:Rig.RightInputReady;
            bool supportItem=PaddleHands||(support==0?Gameplay.LeftHandHeld:Gameplay.RightHandHeld)||(Consumables!=null&&(support==0?Consumables.LeftOccupied:Consumables.RightOccupied))||(Explosives!=null&&(support==0?Explosives.LeftOccupied:Explosives.RightOccupied));
            // 0.2.0 (PLAN step 3, audit bugs): the host's map rule now gates the map, and it opens while dead or downed (the death
            // page does not block it), which is when a player most wants to see the crew.
            bool deadPage=UI!=null&&UI.Page==Ashfall.Integration.Playable.UI.R23UiPage.Dead;
            var pit=Pit==null?null:Pit.Stage; // 0.5.1: the same map in THE PIT, room by room
            if(pit!=null)supportItem|=Pit.HandBusy(support);
            bool eligible=Ready&&roundStarted&&!switchingMap&&!Rig.PilotSeated&&(!PageBlocksGameplay||deadPage)&&!BackpackOpen&&hardware&&sample.Tracked&&handReady&&(pit!=null||TacticalMapHostEnabled)&&!Rig.Paused&&!Rig.CarrierActive&&(MatchLocalInputAllowed||Gameplay.Health<=0||ActualMatchRules!=null&&!MatchLocalAlive)&&!supportItem;
            // FIST: a support-hand fist (grip + trigger, not on a wall) hides the map so that hand can punch.
            if(Fists!=null)StepFists();
            bool pressed=sample.Trigger>.65f&&!(Fists!=null&&Fists.Hand(support));
            if(!Rig.DisplayRunning&&Keyboard.current!=null)pressed|=Keyboard.current.mKey.isPressed;
            if(R26TacmapEvidence.HoldMap){pressed=true;eligible=Ready&&roundStarted&&!switchingMap&&hardware;} // opt-in rig evidence only (-ashfallTacmapEvidence)
            if(pit!=null)pressed=TacticalMap.PitTrigger(pit,pressed);
            TacticalMap.Sample(pressed,eligible);
            if(TacticalMapOpen)Rig.ConstructionInputAllowed=false;
            int hand=ControlWeaponHand;var aim=hand==0?left:right;Vector3 origin,direction;bool ray=TryReadMapLaserRay(hand,out origin,out direction);
            if(TacticalMap.StepLaser(origin,direction,aim.Trigger,hardware&&aim.Tracked&&ray,hand)){if(hand==0)left.Trigger=0;else right.Trigger=0;}
        }
        // The map laser starts at the displayed gun muzzle (the published pose that drives bullets, reticle and the MP9 laser), or at
        // the controller aim pose, as the menu pointer does, for an empty hand, a knife or a held item.
        public bool TryReadMapLaserRay(int hand,out Vector3 origin,out Vector3 direction)
        {
            origin=direction=Vector3.zero;if(Rig==null||Gameplay==null||hand<0||hand>1)return false;HandsWeapons.R23ShotPose pose;
            if(hand==Gameplay.PrimaryHand&&Gameplay.HasWeapon&&HandsWeapons.R24MeleeProfiles.ForId(Gameplay.ActiveWeaponId)==null&&Gameplay.TryReadDisplayedShotPose(out pose)&&pose.Valid)
            {origin=new Vector3(pose.Origin.X,pose.Origin.Y,pose.Origin.Z);direction=new Vector3(pose.Forward.X,pose.Forward.Y,pose.Forward.Z);return true;}
            var t=hand==0?Rig.Left:Rig.Right;if(t==null)return false;origin=hand==0?Rig.LeftAimPosition:Rig.RightAimPosition;direction=HandsWeapons.R23TrackedGripPose.Forward(t);return hand==0?Rig.LeftAimTracked:Rig.RightAimTracked;
        }
        // The grapple gun reads the rig trigger directly (R23VRRig.Traversal). Reserve that hand while the laser rests on the board
        // with the trigger up, or holds a press that began there, so a map press never fires a grapple; a rope already held stays.
        // Only for a held grapple gun: that hand can't be climbing, and the reservation would otherwise also block a climb grip.
        void GuardMapLaserHand()
        {
            if(TacticalMap==null||!TacticalMap.LaserGuardsTrigger||!Gameplay.HasWeapon||!Gameplay.IsGrapple)return;if(Gameplay.PrimaryHand==0)Rig.LeftObjectiveGripReserved=true;else Rig.RightObjectiveGripReserved=true;
        }
    }
}
#endif
