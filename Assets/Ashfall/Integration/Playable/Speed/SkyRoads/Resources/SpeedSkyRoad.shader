Shader "Ashfall/SPEED/Sky Road"
{
    Properties
    {
        [HDR] _Volt ("Volt", Color) = (.784, 1, 0, 1)
        [HDR] _Crimson ("Crimson", Color) = (1, .118, .337, 1)
        [HDR] _Violet ("Violet", Color) = (.482, .173, .749, 1)
    }

    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }

        Pass
        {
            Name "SkyRoad"
            Tags { "LightMode"="SRPDefaultUnlit" }
            Cull Off
            ZWrite On

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Volt, _Crimson, _Violet;
                float4 _RoadClock;
            CBUFFER_END
            half _SpeedLightsOut; // 1 while LIGHTS OUT is on (SpeedLoud)

            struct Attributes
            {
                float4 positionOS : POSITION;
                float4 coordinates : TEXCOORD0;
                half4 primaryColor : COLOR;
                float4 styleData : TEXCOORD1; // rgb = accent color, w = patternId (0..7)
                float4 timing : TEXCOORD2;    // birth, harden time (<0 = wet), expiry, kind + heat (0.3.0)
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 coordinates : TEXCOORD0;
                half4 primaryColor : COLOR;
                float4 styleData : TEXCOORD1;
                half fog : TEXCOORD2;
                float4 timing : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                Varyings output = (Varyings)0;
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.coordinates = input.coordinates;
                output.primaryColor = input.primaryColor;
                output.styleData = input.styleData;
                output.timing = input.timing;
                output.fog = ComputeFogFactor(output.positionCS.z);
                return output;
            }

            float Grain(float2 cell)
            {
                float3 p = frac(cell.xyx * .1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            half3 HueColor(float h)
            {
                half3 rgb = saturate(abs(frac(h + half3(0.0, 0.6667, 0.3333)) * 6.0 - 3.0) - 1.0);
                return rgb;
            }

            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float4 uv = input.coordinates;
                float4 timing = input.timing;
                float now = _RoadClock.x;
                float dissolve = saturate(1 - (timing.z - now) / max(_RoadClock.y, .001));
                float ash = Grain(floor(float2(uv.w * 14, uv.y * 16 + uv.z * 19)) + timing.x * .7);
                float burn = ash - dissolve;
                clip(burn);
                half ember = (1 - smoothstep(0, .16, burn)) * smoothstep(0, .12, dissolve);

                half3 prim = input.primaryColor.rgb;
                half3 acc = (half3)input.styleData.rgb;
                if (dot(prim, prim) < 0.01) prim = _Volt.rgb;
                if (dot(acc, acc) < 0.01) acc = _Crimson.rgb;
                // 0.3.0: whole part of w = road kind (1 gold, 2 burning, 3 live wire), fraction = HEAT when it was laid.
                float kind = floor(timing.w + .001);
                half heat = saturate((timing.w - kind) / .9);
                half3 heatTint = heat < .5 ? lerp(half3(1, .55, .10), half3(1.05, .20, .08), heat * 2) : lerp(half3(1.05, .20, .08), half3(1.3, .72, .5), heat * 2 - 1);
                int pat = (int)round(input.styleData.w);

                float edge = abs(uv.y * 2 - 1);
                float across = uv.y;
                float moving = uv.w - now * 3.4;
                float maskEdge = 1 - smoothstep(.8, .92, edge);
                half patternMask = 0;
                half3 patternColor = prim;

                if (pat == 1) // PLASMA WAVE
                {
                    float w1 = abs(across - (0.5 + 0.28 * sin(moving * 2.4)));
                    float w2 = abs(across - (0.5 - 0.28 * sin(moving * 2.4 + 1.5)));
                    half b1 = 1 - smoothstep(.04, .09, w1);
                    half b2 = 1 - smoothstep(.04, .09, w2);
                    patternMask = max(b1, b2) * maskEdge;
                    patternColor = lerp(prim, acc, b2 / max(b1 + b2, 0.001));
                }
                else if (pat == 2) // HAZARD STRIPES
                {
                    float diag = frac((moving * 0.7 + across * 1.1));
                    patternMask = (1 - smoothstep(.22, .27, abs(diag - .5))) * maskEdge;
                    patternColor = lerp(prim, acc, step(.5, frac(floor((moving * 0.7 + across * 1.1)) * .5)));
                }
                else if (pat == 3) // RACING CHECKER
                {
                    float cx = floor(across * 6.0);
                    float cy = floor(moving * 1.5);
                    float chk = frac((cx + cy) * 0.5) * 2.0;
                    patternMask = step(0.5, chk) * maskEdge * 0.85;
                    patternColor = lerp(prim, acc, step(0.5, frac((cy) * 0.25)));
                }
                else if (pat == 4) // CYBER CIRCUIT
                {
                    float lane = abs(frac(across * 4.0) - 0.5);
                    half traceLine = 1 - smoothstep(.06, .11, lane);
                    float pulseCell = frac(moving * 0.6 + floor(across * 4.0) * 0.37);
                    half node = smoothstep(.78, .92, pulseCell);
                    patternMask = saturate(traceLine * (0.45 + 0.55 * node)) * maskEdge;
                    patternColor = lerp(acc, prim, node);
                }
                else if (pat == 5) // FLAME PULSE
                {
                    float flicker = 0.5 + 0.5 * sin(uv.w * 5.0 - now * 14.0 + sin(across * 12.0));
                    float tongue = 1.0 - smoothstep(.15, .82, edge + (1.0 - flicker) * 0.35);
                    patternMask = tongue * maskEdge;
                    patternColor = lerp(acc, prim, saturate(flicker * 1.2));
                }
                else if (pat == 6) // GLITCH BARS
                {
                    float row = floor(moving * 2.6);
                    float col = floor(across * 8.0);
                    float rnd = Grain(float2(row, col + floor(now * 5.0) * 0.01));
                    patternMask = step(0.58, rnd) * maskEdge;
                    patternColor = lerp(prim, acc, step(0.78, rnd));
                }
                else if (pat == 7) // OVERDRIVE RAINBOW
                {
                    float phase = (moving + edge * .43) * .95;
                    half chev = 1 - smoothstep(.07, .12, abs(frac(phase) - .5));
                    patternMask = max(chev, 0.28) * maskEdge;
                    patternColor = HueColor(uv.w * 0.08 - now * 0.65 + across * 0.35);
                }
                else // 0: CLASSIC CHEVRON
                {
                    float phase = (moving + edge * .43) * .91;
                    float stripeDistance = abs(frac(phase) - .5);
                    half chevrons = 1 - smoothstep(.055, .055 + max(fwidth(phase), .02), stripeDistance);
                    patternMask = chevrons * maskEdge;
                    patternColor = lerp(prim, acc, step(.5, frac(floor(phase) * .5)));
                }

                float grain = Grain(floor(float2(uv.w * 93, uv.y * 90)));
                float scarUV = uv.y * 12.0 + uv.w * .6 + grain * .15;
                half scars = (1 - smoothstep(.02, .07, abs(frac(scarUV) - .5))) *
                    step(.58, Grain(floor(float2(uv.w * 2.7, scarUV))));
                half3 asphalt = half3(.033, .029, .047) * (.65 + .75 * grain) + scars * .055;
                half shoulder = smoothstep(.8, 1, edge);
                half3 curbTint = lerp(acc, prim, 0.35);
                half3 deck = asphalt + shoulder * curbTint * .24 + patternColor * patternMask * (.72 + grain * .25);
                half pulse = .8 + .2 * sin(uv.w * 8 - now * 9);
                half3 curb = curbTint * (1.1 + pulse * .45) + prim * .18;
                half3 keel = asphalt * .6 + curbTint * (.14 + .24 * edge);
                half3 color = uv.z < .5 ? deck : (uv.z < 1.5 ? curb : keel);

                half wet = 1 - step(0, timing.y);
                half flare = (1 - wet) * (1 - smoothstep(0, .32, now - timing.y));
                half wetBand = .4 + .6 * sin(uv.w * 8.7 - now * 11) * sin(uv.w * 8.7 - now * 11);
                color += wet * (acc * wetBand + prim * .38) * (.22 + shoulder * .42);
                color += flare * (.35 * acc + .50 * prim);
                // Hot rubber: the hotter you flew, the more the curbs and the cracks in the deck glow.
                float crack = abs(Grain(floor(float2(uv.w * 9, uv.y * 13))) - .5);
                half seams = scars * 3 + (1 - smoothstep(0, .09, crack)) * .5;
                color += heat * heat * heatTint * (uv.z < .5 ? shoulder * .55 + seams * .35 : .75);
                if (kind > .5 && kind < 1.5)
                {
                    // WARP road: poured gold with bright running lines.
                    float flow = uv.w * 1.7 - now * 7 + sin(uv.y * 9 + uv.w * .7) * .8;
                    half lines = pow(saturate(.5 + .5 * sin(flow * 3.1)), 6);
                    half glint = step(.965, Grain(floor(float2(uv.w * 21, uv.y * 15 + floor(now * 6)))));
                    half3 gold = lerp(half3(.55, .27, .03), half3(1.35, .92, .28), saturate(.35 + .5 * grain + lines));
                    color = lerp(color, gold + glint * half3(1.1, 1, .7), .86) + shoulder * half3(.6, .32, .05);
                }
                else if (kind > 1.5 && kind < 2.5)
                {
                    // Burning road: tongues run along the deck over black coals.
                    float t = uv.w * 3.2 - now * 5.5;
                    half tongues = saturate(sin(t + sin(uv.y * 14 + now * 3) * 1.4) * .5 + .5) * saturate(1.15 - edge * .7);
                    half coal = Grain(floor(float2(uv.w * 7, uv.y * 9)));
                    color = lerp(color * .35, half3(1.7, .42, .05), tongues * tongues) + coal * tongues * half3(.6, .35, .08) + shoulder * half3(.9, .16, .02);
                }
                else if (kind > 2.5)
                {
                    // Live wire: two arcs hunt across a dark deck and the curbs buzz.
                    float n1 = Grain(floor(float2(uv.w * 4, floor(now * 14)))), n2 = Grain(floor(float2(uv.w * 4 + 31, floor(now * 17))));
                    half arc = (1 - smoothstep(.0, .055, abs(across - (.2 + .6 * n1)))) + (1 - smoothstep(.0, .055, abs(across - (.2 + .6 * n2))));
                    half buzz = step(.45, Grain(float2(floor(uv.w * 3), floor(now * 22))));
                    color = color * .55 + arc * half3(.55, 1.25, 1.7) + shoulder * buzz * half3(.20, .75, 1.25);
                }
                color = lerp(color, half3(1.8, .21, .035), ember);
                // LIGHTS OUT: roads are the light. They shine through the dark that swallows the map.
                return half4(lerp(MixFog(color, input.fog), color * 1.35 + prim * .05, _SpeedLightsOut), 1);
            }
            ENDHLSL
        }
    }
}
