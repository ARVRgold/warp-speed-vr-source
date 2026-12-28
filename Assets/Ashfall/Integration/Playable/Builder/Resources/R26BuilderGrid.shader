// r24 BUILDER: the snap grid shown under a piece while it is placed or moved. A flat quad; the lines are drawn
// from world X/Z so they always sit on the real snap positions, and fade out away from _Centre.
Shader "Ashfall/R26BuilderGrid" {
 Properties {
  _Color("Line colour",Color)=(1,1,1,.5)
  _Step("Grid step (m)",Float)=.25
  _Centre("Centre (world)",Vector)=(0,0,0,0)
  _Radius("Fade radius (m)",Float)=6
 }
 SubShader { Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent"}
 Pass { Tags {"LightMode"="UniversalForward"}
  ZTest LEqual ZWrite Off Cull Off Blend SrcAlpha OneMinusSrcAlpha
  HLSLPROGRAM
  #pragma target 3.5
  #pragma vertex Vert
  #pragma fragment Frag
  #pragma multi_compile_instancing
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
  CBUFFER_START(UnityPerMaterial) half4 _Color;float4 _Centre;float _Step,_Radius;CBUFFER_END
  struct A{float4 position:POSITION;UNITY_VERTEX_INPUT_INSTANCE_ID};
  struct V{float4 position:SV_POSITION;float3 world:TEXCOORD0;UNITY_VERTEX_OUTPUT_STEREO};
  V Vert(A a){V o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.world=TransformObjectToWorld(a.position.xyz);o.position=TransformWorldToHClip(o.world);return o;}
  half Lines(float2 p,float spacing,half width){float2 q=p/spacing;float2 w=max(fwidth(q),1e-5);float2 d=abs(frac(q-.5)-.5)/w;return 1.h-saturate(min(d.x,d.y)-width);}
  half4 Frag(V i):SV_Target{UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
   float cell=max(_Step,.01);half fine=Lines(i.world.xz,cell,.3h),coarse=Lines(i.world.xz,cell*4,.9h);
   half fade=saturate(1.h-distance(i.world.xz,_Centre.xz)/max(_Radius,.1));fade*=fade;
   return half4(_Color.rgb,_Color.a*fade*max(fine*.55h,coarse));}
  ENDHLSL }
 }
}
