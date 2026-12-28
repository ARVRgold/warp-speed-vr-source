#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using Ashfall.Integration.Playable.Match;
using Ashfall.Modules.HealthStates;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        long offlineKitSerial;
        internal bool LivingItemActor{get{
            if(Gameplay==null||Gameplay.Health<=0||MatchLocalGhost||Rig==null||Rig.SourceGhostMotion)return false;
            if(LanSession!=null&&LanSession.Lobby!=null){
                var lobby=LanSession.Lobby;Networking.R24LanHealthState state;
                return lobby.TryReadHealth(lobby.OwnActor,out state)&&state.Connected&&state.Life==LifeState.Alive;
            }
            return ActualLocalLife==LifeState.Alive;
        }}
        internal bool CanRequestPlayerRecovery{get{return Ready&&roundStarted&&!switchingMap&&!Lobby.Visible&&LivingItemActor&&(ActualMatchRules==null||MatchActive);}}
        internal bool RequestPlayerRecovery()
        {
            if(!CanRequestPlayerRecovery)return false;
            if(LanSession!=null&&LanSession.Lobby!=null)return LanSession.Lobby.RequestSelfRespawn();
            if(!Gameplay.RequestSelfKill())return false;
            if(ActualMatchRules!=null){PublishMatchLife(true);return true;}
            if(!Gameplay.ResetMapVitals())return false;
            ResetActorLifePresentation();Rig.SetSpawn(activeSpawn,Map.Bounds.center);Calibration.NotifyRootPoseReset();return true;
        }
        internal void SetStartingCapacity(R24PlayableMatchRules rules){inventoryCapacity=rules.StartingCapacity;RefreshSlotBudget();}
        bool ApplyOfflineStarterKit(R24PlayableMatchRules rules)
        {
            if(!Gameplay.ConfigureLocalMatchLoadout(rules.StartingCatalog))return false;
            SetStartingCapacity(rules);GrantOfflineStarterItems(rules);return true;
        }
        void GrantOfflineStarterItems(R24PlayableMatchRules rules)
        {
            foreach(string kind in rules.StartingExtras){
                string id="offline-kit/"+checked(++offlineKitSerial);
                bool grenade=Ashfall.Integration.Playable.Explosives.R23GrenadeState.ValidKind(kind);
                bool ok=grenade?StoreStarterGrenade(id,kind):Consumables.StoreStarter(id,kind);
                if(!ok)throw new InvalidOperationException("Cannot grant configured starting item "+kind);
                // Stackable food (soda, shaker) starts as a full stack of two in the same slot; extra copies are best effort.
                if(!grenade)for(int copy=1;copy<Speed.SpeedStartingLoadout.StarterCopies(kind);copy++)Consumables.StoreStarter(Speed.SpeedStartingLoadout.StarterCopyId(id,copy),kind);
                RefreshSlotBudget();
            }
        }
        internal bool StoreStarterGrenade(string id,string kind)
        {
            if(Explosives==null)return false;
            Ashfall.Integration.Playable.Explosives.R23GrenadeItemState item;
            if(!Explosives.TryReadItem(id,out item)&&!Explosives.SpawnStarter(id,kind,Rig.transform.position))return false;
            return item.Owned||Explosives.ReconcileNetworkItem(id,true,false);
        }
    }
}
#endif
