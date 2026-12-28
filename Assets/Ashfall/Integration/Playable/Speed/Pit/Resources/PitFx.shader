Shader "Speed/PitFx"
{
    // Printed bits: shape and ink from the atlas, color from the vertices.
    Properties { _Atlas ("Atlas", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha Offset -1,-1
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Assets/Ashfall/Integration/Playable/Speed/Pit/Resources/PitWater.hlsl"
            TEXTURE2D(_Atlas); SAMPLER(sampler_Atlas);
            struct Vertex { float3 p:POSITION; half4 c:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Pixel { float4 p:SV_POSITION; half4 c:COLOR; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Pixel vert(Vertex i) { Pixel o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.p = TransformWorldToHClip(i.p); o.w = i.p; o.c = i.c; o.uv = i.uv; return o; }
            half4 frag(Pixel i):SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half4 t = SAMPLE_TEXTURE2D(_Atlas,sampler_Atlas,i.uv); half4 c = half4(t.rgb*i.c.rgb,t.a*i.c.a); UNITY_BRANCH if (_PitWater.a > 0) { half3 deep; half f = PitWaterFog(i.w,deep); c.rgb = lerp(c.rgb,deep,f); c.a *= 1-f*.7; } return c; }
            ENDHLSL
        }
    }
}
