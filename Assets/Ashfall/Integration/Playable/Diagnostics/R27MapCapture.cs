#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using Unity.Profiling;
using UnityEngine;
using Ashfall.Integration.Playable.World;
using Ashfall.Integration.Playable.World.Loot;

namespace Ashfall.Integration.Playable.Diagnostics
{
    // MAPFORGE capture mode (explicit command line only):
    //   -ashfallMapCapture <shots.json|auto> -ashfallMapCaptureMap <map id> -ashfallMapCaptureOut <dir>
    //   [-ashfallMapCaptureSize 1600x900] [-ashfallMapCaptureSettle <seconds>]
    // Loads the map through the normal solo path, enters it, presents every loot site, renders each pose with the
    // game's own head camera (real materials, sun, shadows, fog, sky, reflections) into PNG files, writes
    // captures.json (poses, per-shot cost, pixel statistics, in-engine gameplay checks) and quits.
    // Exit code 0 = every shot written, 2 = failure (captures.json says why).
    public sealed class R27MapCapture:MonoBehaviour
    {
        [Serializable]sealed class Shot{public string name="",kind="custom";public float[] position=null,lookAt=null;public float yaw=0,pitch=0,fov=60,orthoSize=0,far=0;public bool ortho=false,fog=true;public int width=0,height=0;}
        [Serializable]sealed class ShotFile{public int version=0,width=0,height=0;public bool auto=false;public Shot[] shots=null;}
        [Serializable]sealed class ShotResult
        {
            public string name="",kind="",file="";public float[] position=null;public float yaw,pitch,fov,orthoSize;public bool ortho,fog;public int width,height;
            public int trianglesInView,chunksInView,chunksHiddenByRange,otherRenderersInView,lightsLit;
            // map*: measured before loot art is presented = the map, its shadows and the sky only (budget against these).
            // frame*: the image pass, with every loot item on the map presented at once (an overstatement).
            public long mapFrameTriangles=-1,mapFrameVertices=-1,mapFrameDrawCalls=-1,mapFrameBatches=-1,mapFrameSetPass=-1;public float renderCpuMs=-1;
            public long frameTriangles=-1,frameVertices=-1,frameDrawCalls=-1,frameBatches=-1,frameSetPass=-1;
            public float meanR,meanG,meanB,lumaStd,darkFraction,brightFraction;
        }
        [Serializable]sealed class Check{public string name="";public bool ok=false;public string detail="";}
        [Serializable]sealed class Stats
        {
            public int chunks,visibleChunks,collisionMeshes,boxColliders,materials,textures;public long textureBytes,mapTriangles,collisionTriangles;public float loadSeconds,cameraFar,fallFailsafeY;
            public float[] boundsMin=null,boundsMax=null,playMin=null,playMax=null;public bool forge,sealedMap,pods;
            public int lootSitesAuthored,lootSitesValidated,lootSitesRejected,lootItemsSpawned,jumpPads,healthStations,ffaSpawns,teamSpawns,lights;
        }
        [Serializable]sealed class Result
        {
            public string map="",title="",error="",player="",output="";public bool complete=false;public float seconds;
            public Stats stats=new Stats();public List<Check> checks=new List<Check>();public List<ShotResult> shots=new List<ShotResult>();
        }

        const int MapLayerMask=1<<0;
        R23PlayableLoop root;Result result;string output,mapId,shotsPath;float began,settle=4;int defaultWidth=1600,defaultHeight=900;
        ProfilerRecorder triangles,vertices,drawCalls,batches,setPass;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void BeginIfRequested()
        {
            if(R25NetBot.Arg("-ashfallMapCapture").Length==0)return;
            var node=new GameObject("R27 map capture");DontDestroyOnLoad(node);node.AddComponent<R27MapCapture>();
        }

        IEnumerator Start()
        {
            began=Time.realtimeSinceStartup;Application.runInBackground=true;QualitySettings.vSyncCount=0;Application.targetFrameRate=60;
            shotsPath=R25NetBot.Arg("-ashfallMapCapture");mapId=R25NetBot.Arg("-ashfallMapCaptureMap");output=R25NetBot.Arg("-ashfallMapCaptureOut");
            if(output.Length==0)output=Path.Combine(Application.persistentDataPath,"map-capture");
            string size=R25NetBot.Arg("-ashfallMapCaptureSize");int cross=size.IndexOf('x');int w,h;
            if(cross>0&&Int32.TryParse(size.Substring(0,cross),out w)&&Int32.TryParse(size.Substring(cross+1),out h)&&w>=64&&h>=64&&w<=8192&&h<=8192){defaultWidth=w;defaultHeight=h;}
            float seconds;if(Single.TryParse(R25NetBot.Arg("-ashfallMapCaptureSettle"),System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out seconds)&&seconds>=0&&seconds<=120)settle=seconds;
            result=new Result{map=mapId,output=output,player=Application.version+" unity "+Application.unityVersion};
            Directory.CreateDirectory(output);
            yield return Guard(Run());
            Finish();
        }
        void Update(){if(result!=null&&!result.complete&&Time.realtimeSinceStartup-began>420){Fail("capture timed out after 420 s");Finish();}}

        // Runs a coroutine tree, turning any exception into a recorded failure instead of a hung player.
        IEnumerator Guard(IEnumerator routine)
        {
            var stack=new Stack<IEnumerator>();stack.Push(routine);
            while(stack.Count>0)
            {
                bool next;object value=null;
                try{next=stack.Peek().MoveNext();if(next)value=stack.Peek().Current;}
                catch(Exception error){Fail(error.GetType().Name+": "+error.Message+"\n"+error.StackTrace);yield break;}
                if(!next){stack.Pop();continue;}
                var nested=value as IEnumerator;if(nested!=null)stack.Push(nested);else yield return value;
            }
        }
        void Fail(string message){if(String.IsNullOrEmpty(result.error))result.error=message;Debug.LogError("R27 CAPTURE FAILED "+message);}
        bool finished;
        void Finish()
        {
            if(finished)return;finished=true;
            result.complete=String.IsNullOrEmpty(result.error);result.seconds=Time.realtimeSinceStartup-began;
            try{File.WriteAllText(Path.Combine(output,"captures.json"),JsonUtility.ToJson(result,true));}catch(Exception error){Debug.LogError("R27 CAPTURE cannot write captures.json: "+error.Message);}
            Debug.Log("R27 CAPTURE "+(result.complete?"COMPLETE ":"FAILED ")+result.shots.Count+" shot(s) -> "+output);
            Application.Quit(result.complete?0:2);
        }

        IEnumerator Run()
        {
            if(mapId.Length==0){Fail("-ashfallMapCaptureMap <id> is required");yield break;}
            float deadline=Time.realtimeSinceStartup+180;
            while(Time.realtimeSinceStartup<deadline){root=UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();if(root!=null&&(root.Ready||root.Failure!=null))break;yield return null;}
            if(root==null||!root.Ready){Fail("game did not become ready: "+(root==null?"no playable loop":root.Failure));yield break;}
            var choice=R23MapCatalog.Find(mapId);
            if(choice==null)
            {
                Fail("map id '"+mapId+"' is not in the catalog. Forge maps installed: ["+String.Join(", ",R27ForgeCatalog.Ids)+"]"+(R27ForgeCatalog.Failure==null?"":" catalog failure: "+R27ForgeCatalog.Failure));
                yield break;
            }
            mapId=choice.Id;result.map=mapId;result.title=choice.Label;
            if(R27ForgeCatalog.IsForge(mapId)&&R27ForgeCatalog.Gameplay(mapId)==null){Fail("gameplay.json rejected: "+R27ForgeCatalog.GameplayFailure(mapId));yield break;}
            int listed=-1;var offered=R23MapCatalog.AvailableMaps;for(int i=0;i<offered.Length;i++)if(offered[i].Id==mapId)listed=i;
            Note("catalog-listed",listed>=0,listed>=0?"position "+listed+" of "+offered.Length+" in the map picker list; creator='"+R24ArchiveCatalog.Creator(mapId)+"'":"the id resolves but is not offered in the picker (match start and hosting need a listed map)");
            if(R25NetBot.Arg("-ashfallMapCapturePicker")=="true")yield return PickerProof();
            root.ReturnToLobby();yield return null;
            root.SelectMap(mapId,false);yield return null;
            while((!root.Ready||!root.Map.IsLoaded||root.Map.MapId!=mapId)&&root.Failure==null&&root.Map.LoadError==null&&Time.realtimeSinceStartup<deadline)yield return null;
            if(!root.Ready||!root.Map.IsLoaded||root.Map.MapId!=mapId){Fail("map failed to load: "+(root.Map.LoadError??root.Failure??"timed out"));yield break;}
            root.UI.ClearMatchSelection();root.StartPlaying();
            float until=Time.realtimeSinceStartup+30;
            while((root.Lobby.Visible||root.WorldLoot==null||root.WorldLoot.PreparedMapId!=mapId)&&root.Failure==null&&Time.realtimeSinceStartup<until)yield return null;
            if(root.Failure!=null){Fail("entering the map failed: "+root.Failure);yield break;}
            if(root.Lobby.Visible){Fail("the map was not entered (menu still visible)");yield break;}

            // Freeze the player high above the map: its body stays out of every shot, pickup art keeps the
            // maximum presentation range around it, and only this tool moves the head camera from here on.
            var bounds=root.Map.Bounds;
            root.Rig.enabled=false;
            root.Rig.transform.position=new Vector3(bounds.center.x,bounds.max.y+350,bounds.center.z);
            Physics.SyncTransforms();
            until=Time.realtimeSinceStartup+15;while(!root.Map.EnvironmentBakeComplete&&Time.realtimeSinceStartup<until)yield return null;
            // With the player 350 m up, pickup art (40 m range) unloads: the cost pass below sees the map alone.
            until=Time.realtimeSinceStartup+1.5f;while(Time.realtimeSinceStartup<until)yield return null;
            var shots=new List<Shot>();
            bool auto=shotsPath=="auto";
            if(!auto)
            {
                ShotFile file=null;
                try{file=JsonUtility.FromJson<ShotFile>(File.ReadAllText(shotsPath));}catch(Exception error){Fail("cannot read shots file "+shotsPath+": "+error.Message);}
                if(file==null||file.version!=1||file.shots==null){Fail("shots file needs version 1 and a shots array");yield break;}
                if(file.width>=64&&file.height>=64&&R25NetBot.Arg("-ashfallMapCaptureSize").Length==0){defaultWidth=Mathf.Min(file.width,8192);defaultHeight=Mathf.Min(file.height,8192);}
                shots.AddRange(file.shots);auto=file.auto;
            }
            if(auto)AutoShots(shots,bounds);
            if(shots.Count==0){Fail("no shots to render");yield break;}
            yield return Render(shots,true);
            if(!String.IsNullOrEmpty(result.error))yield break;
            R26PickupCulling.ShowRange=1000;
            int activated=root.WorldLoot.PreparedMapId==mapId?root.WorldLoot.ForgeActivateAllSites():0;
            until=Time.realtimeSinceStartup+settle;while(Time.realtimeSinceStartup<until)yield return null;
            Describe(bounds,activated);
            fullDetail=R25NetBot.Arg("-ashfallMapCaptureDetail")=="yes";
            if(fullDetail){GunShots(shots);ItemShots(shots);}
            yield return Render(shots,false);
        }

        // 0.5.2: -ashfallMapCaptureDetail yes also takes every picture with all models in full, in the same frame (folder full/), and adds
        // guns on the floor from near to far, so the simpler versions can be compared with the full ones on the same world.
        bool fullDetail;
        void GunShots(List<Shot> shots)
        {
            var at=new List<Vector3>();
            foreach(var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>())
            {
                if(r.name!="Source rarity rim"||!r.enabled)continue;var c=r.bounds.center;bool near=false;foreach(var o in at)if((o-c).sqrMagnitude<9)near=true;if(!near)at.Add(c);
            }
            int step=Mathf.Max(1,at.Count/6);
            for(int i=0,n=0;i<at.Count&&n<6;i+=step,n++)foreach(float d in new[]{1.2f,2.5f,5,10,20})
                for(int k=0;k<12;k++)
                {
                    float a=k*Mathf.PI/6;Vector3 eye=at[i]+new Vector3(Mathf.Sin(a),0,Mathf.Cos(a))*d*.9f+Vector3.up*Mathf.Min(1.6f,d*.55f);
                    if(Physics.CheckSphere(eye,.3f,MapLayerMask,QueryTriggerInteraction.Ignore)||Physics.Linecast(eye,at[i]+Vector3.up*.15f,MapLayerMask,QueryTriggerInteraction.Ignore))continue;
                    shots.Add(Look("gun-"+n+"-"+d.ToString("0.0",System.Globalization.CultureInfo.InvariantCulture).Replace('.','_')+"m","gun",eye,at[i],90));break;
                }
        }
        // The blades, grenades, snacks and ammo boxes of this map that have simpler versions too, one of each.
        void ItemShots(List<Shot> shots)
        {
            var seen=new HashSet<long>();int n=0;
            foreach(var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>())
            {
                MeshFilter f;if(!r.enabled||!r.TryGetComponent(out f)||f.sharedMesh==null||f.sharedMesh.lodCount<2||n>=20)continue;
                if(r.GetComponentInParent<HandsWeapons.V052FarGun>()!=null&&r.transform.parent.childCount>2||r.name.StartsWith("Far gun")||r.name=="Source rarity rim")continue;
                long key=f.sharedMesh.vertexCount*1000003L+f.sharedMesh.GetIndexCount(0);if(seen.Contains(key))continue;var at=r.bounds.center;bool any=false;
                foreach(float d in new[]{.8f,1.3f,2.1f,3.3f,5,8,16})
                    for(int k=0;k<12;k++)
                    {
                        float a=k*Mathf.PI/6;Vector3 eye=at+new Vector3(Mathf.Sin(a),0,Mathf.Cos(a))*d*.9f+Vector3.up*Mathf.Min(1.6f,d*.55f);
                        if(Physics.CheckSphere(eye,.2f,MapLayerMask,QueryTriggerInteraction.Ignore)||Physics.Linecast(eye,at+Vector3.up*.1f,MapLayerMask,QueryTriggerInteraction.Ignore))continue;
                        shots.Add(Look("item-"+n+"-"+d.ToString("0.0",System.Globalization.CultureInfo.InvariantCulture).Replace('.','_')+"m","item",eye,at,90));any=true;break;
                    }
                if(!any)continue;seen.Add(key);Debug.Log("[R27 map capture] item "+n+" is "+r.transform.parent.name+"/"+r.name+" "+f.sharedMesh.GetIndexCount(0)/3+" triangles");n++;
            }
        }
        void CaptureFull(Camera head,ShotResult row,int width,int height)
        {
            HandsWeapons.V052FarGun.Off=true;HandsWeapons.V052FarGun.Tick(true);var all=UnityEngine.Object.FindObjectsByType<MeshRenderer>();foreach(var r in all)r.forceMeshLod=0;string folder=output;
            try{output=Path.Combine(folder,"full");Directory.CreateDirectory(output);Capture(head,row,width,height);}finally{output=folder;foreach(var r in all)if(r!=null)r.forceMeshLod=-1;HandsWeapons.V052FarGun.Off=false;HandsWeapons.V052FarGun.Tick(true);}
        }

        // Renders the head camera with the menu's map picker open (picker.png), as a player in the lobby sees it.
        IEnumerator PickerProof()
        {
            root.UI.OpenMaps();float until=Time.realtimeSinceStartup+1.5f;while(Time.realtimeSinceStartup<until)yield return null;
            var head=root.Rig.Head;var target=RenderTexture.GetTemporary(1600,900,24);var active=RenderTexture.active;var previous=head.targetTexture;Texture2D pixels=null;
            try
            {
                head.targetTexture=target;head.Render();RenderTexture.active=target;pixels=new Texture2D(1600,900,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,1600,900),0,0);pixels.Apply(false);
                File.WriteAllBytes(Path.Combine(output,"picker.png"),pixels.EncodeToPNG());
            }
            finally{head.targetTexture=previous;RenderTexture.active=active;RenderTexture.ReleaseTemporary(target);if(pixels!=null)Destroy(pixels);}
        }

        // ------------------------------------------------------------------ map description and checks
        void Note(string name,bool ok,string detail){result.checks.Add(new Check{name=name,ok=ok,detail=detail});}
        static float[] A(Vector3 v){return new[]{v.x,v.y,v.z};}
        static Vector3 V(float[] p){return new Vector3(p[0],p[1],p[2]);}

        void Describe(Bounds bounds,int activated)
        {
            var map=root.Map;var s=result.stats;var data=map.ForgeGameplay;
            s.forge=map.IsForge;s.sealedMap=map.ForgeSealed;s.loadSeconds=map.ForgeLoadSeconds;s.cameraFar=map.CameraFarDistance;s.fallFailsafeY=map.FallFailsafeY;
            s.boundsMin=A(bounds.min);s.boundsMax=A(bounds.max);s.chunks=map.ForgeChunkCount;s.materials=map.ForgeMaterialCount;s.textures=map.ForgeTextureCount;s.textureBytes=map.ForgeTextureBytes;
            var geometry=map.ForgeGeometryRoot;
            if(geometry!=null)
            {
                foreach(var filter in geometry.GetComponentsInChildren<MeshFilter>(true))if(filter.sharedMesh!=null&&filter.GetComponent<MeshRenderer>()!=null){s.visibleChunks++;s.mapTriangles+=Triangles(filter.sharedMesh);}
                foreach(var collider in geometry.GetComponentsInChildren<MeshCollider>(true))if(collider.sharedMesh!=null){s.collisionMeshes++;s.collisionTriangles+=Triangles(collider.sharedMesh);}
                s.boxColliders=geometry.GetComponentsInChildren<BoxCollider>(true).Length;
            }
            var loot=root.WorldLoot;
            s.lootSitesValidated=loot.ValidatedSites;s.lootSitesRejected=loot.RejectedSites;s.lootItemsSpawned=loot.SpawnedCount;
            s.jumpPads=root.JumpPads!=null&&root.JumpPads.Ready?root.JumpPads.PadCount:0;
            s.healthStations=root.HealthStations!=null&&root.HealthStations.Ready?root.HealthStations.AuthoredStations.Length:0;
            if(map.ForgeEnvironment!=null)s.lights=map.ForgeEnvironment.Data.lights.Length;
            if(data==null){Note("forge-gameplay",!map.IsForge,map.IsForge?"gameplay sidecar missing":"not a forge map: gameplay checks skipped");return;}
            s.playMin=new[]{data.MinX,data.MinZ};s.playMax=new[]{data.MaxX,data.MaxZ};s.pods=data.Pods;
            s.lootSitesAuthored=data.Caches.Length;s.ffaSpawns=data.Ffa.Length;foreach(var team in data.Teams)s.teamSpawns+=team.points.Length;

            Note("loot-sites",loot.Failure==null&&loot.ValidatedSites==data.Caches.Length&&loot.PlacementMode=="source-exported-cache-sites",
                "authored="+data.Caches.Length+" validated="+loot.ValidatedSites+" rejected="+loot.RejectedSites+" mode="+loot.PlacementMode+(loot.Failure==null?"":" failure="+loot.Failure)+" (a site needs walkable world-layer floor within 4 m below it, inside the map bounds)");
            Note("loot-items",data.Caches.Length==0||loot.SpawnedCount>=data.Caches.Length*3,"items spawned="+loot.SpawnedCount+" activatedNow="+activated+" unsupportedDraws="+loot.UnsupportedDraws);
            Note("jump-pads",s.jumpPads==data.Pads.Length,"authored="+data.Pads.Length+" live="+s.jumpPads+(root.JumpPads.Failure==null?"":" failure="+root.JumpPads.Failure));
            Note("health-stations",s.healthStations==data.Stations.Length,"authored="+data.Stations.Length+" live="+s.healthStations+(root.HealthStations.Failure==null?"":" failure="+root.HealthStations.Failure));
            TeamLaunch.R24LaunchMapInfo frame;bool framed=root.LaunchMapCatalog!=null&&root.LaunchMapCatalog.TryRead(mapId,out frame);
            Note("launch-frame",framed,"needed by spawns, zone, pods and the tactical map; pods="+TeamLaunch.R26MapPodPolicy.UsesPods(mapId));
            var bad=new List<string>();int total=0;
            SpawnCheck("warmup",data.warmup,data,false,bad,ref total);
            for(int i=0;i<data.Ffa.Length;i++)SpawnCheck("ffa["+i+"]",data.Ffa[i],data,true,bad,ref total);
            foreach(var team in data.Teams)for(int i=0;i<team.points.Length;i++)SpawnCheck("team"+team.team+"["+i+"]",team.points[i],data,true,bad,ref total);
            Note("spawns",bad.Count==0,total+" checked; "+(bad.Count==0?"all stand on walkable floor with headroom inside the play bounds":bad.Count+" bad: "+String.Join("; ",bad.GetRange(0,Mathf.Min(bad.Count,12)).ToArray())));
            var missing=new List<string>();
            for(int i=0;i<data.Pads.Length;i++)if(!Physics.Raycast(V(data.Pads[i].position)+Vector3.up*.6f,Vector3.down,2.5f,MapLayerMask,QueryTriggerInteraction.Ignore))missing.Add("pad["+i+"]");
            for(int i=0;i<data.Stations.Length;i++)if(!Physics.Raycast(V(data.Stations[i].position)+Vector3.up*.6f,Vector3.down,2.5f,MapLayerMask,QueryTriggerInteraction.Ignore))missing.Add("station["+i+"]");
            Note("pad-station-floors",missing.Count==0,missing.Count==0?"every pad and station has collision under it":"no floor within 1.9 m below: "+String.Join(", ",missing.ToArray()));
            Note("kill-floor",!data.HasKillFloor||data.killFloorY<bounds.max.y,"fallFailsafeY="+map.FallFailsafeY.ToString("0.0")+(data.HasKillFloor?" (authored)":" (default: lowest geometry - 100 m)"));
        }
        static long Triangles(Mesh mesh){long count=0;for(int i=0;i<mesh.subMeshCount;i++)count+=mesh.GetIndexCount(i)/3;return count;}
        void SpawnCheck(string name,R27ForgePoint point,R27ForgeGameplay data,bool insidePlay,List<string> bad,ref int total)
        {
            total++;Vector3 at=root.Map.transform.TransformPoint(V(point.position));RaycastHit hit;
            if(insidePlay&&(at.x<data.MinX||at.x>data.MaxX||at.z<data.MinZ||at.z>data.MaxZ)){bad.Add(name+" outside play bounds");return;}
            if(!Physics.Raycast(at+Vector3.up*1.2f,Vector3.down,out hit,3.2f,MapLayerMask,QueryTriggerInteraction.Ignore)){bad.Add(name+" no floor within 2 m below");return;}
            if(hit.normal.y<.65f){bad.Add(name+" floor too steep");return;}
            Vector3 feet=hit.point+Vector3.up*.12f;const float radius=.27f,height=2.0f;
            if(Physics.CheckCapsule(feet+Vector3.up*(radius+.02f),feet+Vector3.up*(height-radius+.02f),radius,MapLayerMask|(1<<8)|(1<<R23PlayableMap.PlayerOnlyLayer),QueryTriggerInteraction.Ignore))bad.Add(name+" blocked (needs a clear 0.54 x 2.0 m standing space)");
        }

        // ------------------------------------------------------------------ automatic shot set
        static Shot Look(string name,string kind,Vector3 eye,Vector3 target,float fov)
        {
            Vector3 d=(target-eye).normalized;if(d.sqrMagnitude<.5f)d=Vector3.forward;
            return new Shot{name=name,kind=kind,position=A(eye),yaw=Mathf.Atan2(d.x,d.z)*Mathf.Rad2Deg,pitch=-Mathf.Asin(Mathf.Clamp(d.y,-1,1))*Mathf.Rad2Deg,fov=fov};
        }
        static bool Ground(Vector3 from,float depth,out RaycastHit hit){return Physics.Raycast(from,Vector3.down,out hit,depth,MapLayerMask,QueryTriggerInteraction.Ignore);}
        // An eye position ~distance from a subject with a clear line to it; falls back to looking down from above.
        static Shot Around(string name,string kind,Vector3 subject,Vector3 preferFrom,float distance,float fov)
        {
            Vector3 flat=preferFrom-subject;flat.y=0;float start=flat.sqrMagnitude<.01f?0:Mathf.Atan2(flat.x,flat.z);
            for(int i=0;i<8;i++)
            {
                float angle=start+i*Mathf.PI/4*(i%2==0?1:-1);Vector3 eye=subject+new Vector3(Mathf.Sin(angle),0,Mathf.Cos(angle))*distance+Vector3.up*1.6f;
                if(Physics.CheckSphere(eye,.35f,MapLayerMask,QueryTriggerInteraction.Ignore))continue;
                if(Physics.Linecast(eye,subject+Vector3.up*.7f,MapLayerMask,QueryTriggerInteraction.Ignore))continue;
                return Look(name,kind,eye,subject+Vector3.up*.5f,fov);
            }
            return Look(name,kind,subject+Vector3.up*6+Vector3.back*1.5f,subject,fov);
        }
        static List<Vector3> Clusters(List<Vector3> points,float radius,int limit)
        {
            var centres=new List<Vector3>();var counts=new List<int>();
            foreach(var p in points)
            {
                int best=-1;for(int i=0;i<centres.Count;i++)if((centres[i]-p).sqrMagnitude<radius*radius){best=i;break;}
                if(best<0){centres.Add(p);counts.Add(1);}else{centres[best]=(centres[best]*counts[best]+p)/(counts[best]+1);counts[best]++;}
            }
            // Largest clusters first.
            var order=new List<int>();for(int i=0;i<centres.Count;i++)order.Add(i);order.Sort(delegate(int a,int b){int c=counts[b].CompareTo(counts[a]);return c!=0?c:a.CompareTo(b);});
            var result=new List<Vector3>();foreach(int i in order){if(result.Count>=limit)break;result.Add(centres[i]);}
            return result;
        }
        void AutoShots(List<Shot> shots,Bounds bounds)
        {
            var data=root.Map.ForgeGameplay;
            float minX=bounds.min.x,maxX=bounds.max.x,minZ=bounds.min.z,maxZ=bounds.max.z;
            if(data!=null){minX=data.MinX;maxX=data.MaxX;minZ=data.MinZ;maxZ=data.MaxZ;}
            float spanX=maxX-minX,spanZ=maxZ-minZ,span=Mathf.Max(spanX,spanZ),top=bounds.max.y,bottom=bounds.min.y;
            // Ground level = median walkable height over the play rectangle (the centre may be a tower or a pit).
            RaycastHit hit;var heights=new List<float>();
            for(int gz=0;gz<12;gz++)for(int gx=0;gx<12;gx++)if(Ground(new Vector3(Mathf.Lerp(minX,maxX,(gx+.5f)/12),top+5,Mathf.Lerp(minZ,maxZ,(gz+.5f)/12)),top-bottom+10,out hit)&&hit.normal.y>.7f)heights.Add(hit.point.y);
            heights.Sort();float groundY=heights.Count>0?heights[heights.Count/2]:root.Map.Spawn.y;
            var centre=new Vector3((minX+maxX)/2,groundY,(minZ+maxZ)/2);
            float density=RenderSettings.fog?RenderSettings.fogDensity:0;

            // 1. Plan: orthographic, north up, whole play rectangle, fog off so the layout reads.
            shots.Add(new Shot{name="plan-top",kind="plan",ortho=true,fog=false,position=new[]{centre.x,top+60,centre.z},yaw=0,pitch=90,orthoSize=span*.53f,far=top-bottom+140,width=2048,height=2048});
            // 2. Eight compass obliques from outside the bounds, 35 degrees down.
            string[] compass={"n","ne","e","se","s","sw","w","nw"};float reach=span*.5f*1.9f+20;
            for(int i=0;i<8;i++)
            {
                float a=i*Mathf.PI/4;Vector3 eye=centre+new Vector3(Mathf.Sin(a),0,Mathf.Cos(a))*reach*Mathf.Cos(35*Mathf.Deg2Rad)+Vector3.up*(reach*Mathf.Sin(35*Mathf.Deg2Rad));
                var shot=Look("oblique-from-"+compass[i],"oblique",eye,centre+Vector3.up*Mathf.Min((top-groundY)*.25f,span*.08f),50);
                shot.far=reach*2.6f+200;shot.fog=density<=0||Mathf.Exp(-density*reach)>=.5f;shots.Add(shot);
            }
            if(data==null)
            {
                shots.Add(Look("spawn-eye","spawn",root.Map.Spawn+Vector3.up*1.6f,centre+Vector3.up*1.6f,90));
                return;
            }
            // 3. Eye level (1.6 m) from spawns.
            bool authoredYaw=false;foreach(var p in data.Ffa)if(Mathf.Abs(p.yaw)>.01f)authoredYaw=true;
            Func<string,string,R27ForgePoint,Shot> eyeLevel=delegate(string name,string kind,R27ForgePoint p)
            {
                Vector3 feet=V(p.position);RaycastHit floor;if(Ground(feet+Vector3.up*1.2f,3.2f,out floor))feet=floor.point;Vector3 eye=feet+Vector3.up*1.6f;
                if(authoredYaw)return new Shot{name=name,kind=kind,position=A(eye),yaw=p.yaw,pitch=3,fov=90};
                var shot=Look(name,kind,eye,new Vector3(centre.x,eye.y-1,centre.z),90);shot.pitch=3;return shot;
            };
            shots.Add(eyeLevel("warmup-eye","warmup",data.warmup));
            int step=Mathf.Max(1,Mathf.CeilToInt(data.Ffa.Length/12f));
            for(int i=0;i<data.Ffa.Length;i+=step)shots.Add(eyeLevel("spawn-ffa-"+i.ToString("00"),"spawn",data.Ffa[i]));
            int teams=0;foreach(var team in data.Teams){if(teams++>=4)break;for(int i=0;i<team.points.Length&&i<2;i++)shots.Add(eyeLevel("spawn-team"+team.team+"-"+i,"spawn",team.points[i]));}
            // 4. Loot clusters, jump pads, health stations: the gameplay props in context.
            var caches=new List<Vector3>();foreach(var p in data.Caches)caches.Add(V(p.position));
            int index=0;foreach(var c in Clusters(caches,22,8))shots.Add(Around("loot-cluster-"+(index++),"loot",c,centre,5.5f,80));
            for(int i=0;i<data.Pads.Length&&i<4;i++)shots.Add(Around("jump-pad-"+i,"pad",V(data.Pads[i].position),centre,6.5f,80));
            for(int i=0;i<data.Stations.Length&&i<4;i++)shots.Add(Around("health-station-"+i,"station",V(data.Stations[i].position),centre,5.5f,80));
            // 5. "Sniper" views from the highest standable places.
            var perches=new List<Vector3>();const int grid=24;
            for(int gz=0;gz<grid;gz++)for(int gx=0;gx<grid;gx++)
            {
                var from=new Vector3(Mathf.Lerp(minX,maxX,(gx+.5f)/grid),top+5,Mathf.Lerp(minZ,maxZ,(gz+.5f)/grid));
                if(Ground(from,top-bottom+10,out hit)&&hit.normal.y>.7f&&!Physics.CheckCapsule(hit.point+Vector3.up*.4f,hit.point+Vector3.up*1.8f,.3f,MapLayerMask,QueryTriggerInteraction.Ignore))perches.Add(hit.point);
            }
            perches.Sort(delegate(Vector3 a,Vector3 b){return b.y.CompareTo(a.y);});
            var chosen=new List<Vector3>();
            foreach(var p in perches)
            {
                if(chosen.Count>=3||p.y<groundY+3)break;bool near=false;
                foreach(var c in chosen){Vector3 d=c-p;d.y=0;if(d.sqrMagnitude<span*span*.04f)near=true;}
                if(!near)chosen.Add(p);
            }
            for(int i=0;i<chosen.Count;i++)
            {
                Vector3 eye=chosen[i]+Vector3.up*1.6f,target=new Vector3(centre.x,groundY+1,centre.z);
                if((new Vector2(eye.x-target.x,eye.z-target.z)).sqrMagnitude<span*span*.01f)target+=new Vector3(span*.3f,0,span*.2f);
                shots.Add(Look("sniper-"+i+"-h"+Mathf.RoundToInt(chosen[i].y-groundY),"sniper",eye,target,70));
            }
        }

        // ------------------------------------------------------------------ rendering
        readonly List<ShotResult> measured=new List<ShotResult>();
        // measure=true: cost pass (no files). measure=false: image pass, carrying the cost pass's numbers.
        IEnumerator Render(List<Shot> shots,bool measure)
        {
            var head=root.Rig.Head;var map=root.Map;
            triangles=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Triangles Count");vertices=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Vertices Count");
            drawCalls=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Draw Calls Count");batches=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Batches Count");setPass=ProfilerRecorder.StartNew(ProfilerCategory.Render,"SetPass Calls Count");
            // Saved head state; the head no longer draws to the screen, so frame counters belong to one shot.
            float nearShot;Single.TryParse(R25NetBot.Arg("-ashfallMapCaptureNear"),System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out nearShot); // 0.5.2: "-ashfallMapCaptureNear 8" cuts away what is nearer than 8 m, and nothing far away rounds to the same depth any more: how it should look
            bool wasEnabled=head.enabled,wasOrtho=head.orthographic,fogWas=RenderSettings.fog;var clearWas=head.clearFlags;var backgroundWas=head.backgroundColor;float fovWas=head.fieldOfView,farWas=head.farClipPlane,nearWas=head.nearClipPlane,sizeWas=head.orthographicSize,aspectWas=head.aspect;int maskWas=head.cullingMask;var targetWas=head.targetTexture;
            head.enabled=false;head.cullingMask=maskWas&~(1<<5);map.ForgeFreezePresentation=true;
            var chunkRenderers=new List<MeshRenderer>();var chunkTriangles=new List<int>();
            var geometry=map.ForgeGeometryRoot;
            if(geometry!=null)foreach(var renderer in geometry.GetComponentsInChildren<MeshRenderer>(true)){var filter=renderer.GetComponent<MeshFilter>();if(filter!=null&&filter.sharedMesh!=null){chunkRenderers.Add(renderer);chunkTriangles.Add((int)Triangles(filter.sharedMesh));}}
            var planes=new Plane[6];ShotResult pending=null;var used=new HashSet<string>(StringComparer.Ordinal);
            try
            {
                for(int i=0;i<shots.Count;i++)
                {
                    var shot=shots[i];
                    if(shot==null||!R27ForgeJson.Vector(shot.position,3)){Fail("shot "+i+" needs position [x,y,z]");yield break;}
                    int width=Mathf.Clamp(shot.width>0?shot.width:defaultWidth,64,8192),height=Mathf.Clamp(shot.height>0?shot.height:defaultHeight,64,8192);
                    Vector3 eye=V(shot.position);Quaternion rotation;
                    if(R27ForgeJson.Vector(shot.lookAt,3)&&(V(shot.lookAt)-eye).sqrMagnitude>1e-6f){var forward=(V(shot.lookAt)-eye).normalized;rotation=Quaternion.LookRotation(forward,Mathf.Abs(forward.y)>.999f?Vector3.forward:Vector3.up);shot.yaw=rotation.eulerAngles.y;shot.pitch=Mathf.DeltaAngle(0,rotation.eulerAngles.x);}
                    else rotation=Quaternion.Euler(shot.pitch,shot.yaw,0);
                    head.transform.SetPositionAndRotation(eye,rotation);
                    head.orthographic=shot.ortho;head.aspect=(float)width/height;
                    if(shot.ortho){head.orthographicSize=shot.orthoSize>0?shot.orthoSize:50;head.nearClipPlane=.3f;head.farClipPlane=shot.far>0?shot.far:2000;}
                    else{head.fieldOfView=Mathf.Clamp(shot.fov>0?shot.fov:60,5,150);head.nearClipPlane=nearShot>0?nearShot:nearWas;head.farClipPlane=Mathf.Max(shot.far,farWas);}
                    RenderSettings.fog=fogWas&&shot.fog;
                    // A plan has no sky: a flat dark surround reads better than the sky's nadir colour.
                    if(shot.ortho){head.clearFlags=CameraClearFlags.SolidColor;head.backgroundColor=new Color(.06f,.065f,.08f,1);}else{head.clearFlags=clearWas;head.backgroundColor=backgroundWas;}
                    map.ForgePresentFor(eye);
                    string name=Sanitize(String.IsNullOrEmpty(shot.name)?"shot":shot.name);if(!used.Add(name)){name=name+"-"+i;used.Add(name);}
                    var row=new ShotResult{name=name,kind=shot.kind,file=(i+1).ToString("000")+"-"+name+".png",position=shot.position,yaw=shot.yaw,pitch=shot.pitch,fov=shot.ortho?0:head.fieldOfView,orthoSize=shot.ortho?head.orthographicSize:0,ortho=shot.ortho,fog=RenderSettings.fog,width=width,height=height};
                    GeometryUtility.CalculateFrustumPlanes(head,planes);
                    for(int c=0;c<chunkRenderers.Count;c++)
                    {
                        var renderer=chunkRenderers[c];if(renderer==null||!renderer.enabled||!renderer.gameObject.activeInHierarchy)continue;
                        if(renderer.forceRenderingOff){row.chunksHiddenByRange++;continue;}
                        if(GeometryUtility.TestPlanesAABB(planes,renderer.bounds)){row.chunksInView++;row.trianglesInView+=chunkTriangles[c];}
                    }
                    foreach(var renderer in UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude))
                        if(renderer.enabled&&!renderer.forceRenderingOff&&(head.cullingMask&(1<<renderer.gameObject.layer))!=0&&(geometry==null||!renderer.transform.IsChildOf(geometry))&&GeometryUtility.TestPlanesAABB(planes,renderer.bounds))row.otherRenderersInView++;
                    if(map.ForgeEnvironment!=null)row.lightsLit=map.ForgeEnvironment.PooledLightsLit;
                    // One frame for billboards and pooled lights to follow the head, then the shot's own frame.
                    yield return null;
                    if(measure){Measure(head,row,width,height);measured.Add(row);}
                    else
                    {
                        if(i<measured.Count){var cost=measured[i];row.renderCpuMs=cost.renderCpuMs;row.mapFrameTriangles=cost.mapFrameTriangles;row.mapFrameVertices=cost.mapFrameVertices;row.mapFrameDrawCalls=cost.mapFrameDrawCalls;row.mapFrameBatches=cost.mapFrameBatches;row.mapFrameSetPass=cost.mapFrameSetPass;}
                        if(fullDetail)CaptureFull(head,row,width,height);
                        Capture(head,row,width,height);result.shots.Add(row);
                    }
                    pending=row;
                    yield return null;
                    ReadCounters(pending,measure);pending=null;
                }
            }
            finally
            {
                head.targetTexture=targetWas;head.orthographic=wasOrtho;head.fieldOfView=fovWas;head.farClipPlane=farWas;head.nearClipPlane=nearWas;head.orthographicSize=sizeWas;head.cullingMask=maskWas;head.clearFlags=clearWas;head.backgroundColor=backgroundWas;head.enabled=wasEnabled;head.ResetAspect();if(aspectWas>0)head.aspect=aspectWas;head.ResetAspect();
                RenderSettings.fog=fogWas;map.ForgeFreezePresentation=false;
                triangles.Dispose();vertices.Dispose();drawCalls.Dispose();batches.Dispose();setPass.Dispose();
            }
        }
        const int MeasureRenders=6;
        void ReadCounters(ShotResult row,bool measure)
        {
            if(measure)
            {
                // The cost pass drew the same view MeasureRenders times in that frame.
                if(triangles.Valid)row.mapFrameTriangles=triangles.LastValue/MeasureRenders;if(vertices.Valid)row.mapFrameVertices=vertices.LastValue/MeasureRenders;if(drawCalls.Valid)row.mapFrameDrawCalls=drawCalls.LastValue/MeasureRenders;
                if(batches.Valid)row.mapFrameBatches=batches.LastValue/MeasureRenders;if(setPass.Valid)row.mapFrameSetPass=setPass.LastValue/MeasureRenders;return;
            }
            if(triangles.Valid)row.frameTriangles=triangles.LastValue;if(vertices.Valid)row.frameVertices=vertices.LastValue;if(drawCalls.Valid)row.frameDrawCalls=drawCalls.LastValue;
            if(batches.Valid)row.frameBatches=batches.LastValue;if(setPass.Valid)row.frameSetPass=setPass.LastValue;
        }
        // Main-thread cost of drawing this view (culling, shadow pass, draw submission): median of five renders.
        void Measure(Camera head,ShotResult row,int width,int height)
        {
            var descriptor=new RenderTextureDescriptor(width,height,RenderTextureFormat.ARGB32,24);descriptor.msaaSamples=4;descriptor.sRGB=false;
            var target=RenderTexture.GetTemporary(descriptor);
            try
            {
                head.targetTexture=target;head.Render();var times=new double[MeasureRenders-1];
                for(int k=0;k<times.Length;k++){double began=Time.realtimeSinceStartupAsDouble;head.Render();times[k]=(Time.realtimeSinceStartupAsDouble-began)*1000;}
                Array.Sort(times);row.renderCpuMs=(float)times[times.Length/2];
            }
            finally{head.targetTexture=null;RenderTexture.ReleaseTemporary(target);}
        }
        static string Sanitize(string name)
        {
            var text=new System.Text.StringBuilder();foreach(char c in name)text.Append(Char.IsLetterOrDigit(c)||c=='-'||c=='_'?c:'-');
            return text.Length>60?text.ToString(0,60):text.ToString();
        }
        void Capture(Camera head,ShotResult row,int width,int height)
        {
            var descriptor=new RenderTextureDescriptor(width,height,RenderTextureFormat.ARGB32,24);descriptor.msaaSamples=4;descriptor.sRGB=false;
            var target=RenderTexture.GetTemporary(descriptor);var active=RenderTexture.active;Texture2D pixels=null;
            try
            {
                head.targetTexture=target;head.Render();RenderTexture.active=target;
                pixels=new Texture2D(width,height,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,width,height),0,0);pixels.Apply(false);
                File.WriteAllBytes(Path.Combine(output,row.file),pixels.EncodeToPNG());
                var data=pixels.GetRawTextureData<byte>();int stride=Mathf.Max(1,(width*height)/60000);double r=0,g=0,b=0,luma=0,luma2=0;int n=0,dark=0,bright=0;
                for(int p=0;p<width*height;p+=stride)
                {
                    int at=p*3;float pr=data[at],pg=data[at+1],pb=data[at+2],l=.2126f*pr+.7152f*pg+.0722f*pb;
                    r+=pr;g+=pg;b+=pb;luma+=l;luma2+=l*l;n++;if(l<10)dark++;if(l>245)bright++;
                }
                row.meanR=(float)(r/n);row.meanG=(float)(g/n);row.meanB=(float)(b/n);row.lumaStd=(float)Math.Sqrt(Math.Max(0,luma2/n-(luma/n)*(luma/n)));row.darkFraction=(float)dark/n;row.brightFraction=(float)bright/n;
            }
            finally{head.targetTexture=null;RenderTexture.active=active;RenderTexture.ReleaseTemporary(target);if(pixels!=null)Destroy(pixels);}
        }
    }
}
#endif
