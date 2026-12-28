// Warp Speed home street: bits of cut paper coming down over the yard. One mesh; each bit tumbles on its own.
Shader "Ashfall/Speed Street Scraps"
{
    SubShader
    {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; fixed3 color:COLOR; UNITY_VERTEX_OUTPUT_STEREO };
            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p = v.vertex.xyz; float seed = frac(sin(p.x * 7 + p.z * 3.3) * 413.7), t = _Time.y;
                p.y = 8 * frac((p.y - t * (.16 + seed * .12)) / 8); p.x += sin(t * .7 + seed * 40) * .3; p.z += cos(t * .5 + seed * 23) * .2;
                float a = t * (.8 + seed) + seed * 50, b = t * (1.1 + seed * .7) + seed * 9; float size = .016 + seed * .02;
                float3 right = float3(cos(a), 0, sin(a)), up = normalize(float3(-sin(a) * cos(b), sin(b), cos(a) * cos(b)));
                p += (right * v.uv.x + up * v.uv.y * (.6 + seed * .5)) * size; o.pos = UnityObjectToClipPos(float4(p, 1));
                o.color = seed < .4 ? fixed3(.82, .78, .70) : seed < .7 ? fixed3(1, .18, .576) : fixed3(1, .76, .12); return o;
            }
            fixed4 frag(v2f i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return fixed4(i.color, 1); }
            ENDHLSL
        }
    }
}
