Shader "Ashfall/R27MuzzleFlash"
{
    // 1.0.4 muzzle flash: a face-on star burst plus a forward flame cone and four
    // diagonal prongs. The cone and prongs are axial billboards, so they keep their
    // width from any view; the star covers the view straight down the barrel.
    Properties
    {
        _Fade("Fade", Float) = 1
        _Spikes("Star spikes", Float) = 5
        _Heat("Heat", Float) = 1
        _LineLength("Tracer line length (m)", Float) = 1.6
        _Tint("Tracer hue", Color) = (1, .66, .14, 1)
    }
    SubShader
    {
        Tags { "Queue"="Transparent+25" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            ZTest LEqual
            ZWrite Off
            Cull Off
            Blend SrcAlpha One

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"

            float _Fade, _Spikes, _Heat, _LineLength;
            half4 _Tint; // Warp Speed 0.1.0: the gun's tracer hue, so flash, prongs, jet and spike match its tracer

            struct Attributes
            {
                float4 position : POSITION;
                float3 normal : NORMAL;
                float4 uv : TEXCOORD0; // x along/star u, y side/star v, z part, w half width
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 position : SV_POSITION;
                float3 uv : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 world = mul(unity_ObjectToWorld, float4(input.position.xyz, 1)).xyz;
                bool isLine = input.uv.z > 3.5;
                if (isLine)
                {
                    // Tracer-like line in world metres, whatever the per-gun flash scale.
                    float3 origin = mul(unity_ObjectToWorld, float4(input.position.xy, input.position.z, 1)).xyz;
                    float3 along = normalize(mul((float3x3)unity_ObjectToWorld, float3(0, 0, 1)));
                    world = origin + along * (input.uv.x * _LineLength);
                }
                if (abs(input.uv.z - 2) > .5)
                {
                    float3 eye = _WorldSpaceCameraPos;
                    #if defined(USING_STEREO_MATRICES)
                    eye = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                    #endif
                    float3 axis = normalize(mul((float3x3)unity_ObjectToWorld, input.normal));
                    float3 toEye = eye - world;
                    float3 side = cross(axis, toEye);
                    float len = length(side);
                    side = len > 1e-5 ? side / len : normalize(cross(axis, abs(axis.y) < .9 ? float3(0, 1, 0) : float3(1, 0, 0)));
                    float scale = length(mul((float3x3)unity_ObjectToWorld, float3(1, 0, 0)));
                    // The line keeps the Classic tracer's width (max(3 mm, 2.5 mm per metre of distance)).
                    float halfWidth = isLine ? max(.0015, length(toEye) * .00125) : input.uv.w * scale;
                    world += side * input.uv.y * halfWidth;
                }
                output.position = mul(UNITY_MATRIX_VP, float4(world, 1));
                output.uv = input.uv.xyz;
                return output;
            }

            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                const half3 white = half3(4.2, 4.0, 3.6);
                half3 hue = _Tint.rgb;
                half3 ember = hue * 2.6;
                half3 flame = hue * 3.2 + .2;
                half3 spikeHue = hue * 2.8;
                half3 color;
                half alpha;
                if (input.uv.z > 3.5)
                {
                    // Thin tracer line one metre past the jet; fades out over its last stretch.
                    half along = saturate(input.uv.x);
                    half across = abs(input.uv.y);
                    half core = 1 - smoothstep(.35, 1, across);
                    color = spikeHue;
                    alpha = core * (1 - smoothstep(.55, 1, along)) * .95;
                }
                else if (input.uv.z > 2.5)
                {
                    // Forward jet in the Classic tracer's colour: bridges the muzzle into the first dash.
                    half along = saturate(input.uv.x);
                    half across = abs(input.uv.y);
                    half core = 1 - smoothstep(.15, 1, across);
                    color = lerp(spikeHue, white, (1 - smoothstep(0, .4, across)) * (1 - along) * .6);
                    alpha = core * pow(1 - along, 1.3) * smoothstep(0, .04, along) * .95;
                }
                else if (input.uv.z < 1.5)
                {
                    half along = saturate(input.uv.x);
                    half across = abs(input.uv.y);
                    half width = smoothstep(0, .16, along) * pow(saturate(1 - along), .75);
                    half body = 1 - smoothstep(width * .45, width + .001, across);
                    half core = (1 - smoothstep(0, width * .42 + .001, across)) * (1 - along);
                    bool prong = input.uv.z > .5;
                    color = lerp(prong ? ember : flame, white, saturate(core * (prong ? .55 : 1.1) * _Heat));
                    alpha = body * (1 - along * .45) * (prong ? .8 : 1);
                }
                else
                {
                    float2 p = input.uv.xy;
                    half r = length(p);
                    half angle = atan2(p.y, p.x);
                    half spike = pow(abs(cos(angle * _Spikes * .5)), 7);
                    half reach = lerp(.24, 1, spike);
                    half star = 1 - smoothstep(reach * .45, reach, r);
                    half core = 1 - smoothstep(0, .3, r);
                    half halo = pow(saturate(1 - r), 3) * .35;
                    color = lerp(flame, white, saturate(core * 1.3 * _Heat));
                    alpha = saturate(star + halo);
                }
                return half4(color, saturate(alpha * _Fade));
            }
            ENDHLSL
        }
    }
}
