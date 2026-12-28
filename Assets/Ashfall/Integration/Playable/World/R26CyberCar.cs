using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    // A single kinematic compound per car. The lower box covers the hood and
    // trunk and the upper box matches the cabin of each of the three meshes.
    public sealed partial class R26CyberCar : MonoBehaviour
    {
        internal byte Id {get;private set;}
        Rigidbody chassis;
        bool solid;
        internal uint Generation {get; private set;}
        internal bool Solid {get{return solid && isActiveAndEnabled;}}
        static readonly Collider[] buildHits=new Collider[8];
        float halfLen=2.36f,halfWid=.90f;
        internal void Initialize(int model,byte id)
        {
            Id=id;chassis=gameObject.AddComponent<Rigidbody>();chassis.isKinematic=true;chassis.useGravity=false;
            float halfLength=model==2?1.85f:2.36f;
            halfLen=halfLength;halfWid=model==2?.85f:.90f;
            AddBox(.12f,.92f,0,halfLength,halfWid);
            if(model==1)AddBox(.92f,2.13f,-.50f,1.58f,.80f);
            else AddBox(.92f,model==0?1.60f:1.42f,-.20f,model==0?.87f:.72f,.65f);
            chassis.detectCollisions=false;
        }
        internal void SmashOverlappingBuilds(R23PlayableLoop loop,Networking.R24LanLobby lobby)
        {
            if(!Solid||loop==null||loop.Activities==null)return;
            Vector3 center=transform.TransformPoint(new Vector3(0f,1.0f,0f));
            Vector3 extents=new Vector3(halfWid+.05f,.95f,halfLen+.05f);
            int hits=Physics.OverlapBoxNonAlloc(center,extents,buildHits,transform.rotation,1<<8,QueryTriggerInteraction.Ignore);
            for(int i=0;i<hits;i++)
            {
                var col=buildHits[i];
                if(col==null)continue;
                if(lobby!=null&&lobby.State==Networking.R24LanLobbyState.Hosting)
                {
                    if(loop.Activities.TryReadPanelId(col,out string panelId))
                        lobby.DamageSharedPanelFromWorld(panelId,9999f);
                }
                else
                {
                    loop.Activities.TryDamageCollider(col,9999f);
                }
            }
        }
        void AddBox(float bottom,float top,float z,float halfLength,float halfWidth)
        {
            var box=gameObject.AddComponent<BoxCollider>();
            box.center=new Vector3(0,(bottom+top)*.5f,z);
            box.size=new Vector3(2*halfWidth,top-bottom,2*halfLength);
        }
        internal void Place(Vector3 position,Quaternion rotation,bool visible,bool physical)
        {
            if(solid!=physical){solid=physical;chassis.detectCollisions=solid;Generation++;}
            if(!visible&&!physical)return;
            if(solid && (position-transform.localPosition).sqrMagnitude>1f)Generation++;
            transform.SetLocalPositionAndRotation(position,rotation);
        }
    }
}
