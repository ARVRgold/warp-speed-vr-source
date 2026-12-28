// Translation of frozen R6 scripts/awp_scope.gd angular compositor.
Shader "Ashfall/R24AwpScope" {
Properties { _OpticalView("Source shared binocular view",2D)="black"{} }
SubShader {Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Overlay-1" "RenderType"="Transparent"}
Pass { ZTest Always ZWrite Off Cull Off Blend One Zero
HLSLPROGRAM
#pragma target 3.5
#pragma vertex Vert
#pragma fragment Frag
#pragma multi_compile_instancing
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
TEXTURE2D(_OpticalView);SAMPLER(sampler_OpticalView);
CBUFFER_START(UnityPerMaterial)
float4 _OpticalView_TexelSize,_ViewRight,_AimForward,_AimRight,_AimUp;float _AngularScale,_HighZoom,_AnchorToAim;
CBUFFER_END
struct A {float4 positionOS:POSITION;UNITY_VERTEX_INPUT_INSTANCE_ID};
struct V {float4 positionCS:SV_POSITION;float2 clipXY:TEXCOORD0;UNITY_VERTEX_OUTPUT_STEREO};
V Vert(A a){V o;UNITY_SETUP_INSTANCE_ID(a);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.clipXY=a.positionOS.xy*2;o.positionCS=float4(o.clipXY,1,1);return o;}
// Monoline reticle numerals and multiplication sign, in aperture coordinates.
float Stroke(float2 p,float2 a,float2 b) {
 float2 d=b-a;
 return length(p-a-d*saturate(dot(p-a,d)/dot(d,d)));
}
float ZoomDigit(float2 p,int digit) {
 if(digit==1)return min(Stroke(p,float2(.14,.76),float2(.42,1)),Stroke(p,float2(.42,1),float2(.42,0)));
 float2 lt=float2(0,1),rt=float2(.57,1),lm=float2(0,.5),rm=float2(.57,.5),lb=float2(0,0),rb=float2(.57,0);
 float sharedStrokes=min(min(Stroke(p,lt,rt),Stroke(p,lm,rm)),min(Stroke(p,lm,lb),Stroke(p,lb,rb)));
 if(digit==2)return min(sharedStrokes,Stroke(p,rt,rm));
 return min(sharedStrokes,min(Stroke(p,lt,lm),Stroke(p,rm,rb)));
}
float LabelDistance(float2 p) {
 // Anchor both labels in the black area below and to the left of the aperture.
 p=(p-float2(_HighZoom>.5?-1.066:-1.023,-.705))/.119;
 float d=ZoomDigit(p,_HighZoom>.5?1:6);
 if(_HighZoom>.5){p.x-=.72;d=min(d,ZoomDigit(p,2));}
 p.x-=.82;
 return min(d,min(Stroke(p,float2(0,.21),float2(.46,.67)),Stroke(p,float2(0,.67),float2(.46,.21))));
}
half4 Frag(V i):SV_Target {
 UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
 // Unity's per-eye inverse projection already has an eye-centered origin;
 // unlike Godot combined-camera EYE_OFFSET, do not subtract the IPD twice.
 float4 unproject=mul(UNITY_MATRIX_I_P,float4(i.clipXY,1,1));
 float3 localRay=normalize(unproject.xyz/unproject.w);
 float2 aperture=localRay.xy/max(.0001,-localRay.z)/_AngularScale;
 float3 forward=normalize(mul((float3x3)UNITY_MATRIX_I_V,float3(0,0,-1)));
 float3 right=cross(float3(0,1,0),forward);
 if(dot(right,right)<.00001)right=_ViewRight.xyz-forward*dot(_ViewRight.xyz,forward);
 right=normalize(right);if(dot(right,_ViewRight.xyz)<0)right=-right;
 float3 up=normalize(cross(forward,right));
 float3 ray=normalize(mul((float3x3)UNITY_MATRIX_I_V,localRay));
 float2 p=float2(dot(ray,right),dot(ray,up))/max(.0001,dot(ray,forward))/_AngularScale;
 // In the gallery, project each eye's ray into the same frame as the optical camera.
 if(_AnchorToAim>.5){
  float depth=dot(ray,_AimForward.xyz);
  if(depth<=0)return half4(0,0,0,1);
  p=float2(dot(ray,_AimRight.xyz),dot(ray,_AimUp.xyz))/depth/_AngularScale;
  aperture=p;
 }
 float r=length(aperture);float2 uv=p*.5+.5;
 #if UNITY_UV_STARTS_AT_TOP
 if(_OpticalView_TexelSize.y<0)uv.y=1-uv.y;
 #endif
 if(r>=1){
  half label=0;
  if(aperture.x> -1.09 && aperture.x< -.80 && aperture.y> -.73 && aperture.y< -.56){ // -.84 cut the right of the 12x 'x'
   float d=LabelDistance(aperture),aa=max(fwidth(d),.006);
   label=1-smoothstep(.055-aa,.055+aa,d);
  }
  return half4(label,label,label,1);
 }
 half3 colour=SAMPLE_TEXTURE2D(_OpticalView,sampler_OpticalView,uv).rgb;
 float edge=1-smoothstep(.96,1,r);
 float crosshair=max(step(abs(p.y),.004)*step(abs(p.x),.90),step(abs(p.x),.004)*step(abs(p.y),.90));
 float outline=max(step(abs(p.y),.007)*step(abs(p.x),.904),step(abs(p.x),.007)*step(abs(p.y),.904));
 colour=lerp(colour*edge,half3(.72,.72,.72),outline*.68);
 colour=lerp(colour,half3(.002,.002,.002),crosshair);
 // 0.4.1: a red heart, so the middle is found at once on a white wall and in the dark.
 float2 q=abs(p);float a=max(q.x,q.y),b=min(q.x,q.y),grain=max(max(fwidth(p.x),fwidth(p.y)),.0006),mid=length(p)-max(.008,1.5*grain);
 float heart=min(max(b-max(.0045,.8*grain),max(.022-a,a-.085)),mid),outer=max(b-max(.0045,.8*grain),a-.09)-.004;
 colour=lerp(colour,half3(.003,.003,.004),saturate(.5-min(outer,mid-.005)/grain)*.85);
 colour=lerp(colour,half3(1,.08,.04),saturate(.5-heart/grain));
 return half4(colour,1);
}
ENDHLSL
}}
}
