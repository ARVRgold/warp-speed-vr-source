#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Vehicles;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        internal System.Func<string,Ashfall.Core.Float3,float> TankCarriageLift;
        internal System.Func<string,Ashfall.Core.Float3> TankChassisUp;
        float seatDrop,mountedOrigin;
        int seatHeightFrame=-1;
        string heightSeat;
        float SeatedOriginY()
        {
            float standing;
            if(Calibration==null||!Calibration.TryStandingOriginY(out standing))
                standing=TrackingOrigin.localPosition.y+crouch+seatDrop;
            string kind=RidingKind;
            if(kind!=heightSeat){
                heightSeat=kind;
                float seatEye=kind=="tank"?R26VehicleArmour.TankEye:kind=="hoverbike"?R26VehicleArmour.BikeEye:R26VehicleArmour.HeliEye;
                mountedOrigin=seatEye-Head.transform.localPosition.y;
            }
            if(seatHeightFrame!=SimFrame){
                seatHeightFrame=SimFrame;
                seatDrop=Mathf.MoveTowards(seatDrop,kind==null?0:standing-mountedOrigin,CrouchFrameSeconds*1.6f);
            }
            return standing-seatDrop;
        }
    }
}
#endif
