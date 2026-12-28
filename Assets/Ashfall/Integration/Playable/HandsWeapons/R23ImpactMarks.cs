#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Core;
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Persistent source fracture patches, separate from the existing110ms spark.
    // Lifetime is world-owned, not carried-weapon presentation/holster state.
    public sealed class R23ImpactMarks:IDisposable,IR23ImpactProjection
    {
        readonly R23ImpactMarksState state=new R23ImpactMarksState();
        readonly Transform root;readonly Func<Collider,bool> actorOrIgnored;
        // All marks are one mesh and one draw (0.5.2). Each had its own object, so 512 of them took 400 more draws than the whole level. The slots are drawn
        // in their order, as before; the fade rides along as the third texture coordinate. The graphics card hears only of slots that changed.
        const int Points=9,Corners=24;
        struct Corner{public Vector3 At,Uv;}
        readonly Corner[] corners=new Corner[R23ImpactMarksKernel.Capacity*Points];readonly bool[] made=new bool[R23ImpactMarksKernel.Capacity];
        readonly Mesh mesh;readonly MeshRenderer renderer;int dirtyFrom=int.MaxValue,dirtyTo=-1,used,shown;
        const MeshUpdateFlags Quiet=MeshUpdateFlags.DontRecalculateBounds|MeshUpdateFlags.DontValidateIndices;
        readonly R26ImpactParticles particles;
        readonly Material material;readonly Texture2D texture;
        bool disposed;readonly float[] lastAlpha=new float[R23ImpactMarksKernel.Capacity];
        Collider activeTarget;
        public int Count {get{return state.Count;}}public long Accepted {get{return state.Accepted;}}public long Rejected {get{return state.Rejected;}}
        public long Sequence {get{return state.Sequence;}}public int LastSlot {get{return state.Accepted==0?-1:(state.Cursor+R23ImpactMarksKernel.Capacity-1)%R23ImpactMarksKernel.Capacity;}}public int LastProjectionRays {get;private set;}
        public bool Paused {get{return state.Paused;}}
        public R23ImpactMarks(Transform content,Func<Collider,bool> actorOrIgnoredSurface)
        {
            if(content==null)throw new ArgumentNullException("content");actorOrIgnored=actorOrIgnoredSurface;
            root=new GameObject("R23 source impact marks512 /90s").transform;root.SetParent(content,false);particles=new R26ImpactParticles(root);
            var shader=Resources.Load<Shader>("R23ImpactMarks");if(shader==null)throw new InvalidOperationException("R23 impact shader missing");
            texture=new Texture2D(64,64,TextureFormat.RGBA32,true,false);texture.name="Original source radial fracture64";texture.wrapMode=TextureWrapMode.Clamp;texture.filterMode=FilterMode.Trilinear;
            var pixels=new Color[64*64];for(int y=0;y<64;y++)for(int x=0;x<64;x++){float r,g,b,a;R23ImpactMarksKernel.TexturePixel(x,y,out r,out g,out b,out a);pixels[(63-y)*64+x]=new Color(r,g,b,a);}texture.SetPixels(pixels);texture.Apply(true,true);
            material=new Material(shader);material.name="R23 source unlit alpha fracture";material.SetTexture("_MainTex",texture);
            var go=new GameObject("Source impact marks");go.layer=19;go.transform.SetParent(root,false);
            mesh=new Mesh{name="Source conformed impact patches, 8 triangles each"};mesh.MarkDynamic();
            mesh.SetVertexBufferParams(corners.Length,new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,3));
            var indices=new ushort[R23ImpactMarksKernel.Capacity*Corners];for(int i=0;i<indices.Length;i++)indices[i]=(ushort)(i/Corners*Points+R23ImpactMarksKernel.Indices[i%Corners]);
            mesh.SetIndexBufferParams(indices.Length,IndexFormat.UInt16);mesh.SetIndexBufferData(indices,0,0,indices.Length,Quiet);mesh.SetVertexBufferData(corners,0,0,corners.Length,0,Quiet);
            mesh.subMeshCount=1;mesh.bounds=new Bounds(Vector3.zero,Vector3.one*20000);Cut(0);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;renderer=go.AddComponent<MeshRenderer>();renderer.sharedMaterial=material;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;renderer.lightProbeUsage=LightProbeUsage.Off;renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
            renderer.sortingOrder=1;renderer.enabled=false; // after smoke and glass, before numbers and menus
            RenderPipelineManager.beginContextRendering+=Upload;
        }
        // Just before a picture is made, also one that a capture asks for by hand.
        void Upload(ScriptableRenderContext context,System.Collections.Generic.List<Camera> cameras)
        {
            if(disposed||mesh==null||renderer==null||dirtyTo<dirtyFrom)return;
            mesh.SetVertexBufferData(corners,dirtyFrom*Points,dirtyFrom*Points,(dirtyTo-dirtyFrom+1)*Points,0,Quiet);dirtyFrom=int.MaxValue;dirtyTo=-1;
            if(shown!=used)Cut(used);
        }
        void Cut(int slots){shown=slots;mesh.SetSubMesh(0,new SubMeshDescriptor(0,slots*Corners){firstVertex=0,vertexCount=slots*Points,bounds=mesh.bounds},Quiet);}
        void Touch(int slot){if(slot<dirtyFrom)dirtyFrom=slot;if(slot>dirtyTo)dirtyTo=slot;}
        // A slot that is gone keeps its place in the mesh as nothing at all: nine corners in one point.
        void Fade(int slot,float alpha){lastAlpha[slot]=alpha;for(int i=slot*Points;i<(slot+1)*Points;i++){if(alpha<=0)corners[i]=default(Corner);else corners[i].Uv.z=alpha;}if(alpha<=0)made[slot]=false;Touch(slot);}
        // A mark sends nine rays or more at the same few colliders; within one mark each is described once.
        struct Known{public Collider Collider;public R23ImpactSurface Surface;public bool Ignored;}
        readonly Known[] known=new Known[8];int knownCount;
        R23ImpactSurface Describe(Collider collider,out bool ignored)
        {
            for(int i=0;i<knownCount;i++)if(ReferenceEquals(known[i].Collider,collider)){ignored=known[i].Ignored;return known[i].Surface;}
            var surface=Describe(collider);ignored=actorOrIgnored!=null&&actorOrIgnored(collider);
            if(knownCount<known.Length)known[knownCount++]=new Known{Collider=collider,Surface=surface,Ignored=ignored};return surface;
        }
        R23ImpactSurface Describe(Collider collider)
        {
            var result=new R23ImpactSurface{Source=collider};if(collider==null)return result;
            result.Static=collider.attachedRigidbody==null&&!(collider is CharacterController);result.AllowedLayer=collider.gameObject.layer==0||collider.gameObject.layer==8||collider.gameObject.layer==19;
            result.Excluded=!collider.enabled||collider.isTrigger||!collider.gameObject.activeInHierarchy||R23ImpactMarkSurface.Air.Count>0&&R23ImpactMarkSurface.Air.Contains(collider);
            result.DamageReceiver=actorOrIgnored!=null&&actorOrIgnored(collider);
            var metadata=collider.GetComponentInParent<R23ImpactMarkSurface>();
            if(metadata!=null){result.Rendered=metadata.RenderedBallisticSurface||result.Static;result.Painted=metadata.PaintedBallisticSurface;result.Excluded|=metadata.BallisticProxyIgnore||metadata.StairSupport;result.DamageReceiver|=metadata.DamageReceiver;result.HitReceiver=metadata.HitReceiver;}
            else if(result.Static){result.Rendered=true;}
            return result;
        }
        R23ImpactSample IR23ImpactProjection.Cast(Float3 from,Float3 to)
        {
            Vector3 start=V(from),end=V(to),delta=end-start,mid=(start+end)*.5f;
            float len=delta.magnitude;if(len<.000001f)return new R23ImpactSample();
            Vector3 dir=delta/len;
            bool previousBackfaces=Physics.queriesHitBackfaces;
            RaycastHit[] hits;int hitCount;
            try
            {
                Physics.queriesHitBackfaces=true;
                hitCount=R26PhysicsScratch.Raycast(start,dir,len,(1<<0)|(1<<8)|(1<<19),out hits);
            }
            finally{Physics.queriesHitBackfaces=previousBackfaces;}
            float bestTarget=float.PositiveInfinity,bestAny=float.PositiveInfinity;
            R23ImpactSample targetSample=new R23ImpactSample(),anySample=new R23ImpactSample();
            for(int i=0;i<hitCount;i++){var hit=hits[i];
                bool ignored;var hitCollider=hit.collider;var surface=Describe(hitCollider,out ignored);if(surface.Excluded||ignored)continue;
                Vector3 hitNormal=hit.normal;if(Vector3.Dot(hitNormal,dir)>0)hitNormal=-hitNormal;
                float midDist=Mathf.Abs(hit.distance-len*.5f);
                if(activeTarget!=null&&hitCollider==activeTarget&&midDist<bestTarget)
                {
                    bestTarget=midDist;
                    targetSample=new R23ImpactSample{Found=true,Point=F(hit.point),Normal=F(hitNormal),Surface=surface};
                }
                if(midDist<bestAny)
                {
                    bestAny=midDist;
                    anySample=new R23ImpactSample{Found=true,Point=F(hit.point),Normal=F(hitNormal),Surface=surface};
                }
            }
            return targetSample.Found&&bestTarget<=.25f?targetSample:anySample;
        }
        internal bool PlaySurfaceImpact(Vector3 point,Vector3 normal,Collider collider,bool mapContact,bool metalCover=false)
        {
            if(disposed||state.Paused)return false;
            if(metalCover)return particles.Burst(point,normal,R26ImpactKind.Metal);
            if(collider==null)return mapContact&&particles.Burst(point,normal,R26ImpactKind.Concrete);
            if(collider.isTrigger||actorOrIgnored!=null&&actorOrIgnored(collider))return false;
            var map=collider.GetComponentInParent<World.R23PlayableMap>();R26ImpactKind kind;
            if(map==null||!map.TryReadImpactMaterial(collider,out kind)){
                var renderer=collider.GetComponentInParent<Renderer>();
                kind=renderer!=null&&R26ImpactParticles.IsMetal(renderer.sharedMaterial)?R26ImpactKind.Metal:R26ImpactKind.Concrete;
            }
            return particles.Burst(point,normal,kind);
        }
        internal void PlayActorImpact(Vector3 point,Vector3 normal,bool health,Transform owner,Transform attachment,Vector3 woundPoint,Vector3 woundNormal)
        {
            if(disposed||state.Paused)return;
            particles.Burst(point,normal,health?R26ImpactKind.Blood:R26ImpactKind.Shield);
            if(health)particles.Wound(owner,attachment,woundPoint,woundNormal);
        }
        internal void ClearActorWounds(Transform owner){if(!disposed)particles.ClearWounds(owner);}
        public bool AddHit(Vector3 point,Vector3 normal,Collider collider,bool pellet=false)
        {
            if(disposed||root==null)return false;R23ImpactPatch patch;LastProjectionRays=0;
            activeTarget=collider;knownCount=0;
            bool built;
            try{built=R23ImpactMarksKernel.TryBuild(F(point),F(normal),Describe(collider),pellet,state.Sequence,this,out patch);}
            finally{activeTarget=null;Array.Clear(known,0,known.Length);knownCount=0;}
            if(!built){state.Reject();return false;}
            int index=state.Commit(collider);LastProjectionRays=patch.Rays;
            var frame=renderer.transform;for(int i=0;i<Points;i++)corners[index*Points+i]=new Corner{At=frame.InverseTransformPoint(V(patch.Points[i])),Uv=new Vector3(patch.U[i],patch.V[i],1)};
            made[index]=true;lastAlpha[index]=1;if(index>=used)used=index+1;Touch(index);renderer.enabled=true;return true;
        }
        // Hundreds of marks share a handful of walls: each wall is asked once a frame.
        sealed class SameObject:System.Collections.Generic.IEqualityComparer<object>{bool System.Collections.Generic.IEqualityComparer<object>.Equals(object a,object b){return ReferenceEquals(a,b);}int System.Collections.Generic.IEqualityComparer<object>.GetHashCode(object o){return System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(o);}}
        readonly System.Collections.Generic.Dictionary<object,bool> standing=new System.Collections.Generic.Dictionary<object,bool>(new SameObject());Func<object,bool> alive;object lastAsked;bool lastAnswer;
        bool Alive(object source)
        {
            if(ReferenceEquals(source,lastAsked)&&source!=null)return lastAnswer;bool answer;
            if(!standing.TryGetValue(source,out answer)){var collider=source as Collider;standing[source]=answer=collider!=null&&collider.enabled&&collider.gameObject.activeInHierarchy;}
            lastAsked=source;return lastAnswer=answer;
        }
        public void Advance(float seconds)
        {
            if(disposed||root==null)return;if(!state.Paused)particles.Advance(seconds);if(used==0)return;
            standing.Clear();lastAsked=null;state.Advance(seconds,alive??(alive=Alive));bool any=false;
            for(int i=0;i<used;i++)
            {
                float alpha=R23ImpactMarksKernel.Alpha(state.Age(i));if(alpha>0)any=true;
                if(lastAlpha[i]==alpha||alpha>0&&Mathf.Abs(lastAlpha[i]-alpha)<.002f)continue;Fade(i,alpha); // finer than one step of the screen
            }
            if(!any){used=0;if(renderer!=null)renderer.enabled=false;}
        }
        public void SetPaused(bool value){state.Paused=value;}
        public void SetVisible(bool visible){if(!disposed&&root!=null){if(!visible)particles.Clear();root.gameObject.SetActive(visible);}}
        public void Clear(){if(disposed)return;particles.Clear();state.Clear();if(renderer!=null)renderer.enabled=false;for(int i=0;i<used;i++)Fade(i,0);used=0;}
        public float ReadAge(int slot){if(slot<0||slot>=made.Length)throw new ArgumentOutOfRangeException("slot");return state.Age(slot);}
        public bool TryReadWorldVertex(int slot,int vertex,out Vector3 point){point=Vector3.zero;if(slot<0||slot>=made.Length||vertex<0||vertex>=Points||state.Age(slot)<0||!made[slot]||renderer==null)return false;point=renderer.transform.TransformPoint(corners[slot*Points+vertex].At);return true;}
        public void Dispose(){if(disposed)return;Clear();disposed=true;RenderPipelineManager.beginContextRendering-=Upload;particles.Dispose();if(mesh!=null)UnityEngine.Object.Destroy(mesh);if(root!=null)UnityEngine.Object.Destroy(root.gameObject);if(material!=null)UnityEngine.Object.Destroy(material);if(texture!=null)UnityEngine.Object.Destroy(texture);}
        static Vector3 V(Float3 p){return new Vector3(p.X,p.Y,p.Z);}static Float3 F(Vector3 p){return new Float3(p.x,p.y,p.z);}
    }
}
#endif
