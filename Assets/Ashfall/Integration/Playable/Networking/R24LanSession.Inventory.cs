#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.Networking {
 public sealed partial class R24LanSession {
  double nextStarterSync;
  internal void SyncStarterItems()
  {
   var lobby=Lobby;var map=lobby==null?null:lobby.SelectedMap;
   if(map==null||map.SourceRules==null||map.SourceRules.Loadout!="custom"||!root.Ready||!root.Gameplay.PlayerHealthViewBound||
      !RetainsLocalInventory(map.SourceRules.RetainInventory)||UnityEngine.Time.unscaledTimeAsDouble<nextStarterSync)return;
   nextStarterSync=UnityEngine.Time.unscaledTimeAsDouble+.15;
   var health=root.Gameplay.LocalMatchHealth;if(health==null||health.Life!=Ashfall.Modules.HealthStates.LifeState.Alive)return;
   foreach(string kind in map.SourceRules.StartingExtras){
    string id=R24LanLobby.StarterId(lobby.OwnActor,lobby.Epoch,health.Deaths,kind);
    R24LanFoodState food;R24LanGrenadeState grenade;
    if(lobby.TryReadFood(id,out food)&&food.Owner==lobby.OwnActor&&!food.Consumed){root.Consumables.StoreStarter(id,kind);
     for(int copy=1;copy<Speed.SpeedStartingLoadout.StarterCopies(kind);copy++){string copyId=Speed.SpeedStartingLoadout.StarterCopyId(id,copy);if(lobby.TryReadFood(copyId,out food)&&food.Owner==lobby.OwnActor&&!food.Consumed)root.Consumables.StoreStarter(copyId,kind);}}
    else if(lobby.TryReadGrenade(id,out grenade)&&grenade.Owner==lobby.OwnActor&&!grenade.Spent)root.StoreStarterGrenade(LocalSharedGrenade(grenade),kind);
   }
  }
  string inventorySession,inventoryMap;long inventoryEpoch=-1,inventoryDeathEpoch=-1;
  internal void ObserveInventoryLife(long epoch,bool dead){inventoryDeathEpoch=dead?epoch:-1;}
  public bool RetainsLocalInventory(bool retain){if(peer==null)return false;var lobby=peer.Lobby;var map=lobby.SelectedMap;
   return map!=null&&R26InventorySlots.RetainsLocal(true,lobby.SessionId,lobby.MapId,inventorySession,inventoryMap)
    &&(inventoryEpoch==lobby.Epoch||retain&&map.Rules!=null&&map.Round>1&&inventoryEpoch==lobby.Epoch-1&&inventoryDeathEpoch!=inventoryEpoch);}
  internal void RestoreRespawnLoadout(Match.R24PlayableMatchRules rules){
   ResetPickupState();ResetConsumableDrops();pendingClaims.Clear();pendingCatalog.Clear();lootRequests.Clear();
   foreach(int index in rules.StartingCatalog)lootAliases.Remove(R24LanLoadout.Profile(index));
   root.ResetRespawnLoadout(rules);
  }
  public bool PrepareLocalInventory(int[] startingCatalog,bool retain){if(peer==null||root==null||root.Gameplay==null)return false;var lobby=peer.Lobby;if(RetainsLocalInventory(retain)){inventoryEpoch=lobby.Epoch;return true;}
   root.ResetLanLoadoutInput(lobby.SelectedMap.Rules==null);
   if(!root.Gameplay.ConfigureLocalMatchLoadout(startingCatalog))return false;root.SetStartingCapacity(lobby.SelectedMap.SourceRules);inventoryEpoch=lobby.Epoch;inventorySession=lobby.SessionId;inventoryMap=lobby.MapId;lootAliases.Clear();return true;
  }
 }
}
#endif
