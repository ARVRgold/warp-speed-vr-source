#if UNITY_6000_0_OR_NEWER
using System;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    internal enum R26ImpactKind { Concrete, Metal, Wood, Soil, Blood, Shield }

    // One mesh for all impact quads, with per-eye billboarding in the vertex shader.
    internal sealed class R26ImpactParticles : IDisposable
    {
        const int Capacity=108,DetailLimit=72,Layer=19;
        static readonly int Metallic=Shader.PropertyToID("_Metallic");
        static readonly Color Spark=new Color(1,.64f,.16f), Stone=new Color(.77f,.73f,.66f),
            Wood=new Color(.86f,.55f,.29f), Dust=new Color(.70f,.65f,.55f), Soil=new Color(.70f,.49f,.29f);
        static readonly Color Blood=new Color(.61f,.045f,.058f),WoundTint=new Color(.38f,.022f,.035f),Shield=new Color(.24f,.84f,1);
        const MeshUpdateFlags Upload=MeshUpdateFlags.DontRecalculateBounds|MeshUpdateFlags.DontValidateIndices;

        struct Particle
        {
            public Vector3 Position,Velocity;
            public float Age,Lifetime,Size,Gravity,Stretch,Opacity;
            public Color Tint;public Transform Owner,Attachment;
        }
        [StructLayout(LayoutKind.Sequential)]
        struct Vertex
        {
            public Vector3 Position;
            public Color32 Color;
            public Vector3 Shape,Velocity;
        }
        readonly Particle[] pool=new Particle[Capacity];
        readonly Vertex[] vertices=new Vertex[Capacity*4];
        readonly Transform node;
        readonly Mesh mesh;
        readonly MeshRenderer renderer;
        readonly Material material;
        int count;
        uint random=0x7d438d51,detailRandom=0xe6f4a3c9;

        public R26ImpactParticles(Transform parent)
        {
            var shader=Resources.Load<Shader>("R26ImpactParticles");
            if(shader==null)return;
            var go=new GameObject("R26 pooled bullet impacts");go.layer=Layer;node=go.transform;node.SetParent(parent,false);
            material=new Material(shader){enableInstancing=true};
            mesh=new Mesh{name="R26 impact quad batch"};mesh.MarkDynamic();
            mesh.SetVertexBufferParams(vertices.Length,
                new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),
                new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.UNorm8,4),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,3),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord1,VertexAttributeFormat.Float32,3));
            var indices=new ushort[Capacity*6];
            for(int i=0;i<Capacity;i++){
                int v=i*4,k=i*6;
                indices[k]=(ushort)v;indices[k+1]=(ushort)(v+1);indices[k+2]=(ushort)(v+2);
                indices[k+3]=(ushort)(v+2);indices[k+4]=(ushort)(v+1);indices[k+5]=(ushort)(v+3);
            }
            mesh.SetIndexBufferParams(indices.Length,IndexFormat.UInt16);mesh.SetIndexBufferData(indices,0,0,indices.Length,Upload);
            mesh.subMeshCount=1;
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            renderer=go.AddComponent<MeshRenderer>();renderer.sharedMaterial=material;renderer.enabled=false;
            renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;
            renderer.lightProbeUsage=LightProbeUsage.Off;renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
        }

        public bool Burst(Vector3 point,Vector3 normal,R26ImpactKind kind)
        {
            if(mesh==null||!node.gameObject.activeInHierarchy||!Finite(point)||!Finite(normal)||normal.sqrMagnitude<.01f)return false;
            normal.Normalize();
            var tangent=Vector3.Cross(normal,Mathf.Abs(normal.y)>.95f?Vector3.right:Vector3.up).normalized;
            var bitangent=Vector3.Cross(normal,tangent);
            point+=normal*.025f;
            switch(kind){
                case R26ImpactKind.Metal:
                    Emit(point,normal,tangent,bitangent,Spark,7,.026f,4.8f,.21f,8,.046f);
                    Emit(point,normal,tangent,bitangent,Stone,3,.024f,3.2f,.26f,12,.017f,detail:true);
                    break;
                case R26ImpactKind.Wood:
                    Emit(point,normal,tangent,bitangent,Wood,6,.036f,2.6f,.33f,13,.036f);
                    Emit(point,normal,tangent,bitangent,Wood*.70f,2,.14f,.51f,.29f,.45f,0,.43f);
                    Emit(point,normal,tangent,bitangent,Wood,2,.031f,2.9f,.29f,13,.040f,detail:true);
                    Emit(point,normal,tangent,bitangent,Spark,2,.018f,4f,.15f,8,.035f,detail:true);
                    break;
                case R26ImpactKind.Soil:
                    Emit(point,normal,tangent,bitangent,Soil,5,.23f,.87f,.42f,.45f,0,.67f);
                    Emit(point,normal,tangent,bitangent,Soil,2,.024f,1.9f,.26f,13,.018f,detail:true);
                    break;
                case R26ImpactKind.Blood:
                    Emit(point,normal,tangent,bitangent,Blood,5,.051f,1.4f,.23f,4,.024f,.94f,true);
                    Emit(point,normal,tangent,bitangent,Blood,2,.136f,.68f,.27f,.7f,0,.81f,true);
                    break;
                case R26ImpactKind.Shield:
                    Emit(point,normal,tangent,bitangent,Shield,5,.037f,3.6f,.21f,3,.047f,.98f,true);
                    Emit(point,normal,tangent,bitangent,Shield,2,.12f,.63f,.21f,.1f,0,.86f,true);
                    break;
                default:
                    Emit(point,normal,tangent,bitangent,Stone,4,.027f,2.5f,.29f,13,.016f);
                    Emit(point,normal,tangent,bitangent,Dust,3,.17f,.57f,.34f,.45f,0,.53f);
                    Emit(point,normal,tangent,bitangent,Stone,2,.027f,3.4f,.28f,13,.023f,detail:true);
                    Emit(point,normal,tangent,bitangent,Spark,3,.022f,4.7f,.18f,8,.049f,detail:true);
                    break;
            }
            return true;
        }

        public void Wound(Transform owner,Transform attachment,Vector3 point,Vector3 normal)
        {
            if(mesh==null||owner==null||attachment==null||!owner.gameObject.activeInHierarchy||count>=DetailLimit)return;
            int same=0,replace=-1;float oldest=-1;
            for(int i=0;i<count;i++)if(pool[i].Owner==owner){same++;if(pool[i].Age>oldest){oldest=pool[i].Age;replace=i;}}
            int slot=same>=3?replace:count++;
            pool[slot]=new Particle{Owner=owner,Attachment=attachment,Position=attachment.InverseTransformPoint(point+.007f*normal),
                Velocity=attachment.InverseTransformDirection(normal.normalized),Size=.042f,Lifetime=1.7f,Tint=WoundTint,Opacity=.98f};
        }
        public void ClearWounds(Transform owner)
        {
            for(int i=count-1;i>=0;i--)if(ReferenceEquals(pool[i].Owner,owner))Remove(i);
            if(count==0&&renderer!=null)renderer.enabled=false;
        }
        void Remove(int slot){pool[slot]=pool[--count];pool[count]=default;}
        void Emit(Vector3 point,Vector3 normal,Vector3 tangent,Vector3 bitangent,Color tint,
            int amount,float size,float speed,float lifetime,float gravity,float stretch,float opacity=1,bool detail=false)
        {
            // Leave room for the original bursts and keep their random sequence intact.
            int limit=detail?DetailLimit:Capacity;
            ref uint seed=ref (detail?ref detailRandom:ref random);
            for(int i=0;i<amount&&count<limit;i++){
                float angle=Random01(ref seed)*2*Mathf.PI;
                Vector3 lateral=tangent*Mathf.Cos(angle)+bitangent*Mathf.Sin(angle);
                pool[count++]=new Particle{
                    Position=point+lateral*(Random01(ref seed)*size*.3f),
                    Velocity=(normal*Mathf.Lerp(.25f,.86f,Random01(ref seed))+lateral*Mathf.Lerp(.20f,.91f,Random01(ref seed)))*speed,
                    Size=size*Mathf.Lerp(.55f,1.32f,Random01(ref seed)),Lifetime=lifetime*Mathf.Lerp(.63f,1,Random01(ref seed)),
                    Tint=tint*Mathf.Lerp(.65f,1,Random01(ref seed)),Gravity=gravity,Stretch=stretch,Opacity=opacity
                };
            }
        }

        public void Advance(float seconds)
        {
            if(mesh==null||count==0)return;
            var minimum=new Vector3(float.PositiveInfinity,float.PositiveInfinity,float.PositiveInfinity);
            var maximum=-minimum;
            var toLocal=node.worldToLocalMatrix;
            for(int i=0;i<count;){
                var particle=pool[i];
                particle.Age+=seconds;
                bool wound=!ReferenceEquals(particle.Attachment,null);
                if(particle.Age>=particle.Lifetime||wound&&(particle.Attachment==null||particle.Owner==null||!particle.Owner.gameObject.activeInHierarchy)){Remove(i);continue;}
                pool[i]=particle;
                float age=particle.Age/particle.Lifetime;
                var gravity=Vector3.down*(particle.Gravity*particle.Age);
                Vector3 position=particle.Position+(particle.Velocity+gravity*.5f)*particle.Age;
                Vector3 velocity=particle.Velocity+gravity;
                if(wound){position=particle.Attachment.TransformPoint(particle.Position);velocity=particle.Attachment.TransformDirection(particle.Velocity);}
                float size=particle.Size*(wound||particle.Stretch!=0?1:Mathf.Lerp(.52f,1.8f,age));
                float stretch=particle.Stretch*velocity.magnitude;
                Color tint=particle.Tint;
                tint.a=particle.Opacity*(wound?Mathf.Clamp01(4*(1-age)):(1-age)*(1-age));
                var vertex=new Vertex{Position=position,Velocity=velocity,Color=tint};
                int start=i*4;
                for(int corner=0;corner<4;corner++){
                    vertex.Shape=new Vector3((corner&1)==0?-size:size,corner<2?-size-stretch:size+stretch,
                        wound?2:particle.Stretch==0?1:0);
                    vertices[start+corner]=vertex;
                }
                Vector3 local=toLocal.MultiplyPoint3x4(position);
                minimum=Vector3.Min(minimum,local);maximum=Vector3.Max(maximum,local);
                i++;
            }
            renderer.enabled=count>0;
            if(count==0)return;
            var bounds=new Bounds((minimum+maximum)*.5f,maximum-minimum+Vector3.one*2);
            mesh.SetVertexBufferData(vertices,0,0,count*4,0,Upload);
            mesh.SetSubMesh(0,new SubMeshDescriptor(0,count*6,MeshTopology.Triangles){bounds=bounds,vertexCount=count*4},Upload);
            mesh.bounds=bounds;
        }

        static float Random01(ref uint seed)
        {
            seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
            return (seed&0x00ffffff)*(1f/0x01000000);
        }
        static bool Finite(Vector3 v){return float.IsFinite(v.x)&&float.IsFinite(v.y)&&float.IsFinite(v.z);}

        public void Clear(){Array.Clear(pool,0,count);count=0;if(renderer!=null)renderer.enabled=false;}
        public void Dispose(){Clear();if(mesh!=null)UnityEngine.Object.Destroy(mesh);if(material!=null)UnityEngine.Object.Destroy(material);}

        internal static bool IsMetal(Material material)
        {
            return material!=null&&material.HasProperty(Metallic)&&material.GetFloat(Metallic)>=.55f;
        }

        // Called while the map is built, so no native name strings are read on a hit.
        internal static R26ImpactKind Classify(string name,string texture,float metallic)
        {
            if(Has(name,"wood")||Has(name,"timber")||Has(name,"plank")||Has(texture,"wood")||Has(texture,"timber")||Has(texture,"plank"))
                return R26ImpactKind.Wood;
            if(Has(name,"dirt")||Has(name,"sand")||Has(name,"soil")||Has(name,"grass")||Has(name,"gravel")||
                Has(texture,"dirt")||Has(texture,"sand")||Has(texture,"soil")||Has(texture,"grass")||
                texture=="t3_c.jpg"||texture=="pe8ebb6fa_c.jpg")return R26ImpactKind.Soil;
            if(Has(name,"concrete")||Has(name,"stone")||Has(name,"road")||Has(name,"rock")||Has(name,"brick"))
                return R26ImpactKind.Concrete;
            if(metallic>=.55f||Has(name,"metal")||Has(name,"steel")||Has(name,"grate")||
                Has(name,"copper")||Has(name,"aluminium")||Has(name,"aluminum")||Has(texture,"metal")||
                Has(texture,"steel"))return R26ImpactKind.Metal;
            return R26ImpactKind.Concrete;
        }
        static bool Has(string name,string word){return name!=null&&name.IndexOf(word,StringComparison.OrdinalIgnoreCase)>=0;}
    }
}
#endif
