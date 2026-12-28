#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable
{
    // DEATH-RAGDOLL (r23): the dying player's view washes to grey (Pop1 style) while the body falls,
    // then settles to a lighter grey for the rest of the downed/dead ghost state.
    // Quest cost: one 12-triangle head-locked box, one alpha-blended layer, no post-process pass and
    // no extra camera. Drawn after the world (queue 4050) and before the HUD (4100+), so text stays sharp.
    public sealed class R26DeathGrayScreen:MonoBehaviour
    {
        public const float Peak=.62f,Rest=.34f,FadeIn=.25f,Hold=2.75f,Settle=1,FadeOut=.35f,Gray=.43f;
        Material material;float startedAt=-1,endedAt=-1,endFrom;
        public float Alpha{get;private set;}
        public bool Active{get{return gameObject.activeSelf&&Alpha>0;}}
        // Pure timing profile, seconds since death.
        public static float Profile(float since)
        {
            if(float.IsNaN(since)||since<=0)return 0;
            if(since<FadeIn)return Peak*since/FadeIn;
            if(since<FadeIn+Hold)return Peak;
            return Mathf.Lerp(Peak,Rest,(since-FadeIn-Hold)/Settle);
        }
        internal static R26DeathGrayScreen Create(Transform eye)
        {
            var node=new GameObject("R26 death grey screen");node.layer=18;node.transform.SetParent(eye,false);node.transform.localScale=Vector3.one*.5f;
            var screen=node.AddComponent<R26DeathGrayScreen>();
            screen.material=new Material(Resources.Load<Shader>("R23GunFeedback"));screen.material.name="R26 death grey";
            screen.material.SetFloat("_Depth",(float)CompareFunction.Always);screen.material.SetFloat("_Cull",(float)CullMode.Off);screen.material.renderQueue=4050;
            node.AddComponent<MeshFilter>().sharedMesh=Box();var view=node.AddComponent<MeshRenderer>();view.sharedMaterial=screen.material;
            view.shadowCastingMode=ShadowCastingMode.Off;view.receiveShadows=false;view.lightProbeUsage=LightProbeUsage.Off;view.reflectionProbeUsage=ReflectionProbeUsage.Off;
            screen.Apply(0);node.SetActive(false);return screen;
        }
        static Mesh box;
        static Mesh Box()
        {
            if(box!=null)return box;box=new Mesh();box.name="R26 death grey box";
            var v=new Vector3[8];for(int i=0;i<8;i++)v[i]=new Vector3((i&1)==0?-1:1,(i&2)==0?-1:1,(i&4)==0?-1:1);
            box.vertices=v;box.uv=new Vector2[8];
            box.triangles=new[]{0,2,1,1,2,3,4,5,6,5,7,6,0,1,4,1,5,4,2,6,3,3,6,7,0,4,2,2,4,6,1,3,5,3,7,5};
            box.bounds=new Bounds(Vector3.zero,Vector3.one*4);return box;
        }
        public void Begin(){startedAt=Time.unscaledTime;endedAt=-1;gameObject.SetActive(true);Apply(0);}
        public void End(){if(endedAt>=0||!gameObject.activeSelf)return;endFrom=Alpha;endedAt=Time.unscaledTime;startedAt=-1;}
        public void Clear(){startedAt=endedAt=-1;Apply(0);gameObject.SetActive(false);}
        void LateUpdate()
        {
            float alpha=endedAt>=0?endFrom*(1-Mathf.Clamp01((Time.unscaledTime-endedAt)/FadeOut)):startedAt>=0?Profile(Time.unscaledTime-startedAt):0;
            Apply(alpha);if(alpha<=0&&startedAt<0){endedAt=-1;gameObject.SetActive(false);}
        }
        void Apply(float alpha){Alpha=alpha;if(material!=null)material.SetColor("_Color",new Color(Gray,Gray,Gray,alpha));}
        void OnDestroy(){if(material!=null)Destroy(material);}
    }
}
#endif
