// The records on the conveyor of HOT WAX: one mesh, one draw call. What a record looks like depends on where it hangs: glowing from
// the press, cooling to black, bare metal through the plating room, a label, a sleeve. Vinyl shines where the light crosses its grooves
// at a right angle, which draws the narrow bow tie that turns as you move past.
//   vertex = place on the disc (-1 to 1), z = part (0 disc, 1 sleeve, 2 hook); uv0 = record, wedge angle, face (+1 / -1), sleeve number
Shader "Ashfall/Speed Plant Records"
{
    Properties { _Sleeves ("Map picture sheet", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" "IgnoreProjector"="True" }
        Pass
        {
            Cull Off ZWrite On ZTest LEqual
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "SpeedPlant.cginc"
            struct appdata { float4 vertex:POSITION; float4 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos:SV_POSITION; float4 uv:TEXCOORD0; half4 light:TEXCOORD1; half4 state:TEXCOORD2; float4 shine:TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _Sleeves; float4 _Covers[8];

            float3 LightOn(float at, float row) { return tex2Dlod(_RailLight, float4(at / _RailSize.y, (row + .5) * .25, 0, 0)).rgb * 1.275; }

            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                Hang h = HangAt(v.uv.x); float R = _Ride.w, drop = _RailSize.w; float2 p = v.vertex.xy; float part = v.vertex.z, r = Rand(v.uv.x + 7);
                float on = smoothstep(_Wear.z, _Wear.z + 1.1, h.at) * (1 - smoothstep(_Wear.w - 1.1, _Wear.w, h.at)), grown = h.age > 7.4 ? smoothstep(7.4, 7.9, h.age) : 1; bool gone = h.age >= 0 && h.age < 7.4;
                float3 q; o.uv = float4(p, part, v.uv.x);
                if (part < .5)
                {
                    float size = R * (on > .02 ? .92 : 1) * (on > .985 ? 0 : 1) * grown; q = h.side * p.x * size + float3(0, p.y * size - drop, 0);
                    if (gone)
                    {   // it breaks into its wedges
                        float2 c; sincos(v.uv.y, c.y, c.x); c *= .62; float k = Rand(v.uv.x * 3.1 + v.uv.y * 9), t = h.age, s1, c1; sincos(t * (5 + 9 * k), s1, c1); float2 e = (p - c) * size * (1 - smoothstep(.75, 1.3, t));
                        q = h.side * (c.x * size + e.x * c1) + float3(0, c.y * size - drop + e.y, 0) + h.n * e.x * s1; q += (h.side * c.x * 2.4 + float3(0, c.y * 1.7 + .9 + k, 0) + float3(h.push.x, 0, h.push.y) * (1.2 + 1.8 * k)) * t; q.y -= 4.9 * t * t;
                    }
                }
                else if (part < 1.5)
                {   // the sleeve is pulled down over the record like a blind
                    float half_ = R * .952 * grown, low = lerp(half_, -half_, on), y = p.y > 0 ? half_ : low; float4 cell = _Covers[(int)v.uv.w]; if (on < .004) half_ = 0;
                    q = h.side * p.x * half_ + float3(0, y - drop, 0) + h.n * v.uv.z * .010; o.uv.xy = float2(lerp(cell.x, cell.z, .5 - .5 * p.x * v.uv.z), lerp(cell.y, cell.w, p.y > 0 ? on : 0));
                    if (gone) { float t = h.age, s1, c1; sincos(t * 7, s1, c1); float e = (q.y + drop) * (1 - smoothstep(.8, 1.3, t)); q = h.side * p.x * half_ * (1 - smoothstep(.8, 1.3, t)) + float3(0, e * c1 - drop, 0) + h.n * e * s1 + (float3(h.push.x, 0, h.push.y) * 2 + float3(0, 1.4, 0)) * t; q.y -= 4.9 * t * t; }
                }
                else q = h.side * p.x * .013 + h.n * v.uv.y * .013 + float3(0, p.y * .165, 0);
                if (!gone) q = Swung(h, q);
                float3 w = mul(unity_ObjectToWorld, float4(h.pivot + q, 1)).xyz, eye = normalize(_WorldSpaceCameraPos - w), n = mul((float3x3)unity_ObjectToWorld, h.n); float side = part > .5 && part < 1.5 ? v.uv.z : dot(n, eye) < 0 ? -1 : 1; n *= side;
                o.pos = mul(UNITY_MATRIX_VP, float4(w, 1));
                float3 l0 = LightOn(h.at, 0), l1 = LightOn(h.at, 1), l2 = LightOn(h.at, 2), l3 = LightOn(h.at, 3); float2 k2 = h.n.xz * side; k2 *= k2;
                o.light.rgb = k2.x * (h.n.x * side > 0 ? l0 : l1) + k2.y * (h.n.z * side > 0 ? l2 : l3); if (part > 1.5) o.light.rgb = (l0 + l1 + l2 + l3) * .25;
                // Where most of the light comes from, for the shine: the difference between the four directions, always a little from above.
                float3 g = float3(.35, .45, .2), way = normalize(float3(dot(l0 - l1, g), .22 + .25 * dot(l0 + l1 + l2 + l3, g), dot(l2 - l3, g)) + h.n * side * .30), mid = normalize(way + eye);
                o.shine = float4(dot(mid, h.side), mid.y, saturate(dot(mid, h.n) * side), 0); o.light.a = 0;
                float metal = smoothstep(_Wear.x - .8, _Wear.x + .8, h.at) * (1 - smoothstep(_Wear.y - .8, _Wear.y + .8, h.at)); o.state = half4(HeatAt(h.at) * (gone ? 1 - .5 * saturate(h.age) : 1), metal, h.at > _Heat.w && h.at < _Heat.x ? 1 : 0, r); return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 sleeve = tex2D(_Sleeves, i.uv.xy).rgb;
                if (i.uv.z > 1.5) return half4(half3(.42, .38, .34) * i.light.rgb, 1);
                if (i.uv.z > .5) return half4(sleeve * i.light.rgb, 1);
                float2 p = i.uv.xy; float rr = length(p), soft = fwidth(rr) + .004; float2 way = p / max(rr, 1e-3);
                // grooves
                float seen = saturate(1.2 - soft * 26); half ring = 1 + seen * .30 * sin(rr * 104.7) + .10 * sin(rr * 23);
                half3 vinyl = half3(.100, .098, .125) * ring;
                float cross_ = way.x * i.shine.y - way.y * i.shine.x, bow = exp2(-cross_ * cross_ * 150) + .32 * exp2(-cross_ * cross_ * 26);
                half3 glint = i.light.rgb * bow * (.35 + .65 * i.shine.z);
                half inLabel = 1 - smoothstep(.34 - soft, .34 + soft, rr), kind = floor(frac(i.uv.w * .25 + .01) * 4);
                half3 ink = kind < .5 ? half3(.88, .23, .15) : kind < 1.5 ? half3(.94, .70, .16) : kind < 2.5 ? half3(.12, .61, .56) : half3(.545, .56, .62); if (i.state.z < .5) { ink = half3(.545, .56, .62); kind = 3; }
                half paper = fmod(kind, 2) > .5 ? 1 - smoothstep(.018, .018 + soft, abs(rr - .22)) : (1 - smoothstep(.31, .31 + soft, rr)) * smoothstep(-soft, soft, p.y);
                half3 black = lerp(vinyl * i.light.rgb * 1.25 + glint * .62 * ring * (1 - .55 * inLabel), lerp(ink, half3(.957, .918, .824), paper) * i.light.rgb, inLabel);
                // bare metal in the plating room: brushed, brighter bow tie
                half3 metal = half3(.62, .70, .75) * (.55 + .25 * ring * seen) * i.light.rgb + glint * 1.0; black = lerp(black, metal, i.state.y);
                black *= smoothstep(.045 - soft, .055, rr);
                // glowing: the colors the rail always had, yellow in the middle and red at the rim, going out toward black
                half h = i.state.x; half3 mid = lerp(half3(.102, .047, .047), half3(1, .824, .341), h), rim = lerp(half3(.071, .039, .047), half3(1, .29, .071), h);
                half3 hot = rr < .36 ? lerp(mid, (mid + rim) * .5, rr / .36) : lerp((mid + rim) * .5, rim, (rr - .36) / .64); hot += glint * .25 * (1 - h * .6);
                return half4(lerp(black, hot, smoothstep(0, .32, h)), 1);
            }
            ENDHLSL
        }
    }
}
