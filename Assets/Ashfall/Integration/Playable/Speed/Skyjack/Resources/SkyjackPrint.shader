Shader "Speed/SkyjackPrint"
{
    // SOUNDHOLE's pictures (SkyjackWorld.Prints): paper stuck on the instruments. Cut along the sheet's alpha, lit a little by the same sun, and
    // gone into the same haze as what it sticks to.
    Properties { _MainTex ("Sheet", 2D) = "white" {} _Mist ("Haze", Color) = (.99,.84,.66,1) _Sun ("Direction to the sun", Vector) = (.42,.30,1,0) _MistRange ("Haze start and end", Vector) = (60,820,0,0) }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
        Pass
        {
            Cull Off
            Offset -1, -1
            AlphaToMask On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            sampler2D _MainTex; half4 _Mist; float4 _Sun, _MistRange;
            struct Vertex { float4 p:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Pixel { float4 p:SV_POSITION; float2 uv:TEXCOORD0; float3 v:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Pixel vert(Vertex i)
            {
                Pixel o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p = UnityObjectToClipPos(i.p); o.uv = i.uv; o.v = mul(unity_ObjectToWorld,i.p).xyz - _WorldSpaceCameraPos;
                return o;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half4 t = tex2Dbias(_MainTex,float4(i.uv,0,-.6)); half a = saturate((t.a-.5)/max(fwidth(t.a),.0001)+.5); clip(a-.02);
                float dist = length(i.v); float3 d = i.v/max(dist,1e-4), n = normalize(cross(ddy(i.v),ddx(i.v))); n *= dot(n,d) > 0 ? -1 : 1;
                half3 col = t.rgb*(half3(.88,.90,.96)+half3(.20,.15,.07)*saturate(dot(n,normalize(_Sun.xyz))));
                col = lerp(col,_Mist.rgb,smoothstep(_MistRange.x,_MistRange.y,dist));
                #ifndef UNITY_COLORSPACE_GAMMA
                col = GammaToLinearSpace(col);
                #endif
                return half4(col,a);
            }
            ENDHLSL
        }
    }
}
