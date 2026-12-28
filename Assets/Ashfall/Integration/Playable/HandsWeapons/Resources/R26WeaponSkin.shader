// R26 weapon skins: the asset-pack gun geometry fitted onto each source gun (tools/gunskins).
// Vertex data: COLOR.rgb = source albedo transferred onto the pack surface (sRGB), COLOR.a = baked cavity AO,
// TEXCOORD0.xy = transferred metallic / smoothness, TEXCOORD1.xyz = rest-pose model-space position (paint lookup).
// _Mode 0 keeps the transferred source colours, 1 paints a flat _PaintColor, 2 paints _PaintTex (triplanar in model
// space so the paint follows a moving magazine or bolt). _MetalKeep keeps metal parts in their source finish.
// _BaseColor multiplies everything so the shared pickup dimming (R26PickupDimming) still greys a skinned gun.
// _Studio > .5 lights the gun with a fixed key/fill rig instead of the scene (menu thumbnails).
Shader "Ashfall/R26WeaponSkin" {
 Properties {
  _BaseColor("Tint",Color)=(1,1,1,1)
  _Mode("Mode",Float)=0
  _PaintColor("Paint color",Color)=(1,1,1,1)
  _PaintTex("Paint texture",2D)="white"{}
  _PaintScale("Paint tiles per metre",Float)=3
  _PaintMetallic("Paint metallic",Range(0,1))=0
  _PaintSmoothness("Paint smoothness",Range(0,1))=.35
  _MetalKeep("Metal keeps source finish",Range(0,1))=0
  _Studio("Studio lighting",Float)=0
  _AoStrength("AO strength",Range(0,1))=1
 }
 SubShader { Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 Pass { Name "ForwardLit" Tags {"LightMode"="UniversalForward"} Cull Back
 HLSLPROGRAM
 #pragma vertex Vert
 #pragma fragment Frag
 #pragma multi_compile_instancing
 #pragma multi_compile_fog
 #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
 #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
 #pragma multi_compile_fragment _ _SHADOWS_SOFT
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #define R26_WORLD_CELESTIAL_HIGHLIGHT 1
 #include "Assets/Ashfall/Integration/Playable/Rendering/R26SoftDirectLighting.hlsl"
 TEXTURE2D(_PaintTex);SAMPLER(sampler_PaintTex);
 CBUFFER_START(UnityPerMaterial)
 half4 _BaseColor;half4 _PaintColor;float4 _PaintTex_ST;float _Mode,_PaintScale,_PaintMetallic,_PaintSmoothness,_MetalKeep,_Studio,_AoStrength;
 CBUFFER_END
 struct Attributes {float4 positionOS:POSITION;float3 normalOS:NORMAL;half4 color:COLOR;float2 surface:TEXCOORD0;float3 modelPos:TEXCOORD1;UNITY_VERTEX_INPUT_INSTANCE_ID};
 struct Varyings {float4 positionCS:SV_POSITION;float3 positionWS:TEXCOORD0;half3 normalWS:TEXCOORD1;half4 color:TEXCOORD2;float2 surface:TEXCOORD3;float3 modelPos:TEXCOORD4;half3 modelNormal:TEXCOORD5;half fog:TEXCOORD6;UNITY_VERTEX_OUTPUT_STEREO};
 Varyings Vert(Attributes a){Varyings o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);VertexPositionInputs p=GetVertexPositionInputs(a.positionOS.xyz);o.positionCS=p.positionCS;o.positionWS=p.positionWS;o.normalWS=TransformObjectToWorldNormal(a.normalOS);o.color=a.color;o.surface=a.surface;o.modelPos=a.modelPos;o.modelNormal=a.normalOS;o.fog=ComputeFogFactor(p.positionCS.z);return o;}
 half3 Triplanar(float3 p,half3 n){half3 w=pow(abs(n),4);w/=max(w.x+w.y+w.z,1e-4);float s=_PaintScale;
  return SAMPLE_TEXTURE2D(_PaintTex,sampler_PaintTex,p.zy*s).rgb*w.x+SAMPLE_TEXTURE2D(_PaintTex,sampler_PaintTex,p.xz*s).rgb*w.y+SAMPLE_TEXTURE2D(_PaintTex,sampler_PaintTex,p.xy*s).rgb*w.z;}
 half3 Studio(half3 albedo,half metallic,half smoothness,half3 n,half3 v,half ao){
  BRDFData brdf;half alpha=1;InitializeBRDFData(albedo,metallic,half3(.04h,.04h,.04h),smoothness,alpha,brdf);
  half3 key=normalize(half3(-.35h,.75h,.55h)),fill=normalize(half3(.6h,.2h,-.75h));
  half3 c=R26OriginalStudioLight(brdf,half3(1.0h,.97h,.92h)*2.1h,key,n,v)+R26OriginalStudioLight(brdf,half3(.55h,.62h,.75h)*.7h,fill,n,v);
  return c+(brdf.diffuse*.28h+brdf.specular*.35h)*ao;}
 half4 Frag(Varyings v):SV_Target {UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v);
  half3 source=v.color.rgb;
  #if !defined(UNITY_COLORSPACE_GAMMA)
  source=SRGBToLinear(source);
  #endif
  half ao=lerp(1.h,v.color.a,_AoStrength);half metallic=v.surface.x,smoothness=v.surface.y;half3 albedo=source;
  if(_Mode>.5){
   half3 paint=_PaintColor.rgb;
   if(_Mode>1.5){half3 t=Triplanar(v.modelPos,normalize(v.modelNormal));
    #if !defined(UNITY_COLORSPACE_GAMMA)
    t=SRGBToLinear(t);
    #endif
    paint*=t;}
   // Only dark bare metal (barrels, bolts, pins) keeps its source finish; furniture and painted receivers take the paint,
   // even on source guns whose whole material is flagged metallic.
   half luminance=dot(source,half3(.2126h,.7152h,.0722h));
   half keep=saturate((metallic-.35h)*2.5h)*saturate((.06h-luminance)*30.h)*_MetalKeep;
   albedo=lerp(paint,source,keep);metallic=lerp(_PaintMetallic,metallic,keep);smoothness=lerp(_PaintSmoothness,smoothness,keep);}
  albedo*=_BaseColor.rgb;half3 n=normalize(v.normalWS);half3 view=GetWorldSpaceNormalizeViewDir(v.positionWS);
  if(_Studio>.5)return half4(Studio(albedo,metallic,smoothness,n,view,ao),1);
  InputData input=(InputData)0;input.positionWS=v.positionWS;input.positionCS=v.positionCS;input.normalWS=n;input.viewDirectionWS=view;input.shadowCoord=TransformWorldToShadowCoord(v.positionWS);input.bakedGI=SampleSH(n);input.vertexLighting=VertexLighting(v.positionWS,n);input.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(v.positionCS);input.shadowMask=half4(1,1,1,1);
  SurfaceData s=(SurfaceData)0;s.albedo=albedo;s.alpha=1;s.metallic=metallic;s.specular=half3(.04h,.04h,.04h);s.smoothness=smoothness;s.normalTS=half3(0,0,1);s.occlusion=ao;
  half4 color=UniversalFragmentPBR(input,s);color.rgb=MixFog(color.rgb,v.fog);return color;}
 ENDHLSL }
 UsePass "Universal Render Pipeline/Lit/ShadowCaster"
 UsePass "Universal Render Pipeline/Lit/DepthOnly"
 }
}
