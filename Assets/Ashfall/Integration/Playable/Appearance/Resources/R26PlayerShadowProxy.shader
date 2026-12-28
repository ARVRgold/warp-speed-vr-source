Shader "Ashfall/R26PlayerShadowProxy"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        // Pass 0: standard URP ShadowCaster for v2 maps (Forge, Valley, CyberBird, Builder).
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0 Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            float4 ShadowVert(Attributes a) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(a);
                float3 p = TransformObjectToWorld(a.positionOS.xyz);
                float3 n = TransformObjectToWorldNormal(a.normalOS);
                #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
                float3 light = normalize(_LightPosition - p);
                #else
                float3 light = _LightDirection;
                #endif
                float4 clipPos = TransformWorldToHClip(ApplyShadowBias(p, n, light));
                #if UNITY_REVERSED_Z
                clipPos.z = min(clipPos.z, UNITY_NEAR_CLIP_VALUE * clipPos.w);
                #else
                clipPos.z = max(clipPos.z, UNITY_NEAR_CLIP_VALUE * clipPos.w);
                #endif
                return clipPos;
            }
            half4 ShadowFrag() : SV_Target { return 0; }
            ENDHLSL
        }
        // Pass 1: orthographic sun depth for v1 maps (Archive maps and Range), drawn via CommandBuffer.
        Pass
        {
            Name "DynamicSunDepth"
            ZWrite On ZTest LEqual ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex SunVert
            #pragma fragment SunFrag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float4x4 _R26PlayerShadowMatrix;
            struct Attributes { float4 positionOS : POSITION; };
            float4 SunVert(Attributes a) : SV_POSITION
            {
                float3 world = TransformObjectToWorld(a.positionOS.xyz);
                float3 coord = mul(_R26PlayerShadowMatrix, float4(world, 1.0)).xyz;
                float2 clipXY = coord.xy * 2.0 - 1.0;
                #if UNITY_UV_STARTS_AT_TOP
                clipXY.y = -clipXY.y;
                #endif
                #if UNITY_REVERSED_Z
                float depth = 1.0 - coord.z;
                #else
                float depth = lerp(UNITY_NEAR_CLIP_VALUE, 1.0, coord.z);
                #endif
                return float4(clipXY, depth, 1.0);
            }
            half4 SunFrag() : SV_Target { return 0; }
            ENDHLSL
        }
    }
    FallBack Off
}
