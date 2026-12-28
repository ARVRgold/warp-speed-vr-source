Shader "Ashfall/R23 Source Construction Preview"
{
    Properties
    {
        _Color("Source tint",Color)=(.8,.8,.8,.35)
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend("Source blend",Float)=5
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend("Destination blend",Float)=10
        [Toggle] _ZWrite("Depth write",Float)=0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
        Pass
        {
            Name "SourceUnshadedDoubleSided"
            Tags { "LightMode"="UniversalForward" }
            Blend [_SrcBlend] [_DstBlend]
            ZWrite [_ZWrite]
            ZTest LEqual
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma target 3.5
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
            CBUFFER_END
            struct Attributes { float4 positionOS:POSITION;half4 color:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half4 color : COLOR;
                float3 boxPosition : TEXCOORD0;
                float worldY : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Varyings Vert(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                Varyings output=(Varyings)0;
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS=TransformObjectToHClip(input.positionOS.xyz);
                output.color=input.color*_Color;
                output.boxPosition=input.positionOS.xyz;
                output.worldY=TransformObjectToWorld(input.positionOS.xyz).y;
                return output;
            }
            half4 Frag(Varyings input):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                // The same shader draws the opaque controller lightning; only style the hologram.
                if (_Color.a >= .99) return input.color;

                const half3 volt = half3(.784, 1, 0);
                const half3 crimson = half3(1, .118, .337);
                const half3 violet = half3(.482, .173, .749);
                float3 p = input.boxPosition;
                float3 boundary = .5 - abs(p);
                // On a face one component is already zero. The median finds the next face.
                float edgeDistance = max(min(boundary.x, boundary.y), min(max(boundary.x, boundary.y), boundary.z));
                half edges = 1 - smoothstep(.014, .014 + max(fwidth(edgeDistance), .002), edgeDistance);

                float3 gridUv = p * 9;
                float3 cell = abs(frac(gridUv + .5) - .5);
                float3 face = step(abs(p), .499);
                float3 lines = (1 - smoothstep(.026, .026 + max(fwidth(gridUv), .006), cell)) * face;
                half wire = max(lines.x, max(lines.y, lines.z));

                float scanUv = input.worldY * 12.0 - _Time.y * 1.8;
                float scan = abs(frac(scanUv) - .5);
                half scanline = 1 - smoothstep(.11, .11 + max(fwidth(scanUv), .03), scan);
                half sweep = pow(.5 + .5 * sin(input.worldY * 5.4 - _Time.y * 5), 9);
                half3 color = lerp(violet, crimson, saturate(wire * .6 + scanline * .44 + sweep));
                color = lerp(color, volt, edges * (.78 + sweep * .22));
                half alpha = saturate(input.color.a * (.36 + scanline * .20 + wire * .70 + sweep * .45 + edges * 1.45));
                return half4(color, alpha);
            }
            ENDHLSL
        }
    }
}
