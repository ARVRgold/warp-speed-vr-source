Shader "Speed/SkyjackBand"
{
    // The rivals: a printed sheet on one mesh per rider and craft, standing in the light and the haze of the course (values copied from the
    // course's own Speed/Skyjack material). Vertex colour: how much sky the spot sees.
    Properties
    {
        _MainTex ("Print", 2D) = "gray" {}
        _Mist ("Haze", Color) = (.99,.84,.66,1)
        _Zenith ("Upper sky", Color) = (.14,.57,.86,1)
        _Sun ("Direction to the sun", Vector) = (.42,.30,1,0)
        _MistRange ("Haze start and end", Vector) = (60,820,0,0)
        _Jet ("Where the fire is, and how far it lights", Vector) = (0,0,-1.1,.42)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            sampler2D _MainTex; half4 _Mist, _Zenith; float4 _Sun, _MistRange, _Jet;
            struct Vertex { float4 p:POSITION; float3 n:NORMAL; float2 uv:TEXCOORD0; half4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Pixel { float4 p:SV_POSITION; float2 uv:TEXCOORD0; float4 v:TEXCOORD1; half4 n:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            Pixel vert(Vertex i)
            {
                Pixel o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p = UnityObjectToClipPos(i.p);
                o.v = float4(mul(unity_ObjectToWorld,i.p).xyz - _WorldSpaceCameraPos,saturate(1-distance(i.p.xyz,_Jet.xyz)/_Jet.w));
                o.n = half4(UnityObjectToWorldNormal(i.n),i.c.r); o.uv = i.uv;
                return o;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float dist = length(i.v.xyz);
                float3 d = i.v.xyz/max(dist,1e-4), sunDir = normalize(_Sun.xyz), face = cross(ddy(i.v.xyz),ddx(i.v.xyz));
                face *= dot(face,d) > 0 ? -1 : 1;                              // the side you look at, whichever way the sheet was cut
                half3 n = normalize(i.n.xyz); n *= dot(n,face) < 0 ? -1 : 1;
                half3 ink = tex2Dbias(_MainTex,float4(i.uv,0,-.6)).rgb;
                half sun = dot(n,sunDir), lit = smoothstep(-.12,.30,sun), sky = i.n.w, facing = saturate(-dot(n,d));
                // Two tones like a two-color print: sunlit paper, and the same ink in plum shade; the sky fills the shade from above.
                half3 col = ink*lerp(half3(.84,.74,.93)+half3(.10,.14,.10)*saturate(n.y),half3(1.16,1.10,.98),lit*smoothstep(.10,.55,sky));
                col *= lerp(half3(.60,.50,.68),1,sky);
                col += lerp(half3(1,.92,.76),ink,.4)*pow(saturate(dot(reflect(d,n),sunDir)),22)*.30*lit*sky;
                col += lerp(_Mist.rgb,_Zenith.rgb,saturate(n.y*.5+.5))*pow(1-facing,4)*.30*sky*(1-smoothstep(90,320,dist));
                col += (ink*.8+.2)*half3(1,.52,.16)*i.v.w*i.v.w*(1.3+.2*sin(_Time.y*31));   // the fire lights the inside of the bell
                col = lerp(col,_Mist.rgb,smoothstep(_MistRange.x,_MistRange.y,dist));
                #ifndef UNITY_COLORSPACE_GAMMA
                col = GammaToLinearSpace(col);
                #endif
                return half4(col,1);
            }
            ENDHLSL
        }
    }
}
