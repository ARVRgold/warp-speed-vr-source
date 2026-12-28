using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    public sealed partial class R23PlayableMap
    {
        // V1 GLB false volumes retain the reflected capture winding. Front
        // culling renders their exterior in Unity. Invisible boundaries share this material.
        void ConfigureWalkthrough(Material material)
        {
            if(manifest.version==1&&material.name=="source-walkthrough")
                material.SetFloat("_Cull",(float)UnityEngine.Rendering.CullMode.Front);
        }

        double chunkDeadline;
        int chunksInSlice;
        void BeginChunkSlice(){chunkDeadline=Time.realtimeSinceStartupAsDouble+.002;chunksInSlice=0;}
        bool ChunkSliceFinished(int chunk)
        {
            if(forgeBlock!=null)return ForgeChunkSliceFinished(chunk);
            return manifest.version!=1||manifest.chunks<256||++chunksInSlice>=8||
                Time.realtimeSinceStartupAsDouble>=chunkDeadline||chunk==manifest.chunks-1;
        }

        // v1 contains exactly twelve little-endian floats per vertex. Limit temporary
        // storage even for the largest chunk and retain the reader's exact cursor.
        readonly byte[] vertexBytes=new byte[48*512];
        readonly float[] vertexFloats=new float[12*512];

        void ReadArchiveVertices(BinaryReader reader,Vector3[] positions,Vector3[] normals,Vector2[] uv,Color[] colors)
        {
            for(int first=0;first<positions.Length;first+=512)
            {
                int count=Math.Min(512,positions.Length-first),length=count*48;
                for(int read=0;read<length;)
                {
                    int n=reader.Read(vertexBytes,read,length-read);
                    if(n==0)throw new EndOfStreamException("Truncated archive vertices");
                    read+=n;
                }
                Buffer.BlockCopy(vertexBytes,0,vertexFloats,0,length);
                for(int j=0;j<count;j++)
                {
                    int v=first+j,k=j*12;
                    positions[v]=new Vector3(vertexFloats[k],vertexFloats[k+1],vertexFloats[k+2]);
                    normals[v]=new Vector3(vertexFloats[k+3],vertexFloats[k+4],vertexFloats[k+5]);
                    uv[v]=new Vector2(vertexFloats[k+6],vertexFloats[k+7]);
                    colors[v]=new Color(vertexFloats[k+8],vertexFloats[k+9],vertexFloats[k+10],vertexFloats[k+11]);
                }
            }
        }

        // Only the five exceptionally wide, opaque static batches in the reviewed
        // Phoenix capture. Separate native renderer bounds let each eye/camera cull
        // distant streets while preserving the original triangles and collision.
        void SplitWidePhoenixChunk(MeshRenderer renderer,Mesh mesh,Vector3[] positions,Vector3[] normals,Vector2[] uv,Color[] colors,int[] indices)
        {
            if(indices.Length<48000||MapId!="archive:legacy-map-081"||manifest.sourceSha256!="915590b61ba40e7b7b5f0ae28b238b79aff3f36314ac788b6f41e501a250b3c5"||destructibles!=null||!renderer.sharedMaterial.HasProperty("_Cutoff")||renderer.sharedMaterial.GetFloat("_Cutoff")>0)return;
            var bounds=mesh.bounds;
            if(Mathf.Max(bounds.size.x,bounds.size.z)<400)return;
            var groups=new List<int>[4];
            for(int i=0;i<4;i++)groups[i]=new List<int>();
            for(int i=0;i<indices.Length;i+=3)
            {
                int a=indices[i],b=indices[i+1],c=indices[i+2];
                Vector3 center=(positions[a]+positions[b]+positions[c])/3;
                var group=groups[(center.x>=bounds.center.x?1:0)+(center.z>=bounds.center.z?2:0)];
                group.Add(a);group.Add(b);group.Add(c);
            }
            bool first=true;
            foreach(var group in groups)
            {
                if(group.Count==0)continue;
                if(first)
                {
                    first=false;mesh.SetTriangles(group,0,false);
                    var region=new Bounds(positions[group[0]],Vector3.zero);
                    foreach(int vertex in group)region.Encapsulate(positions[vertex]);
                    mesh.bounds=region;
                    continue;
                }
                var child=new GameObject("Phoenix scenery");child.layer=renderer.gameObject.layer;child.transform.SetParent(renderer.transform,false);
                var part=new Mesh();owned.Add(part);var remap=new Dictionary<int,int>();
                var p=new List<Vector3>();var n=new List<Vector3>();var u=new List<Vector2>();var c=new List<Color>();
                for(int j=0;j<group.Count;j++)
                {
                    int original=group[j],mapped;
                    if(!remap.TryGetValue(original,out mapped))
                    {
                        mapped=p.Count;remap.Add(original,mapped);
                        p.Add(positions[original]);n.Add(normals[original]);u.Add(uv[original]);c.Add(colors[original]);
                    }
                    group[j]=mapped;
                }
                part.indexFormat=mesh.indexFormat;
                part.SetVertices(p);part.SetNormals(n);part.SetUVs(0,u);part.SetColors(c);part.SetTriangles(group,0);part.UploadMeshData(true);
                child.AddComponent<MeshFilter>().sharedMesh=part;var view=child.AddComponent<MeshRenderer>();view.sharedMaterial=renderer.sharedMaterial;
                view.shadowCastingMode=renderer.shadowCastingMode;view.receiveShadows=renderer.receiveShadows;
            }
        }
    }
}
