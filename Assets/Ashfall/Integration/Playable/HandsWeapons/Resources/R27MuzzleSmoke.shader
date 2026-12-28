Shader "Ashfall/R27MuzzleSmoke"
{
    // 1.0.4: soft grey view-facing puffs. uv: xy corner (-1..1), z size (m), w alpha.
    SubShader
    {
        Tags { "Queue"="Transparent+10" "RenderType"="Transparent" }
        Pass
        {
            ZTest LEqual
            ZWrite Off
            Cull Off
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct Attributes { float4 position : POSITION; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 position : SV_POSITION; float3 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 right = UNITY_MATRIX_V[0].xyz, up = UNITY_MATRIX_V[1].xyz;
                float3 world = input.position.xyz + (right * input.uv.x + up * input.uv.y) * input.uv.z;
                output.position = mul(UNITY_MATRIX_VP, float4(world, 1));
                output.uv = float3(input.uv.xy, input.uv.w);
                return output;
            }
            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float r = length(input.uv.xy);
                half soft = saturate(1 - r);
                soft *= soft;
                half grain = .85 + .15 * sin(input.uv.x * 7.3 + input.uv.y * 5.1);
                return half4(.62, .62, .64, saturate(soft * grain * input.uv.z));
            }
            ENDHLSL
        }
    }
}
