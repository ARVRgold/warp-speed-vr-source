#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;using Ashfall.Integration.Playable.Consumables;using Ashfall.Integration.Playable.Explosives;using Ashfall.Integration.Playable.PickupHints;using UnityEngine;
namespace Ashfall.Integration.Playable {
 // PICKUP6 (playtest 2026-11-19, author as guest).
 // - The reaching hand selects the target. The configured weapon hand receives it.
 // - A full inventory preserves a full stack of the incoming kind and drops the most recently held other slot.
 // - A guest's drop is host-confirmed, so its make-room only queues the drop. The ordered command lane carries it
 //   ahead of the claim, which the host then grants; the queued drop counts as room made.
 // - Markers: the rings come from the same per-hand eligibility the grip uses (both hands, a held grenade only
 //   reserves its own hand), and a cached ring is dropped the moment its item is owned, hidden or gone.
 public sealed partial class R23PlayableLoop {
  string p6PendingVictim;float p6PendingAt;readonly float[] p6GripAt={-9,-9};
  readonly List<string> p6RecentlyHeld=new List<string>();
  string p6LastGun,p6LastFood,p6LastGrenade;
  readonly R23PickupHintTarget[] p6Hints=new R23PickupHintTarget[2];
  internal int WorldPickupHand{get{return UI.Settings.DominantHand;}}
  // Evidence counter: make-room drops of a new victim (a guest's receipt-time re-drop of the pending victim is not counted).
  internal int Pickup6FreshRoomDrops{get;private set;}
  void Pickup6Track(){
   Pickup6RememberHeld();
   float now=Time.realtimeSinceStartup;
   for(int hand=0;hand<2;hand++)if(LanClaimHandHeld(hand))p6GripAt[hand]=now;}
  void ClearHeldItemsForWeaponPickup(string id){
   if(Consumables.HeldId==null&&(Explosives==null||Explosives.HeldId==null)&&!PairedWeapon(id))return;
   Consumables.Stow();if(Explosives!=null)Explosives.Stow();Gameplay.UpdateInputAvailability(AvailabilityFrame());}
  // A guest's grant can land after a quick grip was released; the host completes the same grip at once.
  internal bool Pickup6GripRecent(int hand){return (hand==0||hand==1)&&Time.realtimeSinceStartup-p6GripAt[hand]<1f;}
  bool Pickup6Owned(string key){if(key==null||key.Length<3)return false;string id=key.Substring(2);if(key[0]=='w')return Gameplay.OwnsWeapon(id);if(key[0]=='g'){if(Explosives==null)return false;foreach(var item in Explosives.OwnedItems)if(item.Id==id)return true;return false;}foreach(var item in Consumables.OwnedItems)if(item.Id==id)return true;return false;}
  void PlayOfflinePickupCue(){TraceDualPickup();
   Pickup6RememberHeld();
   if(LanSession==null||LanSession.Lobby==null)Supplies.PlayPickupCue();}
  void Pickup6RememberHeld(){
   if(Gameplay==null||Consumables==null)return;
   Pickup6Remember(ref p6LastGun,Gameplay.HasWeapon?Gameplay.ActiveWeaponActionId:null,"w:");
   Pickup6Remember(ref p6LastFood,Consumables.HeldId,"f:");
   Pickup6Remember(ref p6LastGrenade,Explosives==null?null:Explosives.HeldId,"g:");}
  void Pickup6Remember(ref string previous,string id,string category){
   if(previous==id)return;previous=id;if(id==null)return;
   string key=category+id;
   p6RecentlyHeld.Remove(key);p6RecentlyHeld.RemoveAll(owned=>!Pickup6Owned(owned));p6RecentlyHeld.Add(key);}
  bool Pickup6FullGrenadeStack(string kind){
   if(Explosives==null)return false;
   int slots=0;foreach(var item in Explosives.OwnedItems)if(item.Kind==kind){
    int slot=1<<item.Slot;if((slots&slot)!=0)return true;slots|=slot;}
   return false;}
  bool Pickup6SameGrenade(string key,string kind){
   R23GrenadeItemState item;
   return key!=null&&key[0]=='g'&&Explosives.TryReadItem(key.Substring(2),out item)&&item.Kind==kind;}
  string Pickup6Victim(string incoming=null,bool explosive=false){
   if(explosive&&Pickup6FullGrenadeStack(incoming)){
    Pickup6RememberHeld();
    for(int i=p6RecentlyHeld.Count-1;i>=0;i--){
     string key=p6RecentlyHeld[i];if(!Pickup6SameGrenade(key,incoming)&&Pickup6Owned(key))return key;}
    // A starting kit can contain items that have never been held.
    foreach(string id in Gameplay.OwnedWeaponActionIds)return "w:"+id;
    foreach(var food in Consumables.OwnedItems)return "f:"+food.Id;
    foreach(var grenade in Explosives.OwnedItems)if(grenade.Kind!=incoming)return "g:"+grenade.Id;
    return null;
   }
   if(Explosives!=null&&Explosives.HeldId!=null)return "g:"+Explosives.HeldId;
   if(Consumables.HeldId!=null)return "f:"+Consumables.HeldId;
   return "w:"+DualRoomVictim(incoming);}
  // One slot leaves through the normal drop path (shared drop on LAN), at the normal drop placement.
  bool Pickup6DropForRoom(string key){
   if(key==null||key.Length<3)return false;string id=key.Substring(2);if(key!=p6PendingVictim)Pickup6FreshRoomDrops++;
   if(Debug.isDebugBuild){var trace=new System.Diagnostics.StackTrace(1,false);string from="";for(int i=0;i<trace.FrameCount&&i<4;i++){var m=trace.GetFrame(i).GetMethod();from+=(m==null?"?":m.Name)+"<";}Debug.Log("ASHFALL pickup6: room drop "+key+" via "+from+" pending="+(p6PendingVictim??"none"));}
   if(key[0]=='g'){
    if(Explosives==null)return false;int slot=-1;foreach(var item in Explosives.OwnedItems)if(item.Id==id)slot=item.Slot;if(slot<0)return false;
    var members=new List<R23OwnedGrenade>();foreach(var item in Explosives.OwnedItems)if(item.Slot==slot)members.Add(item);var positions=new Vector3[members.Count];var rotations=new Quaternion[members.Count];
    for(int i=0;i<members.Count;i++){Bounds bounds;if(!Explosives.GetDropBounds(members[i].Id,out bounds)||!R23WorldItemPlacement.TryDrop(Rig.Head.transform,Rig.transform,bounds,out positions[i],out rotations[i]))return false;}
    return Explosives.DropSlot(slot,positions,rotations);}
   if(key[0]=='f'){
    int slot=-1;foreach(var item in Consumables.OwnedItems)if(item.Id==id)slot=item.Slot;if(slot<0)return false;
    var members=new List<R23OwnedConsumable>();foreach(var item in Consumables.OwnedItems)if(item.Slot==slot)members.Add(item);var positions=new Vector3[members.Count];var rotations=new Quaternion[members.Count];
    for(int i=0;i<members.Count;i++)if(!R23WorldItemPlacement.TryDrop(Rig.Head.transform,Rig.transform,Consumables.GetDropBounds(members[i].Id),out positions[i],out rotations[i]))return false;
    return Consumables.DropSlot(slot,positions,rotations);}
   Bounds b;Vector3 position;Quaternion rotation;
   return Gameplay.OwnsWeapon(id)&&Gameplay.TryGetWeaponBounds(id,out b)&&R23WorldItemPlacement.TryDrop(Rig.Head.transform,Rig.transform,b,out position,out rotation)&&Gameplay.DropOwned(id,position,rotation);}
  // Make room before the LAN claim. The host frees the slot synchronously; a guest's drop is queued on the ordered
  // command lane ahead of the claim. Nothing is dropped unless the wanted item is still free to claim.
  bool Pickup6MakeRoom(string local,string incoming,bool weapon,bool explosive){
   if(LanSession!=null&&!LanSession.Pickup6Claimable(weapon?"weapon":explosive?"grenade":"food",local))return false;
   return Pickup6RoomOrQueue(incoming,weapon,explosive);}
  // Shared by every make-room on the claim path (the session's weapon claim too): one queued guest drop per grip.
  internal bool Pickup6RoomOrQueue(string incoming,bool weapon,bool explosive){
   if(Pickup6RoomPending())return !explosive||!Pickup6FullGrenadeStack(incoming)||!Pickup6SameGrenade(p6PendingVictim,incoming);
   long before=LanSession==null?0:LanSession.Pickup6CommandSequence;string victim=Pickup6Victim(incoming,explosive);
   if(MakeRoomForPickup(incoming,weapon,explosive))return true;
   if(LanSession==null||!LanSession.Pickup6GuestQueuedSince(before))return false;p6PendingVictim=victim;p6PendingAt=Time.realtimeSinceStartup;return true;}
  // A guest drop queued for room is still awaiting the host: the same grip must not queue a second one (it would be throttled and refused).
  internal bool Pickup6RoomPending(){return p6PendingVictim!=null&&Time.realtimeSinceStartup-p6PendingAt<1.5f&&Pickup6Owned(p6PendingVictim);}
  // The rings reuse this frame's grip-target reads (weapon, grenade, supply per hand) instead of scanning the world again.
  sealed class P6Aim{internal int Frame=-1;internal bool Found;internal string Id;internal Vector3 Center;internal float Score;}
  readonly P6Aim[] p6Aims={new P6Aim(),new P6Aim(),new P6Aim(),new P6Aim(),new P6Aim(),new P6Aim()};
  bool Pickup6Aim(int kind,int hand,bool found,string id,Vector3 center,float score){var a=p6Aims[kind*2+hand];a.Frame=Time.frameCount;a.Found=found;a.Id=id;a.Center=center;a.Score=score;return found;}
  bool Pickup6Aimed(int kind,int hand,out string id,out Vector3 center,out float score){
   var a=p6Aims[kind*2+hand];if(a.Frame==Time.frameCount){id=a.Id;center=a.Center;score=a.Score;return a.Found;}
   if(kind==0)return Gameplay.TryReadAimedWorldWeapon(hand,out id,out center,out score);if(kind==1&&Explosives!=null)return Explosives.TryReadAimedWorldItem(hand+1,out id,out center,out score);
   if(kind==2&&Supplies!=null)return Supplies.TryReadObjectiveGrip(hand+1,out id,out center,out score);id=null;center=Vector3.zero;score=0;return false;}
  void Pickup6SampleHints(bool enabled){for(int h=0;h<2;h++)p6Hints[h]=enabled&&Gameplay!=null&&Consumables!=null?PickupHint(h):default(R23PickupHintTarget);}
  // The ring shows only while its item exists, lies on the ground, is eligible here and is not held.
  R23PickupHintTarget Pickup6Hint(int hand){
   var target=p6Hints[hand];if(!target.Valid)return target;string id=target.Id;bool live=true;if(LanSession!=null&&LanSession.PickupPreviewHides(id))return default(R23PickupHintTarget);
   if(id.StartsWith("weapon/",System.StringComparison.Ordinal)){id=id.Substring(7);live=!Gameplay.OwnsWeapon(id)&&Gameplay.Pickup6Eligible(id)||Gameplay.Pickup6CarriedStarter(id);}
   else if(id.StartsWith("grenade/",System.StringComparison.Ordinal)){R23GrenadeItemState item;live=Explosives!=null&&Explosives.TryReadItem(id.Substring(8),out item)&&!item.Owned&&!item.Spent;}
   else if(id.StartsWith("consumable/",System.StringComparison.Ordinal)){var item=Consumables.InspectItem(id.Substring(11));live=item!=null&&!item.Removed&&item.Owner==null;}
   if(!live){p6Hints[hand]=default(R23PickupHintTarget);return p6Hints[hand];}return target;}
 }
}
#endif
