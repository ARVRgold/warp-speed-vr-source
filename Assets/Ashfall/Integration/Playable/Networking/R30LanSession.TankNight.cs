#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Vehicles;
using UnityEngine;

namespace Ashfall.Integration.Playable.Networking
{
    // TANK NIGHT alone (0.3.0): three tanks spread over the map, and one of them always comes to where you drop.
    public sealed partial class R24LanSession
    {
        const int LocalNightTanks=3;const float LocalTankNear=22f;
        bool tankDropWasDown=true;float tankDropUntil,nextTankDropLook;
        /// <summary>For tests: how many drops there were, how many found a tank already waiting, how many brought one, how many looks found no room.</summary>
        public int TankDropsSeen{get;private set;}public int TankDropsWaiting{get;private set;}public int TankDropsMade{get;private set;}public int TankDropsNoRoom{get;private set;}

        void TickLocalTankDrop()
        {
            if(!Speed.LoudRules.On(Speed.LoudRules.Kind.TankNight)||!root.MatchActive){tankDropWasDown=true;return;}
            bool up=root.Gameplay!=null&&root.Gameplay.Health>0f;if(!up){tankDropWasDown=true;return;}
            float now=Time.unscaledTime;if(tankDropWasDown){tankDropWasDown=false;tankDropUntil=now+9f;nextTankDropLook=0f;TankDropsSeen++;}
            if(now>tankDropUntil||now<nextTankDropLook||root.Rig.Riding)return;nextTankDropLook=now+.4f;
            Vector3 feet=root.Rig.FeetWorld;int spare=-1;float most=-1f;
            for(int i=0;i<localBikes.Count;i++)
            {
                var row=localBikes[i];if(row.Kind!="tank"||row.Rider!=""||R26CatalogVehicles.IsCatalogId(row.Id))continue;
                float far=(new Vector3(row.Rest.X,row.Rest.Y,row.Rest.Z)-feet).magnitude;if(!row.Destroyed&&far<LocalTankNear){tankDropUntil=0f;TankDropsWaiting++;return;}
                if(row.Destroyed)far+=10000f;if(far>most){most=far;spare=i;}
            }
            if(spare<0)return;RaycastHit floor;Vector3 look=root.Rig.Head.transform.forward;look.y=0f;float ahead=look.sqrMagnitude>.01f?Mathf.Atan2(look.x,look.z)*Mathf.Rad2Deg:0f;
            for(int i=0;i<40;i++)
            {
                // In front of you first, then round about, then farther out.
                float turn=ahead+(i%8+1)/2*45f*((i&1)==0?1f:-1f);var at=feet+Quaternion.Euler(0f,turn,0f)*Vector3.forward*(7f+i/8*3f);
                if(!root.Rig.HeadCollision.Support(at,at+Vector3.up*2f,out floor)||!LocalForgeVehicleClear(floor.point,5f))continue;
                var yaw=TankParkingYaw(V(floor.point));if(!yaw.HasValue)continue;var pos=V(floor.point+Vector3.up*.55f);var old=localBikes[spare];
                localBikes[spare]=new R25VehicleState(old.Id,pos,yaw.Value,pos,yaw.Value,R25VehicleKinds.Health("tank"),"",0,old.Revision+1,"tank",yaw.Value);tankDropUntil=0f;TankDropsMade++;
                if(Speed.AllNighter.SpeedNightFx.Active!=null)Speed.AllNighter.SpeedNightFx.Active.Ring(floor.point+Vector3.up*.2f,Vector3.up,4f,new Color(1f,.8f,.3f),.8f);return;
            }
            TankDropsNoRoom++;
        }

        /// <summary>A bot's round bursts by a parked or ridden hull (solo; a room's host does this in its own blasts). How many it bit.</summary>
        internal int HurtLocalHulls(Vector3 at,float power)
        {
            if(peer!=null)return 0;int bitten=0;
            for(int i=0;i<localBikes.Count;i++)
            {
                var row=localBikes[i];if(row.Destroyed)continue;var where=row.Rider=="local"?root.Rig.transform.position:new Vector3(row.Rest.X,row.Rest.Y,row.Rest.Z);
                float bite=R27Gl40Round.DamageAt(power,Mathf.Max(0f,Vector3.Distance(at,where+Vector3.up*.5f)-1.5f));if(!(bite>0f))continue;float health=Mathf.Max(0f,row.Health-bite);bitten++;
                localBikes[i]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,row.Rest,row.Yaw,health,health<=0f?"":row.Rider,health<=0f?Time.unscaledTimeAsDouble+R25VehicleKinds.RespawnSeconds:0,row.Revision+1,row.Kind,row.TurretYaw,row.FiredAt,row.GunPitch);
            }
            if(bitten>0)bikeRows=localBikes.ToArray();return bitten;
        }
    }
}
#endif
