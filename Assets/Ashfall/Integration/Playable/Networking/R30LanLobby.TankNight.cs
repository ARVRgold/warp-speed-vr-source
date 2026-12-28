using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Modules.HealthStates;
using Ashfall.Integration.Playable.Vehicles;

namespace Ashfall.Integration.Playable.Networking
{
    // TANK NIGHT in a room (0.3.0): one tank per person on the map (two at least, six at most), and one that waits where you drop.
    // The host moves an empty tank nobody stands next to; everybody sees it like any other parked vehicle.
    public sealed partial class R24LanLobby
    {
        public const int TankNightLeast=2,TankNightMost=6;
        const double TankDropSeconds=9;const float TankDropNear=22;
        readonly Dictionary<string,int> tankDropSeen=new Dictionary<string,int>(StringComparer.Ordinal);
        readonly Dictionary<string,double> tankDropUntil=new Dictionary<string,double>(StringComparer.Ordinal);
        double nextTankDrop;
        bool TankNight{get{var rules=GameplayRules;return rules!=null&&(rules.Loud&Speed.LoudRules.Kind.TankNight)!=0;}}
        int TankCount
        {
            get{if(!TankNight)return 1;int people=0;foreach(var member in members)if(!IsBotActor(member.Actor))people++;return Math.Max(TankNightLeast,Math.Min(TankNightMost,people+1));}
        }
        /// <summary>The next tank this map still lacks, or null.</summary>
        string MissingTank(){for(int i=0;i<TankCount;i++){string id="tank/"+i.ToString(System.Globalization.CultureInfo.InvariantCulture);if(!vehicles.ContainsKey(id))return id;}return null;}
        void ClearTankDrops(){tankDropSeen.Clear();tankDropUntil.Clear();nextTankDrop=0;}

        /// <summary>A tank for you at every drop.</summary>
        void TickTankDrops()
        {
            if(!VehiclesLive||!TankNight||!HostSpawnWorldReady||VehicleTankSite==null||!VehicleTankSite(MapId)||clock.Now<nextTankDrop)return;
            nextTankDrop=clock.Now+.5;
            foreach(var member in members)
            {
                R24LanSpawn spawn;int seen;if(IsBotActor(member.Actor)||!TryReadSpawn(member.Actor,out spawn))continue;
                if(!tankDropSeen.TryGetValue(member.Actor,out seen)||seen!=spawn.Revision){tankDropSeen[member.Actor]=spawn.Revision;tankDropUntil[member.Actor]=clock.Now+TankDropSeconds;}
                double until;if(!tankDropUntil.TryGetValue(member.Actor,out until))continue;
                if(clock.Now>until||TankWaitsNear(spawn.Feet)){tankDropUntil.Remove(member.Actor);continue;}
                var spare=SpareTank(member.Actor);if(spare==null)continue;
                using(spawnWorld.Begin(MapId,OwnActor,SelectedMap.Rules==null)){
                    Float3 at;float yaw;
                    for(int i=0;i<40;i++){
                        double a=i*Math.PI/4+((i/8&1)==0?0:Math.PI/8);float r=7+i/8*3;
                        if(!TankFits(new Float3(spawn.Feet.X+(float)Math.Cos(a)*r,spawn.Feet.Y,spawn.Feet.Z+(float)Math.Sin(a)*r),spare.Id,out at,out yaw))continue;
                        PublishVehicle(new R25VehicleState(spare.Id,at,yaw,at,yaw,R25VehicleKinds.Health("tank"),"",0,++vehicleSequence,"tank",yaw));tankDropUntil.Remove(member.Actor);break;
                    }
                }
            }
        }
        bool TankWaitsNear(Float3 feet){foreach(var row in vehicles.Values)if(row.Kind=="tank"&&row.Rider==""&&!row.Destroyed&&Distance2(row.Rest,feet)<TankDropNear*TankDropNear)return true;return false;}
        /// <summary>An empty tank with nobody near it, wrecks first.</summary>
        R25VehicleState SpareTank(string forActor)
        {
            R25VehicleState best=null;double most=-1;
            foreach(var row in vehicles.Values){
                if(row.Kind!="tank"||row.Rider!=""||R26CatalogVehicles.IsCatalogId(row.Id))continue;double nearest=1e9;
                foreach(var other in members){R24LanSpawn state;if(other.Actor==forActor||IsBotActor(other.Actor))continue;R24LanRawTrackingSample raw;Float3 at;if(VehicleRiderReady(other.Actor,out raw))at=raw.Pose.Root.Position;else if(TryReadSpawn(other.Actor,out state))at=state.Feet;else continue;nearest=Math.Min(nearest,Distance2(row.Rest,at));}
                if(row.Destroyed)nearest+=1e9;if(!row.Destroyed&&nearest<TankDropNear*TankDropNear)continue;if(nearest>most){most=nearest;best=row;}
            }
            return best;
        }
    }
}
