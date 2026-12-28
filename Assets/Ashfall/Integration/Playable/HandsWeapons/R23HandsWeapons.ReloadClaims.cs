#if UNITY_6000_0_OR_NEWER
using Ashfall.Modules.WeaponHandling;
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons {
 internal struct R243AkmChargeGrip {
  MeshFilter akmBoltFilter;
  Mesh akmKnobMesh;
  Vector3 akmKnobLocal;
  public Vector3 World(Transform model,Transform part,Vector3 rest) {
   var reference=SourceRifleDefinition.Akm.Charging;
   var fallback=new Vector3(reference.X,reference.Y,reference.Z);
   if(part==null)return model.TransformPoint(fallback);
   if(akmBoltFilter==null)akmBoltFilter=part.GetComponent<MeshFilter>();
   var mesh=akmBoltFilter.sharedMesh;
   if(mesh==null||mesh.vertexCount==0||!mesh.isReadable)return model.TransformPoint(fallback);
   if(mesh!=akmKnobMesh) {
    // The protruding side of the moving mesh supplies the grip for each skin.
    var toModel=model.worldToLocalMatrix*part.localToWorldMatrix;
    var vertices=mesh.vertices;
    float outer=0;
    foreach(var vertex in vertices) {
     float lateral=toModel.MultiplyPoint3x4(vertex).x;
     if(Mathf.Abs(lateral)>Mathf.Abs(outer))outer=lateral;
    }
    Vector3 sum=Vector3.zero;
    int count=0;
    foreach(var vertex in vertices)if(Mathf.Abs(toModel.MultiplyPoint3x4(vertex).x-outer)<.009f){sum+=vertex;count++;}
    akmKnobLocal=count>0?sum/count:mesh.bounds.center;
    akmKnobMesh=mesh;
   }
   Vector3 travel=part.parent.TransformVector(rest-part.localPosition);
   return part.TransformPoint(akmKnobLocal)+travel;
  }
 }
 public sealed partial class R23HandsWeapons {
  R243AkmChargeGrip akmChargeGrip;
  Vector3 AkmChargeHome() {
   var parts=boltParts[selectedWeapon];
   var part=parts.Count==0?null:parts[0];
   return akmChargeGrip.World(weaponModels[selectedWeapon],part,part==null?Vector3.zero:boltRestPositions[part]);
  }
  Vector3 MagazineWorldOffset() {
   if(weapon==null || selectedWeapon<0 || selectedWeapon>=magazineGrips.Length ||
      magazineGrips[selectedWeapon]==null)return Vector3.zero;
   var definition=SourceRifleDefinition.ForId(ActiveWeaponId);
   if(definition==null)return Vector3.zero;
   var nominal=definition.Id=="akm"?weaponModels[selectedWeapon].TransformPoint(From(definition.Insert)):
       weapon.TransformPoint(From(definition.ReloadGuide)*definition.ReloadScale);
   return R24MagazineClearance.Seat(magazineGrips[selectedWeapon],nominal)-nominal;
  }
  Vector3 MagazineOfferWorld() {
   var definition=SourceRifleDefinition.ForId(ActiveWeaponId);
   var seat=ReloadInsertionPosition;
   var travel=weapon.TransformVector((From(definition.Offer)-From(definition.ReloadGuide))*EffectiveReloadScale);
   return magazineClearance[selectedWeapon].Offer(seat,travel,definition.TopFeed);
  }
  Vector3 SourceReloadLocal(Vector3 hand,ReloadPhase phase) {
   if(IsDt11 && Dt11Ready && phase==ReloadPhase.NeedsMagazine)return dt11View.ReloadInputLocal(hand,round.ActiveSnapshot.BoltTravel);
   if(IsAwp && AwpReady)return awpView.SupportLocal(hand,phase);
   if(IsShotgun || IsMagnum)return weapon.InverseTransformPoint(hand)/EffectiveReloadScale;
   if(phase==ReloadPhase.NeedsMagazine && selectedWeapon>=0 && selectedWeapon<magazineClearance.Length && magazineClearance[selectedWeapon]!=null){
    var def=SourceRifleDefinition.ForId(ActiveWeaponId);
    hand-=MagazineOfferWorld()-weapon.TransformPoint(From(def.Offer)*def.ReloadScale);
   }else if(phase==ReloadPhase.HeldMagazine)hand-=MagazineWorldOffset();
   else if(phase==ReloadPhase.NeedsRack && ActiveWeaponId!="akm"){
    var def=SourceRifleDefinition.ForId(ActiveWeaponId);
    if(def!=null)hand-=ChargingGripPosition-weapon.TransformPoint(From(def.ChargingPoint(primaryHand==0))*LogicalReloadScale);
   }
   if(ActiveWeaponId!="akm")return weapon.InverseTransformPoint(hand)/LogicalReloadScale;
   var model=weaponModels[selectedWeapon];
   if(phase==ReloadPhase.NeedsRack)
    return model.InverseTransformPoint(hand)-model.InverseTransformPoint(AkmChargeHome())+From(SourceRifleDefinition.Akm.Charging);
   if(phase==ReloadPhase.HeldMagazine)return model.InverseTransformPoint(hand);
   return weapon.InverseTransformPoint(hand)/LogicalReloadScale;
  }
  public bool ReloadClaimsHand(int hand){
   // Source never takes an existing climb/objective claim, nor reserves an
   // offhand merely because a gun is waiting for reload somewhere else.
   if(!Ready||!HasWeapon||holstered||presentationSuppressed||gameplayPaused||!hadFocus||Health<=0||!isActiveAndEnabled||hand!=SupportHand||!HandAvailable(hand)||IsDual||IsMelee||DualSingleActive)return false;
   if(haveInputSnapshot&&lastInput.Hand(hand).Grip>.2f&&ReloadHandOccupied)return true;
   var handPosition=HandTransform(hand).position;
   if(IsM60&&M60Ready)return m60View.ClaimsReloadGrip(round.M60.Stage,primaryHand==0,handPosition);
   var point=To(SourceReloadLocal(handPosition,round.ActiveSnapshot.Phase));
   if(IsSmaw){
    if(smawView==null||!smawView.Ready)return false;var phase=round.ActiveSnapshot.Phase;
    if(phase!=ReloadPhase.NeedsMagazine&&phase!=ReloadPhase.HeldMagazine)return false;
    var center=To(weapon.InverseTransformPoint(phase==ReloadPhase.NeedsMagazine?smawView.ReloadOfferPosition:smawView.ReloadInsertionPosition)/LogicalReloadScale);
    if(WeaponHandling.SourceRifleReach(point,center,.18f,LogicalReloadScale))return true;
    return phase==ReloadPhase.NeedsMagazine&&WeaponHandling.SourceRifleReach(point,new Ashfall.Core.Float3(center.X,center.Y,center.Z-.06f/LogicalReloadScale),.18f,LogicalReloadScale);
   }
   var state=round.ActiveSnapshot;
   if(IsDt11&&Dt11Ready&&state.Phase==ReloadPhase.NeedsRack)point=To(dt11View.CloseInputLocal(HandTransform(hand).position,state.BoltTravel));
   return R23ReloadGripRules.InZone(ActiveWeaponId,state,point,primaryHand==0,IsM60?round.M60.Stage:R24M60Stage.Ready);
  }
 }
}
#endif
