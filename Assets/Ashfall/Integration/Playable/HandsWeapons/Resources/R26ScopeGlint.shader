Shader "Ashfall/R26ScopeGlint" {
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" "RenderType"="Transparent" "DisableBatching"="True"}
 Pass {
  ZTest LEqual ZWrite Off Cull Off Blend SrcAlpha OneMinusSrcAlpha
  HLSLPROGRAM
  #pragma target 3.5
  #pragma vertex Vert
  #pragma fragment Frag
  #pragma multi_compile_instancing
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
  struct Attributes {float4 positionOS:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID};
  struct Varyings {float4 positionCS:SV_POSITION; float2 starUV:TEXCOORD0; float facing:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO};
  Varyings Vert(Attributes v) {
   Varyings o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
   float3 lens=TransformObjectToWorld(float3(0,0,0));
   float3 axis=TransformObjectToWorldDir(float3(0,0,1));
   o.facing=smoothstep(.9063,.9659,dot(axis,normalize(GetCameraPositionWS()-lens)));
   o.starUV=v.positionOS.xy*2;
   o.positionCS=TransformWorldToHClip(lens);
   // The diameter is 1.4% of the viewport height at every positive depth so it stays crisp through magnified scopes.
   float inverseAspect=abs(UNITY_MATRIX_P._m00/UNITY_MATRIX_P._m11);
   o.positionCS.xy+=o.starUV*float2(inverseAspect,1)*(.014*o.positionCS.w);
   return o;
  }
  half4 Frag(Varyings i):SV_Target {
   float2 q=sqrt(abs(i.starUV));
   float edge=q.x+q.y;
   float aa=max(fwidth(edge)*.5,.005);
   return half4(1,1,1,(1-smoothstep(1-aa,1+aa,edge))*i.facing);
  }
  ENDHLSL
 }
}
}
