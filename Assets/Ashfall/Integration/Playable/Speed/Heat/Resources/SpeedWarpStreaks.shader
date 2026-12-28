Shader "Ashfall/SPEED/Warp Streaks"
{
    // 0.3.0 WARP: streaks on a tube around the view that rush past at flight speed. The mesh is static; the vertex
    // stage slides each streak along the tube by the distance flown (_Phase) and stretches it with speed.
    Properties { _Phase("Phase", Float) = 0 _Strength("Strength", Float) = 0 _Stretch("Stretch", Float) = 4 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+40" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            ZTest LEqual ZWrite Off Cull Off Blend SrcAlpha One
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Phase, _Strength, _Stretch;
            CBUFFER_END
            struct Attributes { float3 positionOS : POSITION; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; half4 color : COLOR; half2 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float k = frac(input.positionOS.z - _Phase);
                float3 p = float3(input.positionOS.xy, k * 72 - 14 + input.uv.x * _Stretch);
                output.positionCS = TransformObjectToHClip(p);
                output.color = input.color;
                output.color.a = _Strength * smoothstep(0, .12, k) * (1 - smoothstep(.62, 1, k));
                output.uv = input.uv;
                return output;
            }
            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half across = 1 - abs(input.uv.y * 2 - 1);
                half along = smoothstep(0, .25, input.uv.x) * (1 - smoothstep(.55, 1, input.uv.x));
                return half4(input.color.rgb * 1.5, input.color.a * across * (.25 + .75 * along));
            }
            ENDHLSL
        }
    }
}
