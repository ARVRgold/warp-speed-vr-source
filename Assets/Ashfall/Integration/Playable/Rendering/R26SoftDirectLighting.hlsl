#ifndef R26_SOFT_DIRECT_LIGHTING_INCLUDED
#define R26_SOFT_DIRECT_LIGHTING_INCLUDED

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/BRDF.hlsl"

#if defined(R26_WORLD_CELESTIAL_HIGHLIGHT)
#include "R24SunHighlight.hlsl"
#endif
half R26SoftDirectBRDFSpecular(BRDFData brdf, half3 normalWS, half3 lightWS, half3 viewWS)
{
    // Round off the existing GGX peak while keeping the broad tail and material F0.
    // Keep the shoulder math finite for highly polished materials on FP16 hardware.
    float specular = DirectBRDFSpecular(brdf, normalWS, lightWS, viewWS);
    float peak = max(specular - .35, 0.0);
    float response = min(specular, .35) + peak / (1.0 + 1.5 * peak);
#if defined(R26_WORLD_CELESTIAL_HIGHLIGHT)
    // URP supplies this exact direction for the main light in both eyes.
    if (all(lightWS == (half3)_MainLightPosition.xyz))
    {
        float gloss = 1.0 - brdf.perceptualRoughness;
        // Lift the shoulders more than the center so the reflection also grows in width.
        float hot=saturate(dot(normalWS,SafeNormalize((float3)lightWS+(float3)viewWS)));
        hot*=hot; hot*=hot; hot*=hot; hot*=hot; hot*=hot;
        response+=hot*lerp(1.65,5.0,gloss);
        response *= R24SunHighlightGain() * (1.0 + gloss * (.14 + .36 * (1.0 - saturate(response))));
    }
#endif
    return response;
}

// Use the stock direct BRDF for the fixed thumbnail studio. In-world GI uses stock BRDF too.
half3 R26OriginalStudioLight(BRDFData brdf, half3 color, half3 lightWS, half3 normalWS, half3 viewWS)
{
    half3 radiance = color * saturate(dot(normalWS, lightWS));
    return (brdf.diffuse + brdf.specular * DirectBRDFSpecular(brdf, normalWS, lightWS, viewWS)) * radiance;
}

// Scope the substitution to URP's in-world direct lighting loop.
#define DirectBRDFSpecular R26SoftDirectBRDFSpecular
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
#undef DirectBRDFSpecular

#endif
