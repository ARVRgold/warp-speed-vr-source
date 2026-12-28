#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.Collections.Generic;using System.IO;using System.Security.Cryptography;
using Ashfall.Core;using Ashfall.Modules.Player;using Ashfall.Integration.Playable;using Ashfall.Integration.Playable.Explosives;using Ashfall.Integration.Playable.HandsWeapons;using Ashfall.Integration.Playable.UI;using Ashfall.Integration.Playable.World;using Ashfall.Integration.Playable.World.Loot;
using UnityEngine;
namespace Ashfall.Editor.Playable {
 // 0.2.0 (B5): the sparse archive candidate went with the archive maps. This now checks the shipped Loot/caches.json shape
 // (version 1, no archive rows) and the live cache path on a forge map: gameplay.json sites -> native floor placement ->
 // mixed six-item recipe -> real weapon/grenade owners on activation. No synthetic sites, collision, Health or inventory.
 public sealed class R24SparseWorldSmoke {
  public const string Candidate="forge:sodium-knot";
  [Serializable]sealed class Receipt {public bool success,nativeExecuted,headsetVerified=false,shapeChecked,positiveExercised,refused,cleanupRestored;public string candidate=Candidate,error="",refusal="",placement="";public int cacheRows,authored,total,rejected,targetIndex=-1,weapons,grenades;public List<string> notes=new List<string>();public List<Vector3> siteSample=new List<Vector3>();}
  [Serializable]sealed class CacheShape {public int version=0;public CacheRow[] maps=null;}[Serializable]sealed class CacheRow {public string mapId="";}
  Receipt receipt;R23PlayableLoop loop;Saved saved;float deadline,exerciseEnd;
  public bool Passed{get;private set;}public string Json{get;private set;}
  static Float3 Up(Float3 p,float y){return new Float3(p.X,p.Y+y,p.Z);}static Vector3 V(Float3 p){return new Vector3(p.X,p.Y,p.Z);}static bool Near(Float3 a,Float3 b){return(V(a)-V(b)).sqrMagnitude<.002f*.002f;}
  static void Need(bool value,string why){if(!value)throw new InvalidOperationException(why);}void Note(string value){receipt.notes.Add(value);Debug.Log("R24 SPARSE WORLD "+value);}void Refuse(string why){receipt.refused=true;receipt.refusal=why;Note("REFUSED positive coverage: "+why);}
  void Bound(){Need(Time.realtimeSinceStartup<deadline,"Sparse native helper exceeded120s including cleanup");}void Pump(){if(loop!=null)loop.SmokeUiUpdate();Physics.SyncTransforms();}
  public IEnumerator Run(R23PlayableLoop actualRoot){
   receipt=new Receipt();loop=actualRoot;
   if(loop==null||!loop.Ready||UnityEngine.XR.XRSettings.isDeviceActive){Refuse("Actual ready XR-disabled Root required");Finish();yield break;}
   receipt.nativeExecuted=true;
   if(loop.MatchActive||loop.ActualMatchRules!=null||loop.UI.SelectedMatchRules!=null||loop.Gameplay.Health<=0){Refuse("Actual live Explore/healthy actor precondition required; no mode or Health forced");Finish();yield break;}
   saved=new Saved(loop);deadline=Time.realtimeSinceStartup+120;exerciseEnd=deadline-40;
   try{
    loop.ManualSmoke=true;loop.ExternalProbePump=true;loop.Rig.enabled=false;loop.Gameplay.ExternalInputPump=true;loop.Calibration.SuppressPersistence=true;loop.Rig.SmokeTrackedHands(new HandSample{Tracked=true},new HandSample{Tracked=true});
    var work=Drive(Exercise());while(work.MoveNext())yield return work.Current;
    var cleanup=Drive(Cleanup());while(cleanup.MoveNext())yield return cleanup.Current;
   }
   finally{try{if(loop!=null&&loop.Ready)loop.ReturnToLobby();}catch(Exception e){receipt.error+=" Final lobby: "+e;}saved.Restore(loop);Finish();}
  }
  IEnumerator Drive(IEnumerator work){var stack=new Stack<IEnumerator>();stack.Push(work);try{while(stack.Count>0){bool moved=false;object value=null;try{Bound();moved=stack.Peek().MoveNext();if(moved)value=stack.Peek().Current;}catch(Exception e){receipt.error+=e.ToString();Note("FAIL "+e);yield break;}if(!moved){var done=stack.Pop()as IDisposable;if(done!=null)done.Dispose();continue;}var nested=value as IEnumerator;if(nested!=null)stack.Push(nested);else yield return value;}}finally{while(stack.Count>0){var done=stack.Pop()as IDisposable;if(done!=null)done.Dispose();}}}
  IEnumerator Exercise(){
   var shape=JsonUtility.FromJson<CacheShape>(File.ReadAllText(Application.streamingAssetsPath+"/PlayableR23/Loot/caches.json"));
   Need(shape!=null&&shape.version==1&&shape.maps!=null,"Shipped Loot/caches.json is not a version-1 cache table");
   foreach(var row in shape.maps)Need(row!=null&&!String.IsNullOrEmpty(row.mapId)&&!row.mapId.StartsWith("archive:",StringComparison.Ordinal),"Shipped Loot/caches.json still carries an archive row: "+(row==null?"null":row.mapId));
   receipt.cacheRows=shape.maps.Length;receipt.shapeChecked=true;Note("Loot/caches.json shape: version1 rows="+receipt.cacheRows+" archiveRows=0");
   var gameplay=R27ForgeCatalog.Gameplay(Candidate);Need(gameplay!=null&&gameplay.Caches.Length>0,"Forge candidate gameplay.json caches unavailable");receipt.authored=gameplay.Caches.Length;
   loop.ReturnToLobby();Need(loop.UI.SetSelectedMap(Candidate),"Forge candidate unavailable in current catalog");loop.UI.OpenSpawnChoice();Need(loop.UI.ConfirmMapSpawn(true),"Actual Explore GAME SPAWN callback refused");
   while(Time.realtimeSinceStartup<exerciseEnd&&loop.Failure==null&&(!loop.Ready||loop.Map.MapId!=Candidate||loop.UI.Page!=R23UiPage.Playing)){Pump();yield return null;}
   Note("AFTER actual UI Explore load: map="+loop.Map.MapId+" ready="+loop.Ready+" failure="+loop.Failure);
   Need(loop.Ready&&loop.Map.MapId==Candidate&&!loop.MatchActive&&loop.ActualMatchRules==null,"Actual forge Explore load failed");
   while(Time.realtimeSinceStartup<exerciseEnd&&loop.WorldLoot.Failure==null&&(loop.WorldLoot.PreparationPending||loop.WorldLoot.PreparedMapId!=Candidate)){Pump();yield return null;}
   Note("BEFORE native layout asserts: pending="+loop.WorldLoot.PreparationPending+" lootFailure="+loop.WorldLoot.Failure+" mode="+loop.WorldLoot.PlacementMode+" validated/rejected/authored="+loop.WorldLoot.ValidatedSites+"/"+loop.WorldLoot.RejectedSites+"/"+receipt.authored);
   Need(!loop.WorldLoot.PreparationPending&&loop.WorldLoot.Failure==null&&loop.WorldLoot.PreparedMapId==Candidate,"Actual forge cache preparation failed");
   var sites=loop.WorldLoot.CacheSitePositions;receipt.total=sites.Length;receipt.rejected=loop.WorldLoot.RejectedSites;receipt.placement=loop.WorldLoot.PlacementMode;for(int i=0;i<sites.Length&&i<8;i++)receipt.siteSample.Add(sites[i]);
   Need(receipt.placement=="source-exported-cache-sites"&&sites.Length>0&&sites.Length+receipt.rejected==receipt.authored,"Forge cache sites did not come from gameplay.json");
   int target=-1;float farthest=-1;for(int i=0;i<sites.Length;i++){bool gun=false,grenade=false;foreach(var draw in R24MixedLootRecipe.Cache(Candidate,i)){gun|=draw.Category==R24CacheCategory.Gun;grenade|=draw.Category==R24CacheCategory.Grenade;}if(!gun||!grenade)continue;float distance=(sites[i]-loop.Rig.transform.position).sqrMagnitude;if(distance>farthest){target=i;farthest=distance;}}
   if(target<0){Refuse("No forge cache site draws both a gun and a grenade; no recipe substitution forced");yield break;}receipt.targetIndex=target;
   int owners=0;foreach(var draw in R24MixedLootRecipe.Cache(Candidate,target))if(draw.Category!=R24CacheCategory.Heal)owners++;
   Vector3 targetWorld=sites[target],floorWorld=targetWorld-Vector3.up*.63f;
   Note("BEFORE actual cache activation via Rig: index="+target+" site="+targetWorld+" owners="+owners+" activated="+loop.WorldLoot.ActivatedSites);
   loop.Rig.SetSpawn(floorWorld,floorWorld+Vector3.forward);loop.Calibration.NotifyRootPoseReset();Physics.SyncTransforms();
   float activationEnd=Mathf.Min(exerciseEnd,Time.realtimeSinceStartup+8);
   while(Time.realtimeSinceStartup<activationEnd&&CountAt(targetWorld)<owners){Pump();yield return null;}
   Note("BEFORE genuine owner dispatch asserts: near="+CountAt(targetWorld)+" activated="+loop.WorldLoot.ActivatedSites+" unsupported="+loop.WorldLoot.UnsupportedDraws);
   Need(CountAt(targetWorld)>=owners,"Actual forge cache site did not register its weapon/grenade owner instances");receipt.positiveExercised=true;VerifyOwners(target,targetWorld);
  }
  int CountAt(Vector3 target){int count=0;foreach(var id in loop.WorldLoot.WorldInstanceActionIds){string instance;Vector3 center,at;Quaternion q;if(loop.Gameplay.TryReadWorldWeapon(id,out instance,out center,out at,out q)&&(at-target).sqrMagnitude<4)count++;}foreach(var id in loop.WorldLoot.WorldGrenadeInstanceIds){Vector3 at;Quaternion q;bool owned;if(loop.Explosives.TryReadWorldItem(id,out at,out q,out owned)&&!owned&&(at-target).sqrMagnitude<4)count++;}return count;}
  void VerifyOwners(int site,Vector3 target){
   var draws=R24MixedLootRecipe.Cache(Candidate,site);var matched=new HashSet<int>();int extras=0;
   foreach(var id in loop.WorldLoot.WorldInstanceActionIds){string native;Vector3 center,at;Quaternion q;if(!loop.Gameplay.TryReadWorldWeapon(id,out native,out center,out at,out q)||(at-target).sqrMagnitude>=4)continue;R23WeaponInstanceInfo info;Need(loop.Gameplay.TryReadWeaponInstance(id,out info)&&info.InstanceId==native,"Real forge cache firearm native identity missing");int catalog=R23WeaponPickupRules.CatalogIndex(info.ProfileId),slot=-1;for(int i=0;i<draws.Length;i++)if((draws[i].Category==R24CacheCategory.Gun||draws[i].Category==R24CacheCategory.Melee)&&draws[i].Catalog==catalog&&!matched.Contains(i)){slot=i;break;}var state=loop.Gameplay.ReadWeaponState(id);Note("BEFORE weapon owner check: "+id+" profile="+info.ProfileId+" catalog="+catalog+" slot="+slot+" stars="+info.Stars+" loaded="+state.Loaded+" capacity="+info.Capacity+" phase="+state.Phase);if(slot<0){extras++;continue;}Need(state.Loaded==info.Capacity&&state.Phase==Ashfall.Modules.WeaponHandling.ReloadPhase.Ready,"Forge cache firearm native entitlement mismatch");matched.Add(slot);receipt.weapons++;}
   foreach(var id in loop.WorldLoot.WorldGrenadeInstanceIds){Vector3 at;Quaternion q;bool owned;if(!loop.Explosives.TryReadWorldItem(id,out at,out q,out owned)||(at-target).sqrMagnitude>=4)continue;R23GrenadeItemState item;Need(loop.Explosives.TryReadItem(id,out item),"Real forge cache grenade owner missing");int slot=-1;for(int i=0;i<draws.Length;i++)if(draws[i].Category==R24CacheCategory.Grenade&&R23LootRecipe.GrenadeKind(draws[i].Catalog)==item.Kind&&!matched.Contains(i)){slot=i;break;}Note("BEFORE grenade owner check: "+id+" kind="+item.Kind+" slot="+slot+" stars="+item.Stars+" owned/spent="+item.Owned+"/"+item.Spent);if(slot<0){extras++;continue;}Need(!item.Owned&&!item.Spent,"Forge cache grenade finite custody mismatch");matched.Add(slot);receipt.grenades++;}
   int owners=0;for(int i=0;i<draws.Length;i++)if(draws[i].Category!=R24CacheCategory.Heal)owners++;Note("Owner match: matched="+matched.Count+"/"+owners+" nearbyFromOtherSites="+extras);
   Need(matched.Count==owners&&receipt.weapons>0&&receipt.grenades>0,"Actual forge cache lacks its full firearm and grenade dispatch");
  }
  IEnumerator Cleanup(){
   Note("BEFORE actual source cleanup: restore="+saved.Map);loop.ReturnToLobby();if(loop.Map.MapId!=saved.Map){loop.SelectMap(saved.Map,false);while(Time.realtimeSinceStartup<deadline&&loop.Failure==null&&(!loop.Ready||loop.Map.MapId!=saved.Map)){Pump();yield return null;}}
   Need(loop.Ready&&loop.Map.MapId==saved.Map,"Original actual map could not be restored within finite cleanup");loop.ReturnToLobby();if(saved.SelectedMap!=null)Need(loop.UI.SetSelectedMap(saved.SelectedMap),"Original pending map selection unavailable");receipt.cleanupRestored=loop.Lobby.Visible&&!loop.MatchActive;Note("AFTER cleanup: actual map="+loop.Map.MapId+" lobby="+loop.Lobby.Visible);
  }
  void Finish(){Passed=receipt.nativeExecuted&&receipt.shapeChecked&&receipt.positiveExercised&&!receipt.refused&&receipt.error.Length==0&&receipt.cleanupRestored&&receipt.weapons>0&&receipt.grenades>0;receipt.success=Passed;Json=JsonUtility.ToJson(receipt,true);Debug.Log("R24 SPARSE WORLD TERMINAL "+Json);}
  sealed class Saved {public readonly string Map,SelectedMap;readonly bool manual,external,rig,pump,persist;readonly HandSample left,right;public Saved(R23PlayableLoop l){Map=l.Map.MapId;SelectedMap=l.UI.SelectedMapId;manual=l.ManualSmoke;external=l.ExternalProbePump;rig=l.Rig.enabled;pump=l.Gameplay.ExternalInputPump;persist=l.Calibration.SuppressPersistence;left=l.Rig.LeftInput;right=l.Rig.RightInput;}public void Restore(R23PlayableLoop l){if(l==null)return;l.ManualSmoke=manual;l.ExternalProbePump=external;l.Rig.enabled=rig;l.Gameplay.ExternalInputPump=pump;l.Calibration.SuppressPersistence=persist;l.Rig.SmokeTrackedHands(left,right);}}
 }
}
#endif
