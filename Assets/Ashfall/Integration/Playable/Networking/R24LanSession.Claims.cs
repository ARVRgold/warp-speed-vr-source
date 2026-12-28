#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking {
 public sealed partial class R24LanSession {
  sealed class PendingClaim {internal string Kind,Local,Canonical,Value;internal int Hand,Spawn;internal long Epoch,Command;internal double Until,Next;}
  readonly List<string> completedClaims=new List<string>();
  readonly Dictionary<string,PendingClaim> pendingClaims=new Dictionary<string,PendingClaim>();
  void TrackClaim(string kind,string local,string canonical,string value,int hand){
   R24LanSpawn spawn;var lobby=peer.Lobby;
   if(root.LanCatalogPickup||lobby.State!=R24LanLobbyState.Connected||!lobby.TryReadSpawn(lobby.OwnActor,out spawn))return;
   StartPickupPreview(kind,local,hand);
   pendingClaims[kind+"/"+canonical]=new PendingClaim{Command=lobby.CommandSequence,Kind=kind,Local=local,Canonical=canonical,Value=value,Hand=hand,Spawn=spawn.Revision,Epoch=lobby.Epoch,Until=Time.realtimeSinceStartupAsDouble+3};
  }
  // The local grip presents immediately. Only the host's row completes the slot/hand transaction.
  void SyncClaims(){
   SyncPickupPreviews();
   if(peer==null||root==null||!root.Ready||pendingClaims.Count==0)return;
   var done=completedClaims;done.Clear();var lobby=peer.Lobby;double now=Time.realtimeSinceStartupAsDouble;
   foreach(var pair in pendingClaims){
    var p=pair.Value;R24LanSpawn spawn;
    bool refused=lobby.WasPickupRefused(p.Command);
    if(refused||!Pickup6Claimable(p.Kind,p.Local)||now>p.Until||p.Epoch!=lobby.Epoch||!lobby.TryReadSpawn(lobby.OwnActor,out spawn)||spawn.Revision!=p.Spawn){
     // Suppress retries of a denied grip, retaining the watch for a late grant already in flight.
     PickupWatch watch;if(refused&&p.Kind=="weapon"&&pickupWatches.TryGetValue(p.Canonical,out watch))watch.Next=now+ClaimWindow;
     done.Add(pair.Key);continue;
    }
    bool owns;R24LanLootState weapon;R24LanFoodState food;R24LanGrenadeState grenade;
    if(p.Kind=="weapon")owns=lobby.TryReadLoot(p.Canonical,out weapon)&&weapon.Owner==lobby.OwnActor;
    else if(p.Kind=="grenade")owns=lobby.TryReadGrenade(p.Canonical,out grenade)&&grenade.Owner==lobby.OwnActor&&!grenade.Spent;
    else owns=lobby.TryReadFood(p.Canonical,out food)&&food.Owner==lobby.OwnActor&&!food.Consumed;
    if(!owns||now<p.Next)continue;p.Next=now+.1;
    if(!root.LanClaimHandHeld(p.Hand)&&!root.Pickup6GripRecent(p.Hand))continue;
    if(root.CompleteLanCatalogPickup(p.Local,p.Kind=="food"?"item":"weapon",p.Value,p.Hand,worldClaim:true)){done.Add(pair.Key);root.UI.SetLoadoutStatus("COLLECTED");}
   }
   foreach(string id in done){var p=pendingClaims[id];EndClaimPickupPreview(p.Hand,p.Local);pendingClaims.Remove(id);}done.Clear();
  }
 }
}
#endif
