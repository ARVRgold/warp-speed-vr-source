using System;using Ashfall.Core;using Ashfall.Modules.HealthStates;using Ashfall.Modules.Sessions;
namespace Ashfall.Integration.Playable.Networking
{
    // Bound by the actual host map owner; no client-supplied origin/height flag.
    public interface IR26LanFallFrame
    {bool IsBelowFallFailsafe(string map,Float3 representedWorldFeet);}
    public sealed partial class R24LanLobby
    {
        public int WarmupRecoveries{get;private set;}public string LastWarmupRecoveryFailure{get;private set;}
        bool TryWarmupRecoveryPose(string actor,out R24LanRawTrackingSample sample)
        {
            sample=null;R24LanRawTrackingHistory history;R24LanSpawn placement;
            if(State!=R24LanLobbyState.Hosting||!rawTracking.TryGetValue(actor,out history)||history.Latest==null||!TryReadSpawn(actor,out placement)||history.Latest.Pose.SpawnRevision!=placement.Revision||!RawTrackingMapReady(actor,history.Latest.Pose.MapHash))return false;
            // Source net.poses retains the latest accepted current-revision root.
            // This is recovery observation only, never the fresh combat-read API.
            sample=history.Latest;return true;
        }
        const string SelfRespawnCommand="playable.self-respawn/1";
        public bool RequestSelfRespawn()
        {
            Check();R24LanHealthState health;if(!TryReadHealth(OwnActor,out health)||health.Life!=LifeState.Alive)return false;
            if(State==R24LanLobbyState.Hosting)return ApplySelfRespawn(OwnActor,health.SpawnRevision,health.LifeGeneration);
            if(State!=R24LanLobbyState.Connected)return false;
            using(var bytes=new System.IO.MemoryStream())using(var writer=new System.IO.BinaryWriter(bytes)){
                writer.Write(health.SpawnRevision);writer.Write(health.LifeGeneration);return QueueGameCommand(SelfRespawnCommand,bytes.ToArray());}
        }
        bool ApplySelfRespawn(string actor,int spawn,long generation)
        {
            if(!InventoryLive)return false;var member=sessions.Get(actor);
            if(member==null||!member.Loaded||!member.HasPosition||member.Life!=SessionLife.Alive||member.SpawnRevision!=spawn)return false;
            var health=hostHealth.Read(member.CanonicalActorId);if(health==null||!health.Connected||health.Life!=LifeState.Alive||health.LifeGeneration!=generation)return false;
            if(roundRules==null)return sessions.Stage==SessionStage.Lobby&&SpawnWorldReady()&&RecoverWarmupMember(actor,member.Team,true);
            if(!CombatLive||!hostHealth.RequestSelfKill(LifecycleContext(),health.Id,health.Revision).Accepted)return false;
            scoreDirty=true;SyncHostHealth();return true;
        }
        bool RecoverWarmupMember(string actor,int team,bool selfKill=false)
        {
            using(spawnWorld.Begin(MapId,actor,true)){
                var sites=spawnWorld.Sites(MapId,true);if(sites==null)return false;
                foreach(var site in sites){
                    if(site==null||site.CapsulePlatform||(site.Team!=-1&&site.Team!=team)||!spawnWorld.IsSafe(MapId,actor,site.Feet))continue;
                    var result=sessions.RecoverWarmupHealth(LifecycleContext(),actor,hostHealth,site,HealthService.MaxHealth,HealthService.MaxShield,clock.Now+1,selfKill);
                    if(result.Accepted){if(selfKill)scoreDirty=true;WarmupRecoveries++;LastWarmupRecoveryFailure=null;SyncHostHealth();return true;}LastWarmupRecoveryFailure=result.Reason;
                }
            }
            return false;
        }
        void TickWarmupRecovery()
        {
            var frame=spawnWorld.Bound as IR26LanFallFrame;
            if(State!=R24LanLobbyState.Hosting||hostHealth==null||frame==null||SelectedMap==null||SelectedMap.Rules!=null||!SelectedMap.Active||SelectedMap.Cancelled||sessions.Stage!=SessionStage.Lobby||!SpawnWorldReady())return;
            if(SelectedMap.SourceRules==null)return;
            foreach(var member in sessions.CaptureMembers()){
                R24LanRawTrackingSample accepted;var health=hostHealth.Read(member.CanonicalActorId);
                if(!member.Loaded||!member.HasPosition||member.Life!=SessionLife.Alive||health==null||!health.Connected||health.Life!=LifeState.Alive||!TryWarmupRecoveryPose(member.ActorId,out accepted)||!frame.IsBelowFallFailsafe(MapId,accepted.Pose.Root.Position))continue;
                RecoverWarmupMember(member.ActorId,member.Team);
            }
        }
    }
}
