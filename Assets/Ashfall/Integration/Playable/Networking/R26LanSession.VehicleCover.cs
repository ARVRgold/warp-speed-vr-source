#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using UnityEngine;
using Ashfall.Integration.Playable.Vehicles;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        Float3 ChassisUp(string id)
        {
            R25ArmourPresentation view;
            return armourViews.TryGetValue(id,out view)&&view!=null?view.ChassisUp:default(Float3);
        }
        float CarriageLift(string id,Float3 direction)
        {
            R25ArmourPresentation view;
            return id!=null&&armourViews.TryGetValue(id,out view)&&view!=null?
                view.RequiredGunLift(new Vector3(direction.X,direction.Y,direction.Z)):0;
        }
    }
}
#endif
