#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.Networking {
 // PICKUP6: read-only claim preview and the guest's "drop queued" signal for the root's full-inventory make-room.
 public sealed partial class R24LanSession {
  // The same row checks the claims make before they send: the item exists, is mapped on a guest and is free or already ours.
  internal bool Pickup6Claimable(string kind,string local){
   if(peer==null||local==null)return true;var lobby=peer.Lobby;bool guest=lobby.State==R24LanLobbyState.Connected;
   if(kind=="grenade"){if(guest&&!grenadeAliases.ContainsKey(local))return false;R24LanGrenadeState g;return lobby.TryReadGrenade(CanonicalGrenade(local),out g)&&!g.Spent&&(g.Owner==""||g.Owner==lobby.OwnActor);}
   if(kind=="food"){R24LanFoodState f;return lobby.TryReadFood(local,out f)&&!f.Consumed&&(f.Owner==""||f.Owner==lobby.OwnActor);}
   if(guest&&!lootAliases.ContainsKey(local))return false;R24LanLootState w;return lobby.TryReadLoot(CanonicalLoot(local),out w)&&(w.Owner==""||w.Owner==lobby.OwnActor);}
  internal long Pickup6CommandSequence{get{return peer==null?0:peer.Lobby.CommandSequence;}}
  internal bool Pickup6GuestQueuedSince(long before){return peer!=null&&peer.Lobby.State==R24LanLobbyState.Connected&&peer.Lobby.CommandSequence!=before;}
 }
}
#endif
