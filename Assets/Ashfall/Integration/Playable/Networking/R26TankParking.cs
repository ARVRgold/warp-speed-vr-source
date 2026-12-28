using Ashfall.Core;
#if UNITY_6000_0_OR_NEWER
using UnityEngine;
#endif

namespace Ashfall.Integration.Playable.Networking
{
#if UNITY_6000_0_OR_NEWER
    public sealed partial class R24LanSession
    {
        // 10,000 Days can deploy players independently of these traversable
        // lanes. Each point is still checked against current floor and hull clearance.
        static readonly Vector3[] DaysWarmupTankSites={
            new Vector3(-81,118.357f,26),new Vector3(-77,118.357f,32),new Vector3(-77,118.357f,14)
        };
        static readonly Vector3[] DaysMatchTankSites={
            new Vector3(121.4f,111.329f,156.9f),new Vector3(-190,109.889f,-155),
            new Vector3(90,103.390f,100),new Vector3(-81,118.357f,26)
        };

        // Cyber Bird open avenue parking sites outside the enclosed starting room ([-9, .16, -2765]).
        static readonly Vector3[] CyberBirdTankSites={
            new Vector3(0,.16f,-2744f),new Vector3(22,.16f,-2744f),new Vector3(-28,.16f,-2744f),
            new Vector3(0,.16f,-2732f),new Vector3(0,.16f,-2664f),new Vector3(0,.16f,-2488f),new Vector3(88,.16f,-2400f)
        };

        double nextLocalTankSiteCheck;
        Float3[] TankMapSites(bool warmup)
        {
            if(root.Map.MapId==World.R23MapCatalog.CyberBirdId)
            {
                var cyberPoints=new Float3[CyberBirdTankSites.Length];
                for(int i=0;i<CyberBirdTankSites.Length;i++)cyberPoints[i]=V(root.Map.transform.TransformPoint(CyberBirdTankSites[i]));
                return cyberPoints;
            }
            if(root.Map.MapId!="archive:legacy-map-001"||
                root.Map.SourceSha256!="372abb96a7a8ca0e97e9586e6d5b537b92a2c09615633b7d1f5a00c1822fb35c")return null;
            var sites=warmup?DaysWarmupTankSites:DaysMatchTankSites;
            var points=new Float3[sites.Length];
            for(int i=0;i<sites.Length;i++)points[i]=V(root.Map.transform.TransformPoint(sites[i]));
            return points;
        }

        void SyncLocalArchiveTank(bool enabled)
        {
            if(!enabled||!root.ArchiveWorldReady||Time.unscaledTimeAsDouble<nextLocalTankSiteCheck)return;
            foreach(var vehicle in localBikes)if(vehicle.Kind=="tank")return;
            var sites=TankMapSites(!root.MatchActive);
            if(sites==null)return;
            nextLocalTankSiteCheck=Time.unscaledTimeAsDouble+1;
            foreach(var site in sites)
            {
                var ground=TankGround(site);
                if(!ground.HasValue)continue;
                var floor=ground.Value;
                var feet=new Vector3(floor.X,floor.Y+.12f,floor.Z);
                Float3 source;
                if(!root.Map.SpawnClearsShell(feet)||!root.TryArchiveWorldToSource(feet,out source)||
                    root.ArchiveWorldOutside(source)||root.ArchiveWorldHazard(source))continue;
                var yaw=TankParkingYaw(floor);
                if(!yaw.HasValue)continue;
                var at=new Float3(floor.X,floor.Y+.55f,floor.Z);
                localBikes.Add(new R25VehicleState("local/tank/0",at,yaw.Value,at,yaw.Value,1800,"",0,1,"tank"));
                return;
            }
        }
    }
#endif
}
