#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.Sessions;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        internal static IEnumerator<SpawnSite> ScanBotWarmup(R23PlayableLoop root,string actor,int index,List<SpawnParticipant> roster)
        {
            string map=root.Map.MapId;
            var world=new PlayerSpawnWorld(root,actor,index,-1,null,0,true,false,false,roster,null);
            return world.ScanWarmup(map,map.StartsWith("archive:",StringComparison.Ordinal),root.Map.WarmupSpawn);
        }
        internal static bool BotWarmupStillSafe(R23PlayableLoop root,string actor,int index,List<SpawnParticipant> roster,Float3 feet)
        {
            return new PlayerSpawnWorld(root,actor,index,-1,null,0,true,false,false,roster,null).IsSafe(root.Map.MapId,feet);
        }
        sealed partial class PlayerSpawnWorld
        {
            SpawnSite[] MatchSides(List<SpawnSite> sites)
            {
                if(rules==null||rules.Teams==0||(rules.Mode=="waves"&&team==Match.R28WaveRules.BotTeam))return sites.ToArray();
                var points=new List<Float3>();foreach(var site in sites)points.Add(site.Feet);var sides=R26SpawnSides.Split(points,rules.Teams);
                if(team<0)return new SpawnSite[0];
                int side=R26SpawnSides.AnchorSide(team,rules.Teams,sites.Count);var result=new List<SpawnSite>();
                for(int i=0;i<sites.Count;i++)if(sides[i]==side)result.Add(new SpawnSite(sites[i].Id,sites[i].Feet,team,sites[i].Interior,false));
                int allies=0;foreach(var row in roster)if(row.Team==team)allies++;
                if(result.Count<allies||sites.Count<rules.Teams)foreach(var anchor in result.ToArray())
                    for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++){
                        Vector3 feet;if((x!=0||z!=0)&&Floor(V(anchor.Feet)+new Vector3(x*1.4f,0,z*1.4f),out feet)&&Mathf.Abs(feet.y-anchor.Feet.Y)<1)
                            result.Add(new SpawnSite(anchor.Id+":"+x+":"+z,F(feet),team,anchor.Interior,false));
                    }
                return result.ToArray();
            }
            SpawnSite[] WarmupSites(string map,bool archive,Vector3 origin)
            {
                using(var scan=ScanWarmup(map,archive,origin))
                    while(scan.MoveNext())if(scan.Current!=null)return new[]{scan.Current};
                return new SpawnSite[0];
            }
            float SeparationUpperBound(Vector3 desired,float horizontal)
            {
                float bound=1000000;
                foreach(var member in roster){
                    if(member.Actor==actor||!member.Deployment.HasValue)continue;
                    bound=Mathf.Min(bound,MaximumDistance(desired,V(member.Deployment.Value),horizontal));
                    if(member.Current.HasValue)bound=Mathf.Min(bound,MaximumDistance(desired,V(member.Current.Value),horizontal));
                }
                return bound;
            }
            static float MaximumDistance(Vector3 center,Vector3 other,float horizontal)
            {
                Vector3 d=center-other;
                // Accepted feet are within 1.5 m of the anchor's Y. Round outward at float precision.
                float x=Mathf.Abs(d.x)+horizontal+.001f,y=Mathf.Abs(d.y)+1.501f,z=Mathf.Abs(d.z)+horizontal+.001f;
                return x*x+y*y+z*z;
            }
            internal IEnumerator<SpawnSite> ScanWarmup(string map,bool archive,Vector3 origin)
            {
                var authored=BuilderSites(map,true);if(authored.Count>0){yield return authored[0];yield break;}
                var anchors=new List<Vector3>();
                if(archive){foreach(var p in root.ArchiveWorldPlan.WarmupSites){Vector3 at;if(root.TryArchiveSourceToWorld(p,out at))anchors.Add(at);}if(anchors.Count==0&&root.TryArchiveSourceToWorld(root.ArchiveWorldPlan.SourceWarmup,out origin))anchors.Add(origin);}
                else anchors.Add(origin);
                SpawnSite best=null;float score=-1;
                foreach(var anchor in anchors){
                    if(best!=null && SeparationUpperBound(anchor,3.6f)<=score)continue;
                    for(int slot=0;slot<81;slot++){
                    // Authored feet first, then a small validated grid on that same lobby platform.
                    int cell=(slot+index)%81;Vector3 desired=anchor+new Vector3((cell%9-4)*.9f,0,(cell/9-4)*.9f),feet;
                    if(best!=null && SeparationUpperBound(desired,0)<=score)continue;
                    yield return null; // One candidate physics validation per scan step.
                    if(!Floor(desired,out feet)||Mathf.Abs(feet.y-anchor.y)>1.5f)continue;
                    float separation=1000000;
                    foreach(var member in roster)if(member.Actor!=actor&&member.Deployment.HasValue){
                        separation=Mathf.Min(separation,(feet-V(member.Deployment.Value)).sqrMagnitude);
                        if(member.Current.HasValue)separation=Mathf.Min(separation,(feet-V(member.Current.Value)).sqrMagnitude);
                    }
                    if((best==null||separation>score)&&IsSafe(map,F(feet))){
                        score=separation;best=new SpawnSite("warmup:"+index,F(feet),-1,archive,false);
                        if(score>=1000000){yield return best;yield break;} // The score starts at this upper bound.
                    }
                }
                }
                if(best!=null)yield return best;
            }
        }
    }
}
#endif
