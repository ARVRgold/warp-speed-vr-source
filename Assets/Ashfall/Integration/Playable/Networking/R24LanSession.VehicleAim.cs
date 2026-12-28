#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Vehicles;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Explosives;
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        const int AimMask=(1<<0)|(1<<8);
        GameObject reticle;MeshRenderer reticleRenderer;
        readonly Material[] vehicleReticleMaterials=new Material[4];
        R23Audio vehicleGunAudio;Transform vehicleGunMuzzle;bool vehicleGunAudioLoading;
        string sentAimVehicle;float nextVehicleAimSend;float sentAimYaw=999,sentAimPitch=999,sentHull=999;
        void BindVehicleAim()
        {
            root.Rig.FireTank=delegate(string id){
                if(peer==null)return FireLocalTank(id);
                PublishRawTracking();
                return peer.Lobby.RequestTankFireAimed(id,root.Rig.TankAimYaw,root.Rig.TankAimPitch,root.Rig.VehicleHullYaw);
            };
            root.Rig.FireVehicleGun=FireVehicleGunLocal;
        }
        bool FireVehicleGunLocal(string id,Vector3 origin,Vector3 direction)
        {
            if(peer!=null){
                PublishRawTracking();
                if(!peer.Lobby.RequestVehicleGun(id,V(origin),V(direction)))return false;
            }
            PresentMountedBullet(id,origin,direction);
            PlayVehicleGun(origin);return true;
        }
        void PlayVehicleGun(Vector3 at)
        {
            if(vehicleGunAudio==null){vehicleGunMuzzle=new GameObject("R5 vehicle gun muzzle").transform;vehicleGunMuzzle.SetParent(transform,false);vehicleGunAudio=new R23Audio(vehicleGunMuzzle,vehicleGunMuzzle);}
            if(!vehicleGunAudioLoading){vehicleGunAudioLoading=true;StartCoroutine(vehicleGunAudio.Load("m60"));}
            vehicleGunMuzzle.position=at;vehicleGunAudio.Play("m60","shot",true);
        }
        void TickVehicleAim()
        {
            var rig=root==null?null:root.Rig;
            string id=rig==null?null:rig.RidingVehicleId;
            if(id==null||rig.VehicleBoarding||!rig.VehicleAimReady){sentAimVehicle=null;ShowReticle(false,Vector3.zero);return;}
            bool tank=rig.RidingKind=="tank";
            if(peer!=null&&Time.unscaledTime>=nextVehicleAimSend){
                float yaw=tank?rig.TankAimYaw:rig.VehicleGunYaw,pitch=tank?rig.TankAimPitch:rig.VehicleGunPitch,hull=tank?rig.VehicleHullYaw:0;
                if(id!=sentAimVehicle||Mathf.Abs(Mathf.DeltaAngle(yaw,sentAimYaw))>.5f||Mathf.Abs(pitch-sentAimPitch)>.5f||Mathf.Abs(Mathf.DeltaAngle(hull,sentHull))>.5f){
                    if(peer.Lobby.RequestVehicleAim(id,yaw,pitch,hull)){sentAimVehicle=id;sentAimYaw=yaw;sentAimPitch=pitch;sentHull=hull;nextVehicleAimSend=Time.unscaledTime+.1f;}
                }
            }
            Ray ray=rig.VehicleGunRay;
            bool openSight=!Physics.Raycast(ray,out var aim,R24LanLobby.VehicleGunRange,AimMask,QueryTriggerInteraction.Ignore);
            Vector3 dot=openSight?ray.GetPoint(R24LanLobby.VehicleGunRange):aim.point;
            if(tank){
                Vector3 at=ray.origin,velocity=ray.direction*45;
                const float dt=.05f;
                Vector3 gravity=Vector3.down*R23GrenadeMath.Gravity;
                // A clear upward sight uses the aim direction when the rising shell has no contact.
                int steps=openSight&&velocity.y>0?Mathf.Min(160,Mathf.CeilToInt(velocity.y/(-gravity.y*dt))):160;
                for(int i=0;i<steps;i++){
                    Vector3 next=at+(velocity+gravity*(dt*.5f))*dt;velocity+=gravity*dt;
                    if(Physics.Linecast(at,next,out var hit,AimMask,QueryTriggerInteraction.Ignore)){dot=hit.point;break;}
                    at=next;
                }
            }
            ShowReticle(true,dot,rig.VehicleAimLimited,tank||openSight);
        }
        Material VehicleReticleSurface(bool limited,bool overlay)
        {
            int slot=(overlay?2:0)+(limited?1:0);
            if(vehicleReticleMaterials[slot]!=null)return vehicleReticleMaterials[slot];
            var material=new Material(Resources.Load<Shader>("R23GunFeedback"));
            material.SetColor("_Color",limited?new Color(1,.73f,.12f):new Color(1,.19f,.12f));
            material.SetFloat("_Depth",overlay?(float)CompareFunction.Always:(float)CompareFunction.LessEqual);
            if(overlay)material.renderQueue=3120;
            return vehicleReticleMaterials[slot]=material;
        }
        void ShowReticle(bool show,Vector3 at,bool limited=false,bool overlay=false)
        {
            if(!show){if(reticle!=null)reticle.SetActive(false);return;}
            if(reticle==null)
            {
                reticle=new GameObject("R5 vehicle aim reticle");reticle.transform.SetParent(transform,false);
                var core=GameObject.CreatePrimitive(PrimitiveType.Sphere);core.name="R5 reticle dot";DestroyImmediate(core.GetComponent<Collider>());core.transform.SetParent(reticle.transform,false);core.transform.localScale=Vector3.one*.12f;reticleRenderer=core.GetComponent<MeshRenderer>();reticleRenderer.shadowCastingMode=ShadowCastingMode.Off;reticleRenderer.receiveShadows=false;reticleRenderer.allowOcclusionWhenDynamic=false;
            }
            float distance=10;
            if(root!=null&&root.Rig!=null&&root.Rig.Head!=null)at=R23GunFeedback.VisibleAimPoint(root.Rig.Head,at,out distance);
            reticle.SetActive(true);reticle.transform.position=at;reticleRenderer.sharedMaterial=VehicleReticleSurface(limited,overlay);
            reticle.transform.localScale=Vector3.one*Mathf.Clamp(distance/12f,.35f,6f);
        }
        void ClearVehicleAim()
        {
            if(reticle!=null)Destroy(reticle);reticle=null;reticleRenderer=null;
            for(int i=0;i<vehicleReticleMaterials.Length;i++){if(vehicleReticleMaterials[i]!=null)Destroy(vehicleReticleMaterials[i]);vehicleReticleMaterials[i]=null;}
            sentAimVehicle=null;nextVehicleAimSend=0;
        }
    }
}
#endif
