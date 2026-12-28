#if UNITY_6000_0_OR_NEWER
using UnityEngine;using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanRemoteAvatar
    {
        bool teamNameAllowed,teamBarsAllowed;Transform teamBars;Mesh teamBarsMesh;Material teamBarsMaterial;
        readonly Vector3[] teamBarVertices=new Vector3[16];readonly Color[] teamBarColors=new Color[16];
        static readonly int[] TeamBarIndices={0,2,1,0,3,2,4,6,5,4,7,6,8,10,9,8,11,10,12,14,13,12,15,14};
        float teamHealth=-1,teamShield=-1;
        public bool TeamNameVisible{get{return nameTag!=null&&nameTag.gameObject.activeInHierarchy;}}
        public bool TeamBarsVisible{get{return teamBars!=null&&teamBars.gameObject.activeInHierarchy;}}
        public float TeamHealth{get{return teamHealth;}}public float TeamShield{get{return teamShield;}}
        internal void ReceiveTeamVisibility(bool showName,bool showBars,R24LanHealthState health)
        {
            ReceiveTeamVitals(showName,showBars&&health!=null&&health.Connected,health==null?0:health.Health,health==null?0:health.Shield);
        }
        /// <summary>0.5.4, THE PIT: one big bar to be read at a glance across a room (green, gold, red; a blue strip under it for armor).</summary>
        bool teamBig,teamDown;
        internal void ReceivePitVitals(float hp,float armor,bool down){ReceiveTeamVitals(true,true,down?0:Mathf.Max(hp,1),armor*2,true,down);}
        internal void ReceiveTeamVitals(bool showName,bool showBars,float hp,float shield,bool big=false,bool down=false)
        {
            teamNameAllowed=showName;teamBarsAllowed=showName&&showBars;
            if(!teamBarsAllowed)return;
            if(teamBars==null)
            {
                teamBars=new GameObject("Teammate health and shield").transform;teamBars.SetParent(nameTag,false);teamBars.gameObject.layer=18;
                teamBarsMesh=new Mesh{name="Two compact teammate vitals"};teamBarsMesh.MarkDynamic();teamBars.gameObject.AddComponent<MeshFilter>().sharedMesh=teamBarsMesh;
                teamBarsMaterial=new Material(Resources.Load<Shader>("R26TeamVisBars"));var renderer=teamBars.gameObject.AddComponent<MeshRenderer>();renderer.sharedMaterial=teamBarsMaterial;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;
            }
            if(teamHealth==hp&&teamShield==shield&&teamBig==big&&teamDown==down)return;teamHealth=hp;teamShield=shield;teamBig=big;teamDown=down;
            if(big)
            {
                const float wide=.80f,inner=.772f;float share=Mathf.Clamp01(hp/100);
                TeamBarQuad(0,-.094f,wide,new Color(.05f,.05f,.07f),0,.112f,wide);
                TeamBarQuad(4,-.108f,inner,down?new Color(.95f,.16f,.20f):new Color(.30f,.30f,.34f),-.001f,.084f,inner);
                TeamBarQuad(8,-.108f,inner*share,share>.5f?new Color(.25f,1,.45f):share>.25f?new Color(1,.80f,.20f):new Color(1,.30f,.25f),-.002f,.084f,inner);
                TeamBarQuad(12,-.213f,inner*Mathf.Clamp01(shield/100),new Color(.25f,.7f,1),-.002f,.030f,inner);
            }
            else
            {
            TeamBarQuad(0,-.12f,.44f,new Color(.08f,.10f,.13f),0);TeamBarQuad(4,-.16f,.44f,new Color(.08f,.10f,.13f),0);
            TeamBarQuad(8,-.12f,.44f*Mathf.Clamp01(teamHealth/100),new Color(.25f,1,.45f),-.001f);TeamBarQuad(12,-.16f,.44f*Mathf.Clamp01(teamShield/100),new Color(.25f,.7f,1),-.001f);
            }
            teamBarsMesh.vertices=teamBarVertices;teamBarsMesh.colors=teamBarColors;teamBarsMesh.triangles=TeamBarIndices;teamBarsMesh.RecalculateBounds();
        }
        void TeamBarQuad(int n,float y,float width,Color tint,float z,float tall=.025f,float whole=.44f)
        {
            float from=-whole*.5f;
            teamBarVertices[n]=new Vector3(from,y,z);teamBarVertices[n+1]=new Vector3(from,y-tall,z);teamBarVertices[n+2]=new Vector3(from+width,y-tall,z);teamBarVertices[n+3]=new Vector3(from+width,y,z);for(int i=0;i<4;i++)teamBarColors[n+i]=tint;
        }
        const float TagClear=.36f; // from the eyes to just above the ears, horns and hair
        void PresentTeamTag()
        {
            bool show=Visible&&(target.Tracked||Away)&&teamNameAllowed;if(nameTag.gameObject.activeSelf!=show)nameTag.gameObject.SetActive(show);
            if(teamBars!=null&&teamBars.gameObject.activeSelf!=teamBarsAllowed)teamBars.gameObject.SetActive(teamBarsAllowed);
            // 0.3.0: the tag grows with distance, so it is lifted by its own height: the bars end above the crown instead of across the bigger faces.
            nameTag.position=head.position+Vector3.up*.35f;PresentCard();
            if(viewer!=null){float distance=Vector3.Distance(nameTag.position,viewer.transform.position);nameTag.rotation=Quaternion.LookRotation(nameTag.position-viewer.transform.position,Vector3.up);float size=teamBarsAllowed&&teamBig?Mathf.Clamp(Mathf.Pow(distance/5,.85f),.5f,4):Mathf.Clamp(distance/12,1,3);nameTag.localScale=Vector3.one*size;nameTag.position=head.position+Vector3.up*(TagClear+(teamBarsAllowed?teamBig?.25f:.19f:.07f)*size);}
        }
        void DisposeTeamTag(){DisposeCard();if(teamBarsMesh!=null)Destroy(teamBarsMesh);if(teamBarsMaterial!=null)Destroy(teamBarsMaterial);}
    }
}
#endif
