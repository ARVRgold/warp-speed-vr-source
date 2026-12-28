// 0.4.1: a real gun on the wheel. The picture is cut out (color already multiplied by alpha); round it runs a line in the color of its rarity,
// so a dark gun stands off a dark wedge. Drawn only while the wheel is open.
Shader "Ashfall/R41WheelPicture"
{
    Properties { [NoScaleOffset] _IconTex ("Picture",2D) = "black" {} _Rim ("Color of the line",Color)=(1,1,1,1) _Wide ("Line in texels",Float)=3 _Lift ("Brightness",Float)=1.15 }
    SubShader
    {
        Tags { "Queue"="Overlay+102" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            ZTest Always ZWrite Off Cull Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata {float4 vertex:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct v2f {float4 vertex:SV_POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_OUTPUT_STEREO};
            sampler2D _IconTex;float4 _IconTex_TexelSize;half4 _Rim;float _Wide,_Lift;
            v2f vert(appdata v) {v2f o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.vertex=UnityObjectToClipPos(v.vertex);o.uv=v.uv;return o;}
            // The quad is a little larger than the picture, so the line has room at the edge; outside the picture there is nothing.
            half4 at(float2 uv){float2 q=abs(uv-.5);return tex2D(_IconTex,uv)*step(max(q.x,q.y),.5);}
            half4 frag(v2f i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);float2 s=_IconTex_TexelSize.xy*_Wide,d=s*.7071;half4 c=at(i.uv);
                half a=max(max(max(at(i.uv+float2(s.x,0)).a,at(i.uv-float2(s.x,0)).a),max(at(i.uv+float2(0,s.y)).a,at(i.uv-float2(0,s.y)).a)),max(max(at(i.uv+d).a,at(i.uv-d).a),max(at(i.uv+float2(d.x,-d.y)).a,at(i.uv+float2(-d.x,d.y)).a)));
                a=smoothstep(.15,.75,a)*_Rim.a;return half4(c.rgb*_Lift+_Rim.rgb*a*(1-c.a),max(a,c.a));
            }
            ENDHLSL
        }
    }
}
