// r24 BUILDER: the see-through preview of a piece before it is placed. Unlit; faces turned away from the viewer
// are a little darker and the silhouette a little more solid, so the shape still reads without scene lighting.
Shader "Ashfall/R26BuilderGhost" {
 Properties { _Color("Colour",Color)=(1,1,1,.45) }
 SubShader { Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent"}
 Pass { Tags {"LightMode"="UniversalForward"}
  ZTest LEqual ZWrite Off Cull Back Blend SrcAlpha OneMinusSrcAlpha
  HLSLPROGRAM
  #pragma target 3.5
  #pragma vertex Vert
  #pragma fragment Frag
  #pragma multi_compile_instancing
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
  CBUFFER_START(UnityPerMaterial) half4 _Color;CBUFFER_END
  struct A{float4 position:POSITION;float3 normal:NORMAL;UNITY_VERTEX_INPUT_INSTANCE_ID};
  struct V{float4 position:SV_POSITION;half3 normal:TEXCOORD0;float3 world:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
  V Vert(A a){V o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.world=TransformObjectToWorld(a.position.xyz);o.position=TransformWorldToHClip(o.world);o.normal=TransformObjectToWorldNormal(a.normal);return o;}
  half4 Frag(V i):SV_Target{UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
   half facing=saturate(dot(normalize(i.normal),GetWorldSpaceNormalizeViewDir(i.world)));
   return half4(_Color.rgb*(.55h+.45h*facing),saturate(_Color.a+(1.h-facing)*.35h));}
  ENDHLSL }
 }
}
