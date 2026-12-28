Shader "Speed/PitCrowd"
{
    // THE CROWD (PitCrowd.cs): up to 36 fans in one drawing call. Far ones (PIT_FAR) stand in eight baked poses per step, read from a picture; near ones have bones, all bones of all of them in one list.
    // The same painted skin, light, rim and ink as PitFoe.shader, so nothing changes when a fan comes near. Vertex color: R shade, G glow, B outline width, A wobble.
    Properties { _Skin ("Skin", 2D) = "white" {} _Pose ("Pose", 2D) = "black" {} _PoseN ("Pose normals", 2D) = "gray" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #pragma multi_compile _ PIT_FAR
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Assets/Ashfall/Integration/Playable/Speed/Pit/Resources/PitWater.hlsl"
        TEXTURE2D(_Skin); SAMPLER(sampler_Skin);
        #if defined(PIT_FAR)
        TEXTURE2D(_Pose); TEXTURE2D(_PoseN);
        float4 _Slots[180]; // five rows a fan: three of its place, light and flash, pose
        float4 _Kit;        // x corners in a pose, y width of the picture
        struct Vertex { float3 p:POSITION; float4 c:COLOR; float2 uv:TEXCOORD0; float2 who:TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
        int3 Place(int pose, int corner) { int i = pose*(int)_Kit.x+corner, w = (int)_Kit.y; return int3(i%w,i/w,0); }
        void Stand(Vertex i, out float3 w, out float3 n, out float4 light)
        {
            int slot = (int)round(i.who.y)*5, corner = (int)round(i.who.x); float4 at = _Slots[slot+4]; light = _Slots[slot+3];
            int k = min((int)at.x,7), next = at.z > .5 ? (k+1)%8 : min(k+1,7), set = (int)round(at.y)*8;
            float3 p = lerp(_Pose.Load(Place(set+k,corner)).xyz,_Pose.Load(Place(set+next,corner)).xyz,frac(at.x)); float3 m = _PoseN.Load(Place(set+k,corner)).xyz*2-1;
            float4 q = float4(p,1); w = float3(dot(_Slots[slot],q),dot(_Slots[slot+1],q),dot(_Slots[slot+2],q)); n = float3(dot(_Slots[slot].xyz,m),dot(_Slots[slot+1].xyz,m),dot(_Slots[slot+2].xyz,m));
        }
        #else
        float4 _Bones[768]; float4 _Root[24], _SeatLight[8]; float _Each; // bones of one fan; all lists together under 1024 rows: more a desktop GL does not take
        struct Vertex { float3 p:POSITION; float3 n:NORMAL; float4 c:COLOR; float2 uv:TEXCOORD0; float4 bone:TEXCOORD1; float4 weight:TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
        void Stand(Vertex i, out float3 w, out float3 n, out float4 light)
        {
            int4 b = (int4)round(i.bone*255); int seat = b.x/(int)_Each; light = _SeatLight[seat]; b *= 3; seat *= 3; float4 k = i.weight/max(dot(i.weight,1),1e-4);
            float4 x = _Bones[b.x]*k.x, y = _Bones[b.x+1]*k.x, z = _Bones[b.x+2]*k.x;
            x += _Bones[b.y]*k.y; y += _Bones[b.y+1]*k.y; z += _Bones[b.y+2]*k.y;
            x += _Bones[b.z]*k.z; y += _Bones[b.z+1]*k.z; z += _Bones[b.z+2]*k.z;
            x += _Bones[b.w]*k.w; y += _Bones[b.w+1]*k.w; z += _Bones[b.w+2]*k.w;
            float4 q = float4(i.p,1); q = float4(dot(x,q),dot(y,q),dot(z,q),1); float3 m = float3(dot(x.xyz,i.n),dot(y.xyz,i.n),dot(z.xyz,i.n));
            w = float3(dot(_Root[seat],q),dot(_Root[seat+1],q),dot(_Root[seat+2],q)); n = float3(dot(_Root[seat].xyz,m),dot(_Root[seat+1].xyz,m),dot(_Root[seat+2].xyz,m));
        }
        #endif
        ENDHLSL
        Pass
        {
            Name "Body" Tags { "LightMode"="UniversalForward" } Cull Back
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct Pixel { float4 p:SV_POSITION; float3 n:TEXCOORD0; float3 v:TEXCOORD1; float2 uv:TEXCOORD2; float2 c:TEXCOORD3; nointerpolation float4 light:TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
            Pixel vert(Vertex i)
            {
                Pixel o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 w, n; Stand(i,w,n,o.light); o.p = TransformWorldToHClip(w); o.n = n; o.v = GetCameraPositionWS()-w; o.uv = i.uv; o.c = i.c.rg; return o;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half4 skin = SAMPLE_TEXTURE2D(_Skin,sampler_Skin,i.uv); float3 n = normalize(i.n), v = normalize(i.v);
                float3 flat = normalize(float3(v.x,0,v.z)+1e-4), side = float3(flat.z,0,-flat.x); float3 l = normalize(float3(0,.86,0)+flat*.40+side*.30);
                half band = smoothstep(.46,.54,(dot(n,l)*.5+.5)*i.c.x);
                half3 room = i.light.rgb, base = skin.rgb*room*lerp(half3(.42*.85,.42*.80,.42*1.10),half3(1,1,1),band);
                half rim = smoothstep(.62,.80,1-saturate(dot(n,v)))*band*.35*(.25+.75*saturate(dot(skin.rgb,.33)*2.4)), shine = skin.a*smoothstep(.92,.95,dot(n,normalize(l+v)))*.8;
                half3 color = lerp(base+rim*room+shine*room,skin.rgb*1.15,i.c.y); color = lerp(color,half3(1,1,1),i.light.w*.85); return half4(PitWet(color,GetCameraPositionWS()-i.v,n),1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "Ink" Tags { "LightMode"="SRPDefaultUnlit" } Cull Front
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct Pixel { float4 p:SV_POSITION; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; nointerpolation half flash:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            Pixel vert(Vertex i)
            {
                Pixel o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 w, n; float4 light; Stand(i,w,n,light); n = SafeNormalize(n); float d = distance(GetCameraPositionWS(),w);
                w += n*.012*i.c.b*1.992*clamp(d*.22,.35,3.2); o.p = TransformWorldToHClip(w); o.uv = i.uv; o.w = w; o.flash = light.w; return o;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 skin = SAMPLE_TEXTURE2D(_Skin,sampler_Skin,i.uv).rgb; return half4(PitWet(lerp(skin*.10,half3(1,1,1),i.flash*.3),i.w,float3(0,-1,0)),1);
            }
            ENDHLSL
        }
    }
}
