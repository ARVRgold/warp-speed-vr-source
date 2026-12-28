// SPEED gliders (0.3.0): baked paint with two team-color zones, chrome, a heat field and a vertex whip for cables,
// ribbons and speaker cones. One draw per rigid part; every per-glider value is an instanced property, so gliders of
// one kind batch together. Vertex color: r whip weight, g whip phase, b cone pump. _MaskTex: r primary tint, g accent
// tint, b heat field, a always lit. _AlbedoTex.a is chrome. Same include and stereo pattern as Ashfall/Speed Boost Glow.
// tools/speed-models/glider_render.py holds the same maths in GLSL for previews: change both together.
Shader "Ashfall/Speed Glider"
{
    Properties
    {
        _AlbedoTex ("Paint, chrome in alpha", 2D) = "white" {}
        _MaskTex ("Tint, tint, heat, lit", 2D) = "black" {}
        _Primary ("Primary tint, heat in alpha", Color) = (1,1,1,0)
        _Accent ("Accent tint, warp in alpha", Color) = (1,1,1,0)
        _State ("Alpha, whip phase, speed, thump", Vector) = (1,0,0,0)
        _Pump ("Where a thump pushes the cones", Vector) = (0,0,1,0)
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend ("Source blend", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend ("Destination blend", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" "IgnoreProjector"="True" }
        Pass
        {
            ZTest LEqual ZWrite On Cull Back Blend [_SrcBlend] [_DstBlend]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float3 normal:NORMAL; float2 uv:TEXCOORD0; float4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f
            {
                float4 vertex:SV_POSITION; float2 uv:TEXCOORD0; float3 normal:TEXCOORD1; float3 toEye:TEXCOORD2;
                half4 primary:TEXCOORD3; half4 accent:TEXCOORD4; half alpha:TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO
            };
            sampler2D _AlbedoTex; sampler2D _MaskTex; float4 _Pump;
            UNITY_INSTANCING_BUFFER_START(Glider)
                UNITY_DEFINE_INSTANCED_PROP(float4, _Primary)
                UNITY_DEFINE_INSTANCED_PROP(float4, _Accent)
                UNITY_DEFINE_INSTANCED_PROP(float4, _State)
            UNITY_INSTANCING_BUFFER_END(Glider)

            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float4 state = UNITY_ACCESS_INSTANCED_PROP(Glider, _State);
                float3 p = v.vertex.xyz;
                float w = v.color.r * v.color.r, a = .45 + .55 * state.z;
                p.x += sin(state.y - v.color.g * 7.5) * w * .20 * a;
                p.y += cos(state.y * .83 - v.color.g * 6.1) * w * .14 * a;
                p += _Pump.xyz * (v.color.b * .018 * state.w);
                float3 world = mul(unity_ObjectToWorld, float4(p, 1)).xyz;
                o.vertex = UnityWorldToClipPos(world);
                o.uv = v.uv;
                o.normal = UnityObjectToWorldNormal(v.normal);
                o.toEye = _WorldSpaceCameraPos.xyz - world;
                o.primary = UNITY_ACCESS_INSTANCED_PROP(Glider, _Primary);
                o.accent = UNITY_ACCESS_INSTANCED_PROP(Glider, _Accent);
                o.alpha = state.x;
                return o;
            }

            half4 frag(v2f i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half4 t = tex2D(_AlbedoTex, i.uv), m = tex2D(_MaskTex, i.uv);
                half3 c = t.rgb;
                c = lerp(c, c * i.primary.rgb * 1.15, m.r);
                c = lerp(c, c * i.accent.rgb * 1.15, m.g);
                float3 n = normalize(i.normal), v = normalize(i.toEye);
                half3 light = lerp(half3(.66,.62,.64), half3(.92,.94,.98), n.y * .5 + .5) + .34 * saturate(dot(n, float3(.349215,.848094,.399103)));
                float3 r = reflect(-v, n);
                half3 ground = lerp(half3(.36,.30,.28), half3(.10,.09,.11), saturate(-r.y * 1.6));
                half3 sky = lerp(half3(1.12,1.06,.98), half3(.40,.52,.74), pow(max(saturate(r.y), .0001), .55));
                half3 env = lerp(ground, sky, smoothstep(-.10, .10, r.y));
                half f = 1 - saturate(dot(n, v)); f *= f; f *= f;
                half3 shade = lerp(c * light, c * env * 1.30, t.a) + f * .16 * env * (.35 + t.a);
                shade = lerp(shade, c * 1.15, m.a);
                half h = m.b * (i.primary.a * .95 + i.accent.a * 1.35);
                half3 ramp = saturate(half3(h * 2.4, h * 1.25 - .18, h * 1.4 - .75));
                shade = shade * (1 - saturate(h * 1.6)) + ramp;
                shade += i.accent.a * f * half3(.90,.82,.70);
                shade = saturate(shade);
                #ifndef UNITY_COLORSPACE_GAMMA
                shade = GammaToLinearSpace(shade);
                #endif
                return half4(shade, i.alpha);
            }
            ENDHLSL
        }
    }
}
