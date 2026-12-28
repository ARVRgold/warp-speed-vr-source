using UnityEngine;
using Ashfall.Integration.Playable.World;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        R26CyberCar roof;
        Vector3 roofLocal,roofWorld;
        internal R26CyberCar TrafficSupport {get{return roof!=null?roof:Climbing!=null?Climbing.HeldCar:null;}}
        uint roofGeneration;
        void RememberCyberRoof(bool supported)
        {
            roof=null;
            if(!supported||R26CyberTraffic.Active==null||!R26CyberTraffic.Active.WithinReach)return;
            Vector3 feet=transform.position;
            RaycastHit hit;
            if(!Physics.Raycast(feet+Vector3.up*.09f,Vector3.down,out hit,.18f,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore)
                ||hit.normal.y<.95f||!hit.collider.TryGetComponent(out roof))return;
            roofWorld=feet;roofLocal=roof.transform.InverseTransformPoint(feet);roofGeneration=roof.Generation;
        }
        void CarryCyberRoof(bool active)
        {
            var car=roof;roof=null;
            if(!active||car==null||!car.Solid||car.Generation!=roofGeneration||(transform.position-roofWorld).sqrMagnitude>.25f)return;
            Vector3 delta=car.transform.TransformPoint(roofLocal)-roofWorld;
            if(delta.sqrMagnitude>1f)return;
            if(!UseSourceHeadHull){body.Move(delta);return;}
            bool overhead;
            var safe=VerifiedHeadMotion(Head.transform.position,delta,true,false,out overhead,true);
            body.enabled=false;transform.position+=safe;body.enabled=true;
            previousSourceHead=Head.transform.position;
        }
    }
}
