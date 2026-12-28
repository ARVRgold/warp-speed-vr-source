#ifndef PIT_WATER
#define PIT_WATER
// THE PIT under water (PitWater.cs): what lies far away sinks into the color of the sea, light dances on what faces up.
// _PitWater rgb the deep color, a how fast it swallows (0 = dry); _PitWaterTop.x the height of the surface, .y strength of the dancing light, .z the clock, .w how much brighter it is toward the surface.
half4 _PitWater; float4 _PitWaterTop;
half PitWaterFog(float3 w, out half3 deep)
{
    float3 eye = GetCameraPositionWS(), way = w-eye; float d = length(way), a = _PitWaterTop.x-eye.y, b = _PitWaterTop.x-w.y;
    float wet = a>0 ? (b>0 ? 1 : a/max(a-b,1e-3)) : (b>0 ? b/max(b-a,1e-3) : 0); // the part of the way that runs through water
    deep = _PitWater.rgb*(1+_PitWaterTop.w*saturate(way.y/max(d,1e-3)*.9+.25)); return 1-exp(-d*wet*_PitWater.a);
}
half PitCaustic(float3 w)
{
    float2 p = w.xz*.55+w.y*.21; float t = _PitWaterTop.z*.7; float2 q = p+float2(sin(p.y*1.7+t),cos(p.x*1.9-t*1.1))*.6; q += float2(sin(q.y*2.3-t*.8),cos(q.x*2.1+t*.9))*.4;
    half s = 1-abs(sin(q.x*1.6)*.5+sin(q.y*1.7)*.5); return s*s*s*s;
}
half3 PitWet(half3 c, float3 w, float3 n)
{
    UNITY_BRANCH if (_PitWater.a <= 0) return c;
    half3 deep; half f = PitWaterFog(w,deep); if (w.y < _PitWaterTop.x) c *= 1+_PitWaterTop.y*PitCaustic(w)*saturate(n.y*1.4+.1)*half3(.85,1.05,1.1);
    return lerp(c,deep,f);
}
#endif
