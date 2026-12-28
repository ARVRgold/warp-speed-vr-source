Shader "Speed/Skyjack"
{
    // Vertex colour with baked shade (SkyjackMesh). Alpha: 0 sky dome, under .5 water, else solid.
    // 0.3.0: facet normals from screen derivatives give every flat face a sun, a sheen and a rim, so the giant instruments
    // read as lacquer and brass; courses set their own haze, sky and sun. Sky and sea are prints: the gradient goes in steps, each step
    // eaten into the next by halftone dots, the clouds and the crests are cut with a knife and keep their ink outline.
    // Solid faces carry where they lie (TEXCOORD0, SkyjackMesh): ink runs along their edges, as wide as a pen line at any distance. Their
    // alpha says what else is printed on them: 255 nothing, 244 / 232 wood grain along z / upward, 220 scales, 208 a light: always bright (0.5.5).
    Properties
    {
        _Mist ("Haze", Color) = (.99,.84,.66,1)
        _Zenith ("Upper sky", Color) = (.14,.57,.86,1)
        _Sun ("Direction to the sun", Vector) = (.42,.30,1,0)
        _MistRange ("Haze start and end", Vector) = (60,820,0,0)
        _Gloss ("Sheen", Range(0,2)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            half4 _Mist, _Zenith; float4 _Sun, _MistRange; half _Gloss;
            struct Vertex { float4 p:POSITION; float4 c:COLOR; float4 m:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Pixel { float4 p:SV_POSITION; float4 c:COLOR; float3 v:TEXCOORD0; float4 m:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Pixel vert(Vertex i)
            {
                Pixel o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p = UnityObjectToClipPos(i.p);
                o.v = mul(unity_ObjectToWorld,i.p).xyz - _WorldSpaceCameraPos;
                o.c = i.c; o.m = i.m;
                return o;
            }
            // Dots on rows of equal height above the horizon, as many as fit each row. Grid gives the distance to the nearest one and a pixel's
            // width; Dots is 1 where the next ink is.
            float2 Grid(float3 d)
            {
                float el = asin(clamp(d.y,-1,1))*38, row = floor(el), count = max(6,round(239*cos((row+.5)/38)));
                float2 q = float2(frac(atan2(d.x,d.z)*.1591549*count+.5*fmod(abs(row),2))-.5,frac(el)-.5);
                return float2(length(q),max(fwidth(el)*1.2,.0001));
            }
            float Dots(float2 g, float tone) { float r = sqrt(saturate(tone))*.74; return 1-smoothstep(r-g.y,r+g.y,g.x); }
            // The same screen on a wall: dots lie on the surface, twice as large every time you are twice as far away, so they stay print size.
            half Dots2(float3 p, float3 n, float dist, half tone)
            {
                float3 m = abs(n); float2 uv = m.y>m.x&&m.y>m.z ? p.xz : m.x>m.z ? p.zy : p.xy; uv = float2(uv.x+uv.y,uv.x-uv.y)*.7071;
                float level = log2(max(dist,4)*.024), base_ = floor(level), cell = exp2(base_), w = dist*.0016/cell;
                float r = sqrt(tone)*.72, a = length(frac(uv/cell)-.5), b = length(frac(uv/(cell*2))-.5);
                return lerp(1-smoothstep(r-w,r+w,a),1-smoothstep(r-w*.5,r+w*.5,b),smoothstep(.72,1,level-base_))*step(.02,tone);
            }
            // Woodcut: long cut lines that swell and run out. They double their distance every time you are twice as far away, like the dots.
            half Cut(float2 q, float cell, float dist)
            {
                q /= cell; float f = q.x+.42*sin(q.y*.11+q.x*.31)+.20*sin(q.y*.27-q.x*.7), k = floor(f), t = .5+.5*sin(q.y*.19+k*2.4);
                float knot = length(float2(frac(q.x*.071+.5)-.5,frac(q.y*.019+.31*floor(q.x*.071+.5))-.5)*float2(14,52)*.5); f += 1.5*exp(-knot*knot*.10);
                float w = dist*.0018/cell; return (1-smoothstep(.05+.20*t-w,.05+.20*t+w,abs(frac(f)-.5)))*smoothstep(.06,.25,t);
            }
            half Grain(float3 p, float3 n, float dist, bool up)
            {
                float3 m = abs(n); float2 q = up ? float2(m.x>m.z?p.z:p.x,p.y) : float2(m.y>m.x?p.x:p.y,m.z>.8?p.x:p.z);
                float level = log2(max(dist,14)*.055), base_ = floor(level), blend = smoothstep(.72,1,level-base_); half ink = Cut(q,exp2(base_)*.9,dist);
                [branch] if (blend > 0) ink = lerp(ink,Cut(q,exp2(base_+1)*.9,dist),blend);
                return ink;
            }
            // Scales: every row lies over the next one. x: ink on their edge, y: how far from the edge, z: one number per scale.
            float3 Scale(float2 q)
            {
                float w = max(max(fwidth(q.x),fwidth(q.y)),.002), r = floor(q.y*2);
                for (int k = 1; k >= -1; k--)
                {
                    float row = r+k, shift = .5*fmod(abs(row),2), x = round(q.x-shift)+shift, d = length(float2(q.x-x,(q.y-row*.5)*1.08));
                    if (d < .54 || k < 0) return float3(smoothstep(.47-w*.7,.47+w*.7,d),d,frac(sin(x*12.99+row*78.23)*437.5));
                }
                return 0;
            }
            half3 Gradient(float up)
            {
                half3 sky = lerp(_Mist.rgb,_Zenith.rgb,up);
                sky += half3(.22,-.10,.02)*saturate(1-abs(up*2.6-.62)); // coral between the haze and the blue
                sky += half3(.10,-.05,.10)*saturate(1-abs(up*3-1.5)); return lerp(sky,sky*half3(.62,.60,.80),smoothstep(.72,1,up));
            }
            half3 Print(float3 d, float3 sunDir, float2 g)
            {
                float t = saturate(d.y*1.55+.02)*7, step_ = floor(t); half3 sky = lerp(Gradient(step_/7),Gradient((step_+1)/7),Dots(g,smoothstep(.25,1,frac(t))));
                // The sun: a cut disc, a ring of ink, and rays that run out in dots.
                float3 side = normalize(cross(float3(0,1,0),sunDir)), top = cross(sunDir,side); float2 s = float2(dot(d,side),dot(d,top)); float c = dot(d,sunDir), r = c>0 ? length(s) : 9, a = atan2(s.y,s.x)*2.5464791, w = max(fwidth(r),.0001);
                float ray = step(.5,frac(a+.04*sin(r*30))); sky = lerp(sky,half3(1,.93,.62),ray*Dots(g,saturate(1.1-r*1.9)*.85));
                sky = lerp(sky,half3(.20,.09,.28),1-smoothstep(.142-w,.142+w,r)); sky = lerp(sky,half3(1,.80,.20),1-smoothstep(.130-w,.130+w,r)); sky = lerp(sky,half3(1,.96,.78),(1-smoothstep(.118-w,.118+w,r))*Dots(g,saturate(.75-s.y*4+s.x*2)));
                return sky;
            }
            half3 Sky(float3 d, float3 sunDir)
            {
                float up = saturate(d.y*1.65+.06);
                half3 sky = lerp(_Mist.rgb,_Zenith.rgb,up);
                // A band of coral between the haze and the blue.
                sky += half3(.16,-.03,-.02)*(1-abs(up*2.6-.62))*step(abs(up*2.6-.62),1);
                float sun = saturate(dot(d,sunDir));
                sky += half3(1,.74,.36)*(pow(sun,80)*.35+smoothstep(.997,.9973,sun)*.84+pow(sun,9)*.12);
                return sky;
            }
            half4 frag(Pixel i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float dist = length(i.v);
                float3 d = i.v/max(dist,1e-4), sunDir = normalize(_Sun.xyz);
                half3 col = i.c.rgb;
                if (i.c.a < .1)
                {
                    float2 g = Grid(d); col = Print(d,sunDir,g);
                    // Long cut clouds: a dark outline, a flat body, dots on the side away from the sun.
                    if (d.y > .015)
                    {
                        float2 q = d.xz/(d.y+.22);
                        float n = sin(q.x*1.9+q.y*.7)+sin(q.x*.8-q.y*3.1+1.7)*.8+sin(q.x*4.3+q.y*2.2+.6)*.45+sin(q.x*7.7-q.y*5.3)*.25;
                        n += abs(frac(q.x*2.3+q.y*.9)-.5)*.34+abs(frac(q.x*6.1-q.y*1.7)-.5)*.16; // scissors, not brushes
                        float level = 1.34+smoothstep(.36,.62,d.y)*2.5+smoothstep(.10,.02,d.y)*2, w = max(fwidth(n),.0001), body = smoothstep(level-w,level+w,n), rim = smoothstep(level-.17-w,level-.17+w,n);
                        float lit = pow(saturate(dot(d,sunDir)*.5+.5),2); half3 white = lerp(half3(.98,.62,.66),half3(1,.93,.78),lit), shade = lerp(half3(.62,.30,.62),half3(1,.68,.42),lit);
                        col = lerp(col,half3(.22,.12,.36),rim*.92); col = lerp(col,lerp(white,shade,Dots(g,saturate((level+.75-n)*.75))),body);
                    }
                }
                else
                {
                    if (i.c.a < .5)
                    {
                        float2 p = (i.v + _WorldSpaceCameraPos).xz;
                        float t = _Time.y, near = saturate(2-dist/160);
                        float a = p.x*.31+p.y*1.7+t*1.8, b = p.y*.85-p.x*.2-t, e = p.x*.093-p.y*.061+t*.4;
                        float wave = sin(a)+sin(b);
                        float3 n = normalize(float3((cos(a)*.31-cos(b)*.2)*.10+cos(e)*.05,1,(cos(a)*1.7+cos(b)*.85)*.045));
                        float3 r = reflect(d,n); r.y = abs(r.y);
                        half fresnel = .06+.70*pow(1-saturate(-dot(d,n)),4);
                        // Lino: two flat blues, crests cut out of them, a ladder of light under the sun.
                        half3 deep = col*half3(.42,.58,.82), pale = lerp(col*1.12,Sky(r,sunDir),fresnel*.7); float far = smoothstep(90,300,dist), w = max(fwidth(wave),.001);
                        float swell = wave*.5+sin(e*2.3)*.55+abs(frac(p.x*.05+p.y*.021)-.5)*.5; float ws = max(fwidth(swell),.001);
                        col = lerp(lerp(deep,pale,smoothstep(-.05-ws,-.05+ws,swell)),lerp(deep,pale,.62),far);
                        float crest = smoothstep(1.62-w,1.62+w,wave+.18*sin(p.x*1.3)); col = lerp(col,half3(1,.95,.82),crest*near);
                        col = lerp(col,half3(1,.84,.42),smoothstep(.30,.36,pow(saturate(dot(r,sunDir)),70)+.18*sin(a*1.7)));
                    }
                    else if (i.c.a > .84)
                    {
                        float3 n = normalize(cross(ddy(i.v),ddx(i.v)));
                        n *= dot(n,d) > 0 ? -1 : 1;
                        half facing = saturate(-dot(n,d));
                        half sun = saturate(dot(n,sunDir)), line_ = 0; int print_ = round(i.c.a*255);
                        if (print_ < 226) { float3 s = Scale(i.m.xy); line_ = s.x; col = lerp(col,s.z>.86?half3(1,.79,.18):s.z<.14?half3(.20,.09,.28):col*(.80+.45*s.z),.85)*(1.22-.75*s.y); }
                        else if (print_ < 250) line_ = Grain(i.v+_WorldSpaceCameraPos,n,dist,print_<238)*.55*(1-smoothstep(260,520,dist));
                        half peak = max(col.r,max(col.g,col.b));
                        col *= half3(.90,.92,.98)+half3(.26,.19,.08)*sun;
                        // Ink: faces turned away from the sun, and faces seen along their length, fill up with dots of their own color's shadow.
                        half tone = saturate(.38-sun*.95+.34*(1-facing)*(1-facing)-.16*saturate(n.y))*(1-smoothstep(300,620,dist));
                        half ink = Dots2(i.v+_WorldSpaceCameraPos,n,dist,tone);
                        col = lerp(col,col*half3(.50,.36,.62)+half3(.02,.0,.05),ink*lerp(.80,.52,peak));
                        // The pen: along every edge, never more than a fifth of the face, gone where a face is only a few dots wide.
                        float2 px = max(fwidth(i.m.xy),.0001), wide = min(.07+dist*.0021,i.m.zw*.2), edge = i.m.zw-abs(i.m.xy);
                        float2 pen = (1-smoothstep(wide-px*.7,wide+px*.7,edge))*step(.001,i.m.zw)*saturate(i.m.zw/px*.5-.6);
                        line_ = max(line_,max(pen.x,pen.y)); col = lerp(col,col*.16+half3(.035,.012,.06),line_*.94);
                        col += (1-line_)*lerp(half3(1,.9,.74),col*1.5,.45)*pow(saturate(dot(reflect(d,n),sunDir)),26)*.55*_Gloss*(.35+peak);
                        col += lerp(_Mist.rgb,_Zenith.rgb,saturate(n.y*.5+.5))*pow(1-facing,4)*.22*_Gloss*(1-smoothstep(90,320,dist));
                    }
                    col = lerp(col,_Mist.rgb,smoothstep(_MistRange.x,_MistRange.y,dist));
                }
                #ifndef UNITY_COLORSPACE_GAMMA
                col = GammaToLinearSpace(col);
                #endif
                return half4(col,1);
            }
            ENDHLSL
        }
    }
}
