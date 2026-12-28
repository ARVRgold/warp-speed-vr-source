Shader "Speed/PitFoe"
{
    // Foes, props and tools of THE PIT: painted skin, two-tone cartoon light, a rim, a hard shine and an ink outline.
    // The bones arrive as rows of 3x4 matrices per renderer (PitRig); vertex color: R shade, G glow, B outline width, A wobble.
    Properties { _Skin ("Skin", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        TEXTURE2D(_Skin); SAMPLER(sampler_Skin);
        float4 _Bones[144];
        float4 _Light, _Fx, _Lag, _Tint, _Wear; // light rgb and glow; flash, freeze, burn, swell; lag of loose parts and time; tint
        struct Vertex { float3 p:POSITION; float3 n:NORMAL; float4 c:COLOR; float2 uv:TEXCOORD0; float4 bone:TEXCOORD1; float4 weight:TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
        void Skin(Vertex i, out float3 p, out float3 n)
        {
            int4 b = (int4)round(i.bone*255)*3; float4 w = i.weight/max(dot(i.weight,1),1e-4);
            float4 x = _Bones[b.x]*w.x, y = _Bones[b.x+1]*w.x, z = _Bones[b.x+2]*w.x;
            x += _Bones[b.y]*w.y; y += _Bones[b.y+1]*w.y; z += _Bones[b.y+2]*w.y;
            x += _Bones[b.z]*w.z; y += _Bones[b.z+1]*w.z; z += _Bones[b.z+2]*w.z;
            x += _Bones[b.w]*w.w; y += _Bones[b.w+1]*w.w; z += _Bones[b.w+2]*w.w;
            float4 q = float4(i.p+i.n*(_Fx.w-1)*.12,1); p = float3(dot(x,q),dot(y,q),dot(z,q)); n = float3(dot(x.xyz,i.n),dot(y.xyz,i.n),dot(z.xyz,i.n));
            p += (_Lag.xyz + sin(_Lag.w*5+p.y*4+p.x*3)*float3(.012,0,.012))*i.c.a;
        }
        #include "Assets/Ashfall/Integration/Playable/Speed/Pit/Resources/PitWater.hlsl"
        ENDHLSL
        Pass
        {
            Name "Body" Tags { "LightMode"="UniversalForward" } Cull Back
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct Pixel { float4 p:SV_POSITION; float3 n:TEXCOORD0; float3 v:TEXCOORD1; float2 uv:TEXCOORD2; float2 c:TEXCOORD3; float3 o:TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
            float rag(float3 p) { float3 i = floor(p), f = p-i; f *= f*(3-2*f); float4 a = i.x+i.y*57+i.z*113+float4(0,57,113,170); float4 u = frac(sin(a)*43758.5), v = frac(sin(a+1)*43758.5); float4 m = lerp(u,v,f.x); float2 q = lerp(m.xz,m.yw,f.y); return lerp(q.x,q.y,f.z); }
            Pixel vert(Vertex i)
            {
                Pixel o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p, n; Skin(i,p,n); float3 w = TransformObjectToWorld(p); o.p = TransformWorldToHClip(w); o.n = TransformObjectToWorldNormal(n,false); o.v = GetCameraPositionWS()-w; o.uv = i.uv; o.c = i.c.rg; o.o = i.p*_Wear.y; return o;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half4 skin = SAMPLE_TEXTURE2D(_Skin,sampler_Skin,i.uv); skin.rgb *= _Tint.rgb; float3 n = normalize(i.n), v = normalize(i.v);
                // Light from above, a little behind the viewer's left shoulder: always a lit side and a shade side.
                float3 flat = normalize(float3(v.x,0,v.z)+1e-4), side = float3(flat.z,0,-flat.x); float3 l = normalize(float3(0,.86,0)+flat*.40+side*.30);
                half band = smoothstep(.46,.54,(dot(n,l)*.5+.5)*i.c.x);
                half3 room = _Light.rgb, base = skin.rgb*room*lerp(half3(.42*.85,.42*.80,.42*1.10),half3(1,1,1),band);
                half rim = smoothstep(.62,.80,1-saturate(dot(n,v)))*band*.35*(.25+.75*saturate(dot(skin.rgb,.33)*2.4)), shine = skin.a*smoothstep(.92,.95,dot(n,normalize(l+v)))*.8;
                half3 color = lerp(base+rim*room+shine*room,skin.rgb*1.15*_Light.w,i.c.y);
                half ice = _Fx.y; color = lerp(color,half3(.55,.85,1)*(.45+.55*band)*(dot(skin.rgb,.33)+.5),ice*.75); color += half3(1,.35,.05)*_Fx.z*(.35+.35*sin(_Lag.w*21+i.v.y*9));
                // Bulletproof (PitFoe.Clad): comic chrome. What the skin mirrors: a pale sky, a dark line for the horizon, a blue floor; the drawing stays readable through it.
                half steel = 1-_Tint.w, up = reflect(-v,n).y; half3 sky = lerp(half3(.90,.97,1.05),half3(.22,.44,.80),smoothstep(.10,.85,up)), ground = lerp(half3(.05,.09,.20),half3(.42,.56,.78),smoothstep(.02,.75,-up));
                color = lerp(color,lerp(ground,sky,smoothstep(-.03,.05,up))*(.40+.95*dot(skin.rgb,.33))*(.55+.45*room)*lerp(.72,1,band)+shine,steel*.86);
                // How badly it is hurt (PitFoe.Worn): the skin tears open in ragged holes with an ink rim, and something hot shows behind it. More and wider ones the less is left.
                if (_Wear.x > .004)
                {
                    float tear = rag(i.o+sin(i.o.yzx*3.1)*.32)*.8+rag(i.o*2.9)*.2-(.87-_Wear.x*.42); half hot = smoothstep(.0,.16,tear), beat = .8+.2*sin(_Lag.w*6+i.o.y*3); half3 fire = lerp(half3(.75,.05,.16),half3(1,.78,.22),hot)*beat;
                    color = lerp(color,half3(.05,.02,.07),smoothstep(-.050,-.030,tear)); color = lerp(color,fire*1.15,smoothstep(.0,.014,tear));
                }
                color = lerp(color,half3(1,1,1),_Fx.x*.85); return half4(PitWet(color,GetCameraPositionWS()-i.v,n),1);
            }
            ENDHLSL
        }
        Pass
        {
            // The ink: the same hull a little bigger, seen from inside. Its width grows with distance, so it stays a pen line.
            Name "Ink" Tags { "LightMode"="SRPDefaultUnlit" } Cull Front
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct Pixel { float4 p:SV_POSITION; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Pixel vert(Vertex i)
            {
                Pixel o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p, n; Skin(i,p,n); float3 w = TransformObjectToWorld(p); n = SafeNormalize(TransformObjectToWorldNormal(n,false)); float d = distance(GetCameraPositionWS(),w);
                w += n*.012*i.c.b*1.992*clamp(d*.22,.35,3.2); o.p = TransformWorldToHClip(w); o.uv = i.uv; o.w = w; return o;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 skin = SAMPLE_TEXTURE2D(_Skin,sampler_Skin,i.uv).rgb*_Tint.rgb; return half4(PitWet(lerp(skin*.10,half3(1,1,1),_Fx.x*.3)+half3(.02,.12,.18)*_Fx.y,i.w,float3(0,-1,0)),1);
            }
            ENDHLSL
        }
    }
}
