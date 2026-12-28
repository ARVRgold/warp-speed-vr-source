Shader "Ashfall/R242StockSurface" {
Properties {
 _PageColor("Source colour and emission",2D)="white"{}
 _PageSurface("Normal, metallic and gloss",2D)="white"{}
 _Preview("Menu lighting", Float)=0
 _InstanceTint("Tint",Color)=(1,1,1,1)
 _InstanceFinish("Finish",Float)=-1
 [HideInInspector]_Src("Source",Float)=1
 [HideInInspector]_Dst("Destination",Float)=0
 [HideInInspector]_Cull("Cull",Float)=2
 [HideInInspector]_ZWrite("Depth",Float)=1
}
SubShader { Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque"}
 Pass { Name "ForwardLit" Tags {"LightMode"="UniversalForward"} Cull [_Cull] Blend [_Src] [_Dst] ZWrite [_ZWrite]
 HLSLPROGRAM
 #pragma target 3.5
 #pragma vertex Vert
 #pragma fragment Frag
 #pragma multi_compile_instancing
 #pragma multi_compile_fog
 #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
 #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
 #pragma multi_compile_fragment _ _SHADOWS_SOFT
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
 TEXTURE2D(_PageColor); SAMPLER(sampler_PageColor);
 TEXTURE2D(_PageSurface); SAMPLER(sampler_PageSurface);
 CBUFFER_START(UnityPerMaterial)
 half4 _InstanceTint; half _InstanceFinish; half _Preview;
 CBUFFER_END
 struct App { float4 p:POSITION; float3 n:NORMAL; half4 c:COLOR; float4 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
 struct Vars { float4 p:SV_POSITION; float3 w:TEXCOORD0; half3 n:TEXCOORD1; float4 uv:TEXCOORD2; half4 c:COLOR; half fog:TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
 Vars Vert(App a) { Vars o; UNITY_SETUP_INSTANCE_ID(a); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
  VertexPositionInputs p=GetVertexPositionInputs(a.p.xyz);o.p=p.positionCS;
  // Keep 3D catalog cards in front of nearby world geometry, preserving depth between faces.
  if (_Preview>.5h) o.p.z=lerp(UNITY_NEAR_CLIP_VALUE*o.p.w,o.p.z,.002);
  o.w=p.positionWS;o.n=TransformObjectToWorldNormal(a.n);o.uv=a.uv;o.c=a.c;o.fog=ComputeFogFactor(p.positionCS.z);return o; }
 half4 Frag(Vars v):SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v);
  float2 u=v.uv.xy, dx=ddx(u),dy=ddy(u); float tile=round(v.uv.z);
  // Keep the full filtering footprint in this tile, including low mips on distant buildings.
  float lodScale=min(1.,.43/max(1e-6,max(length(dx),length(dy))));
  float2 guard=clamp(2.+360.*lodScale*max(abs(dx),abs(dy)),8.,124.);
  float2 local=clamp(8.+240.*frac(u),guard,256.-guard);
  float2 at=(float2(fmod(tile,4.),floor(tile/4.))+local/256.)*.25;
  half4 base=SAMPLE_TEXTURE2D_GRAD(_PageColor,sampler_PageColor,at,dx*(.234375*lodScale),dy*(.234375*lodScale));
  half4 prop=SAMPLE_TEXTURE2D_GRAD(_PageSurface,sampler_PageSurface,at,dx*(.234375*lodScale),dy*(.234375*lodScale));
  bool fx=v.uv.w>=8.,cutout=v.uv.w>=4.&&!fx; if(cutout) clip(base.a-.45h); half finish=_InstanceFinish>=0.?_InstanceFinish:fmod(v.uv.w,4.); half3 tint=v.c.rgb;
  #if !defined(UNITY_COLORSPACE_GAMMA)
   tint=SRGBToLinear(tint);
  #endif
  half3 n=normalize(v.n); float3 p1=ddx(v.w),p2=ddy(v.w);
  float3 perp1=cross(p2,n),perp2=cross(n,p1);
  float3 t=perp1*dx.x+perp2*dy.x,b=perp1*dx.y+perp2*dy.y;
  float inv=rsqrt(max(1e-12,max(dot(t,t),dot(b,b))));half2 xy=prop.rg*2.-1.;
  n=normalize(n*sqrt(saturate(1.-dot(xy,xy)))+(t*xy.x+b*xy.y)*inv);
  if (_Preview>.5h) {
   half3 lit=base.rgb*tint;
   // Keep thumbnails legible inside dark structures. The light follows the menu camera.
   half3 eye=GetWorldSpaceNormalizeViewDir(v.w);
   half3 lamp=normalize(eye+half3(-.5h,.8h,.14h));
   return half4(lit*(.60h+.55h*saturate(dot(n,lamp)))+.025h*saturate(dot(n,eye))+lit*(fx?1.h:cutout?0.h:base.a),v.c.a*(fx?base.a:1.h));
  }
  InputData i=(InputData)0;i.positionWS=v.w;i.positionCS=v.p;i.normalWS=n;i.viewDirectionWS=GetWorldSpaceNormalizeViewDir(v.w);i.shadowCoord=TransformWorldToShadowCoord(v.w);i.bakedGI=SampleSH(n);i.vertexLighting=VertexLighting(v.w,n);i.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(v.p);i.shadowMask=1;
  SurfaceData s=(SurfaceData)0;s.albedo=base.rgb*tint*_InstanceTint.rgb;s.alpha=v.c.a;s.specular=.04h;s.metallic=finish==2?max(prop.b,.9h):prop.b;s.smoothness=finish==1?max(prop.a,.62h):prop.a;s.normalTS=half3(0,0,1);s.occlusion=1;s.emission=s.albedo*max(fx?1.h:cutout?0.h:base.a,finish==3?1.h:0.h);
  half4 color=UniversalFragmentPBR(i,s);color.rgb=MixFog(color.rgb,v.fog);color.a=v.c.a*(fx?base.a:1.h);return color; }
 ENDHLSL }
 UsePass "Universal Render Pipeline/Lit/ShadowCaster"
 UsePass "Universal Render Pipeline/Lit/DepthOnly"
} }
