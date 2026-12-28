// Warp Speed home street (SpeedStreet.cs): a flat print on a quad. Unlit, vertex colors tint it, the unpainted part of a cutout is clear.
// _Drop rolls a blind down over a round eye: only the part above 1 - _Drop is drawn. _Scroll moves the paper web through the press.
Shader "Ashfall/Speed Street Print"
{
    Properties { _MainTex ("Print", 2D) = "white" {} _Cut ("Cutout", Float) = 0 _Drop ("Blind", Float) = 2 _Scroll ("Scroll", Float) = 0 _Tint ("Tint", Color) = (1,1,1,1) }
    SubShader
    {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        Pass
        {
            Cull Off ZWrite On ZTest LEqual AlphaToMask On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; fixed4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; fixed4 color:COLOR; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _MainTex; float4 _Tint; float _Cut, _Drop, _Scroll;
            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.uv + float2(0, _Scroll); o.color = v.color; return o;
            }
            fixed4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                fixed4 c = tex2D(_MainTex, i.uv); float a = 1;
                if (_Cut > .5) { a = saturate((c.a - .5) / max(fwidth(c.a), .0001) + .5); if (_Drop < 1.5) a = min(a, saturate((i.uv.y - (1 - _Drop)) / max(fwidth(i.uv.y), .0001) + .5)); clip(a - .02); }
                return fixed4(c.rgb * i.color.rgb * _Tint.rgb, a);
            }
            ENDHLSL
        }
    }
}
