// Warp Speed arena boards (SpeedBoards.cs): the print behind the numbers, painted on the shared canvas only.
// _Kind 0: a burst in the map's ink. 1: two sides and the tear between them (_Lead = where it is). 2: a night with a moon.
Shader "Ashfall/Speed Board Back"
{
    Properties { _Ink ("Ink", Color) = (1,.3,.1,1) _Us ("Us", Color) = (0,1,1,1) _Them ("Them", Color) = (1,0,0,1) _Kind ("Kind", Float) = 0 _Lead ("Tear", Float) = .5 _Aspect ("Aspect", Float) = 3 }
    SubShader
    {
        Tags { "Queue"="Geometry-10" "RenderType"="Opaque" }
        Pass
        {
            Cull Off ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
            float4 _Ink, _Us, _Them; float _Kind, _Lead, _Aspect;
            v2f vert(appdata_base v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord.xy; return o; }
            float hash(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
            // A row of dots at 45 degrees: 1 where the ink is, for a tone of 0..1.
            float tone(float2 p, float t, float size) { float2 q = float2(p.x + p.y, p.y - p.x) * (.7071 / size); q = frac(q) - .5; float r = sqrt(saturate(t)) * .74, d = length(q), w = fwidth(d); return 1 - smoothstep(r - w, r + w, d); }
            float rays(float2 p, float2 c, float n) { float2 d = p - c; float a = atan2(d.y, d.x) / 6.28318 * n; return step(.5, frac(a + .02 * sin(length(d) * 22))); }
            float jag(float y) { float a = abs(frac(y * 3.5) - .5) * 2, b = abs(frac(y * 11.3 + .3) - .5) * 2; return (a - .5) * .085 + (b - .5) * .025; }
            fixed4 frag(v2f i) : SV_Target
            {
                float2 p = float2(i.uv.x * _Aspect, i.uv.y); float3 black = float3(.075, .066, .07), paper = float3(.69, .66, .6), c;
                float grain = step(.985, hash(floor(p * 230)));
                if (_Kind < .5)
                {
                    float2 o = float2(_Aspect * .5, -.15); float far = saturate(length(p - o) / (_Aspect * .62));
                    c = lerp(black, _Ink.rgb, rays(p, o, 22) * tone(p, 1.15 - far * .75, .035)); c = lerp(c, black, grain * .8);
                }
                else if (_Kind < 1.5)
                {
                    float e = p.x - (_Lead * _Aspect + (p.y - .5) * -.3 + jag(p.y)); float them = step(0, e); float3 k = lerp(_Us.rgb, _Them.rgb, them);
                    float2 o = float2(lerp(-.1, _Aspect + .1, them), -.2); float t = rays(p, o, 30) * .62 + .5 * saturate(1 - abs(e) / .9) ;
                    c = lerp(k, k * .62, tone(p, t * .7, .03)); c = lerp(c, paper, step(abs(e), .022)); c = lerp(c, black, step(.022, e) * step(e, .05)); c = lerp(c, black, grain * .55);
                }
                else
                {
                    float2 m = float2(.52, .5); float d = length((p - m) * float2(1, 1 + .015 * sin(p.x * 40)));
                    c = lerp(black, float3(.3, .12, .55), tone(p, saturate(1.15 - d * .55), .034)); c = lerp(c, paper, step(.9965, hash(floor(p * 60))) * step(.5, d));
                    float3 gold = float3(1, .8, .18); float shade = saturate((p.x - m.x + (m.y - p.y)) * 1.5); float3 moon = lerp(gold, gold * float3(.86, .5, .1), tone(p, shade, .03));
                    moon = lerp(moon, gold * .8, step(length(p - float2(.26, .66)), .05)); moon = lerp(moon, gold * .8, step(length(p - float2(.8, .28)), .065)); moon = lerp(moon, gold * .8, step(length(p - float2(.3, .25)), .035));
                    float w = fwidth(d); c = lerp(c, black, 1 - smoothstep(.485, .485 + w, d)); c = lerp(c, moon, 1 - smoothstep(.455, .455 + w, d)); c = lerp(c, black, grain * .5);
                }
                return fixed4(c, 1);
            }
            ENDHLSL
        }
    }
}
