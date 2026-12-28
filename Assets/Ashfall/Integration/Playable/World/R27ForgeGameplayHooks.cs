#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.World;
using Ashfall.Modules.Sessions;
using UnityEngine;

// MAPFORGE: the forge halves of the per-map gameplay systems. Each is reached through a one-line hook in the
// existing owner (tools/mapforge/runtime/apply_hooks.py lists them) and returns null/false for other maps.

namespace Ashfall.Integration.Playable.World.Loot
{
    public sealed partial class R23WorldLoot
    {
        // A forge map's cache sites come from its gameplay.json. Built in the registry's row shape so the native
        // placement path (floor snap, bounds test, mixed recipe, activation, host publishing) runs unchanged.
        MapRow ForgeRow(string mapId)
        {
            var data=R27ForgeCatalog.Gameplay(mapId);if(data==null||map==null)return null;
            var caches=data.Caches;var sites=new Site[caches.Length];
            for(int i=0;i<sites.Length;i++)sites[i]=new Site{sourceIndex=i,position=caches[i].position};
            Bounds local=new Bounds();var world=map.Bounds;local.SetMinMax(map.transform.InverseTransformPoint(world.min),map.transform.InverseTransformPoint(world.max));
            return new MapRow
            {
                mapId=mapId,sourceSha256=map.SourceSha256,cacheFingerprint="forge",sites=sites,
                boundsMin=new[]{data.MinX,local.min.y,data.MinZ},boundsMax=new[]{data.MaxX,local.max.y,data.MaxZ},
                solidMin=new[]{local.min.x,local.min.y,local.min.z},solidMax=new[]{local.max.x,local.max.y,local.max.z}
            };
        }
        // Capture/diagnostics: present every cache site now instead of waiting for a player to walk near it.
        internal int ForgeActivateAllSites()
        {
            if(activation==null||!prepared||sites.Length==0)return 0;
            int before=SpawnedCount;var saved=actor;
            var probe=new GameObject("R27 forge loot probe").transform;
            try
            {
                actor=probe;
                // Activation admits two sites within 65 m of the actor per call: stand on each site until it stops.
                for(int i=0;i<sites.Length&&activation.ActivatedCount<sites.Length;i++)
                {
                    probe.position=sites[i];
                    for(int guard=0;guard<sites.Length;guard++){int count=activation.ActivatedCount;Activate(false);if(activation.ActivatedCount==count)break;}
                }
            }
            finally{actor=saved;Destroy(probe.gameObject);}
            StreamVisuals();
            return SpawnedCount-before;
        }
    }
}

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        sealed partial class PlayerSpawnWorld
        {
            bool ForgeFeet(R27ForgePoint point,out Float3 feet)
            {
                feet=new Float3();Vector3 world=root.Map.transform.TransformPoint(new Vector3(point.position[0],point.position[1],point.position[2]));RaycastHit hit;
                if(!Physics.Raycast(world+Vector3.up*1.2f,Vector3.down,out hit,3.2f,1<<0,QueryTriggerInteraction.Ignore)||hit.normal.y<.65f)return false;
                feet=F(hit.point+Vector3.up*.12f);return true;
            }
            // Match spawns for a forge map (warm-up uses Map.WarmupSpawn through the normal scan).
            // null = not a forge map, or nothing authored is usable: the built-in bounds grid takes over.
            SpawnSite[] ForgeSites(string map)
            {
                var data=R27ForgeCatalog.Gameplay(map);if(data==null||rules==null)return null;
                Float3 feet;
                if(rules.Teams==0)
                {
                    var open=new List<SpawnSite>();var ffa=data.Ffa;
                    for(int i=0;i<ffa.Length;i++)if(ForgeFeet(ffa[i],out feet))open.Add(new SpawnSite("forge:ffa:"+i,feet,-1,false,false));
                    var picked=PickDispersedFfaSite(map,open);
                    return picked==null?null:new[]{picked};
                }
                if(team<0)return new SpawnSite[0];
                var teams=data.Teams;
                if(rules.Mode=="waves"&&team==Match.R28WaveRules.BotTeam)
                {
                    var waveSites=new List<SpawnSite>();
                    foreach(var row in teams)for(int i=0;i<row.points.Length;i++)if(ForgeFeet(row.points[i],out feet))waveSites.Add(new SpawnSite("forge:wave:"+row.team+":"+i,feet,-1,false,false));
                    for(int i=0;i<data.Ffa.Length;i++)if(ForgeFeet(data.Ffa[i],out feet))waveSites.Add(new SpawnSite("forge:wave:ffa:"+i,feet,-1,false,false));
                    if(waveSites.Count>0)
                    {
                        int allies=0;foreach(var member in roster)if(member.Team==team)allies++;
                        if(waveSites.Count<allies)foreach(var anchor in waveSites.ToArray())
                            for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++)
                            {
                                Vector3 near;if((x!=0||z!=0)&&Floor(V(anchor.Feet)+new Vector3(x*1.4f,0,z*1.4f),out near)&&Mathf.Abs(near.y-anchor.Feet.Y)<1)
                                    waveSites.Add(new SpawnSite(anchor.Id+":"+x+":"+z,F(near),-1,false,false));
                            }
                        return waveSites.ToArray();
                    }
                }
                if(teams.Length==rules.Teams)
                {
                    var own=new List<SpawnSite>();
                    foreach(var row in teams)if(row.team==team+1)
                        for(int i=0;i<row.points.Length;i++)if(ForgeFeet(row.points[i],out feet))own.Add(new SpawnSite("forge:team"+row.team+":"+i,feet,team,false,false));
                    if(own.Count>0)
                    {
                        int allies=0;foreach(var member in roster)if(member.Team==team)allies++;
                        if(own.Count<allies)foreach(var anchor in own.ToArray())
                            for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++)
                            {
                                Vector3 near;if((x!=0||z!=0)&&Floor(V(anchor.Feet)+new Vector3(x*1.4f,0,z*1.4f),out near)&&Mathf.Abs(near.y-anchor.Feet.Y)<1)
                                    own.Add(new SpawnSite(anchor.Id+":"+x+":"+z,F(near),team,false,false));
                            }
                        return own.ToArray();
                    }
                }
                // The host chose a team count the map has no lists for: split every authored point into sides.
                var all=new List<SpawnSite>();
                foreach(var row in teams)for(int i=0;i<row.points.Length;i++)if(ForgeFeet(row.points[i],out feet))all.Add(new SpawnSite("forge:any:"+row.team+":"+i,feet,-1,false,false));
                for(int i=0;i<data.Ffa.Length;i++)if(ForgeFeet(data.Ffa[i],out feet))all.Add(new SpawnSite("forge:any:ffa:"+i,feet,-1,false,false));
                return all.Count==0?null:MatchSides(all);
            }
        }
    }
}

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        // Offline round start/respawn on a forge map for the modes the archive recovery catalog would refuse
        // (team deathmatch, team revive without pods). Free-for-all and pod starts are handled before this.
        bool TryForgeRoundStart(bool respawn,out Vector3 world)
        {
            world=Map.GameSpawn;int team=LocalMatchTeam;
            var roster=new List<Networking.R24LanSession.SpawnParticipant>();
            if(BotMove.R26BotRuntime.Active!=null)BotMove.R26BotRuntime.Active.AppendSpawnRoster(roster);
            roster.Add(new Networking.R24LanSession.SpawnParticipant("player",team,null,null,true));
            Float3 feet;
            if(Networking.R24LanSession.TryLocalPlayerSite(this,"player",0,team,!respawn,roster,out feet))world=new Vector3(feet.X,feet.Y,feet.Z);
            return true;
        }
    }
}
#endif
