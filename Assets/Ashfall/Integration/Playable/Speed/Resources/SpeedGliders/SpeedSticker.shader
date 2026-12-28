// 0.3.0: a printed sticker on a glider's wing (Speed/SpeedGliderStickers.cs). Paper lit like the paint next to it
// (Ashfall/Speed Glider), alpha from the die cut, _Fade per renderer for the pilot's look-through wing.
Shader "Ashfall/Speed Sticker"
{
    Properties
    {
        _MainTex ("Print", 2D) = "white" {}
        _Fade ("Fade", Float) = 1
    }
    SubShader
    {
        Tags { "Queue"="Transparent-20" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            ZTest LEqual ZWrite Off Cull Back Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float3 normal:NORMAL; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 vertex:SV_POSITION; float2 uv:TEXCOORD0; half3 light:TEXCOORD1; half fade:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _MainTex;
            UNITY_INSTANCING_BUFFER_START(Sticker)
                UNITY_DEFINE_INSTANCED_PROP(float, _Fade)
            UNITY_INSTANCING_BUFFER_END(Sticker)

            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.vertex = UnityObjectToClipPos(v.vertex); o.uv = v.uv;
                float3 n = normalize(UnityObjectToWorldNormal(v.normal));
                half3 light = lerp(half3(.66,.62,.64), half3(.92,.94,.98), n.y * .5 + .5) + .34 * saturate(dot(n, float3(.349215,.848094,.399103)));
                #ifndef UNITY_COLORSPACE_GAMMA
                light = GammaToLinearSpace(light);
                #endif
                o.light = light; o.fade = UNITY_ACCESS_INSTANCED_PROP(Sticker, _Fade);
                return o;
            }

            half4 frag(v2f i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half4 c = tex2D(_MainTex, i.uv);
                return half4(c.rgb * i.light, c.a * i.fade);
            }
            ENDHLSL
        }
    }
}
