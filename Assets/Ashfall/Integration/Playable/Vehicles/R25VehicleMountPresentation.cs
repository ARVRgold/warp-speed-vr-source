#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.Vehicles
{
    public static class R25VehicleMountPresentation
    {
        public static Transform Create(Transform parent,string kind,Material glow)
        {
            var group=new GameObject("Boarding handles - empty hand grip 0.4 seconds").transform;
            group.SetParent(parent,false);
            foreach(int side in new[]{-1,1}){
                var p=R25BikeRider.MountOffset(kind,side);var at=new Vector3(p.X,p.Y,p.Z);
                var mesh=new R25VehicleMesh();mesh.Tube(new[]{at+Vector3.down*.13f,at+Vector3.left*.04f,at+Vector3.up*.13f},.035f);
                mesh.Attach(group,"Glowing boarding handle",glow);
                UI.Zine.ZineTag.Create(group,at+Vector3.up*.26f,"HOLD GRIP");
            }
            return group;
        }
    }
}
#endif
