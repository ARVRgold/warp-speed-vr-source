Shader "Ashfall/R26BakedShadowDepth"
{
 Properties
 {
  _BaseMap("Source albedo", 2D) = "white" {}
  _Cutoff("Alpha clip", Float) = 0
  _R26UvScale("UV scale", Float) = 1
 }
 SubShader
 {
  Tags { "RenderPipeline"="UniversalPipeline" }
  Cull Off ZWrite On ZTest LEqual ColorMask 0
  HLSLINCLUDE
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
  TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
  CBUFFER_START(UnityPerMaterial)
  float _Cutoff, _R26UvScale;
  CBUFFER_END
  float4x4 _R26BakedShadowMatrix;
  float _R26BakeClipY;
  struct Attributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; };
  struct Varyings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float height : TEXCOORD1; };
  Varyings Vert(Attributes a)
  {
   Varyings o;
   float3 world = TransformObjectToWorld(a.positionOS.xyz);
   float3 coord = mul(_R26BakedShadowMatrix, float4(world,1)).xyz;
   float2 clipXY = coord.xy * 2.0 - 1.0;
   #if UNITY_UV_STARTS_AT_TOP
    clipXY.y = -clipXY.y;
   #endif
   #if UNITY_REVERSED_Z
    float depth = 1.0 - coord.z;
   #else
    float depth = lerp(UNITY_NEAR_CLIP_VALUE, 1.0, coord.z);
   #endif
   o.positionCS = float4(clipXY, depth, 1);
   o.height = world.y;
   o.uv = a.uv * _R26UvScale;
   return o;
  }
  half4 Opaque(Varyings i) : SV_Target { clip(_R26BakeClipY - i.height); return 0; }
  half4 Cutout(Varyings i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).a - _Cutoff); return Opaque(i); }
  ENDHLSL
  Pass
  {
   HLSLPROGRAM
   #pragma target 3.5
   #pragma vertex Vert
   #pragma fragment Opaque
   ENDHLSL
  }
  Pass
  {
   HLSLPROGRAM
   #pragma target 3.5
   #pragma vertex Vert
   #pragma fragment Cutout
   ENDHLSL
  }
 }
}
