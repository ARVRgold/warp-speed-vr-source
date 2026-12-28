Shader "Ashfall/R26RangeMirror"
{
    Properties { _BaseMap("Reflection", 2D) = "black" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            CBUFFER_START(UnityPerMaterial)
            float4x4 _MirrorVP;
            CBUFFER_END
            struct Attributes { float4 positionOS:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS:SV_POSITION; float4 mirror:TEXCOORD0; float2 local:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes input)
            {
                Varyings output; UNITY_SETUP_INSTANCE_ID(input); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 world=TransformObjectToWorld(input.positionOS.xyz);output.positionCS=TransformWorldToHClip(world);output.mirror=mul(_MirrorVP,float4(world,1));output.local=input.positionOS.xy;return output;
            }
            half4 Frag(Varyings input):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 uv=input.mirror.xy/input.mirror.w*.5+.5;
                #if UNITY_UV_STARTS_AT_TOP
                uv.y=1-uv.y;
                #endif
                half3 reflected=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,uv).rgb;
                // v020 (author rule: glass must visibly read): silvered tint, a darker worn edge and faint
                // diagonal streaks, so the panel reads as a mirror surface and never as an opening.
                float2 inset=float2(1,1.25)-abs(input.local);
                half edge=(half)saturate(min(inset.x,inset.y)/.12);
                half streak=(half)(.5+.5*sin((input.local.x+input.local.y)*9.0))*(half)(.5+.5*sin((input.local.x+input.local.y)*2.3+1.7));
                half3 silver=half3(.86,.9,.94);
                return half4(reflected*silver*lerp((half).55,(half).9,edge)+silver*(.04+.06*streak),1);
            }
            ENDHLSL
        }
    }
}
