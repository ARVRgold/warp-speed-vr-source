using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.World
{
    public sealed partial class R23PlayableMap
    {
        Material[] shapeSources,shapeFrontCull,shapeBackCull;
        Material ShapeMaterial(int material,int collisionFlags,Vector3[] positions,Vector3[] normals,int[] indices)
        {
            var source=materials[material];
            // V1 false primitives have their own one-sided material. In v2 the
            // same source material can also be used by solid scenery.
            // 0.3.0: our own maps and tracks say which side is which, and mean it. The vote below is for imported maps only: painted
            // art keeps "straight up" as its normal and an ink shell is inside out on purpose, so the vote turned whole giants inside out.
            if(MapId!=null&&MapId.StartsWith("forge:",System.StringComparison.Ordinal))return source;
            if(manifest.version!=2||collisionFlags!=0||manifest.materials[material].transparency!=0||
                !source.HasProperty("_Cull"))return source;
            // Opaque source chunks can come from either winding convention.
            // Compare representative face winding against the exported normals.
            int orientation=0,triangles=indices.Length/3,stride=Mathf.Max(1,triangles/24);
            for(int i=0;i<triangles;i+=stride)
            {
                int a=indices[3*i],b=indices[3*i+1],c=indices[3*i+2];
                float dot=Vector3.Dot(Vector3.Cross(positions[b]-positions[a],positions[c]-positions[a]),normals[a]+normals[b]+normals[c]);
                if(Mathf.Abs(dot)>1e-8f)orientation+=dot>0?1:-1;
            }
            var cull=orientation<0?CullMode.Front:CullMode.Back;
            if(source.GetFloat("_Cull")==(float)cull)return source;
            if(shapeSources!=materials)
            {
                shapeSources=materials;
                shapeFrontCull=new Material[materials.Length];
                shapeBackCull=new Material[materials.Length];
            }
            var cache=cull==CullMode.Front?shapeFrontCull:shapeBackCull;
            var exterior=cache[material];
            if(exterior!=null)return exterior;
            exterior=new Material(source);exterior.name=source.name+" exterior";
            exterior.SetFloat("_Cull",(float)cull);
            owned.Add(exterior);
            return cache[material]=exterior;
        }

        void RepairHighGroundRender(int chunk,int material,ref Vector3[] positions,ref int[] indices)
        {
            if(MapId!="archive:legacy-map-053"||
                manifest.sourceSha256!="b857dca932b9e5585eb456b73e73134d4f051c8c4a29d89d35e0eaa41ad9ba0e")return;

            // Two nearly coincident orange boxes intersect at the floor. Keep
            // the upper shell and extend it down to the original lower face.
            if(chunk==125&&manifest.materials[material].name=="source-walkthrough"&&indices.Length==324*3)
            {
                const int lowerStart=60*3,upperStart=72*3,upperEnd=84*3;
                positions=(Vector3[])positions.Clone();
                for(int i=upperStart;i<upperEnd;i++)
                {
                    int v=indices[i];
                    if(positions[v].y==87.5f)positions[v].y=85.78047f;
                }
                var render=new int[indices.Length-(upperStart-lowerStart)];
                System.Array.Copy(indices,render,lowerStart);
                System.Array.Copy(indices,upperStart,render,lowerStart,indices.Length-upperStart);
                indices=render;
                return;
            }

            // Downward faces of scenery sit directly against the top of the
            // floor slab. Suppress the buried render faces while keeping their colliders.
            if(manifest.materials[material].name=="source-walkthrough"||manifest.materials[material].name=="t142")return;
            List<int> exposed=null;
            for(int i=0;i<indices.Length;i+=3)
            {
                var a=positions[indices[i]];var b=positions[indices[i+1]];var c=positions[indices[i+2]];
                if(InsideHighGroundFloor(a)&&InsideHighGroundFloor(b)&&InsideHighGroundFloor(c)&&Vector3.Cross(b-a,c-a).y>0)
                {
                    if(exposed==null){exposed=new List<int>(indices.Length);for(int j=0;j<i;j++)exposed.Add(indices[j]);}
                    continue;
                }
                if(exposed!=null){exposed.Add(indices[i]);exposed.Add(indices[i+1]);exposed.Add(indices[i+2]);}
            }
            if(exposed!=null)indices=exposed.ToArray();
        }

        static bool InsideHighGroundFloor(Vector3 p)
        {return Mathf.Abs(p.y-87.5f)<.0001f&&p.x>=-184f&&p.x<=178f&&p.z>=-203.5f&&p.z<=169f;}
    }
}
