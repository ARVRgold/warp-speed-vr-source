#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Original ammo_panel + aim_reticle/reticle_geometry + short-lived main.gd effects.
    // All transforms created here are render children; no camera/controller/bore writes.
    internal sealed class R23GunFeedback:IDisposable
    {
        readonly List<UnityEngine.Object> owned=new List<UnityEngine.Object>();readonly Shader shader;readonly Font font;
        readonly Transform panel,face,blue,hinge,flash,reticle;readonly R27MuzzleFlash flashFx;string flashProfile;readonly TextMesh loaded,reserve;
        Transform reloadSymbol;
        V053Marks marks;readonly Transform[] arms=new Transform[2],impacts=new Transform[8];readonly float[] impactTimes=new float[8];
        readonly Material loadedFont,reserveFont;readonly Mesh quad,cube;int impactCursor;string lastText="";float width=.033f;
        internal static bool PlayerDamageOff; // Actual shared-map warmup; reset by the session every frame.
        public string AmmoText {get{return lastText;}}public Vector3 PanelPosition {get{return panel.position;}}
        public bool PanelVisible {get{return panel.gameObject.activeInHierarchy;}}
        public bool FlashVisible {get{return flash.gameObject.activeSelf;}}public bool ReticleVisible {get{return reticle.gameObject.activeSelf;}}
        public R23GunFeedback(Transform content,Transform bore)
        {
            shader=Resources.Load<Shader>("R23GunFeedback");font=Resources.Load<Font>("R23GodotUI");if(shader==null||font==null)throw new InvalidOperationException("Source gun feedback shader/font missing");
            quad=Quad();cube=Cube();owned.Add(quad);owned.Add(cube);
            panel=Node("ammo panel",content);panel.gameObject.SetActive(false);
            // 0.2.0 (PLAN step 2): the ammo tab is a mask-tape tag with toner numbers and a weapon-family ink edge.
            var dark=Material(Ashfall.Integration.Playable.UI.Zine.ZineTheme.MaskTapeShown,false);face=Part("ammo dark",panel,cube,dark);blue=Part("ammo blue",panel,cube,Material(Ashfall.Integration.Playable.UI.Zine.ZineTheme.Faded,false));
            hinge=Part("ammo hinge",panel,cube,dark);hinge.gameObject.SetActive(false); // Source creates the stem but hides it.
            loadedFont=FontMaterial();reserveFont=FontMaterial();loadedFont.SetColor("_Color",Ashfall.Integration.Playable.UI.Zine.ZineTheme.Toner);reserveFont.SetColor("_Color",Ashfall.Integration.Playable.UI.Zine.ZineTheme.Shadow);loaded=Row("loaded",panel,loadedFont,.0123f);reserve=Row("reserve",panel,reserveFont,-.0097f);
            var flashMaterial=R27MuzzleFlash.CreateMaterial();owned.Add(flashMaterial);flash=Part("muzzle flash",bore,R27MuzzleFlash.CreateMesh(),flashMaterial);owned.Add(flash.GetComponent<MeshFilter>().sharedMesh);flash.gameObject.SetActive(false);flashFx=new R27MuzzleFlash(flash);
            reticle=Node("world crosshair",content);reticle.gameObject.SetActive(false);var black=Material(Color.black,true);black.renderQueue=3119;var red=Material(new Color(1,.045f,.025f),true);red.renderQueue=3120;
            marks=new V053Marks();owned.Add(marks.Dark);owned.Add(marks.Bright);for(int i=0;i<2;i++)arms[i]=Part("crosshair arm "+i,reticle,i==0?marks.Dark:marks.Bright,i==0?black:red);arms[1].localPosition=new Vector3(0,0,-.002f);
            var impactMesh=Sphere();owned.Add(impactMesh);var impactMaterial=Material(Hex("ffe5a0"),false);
            for(int i=0;i<impacts.Length;i++){impacts[i]=Part("impact "+i,content,impactMesh,impactMaterial);impacts[i].gameObject.SetActive(false);}
            // Source scope views include world impacts but exclude gun-mounted art.
            foreach(var child in panel.GetComponentsInChildren<Transform>(true))child.gameObject.layer=18;flash.gameObject.layer=18;
            Font.textureRebuilt+=RefreshFont;
        }
        public void PresentDt11Ammo(Transform sourceModel,int rounds,int pool,bool left,bool visible)
        {
            float scale=sourceModel!=null&&Mathf.Abs(sourceModel.lossyScale.x)>.0001f?Mathf.Abs(sourceModel.lossyScale.x):R24Dt11Definition.Scale;
            PresentAmmo(sourceModel,scale,rounds,pool,left,visible,.06f/scale,.14f/scale,.05f/scale);
        }
        bool ammoLayoutDirty=true;string edgeProfile;
        int displayedRounds=int.MinValue,displayedReserve=int.MinValue;
        public void PresentAmmo(Transform sourceModel,float modelScale,int rounds,int pool,bool left,bool visible,float lateralBase=.06f,float depth=.14f,float height=.05f)
        {
            panel.gameObject.SetActive(visible);if(!visible)return;if(panel.parent!=sourceModel)panel.SetParent(sourceModel,false);
            if(ammoLayoutDirty||displayedRounds!=rounds||displayedReserve!=pool){
                displayedRounds=rounds;displayedReserve=pool;loaded.text=rounds.ToString();reserve.text=R23WeaponFeedbackState.ReserveText(pool);
                lastText=loaded.text+"\n"+reserve.text;
                width=Mathf.Max(.033f,Mathf.Max(Fit(loaded),Fit(reserve))+.004f);
                face.localScale=new Vector3(width+.006f,.044f,.0025f);blue.localScale=new Vector3(.004f,.044f,.0026f);blue.localPosition=new Vector3(-(width+.006f)*.5f+.002f,0,-.0001f);
                ammoLayoutDirty=false;
            }
            if(flashProfile!=edgeProfile){edgeProfile=flashProfile;blue.GetComponent<Renderer>().sharedMaterial.SetColor("_Color",flashProfile==null?Ashfall.Integration.Playable.UI.Zine.ZineTheme.Faded:R26TracerPalette.WarpHue(flashProfile));}
            panel.localPosition=new Vector3((lateralBase+width*.5f/modelScale)*(left?1:-1),height,depth);panel.localRotation=Quaternion.identity;panel.localScale=Vector3.one/modelScale;
        }
        public void PresentFlash(bool visible,Transform sourceBore=null,float physicalLength=.07f,float physicalRadius=.018f,string profile=null){if(profile!=null&&profile!=flashProfile){flashProfile=profile;flashFx.Tint(R26TracerPalette.WarpHue(profile));}if(sourceBore!=null&&flash.parent!=sourceBore)flash.SetParent(sourceBore,false);flashFx.Present(visible,new Vector3(physicalRadius/.018f,physicalRadius/.018f,physicalLength/.07f));}
        public void PresentReticle(Camera head,Vector3 point,Vector3 boreDirection,float widthPixels,bool visible,bool magnum=false,bool supported=false,bool bracket=false,bool yellowUnsupported=false,bool sourceReload=false,string gun=null)
        {
            if(reloadSymbol!=null)reloadSymbol.gameObject.SetActive(false);reticle.gameObject.SetActive(visible);if(!visible)return;
            Vector3 up=Vector3.up;if(Vector3.Cross(head.transform.forward,up).sqrMagnitude<.0001f)up=Vector3.forward;
            float distance;point=VisibleAimPoint(head,point,out distance);
            reticle.SetPositionAndRotation(point-boreDirection*.015f,Quaternion.LookRotation(head.transform.forward,up));float size=Mathf.Clamp(distance*.010f,.010f,.60f)*4;reticle.localScale=Vector3.one*size;
            if(sourceReload){if(reloadSymbol==null){var glyph=SourceReloadMesh();owned.Add(glyph);reloadSymbol=Part("source circular reload glyph",reticle,glyph,Material(new Color(1,.88f,0),true));}reloadSymbol.gameObject.SetActive(true);reloadSymbol.localPosition=new Vector3(0,0,-.01f/size);}
            // 0.5.3: every gun has its own small sign (V053Marks). Still told by color: gray, nothing can hurt here; yellow, a second hand would help.
            var ink=marks.Show(gun,widthPixels);arms[1].GetComponent<Renderer>().sharedMaterial.SetColor("_Color",PlayerDamageOff?new Color(.72f,.76f,.78f):sourceReload||(yellowUnsupported||magnum)&&!supported?new Color(1,.86f,.08f):ink);
        }
        // Preserve the apparent direction of the aim point when it outlasts the view.
        internal static Vector3 VisibleAimPoint(Camera head,Vector3 point,out float distance)
        {
            Vector3 eye=head.transform.position,toTarget=point-eye;float targetDistance=toTarget.magnitude;
            distance=Mathf.Min(targetDistance,Mathf.Min(50,head.farClipPlane*.9f));
            return distance<targetDistance?eye+toTarget*(distance/targetDistance):point;
        }
        Mesh SourceReloadMesh(){const float unit=1/(1147.17f*.04f);var vertices=new List<Vector3>();var indices=new List<int>();for(int i=0;i<28;i++){float aa=(45+i*285f/28)*Mathf.Deg2Rad,bb=(45+(i+1)*285f/28)*Mathf.Deg2Rad;Vector2 a=new Vector2(Mathf.Cos(aa),Mathf.Sin(aa))*12,b=new Vector2(Mathf.Cos(bb),Mathf.Sin(bb))*12,side=new Vector2(-(b-a).y,(b-a).x).normalized*1.5f;int start=vertices.Count;foreach(var v in new[]{a-side,a+side,b+side,a-side,b+side,b-side})vertices.Add(new Vector3(v.x*unit,v.y*unit,0));for(int n=0;n<6;n++)indices.Add(start+n);}int tri=vertices.Count;foreach(var p in new[]{new Vector2(13,5),new Vector2(4,6),new Vector2(11,14)})vertices.Add(new Vector3(p.x*unit,p.y*unit,0));indices.Add(tri);indices.Add(tri+1);indices.Add(tri+2);return Make(vertices.ToArray(),indices.ToArray(),null);}
        public void Impact(Vector3 point,Vector3 normal,float now){int i=impactCursor++%impacts.Length;impacts[i].position=point+normal*.025f;impacts[i].localScale=Vector3.one;impacts[i].gameObject.SetActive(true);impactTimes[i]=now+R23WeaponFeedbackState.ImpactSeconds;}
        public void Tick(float now){for(int i=0;i<impacts.Length;i++)if(now>=impactTimes[i])impacts[i].gameObject.SetActive(false);}
        public void HideHeldPresentation(){panel.gameObject.SetActive(false);flash.gameObject.SetActive(false);reticle.gameObject.SetActive(false);}
        public void Hide(){if(panel!=null)panel.gameObject.SetActive(false);if(flash!=null)flash.gameObject.SetActive(false);if(flashFx!=null)flashFx.Smoke.Hide();if(reticle!=null)reticle.gameObject.SetActive(false);for(int i=0;i<impacts.Length;i++)if(impacts[i]!=null)impacts[i].gameObject.SetActive(false);}
        void RefreshFont(Font value){if(value!=font)return;ammoLayoutDirty=true;loadedFont.SetTexture("_MainTex",font.material.mainTexture);reserveFont.SetTexture("_MainTex",font.material.mainTexture);}
        float Fit(TextMesh row){font.RequestCharactersInTexture(row.text,row.fontSize,FontStyle.Bold);RefreshFont(font);var size=row.GetComponent<Renderer>().localBounds.size;if(size.y<=.000001f||size.x<=0)return .029f;float factor=(38*.00055f)/size.y;row.transform.localScale=Vector3.one*factor;return size.x*factor;}
        Material FontMaterial(){var m=Material(Color.white,false);m.SetTexture("_MainTex",font.material.mainTexture);m.SetFloat("_Font",1);m.SetFloat("_Cull",2);m.renderQueue=3025;return m;}
        Material Material(Color color,bool overlay){var m=new Material(shader);owned.Add(m);m.SetColor("_Color",color);m.SetFloat("_Depth",overlay?8:4);m.SetFloat("_Cull",0);m.renderQueue=overlay?3120:3020;return m;}
        static Transform Node(string name,Transform parent){var go=new GameObject("R23 feedback "+name);go.layer=19;go.transform.SetParent(parent,false);return go.transform;}
        static Transform Part(string name,Transform parent,Mesh mesh,Material material){var t=Node(name,parent);t.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;var renderer=t.gameObject.AddComponent<MeshRenderer>();renderer.sharedMaterial=material;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;return t;}
        TextMesh Row(string name,Transform parent,Material material,float y){var t=Node("ammo "+name,parent);t.localPosition=new Vector3(0,y,-.0038f);var row=t.gameObject.AddComponent<TextMesh>();row.font=font;row.fontStyle=FontStyle.Bold;row.fontSize=96;row.characterSize=1;row.anchor=TextAnchor.MiddleCenter;row.alignment=TextAlignment.Center;row.color=Color.white;row.richText=false;t.GetComponent<MeshRenderer>().sharedMaterial=material;return row;}
        static Mesh Quad(){return Make(new[]{new Vector3(-.5f,-.5f,0),new Vector3(.5f,-.5f,0),new Vector3(.5f,.5f,0),new Vector3(-.5f,.5f,0)},new[]{0,2,1,0,3,2},new[]{Vector2.zero,Vector2.right,Vector2.one,Vector2.up});}
        static Mesh Cube(){var v=new List<Vector3>();var t=new List<int>();foreach(var normal in new[]{Vector3.right,Vector3.left,Vector3.up,Vector3.down,Vector3.forward,Vector3.back}){Vector3 a=Mathf.Abs(normal.y)>.5f?Vector3.right:Vector3.up,b=Vector3.Cross(normal,a);int start=v.Count;foreach(var xy in new[]{new Vector2(-1,-1),new Vector2(1,-1),new Vector2(1,1),new Vector2(-1,1)})v.Add((normal+a*xy.x+b*xy.y)*.5f);foreach(int n in new[]{0,1,2,0,2,3})t.Add(start+n);}return Make(v.ToArray(),t.ToArray(),null);}
        static Mesh Rod(){var v=new List<Vector3>();var t=new List<int>();for(int i=0;i<5;i++){float a=i*Mathf.PI*2/5,b=(i+1)*Mathf.PI*2/5;int start=v.Count;v.Add(new Vector3(Mathf.Cos(a)*.018f,Mathf.Sin(a)*.018f,0));v.Add(new Vector3(Mathf.Cos(b)*.018f,Mathf.Sin(b)*.018f,0));v.Add(new Vector3(Mathf.Cos(b)*.018f,Mathf.Sin(b)*.018f,.07f));v.Add(new Vector3(Mathf.Cos(a)*.018f,Mathf.Sin(a)*.018f,.07f));foreach(int n in new[]{0,2,1,0,3,2})t.Add(start+n);}return Make(v.ToArray(),t.ToArray(),null);}
        static Mesh Sphere(){const int x=8,y=6;var v=new Vector3[(x+1)*(y+1)];var t=new List<int>();for(int i=0;i<=y;i++)for(int j=0;j<=x;j++){float a=i*Mathf.PI/y,b=j*Mathf.PI*2/x;v[i*(x+1)+j]=new Vector3(Mathf.Sin(a)*Mathf.Cos(b),Mathf.Cos(a),Mathf.Sin(a)*Mathf.Sin(b))*.045f;if(i<y&&j<x){int n=i*(x+1)+j;foreach(int k in new[]{n,n+x+1,n+1,n+1,n+x+1,n+x+2})t.Add(k);}}return Make(v,t.ToArray(),null);}
        static Mesh Make(Vector3[] vertices,int[] triangles,Vector2[] uv){var mesh=new Mesh();mesh.name="R23 original feedback geometry";mesh.vertices=vertices;mesh.triangles=triangles;if(uv!=null)mesh.uv=uv;mesh.RecalculateBounds();return mesh;}
        static Color Hex(string text){Color c;ColorUtility.TryParseHtmlString("#"+text,out c);return c;}
        public void Dispose(){Font.textureRebuilt-=RefreshFont;Hide();if(flashFx!=null)flashFx.Smoke.Dispose();if(panel!=null)UnityEngine.Object.Destroy(panel.gameObject);if(flash!=null)UnityEngine.Object.Destroy(flash.gameObject);if(reticle!=null)UnityEngine.Object.Destroy(reticle.gameObject);foreach(var impact in impacts)if(impact!=null)UnityEngine.Object.Destroy(impact.gameObject);foreach(var item in owned)UnityEngine.Object.Destroy(item);owned.Clear();}
    }
}
#endif
