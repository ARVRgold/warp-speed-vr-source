// r23.3 PICKERS: in-world 3D scale and resize direction arrows for Builder.
// Always visible over geometry (ZTest Always, Overlay+90) with directional + view shading so arrows read cleanly in stereo VR.
Shader "Ashfall/R26BuilderGizmo" {
 Properties { _Color("Tint",Color)=(1,1,1,1) }
 SubShader { Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Overlay+90" "RenderType"="Transparent" "IgnoreProjector"="True"}
 Pass { Tags {"LightMode"="UniversalForward"}
  ZTest Always ZWrite Off Cull Back Blend SrcAlpha OneMinusSrcAlpha
  HLSLPROGRAM
  #pragma target 3.5
  #pragma vertex Vert
  #pragma fragment Frag
  #pragma multi_compile_instancing
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
  CBUFFER_START(UnityPerMaterial) half4 _Color;CBUFFER_END
  struct A{float4 position:POSITION;float3 normal:NORMAL;half4 color:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
  struct V{float4 position:SV_POSITION;half3 normal:TEXCOORD0;float3 world:TEXCOORD1;half4 color:TEXCOORD2;UNITY_VERTEX_OUTPUT_STEREO};
  V Vert(A a){V o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.world=TransformObjectToWorld(a.position.xyz);o.position=TransformWorldToHClip(o.world);o.normal=TransformObjectToWorldNormal(a.normal);o.color=a.color;return o;}
  half4 Frag(V i):SV_Target{UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
   half3 rgb=i.color.rgb;
   #if !defined(UNITY_COLORSPACE_GAMMA)
   rgb=SRGBToLinear(rgb);
   #endif
   half3 n=normalize(i.normal),view=GetWorldSpaceNormalizeViewDir(i.world);
   half facing=saturate(dot(n,view));
   half sun=saturate(dot(n,normalize(half3(.35h,.85h,-.35h)))*.5h+.5h);
   half shade=.52h+.28h*facing+.26h*sun;
   half rim=pow(1.h-facing,2.5h)*.24h;
   return half4(saturate(rgb*shade+rim)*_Color.rgb,i.color.a*_Color.a);}
  ENDHLSL }
 }
}
