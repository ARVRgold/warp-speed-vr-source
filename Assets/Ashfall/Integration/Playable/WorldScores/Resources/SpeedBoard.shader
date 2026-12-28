// Warp Speed arena boards (SpeedBoards.cs): the shared canvas on a board of any shape. What the canvas does not cover is halftone in the map's ink.
Shader "Ashfall/Speed Board"
{
    Properties { _MainTex ("Canvas", 2D) = "black" {} _Ink ("Ink", Color) = (1,.3,.1,1) _Aspect ("Canvas aspect", Float) = 3 }
    SubShader
    {
        Tags { "Queue"="Geometry+20" "RenderType"="Opaque" }
        Pass
        {
            Cull Off ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; float2 shape:TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float2 p:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _MainTex; float4 _Ink; float _Aspect;
            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = UnityObjectToClipPos(v.vertex);
                float wide = v.shape.x / _Aspect; o.uv = (v.uv - .5) * float2(max(1, wide), max(1, 1 / wide)) + .5; o.p = v.uv * float2(v.shape.x, 1); return o;
            }
            fixed4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 c = tex2D(_MainTex, i.uv).rgb; float2 far = max(0, abs(i.uv - .5) - .5) * float2(_Aspect, 1); float out_ = far.x + far.y;
                float2 q = frac(float2(i.p.x + i.p.y, i.p.y - i.p.x) * 12) - .5; float d = length(q), r = .5 * saturate(1 - out_ * .9), w = max(fwidth(i.p.x) * 17, .001);
                float3 side = lerp(float3(.075, .066, .07), _Ink.rgb, lerp(1 - smoothstep(r - w, r + w, d), r * r * 3.1, saturate(w * 1.6)));
                return fixed4(lerp(c, side, step(.0001, out_)), 1);
            }
            ENDHLSL
        }
    }
}
