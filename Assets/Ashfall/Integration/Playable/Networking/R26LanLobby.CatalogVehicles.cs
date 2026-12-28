using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Vehicles;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        public Func<string,Float3,float,Float3?> VehicleCatalogGround;
        readonly Dictionary<string,double> catalogVehicleIdle=new Dictionary<string,double>(StringComparer.Ordinal);

        internal bool HasCatalogVehicle(string id)
        {
            R25VehicleState row;
            return R26CatalogVehicles.IsCatalogId(id)&&vehicles.TryGetValue(id,out row)&&!row.Destroyed;
        }

        bool ApplyCatalogVehicle(string actor,string id,string kind,R24LanRawTrackingSample raw,Float3 desired)
        {
            if(!VehiclesLive||!R26CatalogVehicles.Allowed(kind,GameplayRules)||!HostSpawnWorldReady||
                VehicleSpawnCount(MapId,members.Length)==0||PlatformProtected(actor)||vehicles.Count>=R26CatalogVehicles.RoomLimit)return false;
            foreach(var row in vehicles.Values)if(row.Rider==actor||row.Kind==kind&&R26CatalogVehicles.IsCatalogId(row.Id))return false;
            Float3 at;float yaw;
            using(spawnWorld.Begin(MapId,actor,SelectedMap.Rules==null))
            {
                if(!R26CatalogVehicles.TryPlace(kind,raw.Pose.Root.Position,raw.Pose.Head.Position,desired,VehicleCatalogGround,rawWorldClear,
                    delegate(Float3 point){return CatalogVehicleSiteClear(actor,kind,point);},out at,out yaw))return false;
            }
            catalogVehicleIdle[id]=clock.Now;
            PublishVehicle(new R25VehicleState(id,at,yaw,at,yaw,R25VehicleKinds.Health(kind),"",0,++vehicleSequence,kind,kind=="tank"?yaw:0));
            return true;
        }

        bool CatalogVehicleSiteClear(string actor,string kind,Float3 point)
        {
            float radius=R26CatalogVehicles.Radius(kind);
            var feet=new Float3(point.X,point.Y-(kind=="helicopter"?.65f:.55f),point.Z);
            if(!spawnWorld.IsSafe(MapId,actor,feet))return false;
            foreach(var row in vehicles.Values)
            {
                float separation=radius+R26CatalogVehicles.Radius(row.Kind);
                if(R26CatalogVehicles.Overlaps(point,row.Home,separation)||R26CatalogVehicles.Overlaps(point,VehicleRoot(row),separation))return false;
            }
            foreach(var member in members)
            {
                if(member.Actor==actor)continue;
                R24LanRawTrackingSample pose;R24LanSpawn spawn;
                if(Fresh(member.Actor,clock.Now,out pose))
                {
                    if(R26CatalogVehicles.Overlaps(point,pose.Pose.Root.Position,radius+.4f))return false;
                }
                else if(TryReadSpawn(member.Actor,out spawn)&&R26CatalogVehicles.Overlaps(point,spawn.Feet,radius+.4f))return false;
            }
            return true;
        }

        bool TickCatalogVehicle(R25VehicleState row)
        {
            double idle;
            if(!catalogVehicleIdle.TryGetValue(row.Id,out idle))return false;
            if(row.Rider!="")
            {
                catalogVehicleIdle[row.Id]=clock.Now;
                return false;
            }
            if(R26CatalogVehicles.Allowed(row.Kind,GameplayRules)&&(roundRules==null||GameplayRules.Catalog)&&
                !(row.Destroyed?clock.Now>=row.RespawnAt:clock.Now-idle>=R26CatalogVehicles.IdleSeconds))return false;

            vehicles.Remove(row.Id);catalogVehicleIdle.Remove(row.Id);
            helicopterPrevious.Remove(row.Id);helicopterImpactAt.Remove(row.Id);helicopterRiderSeen.Remove(row.Id);helicopterGraceUntil.Remove(row.Id);
            // Reliable ordered vehicle snapshots use zero health and no respawn as a catalog removal.
            var removed=new R25VehicleState(row.Id,row.Home,row.HomeYaw,row.Rest,row.Yaw,0,"",0,++vehicleSequence,row.Kind);
            byte[] frame=VehicleFrame(removed);
            foreach(var peer in peers)if(peer.Value.Admitted)PendingVehicle(peer.Key,row.Id,frame);
            return true;
        }
    }
}
