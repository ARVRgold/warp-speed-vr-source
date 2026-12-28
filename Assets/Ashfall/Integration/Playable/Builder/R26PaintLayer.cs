#if UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using System.IO.Compression;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Builder
{
    // Positions are part-local, so detachable magazines, posed limbs and resized creations keep their markings.
    internal struct R26PaintMark
    {
        public Vector3 From,To,Metric,Normal;
        public byte Color,Opacity,Hardness;
        internal static R26PaintMark Make(Transform surface,Vector3 a,Vector3 b,Vector3 normal,float radius,int color,float opacity,float hardness)
        {
            Vector3 scale=surface.lossyScale;
            return new R26PaintMark {From=surface.InverseTransformPoint(a),To=surface.InverseTransformPoint(b),
                Normal=surface.localToWorldMatrix.transpose.MultiplyVector(normal).normalized,
                Metric=new Vector3(Mathf.Abs(scale.x),Mathf.Abs(scale.y),Mathf.Abs(scale.z))/radius,
                Color=(byte)color,Opacity=(byte)Mathf.RoundToInt(opacity*255),Hardness=(byte)Mathf.RoundToInt(hardness*255)};
        }
    }

    internal static class R26PaintCodec
    {
        internal const int Limit=768,MaxEncoded=56000;
        static void Vector(BinaryWriter w,Vector3 v){w.Write(v.x);w.Write(v.y);w.Write(v.z);}
        static Vector3 Vector(BinaryReader r){
            var v=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
            if(!(v.sqrMagnitude<1e30f))throw new InvalidDataException();return v;
        }
        internal static string Encode(List<R26PaintMark> marks)
        {
            if(marks.Count==0)return "";
            using(var m=new MemoryStream()){
                using(var z=new DeflateStream(m,System.IO.Compression.CompressionLevel.Fastest,true))
                using(var w=new BinaryWriter(z)){w.Write((ushort)marks.Count);foreach(var s in marks){
                    Vector(w,s.From);Vector(w,s.To);Vector(w,s.Metric);Vector(w,s.Normal);w.Write(s.Color);w.Write(s.Opacity);w.Write(s.Hardness);}}
                return "P1."+Convert.ToBase64String(m.ToArray());
            }
        }
        internal static List<R26PaintMark> Decode(string data)
        {
            var marks=new List<R26PaintMark>();if(String.IsNullOrEmpty(data))return marks;
            if(data.Length>MaxEncoded||!data.StartsWith("P1.",StringComparison.Ordinal))return marks;
            try {
                using(var m=new MemoryStream(Convert.FromBase64String(data.Substring(3))))
                using(var z=new DeflateStream(m,CompressionMode.Decompress))
                using(var r=new BinaryReader(z)){
                    int count=r.ReadUInt16();if(count>Limit)return marks;
                    for(int i=0;i<count;i++){var s=new R26PaintMark{From=Vector(r),To=Vector(r),Metric=Vector(r),Normal=Vector(r),Color=r.ReadByte(),Opacity=r.ReadByte(),Hardness=r.ReadByte()};
                        if(s.Color!=255&&s.Color>=R26BuilderRules.PaletteCount||s.Metric.x<=0||s.Metric.y<=0||s.Metric.z<=0)throw new InvalidDataException();marks.Add(s);}
                    if(z.ReadByte()!=-1)throw new InvalidDataException();
                }
            } catch(Exception e) when(e is IOException || e is FormatException || e is InvalidDataException){marks.Clear();}
            return marks;
        }
    }

    internal sealed class R26PaintLayer : MonoBehaviour
    {
        sealed class AtlasRef { public R26PaintAtlas Atlas; public int Count; }
        sealed class Sheet { public RenderTexture Texture;public Material Ink;public int Count;public readonly List<R26PaintLayer> Users=new List<R26PaintLayer>(); }
        static readonly Dictionary<Mesh,AtlasRef> atlases=new Dictionary<Mesh,AtlasRef>();
        static readonly Dictionary<(Mesh,string),Sheet> sheets=new Dictionary<(Mesh,string),Sheet>();
        static Material stamp,eraser;
        Mesh source; Renderer original; AtlasRef atlas; Sheet sheet; bool shared;
        SkinnedMeshRenderer paintedSkin;
        float retryAfter;string data="";List<R26PaintMark> edit;MaterialPropertyBlock crop;
        internal string Data {get{return data;}}
        // P1 stores vector marks. P2 stores a baked atlas and a P1 tail for later edits.
        string baked="";
        const int PixelBytes=R26PaintAtlas.Size*R26PaintAtlas.Size*4;
        static void Split(string value,out string pixels,out string marks)
        {
            pixels="";marks=value;
            if(!value.StartsWith("P2.",StringComparison.Ordinal))return;
            marks="";
            if(value.Length>PixelBytes*2+R26PaintCodec.MaxEncoded)return;
            int split=value.IndexOf(':',3);
            if(split<3)return;
            pixels=value.Substring(3,split-3);marks=value.Substring(split+1);
        }
        string CapturePixels()
        {
            var texture=new Texture2D(R26PaintAtlas.Size,R26PaintAtlas.Size,TextureFormat.RGBA32,false,true);
            var previous=RenderTexture.active;
            try {
                RenderTexture.active=sheet.Texture;
                texture.ReadPixels(new Rect(0,0,texture.width,texture.height),0,0,false);
                var bytes=texture.GetRawTextureData();
                using(var stream=new MemoryStream()){
                    using(var zip=new DeflateStream(stream,System.IO.Compression.CompressionLevel.Fastest,true))
                        zip.Write(bytes,0,bytes.Length);
                    return Convert.ToBase64String(stream.ToArray());
                }
            } finally {RenderTexture.active=previous;Destroy(texture);}
        }
        bool RestorePixels(string pixels)
        {
            if(pixels.Length==0)return false;
            var bytes=new byte[PixelBytes];
            try {
                using(var sourceBytes=new MemoryStream(Convert.FromBase64String(pixels)))
                using(var zip=new DeflateStream(sourceBytes,CompressionMode.Decompress)){
                    for(int i=0;i<bytes.Length;){
                        int n=zip.Read(bytes,i,bytes.Length-i);if(n==0)return false;i+=n;
                    }
                    if(zip.ReadByte()!=-1)return false;
                }
            } catch(Exception e) when(e is IOException||e is FormatException||e is InvalidDataException){return false;}
            var texture=new Texture2D(R26PaintAtlas.Size,R26PaintAtlas.Size,TextureFormat.RGBA32,false,true);
            try {
                texture.LoadRawTextureData(bytes);texture.Apply(false);
                Graphics.Blit(texture,sheet.Texture);
            } finally {Destroy(texture);}
            return true;
        }
        List<R26PaintMark> RestoreSheet()
        {
            Split(data,out string pixels,out string tail);
            var marks=edit??R26PaintCodec.Decode(tail);
            if(edit==null)baked=pixels;
            Submit(marks,!RestorePixels(baked));
            return marks;
        }
        internal static R26PaintLayer Bind(GameObject target,Mesh mesh,Renderer original,string value)
        {
            var layer=target.GetComponent<R26PaintLayer>();
            if(layer==null){if(String.IsNullOrEmpty(value))return null;layer=target.AddComponent<R26PaintLayer>();}
            layer.Configure(mesh,original,value);return layer;
        }
        internal void Configure(Mesh mesh,Renderer renderer,string value)
        {
            original=renderer;value=value??"";
            if(source==mesh&&data==value)return;
            Release();source=mesh;data=value;edit=null;
        }
        internal void Crop(Vector4 rect){crop=new MaterialPropertyBlock();crop.SetVector("_PaintRect",rect);}
        bool Prepare(bool mutable)
        {
            if(source==null||!source.isReadable)return false;
            if(mutable&&shared&&sheet.Count==1&&sheet.Texture.IsCreated()){
                // Continue on the resident texture when this part is its only owner.
                sheets.Remove((source,data));sheet.Users.Remove(this);shared=false;
                Split(data,out baked,out string tail);
                edit=R26PaintCodec.Decode(tail);
                return true;
            }
            if(sheet!=null&&(!mutable||!shared)){
                if(!sheet.Texture.IsCreated()){sheet.Texture.Create();RestoreSheet();}
                return true;
            }
            Release();
            if(!mutable&&String.IsNullOrEmpty(data))return false;
            if(!mutable&&sheets.Count>=48&&!sheets.ContainsKey((source,data))){
                if(Time.unscaledTime<retryAfter)return false;
                retryAfter=Time.unscaledTime+1;if(!MakeRoom(false))return false;
            }
            if(!atlases.TryGetValue(source,out atlas)){atlas=new AtlasRef{Atlas=new R26PaintAtlas(source)};atlases.Add(source,atlas);}
            atlas.Count++;
            if(!mutable&&sheets.TryGetValue((source,data),out sheet)){sheet.Count++;sheet.Users.Add(this);shared=true;return true;}
            var rt=new RenderTexture(R26PaintAtlas.Size,R26PaintAtlas.Size,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear)
                {name="R26 surface paint",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear,hideFlags=HideFlags.DontSave};
            rt.Create();
            sheet=new Sheet{Texture=rt,Ink=new Material(Resources.Load<Shader>("R26PaintOverlay")){mainTexture=rt,hideFlags=HideFlags.DontSave},Count=1};
            var decoded=RestoreSheet();
            if(mutable)edit=decoded;else{shared=true;sheet.Users.Add(this);sheets.Add((source,data),sheet);}return true;
        }
        internal bool Add(R26PaintMark mark)
        {
            if(!Prepare(true))return false;
            if(edit.Count>=R26PaintCodec.Limit){
                baked=CapturePixels();
                edit.Clear();
            }
            edit.Add(mark);using(var cmd=new CommandBuffer()){cmd.SetRenderTarget(sheet.Texture);Draw(cmd,mark);Graphics.ExecuteCommandBuffer(cmd);}return true;
        }
        internal string Finish()
        {
            if(edit==null)return data;
            string tail=R26PaintCodec.Encode(edit);
            string next=baked.Length==0?tail:"P2."+baked+":"+tail;
            edit=null;baked="";
            if(sheets.ContainsKey((source,next))){Release();data=next;}
            else{MakeRoom(true);data=next;shared=true;sheet.Users.Add(this);sheets.Add((source,data),sheet);}
            return data;
        }
        // Keep recent edits visible and favour nearby surfaces when the residency budget is full.
        bool MakeRoom(bool force)
        {
            if(sheets.Count<48)return true;
            var camera=R26PhysicsScratch.MainCamera;Vector3 eye=camera==null?transform.position:camera.transform.position;
            float farthest=force?-1:(eye-transform.position).sqrMagnitude+1;Sheet victim=null;
            foreach(var candidate in sheets.Values){
                float nearest=float.PositiveInfinity;
                foreach(var user in candidate.Users)nearest=Mathf.Min(nearest,(eye-user.transform.position).sqrMagnitude);
                if(nearest>farthest){farthest=nearest;victim=candidate;}
            }
            if(victim==null)return false;
            while(victim.Users.Count>0){
                var user=victim.Users[victim.Users.Count-1];user.retryAfter=Time.unscaledTime+1;user.Release();
            }
            return true;
        }
        void Submit(List<R26PaintMark> list,bool clear)
        {
            using(var cmd=new CommandBuffer()){cmd.SetRenderTarget(sheet.Texture);if(clear)cmd.ClearRenderTarget(false,true,Color.clear);
                foreach(var s in list)Draw(cmd,s);Graphics.ExecuteCommandBuffer(cmd);}
        }
        static readonly MaterialPropertyBlock brush=new MaterialPropertyBlock();
        void Draw(CommandBuffer cmd,R26PaintMark s)
        {
            if(stamp==null){stamp=new Material(Resources.Load<Shader>("R26PaintStamp"));eraser=new Material(stamp);eraser.SetFloat("_Src",0);}
            var c=s.Color==255?Color.black:R26BuilderRules.PaletteColor(s.Color);if(QualitySettings.activeColorSpace==ColorSpace.Linear)c=c.linear;c.a=s.Opacity/255f;
            brush.SetVector("_Ink",c);brush.SetVector("_From",s.From);brush.SetVector("_To",s.To);brush.SetVector("_Metric",s.Metric);
            brush.SetVector("_Facing",new Vector4(s.Normal.x,s.Normal.y,s.Normal.z,Mathf.Min(.98f,s.Hardness/255f)));
            cmd.DrawMesh(atlas.Atlas.Mesh,Matrix4x4.identity,s.Color==255?eraser:stamp,0,0,brush);
        }
        void LateUpdate()
        {
            if(paintedSkin!=null)paintedSkin.enabled=false;
            if(source==null || original!=null && (!original.enabled||original.forceRenderingOff) || (edit==null&&String.IsNullOrEmpty(data)))return;
            var camera=R26PhysicsScratch.MainCamera;
            if(edit==null&&camera!=null&&(transform.position-camera.transform.position).sqrMagnitude>3600f){Release();return;}
            if(!Prepare(false))return;
            if(original is SkinnedMeshRenderer skin)
            {
                if(paintedSkin==null)paintedSkin=CreatePaintedSkin(skin);
                paintedSkin.gameObject.layer=skin.gameObject.layer;
                paintedSkin.SetPropertyBlock(crop);
                paintedSkin.enabled=true;
            }
            else Graphics.DrawMesh(atlas.Atlas.Mesh,transform.localToWorldMatrix,sheet.Ink,gameObject.layer,null,0,crop,ShadowCastingMode.Off,false,null,false);
        }
        SkinnedMeshRenderer CreatePaintedSkin(SkinnedMeshRenderer skin)
        {
            // The paint atlas expands the source triangle indices in order.
            // Give each chart corner the weight of its matching worn vertex.
            var chart=Instantiate(atlas.Atlas.Mesh);
            var sourceWeights=skin.sharedMesh.boneWeights;
            var indices=source.triangles;
            var chartWeights=new BoneWeight[indices.Length];
            for(int i=0;i<indices.Length;i++)chartWeights[i]=sourceWeights[indices[i]];
            chart.boneWeights=chartWeights;
            chart.bindposes=skin.sharedMesh.bindposes;
            var node=new GameObject("Skinned surface paint");
            node.transform.SetParent(skin.transform,false);
            var renderer=node.AddComponent<SkinnedMeshRenderer>();
            renderer.sharedMesh=chart;
            renderer.sharedMaterial=sheet.Ink;
            renderer.rootBone=skin.rootBone;
            renderer.bones=skin.bones;
            renderer.quality=skin.quality;
            renderer.localBounds=skin.localBounds;
            renderer.shadowCastingMode=ShadowCastingMode.Off;
            renderer.receiveShadows=false;
            renderer.lightProbeUsage=LightProbeUsage.Off;
            return renderer;
        }
        void Release()
        {
            if(paintedSkin!=null)
            {
                paintedSkin.enabled=false;
                Destroy(paintedSkin.sharedMesh);
                Destroy(paintedSkin.gameObject);
                paintedSkin=null;
            }
            if(shared&&sheet!=null)sheet.Users.Remove(this);
            if(sheet!=null&&--sheet.Count==0){if(shared)sheets.Remove((source,data));Destroy(sheet.Ink);sheet.Texture.Release();Destroy(sheet.Texture);}
            if(atlas!=null&&--atlas.Count==0){atlases.Remove(source);Destroy(atlas.Atlas.Mesh);}
            sheet=null;atlas=null;shared=false;
        }
        void OnDisable(){if(edit!=null)Finish();Release();}
        void OnDestroy(){Release();}
    }
}
#endif
