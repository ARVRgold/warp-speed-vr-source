using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.HealthStates;using Ashfall.Integration.Playable.Explosives;using Ashfall.Integration.Playable.HandsWeapons;
namespace Ashfall.Integration.Playable.Networking {
 // gl40 CALLIOPE on the LAN host (campaign/speed/weapons/gl40/LOG.md). An accepted shot (ApplyShotCore: custody, ammo,
 // cadence, origin) launches a host projectile of kind "gl40" instead of a bullet flight. The host steps it with the
 // shared R27Gl40Round at 50 Hz: members' head/chest/hip spheres and vehicle hulls burst it at once; the map, sky
 // blockers and build panels bounce it once. The burst is the SMAW's BlastProjectile (falloff by R23GrenadeBlast kind
 // "gl40", self damage, build damage, full damage to vehicle hulls). Rows carry Active=true once the round has bounced.
 public sealed partial class R24LanLobby {
  readonly Dictionary<string,R27Gl40Round> gl40Rounds=new Dictionary<string,R27Gl40Round>(StringComparer.Ordinal);
  void LaunchGl40(string actor,R24LanShot shot,R24LanBallisticProfile gun,int stars,bool blocked){
   long id=gameCommandSequence;if(actor!=OwnActor){bool foundPeer=false;foreach(var peer in peers.Values)if(peer.Actor==actor){id=peer.LastGameCommand;foundPeer=true;break;}if(!foundPeer)id=checked(++gameCommandSequence);}
   id=Math.Max(1,id);double start=Math.Max(clock.Now-.2,Math.Min(clock.Now,shot.Time));
   var rays=shot.Directions;if(rays.Length==0)return;var direction=Normalize(rays[0]);
   // The shot sound (and muzzle flash) on every peer; R26RemoteShotPresentation draws no streak for gl40.
   BroadcastRemoteVolley(actor,shot,blocked?new Float3[0]:new[]{direction},id,start);
   if(blocked||projectileWorld==null||projectiles.Count>=64)return;
   if(gl40Rounds.Count>0){List<string> stale=null;foreach(string key in gl40Rounds.Keys)if(!projectiles.ContainsKey(key))(stale??(stale=new List<string>())).Add(key);if(stale!=null)foreach(string key in stale)gl40Rounds.Remove(key);}
   LaunchProjectile(actor,R27Gl40Round.Kind,shot.Origin,R23WeaponPoseMath.Scale(direction,R27Gl40Round.Speed),gun.Damage(stars,false,0));
   string pid="projectile/"+projectileIds.ToString(System.Globalization.CultureInfo.InvariantCulture);Projectile p;
   if(projectiles.TryGetValue(pid,out p))gl40Rounds[pid]=new R27Gl40Round(pid,p.At,p.Velocity);
  }
  // Returns true when the round burst this tick (the caller publishes the ended row).
  bool TickGl40(Projectile p,double elapsed,out bool bounced){
   bounced=false;R27Gl40Round round;if(!gl40Rounds.TryGetValue(p.Id,out round)){round=new R27Gl40Round(p.Id,p.At,p.Velocity);gl40Rounds[p.Id]=round;}
   while(elapsed>.000001&&!round.Ended){float dt=(float)Math.Min(R27Gl40Round.Step,elapsed);elapsed-=dt;
    var e=round.Advance(dt,delegate(Float3 from,Float3 to,out float distance,out Float3 normal){return SweepGl40(p,round,from,to,out distance,out normal);});
    if(e==R27Gl40Event.Bounce)bounced=true;}
   p.At=round.Position;p.Velocity=round.Velocity;p.Age=round.Age;
   if(!round.Ended)return false;
   gl40Rounds.Remove(p.Id);BlastProjectile(p,new R23GrenadeBlast(p.Id,R27Gl40Round.Kind,0,round.Position,R27Gl40Round.Radius,p.Power,true));return true;
  }
  bool Gl40Bounced(Projectile p){R27Gl40Round round;return p!=null&&p.Kind==R27Gl40Round.Kind&&gl40Rounds.TryGetValue(p.Id,out round)&&round.Bounced;}
  R27Gl40Contact SweepGl40(Projectile p,R27Gl40Round round,Float3 from,Float3 to,out float distance,out Float3 normal){
   bool hit=SweepProjectile(from,to,out distance,out normal,null);var contact=hit?R27Gl40Contact.World:R27Gl40Contact.None;
   float range=(float)Math.Sqrt(Distance2(from,to));if(range<=1e-6f)return contact;var direction=Normalize(Sub(to,from));
   // A vehicle hull is a body for the round: it bursts there (the heavy hit class), never bounces.
   float hull=distance;Float3 hullNormal=normal;if(SweepVehicleProjectile(from,direction,range,R23GrenadeMath.CollisionRadius,ref hull,ref hullNormal,null)){distance=hull;normal=hullNormal;contact=R27Gl40Contact.Body;}
   // Players: the same accepted head/chest/hip volumes as SMAW rockets and hitscan (the shooter excluded, as for the SMAW).
   foreach(var member in sessions.CaptureMembers()){
    if(member.ActorId==p.Actor)continue;R24LanRawTrackingSample raw;var health=hostHealth.Read(member.CanonicalActorId);if(health==null||health.Life!=LifeState.Alive||!Fresh(member.ActorId,clock.Now,out raw))continue;
    var head=raw.Pose.Head.Position;float body=Math.Min(ProjectileSphereRay(from,direction,head,.205f),Math.Min(ProjectileSphereRay(from,direction,new Float3(head.X,head.Y-.45f,head.Z),.325f),ProjectileSphereRay(from,direction,new Float3(head.X,head.Y-.92f,head.Z),.305f)));
    if(body<=distance&&body<=range){distance=body;normal=Sub(from,head);contact=R27Gl40Contact.Body;}
   }
   return contact;
  }
 }
}
