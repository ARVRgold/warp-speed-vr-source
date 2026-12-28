#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        readonly GameObject[] armNodes=new GameObject[2];readonly Mesh[] armMeshes=new Mesh[2];
        readonly R26AvatarArmSurface[] armSurfaces={new R26AvatarArmSurface(),new R26AvatarArmSurface()};
        readonly Vector3[] armShoulder=new Vector3[2],armWrist=new Vector3[2];
        readonly R26ArmSleeveFit[] upperFits=new R26ArmSleeveFit[2],foreFits=new R26ArmSleeveFit[2];
        // AVATAR-ARMS (r23b): the joint bands wear the sleeve material with the baked sleeve atlas once the outfit's
        // atlas is ready (a few frames after first use); until then, or without the bake shader, they keep the r23
        // single sleeve colour (the source sleeve material at solidBandUv).
        Material armBandMaterial;readonly Material[] armSleeveMaterial=new Material[2];readonly MeshRenderer[] armRenderers=new MeshRenderer[2];readonly Vector2[][] solidBandUv=new Vector2[2][];
        void CacheArmSurfaces()
        {
            DisposeArmSurfaces();CacheMirrorHead();armBands=null;
            for(int i=0;i<2;i++){armWanted[i]=armBent[i]=default;wristWanted[i]=wristBent[i]=default;}
            if(current.Profile.sourceIndex>=Networking.R24LanPose.FirstPackStyle){CreateTrackedBody();CreateTrackedSleeves();return;}
            var bands=CacheArmBands();
            for(int i=0;i<2;i++)
            {
                string prefix=i==0?"L":"R";
                var node=new GameObject(prefix+" continuous arm");node.transform.SetParent(current.Root.transform,false);armNodes[i]=node;
                var surface=armSurfaces[i];var mesh=new Mesh();mesh.name="R26 continuous sleeve and wrist";mesh.MarkDynamic();armMeshes[i]=mesh;
                upperFits[i]=new R26ArmSleeveFit(joints.UpperShape[i],UpperSleeveDiameter,ArmBands.VFrom(i*2),ArmBands.VTo(i*2));
                foreFits[i]=new R26ArmSleeveFit(joints.ForeShape[i],ForeSleeveDiameter,ArmBands.VFrom(i*2+1),ArmBands.VTo(i*2+1));
                Vector2 sleeveUv=joints.SleeveUv[i];var uv=new Vector2[R26AvatarArmSurface.VertexCount];
                for(int v=0;v<uv.Length;v++)uv[v]=sleeveUv;
                for(int r=R26AvatarArmSurface.WristStart;r<R26AvatarArmSurface.Rings;r++)for(int j=0;j<R26AvatarArmSurface.Stride;j++)
                    uv[r*R26AvatarArmSurface.Stride+j]=new Vector2((float)j/R26AvatarArmSurface.Sides,(float)(r-R26AvatarArmSurface.WristStart)/(R26AvatarArmSurface.Rings-1-R26AvatarArmSurface.WristStart));
                uv[R26AvatarArmSurface.VertexCount-1]=Vector2.zero;solidBandUv[i]=uv;
                bool textured=bands.Material!=null&&bands.Ready;
                mesh.vertices=surface.Vertices;mesh.uv=textured?surface.Uv:uv;mesh.subMeshCount=2;
                mesh.SetTriangles(R26AvatarArmSurface.Indices(false),0,false);mesh.SetTriangles(R26AvatarArmSurface.Indices(true),1,false);
                node.AddComponent<MeshFilter>().sharedMesh=mesh;
                armSleeveMaterial[i]=jointUpper[i].GetComponent<MeshRenderer>().sharedMaterial;armBandMaterial=textured?bands.Material:armSleeveMaterial[i];
                var renderer=node.AddComponent<MeshRenderer>();renderer.sharedMaterials=new[]{armBandMaterial,current.GloveMaterial};armRenderers[i]=renderer;
                renderer.shadowCastingMode=ShadowCastingMode.Off;
            }
        }
        static Vector2 SleeveClothUv(Mesh source,JointSpan span)
        {
            var points=source.vertices;var normals=source.normals;var uv=source.uv;var triangles=source.triangles;
            float height=Mathf.Lerp(span.From.y,span.To.y,.68f),best=float.PositiveInfinity;Vector2 sample=Vector2.zero;
            for(int i=0;i<triangles.Length;i+=3)
            {
                int a=triangles[i],b=triangles[i+1],c=triangles[i+2];
                float score=Mathf.Abs((points[a].y+points[b].y+points[c].y)/3-height)+.4f*Mathf.Abs((normals[a].y+normals[b].y+normals[c].y)/3);
                if(score<best){best=score;sample=(uv[a]+uv[b]+uv[c])/3;}
            }
            return sample;
        }
        void PresentArmSurface(int i,Vector3 seat,Vector3 shoulder,Vector3 elbow,Vector3 wrist,Vector3 handAxis,Vector3 handRight,float scale,Vector3 pole,Quaternion body)
        {
            var surface=armSurfaces[i];Quaternion inverse=Quaternion.Inverse(body);armShoulder[i]=shoulder;armWrist[i]=wrist;
            if(i==0&&armBands!=null)armBands.Step();
            bool textured=armBands!=null&&armBands.Material!=null&&armBands.Ready;
            // Swap to the textured band once it is baked, only while the renderer still holds the fallback (never over a ghost override).
            if(textured&&armRenderers[i]!=null&&armRenderers[i].sharedMaterial==BuilderArmFallback(armSleeveMaterial[i])){armBandMaterial=armBands.Material;armRenderers[i].sharedMaterials=new[]{BuilderOutfitMaterial(armBandMaterial),CurrentGloveMaterial};}
            // AVATAR-ARMS (r23b): bands only at the shoulder and elbow, inside each sleeve's measured end, wearing its texture.
            armWanted[i]=new ArmBend{Shoulder=inverse*(shoulder-seat),Elbow=inverse*(elbow-seat),Wrist=inverse*(wrist-seat),HandAxis=inverse*handAxis,HandRight=inverse*handRight,Pole=pole,Scale=scale,Textured=textured};
            // 0.5.2: the tube is bent anew only when the arm has moved, and on somebody else's body only while somebody could see it.
            if(!RemoteMode||!armBent[i].Made||InView(armRenderers[i],seat))BendArm(i);
            armNodes[i].transform.SetPositionAndRotation(seat,body);
            PlaceSleeve(jointUpper[i],seat,body,surface.UpperAt,surface.UpperRotation,surface.UpperScale);
            PlaceSleeve(jointForearm[i],seat,body,surface.ForeAt,surface.ForeRotation,surface.ForeScale);
        }
        // What the bend of an arm depends on, in the arm's own frame. Vector3 == takes a hundredth of a millimetre for the same.
        struct ArmBend
        {
            public Vector3 Shoulder,Elbow,Wrist,HandAxis,HandRight,Pole;public float Scale;public bool Textured,Made;
            public bool Same(in ArmBend o){return Made&&Textured==o.Textured&&Mathf.Abs(Scale-o.Scale)<.0001f&&Shoulder==o.Shoulder&&Elbow==o.Elbow&&Wrist==o.Wrist&&HandAxis==o.HandAxis&&HandRight==o.HandRight&&Pole==o.Pole;}
        }
        readonly ArmBend[] armWanted=new ArmBend[2],armBent=new ArmBend[2];
        internal static long ArmsBent,ArmsKept,ArmsUnseen;
        void BendArm(int i)
        {
            if(armMeshes[i]==null)return;var w=armWanted[i];if(armBent[i].Same(w)){ArmsKept++;return;}
            ArmsBent++;w.Made=true;armBent[i]=w;var surface=armSurfaces[i];
            surface.Pose(Vector3.zero,w.Shoulder,w.Elbow,w.Wrist,w.HandAxis,w.HandRight,w.Scale,w.Pole,upperFits[i],foreFits[i]);
            var mesh=armMeshes[i];mesh.vertices=surface.Vertices;mesh.normals=surface.Normals;mesh.tangents=surface.Tangents;mesh.uv=w.Textured?surface.Uv:solidBandUv[i];mesh.RecalculateBounds();
        }
        /// <summary>The arms as they are held now, also when nobody was looking: before they are copied (a fallen body).</summary>
        void FinishArms(){for(int i=0;i<2;i++){BendWrist(i);if(armNodes[i]!=null&&armWanted[i].Scale>0){BendArm(i);var at=armNodes[i].transform;var s=armSurfaces[i];
            PlaceSleeve(jointUpper[i],at.position,at.rotation,s.UpperAt,s.UpperRotation,s.UpperScale);PlaceSleeve(jointForearm[i],at.position,at.rotation,s.ForeAt,s.ForeRotation,s.ForeScale);}}}
        // The same for the cuff that joins a pack outfit's sleeve to the glove.
        struct WristBend
        {
            public Vector3 Fore,HandAxis,HandRight;public float Length,Scale,Radius;public bool Made;
            public bool Same(in WristBend o){return Made&&Mathf.Abs(Length-o.Length)<.0001f&&Mathf.Abs(Scale-o.Scale)<.0001f&&Radius==o.Radius&&Fore==o.Fore&&HandAxis==o.HandAxis&&HandRight==o.HandRight;}
        }
        readonly WristBend[] wristWanted=new WristBend[2],wristBent=new WristBend[2];
        void BendWrist(int i)
        {
            if(packWristMeshes[i]==null||wristWanted[i].Scale<=0)return;var w=wristWanted[i];if(wristBent[i].Same(w)){ArmsKept++;return;}
            ArmsBent++;w.Made=true;wristBent[i]=w;var bridge=packWristBridges[i];bridge.Pose(w.Fore,w.Length,w.HandAxis,w.HandRight,w.Scale,w.Radius);
            var mesh=packWristMeshes[i];mesh.vertices=bridge.Vertices;mesh.normals=bridge.Normals;mesh.tangents=bridge.Tangents;mesh.RecalculateBounds();
        }
        // The local player's eye, for telling which other bodies are out of view.
        static Transform viewer;
        static bool InView(Renderer worn,Vector3 at)
        {
            if(worn==null||worn.isVisible||viewer==null)return true; // some camera saw it in the last frame, a mirror or a scope included
            Vector3 way=at-viewer.position;float far=way.magnitude;if(far<3)return true;
            // 80 degrees to each side of straight ahead and 1.5 m more: well past the edge of any headset's view.
            float angle=Mathf.Acos(Mathf.Clamp(Vector3.Dot(way/far,viewer.forward),-1,1))-Mathf.Asin(1.5f/far);if(angle<80*Mathf.Deg2Rad)return true;
            ArmsUnseen++;return false;
        }
        void DisposeArmSurfaces()
        {
            DisposeTrackedSleeves();
            for(int i=0;i<localSplitMeshes.Count;i++)if(localSplitMeshes[i]!=null)Destroy(localSplitMeshes[i]);
            localSplitMeshes.Clear();
            for(int i=0;i<2;i++){if(armNodes[i]!=null)Destroy(armNodes[i]);if(armMeshes[i]!=null)Destroy(armMeshes[i]);armNodes[i]=null;armMeshes[i]=null;}
        }
        // Layer 29 is render-only local head/above-shoulder art. Hide it from the owning eye
        // (so shoulder antennae/collars never block your view while flying), while keeping it
        // visible in mirrors and to all remote players.
        public const int MirrorHeadLayer=29;
        const float LocalShoulderHideY=1.435f;
        readonly System.Collections.Generic.List<Mesh> localSplitMeshes=new System.Collections.Generic.List<Mesh>();
        Camera mirrorOwnerEye;int mirrorOwnerMask;bool mirrorMaskOwned;
        void CacheMirrorHead()
        {
            bool local=!RemoteMode&&!PreviewMode;
            if(local)
            {
                if(mirrorOwnerEye==null){mirrorOwnerEye=head.GetComponent<Camera>();if(mirrorOwnerEye!=null){mirrorOwnerMask=mirrorOwnerEye.cullingMask;mirrorMaskOwned=(mirrorOwnerMask&(1<<MirrorHeadLayer))!=0;mirrorOwnerEye.cullingMask&=~(1<<MirrorHeadLayer);}}
                SetMirrorOnlyLayer(current.Parts["AvatarHead"]);
                foreach(string label in new[]{"PackBack","LWing","RWing","LArmWing","RArmWing"})
                    if(current.Parts.TryGetValue(label,out var part))SetMirrorOnlyLayer(part);
                if(current.Profile.sourceIndex<Networking.R24LanPose.FirstPackStyle)
                {
                    SplitLegacyLocalAboveShoulder("Jacket",true);
                    SplitLegacyLocalAboveShoulder("ChestPlate",false);
                }
            }
        }
        void SplitLegacyLocalAboveShoulder(string label,bool isJacket)
        {
            if(!current.Parts.TryGetValue(label,out var rootPart)||rootPart==null)return;
            var renderers=rootPart.GetComponentsInChildren<MeshRenderer>(true);
            for(int r=0;r<renderers.Length;r++)
            {
                var renderer=renderers[r];
                if(renderer==null||renderer.gameObject.layer==MirrorHeadLayer)continue;
                var filter=renderer.GetComponent<MeshFilter>();
                if(filter==null||filter.sharedMesh==null)continue;
                if(!TrySplitAboveShoulderMesh(filter.sharedMesh,true,out var below,out var above,isJacket))continue;
                localSplitMeshes.Add(below);
                localSplitMeshes.Add(above);
                filter.sharedMesh=below;
                var highNode=new GameObject(renderer.name+" above shoulder"){layer=MirrorHeadLayer};
                highNode.transform.SetParent(renderer.transform,false);
                highNode.AddComponent<MeshFilter>().sharedMesh=above;
                var highRenderer=highNode.AddComponent<MeshRenderer>();
                highRenderer.sharedMaterials=renderer.sharedMaterials;
                highRenderer.shadowCastingMode=renderer.shadowCastingMode;
                highRenderer.receiveShadows=renderer.receiveShadows;
            }
        }
        static bool TrySplitAboveShoulderMesh(Mesh source,bool legacyLocalSpace,out Mesh belowMesh,out Mesh aboveMesh,bool isJacket=true)
        {
            belowMesh=null;aboveMesh=null;
            if(source==null)return false;
            var verts=source.vertices;
            var tris=source.triangles;
            if(verts==null||tris==null||tris.Length<3)return false;
            var belowTris=new System.Collections.Generic.List<int>(tris.Length);
            var aboveTris=new System.Collections.Generic.List<int>(tris.Length/4);
            for(int t=0;t<tris.Length;t+=3)
            {
                int a=tris[t],b=tris[t+1],c=tris[t+2];
                float ya=legacyLocalSpace?(isJacket?1.20f+verts[a].y*.55f:1.24f+verts[a].y):verts[a].y;
                float yb=legacyLocalSpace?(isJacket?1.20f+verts[b].y*.55f:1.24f+verts[b].y):verts[b].y;
                float yc=legacyLocalSpace?(isJacket?1.20f+verts[c].y*.55f:1.24f+verts[c].y):verts[c].y;
                if(ya>LocalShoulderHideY||yb>LocalShoulderHideY||yc>LocalShoulderHideY)
                {aboveTris.Add(a);aboveTris.Add(b);aboveTris.Add(c);}
                else
                {belowTris.Add(a);belowTris.Add(b);belowTris.Add(c);}
            }
            if(aboveTris.Count==0)return false;
            belowMesh=Instantiate(source);belowMesh.name=source.name+" below shoulder";belowMesh.SetTriangles(belowTris,0,true);
            aboveMesh=Instantiate(source);aboveMesh.name=source.name+" above shoulder";aboveMesh.SetTriangles(aboveTris,0,true);
            return true;
        }
        static void SetMirrorOnlyLayer(Transform part)
        {
            part.gameObject.layer=MirrorHeadLayer;
            foreach(var renderer in part.GetComponentsInChildren<Renderer>(true))renderer.gameObject.layer=MirrorHeadLayer;
        }
        void PresentLocalMirrorHead(){current.Parts["AvatarHead"].gameObject.SetActive(true);}
        void ReleaseMirrorHead(){if(mirrorOwnerEye!=null&&mirrorMaskOwned)mirrorOwnerEye.cullingMask|=1<<MirrorHeadLayer;mirrorOwnerEye=null;mirrorMaskOwned=false;}
    }
}
#endif
