// GRAVITY RUN's flood: opaque printed water that rises through a map. Three flat inks with a contour line between them, dots where one
// ink runs into the next, and torn cream foam with an ink edge. The mesh carries the height of the ground under every vertex, so the
// shader knows how deep the water is and breaks it into foam where it meets something.
//   uv0 = metres along the water, uv1.x = ground height (world), uv1.y = extra foam (crests, the front of the wave),
//   uv2 = flow direction in metres per second.
// Same include, stereo and fog pattern as Ashfall/Speed Play Edge, which renders on Quest Vulkan.
Shader "Ashfall/Speed Flood"
{
    Properties
    {
        _Noise ("Lace (R), swell (G), grain (B)", 2D) = "gray" {}
        _Deep ("Deep ink", Color) = (0.035, 0.20, 0.36, 1)
        _Mid ("Middle ink", Color) = (0.05, 0.50, 0.60, 1)
        _Light ("Light ink", Color) = (0.36, 0.86, 0.80, 1)
        _Line ("Line ink", Color) = (0.02, 0.05, 0.13, 1)
        _Foam ("Foam", Color) = (1.0, 0.95, 0.84, 1)
        _SkyLow ("Sky at the horizon", Color) = (0.98, 0.62, 0.32, 1)
        _Sun ("Sun color", Color) = (1, 0.74, 0.5, 1)
        _SunWay ("Towards the sun", Vector) = (0.2, 0.36, -0.9, 0)
        _Swell ("Wave height, metres", Float) = 0.35
        _Fall ("Where the wave falls in (xyz), and how far it boils", Vector) = (0, -999, 0, 0)
    }
    SubShader
    {
        Tags { "Queue"="Geometry+20" "RenderType"="Opaque" "IgnoreProjector"="True" }
        Pass
        {
            Cull Off ZWrite On ZTest LEqual
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; float2 ground:TEXCOORD1; float2 flow:TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 world:TEXCOORD1; float4 data:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _Noise; float4 _Deep, _Mid, _Light, _Line, _Foam, _SkyLow, _Sun, _SunWay; float _Swell; float4 _Fall;

            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 w = mul(unity_ObjectToWorld, v.vertex).xyz; float depth = w.y - v.ground.x, t = _Time.y;
                float swell = sin(w.x * 0.071 + t * 1.3) * 0.5 + sin(w.z * 0.093 - t * 1.7 + w.x * 0.03) * 0.35 + sin((w.x + w.z) * 0.19 + t * 2.6) * 0.15;
                w.y += swell * _Swell * saturate(depth * 0.35);
                o.pos = mul(UNITY_MATRIX_VP, float4(w, 1)); o.world = w; o.uv = v.uv; o.data = float4(w.y - v.ground.x, v.ground.y, v.flow); return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float t = _Time.y, depth = i.data.x; float2 uv = i.uv, flow = i.data.zw;
                float3 view = _WorldSpaceCameraPos - i.world; float dist = length(view); view /= max(dist, 1e-3);
                // Two phases of the same picture, so moving water never stretches into streaks. Three sizes at three angles, and the
                // small ones let go with distance, so the picture never shows its tiles.
                float p0 = frac(t * 0.35), p1 = frac(t * 0.35 + 0.5), mix_ = abs(p0 * 2 - 1); float2 s0 = flow * (p0 - 0.5) * 2.86, s1 = flow * (p1 - 0.5) * 2.86;
                float2 turned = float2(uv.x * 0.799 - uv.y * 0.602, uv.x * 0.602 + uv.y * 0.799), wide = float2(uv.x * 0.454 + uv.y * 0.891, uv.y * 0.454 - uv.x * 0.891);
                half3 a = lerp(tex2D(_Noise, (uv - s0) * 0.047).rgb, tex2D(_Noise, (uv - s1) * 0.047 + 0.37).rgb, mix_);
                half3 b = tex2D(_Noise, turned * 0.0131 + 0.11 + t * 0.004).rgb;
                half3 w = tex2D(_Noise, wide * 0.0037 - t * 0.0012).rgb;
                half3 c = tex2D(_Noise, turned * 0.17 + a.gb * 0.06 - t * 0.021).rgb;
                float near = saturate(1 - dist / 95), mid = saturate(1.15 - dist / 330);

                // The height of the print: where it passes a step the ink changes, with a line drawn along the step. Steps closer together than
                // two pixels lose their line, so nothing crawls far away.
                float h = a.g * 0.30 * mid + b.g * 0.42 + w.g * (0.58 - 0.30 * mid) + (c.g - 0.5) * 0.08 * near, fw = max(fwidth(h), 1e-4), sharp = saturate(1.3 - fw * 22);
                float deep = abs(depth), sunk = saturate(deep * 0.09) * 0.05; float2 cut = float2(0.475, 0.575) + sunk;
                float2 dotAt = frac(turned * 0.9) - 0.5; float dots = (0.30 - length(dotAt)) * saturate(1.2 - dist / 60) * 0.10;
                float2 step_ = smoothstep(cut - fw, cut + fw, h), spill = smoothstep(cut - fw, cut + fw, h + dots);
                half3 color = lerp(_Deep.rgb, _Mid.rgb, max(step_.x, spill.x)); color = lerp(color, _Light.rgb, max(step_.y, spill.y));
                float2 near_ = abs(h - cut); float ink = (1 - smoothstep(0.004 + fw * 0.6, 0.004 + fw * 1.8, min(near_.x, near_.y))) * sharp; color = lerp(color, _Line.rgb, ink * 0.9);
                // Low light lies on the crests in one flat stroke, and the far water takes a little of the sky.
                float3 n = normalize(float3((a.g - 0.5) * 0.75 * mid + (w.g - 0.5) * 0.25, 1, (a.b - 0.5) * 0.75 * mid + (w.b - 0.5) * 0.25)), r = reflect(-view, n); r.y = abs(r.y);
                float glint = dot(r, normalize(_SunWay.xyz)); color = lerp(color, lerp(_Foam.rgb, _Sun.rgb, 0.4), smoothstep(0.972, 0.978, glint) * mid * 0.85);
                color = lerp(color, _SkyLow.rgb, saturate(1 - view.y * 9) * saturate(dist * 0.004) * 0.30);

                // Foam: torn lace. The shallower, the more of it holds together.
                float2 off = i.world.xz - _Fall.xz; float boil = saturate(1.25 - length(off) / max(_Fall.w, 0.01)) * saturate(1 - abs(i.world.y - _Fall.y) * 0.2);
                float shore = saturate(1 - deep * 0.5), want = saturate(max(max(shore * 1.15, i.data.y), boil) + (b.g * 0.5 + w.g * 0.5 - 0.6) * 0.8 * mid);
                float lace = saturate(lerp(0.42, a.r * 0.72, saturate(mid * 1.6)) + lerp(0.16, c.r * 0.42, near)), edge = 1.02 - want * 1.05, soft = 0.012 + saturate(dist * 0.0016) * 0.22, held = saturate(want * 3.2);
                float foam = smoothstep(edge - soft, edge + soft, lace) * held, rim = smoothstep(edge - 0.10 - soft, edge - 0.10 + soft, lace) * held * saturate(1.4 - dist / 140);
                color = lerp(color, _Line.rgb, rim * 0.85);
                // The foam's own shade is a second flat ink, so a whole waterfall is not one white sheet.
                half3 white = lerp(lerp(_Foam.rgb, _Light.rgb, 0.55), _Foam.rgb, smoothstep(0.44 - fw, 0.44 + fw, b.g * 0.35 + a.b * 0.65)); color = lerp(color, white, foam);

                #if defined(FOG_EXP)
                    float f = exp2(-unity_FogParams.y * dist);
                #elif defined(FOG_EXP2)
                    float fx = unity_FogParams.x * dist; float f = exp2(-fx * fx);
                #elif defined(FOG_LINEAR)
                    float f = saturate(dist * unity_FogParams.z + unity_FogParams.w);
                #else
                    float f = 1;
                #endif
                return half4(lerp(unity_FogColor.rgb, color, saturate(f)), 1);
            }
            ENDHLSL
        }
    }
}
