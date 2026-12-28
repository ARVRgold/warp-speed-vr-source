#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.UI
{
    [DefaultExecutionOrder(1500)]
    sealed class R26HitVignette:MonoBehaviour
    {
        const float FadeSeconds=.36f;
        /// <summary>Off in 0.2.0: the band and damage arc replace the full-view red flash.</summary>
        internal static bool FullViewFlash=false;
        static readonly int VignetteAlpha=Shader.PropertyToID("_VignetteAlpha");
        R23PlayableLoop root;
        R23HandsWeapons gameplay;
        Mesh quad;
        Material material;
        R24LanLobby room;
        R24LanHealthState observed;
        double flashedAt;
        float peak;

        internal void Initialize(R23PlayableLoop loop)
        {
            root=loop;
            gameplay=loop.Gameplay;
            gameplay.PlayerPoolLost+=OnLocalLoss;
            material=new Material(Resources.Load<Shader>("R26ZoneVignette"));
            material.renderQueue++;
            quad=new Mesh{name="Hit vignette quad"};
            quad.vertices=new[]{new Vector3(-.5f,-.5f,0),new Vector3(.5f,-.5f,0),new Vector3(.5f,.5f,0),new Vector3(-.5f,.5f,0)};
            quad.triangles=new[]{0,2,1,0,3,2};
            quad.RecalculateBounds();
        }

        internal void Clear(){room=null;observed=null;peak=0;}

        void OnLocalLoss(float health,float shield)
        {
            if((root.LanSession==null||root.LanSession.Lobby==null)&&root.IncomingDamageVisible)
                Flash(health+shield,Time.unscaledTimeAsDouble);
        }

        float Strength(double now)
        {
            float remaining=Mathf.Clamp01(1-(float)(now-flashedAt)/FadeSeconds);
            return peak*remaining*remaining;
        }

        void Flash(double damage,double now)
        {
            if(damage<=0)return;
            peak=Mathf.Max(Strength(now),Mathf.Min(.65f,.10f+(float)damage*.012f));
            flashedAt=now;
        }

        void ObserveRoom(double now,bool visible)
        {
            var lobby=root.LanSession==null?null:root.LanSession.Lobby;
            if(room!=lobby){Clear();room=lobby;}
            if(room==null)return;
            R24LanHealthState current;
            if(!room.TryReadHealth(room.OwnActor,out current))return;
            if(observed!=null&&observed.Epoch==current.Epoch&&observed.LifeGeneration==current.LifeGeneration)
            {
                if(visible)Flash(current.PoolDamage-observed.PoolDamage,now);
            }
            else peak=0;
            observed=current;
        }

        void LateUpdate()
        {
            if(root==null)return;
            bool visible=root.IncomingDamageVisible;
            double now=Time.unscaledTimeAsDouble;
            ObserveRoom(now,visible);
            if(!visible){peak=0;return;}
            float strength=Strength(now);
            // 0.2.0 (PLAN step 2, DESIGN §8): no full-screen red. Hits show as the damage arc around the crosshair and the
            // HEALTH tape tearing when low; the flash timing above still runs so its state stays observable.
            if(strength<=0||!FullViewFlash)return;
            var head=root.Rig.Head;
            material.SetVector(VignetteAlpha,new Vector4(0,strength,0,0));
            var pose=Matrix4x4.TRS(head.transform.position+head.transform.forward*(head.nearClipPlane+.1f),head.transform.rotation,Vector3.one);
            Graphics.DrawMesh(quad,pose,material,0,head,0,null,ShadowCastingMode.Off,false,null,false);
        }

        void OnDestroy()
        {
            if(gameplay!=null)gameplay.PlayerPoolLost-=OnLocalLoss;
            if(quad!=null)Destroy(quad);
            if(material!=null)Destroy(material);
        }
    }
}
#endif
