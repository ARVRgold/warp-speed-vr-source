// The heads of the presses of HOT WAX: platen, teeth, ram and the fire they squeeze. One mesh, one draw call; the script sends how high
// each head is and how hot it is between the jaws. Light and paint are in the vertices, the scratches come from the map's trim sheet.
//   uv0 = trim sheet (fire: height); uv1 = press, moves with the head, is fire, how much of the fire's light it catches; uv2 = color
Shader "Ashfall/Speed Plant Heads"
{
    Properties { _Trim ("Map trim sheet", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" "IgnoreProjector"="True" }
        Pass
        {
            Cull Back ZWrite On ZTest LEqual
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 part:TEXCOORD1; float4 paint:TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; half4 paint:TEXCOORD1; half4 glow:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _Trim; float4 _Head[8];      // height of the platen, fire, flash of the squeeze, seconds since it shut

            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float4 head = _Head[(int)v.part.x]; float3 p = v.vertex.xyz; p.y += v.part.y * head.x;
                o.pos = UnityObjectToClipPos(float4(p, 1)); o.uv = v.uv; o.paint = half4(v.paint.rgb, v.part.z);
                o.glow = half4(half3(1, .42, .12) * v.part.w * (head.y * .55 + head.z * .8), head.y); if (v.part.z > .5) o.glow = half4(head.z, 0, 0, head.y); return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 paint = tex2D(_Trim, i.uv).rgb * i.paint.rgb + i.glow.rgb * tex2D(_Trim, i.uv).g;
                half wax = tex2D(_Trim, float2(i.uv.x * 1.7, .03 + i.uv.y * .05)).g;      // molten wax that hangs in strings; it cools to red, not to gray
                half3 fire = lerp(half3(1, .72, .30), half3(1, .32, .07), saturate(i.uv.y + (wax - .5) * .5)); fire = lerp(half3(.62, .13, .03), fire, smoothstep(.42, .90, i.glow.a)) * (.86 + .28 * wax) + half3(1, .82, .5) * i.glow.r;
                return half4(i.paint.a > .5 ? fire : paint, 1);
            }
            ENDHLSL
        }
    }
}
