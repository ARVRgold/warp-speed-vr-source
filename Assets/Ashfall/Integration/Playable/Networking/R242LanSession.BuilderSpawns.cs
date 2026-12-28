#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Modules.Sessions;
using UnityEngine;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        internal static bool TryBuilderStart(R23PlayableLoop root, bool warmup, out Vector3 feet)
        {
            feet = default;
            if (root == null || root.Map == null || !R26Builder.HasSpawnOverlay(root)) return false;
            var rules = root.ActualMatchRules;
            int team = warmup || rules == null || rules.Teams == 0 ? -1 : root.LocalMatchTeam;
            var world = new PlayerSpawnWorld(root,"player",0,team,warmup?null:rules,root.MatchRound,true,false,false,new List<SpawnParticipant>(),null);
            var sites = world.BuilderSites(root.Map.MapId,warmup);
            if (sites.Count==0) return false;
            var at = sites[0].Feet; feet = new Vector3(at.X,at.Y,at.Z);
            return true;
        }
        sealed partial class PlayerSpawnWorld
        {
            static readonly List<SpawnSite> NoBuilderSites=new List<SpawnSite>(0);
            internal List<SpawnSite> BuilderSites(string map, bool warmup)
            {
                if (!R26Builder.HasSpawnOverlay(root)) return NoBuilderSites;
                var anchors = new List<Vector3>();var accepted = new List<SpawnSite>();
                R26Builder.StockSpawnAnchors(root,map,warmup,team,anchors);
                for(int i=0;i<anchors.Count;i++)
                {
                    Vector3 anchor=anchors[(i + index) % anchors.Count];
                    if (!Floor(anchor,out var at) || Mathf.Abs(at.y-anchor.y)>1.5f) continue;
                    if (IsSafe(map,F(at))) accepted.Add(new SpawnSite("builder:"+i,F(at),team,false,false));
                    // Several players can share an authored team marker. Use nearby grounded points only
                    // when the marker itself is occupied, so a single entrant starts at the exact marker.
                    else for(int z=-1;z<=1;z++) for(int x=-1;x<=1;x++)
                    {
                        if(x==0 && z==0) continue;
                        if(!Floor(anchor+new Vector3(x*1.2f,0,z*1.2f),out at) || Mathf.Abs(at.y-anchor.y)>1.0f || !IsSafe(map,F(at))) continue;
                        accepted.Add(new SpawnSite("builder:"+i+":"+x+":"+z,F(at),team,false,false));
                    }
                }
                return accepted;
            }
        }
    }
}
#endif
