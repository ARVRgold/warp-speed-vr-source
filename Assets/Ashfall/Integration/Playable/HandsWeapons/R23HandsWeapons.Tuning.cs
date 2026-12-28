#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        float motionDamping=1,awpMotionDamping=Ashfall.Integration.Playable.UI.R23UiSettings.DefaultAwpMotionDamping,offhandInfluence,supportAimWeight;bool aimFilterReady;Quaternion filteredAim,aimPlayerRotation;R27AimFilter aimFilter;string aimFilterAction;int aimFilterHand;
        internal static float AimResponseSeconds(float damping,bool scopedAwp)
        {
            return (.006f+.09f*damping*damping)*(scopedAwp?2f:1f);
        }
        public float MotionDamping {get{return motionDamping;}}
        public float OffhandInfluence {get{return offhandInfluence;}}
        // AWP-only slider (1.0.3). Other guns, dual pistols and melee keep MotionDamping.
        public float AwpMotionDamping {get{return awpMotionDamping;}}
        float ActiveMotionDamping {get{return IsAwp?awpMotionDamping:motionDamping;}}
        public void SetAwpMotionDamping(float damping)
        {
            if(float.IsNaN(damping)||float.IsInfinity(damping)||damping<0||damping>Ashfall.Integration.Playable.UI.R23UiSettings.MaxAwpMotionDamping)throw new ArgumentOutOfRangeException("damping");
            if(awpMotionDamping==damping)return;awpMotionDamping=damping;if(IsAwp)aimFilterReady=false;
        }
        public const float AwpTranslationDegreesPerMeter=60f,AwpTranslationMaxDegrees=60f;
        float awpRotationSensitivity=Ashfall.Integration.Playable.UI.R23UiSettings.DefaultAwpRotationSensitivity;
        float awpTranslationSensitivity=Ashfall.Integration.Playable.UI.R23UiSettings.DefaultAwpTranslationSensitivity;
        public float AwpRotationSensitivity{get{return awpRotationSensitivity;}}
        public float AwpTranslationSensitivity{get{return awpTranslationSensitivity;}}
        public float AwpSensitivity{get{return awpRotationSensitivity;}}
        public void SetAwpSensitivity(float rotation,float translation=Ashfall.Integration.Playable.UI.R23UiSettings.DefaultAwpTranslationSensitivity)
        {
            if(float.IsNaN(rotation)||float.IsInfinity(rotation)||float.IsNaN(translation)||float.IsInfinity(translation))throw new ArgumentOutOfRangeException("value");
            awpRotationSensitivity=Mathf.Clamp(rotation,Ashfall.Integration.Playable.UI.R23UiSettings.MinAwpRotationSensitivity,Ashfall.Integration.Playable.UI.R23UiSettings.MaxAwpRotationSensitivity);
            awpTranslationSensitivity=Mathf.Clamp(translation,Ashfall.Integration.Playable.UI.R23UiSettings.MinAwpTranslationSensitivity,Ashfall.Integration.Playable.UI.R23UiSettings.MaxAwpTranslationSensitivity);
        }
        // 1.0.5: Scoped AWP rotation and hand-translation steering.
        // Rotation scales the wrist turn since scoping in; translation maps player-local hand displacement
        // along the scoped aim's right/up axes into smooth yaw/pitch steering (walking and turning are invariant).
        // On unscoping the leftover offset eases back to the hand over ~0.12 s.
        bool sensitivityAnchored;Quaternion sensitivityRaw,sensitivityAim,sensitivityOffset=Quaternion.identity;Vector3 sensitivityHandLocal;
        internal static Quaternion EvaluateScopedAwpAim(Quaternion target,Quaternion anchorRaw,Quaternion anchorAim,Vector3 handLocalDelta,Quaternion playerRotation,float rotationSensitivity,float translationSensitivity)
        {
            var rotDelta=Quaternion.SlerpUnclamped(Quaternion.identity,target*Quaternion.Inverse(anchorRaw),rotationSensitivity);
            var transDelta=Quaternion.identity;
            if(translationSensitivity>0f)
            {
                Quaternion localAim=Quaternion.Inverse(playerRotation)*anchorAim;
                float dx=Vector3.Dot(handLocalDelta,localAim*Vector3.right);
                float dy=Vector3.Dot(handLocalDelta,localAim*Vector3.up);
                float degPerMeter=translationSensitivity*AwpTranslationDegreesPerMeter;
                float yaw=Mathf.Clamp(dx*degPerMeter,-AwpTranslationMaxDegrees,AwpTranslationMaxDegrees);
                float pitch=Mathf.Clamp(dy*degPerMeter,-AwpTranslationMaxDegrees,AwpTranslationMaxDegrees);
                transDelta=Quaternion.AngleAxis(yaw,anchorAim*Vector3.up)*Quaternion.AngleAxis(-pitch,anchorAim*Vector3.right);
            }
            return transDelta*rotDelta*anchorAim;
        }
        Quaternion ApplyAwpSensitivity(Quaternion target,Quaternion turn,float seconds)
        {
            sensitivityRaw=turn*sensitivityRaw;sensitivityAim=turn*sensitivityAim;
            bool scoped=IsAwp&&AwpScopeActive&&(awpRotationSensitivity!=1f||awpTranslationSensitivity>0f);
            if(scoped)
            {
                Vector3 handLocal=player.InverseTransformPoint(weapon.position);
                if(!sensitivityAnchored){sensitivityAnchored=true;sensitivityRaw=target;sensitivityAim=sensitivityOffset*target;sensitivityHandLocal=handLocal;}
                var scaled=EvaluateScopedAwpAim(target,sensitivityRaw,sensitivityAim,handLocal-sensitivityHandLocal,player.rotation,awpRotationSensitivity,awpTranslationSensitivity);
                sensitivityOffset=scaled*Quaternion.Inverse(target);
                return scaled;
            }
            if(sensitivityAnchored)sensitivityAnchored=false;
            sensitivityOffset=Quaternion.Slerp(sensitivityOffset,Quaternion.identity,1-Mathf.Exp(-Mathf.Max(0,seconds)/.12f));
            return sensitivityOffset*target;
        }
        public void SetWeaponTuning(float damping,float offhand)
        {
            if(float.IsNaN(damping)||float.IsInfinity(damping)||damping<0||damping>2||float.IsNaN(offhand)||float.IsInfinity(offhand)||offhand<0||offhand>1)throw new ArgumentOutOfRangeException("source weapon tuning");
            if(motionDamping==damping&&offhandInfluence==offhand)return;motionDamping=damping;offhandInfluence=offhand;aimFilterReady=false;
        }
        void ApplySourceAimTuning(float seconds,bool suspended)
        {
            if(suspended||IsGrapple||weapon==null||player==null||!haveInputSnapshot||!lastInput.Hand(primaryHand).Tracked){aimFilterReady=false;supportAimWeight=0;sensitivityAnchored=false;sensitivityOffset=Quaternion.identity;return;}
            if(aimFilterAction!=activeActionId||aimFilterHand!=primaryHand){aimFilterReady=false;supportAimWeight=0;aimFilterAction=activeActionId;aimFilterHand=primaryHand;}
            Quaternion target=weapon.rotation;var support=lastInput.Hand(1-primaryHand);bool supported=round!=null&&round.ActiveSnapshot.Supported&&support.Tracked&&!support.Reserved;
            supportAimWeight=Mathf.MoveTowards(supportAimWeight,supported?1:0,Mathf.Max(0,seconds)*9);
            if(offhandInfluence>0&&supportAimWeight>.001f&&support.Tracked&&!support.Reserved)
            {
                var holding=primaryHand==0?left:right;var other=primaryHand==0?right:left;Vector3 up=target*Vector3.up,towards=other.position+up*.025f-holding.position;
                if(towards.magnitude>.15f&&Vector3.Dot(towards.normalized,target*Vector3.forward)>.8f)target=Quaternion.Slerp(target,Quaternion.LookRotation(towards.normalized,up),supportAimWeight*offhandInfluence);
            }
            // weapon.gd: yaw locomotion is not controller jitter; position stays exact.
            Quaternion playerBasis=player.rotation;Quaternion turn=aimFilterReady?playerBasis*Quaternion.Inverse(aimPlayerRotation):Quaternion.identity;if(aimFilterReady)aimFilter.Rebase(turn);else aimFilter.Reset();aimPlayerRotation=playerBasis;
            target=ApplyAwpSensitivity(target,turn,seconds);
            // 1.0.4: speed-adaptive smoothing (R27AimFilter) replaces the fixed 96 ms low-pass.
            filteredAim=aimFilter.Step(target,Mathf.Max(0,seconds),ActiveMotionDamping,IsAwp&&AwpScopeActive);
            aimFilterReady=true;
        }
        Quaternion SourceAimRotation {get{return aimFilterReady&&aimFilterAction==activeActionId&&aimFilterHand==primaryHand?filteredAim:weapon.rotation;}}
    }
}
#endif
