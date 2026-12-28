using System;
using Ashfall.Core;
using Ashfall.Integration.Playable.Vehicles;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        internal Func<string,Float3,float> TankCarriageLift {get;set;}
        internal Func<string,Float3> TankChassisUp {get;set;}
        Float3 CoverUp(R25VehicleState row)
        {
            if(row.Kind=="tank")return TankChassisUp!=null?TankChassisUp(row.Id):default(Float3);
            R24LanPoseSnapshot pose;
            if(row.Rider==""||!TryReadPresence(row.Rider,out pose)||!pose.Pose.Riding||clock.Now-pose.ReceivedAt>1)return default(Float3);
            var q=pose.Pose.Root.Rotation;
            return R26VehicleArmour.AirframeUp(row.Kind,R25BikeRider.Yaw(q.X,q.Y,q.Z,q.W),pose.Pose.Velocity);
        }
        static Float3 CoverCenter(string kind,Float3 center,double time)
        {return kind=="hoverbike"?new Float3(center.X,center.Y+R26VehicleArmour.BikeBob(time),center.Z):center;}
        float GunLift(R25VehicleState v)
        {
            return v.Kind=="tank"&&TankCarriageLift!=null?TankCarriageLift(v.Id,R25VehicleKinds.AimDirection(v.TurretYaw,v.GunPitch)):0;
        }
        float VehicleFlightEntry(VehicleCover v,int bodies,Float3 from,Float3 dir,float limit,float length,double viewTime)
        {
            var center=v.Center;
            if(!String.IsNullOrEmpty(v.Rider)){
                // A moving rider and the surrounding armour must share one rewound frame.
                for(int i=0;i<bodies;i++){
                    var b=movingBodies[i];if(b.Actor!=v.Rider)continue;
                    center=b.Root;
                    dir=Sub(dir,new Float3(b.Delta.X/length,b.Delta.Y/length,b.Delta.Z/length));
                    if(v.Kind!="tank")v.Yaw=R25BikeRider.Yaw(b.RootRotation.X,b.RootRotation.Y,b.RootRotation.Z,b.RootRotation.W);
                    foreach(var prior in CoverAt(viewTime).Vehicles)if(prior.Id==v.Id&&prior.Rider==v.Rider){
                        v.Up=prior.Up;
                        if(v.Kind=="tank"){v.Yaw=prior.Yaw;v.TurretYaw=prior.TurretYaw;v.Pitch=prior.Pitch;v.Lift=prior.Lift;}
                        break;
                    }
                    break;
                }
            }
            center=CoverCenter(v.Kind,center,viewTime);
            if(!NearSegment(from,Along(from,dir,limit),center,8))return float.PositiveInfinity;
            return VehicleBoxRay(from,dir,center,v.Yaw,limit,0,v.Kind,v.TurretYaw,v.Pitch,v.Lift,v.Up);
        }
    }
}
