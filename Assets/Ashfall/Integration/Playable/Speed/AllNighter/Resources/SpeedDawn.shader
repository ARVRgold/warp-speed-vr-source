// The sunrise that ends an ALL-NIGHTER: a second sky over the map's own, climbing from the horizon (SpeedDawn.cs).
Shader "Ashfall/SPEED/Dawn"
{
    Properties
    {
        _ToSun ("Direction to the sun", Vector) = (0, .1, 1, 0)
        _Rise ("0 night, 1 morning", Range(0, 1)) = 0
    }
    SubShader
    {
        // After the skybox, before every other see-through thing.
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-450" "IgnoreProjector"="True" }
        Pass
        {
            Name "Dawn"
            Tags { "LightMode"="SRPDefaultUnlit" }
            Cull Off
            ZWrite Off
            ZTest LEqual
            Blend One OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _ToSun;
                float _Rise;
            CBUFFER_END

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; float3 way : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };

            Varyings Vert(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                Varyings o = (Varyings)0;
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                // The ball sits around each eye and is pushed back to the far plane, so every wall stands in front of it.
                float3 way = input.positionOS.xyz;
                o.positionCS = mul(UNITY_MATRIX_VP, float4(_WorldSpaceCameraPos + way * 100, 1));
                #if UNITY_REVERSED_Z
                    o.positionCS.z = o.positionCS.w * 2e-6;
                #else
                    o.positionCS.z = o.positionCS.w * .999998;
                #endif
                o.way = way;
                return o;
            }

            float Grain(float2 p)
            {
                float2 cell = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
                float4 h = frac((cell.x + cell.y * 57 + float4(0, 1, 57, 58)) * .1031);
                h *= h + 33.33; h = frac(h * (h + h));
                return lerp(lerp(h.x, h.y, f.x), lerp(h.z, h.w, f.x), f.y);
            }

            half4 Frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 d = normalize(i.way), s = normalize(_ToSun.xyz);
                float side = dot(normalize(d.xz + 1e-5), normalize(s.xz + 1e-5)) * .5 + .5;   // 1 under the sun, 0 behind you
                float up = d.y, rise = _Rise;

                // How high the morning reaches: first a glow in one place, then the whole sky.
                float reach = lerp(.04, 1.25, rise * rise) * lerp(.35 + .65 * rise, 1, side * side) + .02;
                float h = saturate(up / reach);
                float cover = (1 - smoothstep(.35, 1.05, h)) * saturate(rise * 5) * lerp(saturate(rise * 1.6), 1, side);

                float3 gold = float3(1.18, .66, .22), coral = float3(1.02, .34, .24), rose = float3(.62, .17, .36), night = float3(.13, .09, .27);
                float3 sky = lerp(gold, coral, smoothstep(.02, .24, h));
                sky = lerp(sky, rose, smoothstep(.18, .52, h));
                sky = lerp(sky, night, smoothstep(.45, 1, h));
                sky *= lerp(.42, 1, saturate(side * side * .8 + rise * .3)) * lerp(.55, 1, rise);

                // Long flat clouds, lit from below on the sun's side.
                float2 at = d.xz / max(.09, up + .12);
                float cloud = Grain(at * float2(1.3, 1.3) + 4.1) * .62 + Grain(at * 3.1 + 17) * .38;
                cloud = smoothstep(.46, .78, cloud) * smoothstep(.02, .12, up) * (1 - smoothstep(.35, .75, up));
                float3 lit = lerp(float3(.30, .12, .24), float3(1.25, .55, .26), saturate(side * 1.3 - .25));
                sky = lerp(sky, lit * lerp(.5, 1, rise), cloud * .72);

                // The sun: a flat disc like a print, with a wide warm bloom around it.
                float off = acos(clamp(dot(d, s), -1, 1)) * 57.29578;          // degrees from its middle
                float edge = max(fwidth(off), .04);
                float disc = 1 - smoothstep(3.4 - edge, 3.4 + edge, off);
                float bloom = exp(-off * .22) * .85 + exp(-off * .055) * .28;
                float shown = saturate(rise * 4 - .4);
                sky += float3(1.1, .52, .18) * bloom * shown * (1 - cloud * .4);
                sky = lerp(sky, float3(1.9, 1.35, .72), disc * shown);
                cover = saturate(max(cover, max(disc, exp(-off * .16)) * shown));

                // Under the horizon it fades out, so ground and sea maps keep their own floor of the sky.
                cover *= smoothstep(-.22, -.015, up);
                float dither = frac(52.9829189 * frac(dot(i.positionCS.xy, float2(.06711056, .00583715)))) - .5;
                sky = max(0, sky + dither * .012);
                return half4(sky * cover, cover);
            }
            ENDHLSL
        }
    }
}
