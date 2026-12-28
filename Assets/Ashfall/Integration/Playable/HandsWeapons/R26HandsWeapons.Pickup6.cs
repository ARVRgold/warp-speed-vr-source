#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons {
 public sealed partial class R23HandsWeapons {
  // PICKUP6 evidence (read-only): every local world copy of one profile with its eligibility flag,
  // and the hidden copies that sit on top of an eligible one (a guest's own loot generation).
  internal void Pickup6WorldCopies(string profile,List<string> ids,List<Vector3> at,List<bool> visible){ids.Clear();at.Clear();visible.Clear();foreach(var pair in droppedWeapons){if(ResolveWeaponProfile(pair.Key)!=profile)continue;ids.Add(pair.Key);at.Add(pair.Value.Position);visible.Add(pair.Value.Visible);}}
  internal bool Pickup6Eligible(string id){WorldWeapon record;return id!=null&&droppedWeapons.TryGetValue(id,out record)&&record.Visible;}
  // The single-player starter prop is a pickup that is not a world copy.
  internal bool Pickup6CarriedStarter(string id){return starterPickup&&!holstered&&id==activeActionId&&weapon!=null&&weapon.gameObject.activeInHierarchy;}
  internal string Pickup6HiddenAudit{get{int hidden=0,stacked=0;foreach(var a in droppedWeapons){if(a.Value.Visible)continue;hidden++;foreach(var b in droppedWeapons)if(b.Value.Visible&&(b.Value.Position-a.Value.Position).sqrMagnitude<.09f){stacked++;break;}}return "worldCopies="+droppedWeapons.Count+" hidden="+hidden+" hiddenUnderEligible="+stacked;}}
 }
}
#endif
