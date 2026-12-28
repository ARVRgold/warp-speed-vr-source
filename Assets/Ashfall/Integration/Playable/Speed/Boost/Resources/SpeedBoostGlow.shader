// SPEED boost infrastructure shader: unlit vertex colour with an optional travelling pulse.
// uv.y is the pulse weight (0 = steady), uv.x is the pulse phase, so pad chevrons and ring
// markers animate on the GPU with one draw per object. Same include/stereo pattern as
// Ashfall/R23VrUi, which already renders on Quest Vulkan and Linux OpenGL.
Shader "Ashfall/Speed Boost Glow"
{
    Properties
    {
        _Color ("Tint", Color) = (1,1,1,1)
        _PulseAmp ("Pulse amplitude", Float) = 0
        _PulseSpeed ("Pulse speed", Float) = 6
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest ("Depth test", Float) = 4
        [Enum(Off,0,On,1)] _ZWrite ("Depth write", Float) = 1
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 0
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend ("Source blend", Float) = 5
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend ("Destination blend", Float) = 10
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            ZTest [_ZTest] ZWrite [_ZWrite] Cull [_Cull] Blend [_SrcBlend] [_DstBlend]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 vertex:SV_POSITION; float4 color:COLOR; UNITY_VERTEX_OUTPUT_STEREO };
            float4 _Color; float _PulseAmp; float _PulseSpeed;
            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.vertex = UnityObjectToClipPos(v.vertex);
                float pulse = 1 + _PulseAmp * v.uv.y * (0.5 + 0.5 * sin(_Time.y * _PulseSpeed - v.uv.x));
                o.color = v.color * _Color;
                o.color.rgb *= pulse;
                return o;
            }
            half4 frag(v2f i):SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return i.color; }
            ENDHLSL
        }
    }
}
