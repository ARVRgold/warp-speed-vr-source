// Warp Speed home street: wet cobbles. The tile repeats; the light on it (pink out of the shop's mouth, gold under the wall lamps) is
// printed on top as halftone dots, so it stays sharp at your feet.
Shader "Ashfall/Speed Street Ground"
{
    Properties { _MainTex ("Cobbles", 2D) = "black" {} }
    SubShader
    {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" }
        Pass
        {
            Cull Back ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float2 at:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _MainTex;
            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos = UnityObjectToClipPos(v.vertex); o.at = v.vertex.xz; return o;
            }
            float Dots(float2 p, float pitch, float amount)
            {
                float2 q = float2(p.x + p.y, p.x - p.y) * .7071 / pitch, f = frac(q) - .5; float d = length(f), r = sqrt(saturate(amount)) * .72, w = max(fwidth(q.x) + fwidth(q.y), .02) * .6;
                return lerp(saturate((r - d) / w + .5), saturate(amount * 1.3), saturate(w * 1.6 - .5)) * step(.004, amount);
            }
            float Pool(float2 p, float2 c, float2 r) { float2 q = (p - c) / r; return saturate(1 - dot(q, q)); }
            fixed4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 p = i.at; float3 c = tex2D(_MainTex, p / 2.6).rgb;
                float stone = saturate(dot(c, float3(.35, .5, .15)) * 3.2); // the joints and cuts take less light than the faces
                float mouth = Pool(p, float2(0, 7.5), float2(7.5, 9.5)); mouth = mouth * mouth * .85;
                float gold = max(max(Pool(p, float2(-8, -1.05), float2(3.1, 2.6)), Pool(p, float2(-8, 4), float2(3.1, 2.6))), max(Pool(p, float2(8, 4.35), float2(3.1, 2.6)), Pool(p, float2(8, -3.2), float2(3.1, 2.6)))) * .7;
                c = lerp(c, float3(1, .18, .576) * (.62 + .38 * stone), Dots(p, .085, mouth) * .8);
                c = lerp(c, float3(1, .76, .12) * (.66 + .34 * stone), Dots(p + .04, .085, gold) * .85);
                return fixed4(c, 1);
            }
            ENDHLSL
        }
    }
}
