Shader "Speed/PitSurface"
{
    // The top of the water in THE PIT: from above ink-lined little waves that mirror the lamps, from below a bright trembling ceiling.
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-20" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Assets/Ashfall/Integration/Playable/Speed/Pit/Resources/PitWater.hlsl"
            float4 _Glow; // light of the room at the surface
            struct Vertex { float3 p:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Pixel { float4 p:SV_POSITION; float3 w:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            float2 lean(float2 p, float t) { return float2(cos(p.x*1.1+t)*.5+cos(p.x*.6-p.y*.9+t*1.3)*.5, cos(p.y*1.3-t*1.1)*.5+cos(p.x*.8+p.y*.7-t*.9)*.5); }
            Pixel vert(Vertex i)
            {
                Pixel o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 w = TransformObjectToWorld(i.p); w.y = _PitWaterTop.x; float t = _PitWaterTop.z;
                w.y += sin(w.x*1.1+t)*.022+sin(w.z*1.3-t*1.1)*.018+sin(w.x*.6-w.z*.9+t*1.3)*.02; o.w = w; o.p = TransformWorldToHClip(w); return o;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); float3 eye = GetCameraPositionWS(), v = normalize(eye-i.w); float t = _PitWaterTop.z; bool under = eye.y < i.w.y;
                float2 g = lean(i.w.xz,t)*.12; float3 n = normalize(float3(-g.x,1,-g.y)); half c = PitCaustic(i.w*float3(1,0,1)); half3 deep = _PitWater.rgb;
                half lines = smoothstep(.52,.60,c); float d = distance(eye,i.w); half far = saturate(d*.03);
                if (under)
                {
                    half up = abs(dot(v,n)), window = smoothstep(.60,.78,up); // seen steeply one looks out, seen flat it mirrors the deep
                    half3 color = lerp(deep*2.2+.02,_Glow.rgb*.9+deep,window); color += lines*(.30+.45*window)*(_Glow.rgb+.25); half3 sink; half f = PitWaterFog(i.w,sink); return half4(lerp(color,sink,f),lerp(.90,.55,window));
                }
                half fresnel = pow(1-saturate(dot(v,n)),3); half3 color = lerp(deep*1.6+.015,_Glow.rgb*.85,saturate(fresnel*.85+.06)); color += lines*(1-far*.7)*(_Glow.rgb*.6+.12); return half4(color,saturate(.72+fresnel*.28));
            }
            ENDHLSL
        }
    }
}
