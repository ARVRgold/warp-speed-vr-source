Shader "Ashfall/R26FirearmTracer"
{
    Properties { _Shape("Tracer shape", Float) = 0 }
    SubShader
    {
        Tags { "Queue"="Transparent+20" "RenderType"="Transparent" }
        Pass
        {
            ZTest LEqual
            ZWrite Off
            Cull Off
            // Premultiplied alpha: every shape returns colour * alpha, which matches the old SrcAlpha blend
            // exactly, and lets the Warp Speed glow add light without fully covering what is behind it.
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"

            float _Shape;

            struct Attributes
            {
                float4 position : POSITION;
                float2 uv : TEXCOORD0;
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 position : SV_POSITION;
                float3 world : TEXCOORD0;
                float2 uv : TEXCOORD1;
                half4 color : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.position = UnityObjectToClipPos(input.position);
                output.world = mul(unity_ObjectToWorld, input.position).xyz;
                output.uv = input.uv;
                output.color = input.color;
                return output;
            }

            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 centerEye = _WorldSpaceCameraPos;
                #if defined(USING_STEREO_MATRICES)
                centerEye = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #endif
                float3 offset = input.world - centerEye;
                half comfort = smoothstep(.3025, 1.44, dot(offset, offset));
                half along = saturate(input.uv.x);
                half across = abs(input.uv.y * 2 - 1);
                if (_Shape < .5)
                {
                    // Warp Speed Classic: a white-hot core inside a glow in the vertex colour (the gun family's hue).
                    // uv.x runs tail (0) to tip (1); vertex alpha carries the tail dimming and the impact fade.
                    half k = comfort * input.color.a;
                    half3 hue = input.color.rgb;
                    half core = 1 - smoothstep(.12, .36, across);
                    half glow = 1 - smoothstep(.22, 1, across);
                    glow *= glow;
                    half coreA = core * lerp(.6, 1, smoothstep(0, .9, along));
                    half glowA = glow * (1 - core);
                    half3 rgb = lerp(hue, half3(1, 1, 1), .78) * coreA + hue * (glowA * 1.15);
                    half alpha = saturate(coreA * .95 + glowA * .42);
                    return half4(rgb * k, alpha * k);
                }
                half3 color = half3(2.8, 1.85, .39);
                half opacity = 1;
                if (_Shape == 5)
                {
                    half core = 1 - smoothstep(.22, .46, across);
                    half halo = 1 - smoothstep(.42, 1, across);
                    half alongFill = lerp(.72, 1, smoothstep(0, .35, along));
                    color = lerp(half3(3.4, .82, .04), half3(3.5, 3.3, 2.2), core);
                    opacity = saturate(halo * alongFill + core * .55);
                }
                else if (_Shape == 6)
                {
                    half head = smoothstep(.62, .96, along);
                    half core = 1 - smoothstep(.35, .72, across);
                    half edge = 1 - smoothstep(.78, 1, across);
                    color = lerp(half3(3.1, 1.85, .14), half3(3.6, 3.55, 2.85), saturate(head * .90 + core * head * .35));
                    opacity = edge * lerp(.82, 1, smoothstep(0, .25, along));
                }
                else if (_Shape == 7)
                {
                    half enemy = step(.5, input.color.r);
                    half core = 1 - smoothstep(.20, .44, across);
                    half halo = 1 - smoothstep(.42, 1, across);
                    half alongFill = lerp(.76, 1, smoothstep(0, .30, along));
                    half3 outerCol = lerp(half3(.04, .92, 2.4), half3(3.6, .20, .14), enemy);
                    half3 coreCol = lerp(half3(2.8, 3.5, 3.8), half3(3.8, 3.1, 2.4), enemy);
                    color = lerp(outerCol, coreCol, core);
                    opacity = saturate(halo * alongFill + core * .55);
                }
                else if (_Shape == 8)
                {
                    half core = 1 - smoothstep(.22, .48, across);
                    half body = 1 - smoothstep(.46, 1, across);
                    half alongFill = lerp(.74, 1, smoothstep(0, .32, along));
                    color = lerp(half3(.22, 2.8, .68), half3(3.2, 3.6, 3.3), core);
                    opacity = saturate(body * alongFill + core * .50);
                }
                half a = opacity * comfort * input.color.a;
                return half4(color * a, a);
            }
            ENDHLSL
        }
    }
}
