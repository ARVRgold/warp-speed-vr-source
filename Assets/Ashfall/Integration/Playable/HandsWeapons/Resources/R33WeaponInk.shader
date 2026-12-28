// Warp Speed 0.4.0: the weapons that come from THE PIT keep its look in the shooter: painted skin, two-tone cartoon light, a rim,
// a hard shine and an ink outline (same arithmetic as Speed/PitFoe, without bones). The light is the map's own: ambient plus main light.
// Vertex color: R baked shade, G glow, B outline width (128 = normal). _BaseColor is the pickup dimming, _Color the stagger dimming.
Shader "Ashfall/R33WeaponInk" {
 Properties { _BaseColor("Tint",Color)=(1,1,1,1) _Color("Stagger tint",Color)=(1,1,1,1) _BaseMap("Skin (RGB) shine (A)",2D)="white"{} }
 SubShader { Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 HLSLINCLUDE
 #pragma target 3.5
 #pragma multi_compile_instancing
 #pragma multi_compile_fog
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_BaseMap);SAMPLER(sampler_BaseMap);
 CBUFFER_START(UnityPerMaterial)
 half4 _BaseColor,_Color;float4 _BaseMap_ST;
 CBUFFER_END
 struct Vertex {float3 p:POSITION;float3 n:NORMAL;half4 c:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
 ENDHLSL
 Pass { Name "ForwardLit" Tags {"LightMode"="UniversalForward"} Cull Back
 HLSLPROGRAM
 #pragma vertex Vert
 #pragma fragment Frag
 #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
 struct Pixel {float4 p:SV_POSITION;float3 n:TEXCOORD0;float3 w:TEXCOORD1;float2 uv:TEXCOORD2;half3 c:TEXCOORD3;UNITY_VERTEX_OUTPUT_STEREO};
 Pixel Vert(Vertex i){Pixel o;UNITY_SETUP_INSTANCE_ID(i);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.w=TransformObjectToWorld(i.p);o.p=TransformWorldToHClip(o.w);o.n=TransformObjectToWorldNormal(i.n);o.uv=i.uv;o.c=half3(i.c.rg,ComputeFogFactor(o.p.z));return o;}
 half4 Frag(Pixel i):SV_Target
 {
  UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
  half4 skin=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv);skin.rgb*=_BaseColor.rgb*_Color.rgb;float3 n=normalize(i.n),v=normalize(GetCameraPositionWS()-i.w);
  // The bright side is always above and a little behind the viewer's left shoulder, so a face reads in every pose.
  float3 flat=normalize(float3(v.x,0,v.z)+1e-4),side=float3(flat.z,0,-flat.x),l=normalize(float3(0,.86,0)+flat*.40+side*.30);
  Light sun=GetMainLight(TransformWorldToShadowCoord(i.w));half3 room=SampleSH(float3(0,1,0))*.6h+SampleSH(-v*float3(1,0,1)+float3(0,.2,0))*.4h+sun.color*(.62h*lerp(.35h,1.h,sun.shadowAttenuation));
  half most=max(room.r,max(room.g,room.b));room*=clamp(most,.34h,1.12h)/max(most,1e-3h);room=lerp(dot(room,half3(.3h,.59h,.11h)).xxx,room,.65h);
  half band=smoothstep(.46h,.54h,(dot(n,l)*.5h+.5h)*i.c.x);
  half3 base=skin.rgb*room*lerp(half3(.42h*.85h,.42h*.80h,.42h*1.10h),half3(1,1,1),band);
  half rim=smoothstep(.62h,.80h,1.h-saturate(dot(n,v)))*band*.35h*(.25h+.75h*saturate(dot(skin.rgb,.33h)*2.4h)),shine=skin.a*smoothstep(.92h,.95h,dot(n,normalize(l+v)))*.8h*dot(_BaseColor.rgb*_Color.rgb,.333h);
  half3 color=lerp(base+(rim+shine)*room,skin.rgb*1.15h,i.c.y);return half4(MixFog(color,i.c.z),1);
 }
 ENDHLSL }
 Pass { Name "Ink" Tags {"LightMode"="SRPDefaultUnlit"} Cull Front
 HLSLPROGRAM
 #pragma vertex Vert
 #pragma fragment Frag
 struct Pixel {float4 p:SV_POSITION;float2 uv:TEXCOORD0;half fog:TEXCOORD1;UNITY_VERTEX_OUTPUT_STEREO};
 Pixel Vert(Vertex i)
 {
  Pixel o;UNITY_SETUP_INSTANCE_ID(i);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);float3 w=TransformObjectToWorld(i.p),n=SafeNormalize(TransformObjectToWorldNormal(i.n));float d=distance(GetCameraPositionWS(),w);
  w+=n*.012*i.c.b*1.992*clamp(d*.22,.16,3.2);o.p=TransformWorldToHClip(w);o.uv=i.uv;o.fog=ComputeFogFactor(o.p.z);return o;
 }
 half4 Frag(Pixel i):SV_Target {UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);return half4(MixFog(SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb*_BaseColor.rgb*.10h,i.fog),1);}
 ENDHLSL }
 Pass { Name "DepthOnly" Tags {"LightMode"="DepthOnly"} ZWrite On ColorMask R Cull Back
 HLSLPROGRAM
 #pragma vertex Vert
 #pragma fragment Frag
 struct Pixel {float4 p:SV_POSITION;UNITY_VERTEX_OUTPUT_STEREO};
 Pixel Vert(Vertex i){Pixel o;UNITY_SETUP_INSTANCE_ID(i);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.p=TransformObjectToHClip(i.p);return o;}
 half4 Frag(Pixel i):SV_Target {UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);return i.p.z;}
 ENDHLSL }
 }
}
