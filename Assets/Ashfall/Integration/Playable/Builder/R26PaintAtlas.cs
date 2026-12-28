#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Builder
{
    // Separate projected charts at orientation changes and disconnected surfaces. Build only for painted parts.
    internal sealed class R26PaintAtlas
    {
        internal const int Size = 384;
        internal readonly Mesh Mesh;
        readonly struct Edge : IEquatable<Edge>
        {
            readonly Vector3 a,b; readonly int face;
            public Edge(Vector3 p, Vector3 q, int f) { bool swap=p.x>q.x || p.x==q.x && (p.y>q.y || p.y==q.y && p.z>q.z); a=swap?q:p; b=swap?p:q; face=f; }
            public bool Equals(Edge o) { return a.Equals(o.a) && b.Equals(o.b) && face==o.face; }
            public override bool Equals(object o) { return o is Edge && Equals((Edge)o); }
            public override int GetHashCode() { return (a.GetHashCode()*397 ^ b.GetHashCode())*397 ^ face; }
        }
        sealed class Chart { public Vector2 Min=Vector2.positiveInfinity,Max=Vector2.negativeInfinity,Origin; public int Id; }
        static int Root(int[] parent,int i) { while(parent[i]!=i){parent[i]=parent[parent[i]];i=parent[i];}return i; }
        static Vector2 Project(int face,Vector3 p) { return face<2?new Vector2(p.z,p.y):face<4?new Vector2(p.x,p.z):new Vector2(p.x,p.y); }
        static bool Pack(List<Chart> charts,float scale)
        {
            int x=0,y=0,row=0;
            foreach(var c in charts) {
                var span=(c.Max-c.Min)*scale;
                int w=Mathf.CeilToInt(span.x)+4,h=Mathf.CeilToInt(span.y)+4;
                if(w>Size||h>Size)return false;
                if(x+w>Size){y+=row;row=0;x=0;}
                if(y+h>Size)return false;
                c.Origin=new Vector2(x+2,y+2);x+=w;row=Math.Max(h,row);
            }
            return true;
        }

        internal R26PaintAtlas(Mesh source)
        {
            var points=source.vertices;var indices=source.triangles;var smooth=source.normals;
            int n=indices.Length/3;var parents=new int[n];var faces=new int[n];var edges=new Dictionary<Edge,int>();
            for(int t=0;t<n;t++){
                parents[t]=t;int i=t*3;
                Vector3 a=points[indices[i]],b=points[indices[i+1]],c=points[indices[i+2]],v=Vector3.Cross(b-a,c-a);
                var ax=Mathf.Abs(v.x);var ay=Mathf.Abs(v.y);var az=Mathf.Abs(v.z);
                int f=ax>=ay&&ax>=az?(v.x<0?0:1):ay>=az?(v.y<0?2:3):(v.z<0?4:5);faces[t]=f;
                for(int j=0;j<3;j++){var e=new Edge(points[indices[i+j]],points[indices[i+(j+1)%3]],f);
                    if(edges.TryGetValue(e,out int other))parents[Root(parents,t)]=Root(parents,other);else edges.Add(e,t);}
            }
            var groups=new Dictionary<int,Chart>();var charts=new List<Chart>();var uv=new Vector2[indices.Length];
            for(int i=0;i<indices.Length;i++){
                int id=Root(parents,i/3);if(!groups.TryGetValue(id,out var c)){groups[id]=c=new Chart{Id=id};charts.Add(c);}
                uv[i]=Project(faces[i/3],points[indices[i]]);c.Min=Vector2.Min(c.Min,uv[i]);c.Max=Vector2.Max(c.Max,uv[i]);
            }
            charts.Sort((a,b)=>{int order=(b.Max.y-b.Min.y).CompareTo(a.Max.y-a.Min.y);return order==0?a.Id.CompareTo(b.Id):order;});
            float lo=0,hi=Size/Mathf.Max(.000001f,source.bounds.size.magnitude)*4;
            if(!Pack(charts,0))throw new InvalidOperationException("Too many surface islands for the paint layer");
            for(int i=0;i<20;i++){float mid=(lo+hi)*.5f;if(Pack(charts,mid))lo=mid;else hi=mid;}
            Pack(charts,lo);
            var verts=new Vector3[indices.Length];var normals=new Vector3[indices.Length];
            for(int i=0;i<indices.Length;i++){
                var c=groups[Root(parents,i/3)];uv[i]=(c.Origin+(uv[i]-c.Min)*lo)/Size;
                verts[i]=points[indices[i]];
                if(smooth.Length==points.Length)normals[i]=smooth[indices[i]];
                else{int j=(i/3)*3;normals[i]=Vector3.Cross(points[indices[j+1]]-points[indices[j]],points[indices[j+2]]-points[indices[j]]).normalized;}
            }
            for(int i=0;i<indices.Length;i++)indices[i]=i;
            Mesh=new Mesh{name="R26 paint charts",indexFormat=IndexFormat.UInt32,hideFlags=HideFlags.DontSave};
            Mesh.vertices=verts;Mesh.normals=normals;Mesh.uv=uv;Mesh.triangles=indices;Mesh.bounds=source.bounds;
        }
    }
}
#endif
