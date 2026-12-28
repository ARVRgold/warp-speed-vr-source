#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.HandsWeapons;

namespace Ashfall.Integration.Playable.HandsWeapons {
 public sealed partial class R23HandsWeapons {
  internal Transform Pickup7HeldArt(int hand){return HasWeapon&&PrimaryHand==hand?weapon:HasWeapon&&secondaryWeapon!=null?secondaryModel:null;}
  internal Transform Pickup7Art(string id,out Vector3 offset){
   offset=Vector3.zero;WorldWeapon ground;
   if(!droppedWeapons.TryGetValue(id,out ground)||!ground.Visible)return null;
   int index=Array.IndexOf(weaponIds,ResolveWeaponProfile(id));if(index<0)return null;
   if(ground.Visual==null)PresentWorldVisual(id,ground);
   offset=-(R23TrackedGripPose.LocalRotation*R26WeaponSkins.HeldGripOffset(weaponIds[index],modelScales[index]));return ground.Visual;
  }
 }
}
namespace Ashfall.Integration.Playable.Explosives {
 public sealed partial class R23VRExplosives {
  internal Transform Pickup7Art(string id){Item item;return id!=null&&items.TryGetValue(id,out item)&&item.View!=null?item.View.transform:null;}
 }
}
namespace Ashfall.Integration.Playable.Consumables {
 public sealed partial class R23VRConsumables {
  internal Transform Pickup7Art(string id,out Vector3 offset){
   WorldItem item;offset=Vector3.zero;if(id==null||!items.TryGetValue(id,out item)||item.View==null)return null;
   offset=R23TrackedGripPose.LocalRotation*assets[item.Kind].Offset;return item.View.transform;
  }
 }
}
namespace Ashfall.Integration.Playable.Networking {
 public sealed partial class R24LanSession {
  // Only render meshes are borrowed. The original item keeps its identity, target geometry,
  // collision, inventory slot and interaction state until the host settles the transaction.
  sealed class PickupPreview {
   internal string Local,Marker;
   internal int ClaimHand;
   internal Transform Art;
   internal double Until;
   internal readonly List<Renderer> Hidden=new List<Renderer>();
   internal void Hide(Transform source){
    if(source==null)return;
    foreach(var r in source.GetComponentsInChildren<Renderer>())if(!r.forceRenderingOff){r.forceRenderingOff=true;Hidden.Add(r);}
   }
   internal void Release(){
    if(Art!=null){Art.gameObject.SetActive(false);Destroy(Art.gameObject);}
    foreach(var r in Hidden)if(r!=null)r.forceRenderingOff=false;
   }
  }
  readonly PickupPreview[] pickupPreviews=new PickupPreview[2];
  void StartPickupPreview(string kind,string local,int claimHand){
   int hand=root.LanPickupReceivingHand(kind,local,claimHand);
   if(!(hand==0?root.Rig.LeftInput:root.Rig.RightInput).Tracked)return;
   var prior=pickupPreviews[hand];if(prior!=null&&prior.Local==local){prior.ClaimHand=claimHand;return;}
   EndPickupPreview(hand,null);EndPickupPreview(1-hand,local);
   Vector3 offset;Transform source;
   if(kind=="weapon")source=root.Gameplay.Pickup7Art(local,out offset);
   else if(kind=="grenade"){source=root.Explosives.Pickup7Art(local);offset=R23TrackedGripPose.LocalRotation*new Vector3(0,-.015f,.03f);}
   else source=root.Consumables.Pickup7Art(local,out offset);
   if(source==null)return;
   V052FarGun.Show(source);
   var art=new GameObject("Pending pickup "+local.Replace('/','_')).transform;
   art.SetParent(hand==0?root.Rig.Left:root.Rig.Right,false);
   art.localRotation=R23TrackedGripPose.LocalRotation;art.localPosition=offset;art.localScale=source.lossyScale;
   foreach(var renderer in source.GetComponentsInChildren<MeshRenderer>()){
    if(!renderer.enabled||renderer.name=="Source rarity rim"||renderer.GetComponent<TextMesh>()!=null)continue;
    var filter=renderer.GetComponent<MeshFilter>();if(filter==null||filter.sharedMesh==null)continue;
    var piece=new GameObject(renderer.name);piece.layer=renderer.gameObject.layer;
    var pose=source.worldToLocalMatrix*renderer.transform.localToWorldMatrix;var tr=piece.transform;
    tr.SetParent(art,false);tr.localPosition=pose.GetColumn(3);tr.localRotation=pose.rotation;tr.localScale=pose.lossyScale;
    piece.AddComponent<MeshFilter>().sharedMesh=filter.sharedMesh;piece.AddComponent<MeshRenderer>().sharedMaterials=renderer.sharedMaterials;
   }
   if(art.childCount==0){Destroy(art.gameObject);return;}
   var preview=new PickupPreview{Local=local,ClaimHand=claimHand,Marker=(kind=="food"?"consumable":kind)+"/"+local,Art=art,Until=Time.realtimeSinceStartupAsDouble+3};
   pickupPreviews[hand]=preview;preview.Hide(source);preview.Hide(root.Gameplay.Pickup7HeldArt(root.LanPreviewReplacesOnlyHand(kind,local)?hand:root.Gameplay.PrimaryHand));
   preview.Hide(root.Explosives.Pickup7Art(root.Explosives.HeldId));
   preview.Hide(root.Consumables.Pickup7Art(root.Consumables.HeldId,out offset));
  }
  internal bool PickupPreviewHides(string marker){return pickupPreviews[0]!=null&&pickupPreviews[0].Marker==marker||pickupPreviews[1]!=null&&pickupPreviews[1].Marker==marker;}
  void EndPickupPreview(int hand,string local){
   var p=pickupPreviews[hand];if(p==null||local!=null&&p.Local!=local)return;
   pickupPreviews[hand]=null;p.Release();
  }
  void EndClaimPickupPreview(int claimHand,string local){
   for(int hand=0;hand<2;hand++){
    var preview=pickupPreviews[hand];
    if(preview!=null&&preview.ClaimHand==claimHand&&preview.Local==local)EndPickupPreview(hand,local);
   }
  }
  void ClearPickupPreviews(){EndPickupPreview(0,null);EndPickupPreview(1,null);}
  void SyncPickupPreviews(){
   for(int hand=0;hand<2;hand++){
    var p=pickupPreviews[hand];if(p==null)continue;
    if(root==null||!root.Ready||!root.Rig.SessionFocused||hand!=root.LanPickupReceivingHand(p.Marker.StartsWith("weapon/",System.StringComparison.Ordinal)?"weapon":p.Marker.StartsWith("grenade/",System.StringComparison.Ordinal)?"grenade":null,p.Local,p.ClaimHand)||!(hand==0?root.Rig.LeftInput:root.Rig.RightInput).Tracked||!(p.ClaimHand==0?root.Rig.LeftInput:root.Rig.RightInput).Tracked||!root.LanPickupActorReady||Time.realtimeSinceStartupAsDouble>p.Until){EndPickupPreview(hand,null);continue;}
    if(heldSwap!=null&&heldSwap.Hand==p.ClaimHand&&heldSwap.Local==p.Local)continue;
    bool pending=false;foreach(var claim in pendingClaims.Values)if(claim.Local==p.Local&&claim.Hand==p.ClaimHand){pending=true;break;}
    if(!pending)EndPickupPreview(hand,null);
   }
  }
 }
}
#endif
