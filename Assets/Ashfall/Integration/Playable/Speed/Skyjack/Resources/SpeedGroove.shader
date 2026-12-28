// A groove: the line somebody flew last lap, still glowing in the air. Two bright needles at the edges, a faint floor
// between them, and dashes that run forward at the speed the groove gives you. Vertex colour, no textures. It covers what is
// behind it a little (premultiplied), so six lines on one racing line stay six colours instead of adding up to white.
Shader "Ashfall/Speed Groove"
{
    Properties { _Ride ("Riding", Range(0,1)) = 0 }
    SubShader
    {
        Tags { "Queue"="Transparent+5" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            ZTest LEqual ZWrite Off Cull Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float3 uv:TEXCOORD0; float4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 vertex:SV_POSITION; float3 uv:TEXCOORD0; float4 color:COLOR; UNITY_VERTEX_OUTPUT_STEREO };
            half _Ride;
            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.vertex = UnityObjectToClipPos(v.vertex); o.uv = v.uv; o.color = v.color;
                return o;
            }
            half4 frag(v2f i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half side = abs(i.uv.x * 2 - 1);                       // 0 in the middle, 1 at the rim
                half wide = fwidth(side) + .02;
                half rim = smoothstep(.80 - wide, .86, side) * (1 - smoothstep(.97, 1, side));
                // Chevrons run ahead of you; under your feet they are what tells you which way the line pulls.
                half run = frac(i.uv.y * .125 - _Time.y * 2.2 + side * .30);
                half soft = fwidth(i.uv.y) * .125 + .02;
                half dash = smoothstep(0, soft, run) * (1 - smoothstep(.34, .34 + soft, run)) * (1 - side * .55);
                half core = smoothstep(.86, .90, side) * (1 - smoothstep(.93, .97, side));
                half floor_ = .16 + .10 * _Ride, chev = dash * (.38 + .42 * _Ride);
                half3 c = i.color.rgb * (rim + chev + floor_) + core * rim * .55;
                // uv.z: this piece is seconds old and bites (LIVE WIRES): white sparks run along both rims.
                float cell = floor(i.uv.y * 1.6 - _Time.y * 46), seed = frac(cell * .1031); seed = frac(seed * (seed + 33.33) * 2.0);
                half spark = step(.70, seed) * smoothstep(.62, .80, side) * i.uv.z * (1 - _Ride);
                c += spark * half3(1.1, 1.1, 1.0);
                half cover = saturate(rim * .92 + chev * .55 + floor_ * .7 + spark * .6);
                return half4(c, cover) * i.color.a;
            }
            ENDHLSL
        }
    }
}
