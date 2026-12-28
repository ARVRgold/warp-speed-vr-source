#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.TeamLaunch;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Integration.Playable.Input
{
    // 0.2.1 (v021 assignment 2): the v0.1.0 b2 (160c338) left-trigger interaction is back. A held support trigger opens the map
    // once, world-locked, 0.84 m from the eye along the support hand's aim (R26TacticalMapPlacement.Solve), facing the eye; while
    // held it follows the body (walking moves it with the locomotion anchor, turning swings it about the head,
    // R26TacticalMapFollow), and release closes it. The hand does not carry it, its distance does nothing (no fold-out, no zoom),
    // and there is no level selector: the sheet is always the current playable map.
    // The 0.2.0 sheet stays: the per-map print baked in the editor (V020MapPrints), torn edge, tape strips under it. Since 0.3.1 the
    // prints are in color, three or four spot inks a map. A map without a baked print gets a one-shot north-up overview of its
    // loaded geometry (the v0.1.0 capture) on the same sheet, so the sheet is never blank or a placeholder card.
    // In a race the sheet shows the course instead (R24TacticalMap.Race.cs).
    // Presentation only: no tracked pose, health, inventory or network authority.
    public sealed partial class R24TacticalMap : MonoBehaviour
    {
        /// <summary>DESIGN §9: the sheet is 0.30 m on its long side as designed for 0.40 m; the board scales it to the 0.84 m board distance.</summary>
        public const float LongSide=.30f;
        /// <summary>Uniform board scale: the 0.2.0 sheet keeps its designed angular size at the restored 0.84 m distance.</summary>
        public const float BoardScale=R26TacticalMapPlacement.BoardDistance/ZineTheme.HandDistance;
        // Depth-tested (hands and guns still cover it), but drawn after the head-locked HUD band (4010-4012), which does not write
        // depth: wherever the sheet is, the band hides under it instead of printing over the map.
        public const int QueueShadow=4020,QueuePaper=4021,QueuePrint=4022,QueueRibbon=4023,QueueTape=4024,QueueInk=4025,QueueFace=4026,QueueText=4027;
        const float Distance=ZineTheme.HandDistance;
        /// <summary>Colored prints show brighter than bare paper (ZineTheme.PaperBrightness), or their inks turn to mud.</summary>
        const float PrintBrightness=.94f;
        R23PlayableLoop root;
        Transform board,sheet;
        Material paperMaterial,printMaterial,inkMaterial;
        Mesh ink;
        readonly List<Material> owned=new List<Material>();
        readonly Dictionary<ZineFont,Material> textMaterials=new Dictionary<ZineFont,Material>();
        readonly List<TextMeshPro> texts=new List<TextMeshPro>();
        readonly List<Vector3> vertices=new List<Vector3>(4096);
        readonly List<Color> colors=new List<Color>(4096);
        readonly List<int> indices=new List<int>(8192);
        int textCount;float nextDraw;
        string boundMap,boundHash;R24LaunchMapInfo info;
        Rect printRect;Vector2 sheetSize;Texture2D printTexture;Vector3 mapOrigin;
        Vector3 locomotionAnchor;Quaternion bodyRotation;
        Texture2D overview;Coroutine capture;int captureGeneration;
        public bool Opened {get;private set;}
        public string Failure {get;private set;}
        public int Draws {get;private set;}
        /// <summary>Your position on the sheet: 0..1 from the left and from the top (north).</summary>
        public Vector2 PlayerUv {get;private set;}
        /// <summary>Your heading on the sheet: x east, y south (sheet down), unit length.</summary>
        public Vector2 PlayerHeading {get;private set;}
        public Transform Board {get{return board;}}
        public Texture2D Print {get{return printTexture;}}
        /// <summary>The sheet shows a picture of the current map (baked print or the one-shot overview).</summary>
        public bool HasPrint {get{return printTexture!=null;}}
        /// <summary>The picture is the editor-baked print (false: the runtime overview, or still capturing).</summary>
        public bool BakedPrint {get;private set;}
        public int OverviewCaptures {get;private set;}
        public string OverviewCaptureInfo {get;private set;}
        /// <summary>Map the sheet is bound to (always the loaded map while open).</summary>
        public string BoundMap {get{return boundMap;}}
        /// <summary>Sheet size in metres before the board scale (the print's aspect).</summary>
        public Vector2 SheetSize {get{return sheetSize;}}
        /// <summary>The printed rectangle, map-local metres (X east, Z north).</summary>
        public Rect PrintRect {get{return printRect;}}
        /// <summary>Share of the sheet that is the map's content box (the rest is the 8 % paper margin).</summary>
        public float ContentShare {get;private set;}

        public void Initialize(R23PlayableLoop owner)
        {
            if(root!=null||owner==null)throw new ArgumentException("Actual Root required");root=owner;
            paperMaterial=Queued(ZineMaterials.World,QueuePaper,"Map sheet paper");
            printMaterial=Queued(ZineMaterials.World,QueuePrint,"Map sheet print");printMaterial.color=new Color(PrintBrightness,PrintBrightness,PrintBrightness,1);
            inkMaterial=Queued(ZineMaterials.World,QueueInk,"Map sheet ink");inkMaterial.SetFloat("_ZWrite",0); // painted back to front (Paint)
            board=new GameObject("Left-trigger tactical map (0.84 m board)").transform;board.gameObject.layer=5;
            sheet=Child(board,"Sheet");
            var inkGo=Child(sheet,"Ink: markers, zone, voice").gameObject;ink=new Mesh{name="Map sheet ink"};ink.MarkDynamic();
            inkGo.AddComponent<MeshFilter>().sharedMesh=ink;var r=inkGo.AddComponent<MeshRenderer>();r.sharedMaterial=inkMaterial;Plain(r);
            board.gameObject.SetActive(false);
        }
        // The HUD band orders its bar inks with sortingOrder 1-2, which outranks render queues; the sheet sorts above them so the band
        // stays under the open map.
        public const int SheetSortingOrder=10;
        static void SortAbove(Transform t){if(t==null)return;foreach(var r in t.GetComponentsInChildren<Renderer>(true))r.sortingOrder=SheetSortingOrder;}
        Material Queued(Material source,int queue,string name){var m=new Material(source){name=name,renderQueue=queue};owned.Add(m);return m;}
        static Transform Child(Transform parent,string name){var t=new GameObject(name).transform;t.gameObject.layer=5;t.SetParent(parent,false);return t;}
        static void Plain(MeshRenderer r){r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;r.lightProbeUsage=LightProbeUsage.Off;r.reflectionProbeUsage=ReflectionProbeUsage.Off;}

        // v0.1.0: open on the press edge (placed once), follow the body while held, close on release.
        public void Sample(bool pressed,bool eligible)
        {
            bool open=pressed&&eligible&&isActiveAndEnabled;
            string course=open&&root.Pit==null?WantedCourse():null;
            if(root.Pit!=null){if(open&&!BindPit(root.Pit.Stage))open=false;}
            else if(course!=null){if(RaceCourse!=course)BindRace(course);}
            else
            {
                if(open&&(!root.LaunchMapCatalog.Ready||!root.LaunchMapCatalog.TryRead(root.Map.MapId,out info)))open=false;
                if(open&&(RaceCourse!=null||boundMap!=root.Map.MapId||boundHash!=root.Map.ManifestSha256))BindMap();
            }
            if(open&&!Opened){Anchor();nextDraw=0;rosterDirty=true;ZineFeedback.Play(ZineCue.OpenMap,SupportHandIndex());}else if(open)FollowBody();
            PitCount(open&&root.Pit!=null&&root.Pit.Stage!=null,root.Pit==null?null:root.Pit.Stage);Opened=open;board.gameObject.SetActive(open);if(open&&Time.unscaledTime>=nextDraw){nextDraw=Time.unscaledTime+.1f;Draw();}if(!open){HideLaser();if(Card!=CardStep.Closed)CloseCard();}
        }
        public void Close(){if(Card!=CardStep.Closed)CloseCard();Opened=false;if(board!=null)board.gameObject.SetActive(false);HideLaser();}

        void BindMap()
        {
            ReleaseOverview();ReleaseRace();ReleasePit();
            boundMap=root.Map.MapId;boundHash=root.Map.ManifestSha256;presenceScene="map:"+boundHash;
            mapOrigin=V(info.RepresentedOriginUnity);
            V020MapPrints.Row row;
            printTexture=V020MapPrints.Load(boundMap);BakedPrint=false;
            if(printTexture!=null&&V020MapPrints.TryRead(boundMap,out row)){printRect=row.Rect;BakedPrint=true;}
            else
            {
                // No baked print: the authored play bounds, filled by a one-shot overview of the loaded map (v0.1.0 capture).
                printTexture=null;printRect=Rect.MinMaxRect(info.CatalogMinX+mapOrigin.x,-info.CatalogMaxZ+mapOrigin.z,info.CatalogMaxX+mapOrigin.x,-info.CatalogMinZ+mapOrigin.z);
                capture=StartCoroutine(CaptureOverview(++captureGeneration,boundMap,boundHash));
            }
            float aspect=printRect.width/Mathf.Max(.001f,printRect.height);
            sheetSize=aspect>=1?new Vector2(LongSide,LongSide/aspect):new Vector2(LongSide*aspect,LongSide);
            ContentShare=BakedPrint?1f/((1f+V020MapPrintMargin)*(1f+V020MapPrintMargin)):1f;
            BuildSheet();SortAbove(board);nextDraw=0;
        }
        /// <summary>The printTexture's margin per axis (the editor bake adds 8 % of each content dimension).</summary>
        public const float V020MapPrintMargin=.08f;

        // Static parts of the sheet, rebuilt only when the map (or its overview) changes: shadow, the torn print, the north mark
        // and the tape strips. Before the overview lands (one frame) the sheet is plain paper with the ink drawn on it.
        void BuildSheet()
        {
            if(printLayer!=null){printLayer.gameObject.SetActive(false);Destroy(printLayer.gameObject);}if(stripLayer!=null){stripLayer.gameObject.SetActive(false);Destroy(stripLayer.gameObject);}
            foreach(var t in texts)if(t!=null)Destroy(t.gameObject);texts.Clear();textCount=0;
            printLayer=Child(sheet,"Print layer");stripLayer=Child(sheet,"Tape strips");
            int seed=Mathf.Abs((boundMap??"").GetHashCode())%9973+11;
            var shadow=TornMesh.Attach(printLayer,"Sheet shadow",TornMesh.Get(sheetSize,seed,ZineEdge.Torn,ZineTheme.Shadow),Queued(ZineMaterials.World,QueueShadow,"Map sheet shadow"),.0015f);
            shadow.transform.localPosition=new Vector3(.003f,-.003f,.0015f);
            if(printTexture!=null)
            {
                printMaterial.mainTexture=printTexture;
                // The torn outline's UVs span the sheet, so the print itself is the torn sheet: its paper margin takes the bites.
                Plain(TornMesh.Attach(printLayer,"Print "+boundMap,TornMesh.Get(sheetSize,seed,ZineEdge.Torn,Color.white),printMaterial,0f));
            }
            else
            {
                printMaterial.mainTexture=null;
                Plain(TornMesh.Attach(printLayer,"Sheet (overview printing)",TornMesh.Get(sheetSize,seed,ZineEdge.Torn,ZineTheme.PaperShown),paperMaterial,0f));
            }
            if(RaceCourse!=null){BuildRacePlate();return;}
            // North: a marker "N" with an arrow, top right, inside the margin.
            var n=MakeText(printLayer,"N",ZineFont.Marker,2.0f,ZineTheme.Toner,ZineTheme.Deg(3f,Distance),TextAlignmentOptions.Center);
            float nx=sheetSize.x*.5f-ZineTheme.Deg(2.3f,Distance),ny=sheetSize.y*.5f-ZineTheme.Deg(3.9f,Distance);
            n.transform.localPosition=new Vector3(nx,ny,-.0012f);northAt=new Vector2(nx,ny+ZineTheme.Deg(1.75f,Distance));
            BuildStrips();
        }
        Vector2 northAt;Transform printLayer,stripLayer;

        // v0.1.0 one-shot overview (archive_overview_r8): an orthographic north-up render of the loaded map's layer 0 over the
        // authored catalog bounds, frozen into a texture before the camera is released. Printed in grey toner levels to sit with
        // the baked prints.
        IEnumerator CaptureOverview(int generation,string mapId,string hash)
        {
            yield return null;
            if(root==null||!root.Map.IsLoaded||root.Map.MapId!=mapId||root.Map.ManifestSha256!=hash||generation!=captureGeneration)yield break;
            GameObject go=null;RenderTexture target=null;Texture2D snapshot=null;
            try
            {
                float width=info.CatalogMaxX-info.CatalogMinX,depth=info.CatalogMaxZ-info.CatalogMinZ;
                if(width<=0||depth<=0)throw new InvalidOperationException("Catalog bounds are empty for "+mapId);
                target=new RenderTexture(1024,Mathf.Clamp(Mathf.RoundToInt(1024*depth/width),128,2048),24,RenderTextureFormat.ARGB32);target.name="One actual north-up tactical overview";target.useMipMap=false;if(!target.Create())throw new InvalidOperationException("Actual overview target creation failed");
                go=new GameObject("One-shot tactical overview");var camera=go.AddComponent<Camera>();camera.enabled=false;camera.GetUniversalAdditionalCameraData().allowXRRendering=false;camera.orthographic=true;camera.aspect=width/depth;camera.orthographicSize=depth*.5f;camera.nearClipPlane=.1f;camera.farClipPlane=2500;camera.cullingMask=1;camera.allowHDR=false;camera.allowMSAA=false;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=root.Rig.Head.backgroundColor;camera.targetTexture=target;
                float top=info.HasArchiveMetadata?info.SolidMaxY-info.RemovedOriginGodot.Y:root.Map.transform.InverseTransformPoint(root.Map.Bounds.max).y;
                go.transform.position=root.Map.transform.TransformPoint(mapOrigin+new Vector3((info.CatalogMinX+info.CatalogMaxX)*.5f,top-mapOrigin.y+10,-(info.CatalogMinZ+info.CatalogMaxZ)*.5f));go.transform.rotation=Quaternion.LookRotation(root.Map.transform.TransformDirection(Vector3.down),root.Map.transform.TransformDirection(Vector3.forward));
                int completed=0;
                Action<ScriptableRenderContext,Camera> endCamera=delegate(ScriptableRenderContext context,Camera rendered){if(rendered==camera)completed++;};
                RenderPipelineManager.endCameraRendering+=endCamera;
                // As the editor bake (V020MapPrintBake.Shot): no fog for the top-down shot, or a misty map (Lowmass) prints as a
                // flat haze from 10 m above its roofs.
                bool fog=RenderSettings.fog;RenderSettings.fog=false;
                // The campaign maps close the sky with a visible lid (and River a net) far above the streets (campaign-map.json
                // ceiling.lid 220 m): from above, that lid is all the overview would show. Hide wide pieces well above the player for
                // this one synchronous shot only. The chain-link play fence goes too (as in the bake): its haze smears the whole print.
                var lids=new List<Renderer>();float overhead=Mathf.Min(root.Rig.transform.position.y,root.Map.transform.position.y)+LidClearance; // not from a flier's height
                foreach(var r in root.Map.GetComponentsInChildren<Renderer>())if(r.enabled&&r.gameObject.layer==0){var bb=r.bounds;if(bb.min.y>overhead&&Mathf.Max(bb.size.x,bb.size.z)>LidMinWidth||r.GetComponent<Speed.SpeedPlayEdge>()!=null){r.enabled=false;lids.Add(r);}}
                try{RenderPipeline.SubmitRenderRequest(camera,new RenderPipeline.StandardRequest{destination=target});}
                finally{foreach(var r in lids)if(r!=null)r.enabled=true;RenderSettings.fog=fog;RenderPipelineManager.endCameraRendering-=endCamera;OverviewCaptureInfo="camera="+go.transform.position+" endCamera="+completed+" size="+target.width+"x"+target.height+" lidsHidden="+lids.Count;}
                if(completed<1)throw new InvalidOperationException("URP did not complete the overview request: "+OverviewCaptureInfo);
                var previous=RenderTexture.active;
                try
                {
                    RenderTexture.active=target;snapshot=new Texture2D(target.width,target.height,TextureFormat.RGBA32,false);snapshot.name="Tactical overview print "+mapId;snapshot.ReadPixels(new Rect(0,0,target.width,target.height),0,0);snapshot.wrapMode=TextureWrapMode.Clamp;snapshot.filterMode=FilterMode.Bilinear;
                    var pixels=snapshot.GetPixels32();ApplyTonerPalette(pixels);snapshot.SetPixels32(pixels);snapshot.Apply(false,true);
                }
                finally{RenderTexture.active=previous;}
                overview=snapshot;snapshot=null;printTexture=overview;OverviewCaptures++;
                BuildSheet();SortAbove(board);nextDraw=0;
            }
            catch(Exception e){Failure=e.ToString();Debug.LogError("Tactical map overview failed: "+e);}
            finally{if(go!=null)Destroy(go);if(target!=null){target.Release();Destroy(target);}if(snapshot!=null)Destroy(snapshot);capture=null;}
        }
        /// <summary>Overview only: layer-0 pieces whose bottom is this far above the player and wider than LidMinWidth are a sky lid.</summary>
        public const float LidClearance=60f,LidMinWidth=30f;
        // Five steps of lightness by the picture's own percentiles (20/40/60/80 %), so a night map whose roofs and streets differ only
        // slightly still separates, and a few lit windows cannot pin the range; each pixel keeps its hue, printed on paper.
        static void ApplyTonerPalette(Color32[] pixels)
        {
            var l=new byte[pixels.Length];var histogram=new int[256];
            for(int i=0;i<pixels.Length;i++){var p=pixels[i];int y=(p.r*54+p.g*183+p.b*19)>>8;l[i]=(byte)y;histogram[y]++;}
            var level=new byte[256];int seen=0,tone=0;
            for(int y=0;y<256;y++){level[y]=(byte)tone;seen+=histogram[y];while(tone<4&&seen>=(tone+1)*pixels.Length/5)tone++;}
            Color dark=ZineTheme.Toner,light=ZineTheme.Paper;
            for(int i=0;i<pixels.Length;i++)
            {
                var p=pixels[i];float top=Mathf.Max(1,Mathf.Max(p.r,Mathf.Max(p.g,p.b)));var ink=Color.Lerp(Color.white,new Color(p.r/top,p.g/top,p.b/top,1),.9f);
                var c=Color.Lerp(dark,new Color(light.r*ink.r,light.g*ink.g,light.b*ink.b,1),(level[l[i]]+1)/5f);c.a=1;pixels[i]=c;
            }
        }
        void ReleaseOverview()
        {
            captureGeneration++;if(capture!=null){StopCoroutine(capture);capture=null;}
            if(overview!=null){if(printTexture==overview)printTexture=null;if(printMaterial!=null&&printMaterial.mainTexture==overview)printMaterial.mainTexture=null;Destroy(overview);overview=null;}
        }

        TextMeshPro MakeText(Transform parent,string value,ZineFont font,float cap,Color colour,float width,TextAlignmentOptions align)
        {
            var t=ZineText.Create(parent,"Map text",value,font,cap,Distance,colour,width,align);
            Material m;if(!textMaterials.TryGetValue(font,out m)){m=new Material(ZineFonts.Get(font).material){renderQueue=QueueText};owned.Add(m);textMaterials[font]=m;}
            t.fontSharedMaterial=m;t.gameObject.layer=5;t.renderer.sortingOrder=SheetSortingOrder;return t;
        }

        // v0.1.0 Anchor: snapshot the headset in world space on open. A near-vertical gaze still has a usable right axis.
        void Anchor()
        {
            var head=root.Rig.Head.transform;var forward=Vector3.ProjectOnPlane(head.forward,Vector3.up);
            if(forward.sqrMagnitude<.0001f)forward=Vector3.Cross(head.right,Vector3.up);
            forward.Normalize();var yaw=Quaternion.LookRotation(forward,Vector3.up);
            locomotionAnchor=root.Rig.LocomotionAnchorPosition;bodyRotation=root.Rig.transform.rotation;
            board.localScale=Vector3.one*BoardScale;
            // TACMAP-POINT r23.5: along the support hand's aim at 0.84 m; the head anchor stays as the fallback.
            if(AnchorAtHand(head,forward))return;
            board.SetPositionAndRotation(head.position+forward*.8f-Vector3.up*.25f,yaw*Quaternion.Euler(18,0,0));
        }
        bool AnchorAtHand(Transform head,Vector3 forward)
        {
            var rig=root.Rig;int support=SupportHandIndex();var hand=SupportHand();if(rig==null||hand==null||!hand.gameObject.activeInHierarchy)return false;
            bool aimTracked=support==0?rig.LeftAimTracked:rig.RightAimTracked;
            var origin=aimTracked?(support==0?rig.LeftAimPosition:rig.RightAimPosition):hand.position;
            var ray=HandsWeapons.R23TrackedGripPose.Forward(hand);
            float bx,by,bz,fx,fy,fz;
            if(!R26TacticalMapPlacement.Solve(head.position.x,head.position.y,head.position.z,forward.x,forward.z,rig.transform.position.y,origin.x,origin.y,origin.z,ray.x,ray.y,ray.z,out bx,out by,out bz,out fx,out fy,out fz))return false;
            board.SetPositionAndRotation(new Vector3(bx,by,bz),Quaternion.LookRotation(new Vector3(fx,fy,fz),Vector3.up));return true;
        }
        void FollowBody()
        {
            // HUD19 TACMAP-ORBIT: walking moves the board with the locomotion anchor, but the rig turns about the HEAD
            // (R23VRRig.ApplyMotorTurn), so body yaw rotates the board about the head, not about the anchor.
            var anchor=root.Rig.LocomotionAnchorPosition;var rotation=root.Rig.transform.rotation;
            float yaw=Mathf.DeltaAngle(0,(rotation*Quaternion.Inverse(bodyRotation)).eulerAngles.y);var head=root.Rig.Head.transform.position;var step=anchor-locomotionAnchor;var at=board.position;
            R26TacticalMapFollow.Step(ref at.x,ref at.y,ref at.z,step.x,step.y,step.z,head.x,head.z,yaw);
            board.SetPositionAndRotation(at,Quaternion.AngleAxis(yaw,Vector3.up)*board.rotation);
            locomotionAnchor=anchor;bodyRotation=rotation;
        }

        void OnDisable(){UnbindRoster();Close();}
        void OnDestroy()
        {
            UnbindRoster();ReleaseOverview();ReleaseRace();DestroyLaser();
            foreach(var m in owned)if(m!=null)Destroy(m);if(ink!=null)Destroy(ink);if(cardInk!=null)Destroy(cardInk);if(faces!=null)Destroy(faces);if(board!=null)Destroy(board.gameObject);
        }
        static Vector3 V(Float3 v){return new Vector3(v.X,v.Y,v.Z);}
    }
}
#endif
