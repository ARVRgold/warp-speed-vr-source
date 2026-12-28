#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Match;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    // HOSTSET per-frame owners, driven by R26HostSettingsDriver. In a room the host lobby applies regen
    // (R26LanLobby.HostSettings.cs) and grants the starting capacity (resources state); offline this
    // partial does both for the local player.
    public sealed partial class R23PlayableLoop
    {
        long hostSettingsGrantEpoch=-1,hostSettingsGrantLife=-1;int hostSettingsGrantRound=-1;
        float hostSettingsRegenClock,hostSettingsLastHealth=-1,hostSettingsLastShield=-1;double hostSettingsLastDamage;
        internal void ApplyHostSettingsRename(string name)
        {
            var lobby=LanSession==null?null:LanSession.Lobby;
            if(lobby!=null)lobby.RequestRename(name);
        }
        string checkpointItemMask;
        internal void TickHostSettings(float dt)
        {
            var lobby=LanSession==null?null:LanSession.Lobby;
            var mask=R26HostSettings.Rules.ItemsOff;
            if(checkpointItemMask!=mask){bool changed=checkpointItemMask!=null||mask!="0";checkpointItemMask=mask;if(changed&&sourcePickupLayoutPrepared)EnsureCheckpointPickups(true);}
            if(lobby!=null){LanSession.SyncStarterItems();lobby.TickHostSettings();LanSession.SyncRemoteNames();return;}
            var rules=ActualMatchRules;var health=Gameplay==null?null:Gameplay.LocalMatchHealth;
            if(rules==null||!MatchActive||health==null||health.Life!=LifeState.Alive){hostSettingsLastHealth=hostSettingsLastShield=-1;hostSettingsRegenClock=0;return;}
            // Starting backpacks: once per life (match epoch, round, health life generation).
            if(hostSettingsGrantEpoch!=MatchEpoch||hostSettingsGrantRound!=MatchRound||hostSettingsGrantLife!=health.LifeGeneration)
            {
                hostSettingsGrantEpoch=MatchEpoch;hostSettingsGrantRound=MatchRound;hostSettingsGrantLife=health.LifeGeneration;
                if(inventoryCapacity<rules.StartingCapacity){inventoryCapacity=rules.StartingCapacity;RefreshSlotBudget();RefreshLoadout();}
                hostSettingsLastDamage=Time.timeAsDouble;
            }
            // Regen: damage (health or shield went down) restarts the delay; then rate x 1 s, once per second.
            double now=Time.timeAsDouble;
            if(hostSettingsLastHealth>=0&&(health.Health<hostSettingsLastHealth-.001f||health.Shield<hostSettingsLastShield-.001f))hostSettingsLastDamage=now;
            hostSettingsLastHealth=health.Health;hostSettingsLastShield=health.Shield;
            if(rules.HealthRegen<=0&&rules.ShieldRegen<=0)return;
            hostSettingsRegenClock+=dt;if(hostSettingsRegenClock<1)return;hostSettingsRegenClock=0;
            if(now-hostSettingsLastDamage<R24PlayableMatchRules.RegenDelay)return;
            float hp=Mathf.Min(rules.HealthRegen,100-health.Health),shield=Mathf.Min(rules.ShieldRegen,100-health.Shield);
            if(hp<=0&&shield<=0)return;
            if(Gameplay.ApplyPlayerGain(Mathf.Max(0,hp),Mathf.Max(0,shield))){var after=Gameplay.LocalMatchHealth;if(after!=null){hostSettingsLastHealth=after.Health;hostSettingsLastShield=after.Shield;}}
        }
    }
}
#endif
