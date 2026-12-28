Shader "Ashfall/R26ZoneVignette"
{
    Properties { _VignetteAlpha("Center and edge opacity",Vector)=(.14,.54,1,0) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Overlay+48" }
        Pass
        {
            Cull Off ZWrite Off ZTest Always Blend SrcAlpha OneMinusSrcAlpha

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "R26ZoneTint.cginc"
            half4 _VignetteAlpha;

            struct Attributes { float4 position : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings
            {
                float4 position : SV_POSITION;
                half2 eyePosition : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes input)
            {
                Varyings output=(Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                // The viewport and stereo slice are selected by Unity for each eye.
                output.eyePosition=input.position.xy*2;
                output.position=float4(output.eyePosition,0.5,1);
                return output;
            }
            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half2 radial=input.eyePosition;
                #if defined(USING_STEREO_MATRICES)
                // Each eye covers half of the binocular field. Keep nasal edges clear.
                if (_VignetteAlpha.z > .5)
                {
                    half temporalX=radial.x*(unity_StereoEyeIndex==0 ? -1 : 1);
                    radial.x=max(0,temporalX);
                    radial.y*=smoothstep(-.85,.15,temporalX);
                }
                #endif
                half edge=smoothstep(.15,1.15,dot(radial,radial));
                return half4(ZoneTintRgb,saturate(_VignetteAlpha.x+_VignetteAlpha.y*edge));
            }
            ENDHLSL
        }
    }
}
