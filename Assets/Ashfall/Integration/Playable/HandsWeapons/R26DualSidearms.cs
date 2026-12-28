#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Core;
using Ashfall.Modules.WeaponHandling;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        sealed class OneHandInput
        {
            internal readonly R24DualOwner.Flick Flick=new R24DualOwner.Flick();
            internal bool Released;
            internal float ReloadDelay;
            internal void Reset(){Released=false;ReloadDelay=.30f;Flick.Reset();}
        }

        readonly OneHandInput[] oneHandInputs={new OneHandInput(),new OneHandInput()};
        string secondaryWeapon;
        Transform secondaryModel;
        Vector3 secondaryBore;
        float secondaryScale;
        AudioSource secondaryVoice;
        R23GunFeedback secondaryPanel;
        Transform secondaryMuzzle;
        float secondaryFlashUntil;
        int secondaryPanelHand=-1,secondaryPanelAmmo=-1,secondaryPanelReserve=-1;
        R23ShotPose secondaryShot;
        string commandWeapon;
        bool oneHandMode;
        internal bool DualWieldEnabled {get{return oneHandMode;}}
        readonly bool[] oneHandShotLogged=new bool[2];
        internal string DualSecondaryWeapon {get{return HasWeapon?secondaryWeapon:null;}}
        internal bool DualSingleActive {get{return oneHandMode&&HasWeapon&&R24LanLoadout.SingleHand(ActiveWeaponId);}}
        internal string BallisticActionId {get{return commandWeapon??activeActionId;}}
        internal bool WeaponHeld(string id){return id!=null&&HasWeapon&&(activeActionId==id||secondaryWeapon==id);}
        internal string HeldWeaponIn(int hand){return !HasWeapon?null:hand==primaryHand?activeActionId:secondaryWeapon;}

        internal void SetDualWield(bool enabled,int preferred)
        {
            // 0.2.0 (author, b3 item 9): general dual wielding (two ordinary one-hand guns, the free second-gun pickup,
            // the hand swap) is removed. One-hand mode can only be switched off; uzis/matadors are dedicated pair weapons.
            enabled=false;
            if(oneHandMode==enabled)return;
            bool sidearm=HasWeapon&&R24LanLoadout.SingleHand(ActiveWeaponId);
            if(sidearm)ResetOneHandControls();
            oneHandMode=enabled;
            if(!enabled){
                ClearSecondaryWeapon();
                if(sidearm&&primaryHand!=preferred&&HandAvailable(preferred))AttachWeapon(preferred);
                else if(sidearm)UpdateWeaponPresentation();
            }
        }

        internal int PickupReceiver(string id,int reaching)
        {
            return oneHandMode?reaching:PickupReceiver(reaching);
        }

        internal bool CanSwapWeaponHands
        {
            get{
                if(!oneHandMode||!HasWeapon||IsDual||IsGrapple||IsMelee)return false;
                if(DualSingleActive)return secondaryWeapon!=null||!ReloadHandOccupied;
                return !SupportHandOccupied&&!ReloadHandOccupied&&!Reloading&&
                    (!haveInputSnapshot||!lastInput.Left.TriggerHeld&&!lastInput.Right.TriggerHeld);
            }
        }

        internal bool SwapWeaponHands()
        {
            int other=1-primaryHand;
            if(!CanSwapWeaponHands||NetworkHandsBlocked||!HandAvailable(other)||!HandAvailable(primaryHand))return false;
            if(!DualSingleActive)return EquipOwned(activeActionId,other);
            ResetOneHandControls();
            AttachWeapon(other);
            return true;
        }

        void ResetOneHandControls()
        {
            if(round!=null&&HasWeapon)round.SuspendActiveWeapon();
            if(secondaryWeapon!=null)round.SuspendWeapon(secondaryWeapon);
            foreach(var input in oneHandInputs)input.Reset();
        }

        bool EquipDualSecondary(string id,int hand)
        {
            if(!DualSingleActive||hand==primaryHand||id==activeActionId||!R24LanLoadout.SingleHand(ResolveWeaponProfile(id)))return false;
            if(id==secondaryWeapon)return true;
            ClearSecondaryWeapon();
            secondaryWeapon=id;
            round.SuspendWeapon(id);
            oneHandInputs[hand].Reset();
            return true;
        }

        void PrepareSingleEquip(string id)
        {
            if(!oneHandMode||!DualSingleActive&&!R24LanLoadout.SingleHand(ResolveWeaponProfile(id)))return;
            if(secondaryWeapon==id||!R24LanLoadout.SingleHand(ResolveWeaponProfile(id)))ClearSecondaryWeapon();
            ResetOneHandControls();
        }

        bool PromoteDualSecondary(string removed)
        {
            if(removed!=activeActionId||secondaryWeapon==null)return false;
            string promote=secondaryWeapon;
            ClearSecondaryWeapon();
            round.SelectWeapon(promote);
            activeActionId=promote;
            selectedWeapon=Array.IndexOf(weaponIds,ResolveWeaponProfile(promote));
            oneHandInputs[1-primaryHand].Reset();
            AttachWeapon(1-primaryHand);
            return true;
        }

        void ClearSecondaryWeapon()
        {
            if(secondaryWeapon==null)return;
            round.SuspendWeapon(secondaryWeapon);
            secondaryWeapon=null;
            secondaryShot=new R23ShotPose();
            if(secondaryPanel!=null){secondaryPanel.Dispose();secondaryPanel=null;}
            secondaryPanelHand=-1;
            secondaryFlashUntil=0;
            if(secondaryModel!=null){
                secondaryModel.gameObject.SetActive(false);
                Destroy(secondaryModel.gameObject);
                secondaryModel=null;
            }
            if(secondaryVoice!=null)secondaryVoice.Stop();
            oneHandInputs[1-primaryHand].Reset();
        }

        R23WeaponFeedbackState DualFeedback(string id,string profile)
        {
            R23WeaponFeedbackState feedback;
            if(!instanceFeedback.TryGetValue(id,out feedback)){
                feedback=new R23WeaponFeedbackState(profile);
                instanceFeedback.Add(id,feedback);
            }
            return feedback;
        }

        void PresentSecondaryWeapon()
        {
            if(secondaryWeapon==null)return;
            if(!DualSingleActive||!ownedWeapons.Contains(secondaryWeapon)){ClearSecondaryWeapon();return;}
            int hand=1-primaryHand;
            bool visible=!NetworkHandsBlocked&&(ViewObstructed==null||!ViewObstructed())&&HandAvailable(hand);
            if(!visible){
                if(secondaryModel!=null)secondaryModel.gameObject.SetActive(false);
                return;
            }
            var tracked=HandTransform(hand);
            string profile=ResolveWeaponProfile(secondaryWeapon);
            if(secondaryModel==null){
                secondaryModel=CreateRemoteWeaponArt(profile,content,out secondaryScale,out secondaryBore);
                if(secondaryModel==null)return;
                secondaryMuzzle=new GameObject("Offhand muzzle").transform;
                secondaryMuzzle.SetParent(secondaryModel,false);
                secondaryMuzzle.localPosition=secondaryBore;
                secondaryPanel=new R23GunFeedback(secondaryModel,secondaryMuzzle);
                foreach(var child in secondaryModel.GetComponentsInChildren<Transform>(true))child.gameObject.layer=weapon.gameObject.layer;
            }
            var feedback=DualFeedback(secondaryWeapon,profile);
            R23WeaponInstanceInfo info;
            float recoil=round.TryReadWeaponInstance(secondaryWeapon,out info)?info.RecoilScale:1;
            R23ShotPose model;
            var fit=R23WeaponGripFit.ForProfile(profile);
            var grip=tracked.rotation*R23TrackedGripPose.LocalRotation;
            var artRotation=grip*Quaternion.AngleAxis(-fit.PitchRadians*Mathf.Rad2Deg,Vector3.right);
            float effScale=secondaryScale*R26WeaponSkins.ActiveScaleMultiplier(profile);
            var origin=tracked.position+HandContactDelta(hand)-artRotation*(R23HandArtFit.PrimaryContact(profile,secondaryScale)*effScale);
            R23WeaponPoseMath.Resolve(R24DualPresentation.Pose(origin,artRotation),
                To(secondaryBore/secondaryScale),effScale,feedback.Distance*recoil,feedback.PitchRadians*recoil,feedback.YawRadians*recoil,
                R23WeaponPoseMath.UprightPulse(profile),out model,out secondaryShot);
            secondaryModel.SetPositionAndRotation(From(model.Origin),Quaternion.LookRotation(From(model.Forward),From(model.Up)));
            secondaryModel.gameObject.SetActive(true);
            int ammo=round.ReadWeapon(secondaryWeapon).Loaded,reserve=round.ReadReserve(secondaryWeapon);
            if(secondaryPanelHand!=hand||secondaryPanelAmmo!=ammo||secondaryPanelReserve!=reserve){
                float k=R26WeaponSkins.ActiveScaleMultiplier(profile);
                secondaryPanel.PresentAmmo(secondaryModel,k,ammo,reserve,hand==0,true,.06f*secondaryScale,.14f*secondaryScale,.05f*secondaryScale);
                secondaryPanelHand=hand;secondaryPanelAmmo=ammo;secondaryPanelReserve=reserve;
            }
            secondaryPanel.PresentFlash(Time.unscaledTime<secondaryFlashUntil,secondaryMuzzle,.07f,.018f,profile);
        }

        bool ApplySecondaryGlove(int hand,Transform visual)
        {
            if(hand==primaryHand||secondaryModel==null||!secondaryModel.gameObject.activeInHierarchy)return false;
            string profile=ResolveWeaponProfile(secondaryWeapon);
            var fit=R23WeaponGripFit.ForProfile(profile);
            var contact=R23HandArtFit.PrimaryContact(profile,secondaryScale)*secondaryScale;
            var rotation=secondaryModel.rotation*Quaternion.AngleAxis(fit.PitchRadians*Mathf.Rad2Deg,Vector3.right);
            visual.SetPositionAndRotation(secondaryModel.TransformPoint(contact),rotation*Quaternion.Inverse(R23TrackedGripPose.LocalRotation)*R23TrackedGripPose.GloveLocalRotation(hand));
            return true;
        }

        bool TickOneHandMode(float dt,bool fire,bool reload)
        {
            bool enabled=!NetworkHandsBlocked;
            if(enabled)round.AdvanceOneHandMode(dt);
            bool fired=false;
            for(int hand=0;hand<2;hand++){
                string id=HeldWeaponIn(hand);
                if(id==null)continue;
                bool primary=hand==primaryHand;
                var sample=haveInputSnapshot?lastInput.Hand(hand):new R23HandInput(true,false,0,primary&&fire?1:0);
                var state=oneHandInputs[hand];
                bool available=enabled&&sample.Tracked&&!sample.Reserved&&!SegmentBlocked(head.transform.position,ClampedHandPosition(hand))&&
                    (MeleeWorldInputAllowed==null||MeleeWorldInputAllowed());
                if(!available){
                    round.SuspendWeapon(id);
                    state.Reset();
                    continue;
                }
                state.ReloadDelay=Mathf.Max(0,state.ReloadDelay-dt);
                if(sample.TriggerReleased){state.Released=true;oneHandShotLogged[hand]=false;}
                var tracked=HandTransform(hand);
                var anchor=DualLocomotionAnchor==null?player.position:DualLocomotionAnchor();
                var basis=Quaternion.Inverse(player.rotation);
                var profile=ResolveWeaponProfile(id);
                var feedback=DualFeedback(id,profile);
                feedback.SetSupported(false);
                feedback.Advance(dt);
                if(primary){
                    feedbackAdvancedFrame=Time.frameCount;
                    ApplySourceAimTuning(dt,false);
                    RenderDisplayedPose();
                }else PresentSecondaryWeapon();
                R23ShotPose shot=primary?displayedShot:secondaryShot;
                var before=round.ReadWeapon(id);
                var flickSample=new R24DualHandInput{FlickPoint=To(basis*(tracked.position-anchor)),
                    Forward=To(basis*R23TrackedGripPose.Forward(tracked)),Trigger=sample.Trigger,TriggerClick=sample.TriggerPressed};
                bool reloadFlick=state.Flick.Step(flickSample,dt,before.Loaded,.36f);
                bool readyForReload=state.ReloadDelay==0&&sample.TriggerReleased&&(primary&&reload&&(desktopReloadRequest||!haveInputSnapshot)||reloadFlick)
                    &&round.ReadReserve(id)!=0&&round.CanOneHandReload(id);
                if(readyForReload){
                    state.Reset();
                    if(round.ReloadOneHand(id,hand)){
                        Debug.Log("ASHFALL DUAL reload hand="+hand+" gun="+id+" loaded="+round.ReadWeapon(id).Loaded);
                        PlayOneHandCue(profile,"mag_insert",hand,tracked.position);
                        Pulse(hand,.45f,.065f);
                        commandWeapon=id;
                        try{if(AcceptedMagazineLoad!=null)AcceptedMagazineLoad(profile,2+hand);}
                        finally{commandWeapon=null;}
                    }
                }
                bool wallBlocked=WeaponWallObstructed(ClampedHandPosition(hand),From(shot.Origin));
                if(!round.StepOneHand(id,hand,dt,!wallBlocked&&!readyForReload&&shot.Valid&&state.Released&&sample.TriggerHeld))continue;
                var after=round.ReadWeapon(id);
                var definition=WeaponDefinition(profile);
                if(profile=="magnum"||definition!=null&&definition.SemiAutomatic)state.Released=false;
                if(!oneHandShotLogged[hand]){Debug.Log("ASHFALL DUAL shot hand="+hand+" gun="+id+" loaded="+after.Loaded);oneHandShotLogged[hand]=true;}
                feedback.AcceptedShot(after.Shots,false);
                state.ReloadDelay=.30f;
                lastAcceptedShot=shot;
                lastAcceptedPoseValid=true;
                LastAcceptedShotActionId=id;
                LastAcceptedNativeShot=after.Shots;
                Pulse(hand,.5f,.055f);
                PlayOneHandCue(profile,"shot",hand,From(shot.Origin));
                if(!primary)secondaryFlashUntil=Time.unscaledTime+R23WeaponFeedbackState.FlashSeconds;
                commandWeapon=id;
                try{fired|=LaunchBullets(shot.Origin,new[]{shot.Forward},R23WeaponFeedbackState.FlashSeconds,2+hand);}
                finally{commandWeapon=null;}
            }
            foreach(var target in targets)target.Refresh(round);
            UpdateWeaponPresentation(true);
            return fired;
        }

        void PlayOneHandCue(string profile,string cue,int hand,Vector3 point)
        {
            if(audioCues==null)return;
            if(hand==primaryHand){audioCues.Play(profile,cue,cue=="shot");return;}
            if(cue!="shot"){audioCues.Play(profile,cue,false);return;}
            if(secondaryVoice==null){
                var node=new GameObject("Offhand weapon audio");
                node.transform.SetParent(content,false);
                secondaryVoice=node.AddComponent<AudioSource>();
                secondaryVoice.playOnAwake=false;
                secondaryVoice.spatialBlend=1;
                secondaryVoice.rolloffMode=AudioRolloffMode.Linear;
                secondaryVoice.minDistance=1;
            }
            secondaryVoice.transform.position=point;
            audioCues.PlayRemoteShot(profile,secondaryVoice,sfxVolume,null);
        }

        bool ReadOneHandStreak(string id,int hand,out R23ShotPose pose)
        {
            pose=new R23ShotPose();
            if(id!=HeldWeaponIn(hand)||!HandAvailable(hand))return false;
            if(hand==primaryHand)return TryReadDisplayedShotPose(out pose);
            pose=secondaryShot;
            return secondaryModel!=null&&secondaryModel.gameObject.activeInHierarchy&&pose.Valid;
        }
    }
}
#endif
