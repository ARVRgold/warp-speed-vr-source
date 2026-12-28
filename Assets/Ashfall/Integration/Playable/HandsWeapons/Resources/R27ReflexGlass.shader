Shader "Ashfall/R27ReflexGlass"
{
    // DOUBLETAP (hyper2) red-dot window: R23ReflexReticle's stereo bore dot on a pane that visibly reads as glass,
    // hardly any tint (0.4.1: the target must stay clear), a Fresnel rim at grazing angles and two soft reflection streaks that
    // slide across the pane as the eye moves. Mirrored in speedfine/hyper2.py glass_shade() for the offline renders.
    Properties { _AimTarget("Bore target", Vector) = (0,0,100,1) _Tint("Glass tint", Color) = (.40,.58,.70,.012) _Sheen("Reflection", Color) = (.85,.92,1,1) _Mark("Mark color",Color)=(1,.10,.04,1) _Form("Mark form",Float)=0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _AimTarget;half4 _Tint;half4 _Sheen;half4 _Mark;float _Form;
            CBUFFER_END
            #include "R41Reticle.hlsl"
            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 planeOrigin : TEXCOORD1;
                float3 planeNormal : TEXCOORD2;
                float3 planeRight : TEXCOORD4;
                float3 planeUp : TEXCOORD5;
                float2 uv : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Varyings Vert(Attributes input) {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS=TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS=TransformWorldToHClip(output.positionWS);
                output.planeOrigin=TransformObjectToWorld(float3(0,0,0));
                output.planeNormal=TransformObjectToWorldDir(float3(0,0,1));
                output.planeRight=TransformObjectToWorldDir(float3(1,0,0));
                output.planeUp=TransformObjectToWorldDir(float3(0,1,0));
                output.uv=input.positionOS.xy+.5;
                return output;
            }
            half4 Frag(Varyings input) : SV_Target {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 eye=GetCameraPositionWS();
                float3 ray=_AimTarget.xyz-eye;
                float divisor=dot(ray,input.planeNormal);
                half4 mark=half4(0,0,0,0);
                if(abs(divisor)>.00001){
                    float travel=dot(input.planeOrigin-eye,input.planeNormal)/divisor;
                    float3 projection=eye+ray*travel;
                    float3 off=(input.positionWS-projection)/max(.02,distance(projection,eye));
                    if(travel>0&&travel<1)mark=R41Mark(float2(dot(off,normalize(input.planeRight)),dot(off,normalize(input.planeUp))),_Mark.rgb,_Form,1);
                }
                float3 view=normalize(input.positionWS-eye);
                float3 viewOS=TransformWorldToObjectDir(view);
                float facing=abs(dot(view,input.planeNormal));
                float fresnel=pow(1-facing,4);
                float s=input.uv.x+.55*input.uv.y+.35*viewOS.x-.25*viewOS.y;
                float band=exp(-pow((s-.62)/.09,2))*.045+exp(-pow((s-.86)/.025,2))*.035;
                float alpha=clamp(_Tint.a+.2*fresnel+band,0,.6);
                float w=saturate((band+.2*fresnel)/max(alpha,1e-4));
                half3 glassRgb=lerp(_Tint.rgb,_Sheen.rgb,w);
                return half4(lerp(glassRgb,mark.rgb,mark.a),max(alpha,mark.a));
            }
            ENDHLSL
        }
    }
}
