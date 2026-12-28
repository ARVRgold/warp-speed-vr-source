using System;using Ashfall.Core;using Ashfall.Modules.HealthStates;
namespace Ashfall.Integration.Playable.HandsWeapons {
 public sealed partial class R23RoundState {
  sealed class LocalMatchHealthWorld:IHealthWorld {readonly R23RoundState owner;internal LocalMatchHealthWorld(R23RoundState value){owner=value;}public double Now{get{return owner.localMatchClock;}}public bool InMatch{get{return owner.localMatchHealth&&!owner.localMatchConfiguring&&!owner.resettingPractice;}}public bool TeamChangesAllowed{get{return false;}}public bool TryGetPose(string id,out RescuePose pose){return owner.TryGetPose(id,out pose);}}
  bool localMatchHealth,localMatchConfiguring;double localMatchClock;float localMatchDamage=1;bool localMatchRespawn;
  public bool LocalMatchHealthConfigured{get{return localMatchHealth||PlayerHealthViewBound;}}public bool LocalMatchAlive{get{var state=PlayerHealthState;return state!=null&&state.Life==LifeState.Alive&&state.Health>0;}}
  public void ConfigureLocalMatchHealth(string mode,int teams,int team,int reviveHealth,int reviveShield,double protection,double downedSeconds,double respawnDelay,double clock,float damageMultiplier){if((mode!="revive"&&mode!="respawn"&&mode!="waves")||teams<0||teams>8||(teams==0?team!=-1:team<0||team>=teams)||reviveHealth<1||reviveHealth>HealthService.MaxHealth||reviveShield<0||reviveShield>HealthService.MaxShield||double.IsNaN(clock)||double.IsInfinity(clock)||clock<0||float.IsNaN(damageMultiplier)||float.IsInfinity(damageMultiplier)||damageMultiplier<0||damageMultiplier>1000)throw new ArgumentException("Actual local source match health rules required");if(PlayerHealthViewBound)throw new InvalidOperationException("Unbind authoritative Health before local configuration");localMatchClock=clock;localMatchDamage=damageMultiplier;localMatchRespawn=mode=="respawn"||mode=="waves";localMatchHealth=true;localMatchConfiguring=true;health=new HealthService("r23-player",0,teams,localMatchRespawn,this,new LocalMatchHealthWorld(this),query,downedSeconds,respawnDelay,protection,reviveHealth,reviveShield);try{if(!health.Register(Command(),"player",team,false).Accepted)throw new InvalidOperationException("Actual local player health registration failed");var p=health.Read("player");if(!health.Spawn(Command(),"player",p.Revision,HealthService.MaxHealth,HealthService.MaxShield).Accepted)throw new InvalidOperationException("Actual starting health/protection refused");int npcTeam=teams==0?-1:teams>1?(team+1)%teams:team;foreach(var id in targets)if(!health.Register(Command(),id,npcTeam,false).Accepted)throw new InvalidOperationException("Existing practice Health actor refused");}finally{localMatchConfiguring=false;}health.DrainTransitions();SuspendActiveWeapon();}
  public void AdvanceLocalMatchHealth(double clock){if(PlayerHealthViewBound||!localMatchHealth)return;if(double.IsNaN(clock)||double.IsInfinity(clock)||clock<localMatchClock)throw new ArgumentOutOfRangeException("clock");localMatchClock=clock;health.Advance(Command());health.DrainTransitions();}
  public bool ApplyLocalMatchDamage(float amount,bool direct,string cause){if(playerHealthView!=null)return playerHealthView.ApplyDamage(amount,direct,cause);if(!localMatchHealth||!LocalMatchAlive||float.IsNaN(amount)||float.IsInfinity(amount)||amount<=0)return false;if(cause!="zone")amount*=localMatchDamage;if(amount<=0)return false;var before=health.Read("player");float shield=direct?0:Math.Min(before.Shield,amount),loss=Math.Min(before.Health,amount-shield);var command=Command();var result=health.ApplyDamage(command,command.CommandId,"player",before.Revision,loss,shield,true);health.DrainTransitions();return result.Result.Accepted&&(result.Snapshot.Health<before.Health||result.Snapshot.Shield<before.Shield);}
  string localRescuer; Float3 rescuerBody,rescuedBody;
  internal bool TryBotRescue(int index,int team,Float3 from,Float3 to)
  {
   if(PlayerHealthViewBound||!localMatchHealth||index<0||index>=12||!from.IsFinite||!to.IsFinite)return false;
   var target=health.Read("player");if(target==null||team<0||target.Team!=team||target.Life!=LifeState.Downed)return false;
   string id="local-rescuer/"+index;
   if(health.Read(id)==null&&!health.Register(Command(),id,team,false).Accepted)return false;
   localRescuer=id;rescuerBody=from;rescuedBody=to;
   try { var c=new CommandContext("r23-player",id,"bot-revive/"+(++sequence),sequence,0,true);
    return health.ReviveNearby(c,"player",target.Revision).Accepted;
   }finally{localRescuer=null;}
  }
  public bool ApplyLocalMatchFall(){if(playerHealthView!=null)return playerHealthView.ApplyFall();if(!localMatchHealth)return false;var before=health.Read("player");var result=health.ApplyMatchFallDeath(Command(),"player",before.Revision);health.DrainTransitions();return result.Accepted;}
  public bool TryRespawnLocalMatch(){if(PlayerHealthViewBound||!localMatchHealth||!localMatchRespawn)return false;var before=health.Read("player");if(before.Life!=LifeState.Dead||localMatchClock<before.RespawnAt)return false;var r=health.Spawn(Command(),"player",before.Revision,HealthService.MaxHealth,HealthService.MaxShield);health.DrainTransitions();return r.Accepted;}
  // Fresh exploration-map life without resetting weapon owners, ammo or inventories.
  public bool RequestSelfKill(){if(PlayerHealthViewBound||health==null)return false;var player=health.Read("player");if(player==null)return false;var result=health.RequestSelfKill(Command(),"player",player.Revision);health.DrainTransitions();return result.Accepted;}
  public bool ResetMapVitals(){
   if(PlayerHealthViewBound||localMatchHealth||retiredRound||health==null)return false;
   var before=health.Read("player");if(before==null)return false;
   bool previous=resettingPractice;resettingPractice=true;
   try{var result=health.Spawn(Command(),"player",before.Revision,100,100);health.DrainTransitions();return result.Accepted;}
   finally{resettingPractice=previous;}
  }
  public void EndLocalMatchHealth(){if(PlayerHealthViewBound||!localMatchHealth)return;localMatchHealth=false;health=new HealthService("r23-player",0,0,false,this,this,query,60,5,0);health.Register(Command(),"player",-1,false);foreach(var id in targets)health.Register(Command(),id,-1,false);health.DrainTransitions();SetLocalMatchInfiniteAmmo(false);}
  public void SetLocalMatchInfiniteAmmo(bool enabled){foreach(var pair in reserves){var policy=pair.Value as R24MatchAmmoReserve;if(policy!=null)policy.SetInfinite(enabled);}}
  public int ReadStoredAmmoReserveFamily(string family){Ashfall.Modules.WeaponHandling.IRevisionedAmmoReserve value;if(!reserves.TryGetValue(family,out value))return 0;var policy=value as R24MatchAmmoReserve;return policy==null?value.Available:policy.StoredAvailable;}
 }
}
