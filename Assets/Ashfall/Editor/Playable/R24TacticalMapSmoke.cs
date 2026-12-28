#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.IO;using System.Reflection;
using Ashfall.Core;using Ashfall.Modules.Player;using Ashfall.Integration.Playable;using Ashfall.Integration.Playable.Input;using Ashfall.Integration.Playable.Match;using Ashfall.Integration.Playable.UI;using UnityEngine;using UnityEditor;using UnityEngine.Rendering.Universal;
namespace Ashfall.Editor.Playable
{
    // 0.2.1 (v021 assignment 2): v0.1.0 b2 interaction restored on the 0.2.0 sheet. These groups enforce it: only the support
    // trigger opens it; it opens once at the exact 0.84 m solve along the support hand's aim (R26TacticalMapPlacement.Solve),
    // facing the eye; while held it stays world-locked to the body (hand motion and hand distance change nothing: no fold-out,
    // zoom or switching), walking carries it and turning swings it about the head (R26TacticalMapFollow); release, focus loss and
    // menus close it; repeated cycles leave exactly one current-map print; a map without a baked print still shows the map
    // (one-shot overview), never a placeholder card; the live destination is drawn from the shared objective point.
    // Unchanged: no colliders, never writes tracked pose, keeps the inventory, host map rule, dead-page open.
    public static partial class R24Feedback6237Smoke
    {
        // Wide (SHAFT, 1.5:1) for "Range", tall (SPILLWAY, 0.84:1) for "Alpha": the print fills the sheet at its own aspect.
        static IEnumerator TacticalImage(R23PlayableLoop loop,Action<string> note,bool alpha)
        {
            var original=loop.UI.Settings;try
            {
                string id=alpha?"forge:spillway":"forge:shaft";
                loop.ReturnToLobby();loop.UI.OpenMaps();Need(loop.UI.ChooseMap(id),"Map card "+id);float until=Time.realtimeSinceStartup+90;while(!loop.Ready&&loop.Failure==null&&Time.realtimeSinceStartup<until)yield return null;Need(loop.Ready&&loop.Map.MapId==id,id+" loaded");loop.StartPlaying();loop.Gameplay.HolsterCurrent();Call(loop,"ApplySettings",original.With(dominantHand:1));Need(loop.Gameplay.SetPreferredHandWhenHolstered(1),"Hand mode");for(int i=0;i<8;i++)loop.Rig.SmokeXrMove(Vector2.zero,.02f);
                loop.Rig.SmokeTrackedHands(new HandSample{Tracked=true,Trigger=1},new HandSample{Tracked=true});loop.SmokeUiUpdate();var map=loop.TacticalMap;Need(map.Opened,"Support hold opens the sheet");
                CheckSheet(loop,note,id);map.Refresh();CaptureTactical(loop,alpha?"spillway-tall":"shaft-wide");
                if(alpha)
                {
                    // Map change to a second map: the sheet rebinds and opens on that map's baked print at once (no runtime capture).
                    // (Until 0.3.0 this used the campaign map TALLOWGATE; the campaign and its maps were cut.)
                    try
                    {
                        const string campaignMap="forge:amp-sky";
                        map.Close();loop.ReturnToLobby();loop.UI.OpenMaps();Need(loop.UI.ChooseMap(campaignMap),"Map card "+campaignMap);float campaignDeadline=Time.realtimeSinceStartup+90;while(!loop.Ready&&loop.Failure==null&&Time.realtimeSinceStartup<campaignDeadline)yield return null;Need(loop.Ready&&loop.Map.MapId==campaignMap,campaignMap+" loaded");loop.StartPlaying();loop.Gameplay.HolsterCurrent();for(int i=0;i<8;i++)loop.Rig.SmokeXrMove(Vector2.zero,.02f);
                        loop.Rig.SmokeTrackedHands(new HandSample{Tracked=true,Trigger=1},new HandSample{Tracked=true});loop.SmokeUiUpdate();Need(map.Opened&&map.BoundMap==campaignMap,"Map change rebinds the sheet to "+campaignMap+" (bound "+map.BoundMap+")");
                        for(int i=0;i<10&&!map.HasPrint;i++){yield return null;loop.SmokeUiUpdate();}
                        Need(map.HasPrint&&map.BakedPrint&&map.Print.name==V020MapPrints.Slug(campaignMap),"Second map opens on its baked print at once, no runtime capture ("+map.Failure+" "+map.OverviewCaptureInfo+")");
                        CheckSheet(loop,note,campaignMap);CheckOneMap(map,note,campaignMap);CaptureTactical(loop,"amp-sky-print");
                        foreach(var printed in new[]{campaignMap,"forge:screamline"})NonblankPrint(note,printed);
                        // Pull the hand far out and hold: no fold-out (the 0.2.0 distance switch), the board does not move.
                        var support=loop.Rig.Left;var head=loop.Rig.Head.transform;var savedHand=support.position;var before=map.Board.position;
                        support.position=head.position+Vector3.ProjectOnPlane(head.forward,Vector3.up).normalized*.7f;for(int i=0;i<40;i++){loop.SmokeUiUpdate();yield return null;}
                        Need((map.Board.position-before).magnitude<.001f,"Hand distance does not move or switch the board");CheckOneMap(map,note,campaignMap);support.position=savedHand;
                        ObjectiveChecks(loop,note);
                    }finally{R24TacticalMap.ObjectiveOverride=null;}
                }
                loop.ReturnToLobby();Need(!map.Opened,"Withdrawal hides the sheet");
            }finally{loop.TacticalMap.Close();loop.ReturnToLobby();Call(loop,"ApplySettings",original);}yield return null;
        }
        // The sheet is the print: one torn print mesh, sheet aspect = print rectangle aspect = baked pixels, content box = sheet / 1.08
        // per axis, nothing fully transparent, no frame or grid quads.
        static void CheckSheet(R23PlayableLoop loop,Action<string> note,string id)
        {
            var map=loop.TacticalMap;V020MapPrints.Row row;
            Need(map.HasPrint&&V020MapPrints.TryRead(id,out row),"Baked print for "+id);V020MapPrints.TryRead(id,out row);
            float sheetAspect=map.SheetSize.x/map.SheetSize.y,rectAspect=map.PrintRect.width/map.PrintRect.height,pixelAspect=map.Print.width/(float)map.Print.height;
            Need(Mathf.Abs(sheetAspect/rectAspect-1)<.002f,"Sheet aspect = print rectangle aspect ("+sheetAspect+" vs "+rectAspect+")");
            Need(Mathf.Abs(pixelAspect/rectAspect-1)<.01f,"Print pixels are not stretched ("+pixelAspect+" vs "+rectAspect+")");
            Need(Mathf.Abs(Mathf.Max(map.SheetSize.x,map.SheetSize.y)-R24TacticalMap.LongSide)<.0005f,"Long side 0.30 m (sheet units)");
            Need(Mathf.Abs(map.Board.lossyScale.x-R24TacticalMap.BoardScale)<.0005f,"Board scaled for the 0.84 m distance ("+map.Board.lossyScale.x+")");
            Need(map.ContentShare>=.85f,"At least 85 % of the sheet is the map's content box ("+map.ContentShare+")");
            int prints=0,renderers=0;string printNames="";
            foreach(var r in map.Board.GetComponentsInChildren<Renderer>(false))
            {
                renderers++;if(r.name.StartsWith("Print ",StringComparison.Ordinal)){prints++;printNames+=" "+r.name+"@"+r.transform.parent.name;}
                foreach(var m in r.sharedMaterials)if(m!=null){foreach(var msg in ShaderUtil.GetShaderMessages(m.shader))Need(msg.severity.ToString()!="Error",msg.message);if(m.HasProperty("_Color"))Need(m.color.a>0,"No alpha-0 material: "+r.name);}
                var f=r.GetComponent<MeshFilter>();if(f!=null&&f.sharedMesh!=null){var c=f.sharedMesh.colors;foreach(var col in c)Need(col.a>0,"No alpha-0 vertex: "+r.name);}
                Need(r.name.IndexOf("grid",StringComparison.OrdinalIgnoreCase)<0&&r.name.IndexOf("frame",StringComparison.OrdinalIgnoreCase)<0&&r.name.IndexOf("roster",StringComparison.OrdinalIgnoreCase)<0,"No frame, grid or roster part: "+r.name);
            }
            Need(prints==1,"Exactly one print mesh (the torn sheet itself), found "+prints+":"+printNames);
            Need(map.Board.GetComponentsInChildren<Collider>(true).Length==0,"Sheet has no physical blockers");
            note(id+" sheet="+map.SheetSize.x.ToString("0.###")+"x"+map.SheetSize.y.ToString("0.###")+" m aspect="+sheetAspect.ToString("0.###")+" print="+map.Print.width+"x"+map.Print.height+" rect="+map.PrintRect+" contentShare="+map.ContentShare.ToString("0.###")+" renderers="+renderers+" status='"+map.StatusCaption+"' scale="+map.ScaleCaption);
        }
        // A baked print carries map content, not one flat tone: the first campaign bakes printed blank paper (Tallowgate) or the sky
        // net (River). Reads the imported PNG (the runtime texture is not CPU-readable): at least three luminance bins each cover
        // 5 % of the print, none more than 75 %.
        static void NonblankPrint(Action<string> note,string id)
        {
            string path="Assets/Ashfall/Integration/Playable/Input/Resources/V020MapPrints/"+V020MapPrints.Slug(id)+".png";V020MapPrints.Row row;
            Need(V020MapPrints.TryRead(id,out row)&&File.Exists(path),"Baked print row and PNG for "+id);
            var t=new Texture2D(2,2,TextureFormat.RGBA32,false);try
            {
                Need(t.LoadImage(File.ReadAllBytes(path))&&t.width==row.width&&t.height==row.height,"Print PNG matches its row ("+t.width+"x"+t.height+" vs "+row.width+"x"+row.height+")");
                var px=t.GetPixels32();var bins=new int[8];foreach(var c in px)bins[Mathf.Min(7,((c.r*54+c.g*183+c.b*19)>>8)/32)]++;
                int levels=0;float top=0;string shares="";foreach(var b in bins){float f=b/(float)px.Length;if(f>=.05f)levels++;top=Mathf.Max(top,f);shares+=f.ToString("0.00")+" ";}
                Need(levels>=3&&top<=.75f,"Print of "+id+" shows map content, not a flat sheet (luma bins "+shares+")");
                note(id+" print nonblank: levels="+levels+" top="+top.ToString("0.00")+" bins "+shares);
            }finally{UnityEngine.Object.DestroyImmediate(t);}
        }
        // Exactly one current map on the board: one print mesh, no campaign panels, no placeholder text.
        static void CheckOneMap(R24TacticalMap map,Action<string> note,string id)
        {
            int prints=0,panels=0;
            foreach(var r in map.Board.GetComponentsInChildren<Renderer>(false))
            {
                if(r.name.StartsWith("Print ",StringComparison.Ordinal))prints++;
                for(var t=r.transform;t!=null&&t!=map.Board;t=t.parent)if(t.name.StartsWith("Region ",StringComparison.Ordinal)||t.name.IndexOf("fold-out",StringComparison.OrdinalIgnoreCase)>=0){panels++;break;}
            }
            foreach(var t in map.Board.GetComponentsInChildren<TMPro.TextMeshPro>(false))Need(t.text.IndexOf("NO MAP PRINT",StringComparison.Ordinal)<0&&t.text.IndexOf("NOT YET SEEN",StringComparison.Ordinal)<0,"No placeholder text on the board: "+t.text);
            Need(prints==1&&panels==0,"One current map print, no campaign panels (prints="+prints+" panels="+panels+")");
            Need(map.BoundMap==id,"Board shows the loaded map "+id+" (bound "+map.BoundMap+")");
        }
        // The live destination: inside the print it sits at its map point; off the print it rides the edge; false clears it;
        // its caption follows the provider each draw (moving toward and away).
        static void ObjectiveChecks(R23PlayableLoop loop,Action<string> note)
        {
            var map=loop.TacticalMap;var r=map.PrintRect;var mt=loop.Map.transform;
            Vector3 target=mt.TransformPoint(new Vector3(r.xMin+r.width*.7f,0,r.yMin+r.height*.75f));float metres=123;bool live=true;
            R24TacticalMap.ObjectiveOverride=delegate(out Vector3 w,out string a,out float m){w=target;a="GET HESTER OUT";m=metres;return live;};
            map.Refresh();Need(map.ObjectiveShown&&!map.ObjectiveOnEdge,"Destination drawn inside the print");
            Need(Vector2.Distance(map.ObjectiveUv,new Vector2(.7f,.25f))<.002f,"Destination at its map point (uv "+map.ObjectiveUv+")");
            Need(map.ObjectiveCaption=="GET HESTER OUT · 123 M","Caption is action + live metres ("+map.ObjectiveCaption+")");
            CaptureTactical(loop,"objective-inside");
            metres=87.4f;map.Refresh();Need(map.ObjectiveCaption=="GET HESTER OUT · 87 M","Caption follows the provider ("+map.ObjectiveCaption+")");
            target=mt.TransformPoint(new Vector3(r.xMax+r.width,0,r.center.y));map.Refresh();Need(map.ObjectiveShown&&map.ObjectiveOnEdge&&map.ObjectiveUv.x>.9f,"Off-print destination rides the east edge (uv "+map.ObjectiveUv+")");
            CaptureTactical(loop,"objective-edge");
            live=false;map.Refresh();Need(!map.ObjectiveShown,"False from the provider clears the destination");
            R24TacticalMap.ObjectiveOverride=null;map.Refresh();
            bool real=false;Need(!map.ObjectiveShown,"Without the override the sheet shows no destination");
            note("objective inside/edge/clear verified; live provider="+real);
        }
        static IEnumerator TacticalMap(R23PlayableLoop loop,Action<string> note)
        {
            var settings=loop.UI.Settings;var rules=R26HostSettings.Rules;try
            {
                string id=Ashfall.Integration.Playable.World.R27ForgeCatalog.Ids[0];
                loop.ReturnToLobby();loop.UI.OpenMaps();Need(loop.UI.ChooseMap(id),"Map card "+id);float until=Time.realtimeSinceStartup+90;while(!loop.Ready&&loop.Failure==null&&Time.realtimeSinceStartup<until)yield return null;Need(loop.Ready&&loop.Map.MapId==id,id+" loaded");loop.StartPlaying();
                int capacity=loop.InventoryCapacity;var inventory=string.Join("|",loop.Gameplay.OwnedWeaponActionIds);var map=loop.TacticalMap;Need(map!=null,"Tactical runtime composed");
                foreach(int hand in new[]{1,0})
                {
                    loop.Gameplay.HolsterCurrent();Call(loop,"ApplySettings",settings.With(dominantHand:hand));Need(loop.Gameplay.SetPreferredHandWhenHolstered(hand),"Preferred hand");for(int i=0;i<8;i++)loop.Rig.SmokeXrMove(Vector2.zero,.02f);
                    var left=new HandSample{Tracked=true};var right=left;loop.Rig.SmokeTrackedHands(left,right);loop.StepTacticalMap(left,right,true);Need(!map.Opened,"Neutral hold closed");
                    var primary=left;primary.Trigger=1;if(hand==0)left=primary;else right=primary;loop.StepTacticalMap(left,right,true);Need(!map.Opened,"Dominant trigger alone never opens support map");
                    left.Trigger=right.Trigger=0;if(hand==0)right.Trigger=1;else left.Trigger=1;loop.Rig.SmokeTrackedHands(left,right);loop.SmokeUiUpdate();Need(map.Opened,"Support-trigger map for dominant "+hand);
                    Need(!loop.Rig.ConstructionInputAllowed,"Map owns build input without blocking walking");Need(map.Board.GetComponentsInChildren<Collider>(true).Length==0,"Map sheet has no physical blockers");
                    var head=loop.Rig.Head.transform;var support=hand==0?loop.Rig.Right:loop.Rig.Left;var savedHead=head.rotation;var savedHand=support.position;
                    try
                    {
                        // v0.1.0: opens 0.84 m along the support hand's aim, facing the eye, on the turned heading (exact Solve output).
                        map.Sample(false,true);head.rotation=Quaternion.AngleAxis(180,Vector3.up)*Quaternion.LookRotation(Vector3.ProjectOnPlane(head.forward,Vector3.up))*Quaternion.Euler(10,0,0);
                        var forward=Vector3.ProjectOnPlane(head.forward,Vector3.up).normalized;var side=Vector3.Cross(Vector3.up,forward);
                        support.position=head.position+forward*.30f-Vector3.up*.25f+side*(hand==0?.12f:-.12f);support.rotation=Quaternion.LookRotation(forward+Vector3.up*.15f,Vector3.up);
                        loop.Rig.SmokeTrackedHands(left,right);loop.StepTacticalMap(left,right,true);Need(map.Opened,"Support trigger opens after a 180 degree head turn");
                        var ray=Ashfall.Integration.Playable.HandsWeapons.R23TrackedGripPose.Forward(support);var origin=hand==0?loop.Rig.RightAimPosition:loop.Rig.LeftAimPosition;
                        float bx,by,bz,fx,fy,fz;Need(R26TacticalMapPlacement.Solve(head.position.x,head.position.y,head.position.z,forward.x,forward.z,loop.Rig.transform.position.y,origin.x,origin.y,origin.z,ray.x,ray.y,ray.z,out bx,out by,out bz,out fx,out fy,out fz),"Solve");
                        var at=map.Board.position;float d=(at-head.position).magnitude;
                        Need((at-new Vector3(bx,by,bz)).magnitude<.001f,"Board at the exact v0.1.0 solve ("+at+" vs "+new Vector3(bx,by,bz)+")");
                        Need(d>=R26TacticalMapPlacement.BoardDistance-.001f&&d<=R26TacticalMapPlacement.MaxHeadDistance+.001f,"Board 0.84-1.15 m from the eye ("+d+")");
                        Need(Vector3.Dot(map.Board.forward,(at-head.position).normalized)>.999f,"Board faces the eye");
                        Need(Vector3.Dot(Vector3.ProjectOnPlane(at-head.position,Vector3.up).normalized,forward)>.5f,"Board opens on the turned heading");
                        // World-locked while held: moving the hand (closer, farther, sideways) moves nothing and switches nothing.
                        var placed=map.Board.position;var placedRot=map.Board.rotation;int renderers=map.Board.GetComponentsInChildren<Renderer>(false).Length;
                        foreach(var offset in new[]{forward*.15f,forward*.65f,side*.3f+Vector3.up*.3f}){support.position=head.position+offset;for(int i=0;i<30;i++)loop.StepTacticalMap(left,right,true);
                            Need((map.Board.position-placed).magnitude<.0005f&&Quaternion.Angle(map.Board.rotation,placedRot)<.01f,"Hand motion does not move the board ("+offset+")");
                            Need(map.Board.GetComponentsInChildren<Renderer>(false).Length==renderers&&Mathf.Abs(map.Board.lossyScale.x-R24TacticalMap.BoardScale)<.0005f,"Hand distance switches or zooms nothing");}
                        // Follow: walking carries the board with the locomotion anchor; head-relative offset unchanged.
                        var rel=map.Board.position-loop.Rig.LocomotionAnchorPosition;var anchor0=loop.Rig.LocomotionAnchorPosition;
                        for(int i=0;i<20;i++){loop.Rig.SmokeMenuMove(new Vector2(0,1),0,.02f);loop.StepTacticalMap(left,right,true);}
                        Need((loop.Rig.LocomotionAnchorPosition-anchor0).magnitude>.05f,"Smoke walk moved the rig");
                        Need((map.Board.position-loop.Rig.LocomotionAnchorPosition-rel).magnitude<.002f,"Walking carries the board ("+(map.Board.position-loop.Rig.LocomotionAnchorPosition-rel).magnitude+")");
                        // Follow: a body turn swings the board about the head; it keeps its distance and still faces the eye.
                        float yaw0=loop.Rig.transform.eulerAngles.y;var flat0=Vector3.ProjectOnPlane(map.Board.position-head.position,Vector3.up);
                        for(int i=0;i<25;i++){loop.Rig.SmokeMenuMove(Vector2.zero,1,.02f);loop.StepTacticalMap(left,right,true);}
                        float turned=Mathf.DeltaAngle(yaw0,loop.Rig.transform.eulerAngles.y);var flat1=Vector3.ProjectOnPlane(map.Board.position-head.position,Vector3.up);
                        Need(Mathf.Abs(turned)>5f,"Smoke turn rotated the rig ("+turned+")");
                        Need(Mathf.Abs(Mathf.DeltaAngle(turned,Vector3.SignedAngle(flat0,flat1,Vector3.up)))<1.5f,"Board swings with the turn ("+Vector3.SignedAngle(flat0,flat1,Vector3.up)+" vs "+turned+")");
                        Need(Mathf.Abs(flat1.magnitude-flat0.magnitude)<.03f,"Board keeps its distance through the turn ("+flat0.magnitude+" -> "+flat1.magnitude+")");
                        note("dominant="+hand+" solve d="+d.ToString("0.###")+" walk+turn "+turned.ToString("0.#")+" deg ok");
                        // Repeated trigger cycles: each press re-solves, each release closes; one print throughout, no growth.
                        var idle=new HandSample{Tracked=true};int baseline=-1;
                        for(int c=0;c<12;c++)
                        {
                            loop.StepTacticalMap(idle,idle,true);Need(!map.Opened,"Release closes (cycle "+c+")");
                            loop.StepTacticalMap(left,right,true);Need(map.Opened,"Cycle "+c+" opens");map.Refresh();
                            int n=map.Board.GetComponentsInChildren<Renderer>(true).Length;if(baseline<0)baseline=n;Need(n==baseline,"Cycle "+c+" renderer count stable ("+n+" vs "+baseline+")");
                            CheckOneMap(map,note,loop.Map.MapId);
                        }
                    }
                    finally{head.rotation=savedHead;support.position=savedHand;map.Close();loop.StepTacticalMap(left,right,true);}
                    var h=loop.Rig.Left.position;var q=loop.Rig.Left.rotation;map.Refresh();Need(loop.Rig.Left.position==h&&Quaternion.Angle(loop.Rig.Left.rotation,q)<.001f,"Map never writes tracked pose");
                    loop.StepTacticalMap(left,right,true);map.Refresh();
                    var local=loop.Map.transform.InverseTransformPoint(loop.Rig.transform.position);var r=map.PrintRect;var expected=new Vector2((local.x-r.xMin)/r.width,(r.yMax-local.z)/r.height);
                    Need(Vector2.Distance(map.PlayerUv,new Vector2(Mathf.Clamp01(expected.x),Mathf.Clamp01(expected.y)))<.001f,"You are printed at your map position (north up)");
                    note("Dominant="+hand+" open=true playerUv="+map.PlayerUv+" heading="+map.PlayerHeading+" board="+(map.Board.position-loop.Rig.Head.transform.position).magnitude.ToString("0.###")+" m");
                    loop.StepTacticalMap(left,right,false);Need(!map.Opened,"Focus loss closes immediately");loop.StepTacticalMap(left,right,true);Need(map.Opened,"Still held eligible support reopens");left.Trigger=right.Trigger=0;loop.StepTacticalMap(left,right,true);Need(!map.Opened,"Release closes");
                }
                // Host map rule: the loop gates on it (audit: nothing read it), but R24PlayableMatchRules retires the switch (old saves
                // that disabled the map are upgraded to on; no host UI exposes it), so a host cannot turn the map off. Assert that.
                var publish=typeof(R26HostSettings).GetMethod("Publish",BindingFlags.Static|BindingFlags.NonPublic);
                var openLeft=new HandSample{Tracked=true};var openRight=new HandSample{Tracked=true,Trigger=1};
                publish.Invoke(null,new object[]{rules.With("tactical_map",false)});Need(loop.TacticalMapHostEnabled,"A saved map-off rule is upgraded to on");
                publish.Invoke(null,new object[]{rules.With("tactical_map",true)});loop.StepTacticalMap(openLeft,openRight,true);Need(map.Opened,"Host map rule on opens it");map.Close();loop.StepTacticalMap(new HandSample{Tracked=true},new HandSample{Tracked=true},true);
                publish.Invoke(null,new object[]{rules});
                loop.Rig.SmokeTrackedHands(new HandSample{Tracked=true},new HandSample{Tracked=true,Trigger=1});loop.SmokeUiUpdate();Need(map.Opened,"Left-handed support is physical right");Need(map.ClaimsHand(1)&&!map.ClaimsHand(0)==!map.LaserOwnsTrigger,"0.2.0 b3 item 1: the open map claims the hand holding it (no menu pointer there) and the laser hand only while its laser is on the map (support="+map.ClaimsHand(1)+" laser="+map.ClaimsHand(0)+" onBoard="+map.LaserOwnsTrigger+")");CaptureTactical(loop,"default");
                Need(loop.InventoryCapacity==capacity&&string.Join("|",loop.Gameplay.OwnedWeaponActionIds)==inventory,"Map hold preserves inventory/capacity");loop.UI.OpenMatchRules();loop.SmokeUiUpdate();Need(!map.Opened,"Field menu closes map");loop.UI.SetPlaying();
                loop.ReturnToLobby();loop.StepTacticalMap(new HandSample{Tracked=true,Trigger=1},new HandSample{Tracked=true,Trigger=1},true);Need(!map.Opened,"Menu city refuses tactical hold");
                note("Forge sheet controls verified on "+id+"; host gate; no voice/network/HMD acceptance here.");
            }
            finally{loop.TacticalMap.Close();loop.ReturnToLobby();Call(loop,"ApplySettings",settings);}
        }
        static void CaptureTactical(R23PlayableLoop loop,string map)
        {
            var go=new GameObject("Tactical sheet capture");try{var camera=go.AddComponent<Camera>();camera.enabled=false;camera.GetUniversalAdditionalCameraData().allowXRRendering=false;camera.fieldOfView=58;camera.nearClipPlane=.02f;camera.farClipPlane=10;camera.cullingMask=1<<5;camera.transform.SetPositionAndRotation(loop.Rig.Head.transform.position,Quaternion.LookRotation(loop.TacticalMap.Board.position-loop.Rig.Head.transform.position,Vector3.up));camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.12f,.16f,.19f);string dir=Path.Combine(Path.GetDirectoryName(R23PlayableBuild.Argument("-ashfallVRSmoke")),"tactical-images");Directory.CreateDirectory(dir);CaptureTacticalLandscape(camera,Path.Combine(dir,map+"-sheet.png"));string eyeDir=R23PlayableBuild.Argument("-v020Step3Output");if(!string.IsNullOrEmpty(eyeDir)){Directory.CreateDirectory(eyeDir);PoseForEye(loop,camera);camera.cullingMask=loop.Rig.Head.cullingMask|1<<5;camera.fieldOfView=96;camera.nearClipPlane=.05f;camera.farClipPlane=2000;var hidden=new System.Collections.Generic.List<Renderer>();var eyeAt=loop.Rig.Head.transform.position;foreach(var r in UnityEngine.Object.FindObjectsByType<Renderer>())if(r.enabled&&r.gameObject.layer!=5&&!r.transform.IsChildOf(loop.TacticalMap.Board)&&r.bounds.size.magnitude<2.5f&&(r.bounds.center-eyeAt).magnitude<1.3f){r.enabled=false;hidden.Add(r);}try{CaptureTacticalEye(camera,Path.Combine(eyeDir,map+"-eye.png"));}finally{foreach(var r in hidden)if(r!=null)r.enabled=true;}camera.cullingMask=1<<5;CaptureTacticalEye(camera,Path.Combine(eyeDir,map+"-uionly.png"));}}finally{UnityEngine.Object.Destroy(go);}
        }
        // A natural open for the eye shot: support hand 0.30 m ahead, 0.25 m below the eye, 0.12 m to its side, aiming a little up,
        // then the v0.1.0 Anchor (0.84 m solve); the head looks at the board so the head-locked HUD band sits where it would.
        // The local avatar body and hands (small renderers within 1.3 m of the eye, not UI) are hidden for the eye shot: their editor
        // IK pose from a teleported hand is not what the headset shows.
        static void PoseForEye(R23PlayableLoop loop,Camera camera)
        {
            var map=loop.TacticalMap;const BindingFlags any=BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public;
            var hand=(Transform)typeof(R24TacticalMap).GetMethod("SupportHand",any).Invoke(map,null);var head=loop.Rig.Head.transform;if(hand==null)return;
            var flat=Vector3.ProjectOnPlane(head.forward,Vector3.up).normalized;var side=Vector3.Cross(Vector3.up,flat);bool left=hand==loop.Rig.Left;
            hand.position=head.position+flat*.30f-Vector3.up*.25f+side*(left?-.12f:.12f);hand.rotation=Quaternion.LookRotation(flat+Vector3.up*.2f,Vector3.up);
            typeof(R24TacticalMap).GetMethod("Anchor",any).Invoke(map,null);
            head.rotation=Quaternion.LookRotation(map.Board.position-head.position,Vector3.up);loop.SmokeUiUpdate();map.Refresh();
            Need(map.Opened&&map.Board.gameObject.activeInHierarchy,"Board still open for the eye shot");camera.transform.SetPositionAndRotation(head.position,head.rotation);
        }
        // Quest 3 per-eye resolution (2064 x 2208, 96° vertical) with the world visible behind the sheet.
        static void CaptureTacticalEye(Camera camera,string path){if(File.Exists(path))File.Delete(path);var target=RenderTexture.GetTemporary(2064,2208,24,RenderTextureFormat.ARGB32);var active=RenderTexture.active;Texture2D pixels=null;try{camera.aspect=2064f/2208f;camera.targetTexture=target;camera.Render();RenderTexture.active=target;pixels=new Texture2D(2064,2208,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,2064,2208),0,0);pixels.Apply();File.WriteAllBytes(path,pixels.EncodeToPNG());}finally{camera.targetTexture=null;camera.ResetAspect();RenderTexture.active=active;if(pixels!=null)UnityEngine.Object.Destroy(pixels);RenderTexture.ReleaseTemporary(target);}}
        static void CaptureTacticalLandscape(Camera camera,string path){if(File.Exists(path))File.Delete(path);var target=RenderTexture.GetTemporary(1200,800,24,RenderTextureFormat.ARGB32);var active=RenderTexture.active;Texture2D pixels=null;try{camera.targetTexture=target;camera.Render();RenderTexture.active=target;pixels=new Texture2D(1200,800,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,1200,800),0,0);pixels.Apply();File.WriteAllBytes(path,pixels.EncodeToPNG());}finally{camera.targetTexture=null;RenderTexture.active=active;if(pixels!=null)UnityEngine.Object.Destroy(pixels);RenderTexture.ReleaseTemporary(target);}}
    }
}
#endif
