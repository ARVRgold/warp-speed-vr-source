Shader "Ashfall/R24ZoneDanger" {
 SubShader {Tags {"RenderType"="Transparent" "Queue"="Transparent"} Pass {Cull Off ZWrite Off ZTest LEqual Blend SrcAlpha OneMinusSrcAlpha
 HLSLPROGRAM
 #pragma vertex Vert
 #pragma fragment Frag
 #pragma multi_compile_instancing
 #include "UnityCG.cginc"
 #include "R26ZoneTint.cginc"
 float2 _WallExtent;
 struct A{float4 position:POSITION;UNITY_VERTEX_INPUT_INSTANCE_ID};struct V{float4 position:SV_POSITION;float2 metres:TEXCOORD0;float3 worldPos:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
 V Vert(A a){V v=(V)0;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(v);v.position=UnityObjectToClipPos(a.position);v.metres=a.position.xy*_WallExtent;v.worldPos=mul(unity_ObjectToWorld,a.position).xyz;return v;}
 half4 Frag(V v):SV_Target
 {
  UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(v);
  // Two shifted rectangular lattices form a regular hex grid with 2 m across the flats.
  const float2 period=float2(2,3.4641016);
  float2 a=(frac(v.metres/period+.5)-.5)*period;
  float2 b=(frac(v.metres/period)-.5)*period;
  float2 p=abs(dot(a,a)<dot(b,b)?a:b);
  float hexRadius=max(p.x,dot(p,float2(.5,.8660254)));
  float2 footprint=fwidth(v.metres);
  half distFade=1-smoothstep(45.0,135.0,distance(_WorldSpaceCameraPos,v.worldPos));
  half lineMask=smoothstep(.70,.80,hexRadius)*(1-smoothstep(.40,1.2,max(footprint.x,footprint.y)))*distFade;
  return half4(ZoneTintRgb,ZoneTintAlpha+.11*lineMask);
 }
 ENDHLSL
 }}
}
