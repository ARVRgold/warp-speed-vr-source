#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        // AVATAR-ARMS (r23b): the joint bands wear the outfit's own sleeves. Once per outfit each source
        // sleeve is unrolled about its fitted axis and its maps are re-rendered into a small atlas
        // (u = angle round the sleeve, v = along it; rows L upper, L forearm, R upper, R forearm).
        // The band material is the sleeve material with those maps, so colour, pattern, relief,
        // metal and glow carry on into the joint. Shared by local, remote, pedestal and corpse arms.
        internal const float UpperSleeveDiameter=.105f,ForeSleeveDiameter=.085f;
        sealed class ArmBands
        {
            const int Width=128,Height=512;const float Pad=3f/128;
            static readonly string[] labels={"LUpperArm","LForearm","RUpperArm","RForearm"};
            // Source map, target (0 base, 1 normal, 2 mask, 3 emission), normal re-orientation, channels written.
            static readonly string[] sourceMaps={"_BaseMap","_BumpMap","_MetallicGlossMap","_OcclusionMap","_EmissionMap"};
            static readonly int[] targetOf={0,1,2,2,3},channels={15,15,9,4,15};
            static readonly Color[] clearOf={new Color(.5f,.5f,.5f,1),new Color(.5f,.5f,1,1),new Color(0,1,0,1),Color.black};
            static Material packedMgePass;static Shader bakeShader;static bool bakeShaderMissing;static readonly Material[] passes=new Material[5];static int steppedFrame=-1;
            readonly Kit kit;readonly JointGeometry joints;readonly List<KitPart> parts=new List<KitPart>();readonly List<int> regions=new List<int>();
            readonly List<Material> sources=new List<Material>();readonly List<List<int>> submeshes=new List<List<int>>();
            readonly List<Vector3> position=new List<Vector3>(),normal=new List<Vector3>(),bitangent=new List<Vector3>();readonly List<Vector2> uv=new List<Vector2>();readonly List<Vector4> tangent=new List<Vector4>();
            readonly RenderTexture[] maps=new RenderTexture[4];
            Mesh unrolled;int next;
            // The sleeve material wearing the atlas; null when the bake shader is unavailable (bands keep one sleeve colour).
            public readonly Material Material;
            // Baked and current: until then the bands show the r23 single sleeve colour.
            public bool Ready{get{if(unrolled==null)return false;foreach(var rt in maps)if(rt!=null&&!rt.IsCreated())return false;return true;}}
            public static float VFrom(int region){return (region+Pad)/4;}
            public static float VTo(int region){return (region+1-Pad)/4;}
            public ArmBands(Kit kit,JointGeometry joints)
            {
                this.kit=kit;this.joints=joints;
                if(bakeShader==null&&!bakeShaderMissing)
                {
                    bakeShader=Resources.Load<Shader>("R26ArmBandBake");bakeShaderMissing=bakeShader==null||!bakeShader.isSupported;
                    if(bakeShaderMissing)Debug.LogWarning("[R26 arm bands] bake shader unavailable; joint bands keep one sleeve colour");
                }
                Material sleeve=null;foreach(var part in kit.Parts)if(part.Label=="LUpperArm"){sleeve=part.Material;break;}
                if(bakeShaderMissing||sleeve==null)return;
                for(int region=0;region<4;region++)foreach(var part in kit.Parts)if(part.Label==labels[region]){parts.Add(part);regions.Add(region);sources.Add(part.Material);}
                Material=new Material(sleeve);Material.name=sleeve.name+" / R26 joint band";kit.Own(Material);
                for(int map=0;map<4;map++)
                {
                    bool any=false;foreach(var source in sources)for(int p=0;p<sourceMaps.Length;p++)if(targetOf[p]==map&&source.HasProperty(sourceMaps[p])&&source.GetTexture(sourceMaps[p])!=null)any=true;
                    if(!any)continue;
                    bool color=map==0||map==3;
                    var rt=new RenderTexture(Width,Height,0,RenderTextureFormat.ARGB32,color?RenderTextureReadWrite.sRGB:RenderTextureReadWrite.Linear);
                    rt.name="R26 joint band "+(map==0?"base":map==1?"normal":map==2?"mask":"emission")+" / "+kit.Id;
                    rt.useMipMap=true;rt.autoGenerateMips=false;rt.wrapModeU=TextureWrapMode.Repeat;rt.wrapModeV=TextureWrapMode.Clamp;rt.filterMode=FilterMode.Trilinear;rt.anisoLevel=4;
                    maps[map]=rt;kit.Own(rt);
                }
                for(int p=0;p<sourceMaps.Length;p++)if(maps[targetOf[p]]!=null&&Material.HasProperty(sourceMaps[p])&&Material.GetTexture(sourceMaps[p])!=null)
                {Material.SetTexture(sourceMaps[p],maps[targetOf[p]]);Material.SetTextureScale(sourceMaps[p],Vector2.one);Material.SetTextureOffset(sourceMaps[p],Vector2.zero);}
            }
            // One slice of preparation per frame across all outfits (about 2-4 ms each on desktop Mono): one sleeve
            // unrolled per step, then the mesh and the GPU bake. A lost render texture is rebaked at once.
            public void Step()
            {
                if(Material==null)return;
                if(unrolled!=null){if(!Ready)Bake();return;}
                if(steppedFrame==Time.frameCount)return;steppedFrame=Time.frameCount;
                if(next<parts.Count)
                {
                    int region=regions[next];var span=region%2==0?joints.Upper[region/2]:joints.Forearm[region/2];var mesh=parts[next].Mesh;var indices=new List<int>();
                    R26ArmSleeveShape.Unroll(mesh.vertices,mesh.normals,mesh.tangents,mesh.uv,mesh.triangles,span.From,span.To,VFrom(region),VTo(region),position,uv,normal,tangent,bitangent,indices);
                    submeshes.Add(indices);next++;return;
                }
                unrolled=new Mesh();unrolled.name="R26 unrolled sleeves / "+kit.Id;unrolled.indexFormat=IndexFormat.UInt32;
                unrolled.SetVertices(position);unrolled.SetUVs(0,uv);unrolled.SetNormals(normal);unrolled.SetTangents(tangent);unrolled.SetUVs(1,bitangent);
                unrolled.subMeshCount=submeshes.Count;for(int k=0;k<submeshes.Count;k++)unrolled.SetTriangles(submeshes[k],k,false);
                unrolled.bounds=new Bounds(new Vector3(.5f,.5f,-1),new Vector3(4,2,2));kit.Own(unrolled);
                position.Clear();position.TrimExcess();uv.Clear();uv.TrimExcess();normal.Clear();normal.TrimExcess();tangent.Clear();tangent.TrimExcess();bitangent.Clear();bitangent.TrimExcess();submeshes.Clear();
                Bake();
            }
            void Bake()
            {
                for(int p=0;p<passes.Length;p++)if(passes[p]==null)
                {passes[p]=new Material(bakeShader);passes[p].name="R26 joint band bake "+sourceMaps[p];passes[p].hideFlags=HideFlags.DontSave;passes[p].SetFloat("_Mode",p==1?1:0);passes[p].SetFloat("_Mask",channels[p]);}
                foreach(var rt in maps)if(rt!=null&&!rt.IsCreated())rt.Create();
                var depth=RenderTexture.GetTemporary(Width,Height,24,RenderTextureFormat.Depth);
                var cmd=new CommandBuffer();cmd.name="R26 joint band bake";var block=new MaterialPropertyBlock();
                cmd.SetGlobalMatrix("_R26BandBakeMatrix",GL.GetGPUProjectionMatrix(Matrix4x4.Ortho(0,1,0,1,.1f,2f),true));
                bool depthCleared=false;var cleared=new bool[4];
                for(int p=0;p<sourceMaps.Length;p++)
                {
                    int map=targetOf[p];var rt=maps[map];if(rt==null)continue;
                    cmd.SetRenderTarget(new RenderTargetIdentifier(rt),new RenderTargetIdentifier(depth));
                    if(!cleared[map]||!depthCleared){cmd.ClearRenderTarget(!depthCleared,!cleared[map],clearOf[map]);cleared[map]=true;depthCleared=true;}
                    for(int k=0;k<sources.Count;k++)
                    {
                        var source=sources[k];if(!source.HasProperty(sourceMaps[p]))continue;var texture=source.GetTexture(sourceMaps[p]);if(texture==null)continue;
                        Vector2 scale=source.GetTextureScale(sourceMaps[p]),offset=source.GetTextureOffset(sourceMaps[p]);
                        block.Clear();block.SetTexture("_MainTex",texture);block.SetVector("_MainTex_ST",new Vector4(scale.x,scale.y,offset.x,offset.y));
                        var pass=passes[p];
                        if(p==2&&kit.Profile.materials[0].packedMge)
                        {
                            if(packedMgePass==null){packedMgePass=new Material(pass);packedMgePass.hideFlags=HideFlags.DontSave;packedMgePass.SetFloat("_Mask",15);}
                            pass=packedMgePass;
                        }
                        cmd.DrawMesh(unrolled,Matrix4x4.identity,pass,k,0,block);
                    }
                }
                foreach(var rt in maps)if(rt!=null)cmd.GenerateMips(rt);
                Graphics.ExecuteCommandBuffer(cmd);cmd.Release();RenderTexture.ReleaseTemporary(depth);
            }
        }
        sealed partial class Kit
        {
            public ArmBands Bands;
            public void Own(Object resource){resources.Add(resource);}
        }
        ArmBands armBands;
        // First use of an outfit starts its band atlas; it is finished over the next frames (ArmBands.Step).
        ArmBands CacheArmBands()
        {
            if(current.Kit.Bands==null)current.Kit.Bands=new ArmBands(current.Kit,joints);
            armBands=current.Kit.Bands;return armBands;
        }
    }
}
#endif
