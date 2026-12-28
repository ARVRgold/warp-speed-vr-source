Shader "Ashfall/R27HandGlow"
{
    // 1.0.4: light-blue glow drawn over a free glove that can grab climbable geometry
    // (an extra additive pass on the glove renderer; strength set per hand).
    // 0.1.0: where the old built-in UnityCG.cginc pass drew, the Quest showed the glove flat magenta
    // (Unity's error shader). This is a URP pass (Core.hlsl, UnityPerMaterial, SRP stereo macros) like
    // the Quest-proven Warp Speed unlit shaders. The rim is worked out per vertex, so the fragment stage
    // reads no per-eye data. R27HandGrabGlow only attaches it when the device reports it supported.
    Properties { _Strength("Strength", Float) = 0 [HDR] _Tint("Tint", Color) = (.45, .82, 1.15, 1) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+15" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            ZTest LEqual
            ZWrite Off
            Cull Back
            Blend SrcAlpha One

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half _Strength;
                half4 _Tint;
            CBUFFER_END

            struct Attributes
            {
                float3 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half rim : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Varyings Vert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 positionWS = TransformObjectToWorld(input.positionOS);
                output.positionCS = TransformWorldToHClip(positionWS);
                half3 normalWS = TransformObjectToWorldNormal(input.normalOS, true);
                half3 viewWS = (half3)SafeNormalize(GetCameraPositionWS() - positionWS);
                half facing = 1 - saturate(abs(dot(normalWS, viewWS)));
                output.rim = facing * facing;
                return output;
            }
            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half alpha = saturate((.45h + input.rim * .8h) * _Strength);
                return half4(_Tint.rgb, alpha);
            }
            ENDHLSL
        }
    }
}
