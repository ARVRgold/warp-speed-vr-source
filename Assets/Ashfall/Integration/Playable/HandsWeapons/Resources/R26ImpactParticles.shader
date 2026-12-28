Shader "Ashfall/R26ImpactParticles"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" "DisableBatching"="True" }
        Pass
        {
            Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float3 position:POSITION;
                float3 velocity:TEXCOORD1;
                half4 color:COLOR;
                float3 shape:TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 positionCS:SV_POSITION;
                half4 color:COLOR;
                half3 shape:TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 facing=normalize(GetCameraPositionWS()-input.position);
                float3 localUp=mul((float3x3)UNITY_MATRIX_I_V,float3(0,1,0));
                float3 projected=input.velocity-facing*dot(input.velocity,facing);
                localUp=localUp-facing*dot(localUp,facing);
                if(input.shape.z<.5 && dot(projected,projected)>.0001)localUp=projected;
                if(dot(localUp,localUp)<.0001)localUp=cross(facing,mul((float3x3)UNITY_MATRIX_I_V,float3(1,0,0)));
                if(input.shape.z>1.5)
                {
                    facing=input.velocity;
                    localUp=abs(facing.y)>.95?float3(1,0,0):float3(0,1,0);
                    localUp-=facing*dot(localUp,facing);
                }
                float3 up=normalize(localUp);
                float3 right=cross(up,facing);
                output.positionCS=TransformWorldToHClip(input.position+right*input.shape.x+up*input.shape.y);
                output.color=input.color;
                output.shape=half3(sign(input.shape.xy),input.shape.z);
                return output;
            }

            half4 Frag(Varyings input):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half2 uv=input.shape.xy;
                half dust=saturate(1-dot(uv,uv));
                half chip=saturate((1-abs(uv.x)-abs(uv.y)*.55h)*5);
                half4 color=input.color;
                half wound=saturate((1-dot(uv*half2(1,1.16h),uv*half2(1,1.16h)))*2.8h);
                color.a*=input.shape.z>1.5h?wound:lerp(chip,dust*dust,input.shape.z);
                return color;
            }
            ENDHLSL
        }
    }
}
