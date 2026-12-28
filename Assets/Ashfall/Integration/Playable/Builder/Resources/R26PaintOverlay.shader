Shader "Ashfall/R26PaintOverlay" {
Properties { _MainTex ("Paint",2D)="black"{} _PaintRect ("Crop", Vector)=(1,1,0,0) }
SubShader { Tags {"RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest+20" "RenderType"="Transparent"} Pass {
ZWrite Off Offset -1,-1 Blend One OneMinusSrcAlpha
HLSLPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma multi_compile_instancing
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
float4 _PaintRect; TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
struct A {float4 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
struct V {float4 p:SV_POSITION;float2 uv:TEXCOORD0;half3 n:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
V vert(A a){V o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.p=TransformObjectToHClip(a.p.xyz);o.uv=(a.uv-.5)*_PaintRect.xy+.5+_PaintRect.zw;o.n=TransformObjectToWorldNormal(a.n);return o;}
half4 frag(V v):SV_Target {UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v);half4 c=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,v.uv);
Light sun=GetMainLight();half3 n=normalize(v.n);c.rgb*=clamp(SampleSH(n)+sun.color*saturate(dot(n,sun.direction)),.45,1.35);return c;}
ENDHLSL
} } }
