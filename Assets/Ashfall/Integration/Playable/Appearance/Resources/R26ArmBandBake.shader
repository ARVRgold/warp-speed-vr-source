// AVATAR-ARMS (r23b): unrolls a source sleeve about its fitted axis into the joint band's atlas.
// Vertex positions are already (angle, along, depth); the outermost surface wins the depth test.
// _Mode 1 re-expresses the sleeve's tangent-space normal in the band's (around, along, outward) frame.
Shader "Hidden/Ashfall/R26ArmBandBake"
{
    Properties { _MainTex("Source map",2D)="white"{} _Mode("Normal map",Float)=0 _Mask("Channel mask",Float)=15 }
    SubShader
    {
        Pass
        {
            Cull Off ZWrite On ZTest LEqual ColorMask [_Mask]
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex);SAMPLER(sampler_MainTex);
            float4 _MainTex_ST;float _Mode;float4x4 _R26BandBakeMatrix;
            struct A {float3 position:POSITION;float2 uv:TEXCOORD0;float3 normal:NORMAL;float4 tangent:TANGENT;float3 bitangent:TEXCOORD1;};
            struct V {float4 position:SV_POSITION;float2 uv:TEXCOORD0;float3 normal:TEXCOORD1;float3 tangent:TEXCOORD2;float3 bitangent:TEXCOORD3;};
            V Vert(A a)
            {
                V v;v.position=mul(_R26BandBakeMatrix,float4(a.position,1));v.uv=a.uv*_MainTex_ST.xy+_MainTex_ST.zw;
                v.normal=a.normal;v.tangent=a.tangent.xyz;v.bitangent=a.bitangent;return v;
            }
            half4 Frag(V v):SV_Target
            {
                half4 c=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,v.uv);
                if(_Mode>.5){float3 n=UnpackNormal(c);n=normalize(n.x*v.tangent+n.y*v.bitangent+n.z*v.normal);c=half4(n*.5+.5,1);}
                return c;
            }
            ENDHLSL
        }
    }
}
