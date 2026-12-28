Shader "Ashfall/R26TeamSilhouette"
{
    Properties
    {
        _TeamTint("Team colour", Color)=(0.25,0.65,1,1)
        [HideInInspector] _SilhouetteGroundY("Ground height", Float) = -1000000
        [HideInInspector] _BaseMap("Source base map", 2D) = "white" {}
        [HideInInspector] _BaseColor("Source base colour", Color) = (1,1,1,1)
        [HideInInspector] _Cutoff("Source alpha cutoff", Float) = 0.5
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+20" "RenderType"="Transparent" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _TeamTint;
            float _SilhouetteGroundY;
            float4 _BaseMap_ST;
            half4 _BaseColor;
            half _Cutoff;
        CBUFFER_END
        TEXTURE2D(_BaseMap);
        SAMPLER(sampler_BaseMap);
        void ClipSourceAlpha(float2 uv)
        {
            clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv).a * _BaseColor.a - _Cutoff);
        }
        ENDHLSL
        Pass
        {
            Name "TeammateMask"
            Tags { "LightMode"="SRPDefaultUnlit" }
            // Pass 0: mark every currently-visible pixel of the teammate (depth <= buffer)
            // in stencil bit 1. Prevents self-occlusion (arm/gun in front of chest) and 1-ULP
            // depth variance from ever bleeding the through-walls silhouette onto a visible teammate.
            ColorMask 0
            ZTest LEqual
            ZWrite Off
            Offset -1, -1
            Cull Off
            Stencil
            {
                Ref 1
                ReadMask 1
                WriteMask 1
                Comp Always
                Pass Replace
            }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex MaskVert
            #pragma fragment MaskFrag
            #pragma multi_compile_instancing
            #pragma multi_compile_local _ _ALPHATEST_ON
            struct Attributes
            {
                float4 positionOS : POSITION;
                #if defined(_ALPHATEST_ON)
                float2 uv : TEXCOORD0;
                #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                #if defined(_ALPHATEST_ON)
                float2 uv : TEXCOORD0;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Varyings MaskVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                #if defined(_ALPHATEST_ON)
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                #endif
                return output;
            }
            half4 MaskFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                #if defined(_ALPHATEST_ON)
                ClipSourceAlpha(input.uv);
                #endif
                return 0;
            }
            ENDHLSL
        }
        Pass
        {
            Name "TeammateOccluded"
            Tags { "LightMode"="SRPDefaultUnlit" }
            // Pass 1: draw only where world geometry hides the teammate (ZTest Greater)
            // AND neither bit 1 (visible teammate pixel) nor bit 2 (already shaded occluded
            // silhouette) is set. Invert with WriteMask 2 flips bit 2 from 0 to 1, giving
            // uniform, double-blend-free opacity even when parts or teammates overlap.
            ZTest Greater
            ZWrite Off
            Cull Off
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            Stencil
            {
                Ref 0
                ReadMask 3
                WriteMask 2
                Comp Equal
                Pass Invert
            }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex SilhouVert
            #pragma fragment SilhouFrag
            #pragma multi_compile_instancing
            #pragma multi_compile_local _ _ALPHATEST_ON
            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                #if defined(_ALPHATEST_ON)
                float2 uv : TEXCOORD0;
                #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                #if defined(_ALPHATEST_ON)
                float2 uv : TEXCOORD2;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Varyings SilhouVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                // Taper a small depth tolerance around grounded soles so terrain contact
                // does not light up. Shift depth only, preserving the boot outline on walls.
                float contact = saturate((_SilhouetteGroundY + 0.14 - output.positionWS.y) / 0.14) * 0.4;
                if (IsPerspectiveProjection())
                {
                    float w = output.positionCS.w;
                    contact = min(contact, max(w - _ProjectionParams.y, 0));
                    output.positionCS.z += UNITY_MATRIX_P._m23 * contact / max(w - contact, 0.0001);
                }
                else
                {
                    output.positionCS.z += UNITY_MATRIX_P._m22 * contact;
                }
                #if defined(_ALPHATEST_ON)
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                #endif
                return output;
            }
            half4 SilhouFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                #if defined(_ALPHATEST_ON)
                ClipSourceAlpha(input.uv);
                #endif
                half3 normalWS = normalize(input.normalWS);
                half3 viewWS = normalize(GetWorldSpaceViewDir(input.positionWS));
                half ndotv = abs(dot(normalWS, viewWS));
                half rim = pow(saturate(1.0h - ndotv), 1.6h);
                half3 fillColor = _TeamTint.rgb * 0.92h;
                half3 rimColor = saturate(_TeamTint.rgb * 1.32h + half3(0.24h, 0.28h, 0.34h));
                half3 color = lerp(fillColor, rimColor, rim);
                half alpha = lerp(0.30h, 0.85h, rim);
                return half4(color, alpha);
            }
            ENDHLSL
        }
    }
}
