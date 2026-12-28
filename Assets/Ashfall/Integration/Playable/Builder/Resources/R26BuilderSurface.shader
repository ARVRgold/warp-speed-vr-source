// r24 BUILDER: one material for every primitive piece.
// COLOR.rgb = piece colour (sRGB), COLOR.a = glow. TEXCOORD0.xy = metallic, smoothness.
// Baked chunk meshes carry those per vertex, so hundreds of pieces draw in a few calls. A piece that is being
// dragged uses the shared white template mesh and sets _BaseColor / _Surface on its own renderer instead.
// _GridStrength draws faint world-space lines every metre and quarter metre: flat colours give no sense of size
// in a headset, and the lines of touching pieces line up when they are snapped.
Shader "Ashfall/R26BuilderSurface" {
 Properties {
  _BaseColor("Tint",Color)=(1,1,1,1)
  _Surface("Metallic, smoothness, glow",Vector)=(0,0,0,0)
  _GridStrength("Scale lines",Range(0,1))=.16
 }
 SubShader { Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 Pass { Name "ForwardLit" Tags {"LightMode"="UniversalForward"} Cull Back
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
 CBUFFER_START(UnityPerMaterial)
 half4 _BaseColor;half4 _Surface;half _GridStrength;
 CBUFFER_END
 struct Attributes {float4 positionOS:POSITION;float3 normalOS:NORMAL;half4 color:COLOR;float2 surface:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
 struct Varyings {float4 positionCS:SV_POSITION;float3 positionWS:TEXCOORD0;half3 normalWS:TEXCOORD1;half4 color:TEXCOORD2;float2 surface:TEXCOORD3;half fog:TEXCOORD4;UNITY_VERTEX_OUTPUT_STEREO};
 Varyings Vert(Attributes a){Varyings o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);VertexPositionInputs p=GetVertexPositionInputs(a.positionOS.xyz);o.positionCS=p.positionCS;o.positionWS=p.positionWS;o.normalWS=TransformObjectToWorldNormal(a.normalOS);o.color=a.color;o.surface=a.surface;o.fog=ComputeFogFactor(p.positionCS.z);return o;}
 // 1 on a line of the given spacing, 0 between lines; the line stays about one and a half pixels wide.
 half Lines(float2 p,float spacing){float2 q=p/spacing;float2 w=max(fwidth(q),1e-5);float2 d=abs(frac(q-.5)-.5)/w;return 1.h-saturate(min(d.x,d.y)-.25);}
 half4 Frag(Varyings v):SV_Target {UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v);
  half3 albedo=v.color.rgb;
  #if !defined(UNITY_COLORSPACE_GAMMA)
  albedo=SRGBToLinear(albedo);
  #endif
  albedo*=_BaseColor.rgb;half3 n=normalize(v.normalWS);
  // Scale lines on the two world axes that lie closest to the surface.
  half3 an=abs(n);float2 plane=an.y>=an.x&&an.y>=an.z?v.positionWS.xz:(an.x>=an.z?v.positionWS.zy:v.positionWS.xy);
  half fade=saturate(1.h-length(v.positionWS-_WorldSpaceCameraPos)/40.h);
  half lines=max(Lines(plane,1.0),Lines(plane,.25)*.35h)*_GridStrength*fade;
  half luminance=dot(albedo,half3(.2126h,.7152h,.0722h));albedo=lerp(albedo,luminance>.18h?albedo*.55h:albedo+.12h,lines);
  half metallic=saturate(v.surface.x+_Surface.x),smoothness=saturate(v.surface.y+_Surface.y),glow=saturate(v.color.a+_Surface.z);
  half3 view=GetWorldSpaceNormalizeViewDir(v.positionWS);
  InputData input=(InputData)0;input.positionWS=v.positionWS;input.positionCS=v.positionCS;input.normalWS=n;input.viewDirectionWS=view;input.shadowCoord=TransformWorldToShadowCoord(v.positionWS);input.bakedGI=SampleSH(n);input.vertexLighting=VertexLighting(v.positionWS,n);input.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(v.positionCS);input.shadowMask=half4(1,1,1,1);
  SurfaceData s=(SurfaceData)0;s.albedo=albedo;s.alpha=1;s.metallic=metallic;s.specular=half3(.04h,.04h,.04h);s.smoothness=smoothness;s.normalTS=half3(0,0,1);s.occlusion=1;s.emission=albedo*glow*1.6h;
  half4 color=UniversalFragmentPBR(input,s);color.rgb=MixFog(color.rgb,v.fog);return color;}
 ENDHLSL }
 UsePass "Universal Render Pipeline/Lit/ShadowCaster"
 UsePass "Universal Render Pipeline/Lit/DepthOnly"
 }
}
