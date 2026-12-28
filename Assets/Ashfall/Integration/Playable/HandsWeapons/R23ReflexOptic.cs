#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Port of common_reflex_090 + authored_reflex_sight: explicit MK18 holographic mount.
    // The bore remains the tracked weapon's muzzle. The shader projects that target for each eye.
    internal sealed class R23ReflexOptic : MonoBehaviour
    {
        readonly List<Material> materials=new List<Material>();
        Material reticle;
        Mesh rings,secondaryRing;
        Transform nativeWindow,importedWindow;
        Material importedDot;
        Transform generatedHousing;
        string skinProfile;
        float baseRearHeight;
        readonly Dictionary<Transform,Vector3> ringHomes=new Dictionary<Transform,Vector3>();
        readonly List<GameObject> ringParts=new List<GameObject>();
        public Transform Window {get{return importedWindow!=null && importedWindow.gameObject.activeSelf ? importedWindow : nativeWindow;}}
        public static R23ReflexOptic Bind(Transform model,string profile,Transform bore)
        {
            var optic=model.GetComponent<R23ReflexOptic>();
            if(optic==null){
                switch(profile){
                    case "ump":case "p90":case "m60":case "mg338":case "s85":break;
                    default:return null;
                }
                optic=model.gameObject.AddComponent<R23ReflexOptic>();
            }
            optic.muzzle=bore;
            var catalog=model.GetComponent<SourceCatalog5Optics>();
            if(catalog!=null && catalog.RingAssembly!=null){
                optic.ringParts.Add(catalog.RingAssembly.gameObject);
                optic.RearReference=catalog.RearReference;optic.FrontReference=catalog.FrontReference;
            }
            optic.Wear(profile);
            if(optic.RearReference!=null){
                optic.baseRearHeight=model.InverseTransformPoint(optic.RearReference.position).y;
                foreach(var part in optic.ringParts)
                    if(part.transform.parent==model)optic.ringHomes[part.transform]=part.transform.localPosition;
                foreach(var mark in new[]{optic.FrontReference,optic.RearReference})
                    if(mark!=null && mark.parent==model)optic.ringHomes[mark]=mark.localPosition;
            }
            optic.SyncWindow();
            return optic;
        }
        // 0.4.1: the housing is one mesh that belongs to the gun (R41SightHousing): it wears the gun's skin, and the mark wears its color.
        MeshFilter housing;float housingA,housingB,housingFoot,housingGrow,housingUnit=1;bool worn;
        internal void Wear(string profile)
        {
            skinProfile=profile;if(!worn){worn=true;R26WeaponSkins.Changed+=SyncWindow;R26WeaponSkins.ImportedArtReady+=AssetReady;}
            if(housing!=null)
            {
                float a=housingA,b=housingB,foot=housingFoot,grow=housingGrow,unit=housingUnit;housing.sharedMesh=R41SightHousing.Housing(profile,"plain",a,b,foot,grow,unit);
                var pose=transform.worldToLocalMatrix*housing.transform.localToWorldMatrix;
                R26WeaponSkins.RegisterSight(profile,pose,housing,housing.GetComponent<MeshRenderer>(),skin=>R41SightHousing.Housing(profile,skin,a,b,foot,grow,unit));
            }
            Ink();
        }
        void Ink()
        {
            if(skinProfile==null)return;string skin=R26WeaponSkins.Effective(skinProfile);R41SightHousing.Ink(reticle,skinProfile,skin);R41SightHousing.Ink(importedDot,skinProfile,skin);var lit=R41SightHousing.MarkColor(skinProfile,skin);
            if(glow!=null)glow.SetColor("_BaseColor",lit);
            if(pane!=null)pane.sharedMesh=R41SightHousing.Pane(skin);
        }
        MeshFilter pane;Material glow,shade;
        void Housing(Transform parent,float a,float b,float foot,float grow,float unit=1)
        {
            var go=new GameObject("Source reflex housing");go.layer=parent.gameObject.layer;go.transform.SetParent(parent,false);housing=go.AddComponent<MeshFilter>();housing.sharedMesh=R41SightHousing.Housing("plain","plain",a,b,foot,grow,unit);
            go.AddComponent<MeshRenderer>().sharedMaterial=Material(new Color(.11f,.13f,.14f),.8f,.38f);housingA=a;housingB=b;housingFoot=foot;housingGrow=grow;housingUnit=unit;
        }
        // A black hull round a thin glowing part, seen only past its edge: rings and beads stand out against white and against fire.
        void Shade(Transform part,Mesh hull,float scale=1)
        {
            if(shade==null){shade=new Material(Shader.Find("Universal Render Pipeline/Unlit"));shade.SetColor("_BaseColor",new Color(.006f,.006f,.009f));shade.SetFloat("_Cull",1);materials.Add(shade);}
            var go=new GameObject(part.name+" shade");go.layer=part.gameObject.layer;go.transform.SetParent(part,false);go.transform.localScale=Vector3.one*scale;go.AddComponent<MeshFilter>().sharedMesh=hull;var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=shade;r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        internal static bool FallbackHousing(Transform part)
        {
            if(part.GetComponentInParent<R23SprScope>(true)!=null)return true;
            var optic=part.GetComponentInParent<R23ReflexOptic>(true);
            return optic!=null && (optic.generatedHousing!=null && part.IsChildOf(optic.generatedHousing) || optic.OwnsRing(part));
        }
        bool OwnsRing(Transform part){foreach(var ring in ringParts)if(part.IsChildOf(ring.transform))return true;return false;}
        internal static bool LiveLens(Transform part)
        {return part.name=="Source live SPR aperture" || part.name=="Imported reflex clear window";}
        void AssetReady(string profile){if(profile==skinProfile)SyncWindow();}
        void SyncWindow()
        {
            Ink();
            bool fitted=R26WeaponSkins.ActiveImportedWindow(skinProfile,out var at,out var size);
            bool iron=fitted&&R26WeaponSkins.ImportedIronLine(skinProfile);
            bool keepRings=iron&&ringHomes.Count!=0;
            foreach(var home in ringHomes)
                home.Key.localPosition=home.Value+(keepRings?(at.y-baseRearHeight)*Vector3.up:Vector3.zero);
            fitted&=!keepRings;
            if(fitted && importedWindow==null){
                var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);
                quad.name="Imported reflex clear window";
                quad.layer=18;
                var collision=quad.GetComponent<Collider>();collision.enabled=false;Destroy(collision);
                importedWindow=quad.transform;importedWindow.SetParent(transform,false);
                importedDot=new Material(Resources.Load<Shader>("R23ReflexReticle"));
                materials.Add(importedDot);quad.GetComponent<Renderer>().sharedMaterial=importedDot;
            }
            if(generatedHousing!=null)generatedHousing.gameObject.SetActive(!fitted);
            foreach(var part in ringParts)part.SetActive(!fitted);
            if(importedWindow==null)return;
            importedWindow.gameObject.SetActive(fitted);
            if(fitted){
                importedDot.SetFloat("_GlassOpacity",iron?0:.045f);
                importedWindow.localPosition=at;
                importedWindow.localScale=new Vector3(size.x,size.y,1);
                if(muzzle!=null)SetAimTarget(muzzle.position+muzzle.forward*180);
            }
        }
        public Transform RearReference {get;private set;}public Transform FrontReference {get;private set;}
        public void SetAimTarget(Vector3 point){if(reticle!=null)reticle.SetVector("_AimTarget",point);if(importedDot!=null)importedDot.SetVector("_AimTarget",point);}
        Transform muzzle;
        // authored_ring_dot_sight.gd retains only these floating luminous rings and red bead.
        public void InitializeAkRings() {
            float rear=.161f,front=Mathf.Lerp(rear,.045f,(.605f-.015f)/(80.76f-.015f));
            glow=new Material(Shader.Find("Universal Render Pipeline/Unlit"));glow.SetColor("_BaseColor",new Color(.96f,.025f,.76f));materials.Add(glow);
            rings=RingMesh(.016f,RingTube);
            RearReference=Ring("Source rear luminous alignment ring",new Vector3(0,rear,.0125f),1,glow);
            shadeRear=RingMesh(.016f,RingTube*2.1f);Shade(RearReference,shadeRear);Housing(RearReference,.0186f,.0186f,.045f,.62f,transform.lossyScale.x);
            Shade(Ring("Source forward alignment ring",new Vector3(0,(rear+front)*.5f,.31f),.0101f/.016f,glow),shadeRear);
            // 0.5.1: instead of a bead that lay beside the target as soon as the head moved, a mark that follows the bore like on the other ring sights.
            FrontReference=new GameObject("Source AK front reference").transform;FrontReference.SetParent(transform,false);FrontReference.localPosition=new Vector3(0,front,.605f);FrontLens();
        }
        Transform rearRing,midRing;Mesh shadeRear,shadeMid;const float RingTube=.00065f;
        public void InitializeCx4Rings(Transform bore,float rear=.160f,float frontZ=.465f,float boreHeight=.045f,float rearZ=.0125f,float midZ=float.NaN){
            muzzle=bore;float refRearZ=rearZ+.0025f;float actualMidZ=float.IsNaN(midZ)?(frontZ+refRearZ)*.5f:midZ;
            float front=Mathf.Lerp(rear,boreHeight,(frontZ-refRearZ)/(80.62f-refRearZ));
            float midY=Mathf.Lerp(rear,front,(actualMidZ-rearZ)/Mathf.Max(.001f,frontZ-rearZ));
            glow=new Material(Shader.Find("Universal Render Pipeline/Unlit"));glow.SetColor("_BaseColor",new Color(.96f,.025f,.76f));materials.Add(glow);
            rings=RingMesh(.016f,RingTube);secondaryRing=RingMesh(.0101f,.0006f);shadeRear=RingMesh(.016f,RingTube*2.1f);shadeMid=RingMesh(.0101f,.0013f);
            rearRing=Ring("Source CX4 rear luminous alignment ring",new Vector3(0,rear,rearZ),1,glow);
            midRing=Ring("Source CX4 forward alignment ring",new Vector3(0,midY,actualMidZ),1,glow,secondaryRing);Shade(rearRing,shadeRear);Shade(midRing,shadeMid);Housing(rearRing,.0186f,.0186f,.030f,.62f,transform.lossyScale.x);
            RearReference=new GameObject("Source CX4 rear reference").transform;RearReference.SetParent(transform,false);RearReference.localPosition=new Vector3(0,rear,refRearZ);
            FrontReference=new GameObject("Source CX4 front reference").transform;FrontReference.SetParent(transform,false);FrontReference.localPosition=new Vector3(0,front,frontZ);
            FrontLens();
            Update();
        }
        void FrontLens(){
            var shader=Resources.Load<Shader>("R23Cx4Reticle");if(shader==null)throw new InvalidOperationException("Missing R23Cx4Reticle shader");reticle=new Material(shader);materials.Add(reticle);
            var lens=GameObject.CreatePrimitive(PrimitiveType.Quad);lens.name="Source CX4 R5 circular collimated dot";ringParts.Add(lens);lens.transform.SetParent(FrontReference,false);lens.transform.localPosition=new Vector3(0,0,-.004f);lens.transform.localScale=new Vector3(.034f,.034f,1);Destroy(lens.GetComponent<Collider>());lens.GetComponent<Renderer>().sharedMaterial=reticle;
        }
        public void SetCx4RingLayout(float rear,float rearZ,float midZ,float frontZ,float boreHeight)
        {
            float refRearZ=rearZ+.0025f;
            float front=Mathf.Lerp(rear,boreHeight,(frontZ-refRearZ)/(80.62f-refRearZ));
            float midY=Mathf.Lerp(rear,front,(midZ-rearZ)/Mathf.Max(.001f,frontZ-rearZ));
            if(rearRing!=null)rearRing.localPosition=new Vector3(0,rear,rearZ);
            if(midRing!=null)midRing.localPosition=new Vector3(0,midY,midZ);
            if(RearReference!=null)RearReference.localPosition=new Vector3(0,rear,refRearZ);
            if(FrontReference!=null)FrontReference.localPosition=new Vector3(0,front,frontZ);
        }
        Transform Ring(string label,Vector3 at,float scale,Material material,Mesh mesh=null) {
            var go=new GameObject(label);ringParts.Add(go);go.transform.SetParent(transform,false);go.transform.localPosition=at;go.transform.localScale=Vector3.one*scale;go.AddComponent<MeshFilter>().sharedMesh=mesh==null?rings:mesh;go.AddComponent<MeshRenderer>().sharedMaterial=material;return go.transform;
        }
        static Mesh RingMesh(float radius=.016f,float tube=.0004f) {
            const int steps=48,sides=8;var v=new Vector3[(steps+1)*(sides+1)];var n=new Vector3[v.Length];var indices=new int[steps*sides*6];int cursor=0;
            for(int i=0;i<=steps;i++)for(int j=0;j<=sides;j++) {
                float u=i*Mathf.PI*2/steps,w=j*Mathf.PI*2/sides;int p=i*(sides+1)+j;
                n[p]=new Vector3(Mathf.Cos(w)*Mathf.Cos(u),Mathf.Cos(w)*Mathf.Sin(u),Mathf.Sin(w));
                v[p]=new Vector3(radius*Mathf.Cos(u),radius*Mathf.Sin(u),0)+n[p]*tube;
                if(i<steps&&j<sides){indices[cursor++]=p;indices[cursor++]=p+sides+1;indices[cursor++]=p+1;indices[cursor++]=p+1;indices[cursor++]=p+sides+1;indices[cursor++]=p+sides+2;}
            }
            var mesh=new Mesh();mesh.name="Source ring sight torus";mesh.vertices=v;mesh.normals=n;mesh.triangles=indices;mesh.RecalculateBounds();return mesh;
        }
        public void Initialize(float modelScale,Transform bore,float mountHeight=.13f,float opticScale=1) {
            muzzle=bore;
            var mount=new GameObject("R23 authored holographic reflex").transform;mount.SetParent(transform,false);generatedHousing=mount;
            mount.localPosition=new Vector3(0,mountHeight,.10f);mount.localScale=Vector3.one*opticScale/modelScale;
            float width=.039f*Mathf.Sqrt(2),height=.035f*Mathf.Sqrt(2),half=height*.5f;
            Housing(mount,width*.5f,half,half+.023f,1,opticScale);
            var shader=Resources.Load<Shader>("R23ReflexReticle");
            if(shader==null)throw new InvalidOperationException("Missing R23ReflexReticle shader");
            reticle=new Material(shader);materials.Add(reticle);
            var lens=GameObject.CreatePrimitive(PrimitiveType.Quad);lens.name="Clear reflex window and stereo bore dot";nativeWindow=lens.transform;lens.transform.SetParent(mount,false);lens.transform.localPosition=new Vector3(0,0,-.004f);lens.transform.localScale=new Vector3(width,height,1);Destroy(lens.GetComponent<Collider>());lens.GetComponent<Renderer>().sharedMaterial=reticle;pane=lens.GetComponent<MeshFilter>();
            Update();
        }
        // Own-art red dot (DOUBLETAP, hyper2): the hood is part of the gun's mesh, so only the window quad is built, centred in
        // the hood at the model-space center/size from hyper2_datums.py. R27ReflexGlass keeps R23ReflexReticle's bore dot and
        // adds a tint, Fresnel rim and moving reflection streaks so the pane reads as glass; it is never fully transparent.
        public void InitializeWindow(Transform bore,Vector3 center,Vector2 size) {
            muzzle=bore;
            var shader=Resources.Load<Shader>("R27ReflexGlass");
            if(shader==null)throw new InvalidOperationException("Missing R27ReflexGlass shader");
            reticle=new Material(shader);materials.Add(reticle);
            var lens=GameObject.CreatePrimitive(PrimitiveType.Quad);lens.name="Source red-dot glass window and stereo bore dot";nativeWindow=lens.transform;lens.transform.SetParent(transform,false);lens.transform.localPosition=center;lens.transform.localScale=new Vector3(size.x,size.y,1);Destroy(lens.GetComponent<Collider>());var glass=lens.GetComponent<Renderer>();glass.sharedMaterial=reticle;glass.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            Update();
        }
        Material Material(Color color,float metallic,float smoothness) {
            var m=new Material(Shader.Find("Universal Render Pipeline/Lit"));m.SetColor("_BaseColor",color);m.SetFloat("_Metallic",metallic);m.SetFloat("_Smoothness",smoothness);materials.Add(m);return m;
        }
        void Update() { if((reticle!=null||importedDot!=null)&&muzzle!=null)SetAimTarget(muzzle.position+muzzle.forward*180); }
        void OnDestroy() { R26WeaponSkins.Changed-=SyncWindow;R26WeaponSkins.ImportedArtReady-=AssetReady;foreach(var m in materials)if(m!=null)Destroy(m);if(rings!=null)Destroy(rings);if(secondaryRing!=null)Destroy(secondaryRing);if(shadeRear!=null)Destroy(shadeRear);if(shadeMid!=null)Destroy(shadeMid); }
    }
}
#endif
