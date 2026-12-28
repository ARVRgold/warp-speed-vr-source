Shader "Ashfall/R23GroundRarity" {
Properties { _Tiles("Tiles",Float)=1 _Mask2("Second cutout",2D)="white"{} _Cutoff2("Second threshold",Float)=0 _Mask("Cutout texture",2D)="white"{} _Cutoff("Cutout threshold",Float)=0 _RarityColor("Rarity",Color)=(1,1,1,1) _TintOpacity("Surface tint",Range(0,.25))=.075 _EdgeOpacity("Broad edge tint",Range(0,.4))=.18 }
SubShader { Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
Pass { Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest LEqual Cull Back
HLSLPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma multi_compile_instancing
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
TEXTURE2D(_Mask2);TEXTURE2D(_Mask);SAMPLER(sampler_Mask);
struct Attributes { float2 uv:TEXCOORD0;float4 positionOS:POSITION;float3 normalOS:NORMAL;UNITY_VERTEX_INPUT_INSTANCE_ID };
struct Varyings { float4 positionCS:SV_POSITION;float3 normalWS:TEXCOORD0;float3 positionWS:TEXCOORD1;float2 uv:TEXCOORD2;UNITY_VERTEX_OUTPUT_STEREO };
CBUFFER_START(UnityPerMaterial)
float4 _RarityColor;
float _TintOpacity,_EdgeOpacity,_Cutoff,_Cutoff2,_Tiles;
CBUFFER_END
Varyings vert(Attributes input){Varyings output;UNITY_SETUP_INSTANCE_ID(input);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);output.uv=input.uv;output.positionWS=TransformObjectToWorld(input.positionOS.xyz);output.positionCS=TransformWorldToHClip(output.positionWS);output.normalWS=TransformObjectToWorldNormal(input.normalOS);return output;}
half4 frag(Varyings input):SV_Target {UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);if(_Cutoff>0||_Cutoff2>0){float2 uv=input.uv*float2(_Tiles,1);bool second=_Tiles>1.5&&input.uv.x>=.5;half mask=second?SAMPLE_TEXTURE2D(_Mask2,sampler_Mask,uv-float2(1,0)).a:SAMPLE_TEXTURE2D(_Mask,sampler_Mask,uv).a;clip(mask-(second?_Cutoff2:_Cutoff));}float facing=saturate(abs(dot(normalize(input.normalWS),normalize(GetWorldSpaceViewDir(input.positionWS)))));float edge=1-facing;float alpha=saturate((_TintOpacity+_EdgeOpacity*edge*edge)*_RarityColor.a);return half4(_RarityColor.rgb,alpha);}
ENDHLSL
} } }
