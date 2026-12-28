// Warp Speed play-space edge (SpeedPlayEdge.cs): a hand-tied cord net with wide holes, drawn like everything else here: a loud
// ink (one per map) inside a black outline, a knot at every crossing. It draws itself in as you come closer (_MeshFar ->
// _MeshNear), so from a distance it never covers a sky or a monster; what stays at every distance are tall striped poles with
// strings of bulbs hung between them (author rule: no invisible walls, never fully transparent). Unlit, opaque coverage through
// alpha-to-coverage (MSAA) plus a clip for targets without MSAA. Lines keep a minimum on-screen width of about a pixel.
// The cord runs hot when you are about to hit it (_HeatFar -> _HeatNear).
// uv0 = face-plane metres (walls: along-wall distance and height; floors: x, z), written by SpeedPlayEdge.
// Same include/stereo pattern as Ashfall/Speed Boost Glow, which renders on Quest Vulkan.
Shader "Ashfall/Speed Play Edge"
{
    Properties
    {
        _Ink ("Cord ink (set by script, one per map)", Color) = (1.0, 0.36, 0.08, 1)
        _Toner ("Outline, poles and cables", Color) = (0.055, 0.045, 0.06, 1)
        _Hot ("Cord when you are about to hit it", Color) = (1.0, 0.93, 0.72, 1)
        _Lit ("Scene light (set by script)", Color) = (1, 1, 1, 1)
        _Cell ("Diamond, metres (width, height)", Vector) = (3.6, 4.8, 0, 0)
        _Cord ("Cord half width, outline, knot, metres", Vector) = (0.055, 0.05, 0.17, 0)
        _HeatNear ("Full heat within, metres", Float) = 5
        _HeatFar ("Heat starts at, metres", Float) = 34
        _FogKeep ("Fraction kept through fog", Range(0, 1)) = 0.35
        _MeshNear ("Net fully drawn within, metres", Float) = 30
        _MeshFar ("Net gone, metres", Float) = 88
        _Span ("Metres between tall poles", Float) = 48
        _Level ("Metres between strings of bulbs", Float) = 40
    }
    SubShader
    {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        Pass
        {
            Cull Back ZWrite On ZTest LEqual AlphaToMask On
            Offset 1, 1
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float2 m:TEXCOORD0; float3 world:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            float4 _Ink, _Toner, _Hot, _Lit, _Cell, _Cord;
            float _HeatNear, _HeatFar, _FogKeep, _MeshNear, _MeshFar, _Span, _Level;
            float4 _SpeedEdgeEye;

            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos = UnityObjectToClipPos(v.vertex);
                o.world = mul(unity_ObjectToWorld, v.vertex).xyz;
                o.m = v.uv;
                return o;
            }

            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }

            // Coverage of a periodic line family: x in metres, period and half width in metres. The half width
            // never drops below minPx pixels, so the line stays visible at any distance.
            float Lines(float x, float period, float halfWidth, float offset, float minPx)
            {
                float d = abs(frac((x - offset) / period + 0.5) - 0.5) * period;
                float px = max(fwidth(x), 1e-5);
                float w = max(halfWidth, minPx * px);
                return saturate((w - d) / px + 0.5);
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 m = i.m;
                float dist = distance(i.world, _SpeedEdgeEye.xyz);
                float heat = 1 - smoothstep(_HeatNear, _HeatFar, dist);
                float drawn = 1 - smoothstep(_MeshNear, _MeshFar, dist);
                half3 light = lerp(half3(1, 1, 1), _Lit.rgb, 0.55);

                // The net: two families of cords, a little crooked, because somebody tied it by hand.
                float2 s = m + float2(sin(m.y * 0.9 + m.x * 0.21), sin(m.x * 0.8 + m.y * 0.17)) * 0.15;
                float2 q = float2(s.x / _Cell.x + s.y / _Cell.y, s.x / _Cell.x - s.y / _Cell.y);
                float apart = 1 / sqrt(1 / (_Cell.x * _Cell.x) + 1 / (_Cell.y * _Cell.y)); // metres between two parallel cords
                float2 off = (frac(q + 0.5) - 0.5) * apart;
                float px = max(max(fwidth(q.x), fwidth(q.y)) * apart, 1e-5);
                float cordWide = max(_Cord.x, 0.55 * px) * drawn, inkWide = cordWide + max(_Cord.y, 0.65 * px) * drawn;
                float near = min(abs(off.x), abs(off.y)), knot = length(off);
                float black = max(saturate((inkWide - near) / px + 0.5), saturate((_Cord.z * drawn + _Cord.y - knot) / px + 0.5));
                float cord = max(saturate((cordWide - near) / px + 0.5), saturate((_Cord.z * drawn - _Cord.y - knot) / px + 0.5));
                float shown = smoothstep(0.02, 0.3, drawn);
                black *= shown; cord *= shown;

                // Tall poles in black and ink stripes, at every distance.
                float mx = max(fwidth(m.x), 1e-5), poleAt = abs(frac(m.x / _Span + 0.5) - 0.5) * _Span;
                float pole = saturate((max(0.24, 0.6 * mx) - poleAt) / mx + 0.5);
                float my = max(fwidth(m.y), 1e-5), stripe = saturate((abs(frac(m.y / 3.2) - 0.5) - 0.25) * 3.2 / my + 0.5);

                // Strings of bulbs: a cable that sags between the tall poles, a bulb every twelfth of the way.
                float along = frac(m.x / _Span), sag = 4 * along * (1 - along) * 3.2;
                float lift = m.y + sag, row = floor((lift - 9) / _Level + 0.5), up = (lift - 9) - row * _Level;
                float ly = max(fwidth(lift), 1e-5), cable = saturate((max(0.03, 0.42 * ly) - abs(up)) / ly + 0.5);
                float spot = m.x / (_Span / 12), which = floor(spot); float2 d = float2((spot - which - 0.5) * (_Span / 12), up + 0.28);
                float pixel = max(mx, my), size = max(0.24, 1.15 * pixel);
                float bulb = saturate((size - length(d)) / pixel + 0.5);
                float pick = frac(sin(dot(float2(which, row * 7 + 1), float2(127.1, 311.7))) * 43758.5453), beat = 0.72 + 0.28 * sin(_Time.y * (1.1 + pick * 1.7) + pick * 40);
                half3 bulbColor = (pick < 0.72 ? half3(1.0, 0.72, 0.34) : pick < 0.86 ? half3(1.0, 0.24, 0.52) : half3(0.72, 1.0, 0.22)) * (1.25 * beat);

                // The cord heats up in a wave that runs along the net.
                half pulse = 0.6 + 0.4 * sin(_Time.y * 5 - (m.x + m.y) * 0.55);
                half3 ink = _Ink.rgb * light, hot = lerp(ink, _Hot.rgb * 1.15, heat * pulse);
                half3 color = _Toner.rgb; float alpha = black;
                color = lerp(color, hot, cord); alpha = max(alpha, cord);
                color = lerp(color, lerp(_Toner.rgb, ink, stripe), pole); alpha = max(alpha, pole);
                color = lerp(color, _Toner.rgb, cable); alpha = max(alpha, cable);
                color = lerp(color, bulbColor, bulb); alpha = max(alpha, bulb);

                // Fog, measured per pixel (the faces are hundreds of metres long), never more than 1 - _FogKeep.
                #if defined(FOG_EXP)
                    float f = exp2(-unity_FogParams.y * dist);
                #elif defined(FOG_EXP2)
                    float fx = unity_FogParams.x * dist; float f = exp2(-fx * fx);
                #elif defined(FOG_LINEAR)
                    float f = saturate(dist * unity_FogParams.z + unity_FogParams.w);
                #else
                    float f = 1;
                #endif
                f = max(saturate(f), _FogKeep);
                color = lerp(unity_FogColor.rgb, color, f);

                clip(alpha - 0.02);
                return half4(color, alpha);
            }
            ENDHLSL
        }
    }
}
