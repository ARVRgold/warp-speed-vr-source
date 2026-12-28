#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Explosives;
namespace Ashfall.Integration.Playable.Vehicles
{
    // r20 VEHICLES20 (HELI-CRASH-KEEP): a destroyed vehicle (health 0, only from weapons) stays on screen as a charred, smoking wreck
    // until the host's respawn timer republishes it at its pad, instead of vanishing. Presentation only: it has no colliders.
    public sealed class R26VehicleWreck:MonoBehaviour
    {
        public bool Wrecked{get;private set;}
        readonly Dictionary<Renderer,MaterialPropertyBlock> saved=new Dictionary<Renderer,MaterialPropertyBlock>();
        Transform smoke;Material smokeMaterial;
        public static R26VehicleWreck Attach(GameObject host){return host.AddComponent<R26VehicleWreck>();}
        public void Set(bool wrecked)
        {
            if(wrecked==Wrecked)return;Wrecked=wrecked;
            if(wrecked){Tint();if(smoke==null)BuildSmoke();smoke.gameObject.SetActive(true);}
            else{Restore();if(smoke!=null)smoke.gameObject.SetActive(false);}
        }
        void BuildSmoke()
        {
            smokeMaterial=R25ItemArtGeometry.Surface(new Color(.04f,.04f,.04f),0,.1f);
            var m=new R25VehicleMesh();m.Loft(Vector3.zero,Quaternion.Euler(-90,0,0),new[]{0f,.9f,2f},new[]{.18f,.45f,.75f},new[]{.18f,.45f,.75f},2,10);
            smoke=m.Attach(transform,"Wreck smoke column",smokeMaterial).transform;smoke.localPosition=new Vector3(0,.6f,-.3f);
        }
        static bool Skip(Renderer r)
        {
            if(r is LineRenderer||r.GetComponent<TextMesh>()!=null||r.GetComponentInParent<UI.Zine.ZineTag>(true)!=null||r.gameObject.name.IndexOf("burst",System.StringComparison.OrdinalIgnoreCase)>=0)return true;
            var m=r.sharedMaterial;return m!=null&&m.HasProperty("_Color")&&m.color.a<.99f;
        }
        void Tint()
        {
            var burnt=new Color(.05f,.045f,.04f);
            foreach(var r in GetComponentsInChildren<Renderer>(true)){
                if(r==null||Skip(r)||smoke!=null&&r.transform.IsChildOf(smoke))continue;
                var original=new MaterialPropertyBlock();r.GetPropertyBlock(original);saved[r]=original;
                var block=new MaterialPropertyBlock();r.GetPropertyBlock(block);block.SetColor("_BaseColor",burnt);block.SetColor("_Color",burnt);block.SetColor("_EmissionColor",Color.black);r.SetPropertyBlock(block);
            }
        }
        void Restore(){foreach(var pair in saved)if(pair.Key!=null)pair.Key.SetPropertyBlock(pair.Value);saved.Clear();}
        void Update()
        {
            if(!Wrecked||smoke==null)return;
            float t=Time.unscaledTime;smoke.localScale=new Vector3(1+Mathf.Sin(t*2.1f)*.12f,1+Mathf.Sin(t*1.3f)*.2f,1+Mathf.Sin(t*2.1f)*.12f);smoke.localRotation=Quaternion.Euler(0,t*14,0);
        }
        void OnDestroy(){if(smokeMaterial!=null)Destroy(smokeMaterial);if(smoke!=null){var f=smoke.GetComponent<MeshFilter>();if(f!=null)Destroy(f.sharedMesh);}}
    }
}
#endif
