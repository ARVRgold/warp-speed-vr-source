#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;using Ashfall.Integration.Playable.Networking;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        // HITBOX (r23): a remote aim entry may carry the rendered avatar's body volumes (the same
        // per-bone capsules the host tests); heads without a body keep the three-sphere volumes.
        readonly R26BodyHitVolumes[] remoteAimBodies=new R26BodyHitVolumes[R26RemoteAimVolumes.Capacity];
        public bool AddRemoteAimBody(Transform head,R26BodyHitVolumes body)
        {
            int slot=remoteAimCount;if(!AddRemoteAim(head))return false;remoteAimBodies[slot]=body;return true;
        }
        float RemoteAimDistance(int i,Vector3 origin,Vector3 unit,Vector3 h)
        {
            var body=remoteAimBodies[i];
            if(body==null)return R26RemoteAimVolumes.Nearest(origin.x,origin.y,origin.z,unit.x,unit.y,unit.z,h.x,h.y,h.z);
            int part;return body.Raycast(new Float3(origin.x,origin.y,origin.z),new Float3(unit.x,unit.y,unit.z),float.PositiveInfinity,out part);
        }
    }
}
#endif
