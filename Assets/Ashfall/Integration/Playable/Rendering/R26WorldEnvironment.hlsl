#ifndef R26_WORLD_ENVIRONMENT_INCLUDED
#define R26_WORLD_ENVIRONMENT_INCLUDED

// Fixed world-to-light coordinates for both eyes. The hardware interpolates four depth comparisons.
float _R26WorldEnvEnabled;
float _R26WorldEnvIntensity;
float4 _R26ReflTuning;          // x: sun/moon glint gain, y: ambient cubemap scale, z: reflection focus, w: tuning active
float _R26BakedShadowEnabled;
float4x4 _R26BakedShadowMatrix;
float4 _R26BakedShadowParams;   // x: normal offset in metres, y: normalised depth bias
float4 _R26BakedShadowStrength; // direct, ambient, reserved, specular visibility floors
TEXTURE2D_SHADOW(_R26StaticSunDepth); SAMPLER_CMP(sampler_R26StaticSunDepth);
float _R26PlayerShadowEnabled;
float4x4 _R26PlayerShadowMatrix;
float4 _R26PlayerShadowParams;  // x: normal offset in metres, y: normalised depth bias
TEXTURE2D_SHADOW(_R26PlayerSunDepth); SAMPLER_CMP(sampler_R26PlayerSunDepth);

half R26SampleBakedSunShadow(float3 positionWS)
{
    float3 face = cross(ddx(positionWS), ddy(positionWS));
    face *= rsqrt(max(dot(face,face), 1e-30));
    float3 toSun = -normalize(_R26BakedShadowMatrix[2].xyz);
    float incidence = dot(face,toSun);
    face *= incidence < 0.0 ? -1.0 : 1.0;
    // A displacement normal to the true receiver plane covers the depth gradient of
    // all four taps even at grazing incidence. Normal maps only affect lighting.
    float sinAngle = sqrt(saturate(1.0 - incidence * incidence));
    float3 p = positionWS + face * (_R26BakedShadowParams.x * sinAngle);
    float3 coord = mul(_R26BakedShadowMatrix,float4(p,1)).xyz;
    float edge = min(min(coord.x,1.0-coord.x), min(coord.y,1.0-coord.y));
    coord.z -= _R26BakedShadowParams.y;
    if (edge <= 0 || coord.z <= 0 || coord.z >= 1) return 1;
    #if UNITY_REVERSED_Z
     coord.z = 1.0 - coord.z;
    #endif
    half visibility = SAMPLE_TEXTURE2D_SHADOW(_R26StaticSunDepth,sampler_R26StaticSunDepth,coord);
    return lerp(1.0h,visibility,(half)saturate(edge * 45.0));
}

half R26SamplePlayerSunShadow(float3 positionWS)
{
    float3 face = cross(ddx(positionWS), ddy(positionWS));
    face *= rsqrt(max(dot(face,face), 1e-30));
    float3 toSun = -normalize(_R26PlayerShadowMatrix[2].xyz);
    float incidence = dot(face,toSun);
    face *= incidence < 0.0 ? -1.0 : 1.0;
    float sinAngle = sqrt(saturate(1.0 - incidence * incidence));
    float3 p = positionWS + face * (_R26PlayerShadowParams.x * sinAngle);
    float3 coord = mul(_R26PlayerShadowMatrix,float4(p,1)).xyz;
    float edge = min(min(coord.x,1.0-coord.x), min(coord.y,1.0-coord.y));
    coord.z -= _R26PlayerShadowParams.y;
    if (edge <= 0 || coord.z <= 0 || coord.z >= 1) return 1;
    #if UNITY_REVERSED_Z
     coord.z = 1.0 - coord.z;
    #endif
    half visibility = SAMPLE_TEXTURE2D_SHADOW(_R26PlayerSunDepth,sampler_R26PlayerSunDepth,coord);
    return lerp(1.0h,visibility,(half)saturate(edge * 20.0));
}

float3 R26WorldShade(
    float3 albedo, float3 positionWS, float3 normalWS, float3 viewWS,
    Light light, float3 ambient, half metallic, half roughness,
    out half effectiveDiffuse)
{
    half ndotl = (half)saturate(dot(normalWS, light.direction));
    half hasDirect = step(0.01h, (half)(light.color.r + light.color.g + light.color.b));

    half rawShadow = 1.0h;
    if (_R26BakedShadowEnabled > 0.5)
        rawShadow = R26SampleBakedSunShadow(positionWS);
    if (_R26PlayerShadowEnabled > 0.5)
        rawShadow = min(rawShadow, R26SamplePlayerSunShadow(positionWS));

    half directShadow = lerp((half)_R26BakedShadowStrength.x, 1.0h, rawShadow);
    // Smoothly fade ambient shadow coupling across the terminator to avoid seams on curved geometry.
    half ambBlend = hasDirect > 0.5h ? smoothstep(0.0h, 0.15h, ndotl) : 1.0h;
    half ambientShadow = lerp(1.0h, lerp((half)_R26BakedShadowStrength.y, 1.0h, rawShadow), ambBlend);
    half specOcc = lerp((half)_R26BakedShadowStrength.w, 1.0h, lerp(1.0h, rawShadow, ambBlend));

    effectiveDiffuse = ndotl * directShadow;

    half sunSpec = R26WorldSunSpecular(normalWS, viewWS, light, ndotl, roughness) * directShadow;
    half3 directF0 = lerp(half3(0.04h, 0.04h, 0.04h), (half3)albedo, metallic);

    half envActive = step(0.5h, (half)_R26WorldEnvEnabled);
    half perceptualRoughness = saturate(roughness);
    half smoothness = 1.0h - perceptualRoughness;

    half tuningActive = step(0.5h, (half)_R26ReflTuning.w);
    half sunGlintGain = lerp(0.0h, (half)_R26ReflTuning.x, tuningActive) * envActive;
    half ambientReflScale = lerp(1.0h, (half)_R26ReflTuning.y, tuningActive);
    half reflFocus = lerp(0.0h, (half)_R26ReflTuning.z, tuningActive);

    half ndotvRaw = dot((half3)normalWS, (half3)viewWS);
    half ndotv = saturate(ndotvRaw);
    half fresnelTerm = Pow4(1.0h - ndotv);
    half rLin = perceptualRoughness * perceptualRoughness;
    half surfaceReduction = rcp(rLin * rLin + 1.0h);

    // Schlick Fresnel with roughness-attenuated grazing term matching URP EnvironmentBRDFSpecular.
    #if defined(UNITY_COLORSPACE_GAMMA)
     half dielectric = 0.16h;
    #else
     half dielectric = 0.04h;
    #endif
    half3 envF0 = lerp(dielectric.xxx, (half3)albedo, metallic);
    half reflectivity = lerp(dielectric, 1.0h, metallic);
    half grazingTerm = saturate(smoothness * 0.95h + reflectivity);
    half3 kS = surfaceReduction * lerp(envF0, grazingTerm.xxx, fresnelTerm) * envActive;
    half maxKs = max(kS.r, max(kS.g, kS.b));

    // Energy-conserving diffuse attenuation when reflections are enabled; exact legacy (1 - 0.35 * metallic) when off.
    half diffuseScale = lerp(1.0h - 0.35h * metallic, saturate((1.0h - 0.48h * metallic) * (1.0h - 0.42h * maxKs * saturate(ambientReflScale))), envActive);

    // Focused sun/moon reflection spot: sharper & brighter than diffuse sky wash, controllable via Sun/Moon Spot & Focus sliders.
    float3 sunSpot = float3(0.0, 0.0, 0.0);
    if (sunGlintGain > 0.001h && ndotl > 0.001h)
    {
        float3 halfVec = SafeNormalize((float3)light.direction + viewWS);
        float ndoth = saturate(dot(normalWS, halfVec));
        float spotExp = lerp(18.0, 140.0, saturate((float)smoothness * 0.65 + (float)reflFocus * 0.35));
        float spot = pow(ndoth, spotExp) * (float)ndotl * (float)directShadow * light.distanceAttenuation;
        half spotFresnel = lerp(0.18h, 1.0h, max(metallic, fresnelTerm * 0.7h));
        float3 spotTint = lerp(float3(1.0, 1.0, 1.0), albedo, (float)metallic * 0.55);
        sunSpot = light.color * spotTint * (spot * (float)(spotFresnel * sunGlintGain));
    }

    float3 envRefl = float3(0.0, 0.0, 0.0);
    if (_R26WorldEnvEnabled > 0.5 && ambientReflScale > 0.001h)
    {
        float3 reflectDir = reflect(-viewWS, normalWS);
        // Reflection focus tightens cubemap blur and suppresses diffuse sky wash on matte surfaces.
        float mipRoughness = saturate((float)perceptualRoughness * lerp(1.0, 0.72, saturate((float)reflFocus * 0.5)));
        float mip = mipRoughness * (1.7 - 0.7 * mipRoughness) * 5.0;
        half4 encoded = half4(SAMPLE_TEXTURECUBE_LOD(unity_SpecCube0, samplerunity_SpecCube0, reflectDir, mip));
        half3 envColor = DecodeHDREnvironment(encoded, unity_SpecCube0_HDR);
        // Roughness rolloff + gentle highlight emphasis so sky/sun peaks stand out with less flat wash elsewhere.
        half matteAtten = lerp(1.0h, saturate(0.28h + 0.72h * smoothness * smoothness + 0.35h * fresnelTerm), saturate(reflFocus * 0.75h));
        half sunConservation = 1.0h - 0.30h * saturate(sunSpec);
        envRefl = (float3)(envColor * (kS * (specOcc * sunConservation * matteAtten * ambientReflScale * (half)_R26WorldEnvIntensity)));
    }

    float3 radiance = albedo * (ambient * (float)ambientShadow + light.color * (float)effectiveDiffuse) * (float)diffuseScale
                    + (float)sunSpec * R24SunHighlightGain() * light.color * (float3)directF0
                    + sunSpot
                    + envRefl;
    // Static world-space grain: corresponding surface points share phase in both eyes.
    float cell = dot(floor(positionWS * 48.0), float3(.06711056,.00583715,.034198));
    float grain = frac(52.9829189 * frac(cell)) - .5;
    float stepSize = 1.0 / 255.0;
    #ifndef UNITY_COLORSPACE_GAMMA
     stepSize = max(.0003, .009 * sqrt(saturate(dot(radiance,float3(.2126,.7152,.0722)))));
    #endif
    return radiance + grain * stepSize;
}

#endif
