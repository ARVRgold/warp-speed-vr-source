#ifndef R26_WORLD_SUN_SPECULAR_INCLUDED
#define R26_WORLD_SUN_SPECULAR_INCLUDED

#include "R24SunHighlight.hlsl"

half R26WorldSunSpecular(float3 normalWS, float3 viewWS, Light mainLight, half ndotl, half roughness)
{
    float ndoth = saturate(dot(normalWS, SafeNormalize((float3)mainLight.direction + viewWS)));
    float lobe2 = ndoth * ndoth;
    float lobe4 = lobe2 * lobe2;
    float lobe10 = lobe4 * lobe4 * lobe2;
    // The 20/10 lobes give the sun or moon a wider footprint, with a softer peak on matte surfaces.
    float core=lobe10*lobe10;
    float gloss=1.0-saturate(roughness);
    float broad=lerp(lobe10*.355,core*.78,gloss);
    return (broad+core*core*lerp(1.65,5.0,gloss))*ndotl*mainLight.distanceAttenuation;
}

#endif
