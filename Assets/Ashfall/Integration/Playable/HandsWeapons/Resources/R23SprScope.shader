Shader "Ashfall/R23SprScope"
{
    Properties { _OpticalLeft("Source left optical view",2D)="black"{} _OpticalRight("Source right optical view",2D)="black"{} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_OpticalLeft); SAMPLER(sampler_OpticalLeft);
            TEXTURE2D(_OpticalRight); SAMPLER(sampler_OpticalRight);
            CBUFFER_START(UnityPerMaterial)
                float _Closed,_Magnification,_RoundAperture,_PackVignette,_ReticleAspect;
                float4 _CaptureRight,_CaptureUp,_CaptureForward;
                float4 _OpticRight,_OpticUp,_OpticForward,_ReticleCenter,_ReticleHalfExtent;
                float4 _TangentLeft,_TangentRight,_AimLeft,_AimRight;
                float4 _OpticalLeft_TexelSize,_OpticalRight_TexelSize;
            CBUFFER_END
            struct Attributes { float4 positionOS:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS:SV_POSITION;float3 positionWS:TEXCOORD0;float2 uv:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes input) {
                Varyings output;UNITY_SETUP_INSTANCE_ID(input);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS=TransformObjectToWorld(input.positionOS.xyz);output.positionCS=TransformWorldToHClip(output.positionWS);output.uv=input.uv;return output;
            }
            half4 Frag(Varyings input):SV_Target {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                int index=0;
                #if defined(USING_STEREO_MATRICES)
                    index=unity_StereoEyeIndex;
                #endif
                if(_RoundAperture>.5)clip(1-length(input.uv*2-1));
                if(_Closed>.5)return half4(.012,.016,.020,1);
                float3 eye=GetCameraPositionWS(),ray=input.positionWS-eye;
                float depth=dot(ray,_OpticForward.xyz);
                float2 angular=float2(dot(ray,_OpticRight.xyz),dot(ray,_OpticUp.xyz))/max(.0001,depth);
                float2 extent=index==1?_TangentRight.xy:_TangentLeft.xy;
                float3 virtualRay=_ReticleCenter.xyz-eye;
                float2 reticleAngle=float2(dot(virtualRay,_OpticRight.xyz),dot(virtualRay,_OpticUp.xyz))/max(.0001,dot(virtualRay,_OpticForward.xyz));
                float2 targetAngle=index==1?_AimRight.xy:_AimLeft.xy;
                float2 lookup=(angular-reticleAngle)/_Magnification+targetAngle;
                float3 direction=_OpticForward.xyz+lookup.x*_OpticRight.xyz+lookup.y*_OpticUp.xyz;
                float2 p=float2(dot(direction,_CaptureRight.xyz),dot(direction,_CaptureUp.xyz))/
                    (extent*max(.0001,dot(direction,_CaptureForward.xyz)));
                float2 uv=p*.5+.5;
                // Unity render targets can invert Y on top-origin graphics APIs.
                // Use the actual camera texture sign, not a guessed platform rotation.
                #if UNITY_UV_STARTS_AT_TOP
                    if((index==1?_OpticalRight_TexelSize.y:_OpticalLeft_TexelSize.y)<0)uv.y=1-uv.y;
                #endif
                half3 picture=index==1?SAMPLE_TEXTURE2D(_OpticalRight,sampler_OpticalRight,uv).rgb:SAMPLE_TEXTURE2D(_OpticalLeft,sampler_OpticalLeft,uv).rgb;
                if(depth<=0||any(abs(p)>1))picture=0;
                float planeDepth=dot(_ReticleCenter.xyz-eye,_OpticForward.xyz);
                float3 offset=eye+ray*(planeDepth/max(depth,.0001))-_ReticleCenter.xyz;
                float2 aim=float2(dot(offset,_OpticRight.xyz),dot(offset,_OpticUp.xyz))/_ReticleHalfExtent.xy;
                float radius=length(aim*float2(_ReticleAspect,1));
                // 0.4.1: thicker, with a dark rim: it stays on white walls and on the night sky.
                // 0.5.1: three posts that end before the middle, a hair to the dot, two marks below for far shots: nothing else in the game looks like it.
                float grain=max(fwidth(radius),.0015);float2 cross2=aim*float2(_ReticleAspect,1),side=abs(cross2);float hair=max(.0035,.7*grain),post=max(.0125,1.4*grain);
                float across=min(max(side.y-post,max(.24-side.x,side.x-.66)),max(side.y-hair,max(.055-side.x,side.x-.26))),down=min(max(side.x-post,max(.24+cross2.y,-.66-cross2.y)),max(side.x-hair,max(.055+cross2.y,-.26-cross2.y)));
                float steps=min(max(abs(cross2.y+.105)-hair,side.x-.030),max(abs(cross2.y+.165)-hair,side.x-.020));
                float stroke=min(min(min(across,down),steps),radius-max(.0115,1.6*grain));
                float mark=saturate(.5-stroke/grain),rim=saturate(.5-(stroke-max(.006,1.4*grain))/grain)*.8;
                float2 lensUv=input.uv*2-1;
                // Keep the spot centered on the eye's sight line and size it to the lens width.
                float vignetteRadius=radius/_ReticleAspect;
                float edge=_PackVignette>.5
                    ? 1-smoothstep(.78,1,vignetteRadius)
                    : 1-smoothstep(.82,1,max(abs(lensUv.x),abs(lensUv.y)));
                return half4(lerp(lerp(picture*edge,half3(.004,.004,.006),rim),half3(1,.07,.04),mark*edge),1);
            }
            ENDHLSL
        }
    }
}
