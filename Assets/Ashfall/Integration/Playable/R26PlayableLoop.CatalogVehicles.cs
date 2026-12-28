#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.UI;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        void ApplyCreativeVehicle(R24CreativeRequest request)
        {
            int hand=request.Hand;
            if(!(hand==0?Rig.LeftInput.Tracked:Rig.RightInput.Tracked)||LanSession==null)return;

            Vector3 forward=Vector3.ProjectOnPlane(Rig.Head.transform.forward,Vector3.up);
            if(forward.sqrMagnitude<.001f)forward=Rig.transform.forward;
            Vector3 desired=Rig.transform.position+forward.normalized*1.65f;
            string name=request.Value=="hoverbike"?"BIKE":request.Value.ToUpperInvariant();
            if(LanSession.Lobby!=null)
            {
                bool queued=LanSession.QueueCatalog(request,hand,desired);
                LastCreativeResult=queued?"waiting for host vehicle":"host vehicle request refused";
                UI.SetLoadoutStatus(queued?"VEHICLE REQUESTED / WAITING FOR HOST":"VEHICLE UNAVAILABLE / CHECK SETTINGS AND CLEARANCE");
                return;
            }
            bool spawned=LanSession.SpawnOfflineCatalogVehicle(request.Value,desired);
            LastCreativeResult=spawned?"spawned vehicle/"+request.Value:"offline vehicle request refused";
            UI.SetLoadoutStatus(spawned?"SPAWNED "+name:"VEHICLE UNAVAILABLE / CHECK SETTINGS AND CLEARANCE");
        }
    }
}
#endif
