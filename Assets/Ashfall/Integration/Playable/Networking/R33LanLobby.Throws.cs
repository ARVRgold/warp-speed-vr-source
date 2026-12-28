using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.HealthStates;using Ashfall.Integration.Playable.HandsWeapons;
namespace Ashfall.Integration.Playable.Networking {
 // 0.4.0 SHIRT CANNON and RECORD SLINGER in a room. The host flies them (R33StageRound at 50 Hz) as projectiles of their own kind, so they travel
 // on the rows of rockets and grenades. A row with Active says that a blade sent the record back; an ended row without speed says it met somebody.
 // The shirt over somebody's eyes is a melee hit row of kind "shirt" to everybody: Point is the push, the time is the same everywhere.
 public sealed partial class R24LanLobby {
  internal const string ShirtRow="shirt";readonly Dictionary<string,double> shirtUntil=new Dictionary<string,double>(StringComparer.Ordinal);
  readonly Dictionary<string,R33StageRound> stageRounds=new Dictionary<string,R33StageRound>(StringComparer.Ordinal);
  /// <summary>Tests: shirts on heads, records sent back, ricochets.</summary>
  internal int ShirtsWorn{get;private set;}internal int RecordsBatted{get;private set;}internal int RecordBounces{get;private set;}
  void LaunchStage(string actor,R24LanShot shot,R24LanBallisticProfile gun,int stars,bool blocked){
   long id=gameCommandSequence;if(actor!=OwnActor){bool found=false;foreach(var peer in peers.Values)if(peer.Actor==actor){id=peer.LastGameCommand;found=true;break;}if(!found)id=checked(++gameCommandSequence);}
   var rays=shot.Directions;if(rays.Length==0)return;var way=Normalize(rays[0]);BroadcastRemoteVolley(actor,shot,blocked?new Float3[0]:new[]{way},Math.Max(1,id),Math.Max(clock.Now-.2,Math.Min(clock.Now,shot.Time)));
   if(blocked||projectileWorld==null||projectiles.Count>=64)return;
   if(stageRounds.Count>0){List<string> stale=null;foreach(string key in stageRounds.Keys)if(!projectiles.ContainsKey(key))(stale??(stale=new List<string>())).Add(key);if(stale!=null)foreach(string key in stale)stageRounds.Remove(key);}
   LaunchProjectile(actor,gun.Id,shot.Origin,R23WeaponPoseMath.Scale(way,R33StageRound.Speed(gun.Id)),gun.Damage(stars,false,0));
   string pid="projectile/"+projectileIds.ToString(System.Globalization.CultureInfo.InvariantCulture);Projectile p;if(projectiles.TryGetValue(pid,out p))stageRounds[pid]=new R33StageRound(pid,p.Kind,p.At,p.Velocity);
  }
  bool StageBatted(Projectile p){R33StageRound r;return p!=null&&stageRounds.TryGetValue(p.Id,out r)&&r.Batted>0;}
  /// <summary>True when it ended in this tick. turned: it came off a wall or a blade, so the row goes out at once.</summary>
  bool TickStage(Projectile p,double elapsed,out bool turned){
   turned=false;R33StageRound round;if(!stageRounds.TryGetValue(p.Id,out round)){round=new R33StageRound(p.Id,p.Kind,p.At,p.Velocity);stageRounds[p.Id]=round;}string struck=null;var e=R33StageEvent.None;
   while(elapsed>.000001&&!round.Ended){float dt=(float)Math.Min(R33StageRound.Step,elapsed);elapsed-=dt;var from=round.Position;
    e=round.Advance(dt,delegate(Float3 a,Float3 b,out float distance,out Float3 normal){return SweepStage(p,a,b,out distance,out normal,out struck);});
    if(e==R33StageEvent.Bounce){turned=true;RecordBounces++;}
    if(e!=R33StageEvent.Stick&&round.Kind==R33StageRound.Record&&BatStage(p,round,from)){turned=true;struck=null;e=R33StageEvent.None;}}
   p.At=round.Position;p.Velocity=round.Velocity;p.Age=round.Age;if(!round.Ended)return false;stageRounds.Remove(p.Id);
   if(e==R33StageEvent.Hit){p.Velocity=new Float3();if(struck!=null)StrikeStage(p,round,struck);}return true;
  }
  R27Gl40Contact SweepStage(Projectile p,Float3 from,Float3 to,out float distance,out Float3 normal,out string struck){
   struck=null;bool hit=SweepProjectile(from,to,out distance,out normal,null);var contact=hit?R27Gl40Contact.World:R27Gl40Contact.None;float range=(float)Math.Sqrt(Distance2(from,to));if(range<=1e-6f)return contact;var way=Normalize(Sub(to,from));
   // A hull is a wall for shirts and records.
   float hull=distance;Float3 hullNormal=normal;if(SweepVehicleProjectile(from,way,range,R33StageRound.Thin,ref hull,ref hullNormal,null)){distance=hull;normal=hullNormal;contact=R27Gl40Contact.World;}
   float girth=R33StageRound.Girth(p.Kind)-.03f;
   foreach(var member in sessions.CaptureMembers()){
    if(member.ActorId==p.Actor)continue;R24LanRawTrackingSample raw;var health=hostHealth.Read(member.CanonicalActorId);if(health==null||health.Life!=LifeState.Alive||!Fresh(member.ActorId,clock.Now,out raw))continue;
    var head=raw.Pose.Head.Position;float body=Math.Min(ProjectileSphereRay(from,way,head,.205f+girth),Math.Min(ProjectileSphereRay(from,way,new Float3(head.X,head.Y-.45f,head.Z),.325f+girth),ProjectileSphereRay(from,way,new Float3(head.X,head.Y-.92f,head.Z),.305f+girth)));
    if(body<=distance&&body<=range){distance=body;normal=Sub(from,head);contact=R27Gl40Contact.Body;struck=member.ActorId;}
   }
   return contact;
  }
  void StrikeStage(Projectile p,R33StageRound round,string target){
   if(!CombatLive)return;var push=round.Shove;StatsBefore(target);bool accepted=ApplyCombatDamageAt(p.Actor,target,round.Damage(p.Power),false,p.Team,1,p.LaunchAt,null,null);StatsAfter(p.Actor,target,p.Kind,p.Id.GetHashCode(),0,true,1,p.Team,accepted);
   if(!accepted||p.Kind!=R33StageRound.Shirt)return;
   // Hand 0: over the eyes and a push; 1: only the push (the last one has only just come off).
   double until;bool covers=!shirtUntil.TryGetValue(target,out until)||clock.Now>=until+R33StageRound.Rest;if(covers){ShirtsWorn++;shirtUntil[target]=clock.Now+R33StageRound.WearSeconds;}EmitMelee(p.Actor,target,ShirtRow,0,push,covers?0:1,0);
  }
  /// <summary>A blade that moves and meets the record sends it back to whoever threw it; from then on it is the blade's record.</summary>
  bool BatStage(Projectile p,R33StageRound round,Float3 from){
   if(bladeMotion.Count==0||!CombatLive)return false;var thrower=sessions.Get(p.Actor);double now=clock.Now;
   foreach(var pair in bladeMotion){
    if(pair.Key==p.Actor||now-pair.Value.At>.12||MeleeBlocked(pair.Key))continue;var m=pair.Value;float swing=(float)Math.Sqrt(Distance2(m.Velocity,new Float3()));if(swing<R33StageRound.BatSpeed||R33StageRound.Apart(m.A,m.B,from,round.Position)>R33StageRound.BatReach)continue;
    var own=sessions.Get(pair.Key);var h=own==null?null:hostHealth.Read(own.CanonicalActorId);if(h==null||h.Life!=LifeState.Alive||thrower!=null&&Allied(own,thrower,roundRules.Teams))continue;
    R24LanRawTrackingSample raw;var at=thrower!=null&&Fresh(p.Actor,now,out raw)?new Float3(raw.Pose.Head.Position.X,raw.Pose.Head.Position.Y-.4f,raw.Pose.Head.Position.Z):p.LaunchAt;
    round.Ended=false;round.Return(at);p.Actor=pair.Key;p.Team=own.Team;p.LaunchAt=round.Position;RecordsBatted++;return true;
   }
   return false;
  }
 }
}
