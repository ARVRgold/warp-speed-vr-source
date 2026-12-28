// R26 fine weapon skins (r23 pilot): hand-built gun geometry with painted textures (tools/gunskins/fine).
// _AlbedoTex: RGB = base colour (reflectance colour on metal), A = baked ambient occlusion.
// _SurfaceTex: RGB = tangent-space normal * 0.5 + 0.5, left unnormalised after filtering, A = smoothness.
//   A filtered normal shorter than 1 means the texel hides detail (checkering, engraving seen from afar); that
//   variance becomes roughness, so fine relief turns matte in the distance instead of sparkling in the headset.
// COLOR.r = metalness per vertex (a surface patch is steel or it is not). TANGENT.w = bitangent sign.
// Polished steel needs something to reflect. Maps without reflection probes leave metal black, so half of the
// environment reflection (_StudioMix) is a built-in soft studio (bright horizon, cool sky, dark floor, one overhead
// strip), scaled by the scene's ambient level so the gun never glows in the dark.
// _BaseColor multiplies the result so the shared pickup dimming (R26PickupDimming) still greys a skinned gun.
// _Studio > .5 lights the gun with a fixed key/fill rig instead of the scene (menu thumbnails).
// The arithmetic matches tools/gunskins/fine/shade.py (the offline preview); change both together.
// R30_LACQUER: the shared mastery finish (V030MasteryFinish.cs), black and crimson lacquer worked out from the gun's own maps.
// Its arithmetic matches tools/speed-weapons/speedfine/lacquer.py; change both together.
Shader "Ashfall/R26WeaponSkinFine" {
 Properties {
  _BaseColor("Tint",Color)=(1,1,1,1)
  _AlbedoTex("Albedo (RGB) occlusion (A)",2D)="gray"{}
  _SurfaceTex("Normal (RGB) smoothness (A)",2D)="bump"{}
  [HideInInspector] _Cull("Culling",Float)=2
  [HideInInspector] _PackCutoff("Source alpha threshold",Float)=0
  [HideInInspector] _PackTiles("Source materials",Float)=1
  [HideInInspector] _PackCutoff2("Second alpha threshold",Float)=0
  _PackAlbedo2("Second source albedo",2D)="gray"{}
  _PackNormal2("Second source normal",2D)="bump"{}
  _PackResponse2("Second source response",2D)="black"{}
  _PackResponse("Imported metal, gloss and emission",2D)="black"{}
  _StudioMix("Studio share of reflections",Range(0,1))=.6
  _Studio("Studio lighting",Float)=0
  _AoStrength("AO strength",Range(0,1))=1
 }
 SubShader { Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 HLSLINCLUDE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_AlbedoTex); SAMPLER(sampler_AlbedoTex); TEXTURE2D(_PackAlbedo2);
 CBUFFER_START(UnityPerMaterial)
 half4 _BaseColor;float4 _AlbedoTex_ST;float4 _SurfaceTex_ST;float _StudioMix,_Studio,_AoStrength,_PackCutoff,_PackTiles,_PackCutoff2;
 CBUFFER_END

 half4 PackAlbedo(float2 packedUV, out float2 uv, out float2 dx, out float2 dy, out bool second)
 {
  uv=packedUV*float2(_PackTiles,1);
  dx=ddx(uv);dy=ddy(uv);
  second=_PackTiles>1.5 && packedUV.x>=.5;
  if(second)uv.x-=1;
  return second ? SAMPLE_TEXTURE2D_GRAD(_PackAlbedo2,sampler_AlbedoTex,uv,dx,dy)
                : SAMPLE_TEXTURE2D_GRAD(_AlbedoTex,sampler_AlbedoTex,uv,dx,dy);
 }

 struct MaskVaryings
 {
  float4 positionCS:SV_POSITION;
  float2 uv:TEXCOORD0;
  UNITY_VERTEX_OUTPUT_STEREO
 };
 half4 MaskDepth(MaskVaryings v):SV_Target
 {
  UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v);
  return v.positionCS.z;
 }
 ENDHLSL
 Pass { Name "ForwardLit" Tags {"LightMode"="UniversalForward"} Cull [_Cull]
 HLSLPROGRAM
 #pragma vertex Vert
 #pragma fragment Frag
 #pragma multi_compile_local_fragment _ R30_LACQUER
 #pragma multi_compile_instancing
 #pragma multi_compile_fog
 #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
 #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
 #pragma multi_compile_fragment _ _SHADOWS_SOFT
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #define R26_WORLD_CELESTIAL_HIGHLIGHT 1
 #include "Assets/Ashfall/Integration/Playable/Rendering/R26SoftDirectLighting.hlsl"
 TEXTURE2D(_SurfaceTex);SAMPLER(sampler_SurfaceTex);
 TEXTURE2D(_PackNormal2);TEXTURE2D(_PackResponse2);
 TEXTURE2D(_PackResponse);SAMPLER(sampler_PackResponse);
 struct Attributes {float4 positionOS:POSITION;float3 normalOS:NORMAL;float4 tangentOS:TANGENT;half4 color:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
 struct Varyings {float4 positionCS:SV_POSITION;float3 positionWS:TEXCOORD0;half3 normalWS:TEXCOORD1;half4 tangentWS:TEXCOORD2;float2 uv:TEXCOORD3;half metallic:TEXCOORD4;half fog:TEXCOORD5;UNITY_VERTEX_OUTPUT_STEREO};
 Varyings Vert(Attributes a){Varyings o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);VertexPositionInputs p=GetVertexPositionInputs(a.positionOS.xyz);o.positionCS=p.positionCS;o.positionWS=p.positionWS;o.normalWS=TransformObjectToWorldNormal(a.normalOS);o.tangentWS=half4(TransformObjectToWorldDir(a.tangentOS.xyz),a.tangentOS.w*GetOddNegativeScale());o.uv=a.uv;o.metallic=a.color.r;o.fog=ComputeFogFactor(p.positionCS.z);return o;}
 // Built-in studio surroundings for reflections (world space, y up). pr = perceptual roughness.
 half3 StudioEnv(half3 r,half pr){
  half blur=lerp(.03h,.75h,pr),y=r.y;
  half horizon=smoothstep(-blur,blur,y);
  half3 sky=lerp(half3(1.h,.96h,.90h),half3(.30h,.42h,.62h),pow(saturate(y),.55h));
  half3 ground=lerp(half3(.20h,.17h,.14h),half3(.07h,.065h,.06h),saturate(-y*1.6h));
  half strip=smoothstep(.80h-blur,.97h,y)*(1.h-pr);
  return lerp(ground,sky,horizon)+half3(.55h,.55h,.52h)*strip;}
 half3 StudioAmbient(half3 n){return lerp(half3(.16h,.14h,.12h),half3(.50h,.56h,.66h),n.y*.5h+.5h);}
 #if defined(R30_LACQUER)
 // Black lacquer over crimson. What the painter made bright or colourful on this gun shows crimson, the rest goes black; steel
 // stays steel under it. mean = the gun's own average (its smallest mip), so pale and dark guns end up equally black.
 half LacquerKey(half3 c){return dot(c,half3(.30h,.59h,.11h))+.45h*(max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b)));}
 half3 Lacquer(half3 c,half3 average,half metal,inout half smoothness)
 {
  #if !defined(UNITY_COLORSPACE_GAMMA)
   c=LinearToSRGB(c);average=LinearToSRGB(average);
  #endif
  half mean=clamp(LacquerKey(average),.17h,.42h),key=LacquerKey(c),light=dot(c,half3(.30h,.59h,.11h));
  half red=smoothstep(1.20h*mean,1.75h*mean,key),lift=smoothstep(1.1h*mean,.80h,light);
  half3 black=lerp(half3(.050h,.042h,.046h),half3(.205h,.195h,.210h),metal)*(.72h+.35h*min(key/mean,1.2h));
  half3 crimson=lerp(lerp(half3(.24h,.008h,.030h),half3(.62h,.030h,.075h),lift),lerp(half3(.42h,.020h,.055h),half3(.76h,.070h,.125h),lift),metal);
  smoothness=lerp(smoothness,lerp(.90h,.84h,red),.70h);
  half3 color=lerp(black,crimson,red);
  #if !defined(UNITY_COLORSPACE_GAMMA)
   color=SRGBToLinear(color);
  #endif
  return color;
 }
 #endif
   #if defined(SHADER_API_GLCORE)&&defined(STEREO_INSTANCING_ON) // VR on a PC's OpenGL: no room for a front face next to the eye index
   half4 Frag(Varyings v):SV_Target
   {
    FRONT_FACE_TYPE facing=1;
   #else
   half4 Frag(Varyings v,FRONT_FACE_TYPE facing:FRONT_FACE_SEMANTIC):SV_Target
   {
   #endif
   UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v);
  half4 a=SAMPLE_TEXTURE2D(_AlbedoTex,sampler_AlbedoTex,v.uv);
  half4 s=SAMPLE_TEXTURE2D(_SurfaceTex,sampler_SurfaceTex,v.uv);
  #if defined(R30_LACQUER)
  half gloss=s.a;a.rgb=Lacquer(a.rgb,SAMPLE_TEXTURE2D_LOD(_AlbedoTex,sampler_AlbedoTex,float2(.5,.5),12).rgb,v.metallic,gloss);s.a=gloss;
  #endif
  half3 albedo=a.rgb*_BaseColor.rgb;half ao=lerp(1.h,a.a,_AoStrength);half metallic=v.metallic;
  half3 nt=s.xyz*2.h-1.h;half len=max(length(nt),1e-3h);half smoothness=s.a;
  half3 emission=half3(0,0,0);
  half variance=max(0.h,(1.h-len)/len-.012h);half pr0=1.h-smoothness;half a2=pr0*pr0;a2=a2*a2;
  a2=saturate(a2+min(2.h*variance,.18h));smoothness=1.h-sqrt(sqrt(a2));
  half3 n=normalize(v.normalWS);half3 t=normalize(v.tangentWS.xyz-n*dot(n,v.tangentWS.xyz));half3 b=cross(n,t)*v.tangentWS.w;
  n=normalize(t*nt.x+b*nt.y+n*nt.z);half3 view=GetWorldSpaceNormalizeViewDir(v.positionWS);
  BRDFData brdf;half alpha=1;InitializeBRDFData(albedo,metallic,half3(.04h,.04h,.04h),smoothness,alpha,brdf);
  half3 r=reflect(-view,n);half fresnel=Pow4(1.h-saturate(dot(n,view)));half3 envBrdf=EnvironmentBRDFSpecular(brdf,fresnel)*ao;
  if(_Studio>.5){
   half3 key=normalize(half3(-.35h,.75h,.55h)),fill=normalize(half3(.6h,.2h,-.75h));
   half3 c=R26OriginalStudioLight(brdf,half3(1.0h,.97h,.92h)*2.1h,key,n,view)+R26OriginalStudioLight(brdf,half3(.55h,.62h,.75h)*.7h,fill,n,view);
   c+=StudioAmbient(n)*brdf.diffuse*ao+StudioEnv(r,brdf.perceptualRoughness)*envBrdf;
   return half4(c+emission,1);
  }
  float2 screenUV=GetNormalizedScreenSpaceUV(v.positionCS);
  InputData input=(InputData)0;input.positionWS=v.positionWS;input.positionCS=v.positionCS;input.normalWS=n;input.viewDirectionWS=view;input.shadowCoord=TransformWorldToShadowCoord(v.positionWS);input.bakedGI=SampleSH(n);input.vertexLighting=VertexLighting(v.positionWS,n);input.normalizedScreenSpaceUV=screenUV;input.shadowMask=half4(1,1,1,1);
  SurfaceData surface=(SurfaceData)0;surface.albedo=albedo;surface.alpha=1;surface.metallic=metallic;surface.specular=half3(.04h,.04h,.04h);surface.smoothness=smoothness;surface.normalTS=half3(0,0,1);surface.occlusion=ao;surface.emission=emission;
  half4 color=UniversalFragmentPBR(input,surface);
  // Swap _StudioMix of the scene's environment reflection for the studio, at the scene's ambient level.
  half3 sceneEnv=GlossyEnvironmentReflection(r,v.positionWS,brdf.perceptualRoughness,1.h,screenUV);
  half level=clamp(dot(SampleSH(half3(0,1,0)),half3(.4h,.4h,.4h))+.25h*max(_MainLightColor.r,max(_MainLightColor.g,_MainLightColor.b)),.12h,1.25h);
  color.rgb+=_StudioMix*(StudioEnv(r,brdf.perceptualRoughness)*level-sceneEnv)*envBrdf;
  color.rgb=MixFog(max(color.rgb,0),v.fog);return color;}
 ENDHLSL }
 // Opaque skins take the texture-free variant. Cutouts use the same source tile and mask as ForwardLit.
 Pass { Name "ShadowCaster" Tags {"LightMode"="ShadowCaster"} ZWrite On ZTest LEqual ColorMask 0 Cull [_Cull]
 HLSLPROGRAM
 #pragma vertex ShadowVert
 #pragma fragment MaskDepth
 #pragma multi_compile_instancing
 #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
 #include "Packages/com.unity.render-pipelines.universal/Shaders/ShadowCasterPass.hlsl"
 MaskVaryings ShadowVert(Attributes a)
 {
  MaskVaryings o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
  o.positionCS=GetShadowPositionHClip(a);o.uv=a.texcoord;return o;
 }
 ENDHLSL }
 Pass { Name "DepthOnly" Tags {"LightMode"="DepthOnly"} ZWrite On ColorMask R Cull [_Cull]
 HLSLPROGRAM
 #pragma vertex DepthVert
 #pragma fragment MaskDepth
 #pragma multi_compile_instancing
 struct DepthAttributes {float4 positionOS:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
 MaskVaryings DepthVert(DepthAttributes a)
 {
  MaskVaryings o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
  o.positionCS=TransformObjectToHClip(a.positionOS.xyz);o.uv=a.uv;return o;
 }
 ENDHLSL }
 }
}
