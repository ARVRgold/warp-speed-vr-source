#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Vehicles;
using UnityEngine;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        long localCatalogSerial,localCatalogEpoch=-1;
        int localCatalogRound=-1;
        readonly System.Collections.Generic.Dictionary<string,double> localCatalogIdle=new System.Collections.Generic.Dictionary<string,double>();

        internal bool SpawnOfflineCatalogVehicle(string kind,Vector3 desired)
        {
            var rules=root.ActualMatchRules;
            if(peer!=null||root.Rig.Riding||root.Rig.CarrierActive||R24LanLobby.VehicleSpawnCount(root.Map.MapId,1)==0||
                !R26CatalogVehicles.Allowed(kind,rules)||rules!=null&&(!rules.Catalog||!root.MatchActive))return false;
            TickLocalCatalogVehicles(rules,true);
            foreach(var row in localBikes)if(row.Kind==kind&&R26CatalogVehicles.IsCatalogId(row.Id))return false;
            Float3 at;float yaw;
            if(!R26CatalogVehicles.TryPlace(kind,V(root.Rig.transform.position),V(root.Rig.Head.transform.position),V(desired),
                CatalogVehicleGround,CatalogVehicleLine,delegate(Float3 point){return LocalCatalogVehicleSiteClear(kind,point);},out at,out yaw))return false;
            string id=R26CatalogVehicles.Id("local",++localCatalogSerial);
            localCatalogIdle[id]=Time.unscaledTimeAsDouble;
            localBikes.Add(new R25VehicleState(id,at,yaw,at,yaw,R25VehicleKinds.Health(kind),"",0,1,kind,kind=="tank"?yaw:0));
            bikeRows=localBikes.ToArray();
            return true;
        }

        void TickLocalCatalogVehicles(R24PlayableMatchRules rules,bool enabled)
        {
            var now=Time.unscaledTimeAsDouble;
            bool changed=localCatalogEpoch!=root.MatchEpoch||localCatalogRound!=root.MatchRound;
            localCatalogEpoch=root.MatchEpoch;localCatalogRound=root.MatchRound;
            for(int i=localBikes.Count-1;i>=0;i--)
            {
                var row=localBikes[i];double idle;
                if(!localCatalogIdle.TryGetValue(row.Id,out idle))continue;
                if(enabled&&!changed&&(rules==null||rules.Catalog&&root.MatchActive)&&R26CatalogVehicles.Allowed(row.Kind,rules))
                {
                    if(row.Rider!=""){localCatalogIdle[row.Id]=now;continue;}
                    if(row.Destroyed?now<row.RespawnAt:now-idle<R26CatalogVehicles.IdleSeconds)continue;
                }
                if(row.Rider=="local")root.Rig.CancelVehicle();
                localBikes.RemoveAt(i);localCatalogIdle.Remove(row.Id);localHelicopterImpact.Remove(row.Id);
            }
        }

        bool LocalCatalogVehicleSiteClear(string kind,Float3 point)
        {
            float radius=R26CatalogVehicles.Radius(kind);
            foreach(var row in localBikes)
            {
                float separation=radius+R26CatalogVehicles.Radius(row.Kind);
                if(R26CatalogVehicles.Overlaps(point,row.Home,separation)||R26CatalogVehicles.Overlaps(point,row.Rest,separation))return false;
            }
            return true;
        }

        Float3? CatalogVehicleGround(string kind,Float3 desired,float yaw)
        {
            var ground=TankGround(desired);
            if(!ground.HasValue)return null;
            var floor=new Vector3(ground.Value.X,ground.Value.Y,ground.Value.Z);
            var heading=Quaternion.Euler(0,yaw,0);
            const int mask=(1<<0)|(1<<8)|(1<<World.R23PlayableMap.PlayerOnlyLayer);
            if(kind=="helicopter")
            {
                var at=floor+Vector3.up*.65f;
                if(!root.Rig.HeadCollision.HelicopterClear(at,yaw)||Physics.Raycast(at,Vector3.up,30,mask,QueryTriggerInteraction.Ignore))return null;
            }
            else if(kind=="tank")
            {
                var at=floor+Vector3.up*.55f;
                var lane=heading*Vector3.forward*2;
                if(Physics.CheckBox(at+Vector3.up*.3f,new Vector3(1.35f,.35f,2.2f),heading,mask,QueryTriggerInteraction.Ignore)||
                    Vector3.Dot(root.Rig.HeadCollision.TankMotion(at,yaw,lane),lane)<3.85f)return null;
            }
            else if(Physics.CheckBox(floor+Vector3.up*.75f,new Vector3(.48f,.58f,1.15f),heading,mask,QueryTriggerInteraction.Ignore))return null;
            return ground;
        }

        static bool CatalogVehicleLine(Float3 from,Float3 to)
        {
            return !Physics.Linecast(new Vector3(from.X,from.Y,from.Z),new Vector3(to.X,to.Y,to.Z),
                (1<<0)|(1<<8)|(1<<World.R23PlayableMap.PlayerOnlyLayer),QueryTriggerInteraction.Ignore);
        }
    }
}
#endif
