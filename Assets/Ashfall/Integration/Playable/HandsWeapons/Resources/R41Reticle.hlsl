// 0.4.1: one mark for every red dot sight. Its size is an ANGLE seen from the eye and never falls under a pixel or two, so it reads the
// same on every gun and never vanishes; a black rim runs round every stroke, so a white wall or the sky cannot wash it out.
#ifndef R41_RETICLE_INCLUDED
#define R41_RETICLE_INCLUDED
// p: offset from the bore line as a tangent (meters on the pane / meters from the eye), right and up.
// form: 0 four arcs, 1 four darts, 2 four slashes, 3 a closed ring with three ticks. rings: 1 with, 0 only the dot.
// 0.5.1, one for every gun (R41SightHousing.Own): 4 the dot alone, 5 bold cross, 6 four lines round an open middle, 7 chevron (its tip is where the round goes),
// 8 dot on a post between two posts, 9 triangle, 10 star, 11 double brackets, 12 a wide ring (half of the shot of the M1014 lands on it, the rest a little outside), 13 diamond. All of 4 to 11 and 13 fit into the front ring of a ring sight.
float R51Line(float2 p,float2 a,float2 b){float2 v=p-a,w=b-a;return length(v-w*saturate(dot(v,w)/dot(w,w)));}
float R51Star(float2 p,float r)
{
    const float2 k1=float2(.80901699,-.58778525),k2=float2(-.80901699,-.58778525);p.x=abs(p.x);p-=2*max(dot(k1,p),0)*k1;p-=2*max(dot(k2,p),0)*k2;p.x=abs(p.x);p.y-=r;
    float2 side=.46*float2(.58778525,.80901699)-float2(0,1);float t=clamp(dot(p,side)/dot(side,side),0,r);return length(p-side*t)*sign(p.y*side.x-p.x*side.y);
}
// The strokes of a form (distance to their edge) and how much of the dot stays (0: none).
float R51Strokes(float2 p,float2 q,float d,float h,float form,out float dot1)
{
    dot1=1;float a=max(q.x,q.y),b=min(q.x,q.y);
    if(form<4.5)return 1;
    if(form<5.5){dot1=0;return max(b-h*1.35,a-.0120);}
    if(form<6.5){dot1=.72;return max(b-h,max(.0068-a,a-.0150));}
    if(form<7.5){dot1=0;return min(R51Line(float2(q.x,p.y+h*1.2),float2(0,0),float2(.0112,-.0118)),R51Line(float2(q.x,p.y+h*1.2),float2(0,-.0085),float2(.0036,-.0123)))-h*1.15;}
    if(form<8.5)return min(max(q.x-h,max(p.y+.0052,-.0142-p.y)),max(abs(q.x-.0088)-h*1.2,max(p.y-.0012,-.0110-p.y)));
    if(form<9.5){dot1=.85;return abs(max(-p.y,p.y*.5+q.x*.8660254)-.0072)-h;}
    if(form<10.5){dot1=.72;return abs(R51Star(p,.0142))-h;}
    if(form<11.5)return max(min(abs(d-.0086),abs(d-.0138))-h*.9,q.y-q.x*.92);
    if(form<12.5)return min(abs(d-.0245)-h,max(b-h,max(.0245-a,a-.0310)));
    return abs((q.x+q.y)*.70710678-.0094)-h;
}
half4 R41Mark(float2 p,half3 lit,float form,float rings)
{
    float px=max(max(fwidth(p.x),fwidth(p.y)),1e-5),d=length(p),dot0=max(.0031,1.9*px),rim=max(.0011,1.2*px),h=max(.00125,.95*px);
    float2 q=abs(p);float a=max(q.x,q.y),b=min(q.x,q.y),s;
    if(form<.5)s=max(abs(d-.0152)-h,.0046-b);
    else if(form<1.5)s=max(b-(h*.6+max(0,a-.0088)*.24),max(.0088-a,a-.0188));
    else if(form<2.5)s=max(abs((q.x+q.y)*.70711-.0122)-h,.0034-b);
    else s=min(abs(d-.0145)-h,max(b-h,max(.0145-a,max(a-.0205,p.y-.004))));
    s=lerp(1,s,step(.5,rings));
    if(form>3.5){float keep;s=R51Strokes(p,q,d,h,form,keep);dot0=keep>.01?max(dot0*keep,1.6*px):-1;}
    float mark=max(saturate((dot0-d)/px+.5),saturate(.5-s/px)),dark=max(saturate((dot0+rim-d)/px+.5)*step(0,dot0),saturate((rim-s)/px+.5))*.86;
    half3 hot=lerp(lit,half3(1,1,1),.70*saturate(((dot0>0?dot0:.0030)*.42-d)/px+.5));
    return half4(lerp(half3(.004,.004,.006),hot,mark),max(mark,dark));
}
#endif
