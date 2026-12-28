using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    // MAPFORGE: forge-map half of the loader. A forge map is manifest v2 geometry plus two sidecars:
    // environment.json (R27ForgeEnvironment) and gameplay.json (R27ForgeGameplay). map.json's "forge" block
    // carries their SHA-256 and the geometry's, so the one manifest hash the lobby compares pins the whole map.
    public sealed partial class R23PlayableMap
    {
        R27ForgeBlock forgeBlock;R27ForgeEnvironment forgeEnvironment;R27ForgeRuntime forgeRuntime;
        public bool IsForge{get{return forgeBlock!=null;}}
        public R27ForgeGameplay ForgeGameplay{get;private set;}
        public R27ForgeEnvironment ForgeEnvironment{get{return forgeEnvironment;}}
        public string ForgeCreator{get{return forgeBlock==null?"":forgeBlock.creator??"";}}
        public bool ForgeSealed{get{return forgeBlock!=null&&!String.IsNullOrEmpty(forgeBlock.geometrySha256)&&!String.IsNullOrEmpty(forgeBlock.environmentSha256)&&!String.IsNullOrEmpty(forgeBlock.gameplaySha256);}}
        public int ForgeChunkCount{get{return manifest==null?0:manifest.chunks;}}
        public int ForgeMaterialCount{get{return materials==null?0:materials.Length;}}
        public long ForgeTextureBytes{get{long total=0;foreach(var texture in textures.Values)if(texture!=null)total+=(long)texture.width*texture.height*4*4/3;return total;}}
        public int ForgeTextureCount{get{return textures.Count;}}
        public float ForgeLoadSeconds{get;private set;}
        internal Camera ForgeViewCamera{get{return viewCamera;}}
        internal Transform ForgeGeometryRoot{get{return geometryRoot==null?null:geometryRoot.transform;}}
        internal global::Ashfall.Integration.Playable.Speed.SpeedPlayEdge ForgeEdge{get;private set;}
        float forgeLoadStarted;

        void BeginForge(string json)
        {
            forgeBlock=null;ForgeGameplay=null;forgeLoadStarted=Time.realtimeSinceStartup;ForgeLoadSeconds=0;
            if(!R27ForgeCatalog.IsForge(MapId))return;
            var probe=JsonUtility.FromJson<R27ForgeManifestProbe>(json);
            if(manifest.version!=2||probe==null||probe.forge==null||probe.forge.format!=1)throw new InvalidDataException("Forge map.json needs version 2 and a forge block with format 1");
            if(!String.IsNullOrEmpty(manifest.environmentFile)||!String.IsNullOrEmpty(manifest.cyberEnvironmentFile)||!String.IsNullOrEmpty(manifest.towerFixturesFile)||!String.IsNullOrEmpty(manifest.architectureFile)||!String.IsNullOrEmpty(manifest.solidVolumesFile)||!String.IsNullOrEmpty(manifest.sourceCutsFile)||manifest.destructibles!=null&&manifest.destructibles.Length>0)
                throw new InvalidDataException("Forge map.json sets a field reserved for built-in maps");
            foreach(var row in manifest.materials)if(row==null||String.IsNullOrEmpty(row.name)||row.profile=="alpine")throw new InvalidDataException("Forge material rows need a name and a standard or cyberWeathered profile");
            forgeBlock=probe.forge;
        }

        IEnumerator LoadForgeSidecars()
        {
            if(forgeBlock==null)yield break;
            yield return Fetch("environment.json");
            R27ForgeEnvironmentData environmentData=null;
            try
            {
                var bytes=TakeResponse();
                if(!String.IsNullOrEmpty(forgeBlock.environmentSha256)&&R27ForgeJson.Sha256(bytes)!=forgeBlock.environmentSha256)throw new InvalidDataException("Forge environment.json does not match the sealed map.json");
                environmentData=R27ForgeJson.Environment(System.Text.Encoding.UTF8.GetString(bytes));
            }
            catch(Exception e){Fail(e);yield break;}
            // The panorama is decoded readable (the shared DecodeTexture releases CPU pixels) and only lives
            // until the environment has converted it; a missing or oversized image falls back to the gradient.
            Texture2D panorama=null;
            if(environmentData.sky.mode=="panorama")
            {
                string file=environmentData.sky.panorama;
                if(file.Contains("..")||file.Contains(":")||file.StartsWith("/")||file.StartsWith("\\")){Fail(new InvalidDataException("Forge panorama path must stay in the map folder"));yield break;}
                yield return Fetch(file);
                try
                {
                    var bytes=TakeResponse();panorama=new Texture2D(2,2,TextureFormat.RGBA32,false);
                    if(!ImageConversion.LoadImage(panorama,bytes,false)||panorama.width>4096||panorama.height>2048||panorama.width<16)
                    {Debug.LogWarning("R27 FORGE panorama "+file+" undecodable or larger than 4096x2048; using the gradient sky");Destroy(panorama);panorama=null;}
                }
                catch(Exception e){Debug.LogWarning("R27 FORGE panorama "+file+": "+e.Message);if(panorama!=null){Destroy(panorama);panorama=null;}}
                yield return null;
            }
            try
            {
                forgeEnvironment=new R27ForgeEnvironment(transform,environmentData,panorama);forgeEnvironment.BindCamera(viewCamera);
            }
            catch(Exception e){Fail(e);}
            finally{if(panorama!=null)Destroy(panorama);}
            if(!IsLoading)yield break;
            yield return Fetch("gameplay.json");
            try
            {
                var bytes=TakeResponse();
                if(!String.IsNullOrEmpty(forgeBlock.gameplaySha256)&&R27ForgeJson.Sha256(bytes)!=forgeBlock.gameplaySha256)throw new InvalidDataException("Forge gameplay.json does not match the sealed map.json");
                ForgeGameplay=R27ForgeJson.Gameplay(System.Text.Encoding.UTF8.GetString(bytes));
                localWarmupSpawn=Vec(ForgeGameplay.warmup.position);
                localGameSpawn=Vec(ForgeGameplay.Ffa[0].position);
                localRecordedSpawn=localGameSpawn;
            }
            catch(Exception e){Fail(e);}
        }

        // Built-in v2 maps build one chunk per frame, so load time is chunks / frame rate. Forge maps spend
        // 6 ms of every loading frame instead (BeginChunkSlice stamped chunkDeadline = start + 2 ms).
        bool ForgeChunkSliceFinished(int chunk)
        {
            return Time.realtimeSinceStartupAsDouble>=chunkDeadline+.004||chunk==manifest.chunks-1;
        }

        // The scene cubemap that every glossy surface reflects is baked once, here: environment.json
        // reflections.probe when given, otherwise 6 m above map.json's spawn (lower under a ceiling). Built-in maps
        // bake at the warm-up point, which for a forge map may be a separate lobby platform.
        bool TryForgeReflectionProbe(out Vector3 position)
        {
            position=Vector3.zero;if(forgeBlock==null)return false;
            var probe=forgeEnvironment==null?null:forgeEnvironment.Data.reflections.probe;
            if(probe!=null){position=transform.TransformPoint(new Vector3(probe[0],probe[1],probe[2]));return true;}
            RaycastHit hit;position=Spawn;
            if(Physics.Raycast(position+Vector3.up*.5f,Vector3.up,out hit,12f,1<<gameObject.layer,QueryTriggerInteraction.Ignore))position+=Vector3.up*Mathf.Clamp(.5f+hit.distance*.55f,1.5f,6f);
            else position+=Vector3.up*6f;
            return true;
        }

        // Same contract as the other VerifyGeometry calls: hash the whole stream, leave the cursor where it was.
        void VerifyForgeGeometry(Stream stream)
        {
            if(forgeBlock==null||String.IsNullOrEmpty(forgeBlock.geometrySha256))return;
            long at=stream.Position;stream.Position=0;string actual=R27ForgeJson.Sha256(stream);stream.Position=at;
            if(actual!=forgeBlock.geometrySha256)throw new InvalidDataException("Forge geometry.bytes does not match the sealed map.json");
        }

        // Runs inside Complete(), after the fall failsafe is measured and before the reflection bake starts.
        void CompleteForge()
        {
            if(forgeBlock==null)return;
            if(ForgeGameplay!=null&&ForgeGameplay.HasKillFloor)FallFailsafeY=transform.TransformPoint(new Vector3(0,ForgeGameplay.killFloorY,0)).y;
            BindForgeLaunchHeights();
            forgeRuntime=geometryRoot.AddComponent<R27ForgeRuntime>();forgeRuntime.Bind(this,manifest.chunkVisibilityRanges,manifest.chunks);
            // No invisible walls (author rule 2026-12-12): players-only collision ("an invisible fence nobody can
            // climb over" in FORMAT.md) gets the shared visible play-space edge wherever no art covers it.
            // A map made of rooms has its players-only boxes inside the walls: nothing to show, and it would only cost triangles.
            if(ForgeGameplay==null||!ForgeGameplay.Close)ForgeEdge=global::Ashfall.Integration.Playable.Speed.SpeedPlayEdge.FromLayer(geometryRoot.transform,PlayerOnlyLayer,geometryRoot.layer,MapId);
            if(ForgeEdge!=null)owned.Add(ForgeEdge.EdgeMesh);
            ForgeLoadSeconds=Time.realtimeSinceStartup-forgeLoadStarted;
            SetForgeVisible(presentationEnabled);
            Debug.Log("R27 FORGE loaded "+MapId+" chunks="+manifest.chunks+" materials="+materials.Length+" textures="+textures.Count+" ("+(ForgeTextureBytes>>20)+" MB) sealed="+ForgeSealed+" seconds="+ForgeLoadSeconds.ToString("0.00"));
        }
        void BindForgeLaunchHeights()
        {
            float minY = float.PositiveInfinity, maxY = float.NegativeInfinity;
            Matrix4x4 worldToMap = transform.worldToLocalMatrix;
            // The map can still be hidden here. Read the native shape bounds in map space.
            foreach (var collider in geometryRoot.GetComponentsInChildren<Collider>(true))
            {
                if (!collider.enabled || collider.isTrigger) continue;
                int layer = collider.gameObject.layer;
                if (layer == BallisticOnlyLayer) continue;

                Bounds shape;
                if (collider is MeshCollider mesh && mesh.sharedMesh != null) shape = mesh.sharedMesh.bounds;
                else if (collider is BoxCollider box) shape = new Bounds(box.center, box.size);
                else continue;

                Matrix4x4 pose = worldToMap * collider.transform.localToWorldMatrix;
                float centerY = pose.MultiplyPoint3x4(shape.center).y;
                Vector3 half = shape.extents;
                float halfY = Mathf.Abs(pose.m10) * half.x + Mathf.Abs(pose.m11) * half.y + Mathf.Abs(pose.m12) * half.z;
                minY = Mathf.Min(minY, centerY - halfY);
                maxY = Mathf.Max(maxY, centerY + halfY);
            }
            R27ForgeCatalog.Bind(MapId, ForgeGameplay, minY, maxY);
        }
        void SetForgeVisible(bool visible)
        {
            if(forgeEnvironment==null)return;
            if(visible)forgeEnvironment.BindCamera(viewCamera);
            forgeEnvironment.SetActive(visible);
        }
        void ReleaseForge()
        {
            if(forgeEnvironment!=null){SetForgeVisible(false);forgeEnvironment.Dispose();forgeEnvironment=null;}
            forgeRuntime=null;forgeBlock=null;ForgeGameplay=null;ForgeEdge=null;
        }
        // Capture tools render from cameras that are not the bound view camera.
        internal void ForgePresentFor(Vector3 eye)
        {
            if(forgeRuntime!=null)forgeRuntime.Present(eye,true);
        }
        internal int ForgeHiddenChunks{get{return forgeRuntime==null?0:forgeRuntime.Hidden;}}
        internal bool ForgeFreezePresentation{get{return forgeRuntime!=null&&forgeRuntime.Frozen;}set{if(forgeRuntime!=null)forgeRuntime.Frozen=value;}}
    }

    // Per-frame forge presentation: per-chunk visibility ranges and the pooled accent lights.
    sealed class R27ForgeRuntime:MonoBehaviour
    {
        R23PlayableMap map;readonly List<Renderer> ranged=new List<Renderer>();readonly List<float> limits=new List<float>();
        internal int Hidden{get;private set;}internal bool Frozen;
        internal void Bind(R23PlayableMap owner,float[] ranges,int chunks)
        {
            map=owner;ranged.Clear();limits.Clear();if(ranges==null)return;
            foreach(var renderer in GetComponentsInChildren<MeshRenderer>(true))
            {
                if(renderer.transform.parent!=transform||!renderer.name.StartsWith("R23 chunk ",StringComparison.Ordinal))continue;
                int chunk;if(!Int32.TryParse(renderer.name.Substring(10),out chunk)||chunk<0||chunk>=chunks||chunk>=ranges.Length)continue;
                float range=ranges[chunk];if(!(range>0)||Single.IsInfinity(range))continue;
                ranged.Add(renderer);limits.Add(range*range);
            }
        }
        internal void Present(Vector3 eye,bool forceLights)
        {
            int hidden=0;
            for(int i=0;i<ranged.Count;i++)
            {
                var renderer=ranged[i];if(renderer==null)continue;
                // Closest point of the chunk's bounds, so a chunk never pops while the player stands inside it.
                bool off=renderer.bounds.SqrDistance(eye)>limits[i];renderer.forceRenderingOff=off;if(off)hidden++;
            }
            Hidden=hidden;
            if(map!=null&&map.ForgeEnvironment!=null)map.ForgeEnvironment.Tick(eye,Time.deltaTime,forceLights);
        }
        void LateUpdate()
        {
            if(Frozen||map==null||!map.IsLoaded)return;var camera=map.ForgeViewCamera;if(camera==null)return;
            Present(camera.transform.position,false);
        }
    }
}
