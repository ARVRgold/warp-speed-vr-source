using System;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using Ashfall.Core;
using Ashfall.Integration.Playable.JumpPads;
using Ashfall.Integration.Playable.TeamLaunch;
#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Networking;
#endif

namespace Ashfall.Integration.Playable.World
{
    // MAPFORGE: runtime discovery of "forge:<slug>" maps from StreamingAssets/PlayableR23/Maps/forge-index.json.
    // The index and every listed map's gameplay.json are read once at start-up, so the catalog, match rules,
    // spawns, launch frame, loot, pads and stations can all answer synchronously for a forge id.
    public static class R27ForgeCatalog
    {
        public const string Prefix="forge:";
        static readonly Regex Slug=new Regex("^[a-z0-9][a-z0-9-]{1,39}$",RegexOptions.CultureInvariant);
        sealed class Entry
        {
            internal R27ForgeIndexRow Row;internal R23MapChoice Choice;internal R27ForgeGameplay Gameplay;internal string GameplayFailure;internal R24LaunchMapInfo Launch;
            internal float SolidMinY = Single.NaN, SolidMaxY = Single.NaN;
            internal byte[] PreviewBytes;
#if UNITY_6000_0_OR_NEWER
            internal Texture2D Preview;
#endif
        }
        static readonly List<Entry> entries=new List<Entry>();
        static readonly Dictionary<string,Entry> byId=new Dictionary<string,Entry>(StringComparer.Ordinal);
        static bool loaded;
        public static string Failure{get;private set;}
        public static bool Loaded{get{return loaded;}}
        public static int Count{get{EnsureLoaded();return entries.Count;}}
        public static bool IsForge(string id){return id!=null&&id.StartsWith(Prefix,StringComparison.Ordinal);}

        public static string[] Ids{get{EnsureLoaded();var result=new string[entries.Count];for(int i=0;i<result.Length;i++)result[i]=entries[i].Row.id;return result;}}
        public static string Creator(string id){Entry entry;return Read(id,out entry)?entry.Row.creator??"":"";}
        public static R27ForgeGameplay Gameplay(string id){Entry entry;return Read(id,out entry)?entry.Gameplay:null;}
        public static string GameplayFailure(string id){Entry entry;return Read(id,out entry)?entry.GameplayFailure:null;}
        public static bool TryPods(string id,out bool pods){pods=false;Entry entry;if(!Read(id,out entry))return false;pods=entry.Gameplay!=null&&entry.Gameplay.Pods;return true;}
        static bool Read(string id,out Entry entry){entry=null;if(!IsForge(id))return false;EnsureLoaded();return byId.TryGetValue(id,out entry);}

        // The launch frame is the one record spawns, the zone, pods and the tactical map all read.
        // Its "catalog" rectangle is in source (Godot) axes: source Z = -Unity Z.
        public static bool TryLaunchRow(string id,out R24LaunchMapInfo row)
        {
            row=null;Entry entry;if(!Read(id,out entry)||entry.Gameplay==null)return false;
            if(entry.Launch==null)entry.Launch=BuildLaunch(entry);
            row=entry.Launch;return row!=null;
        }
        static R24LaunchMapInfo BuildLaunch(Entry entry)
        {
            var g = entry.Gameplay;
            bool hasSolids = R27ForgeJson.Finite(entry.SolidMaxY);
            float authoredTop = g.teamLaunch == null ? Single.NaN : g.teamLaunch.deploymentTop;
            float top = Math.Max(entry.SolidMaxY, R27ForgeJson.Finite(authoredTop) ? authoredTop : 40f);
            var info = new R24LaunchMapInfo(entry.Row.id, entry.Row.folder, new Float3(), new Float3(),
                g.MinX, -g.MaxZ, g.MaxX, -g.MinZ, false, entry.SolidMinY, entry.SolidMaxY,
                hasSolids, hasSolids ? top : 0, "", entry.Row.manifestSha256 ?? "");
            var spawns=new List<Float3>();foreach(var point in g.Ffa)spawns.Add(F(point.position));
            var loot=new List<Float3>();foreach(var point in g.Caches)loot.Add(F(point.position));
            info.SetCandidates(spawns.ToArray(),loot.ToArray());
            return info;
        }
        static Float3 F(float[] p){return new Float3(p[0],p[1],p[2]);}

        internal static R23MapChoice[] Choices()
        {
            EnsureLoaded();
            var choices = new List<R23MapChoice>(entries.Count);
            foreach (var entry in entries)
            {
                if (entry.Gameplay == null) continue;
                if (entry.Choice.Id == R23MapCatalog.DefaultId) choices.Insert(0, entry.Choice);
                else choices.Add(entry.Choice);
            }
            return choices.ToArray();
        }

        internal static R23MapChoice FindChoice(string id)
        {
            return Read(id, out var entry) && entry.Gameplay != null ? entry.Choice : null;
        }

        // Rebind after each load, once the sealed gameplay and native shapes are available.
        internal static void Bind(string id, R27ForgeGameplay gameplay, float solidMinY, float solidMaxY)
        {
            if (gameplay == null || !Read(id, out var entry)) return;
            entry.Gameplay = gameplay;
            entry.GameplayFailure = null;
            entry.SolidMinY = solidMinY;
            entry.SolidMaxY = solidMaxY;
            entry.Launch = null;
        }

        static void Accept(string indexJson,Func<string,string> readText,Func<string,byte[]> readBytes)
        {
            entries.Clear();byId.Clear();
            var index=String.IsNullOrEmpty(indexJson)?null:
#if UNITY_6000_0_OR_NEWER
                JsonUtility.FromJson<R27ForgeIndex>(indexJson);
#else
                (R27ForgeIndex)null;
#endif
            if(index==null||index.maps==null){Failure="forge-index.json is missing or invalid";return;}
            if(index.version!=1){Failure="forge-index.json version must be 1";return;}
            foreach(var row in index.maps)
            {
                if(row==null||!IsForge(row.id)||!Slug.IsMatch(row.id.Substring(Prefix.Length))||row.folder!="Maps/forge-"+row.id.Substring(Prefix.Length)||byId.ContainsKey(row.id))
                {Warn("forge-index row ignored: "+(row==null?"null":row.id+" -> "+row.folder));continue;}
                var entry=new Entry{Row=row,Choice=new R23MapChoice(row.id,String.IsNullOrEmpty(row.title)?row.id.Substring(Prefix.Length).ToUpperInvariant():row.title,row.folder)};
                try{string text=readText(row.folder+"/gameplay.json");if(text==null)entry.GameplayFailure="gameplay.json unreadable";else entry.Gameplay=R27ForgeJson.Gameplay(text);}
                catch(Exception error){entry.GameplayFailure=error.Message;}
                if(entry.GameplayFailure!=null)Warn(row.id+": "+entry.GameplayFailure);
                try{entry.PreviewBytes=readBytes(row.folder+"/preview.jpg");}catch(Exception){entry.PreviewBytes=null;}
                entries.Add(entry);byId.Add(row.id,entry);
            }
        }
        static void Warn(string message)
        {
#if UNITY_6000_0_OR_NEWER
            Debug.LogWarning("R27 FORGE "+message);
#endif
        }

#if UNITY_6000_0_OR_NEWER
        static string Root{get{return Application.streamingAssetsPath.TrimEnd('/','\\')+"/PlayableR23/";}}
        // Android cannot read StreamingAssets through File: the index and sidecars are requested at boot and
        // polled here without blocking the main thread.
        static ContentRequest indexRequest;static List<ContentRequest> sidecarRequests;static R27ForgeIndex pendingIndex;static string pendingJson;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            if(loaded||indexRequest!=null||sidecarRequests!=null||!Root.Contains("://"))return;
            indexRequest=ContentRequest.Get(Root+"Maps/forge-index.json");indexRequest.timeout=20;indexRequest.SendWebRequest();
            var host=new GameObject("R27 forge catalog loader");UnityEngine.Object.DontDestroyOnLoad(host);host.hideFlags=HideFlags.HideAndDontSave;host.AddComponent<R27ForgeCatalogPump>();
        }
        internal static bool Pump()
        {
            if(loaded)return true;
            if(!Root.Contains("://")){LoadFiles();return true;}
            if(indexRequest==null&&sidecarRequests==null){Boot();if(indexRequest==null){loaded=true;return true;}}
            try
            {
                if(indexRequest!=null)
                {
                    if(!indexRequest.isDone)return false;
                    bool ok=indexRequest.result==UnityWebRequest.Result.Success;pendingJson=ok?indexRequest.downloadHandler.text:null;indexRequest.Dispose();indexRequest=null;
                    pendingIndex=ok?JsonUtility.FromJson<R27ForgeIndex>(pendingJson):null;sidecarRequests=new List<ContentRequest>();
                    if(pendingIndex!=null&&pendingIndex.maps!=null)foreach(var row in pendingIndex.maps)
                        foreach(string file in new[]{"/gameplay.json","/preview.jpg"})
                        {var request=ContentRequest.Get(Root+(row==null?"":row.folder)+file);request.timeout=20;request.SendWebRequest();sidecarRequests.Add(request);}
                }
                foreach(var request in sidecarRequests)if(!request.isDone)return false;
                var texts=new Dictionary<string,string>(StringComparer.Ordinal);var blobs=new Dictionary<string,byte[]>(StringComparer.Ordinal);
                for(int i=0;i<sidecarRequests.Count;i++)
                {
                    var request=sidecarRequests[i];var row=pendingIndex.maps[i/2];
                    if(row!=null&&request.result==UnityWebRequest.Result.Success){if(i%2==0)texts[row.folder+"/gameplay.json"]=request.downloadHandler.text;else blobs[row.folder+"/preview.jpg"]=request.downloadHandler.data;}
                    request.Dispose();
                }
                sidecarRequests=null;
                Accept(pendingJson,delegate(string path){string text;return texts.TryGetValue(path,out text)?text:null;},delegate(string path){byte[] blob;return blobs.TryGetValue(path,out blob)?blob:null;});
            }
            catch(Exception error)
            {
                Failure=error.Message;entries.Clear();byId.Clear();
                indexRequest?.Dispose();indexRequest=null;
                if(sidecarRequests!=null)foreach(var request in sidecarRequests)request.Dispose();
                sidecarRequests=null;
            }
            pendingIndex=null;pendingJson=null;loaded=true;
            Debug.Log("R27 FORGE catalog: "+entries.Count+" map(s)"+(Failure==null?"":" failure="+Failure));
            return true;
        }
        static void LoadFiles()
        {
            try
            {
                string path=Root+"Maps/forge-index.json";
                Accept(File.Exists(path)?File.ReadAllText(path):null,delegate(string relative){string file=Root+relative;return File.Exists(file)?File.ReadAllText(file):null;},
                    delegate(string relative){string file=Root+relative;return File.Exists(file)?File.ReadAllBytes(file):null;});
            }
            catch(Exception error){Failure=error.Message;entries.Clear();byId.Clear();}
            loaded=true;
            Debug.Log("R27 FORGE catalog: "+entries.Count+" map(s)"+(Failure==null?"":" failure="+Failure));
        }
        static void EnsureLoaded()
        {
            if(!loaded)Pump();
        }

        // Picker card picture: the map folder's optional preview.jpg (decoded on first use, kept for the session).
        public static Texture2D Thumbnail(string id)
        {
            Entry entry;if(!Read(id,out entry))return null;
            if(entry.Preview==null&&entry.PreviewBytes!=null)
            {
                var texture=new Texture2D(2,2,TextureFormat.RGBA32,true);texture.name="Forge preview "+id;texture.filterMode=FilterMode.Trilinear;texture.anisoLevel=4;
                if(ImageConversion.LoadImage(texture,entry.PreviewBytes,true)&&texture.width>=16&&texture.width<=2048&&texture.height<=2048){texture.wrapMode=TextureWrapMode.Clamp;entry.Preview=texture;}
                else UnityEngine.Object.Destroy(texture);
                entry.PreviewBytes=null;
            }
            return entry.Preview;
        }
        public static bool TryPads(string id,Transform mapRoot,out R23SourcePad[] pads)
        {
            pads=null;var data=Gameplay(id);if(data==null||mapRoot==null)return false;
            var result=new List<R23SourcePad>();float scale=Mathf.Abs(mapRoot.lossyScale.x);
            for(int i=0;i<data.Pads.Length;i++)
            {
                var row=data.Pads[i];Vector3 normal=row.normal==null||row.normal.Length==0?Vector3.up:V(row.normal);if(normal.sqrMagnitude<.25f)continue;normal.Normalize();
                Vector3 center=mapRoot.TransformPoint(V(row.position));normal=mapRoot.TransformDirection(normal);
                result.Add(new R23SourcePad(id+"/pad/"+i,new Float3(center.x,center.y,center.z),new Float3(normal.x,normal.y,normal.z),row.radius*scale,row.speed,normal.y<.985f));
            }
            pads=result.ToArray();return true;
        }
        public static bool TryStations(string id,Transform mapRoot,out R23SourceHealthStation[] stations)
        {
            stations=null;var data=Gameplay(id);if(data==null||mapRoot==null)return false;
            var result=new R23SourceHealthStation[data.Stations.Length];
            for(int i=0;i<result.Length;i++)
            {
                var row=data.Stations[i];Vector3 normal=row.normal==null||row.normal.Length==0?Vector3.up:V(row.normal);if(normal.sqrMagnitude<1e-6f)normal=Vector3.up;
                Vector3 center=mapRoot.TransformPoint(V(row.position));normal=mapRoot.TransformDirection(normal.normalized);
                result[i]=new R23SourceHealthStation(id+"/health/"+i,new Float3(center.x,center.y,center.z),new Float3(normal.x,normal.y,normal.z),row.radius,row.healthPerSecond>0?row.healthPerSecond:10);
            }
            stations=result;return true;
        }
        static Vector3 V(float[] p){return new Vector3(p[0],p[1],p[2]);}
#else
        static void EnsureLoaded(){loaded=true;}
#endif
    }
#if UNITY_6000_0_OR_NEWER
    sealed class R27ForgeCatalogPump:MonoBehaviour{void Update(){if(R27ForgeCatalog.Pump())Destroy(gameObject);}}
#endif
}
