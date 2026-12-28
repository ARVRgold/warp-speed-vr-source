// Warp Speed vehicles: gang paint, laid over the body in its own space, so the simple panels carry a face, teeth and stripes.
// Vertex alpha says what a part is: 1 = its own color, 0 = the gang's livery, .5 = flat second ink, .25 = flat bone.
// _Kind: 1 hoverbike (a wasp with a jaw), 2 tank hull (the mouth), 3 tank turret (the eyes), 4 helicopter (a fish with scales).
Shader "Ashfall/Speed Ride Paint"
{
    Properties { _BaseColor("Tint",Color)=(1,1,1,1) _EmissionColor("Emission",Color)=(0,0,0,0) _InkA("Main ink",Color)=(1,.35,.12,1) _InkB("Second ink",Color)=(1,.8,.18,1) _Kind("Kind",Float)=0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor, _EmissionColor, _InkA, _InkB; float _Kind;
            CBUFFER_END
            struct A { float4 positionOS:POSITION; float3 normalOS:NORMAL; half4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 positionCS:SV_POSITION; float3 positionWS:TEXCOORD0; half3 normalWS:TEXCOORD1; float3 p:TEXCOORD2; float3 n:TEXCOORD3; half4 color:COLOR; UNITY_VERTEX_OUTPUT_STEREO };
            V Vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.positionWS = TransformObjectToWorld(i.positionOS.xyz); o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(i.normalOS); o.p = i.positionOS.xyz; o.n = i.normalOS; o.color = i.color; return o;
            }
            static const half3 Toner = half3(.085, .07, .085), Bone = half3(.93, .88, .76), Gum = half3(1, .18, .57), Moon = half3(1, .8, .18);
            // Coverage of a distance (negative = inside), one pixel soft.
            float in_(float d) { return saturate(.5 - d / max(fwidth(d), .00001)); }
            float zig(float s) { return abs(frac(s) - .5) * 2; }
            float dots(float2 q, float tone, float size) { q = frac(float2(q.x + q.y, q.y - q.x) * (.7071 / size)) - .5; float r = sqrt(saturate(tone)) * .72, d = length(q) - r, w = fwidth(d); return lerp(saturate(.5 - d / max(w, .00001)), saturate(tone), saturate(w * 1.6 - .5)); }
            // A mouth full of teeth: s along the lips, y up, half its width, height at the middle, teeth per meter.
            half3 mouth(half3 c, float s, float y, float half_, float high, float bend, float pitch)
            {
                float k = saturate(abs(s) / half_), up = high * sqrt(saturate(1 - k * k * k)), v = y - bend * s * s;
                float d = max(abs(v) - up, abs(s) - half_); c = lerp(c, Toner, in_(d - high * .24)); c = lerp(c, Gum, in_(d - high * .06)); c = lerp(c, Toner, in_(d + high * .06));
                float bite = high * .95, t1 = up - v - bite * (1 - zig(s * pitch)), t2 = up + v - bite * (1 - zig(s * pitch + .5));
                c = lerp(c, Bone, in_(max(d + high * .1, min(t1, t2)))); return c;
            }
            half3 eye(half3 c, float2 q, float r, float side)
            {
                float d = length(q); c = lerp(c, Toner, in_(d - r * 1.22)); c = lerp(c, Bone, in_(d - r)); c = lerp(c, Moon, in_(d - r * .84)); float2 u = q - float2(-side * .2, -.14) * r; c = lerp(c, Toner, in_(length(u) - r * .4)); c = lerp(c, Bone, in_(length(u - float2(-.12, .14) * r) - r * .12));
                float brow = q.y - r * .42 - side * q.x * .5; return lerp(c, Toner, in_(max(-brow, d - r * 1.22)));
            }
            half3 Livery(float3 p, float3 n)
            {
                half3 a = _InkA.rgb, b = _InkB.rgb, c = a; float3 m = abs(n); bool front = n.z > .5, flank = m.x > max(m.y, m.z); float side = p.x < 0 ? -1 : 1; float2 q = flank ? p.zy : m.y > m.z ? p.xz : p.xy;
                if (_Kind < 1.5)
                {
                    // The wasp: stripes that thin out toward the front, a dark belly, a jaw round the nose shield and an eye on either side of it.
                    float along = saturate((p.z + 1.1) / 1.5), w = lerp(.62, .0, along); c = lerp(c, Toner, in_((zig(p.z * 2.6 + abs(p.y - .3) * 1.4) - w) * .15)); c = lerp(c, b, in_(.44 - p.z) * dots(q, saturate((p.z - .3) * 1.6), .035));
                    c = lerp(c, Toner, dots(q, saturate((.12 - p.y) * 5), .03));
                    float s = front ? p.x : side * (.34 + max(0, .93 - p.z)); if (p.z > .3) c = mouth(c, s, p.y - .47 + max(0, .7 - p.z) * -.1, .62, .075, .06, 9);
                    if (front) c = eye(c, float2(p.x - side * .165, p.y - .665), .082, side); else if (flank) c = eye(c, float2((p.z - .60) * -side, p.y - .675), .07, side);
                }
                else if (_Kind < 2.5)
                {
                    // The hull: one mouth as wide as the tank, a bolt of the second ink down each flank, a chessboard on the back deck.
                    float bolt = abs(p.y - .06 - (zig(p.z * .9) - .5) * .34) - .075; if (flank) { c = lerp(c, Toner, in_(bolt - .03)); c = lerp(c, b, in_(bolt)); }
                    else if (n.y > .5) { float2 k = floor(p.xz * 4.2); c = lerp(c, lerp(Toner, b, step(.5, frac((k.x + k.y) * .5))), in_(p.z + .55)); c = lerp(c, Toner, dots(p.xz, saturate((p.z - .2) * .5) * .8, .05)); }
                    c = lerp(c, Toner, dots(q, saturate((-.1 - p.y) * 3.2), .045));
                    if (n.z > .3 || (p.z > 1.3 && n.y > .5)) c = mouth(c, p.x, n.y > .5 && n.z < .45 ? (p.z - 1.72) * .7 : p.y - .03 , .92, .17, .05, 5.2);
                }
                else if (_Kind < 3.5)
                {
                    // The turret: an eye on each cheek, stripes on the sides, a dark lid.
                    c = lerp(c, b, dots(q, saturate((.1 - p.z) * .9), .045)); if (flank) c = lerp(c, Toner, in_((zig(p.z * 2.2 + p.y * .8) - .38) * .2)); else if (n.y > .5) c = Toner;
                    if (front) { c = a; c = eye(c, float2(p.x - side * .33, p.y - .27), .125, side); }
                }
                else
                {
                    // The fish: scales in two inks to the back, bone belly, a grin under the canopy and one big eye a side.
                    float2 g = float2(p.z * 5.2, (flank ? p.y : p.x) * 5.2); float row = floor(g.x), y = frac(g.y + .5 * fmod(abs(row), 2)) - .5, x = frac(g.x); float scale = length(float2(x, y * 1.25)); float back = saturate((.35 - p.z) * 1.2);
                    c = lerp(c, b, back * in_(abs(scale - .52) - .1)); c = lerp(c, Toner, dots(q, saturate((-.05 - p.y) * 2.4), .04)); c = lerp(c, Toner, step(p.z, -1.75) * in_((zig(p.z * 1.6) - .45) * .3));
                    if (p.z > -.1 && n.y < .75) c = mouth(c, p.x * .55 + side * max(0, 1.2 - p.z), p.y - .045 - max(0, 1.1 - p.z) * .05, 1.0, .10, .0, 6.5);
                    if (p.z > 0 && m.x > .25) c = eye(c, float2((p.z - .42) * -side, p.y - .285), .15, side);
                }
                return c;
            }
            half4 Frag(V i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half3 n = normalize(i.normalWS); Light l = GetMainLight(); half3 lit = SampleSH(n) + l.color * saturate(dot(n, l.direction));
            #ifdef _ADDITIONAL_LIGHTS
                uint count = GetAdditionalLightsCount(); for (uint k = 0; k < count; k++) { Light a = GetAdditionalLight(k, i.positionWS); lit += a.color * saturate(dot(n, a.direction)) * a.distanceAttenuation; }
            #endif
                half3 c = i.color.rgb; float code = i.color.a;
                if (code < .12) c = Livery(i.p, normalize(i.n)) * lerp(.55, 1, saturate(i.color.g)); else if (code < .38) c *= Bone; else if (code < .7) c *= _InkB.rgb;
                // Paint keeps its color in the shade: gray light only takes so much away.
                half low = dot(lit, half3(.3, .59, .11)); lit = lerp(lit, lit * (max(low, .42) / max(low, .02)), saturate((.42 - low) * 4));
                return half4(c * _BaseColor.rgb * lit + _EmissionColor.rgb, 1);
            }
            ENDHLSL
        }
    }
}
