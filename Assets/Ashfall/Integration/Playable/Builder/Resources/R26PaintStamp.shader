Shader "Hidden/Ashfall/R26PaintStamp" {
Properties { _Dst ("Destination blend",Float)=10 _Src ("Source blend",Float)=1 }
SubShader { Pass {
Cull Off ZWrite Off ZTest Always Blend [_Src] [_Dst]
HLSLPROGRAM
#pragma vertex vert
#pragma fragment frag
#include "UnityCG.cginc"
float4 _From,_To,_Metric,_Facing,_Ink;
struct V { float4 clip:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1; };
V vert(appdata_base a){ V o;o.clip=float4(a.texcoord.xy*2-1,0,1);
#if UNITY_UV_STARTS_AT_TOP
o.clip.y=-o.clip.y;
#endif
o.p=a.vertex.xyz;o.n=a.normal;return o;}
float4 frag(V v):SV_Target {
 float3 p=(v.p-_From.xyz)*_Metric.xyz,d=(_To.xyz-_From.xyz)*_Metric.xyz;
 float t=saturate(dot(p,d)/max(dot(d,d),.000001));
 float dist=length(p-t*d);
 float facing=dot(normalize(v.n),_Facing.xyz);
 float alpha=(1-smoothstep(_Facing.w,1,dist))*_Ink.a*step(.025,facing);
 return float4(_Ink.rgb*alpha,alpha);
}
ENDHLSL
} } }
