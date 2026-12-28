#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Integration.Playable.Match;using Ashfall.Integration.Playable.MatchZone;using Ashfall.Modules.Sessions;using Ashfall.Integration.Playable.Calibration;using Ashfall.Integration.Playable.TeamLaunch;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        internal sealed class SpawnParticipant
        {
            internal readonly string Actor;internal readonly int Team;internal readonly Float3? Current,Deployment;internal readonly bool Alive,Riding;
            internal SpawnParticipant(string actor,int team,Float3? current,Float3? deployment,bool alive,bool riding=false)
            {Actor=actor;Team=team;Current=current;Deployment=deployment;Alive=alive;Riding=riding;}
            internal Float3? Position{get{return Current??Deployment;}}
        }
        internal static bool TryLocalPlayerSite(R23PlayableLoop root,string actor,int index,int team,bool initial,List<SpawnParticipant> roster,out Float3 feet)
        {
            feet=new Float3();var map=root.Map.MapId;bool warmup=root.ActualMatchRules==null;
            if(map.StartsWith("archive:",StringComparison.Ordinal)&&!root.ArchiveWorldReady)return false;
            var world=new PlayerSpawnWorld(root,actor,index,team,root.ActualMatchRules,root.MatchRound,initial,!initial,!initial,roster,null);
            var sites=world.Sites(map,warmup,allowDeck:false);
            var rules=root.ActualMatchRules;
            var site=Session.ChoosePlayerSite(sites,map,false,!warmup&&rules.Mode=="revive"&&team>=0&&initial,team,
                delegate(Float3 at){return world.IsSafe(map,at);},delegate(Float3 at){
                    double score=1000;foreach(var m in roster)if(m.Actor!=actor&&m.Alive&&m.Position.HasValue&&(team<0||m.Team!=team))
                    {var delta=R26Distance(at,m.Position.Value);score=Math.Min(score,delta);}return score;});
            if(site==null)return false;feet=site.Feet;return true;
        }
        static double R26Distance(Float3 a,Float3 b){double x=(double)a.X-b.X,y=(double)a.Y-b.Y,z=(double)a.Z-b.Z;return Math.Sqrt(x*x+y*y+z*z);}
        sealed partial class RootSpawnWorld:IR24LanSpawnWorld
        {
            readonly R24LanSession owner;
            internal RootSpawnWorld(R24LanSession owner){this.owner=owner;}
            bool Ready(string map){return owner.peer!=null&&owner.root!=null&&owner.root.Ready&&owner.root.Map.IsLoaded&&owner.root.Map.MapId==map&&owner.peer.Lobby.SelectedMap!=null&&owner.root.Map.ManifestSha256==owner.peer.Lobby.SelectedMap.ManifestHash;}
            public bool ReadyForSpawn(string map,bool warmup)
            {return Ready(map)&&(!map.StartsWith("archive:",StringComparison.Ordinal)||owner.root.ArchiveWorldReady&&owner.root.ArchiveWorldMapId==map)&&owner.root.LaunchMapCatalog!=null&&owner.root.LaunchMapCatalog.Ready&&(warmup||owner.root.LanRoundBound&&owner.root.MatchActive&&owner.root.MatchRound==owner.peer.Lobby.SelectedMap.Round&&owner.root.LanRoundAssetsReady(owner.peer.Lobby.SelectedMap.Rules));}
            PlayerSpawnWorld ReadWorld(string actor)
            {
                var lobby=owner.peer.Lobby;var members=lobby.Members;var roster=new List<SpawnParticipant>(members.Length);int index=0,team=-1;
                for(int i=0;i<members.Length;i++)
                {
                    var m=members[i];if(m.Actor==actor){index=i;team=m.Team;}
                    R24LanSpawn spawn;R24LanRawTrackingSample raw;R24LanHealthState health;R24LanPodState ride;
                    Float3? deployed=lobby.TryReadSpawn(m.Actor,out spawn)?(Float3?)spawn.Feet:null;
                    Float3? current=lobby.TryReadRawTracking(m.Actor,lobby.EstimatedHostTime,out raw)?(Float3?)raw.Pose.Root.Position:null;
                    roster.Add(new SpawnParticipant(m.Actor,m.Team,current,deployed,!lobby.TryReadHealth(m.Actor,out health)||health.Life!=Ashfall.Modules.HealthStates.LifeState.Dead,lobby.TryReadPod(m.Actor,out ride)));
                }
                R24LanSpawn previous;bool placed=lobby.TryReadSpawn(actor,out previous);var auth=lobby.ReadAuthorityMember(actor);
                return new PlayerSpawnWorld(owner.root,actor,index,team,lobby.SelectedMap.Rules,lobby.SelectedMap.Round,!placed||previous.Deaths==0,placed,auth!=null&&auth.Life==SessionLife.Eliminated,roster,lobby.PodSpent);
            }
            public SpawnSite[] Sites(string map,bool warmup){string actor=owner.peer.Lobby.SpawnActorInFlight;return ReadyForSpawn(map,warmup)?ReadWorld(actor).Sites(map,warmup,!R24LanLobby.IsBotActor(actor)):new SpawnSite[0];}
            public bool IsSafe(string map,string actor,Float3 position){return Ready(map)&&ReadWorld(actor).IsSafe(map,position);}
        }
        sealed partial class PlayerSpawnWorld
        {
            readonly R23PlayableLoop root;readonly string actor;readonly int index,team,round;readonly R24PlayableMatchRules rules;
            readonly bool firstDeployment,alreadyPlaced,eliminated;readonly List<SpawnParticipant> roster;readonly Func<string,bool> spent;
            readonly Collider[] overlaps=new Collider[64];
            internal PlayerSpawnWorld(R23PlayableLoop root,string actor,int index,int team,R24PlayableMatchRules rules,int round,bool firstDeployment,bool alreadyPlaced,bool eliminated,List<SpawnParticipant> roster,Func<string,bool> spent)
            {this.root=root;this.actor=actor;this.index=index;this.team=team;this.rules=rules;this.round=round;this.firstDeployment=firstDeployment;this.alreadyPlaced=alreadyPlaced;this.eliminated=eliminated;this.roster=roster;this.spent=spent;}
            static Float3 F(Vector3 p){return new Float3(p.x,p.y,p.z);}static Vector3 V(Float3 p){return new Vector3(p.X,p.Y,p.Z);}
            bool Floor(Vector3 desired,out Vector3 feet)
            {feet=desired;RaycastHit hit;if(!Physics.Raycast(desired+Vector3.up*2,Vector3.down,out hit,6,1<<0,QueryTriggerInteraction.Ignore)||hit.normal.y<=.7f)return false;feet=hit.point+Vector3.up*.12f;return true;}
            internal SpawnSite[] Sites(string map,bool warmup,bool allowDeck=true)
            {
                var sites=new List<SpawnSite>();bool archive=map.StartsWith("archive:",StringComparison.Ordinal);Vector3 origin=warmup?root.Map.WarmupSpawn:root.Map.GameSpawn;
                if(warmup)return WarmupSites(map,archive,origin);
                var authored=BuilderSites(map,false);if(authored.Count>0){if(rules!=null&&rules.Teams==0){var picked=PickDispersedFfaSite(map,authored);if(picked!=null)return new[]{picked};}return authored.ToArray();}
                if(allowDeck&&firstDeployment&&R26MapPodPolicy.UsesPods(map)&&root.TeamLaunch!=null&&root.TeamLaunch.Eligible&&root.TeamLaunch.Runtime.Layout!=null){
                    var layout=root.TeamLaunch.Runtime.Layout;var assignments=new List<R24LaunchAssignment>();
                    foreach(var member in roster){
                        if(member.Riding||member.Team<0||!member.Deployment.HasValue)continue;
                        var at=member.Deployment.Value;int platform=layout.PlatformAt(at);if(platform<0)continue;
                        var local=layout.Station(platform).Local(at);int slot=Mathf.RoundToInt(local.X/3.6f+5.5f);
                        if(slot>=0&&slot<R24LaunchLayout.Slots)assignments.Add(new R24LaunchAssignment(member.Actor,layout.PodId(platform,slot),member.Team,slot,at,platform));
                    }
                    if(team>=0){var assigned=layout.Assign(actor,team,assignments,spent);if(assigned!=null)sites.Add(new SpawnSite("deck:"+team,assigned.Spawn,team,false,true));}return sites.ToArray();
                }else if(!archive){var forged=ForgeSites(map);if(forged!=null)return forged;
                    R24LaunchMapInfo frame;if(!root.LaunchMapCatalog.TryRead(map,out frame))return new SpawnSite[0];
                    if(rules!=null&&rules.Teams==0){
                        var dispersed=BuiltinFfaSites(map,frame);
                        var picked=PickDispersedFfaSite(map,dispersed);
                        if(picked!=null)return new[]{picked};
                    }
                    for(int i=0;i<R24LanLobby.Capacity;i++){
                        Vector3 desired=map=="cyber_bird"?root.Map.transform.TransformPoint(V(R24LanSpawnCoordinates.CyberArena(frame.RepresentedOriginUnity,i))):V(R24LanSpawnCoordinates.BuiltinArena(F(origin),i));RaycastHit hit;
                        if(Physics.Raycast(desired+Vector3.up*20,Vector3.down,out hit,50,1<<0,QueryTriggerInteraction.Ignore)&&hit.normal.y>=.65f)sites.Add(new SpawnSite("arena:"+i,F(hit.point+Vector3.up*.2f),-1,false,false));
                    }
                }
                if(archive){
                    var neighbours=new List<R24LanSpawnNeighbour>();
                    foreach(var member in roster){Float3 source;if(member.Position.HasValue&&root.TryArchiveWorldToSource(V(member.Position.Value),out source))neighbours.Add(new R24LanSpawnNeighbour(member.Actor,member.Team,source));}
                    if(rules==null)return new SpawnSite[0];
                    var choice=R24LanSourceSpawnSelection.Archive(root.ArchiveWorldInfo,root.ArchiveWorldPlan,new ArchiveQueries(root),actor,index,team,rules.Teams,firstDeployment&&!BoxedFfaRespawn(),neighbours,SpawnZone(),delegate(int count){return UnityEngine.Random.Range(0,count);},delegate(Float3 local){Vector3 world;return root.TryArchiveSourceToWorld(local,out world)&&IsSafe(map,F(world));},round);
                    Vector3 accepted;if(choice.Validated&&root.TryArchiveSourceToWorld(choice.Position,out accepted))sites.Add(new SpawnSite("archive:source-selected",F(accepted),-1,true,false));return sites.ToArray();
                }
                if(sites.Count==0)sites.Add(new SpawnSite("prepared:game",F(origin),-1,false,false));return MatchSides(sites);
            }
            List<SpawnSite> BuiltinFfaSites(string map,R24LaunchMapInfo frame)
            {
                var result=new List<SpawnSite>();
                bool boxed=R26MapPodPolicy.InteriorSpawn(map,frame.SourceSha256);
                var reviewed=R26MapPodPolicy.ReviewedSpawns(map,frame.SourceSha256);
                for(int i=0;i<reviewed.Length;i++)
                {
                    var p=reviewed[i];
                    Vector3 worldPos=root.Map.transform.TransformPoint(new Vector3(p.X,p.Y,-p.Z));
                    RaycastHit hit;
                    if(boxed)
                    {
                        if(Physics.Raycast(worldPos+Vector3.up*1.2f,Vector3.down,out hit,2.6f,1<<0,QueryTriggerInteraction.Ignore)&&hit.normal.y>=.65f&&Mathf.Abs(hit.point.y-worldPos.y)<=1.2f)
                            result.Add(new SpawnSite("ffa:"+i,F(hit.point+Vector3.up*.18f),-1,true,false));
                    }
                    else
                    {
                        if(Physics.Raycast(worldPos+Vector3.up*20,Vector3.down,out hit,50,1<<0,QueryTriggerInteraction.Ignore)&&hit.normal.y>=.65f)
                            result.Add(new SpawnSite("ffa:"+i,F(hit.point+Vector3.up*.2f),-1,false,false));
                    }
                }
                if(!boxed&&result.Count<24)
                {
                    float minX=frame.CatalogMinX,maxX=frame.CatalogMaxX,minZ=frame.CatalogMinZ,maxZ=frame.CatalogMaxZ;
                    float insetX=(maxX-minX)*.08f,insetZ=(maxZ-minZ)*.08f;
                    if(maxX-minX>4&&maxZ-minZ>4)
                    {
                        for(int gz=0;gz<9;gz++)for(int gx=0;gx<9;gx++)
                        {
                            float sx=Mathf.Lerp(minX+insetX,maxX-insetX,(gx+.5f)/9f),sz=Mathf.Lerp(minZ+insetZ,maxZ-insetZ,(gz+.5f)/9f);
                            Vector3 worldPos=root.Map.transform.TransformPoint(V(frame.RepresentedOriginUnity)+new Vector3(sx,0,-sz));
                            RaycastHit hit;
                            if(Physics.Raycast(worldPos+Vector3.up*60,Vector3.down,out hit,140,1<<0,QueryTriggerInteraction.Ignore)&&hit.normal.y>=.65f)
                                result.Add(new SpawnSite("ffa:grid:"+gx+":"+gz,F(hit.point+Vector3.up*.2f),-1,false,false));
                        }
                    }
                }
                return result;
            }
            SpawnSite PickDispersedFfaSite(string map,List<SpawnSite> candidates)
            {
                if(candidates==null||candidates.Count==0)return null;
                var valid=new List<SpawnSite>();var scores=new List<double>();double bestScore=double.NegativeInfinity;
                for(int i=0;i<candidates.Count;i++)
                {
                    var site=candidates[i];
                    if(site==null||!site.Feet.IsFinite||!IsSafe(map,site.Feet))continue;
                    double score=1000;
                    foreach(var m in roster)if(m.Actor!=actor&&m.Alive&&m.Position.HasValue)
                        score=Math.Min(score,R26Distance(site.Feet,m.Position.Value));
                    valid.Add(site);scores.Add(score);
                    if(score>bestScore)bestScore=score;
                }
                if(valid.Count==0)return null;
                double threshold=bestScore>24.0?24.0:bestScore*.75;
                var pool=new List<SpawnSite>();
                for(int i=0;i<valid.Count;i++)if(scores[i]>=threshold)pool.Add(valid[i]);
                if(pool.Count==0)return valid[0];
                return pool[UnityEngine.Random.Range(0,pool.Count)];
            }
            sealed class ArchiveQueries:IR24ArchiveRecoveryWorld
            {
                readonly R23PlayableLoop root;internal ArchiveQueries(R23PlayableLoop root){this.root=root;}
                public bool Floor(Float3 from,float depth,out Float3 point){return root.ArchiveWorldFloor(from,depth,out point);}
                public bool Outside(Float3 point){return root.ArchiveWorldOutside(point);}
                public bool Room(Float3 floor,bool initial){return !initial&&root.ArchiveWorldRoom(floor);}
            }
            R24ZoneSquare? SpawnZone()
            {
                var zone=root.MatchZoneOwner;if(zone==null||zone.State==null)return null;
                if((rules!=null&&rules.Teams>0||R24ArchiveRoundPolicy.FiveLevels(root.Map.MapId))&&!alreadyPlaced)return zone.State.Current(root.MatchClock);
                return zone.State.Next;
            }
            bool BoxedFfaRespawn(){var info=root.ArchiveWorldInfo;return rules!=null&&rules.Teams==0&&rules.Mode=="respawn"&&info!=null&&R26MapPodPolicy.InteriorSpawn(root.Map.MapId,info.SourceSha256)&&eliminated;}
            internal bool IsSafe(string map,Float3 position)
            {
                if(!position.IsFinite)return false;R24LaunchMapInfo info;
                if(root.LaunchMapCatalog==null||!root.LaunchMapCatalog.Ready||!root.LaunchMapCatalog.TryRead(map,out info))return false;
                Vector3 feet=V(position),local=root.Map.transform.InverseTransformPoint(feet)-V(info.RepresentedOriginUnity);float sourceX=local.x,sourceZ=-local.z;
                // Source native warmup hubs may lie outside deathmatch bounds.
                // Only host-supplied warmup sites enter Session.Place; retain them.
                bool warmup=rules==null;
                if(!warmup&&(sourceX<info.CatalogMinX||sourceX>info.CatalogMaxX||sourceZ<info.CatalogMinZ||sourceZ>info.CatalogMaxZ))return false;
                if(!warmup&&R24ArchiveRoundPolicy.FiveLevels(map)){
                    Float3 source;
                    if(!root.TryArchiveWorldToSource(feet,out source)||!R24ArchiveRoundPolicy.OnRoundLevel(root.ArchiveWorldInfo,source,round))return false;
                }
                bool deck=root.TeamLaunch!=null&&root.TeamLaunch.Eligible;
                if(root.MatchActive&&!deck){var zone=SpawnZone();if(zone.HasValue&&!zone.Value.Contains(sourceX,sourceZ)&&!BoxedFfaRespawn())return false;}
                RaycastHit floor;
                if(!Physics.Raycast(feet+Vector3.up*.3f,Vector3.down,out floor,.8f,1<<0,QueryTriggerInteraction.Ignore)||(map.StartsWith("archive:",StringComparison.Ordinal)?floor.normal.y<=.7f:floor.normal.y<.65f))return false;
                if(!root.Map.SpawnClearsShell(feet))return false;
                float height=R23CalibrationState.TargetHeadTop+.10f;const float radius=.27f;
                Vector3 bottom=feet+Vector3.up*(radius+.02f),top=feet+Vector3.up*(height-radius+.02f);
                int count=Physics.OverlapCapsuleNonAlloc(bottom,top,radius,overlaps,(1<<0)|(1<<8)|(1<<World.R23PlayableMap.PlayerOnlyLayer),QueryTriggerInteraction.Ignore);if(count>=overlaps.Length){Array.Clear(overlaps,0,overlaps.Length);return false;}
                bool blocked=count!=0;Array.Clear(overlaps,0,count);if(blocked)return false;
                foreach(var member in roster)if(member.Actor!=actor&&member.Alive&&member.Deployment.HasValue&&member.Position.HasValue){
                    Vector3 delta=V(member.Position.Value)-feet;if(Mathf.Abs(delta.y)<height&&new Vector2(delta.x,delta.z).sqrMagnitude<radius*radius*4)return false;}
                return true;
            }
        }
        bool ApplyActualLanSpawn(R24LanSpawn spawn)
        {return root!=null&&peer!=null&&spawn!=null&&spawn.Actor==peer.Lobby.OwnActor&&spawn.Epoch==peer.Lobby.Epoch&&root.ApplyLanSpawn(spawn);}
    }
}
#endif
