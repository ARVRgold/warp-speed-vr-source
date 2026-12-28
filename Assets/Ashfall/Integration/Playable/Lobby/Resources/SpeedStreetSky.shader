// Warp Speed home street: a printed night. Pink runs up from the horizon in halftone dots, plum above it in broad rays, cut-out stars on top.
Shader "Ashfall/Speed Street Sky"
{
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Pass
        {
            Cull Off ZWrite Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float3 dir:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            v2f vert(appdata v) { v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = UnityObjectToClipPos(v.vertex); o.dir = v.vertex.xyz; return o; }
            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float Dots(float2 p, float pitch, float amount)
            {
                float2 q = float2(p.x + p.y, p.x - p.y) * .7071 / pitch, f = frac(q) - .5; float d = length(f), r = sqrt(saturate(amount)) * .72, w = clamp(fwidth(q.y), .02, .5);
                return saturate((r - d) / w + .5) * step(.004, amount);
            }
            fixed4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 d = normalize(i.dir); float el = asin(clamp(d.y, -1, 1)) * 57.29578, az = atan2(d.x, d.z) * 57.29578; float2 p = float2(az * cos(el * .0174533), el);
                float ray = atan2(el - 20, az) * 57.29578; ray = smoothstep(.47, .53, abs(frac(ray / 24) - .5) * 2) * smoothstep(6, 30, length(float2(az * .8, el - 20)));
                float3 c = float3(.062, .042, .092);
                c = lerp(c, float3(.36, .16, .60), Dots(p, 1.25, saturate(1 - el / 78) * (.30 + .34 * ray)));
                float pink = saturate(1 - (el - 6) / 34); c = lerp(c, float3(1, .18, .576), Dots(p + .6, 1.25, pink * pink * 1.15));
                float2 cell = floor(p / 6.5), f = p - (cell + .5) * 6.5; float h = Hash(cell); f -= (float2(Hash(cell + 3.1), Hash(cell + 7.7)) - .5) * 3.6;
                float blink = step(.12, Hash(cell + floor(_Time.y * 2.5) * .37)), size = lerp(.26, .8, h * h); float star = sqrt(abs(f.x) / size) + sqrt(abs(f.y) / size);
                float w = clamp(fwidth(f.y) * 3 / size, .05, 1); float s = saturate((1 - star) / w + .5) * step(.52, h) * blink * smoothstep(20, 34, el);
                c = lerp(c, h > .86 ? float3(1, .76, .12) : float3(.82, .78, .70), s);
                return fixed4(c, 1);
            }
            ENDHLSL
        }
    }
}
