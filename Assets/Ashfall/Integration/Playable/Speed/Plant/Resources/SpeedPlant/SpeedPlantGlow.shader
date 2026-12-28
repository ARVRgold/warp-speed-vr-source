// Everything soft in the running plant of HOT WAX, in one draw call: the haze round a glowing record, the light that is squeezed out
// between the jaws of a press, and its steam. Premultiplied, so light adds up and steam covers.
//   vertex = corner (-1 to 1), z = kind (0 record, 1 squeeze, 2 steam); uv0 = record or press, seed, side, extra
Shader "Ashfall/Speed Plant Glow"
{
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Cull Off ZWrite Off ZTest LEqual Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "SpeedPlant.cginc"
            struct appdata { float4 vertex:POSITION; float4 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float3 uv:TEXCOORD0; half4 color:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            float4 _Head[8], _Place[8];            // place: x, z, sine and cosine of the way it faces
            float4 _Puff[8];                       // steam: how much, bottom of the jaws

            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float kind = v.vertex.z, nearer = 0; float3 c, looks = 0; float2 size; half4 color; float spin = 0;
                if (kind < .5)
                {
                    Hang h = HangAt(v.uv.x); float heat = HeatAt(h.at); if (h.age >= 0) heat *= saturate(1 - h.age * 3) + saturate((h.age - 7.4) * 2);
                    c = h.pivot + Swung(h, float3(0, -_RailSize.w, 0)); size = _Ride.w * 2.1 * (heat > .28 ? 1 : 0); color = half4(half3(1, .42, .13) * .26 * heat, 0);
                }
                else
                {
                    int i = (int)v.uv.x; float4 head = _Head[i], at = _Place[i]; float3 ahead = float3(at.z, 0, at.w), right = float3(at.w, 0, -at.z), mid = float3(at.x, 0, at.y); float gap = head.x - _Puff[i].y;
                    if (kind < 1.5)
                    {   // four sides, seen edge on: wide and low
                        float q = v.uv.z; float3 out_ = q < .5 ? ahead * 1.02 : q < 1.5 ? -ahead * .98 : q < 2.5 ? right * 1.16 : -right * 1.16;
                        c = mid + out_; c.y = _Puff[i].y + gap * .5; float f = head.z; size = float2(1.2 + .45 * f, .12 + gap * .5 + .26 * f); if (f < .02) size = 0; color = half4(half3(1, .52, .17) * .95 * f, 0); looks = out_; nearer = 1.3;
                    }
                    else
                    {
                        float r = Rand(v.uv.x * 17 + v.uv.y), r2 = Rand(v.uv.y * 5.7 + v.uv.x), life = 1.5 + r * 1.3, t = head.w - v.uv.w, k = saturate(t / life), away = 1 - exp2(-3.2 * max(t, 0));
                        c = mid + right * v.uv.z * (1.02 + away * (.35 + .6 * r)) + ahead * ((r2 - .5) * 1.3 + (r - .3) * .5 * away); c.y = _Puff[i].y + .12 + max(t, 0) * (.35 + .5 * r2) + .12 * t * t;
                        size = (.16 + .72 * sqrt(k)) * (.75 + .5 * r2); float a = _Puff[i].x * .95 * smoothstep(0, .06, k) * (1 - k) * sqrt(1 - k); nearer = 1.3; if (t <= 0 || k >= 1) size = 0; spin = r * 6.3 + t * (r2 - .5) * 1.6;
                        half3 lit = lerp(half3(.80, .74, .69), half3(1, .56, .28), saturate(.75 - t * 1.6)); color = half4(lit * a, a);
                    }
                }
                float3 w = mul(unity_ObjectToWorld, float4(c, 1)).xyz, eye = _WorldSpaceCameraPos - w; float far_ = length(eye); eye /= max(far_, 1e-3); float3 x = normalize(cross(float3(0, 1, 0), eye) + float3(1e-4, 0, 0)), y = cross(eye, x);
                float s, k_; sincos(spin, s, k_); float2 p = v.vertex.xy; float2 turned = kind > 1.5 ? float2(p.x * k_ - p.y * s, p.x * s + p.y * k_) : p; w += x * turned.x * size.x + y * turned.y * size.y;
                o.pos = mul(UNITY_MATRIX_VP, float4(w, 1));
                // Same place on the screen, but nearer in depth: a flat card that cuts through a press would show the cut as a hard line.
                float4 front = mul(UNITY_MATRIX_VP, float4(w + eye * min(nearer, far_ * .5), 1)); if (nearer > 0) o.pos.z = front.z / front.w * o.pos.w;
                if (kind > .5 && kind < 1.5) color *= saturate(dot(normalize(looks), mul((float3x3)unity_WorldToObject, eye)) * 1.6); o.uv = float3(p, kind > 1.5 ? v.uv.y + 1 : 0); o.color = color * saturate(far_ * .8 - .4); return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 p = i.uv.xy; float r = dot(p, p); if (i.uv.z > .5) r *= 1 + .35 * sin(p.x * 5 + i.uv.z * 3) * sin(p.y * 6 - i.uv.z * 5) + .15 * sin(p.x * 13 - p.y * 11 + i.uv.z);
                half a = saturate(1 - r); return i.color * a * a;
            }
            ENDHLSL
        }
    }
}
