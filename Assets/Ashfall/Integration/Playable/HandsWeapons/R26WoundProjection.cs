#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Hit volumes are intentionally wider than some outfits. Fit the mark to the rendered
    // part, using shared scratch storage and a bounded triangle budget on confirmed hits.
    internal static class R26WoundProjection
    {
        const int VertexLimit=32768,TriangleLimit=40000,SkinnedVertexLimit=4096;
        static int remainingTriangles,budgetFrame=-1;
        static Mesh skinnedScratch;
        static readonly List<Vector3> vertices=new List<Vector3>(VertexLimit);
        static readonly List<int> indices=new List<int>(TriangleLimit*3);

        internal static Transform Find(Transform part,Transform cover,Vector3 at,Vector3 outward,out Vector3 point,out Vector3 normal)
        {
            point=at;normal=outward;
            if(part==null)return null;
            Vector3 center=part.position;
            if(part.TryGetComponent<MeshFilter>(out var filter)&&filter.sharedMesh!=null)center=part.TransformPoint(filter.sharedMesh.bounds.center);
            if(budgetFrame!=Time.frameCount){budgetFrame=Time.frameCount;remainingTriangles=TriangleLimit;}
            for(int attempt=0;attempt<2&&remainingTriangles>0;attempt++){
                Vector3 aim=Vector3.Lerp(at,center,attempt*.5f);
                var ray=new Ray(aim+outward*.55f,-outward);
                Transform found=null;float distance=1.1f;int nodes=128;
                Read(part,ray,ref nodes,ref remainingTriangles,ref found,ref distance,ref normal);
                if(cover!=part)Read(cover,ray,ref nodes,ref remainingTriangles,ref found,ref distance,ref normal);
                if(found!=null){point=ray.GetPoint(distance);return found;}
            }
            return null;
        }
        static Mesh Surface(Transform node,Renderer renderer)
        {
            if(node.TryGetComponent<MeshFilter>(out var filter))return filter.sharedMesh;
            if(!(renderer is SkinnedMeshRenderer skinned)||skinned.sharedMesh==null||skinned.sharedMesh.vertexCount>SkinnedVertexLimit)return null;
            if(skinnedScratch==null){skinnedScratch=new Mesh{name="R26 wound projection skin scratch"};skinnedScratch.MarkDynamic();}
            skinned.BakeMesh(skinnedScratch,false);return skinnedScratch;
        }
        static void Read(Transform node,Ray world,ref int nodes,ref int budget,ref Transform found,ref float nearest,ref Vector3 normal)
        {
            if(node==null||!node.gameObject.activeInHierarchy||nodes--<=0||budget<=0)return;
            if(node.TryGetComponent<Renderer>(out var renderer)&&renderer.enabled&&renderer.bounds.IntersectRay(world,out float entry)&&entry<=nearest){
                var mesh=Surface(node,renderer);
                if(mesh!=null&&mesh.isReadable&&mesh.vertexCount<=VertexLimit){
                    var toLocal=node.worldToLocalMatrix;
                    Vector3 start=toLocal.MultiplyPoint3x4(world.origin),direction=toLocal.MultiplyVector(world.direction);
                    mesh.GetVertices(vertices);
                    for(int sub=0;sub<mesh.subMeshCount&&budget>0;sub++){
                        int count=(int)mesh.GetIndexCount(sub);
                        if(mesh.GetTopology(sub)!=MeshTopology.Triangles||count>TriangleLimit*3)continue;
                        mesh.GetTriangles(indices,sub);
                        for(int i=0;i+2<indices.Count&&budget>0;i+=3,budget--){
                            Vector3 a=vertices[indices[i]],ab=vertices[indices[i+1]]-a,ac=vertices[indices[i+2]]-a;
                            Vector3 cross=Vector3.Cross(direction,ac);float denominator=Vector3.Dot(ab,cross);
                            if(Mathf.Abs(denominator)<.000001f)continue;
                            Vector3 offset=start-a;
                            float u=Vector3.Dot(offset,cross)/denominator;if(u<0||u>1)continue;
                            cross=Vector3.Cross(offset,ab);
                            float v=Vector3.Dot(direction,cross)/denominator;if(v<0||u+v>1)continue;
                            float d=Vector3.Dot(ac,cross)/denominator;if(d<0||d>=nearest)continue;
                            Vector3 n=toLocal.transpose.MultiplyVector(Vector3.Cross(ab,ac)).normalized;
                            float facing=Vector3.Dot(n,world.direction);if(Mathf.Abs(facing)<.2f)continue;
                            nearest=d;found=node;normal=facing<0?n:-n;
                        }
                    }
                }
            }
            for(int i=0;i<node.childCount&&nodes>0&&budget>0;i++)Read(node.GetChild(i),world,ref nodes,ref budget,ref found,ref nearest,ref normal);
        }
    }
}
#endif
