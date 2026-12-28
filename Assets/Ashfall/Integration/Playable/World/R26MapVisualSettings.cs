using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    // Personal pre-load (and live) map shadow and reflection controls.
    // Stored in dedicated PlayerPrefs keys so R23UiSettingsCodec remains unchanged.
    public static class R26MapVisualSettings
    {
        public const float DefaultShadowAmount = 1f;
        public const float DefaultReflectionAmount = 1f;
        public const float DefaultSunGlintAmount = 1f;
        public const float DefaultAmbientReflectionAmount = 1f;
        public const float DefaultReflectionFocus = 1f;

        public const float MinAmount = 0f;
        public const float MaxShadowAmount = 3f;
        public const float MaxReflectionAmount = 6f;
        public const float ReflectionMidSliderValue = 2f;
        public const float MaxSunGlintAmount = 4f;
        public const float MaxAmbientReflectionAmount = 2f;
        public const float MaxReflectionFocus = 2f;

        // 150% of original 1.43 baseline is now the 100% default.
        public const float BaseWorldEnvIntensity = 2.145f;
        // Calibrated defaults: bright focused sun/moon spot, less diffuse reflection elsewhere.
        // 1.0.2: the author's preferred 300% became the new 100% (2.6 x 3); key v2 so old saved values start fresh.
        public const float BaseSunGlintGain = 7.8f;
        public const float BaseAmbientReflScale = 0.55f;

        const string ShadowKey = "openpop.map_shadows.v1";
        const string ReflectionKey = "openpop.map_reflections.v2";
        const string SunGlintKey = "openpop.map_sunglint.v2";
        const string AmbientReflKey = "openpop.map_ambrefl.v1";
        const string ReflFocusKey = "openpop.map_reflfocus.v1";

        static bool loaded;
        static float shadowAmount = DefaultShadowAmount;
        static float reflectionAmount = DefaultReflectionAmount;
        static float sunGlintAmount = DefaultSunGlintAmount;
        static float ambientReflectionAmount = DefaultAmbientReflectionAmount;
        static float reflectionFocus = DefaultReflectionFocus;
        static bool dirty;
        static float nextSaveTime;

        public static event Action Changed;

        public static float ShadowAmount { get { EnsureLoaded(); return shadowAmount; } }
        public static float ReflectionAmount { get { EnsureLoaded(); return reflectionAmount; } }
        public static float SunGlintAmount { get { EnsureLoaded(); return sunGlintAmount; } }
        public static float AmbientReflectionAmount { get { EnsureLoaded(); return ambientReflectionAmount; } }
        public static float ReflectionFocus { get { EnsureLoaded(); return reflectionFocus; } }

        static float ClampRange(float value, float max, float fallback)
        {
            if (float.IsNaN(value) || float.IsInfinity(value)) return fallback;
            return value < MinAmount ? MinAmount : value > max ? max : value;
        }

        public static float ClampShadows(float value) => ClampRange(value, MaxShadowAmount, DefaultShadowAmount);
        public static float ClampReflections(float value) => ClampRange(value, MaxReflectionAmount, DefaultReflectionAmount);
        public static float ClampSunGlint(float value) => ClampRange(value, MaxSunGlintAmount, DefaultSunGlintAmount);
        public static float ClampAmbientReflection(float value) => ClampRange(value, MaxAmbientReflectionAmount, DefaultAmbientReflectionAmount);
        public static float ClampReflectionFocus(float value) => ClampRange(value, MaxReflectionFocus, DefaultReflectionFocus);

        public static float ShadowToSlider(float amount) => Mathf.InverseLerp(MinAmount, MaxShadowAmount, ClampShadows(amount));
        public static float ShadowFromSlider(float fraction)
        {
            float raw = Mathf.Lerp(MinAmount, MaxShadowAmount, Mathf.Clamp01(fraction));
            return ClampShadows(Mathf.Round(raw / 0.05f) * 0.05f);
        }

        public static float ReflectionToSlider(float amount)
        {
            float clamped = ClampReflections(amount);
            if (clamped <= ReflectionMidSliderValue)
                return 0.5f * Mathf.InverseLerp(MinAmount, ReflectionMidSliderValue, clamped);
            return 0.5f + 0.5f * Mathf.InverseLerp(ReflectionMidSliderValue, MaxReflectionAmount, clamped);
        }

        public static float ReflectionFromSlider(float fraction)
        {
            float f = Mathf.Clamp01(fraction);
            if (f <= 0.5f)
            {
                float raw = Mathf.Lerp(MinAmount, ReflectionMidSliderValue, f * 2f);
                return ClampReflections(Mathf.Round(raw / 0.05f) * 0.05f);
            }
            float high = Mathf.Lerp(ReflectionMidSliderValue, MaxReflectionAmount, (f - 0.5f) * 2f);
            return ClampReflections(Mathf.Round(high / 0.10f) * 0.10f);
        }

        public static float SunGlintToSlider(float amount) => Mathf.InverseLerp(MinAmount, MaxSunGlintAmount, ClampSunGlint(amount));
        public static float SunGlintFromSlider(float fraction)
        {
            float raw = Mathf.Lerp(MinAmount, MaxSunGlintAmount, Mathf.Clamp01(fraction));
            return ClampSunGlint(Mathf.Round(raw / 0.05f) * 0.05f);
        }

        public static float AmbientReflectionToSlider(float amount) => Mathf.InverseLerp(MinAmount, MaxAmbientReflectionAmount, ClampAmbientReflection(amount));
        public static float AmbientReflectionFromSlider(float fraction)
        {
            float raw = Mathf.Lerp(MinAmount, MaxAmbientReflectionAmount, Mathf.Clamp01(fraction));
            return ClampAmbientReflection(Mathf.Round(raw / 0.05f) * 0.05f);
        }

        public static float ReflectionFocusToSlider(float amount) => Mathf.InverseLerp(MinAmount, MaxReflectionFocus, ClampReflectionFocus(amount));
        public static float ReflectionFocusFromSlider(float fraction)
        {
            float raw = Mathf.Lerp(MinAmount, MaxReflectionFocus, Mathf.Clamp01(fraction));
            return ClampReflectionFocus(Mathf.Round(raw / 0.05f) * 0.05f);
        }

        public static bool ShadowsEnabled(float amount) => ClampShadows(amount) > 0.001f;
        public static bool ReflectionsEnabled(float amount) => ClampReflections(amount) > 0.001f;

        public static float WorldEnvIntensity(float amount)
        {
            float clamped = ClampReflections(amount);
            return clamped > 0.001f ? BaseWorldEnvIntensity * clamped : 0f;
        }

        // Packed as (sunGlintGain, ambientReflScale, reflFocus, activeFlag).
        public static Vector4 ReflectionTuningVector(float reflAmount, float glint, float ambientRefl, float focus)
        {
            float r = ClampReflections(reflAmount);
            if (r <= 0.001f) return new Vector4(0f, 0f, ClampReflectionFocus(focus), 1f);
            return new Vector4(
                BaseSunGlintGain * ClampSunGlint(glint) * r,
                BaseAmbientReflScale * ClampAmbientReflection(ambientRefl),
                ClampReflectionFocus(focus),
                1f);
        }

        public static Vector4 ScaleShadowStrength(Vector4 baseStrength, float amount)
        {
            float s = ClampShadows(amount);
            if (s <= 0.001f) return new Vector4(1f, 1f, baseStrength.z, 1f);
            float direct = Mathf.Clamp(1f - (1f - baseStrength.x) * s, 0.04f, 1f);
            float ambient = Mathf.Clamp(1f - (1f - baseStrength.y) * s, 0.40f, 1f);
            float specOcc = Mathf.Clamp(1f - (1f - baseStrength.w) * s, 0.15f, 1f);
            return new Vector4(direct, ambient, baseStrength.z, specOcc);
        }

        public static void Set(
            float? shadows = null,
            float? reflections = null,
            float? sunGlint = null,
            float? ambientReflection = null,
            float? reflectionFocusValue = null,
            bool deferSave = false)
        {
            EnsureLoaded();
            float nextShadows = shadows.HasValue ? ClampShadows(shadows.Value) : shadowAmount;
            float nextReflections = reflections.HasValue ? ClampReflections(reflections.Value) : reflectionAmount;
            float nextGlint = sunGlint.HasValue ? ClampSunGlint(sunGlint.Value) : sunGlintAmount;
            float nextAmb = ambientReflection.HasValue ? ClampAmbientReflection(ambientReflection.Value) : ambientReflectionAmount;
            float nextFocus = reflectionFocusValue.HasValue ? ClampReflectionFocus(reflectionFocusValue.Value) : reflectionFocus;

            if (Mathf.Abs(nextShadows - shadowAmount) < 0.0001f &&
                Mathf.Abs(nextReflections - reflectionAmount) < 0.0001f &&
                Mathf.Abs(nextGlint - sunGlintAmount) < 0.0001f &&
                Mathf.Abs(nextAmb - ambientReflectionAmount) < 0.0001f &&
                Mathf.Abs(nextFocus - reflectionFocus) < 0.0001f)
                return;

            shadowAmount = nextShadows;
            reflectionAmount = nextReflections;
            sunGlintAmount = nextGlint;
            ambientReflectionAmount = nextAmb;
            reflectionFocus = nextFocus;

            if (deferSave)
            {
                dirty = true;
#if UNITY_6000_0_OR_NEWER
                if (Time.unscaledTime >= nextSaveTime)
                {
                    SaveNow();
                    nextSaveTime = Time.unscaledTime + 0.1f;
                }
#endif
            }
            else
            {
                SaveNow();
            }
            var handler = Changed;
            if (handler != null) handler();
        }

        public static void ResetDefaults()
        {
            Set(DefaultShadowAmount, DefaultReflectionAmount, DefaultSunGlintAmount, DefaultAmbientReflectionAmount, DefaultReflectionFocus, false);
        }

        public static void Flush()
        {
            if (dirty) SaveNow();
        }

        static void EnsureLoaded()
        {
            if (loaded) return;
            loaded = true;
#if UNITY_6000_0_OR_NEWER
            try
            {
                shadowAmount = ClampShadows(PlayerPrefs.GetFloat(ShadowKey, DefaultShadowAmount));
                reflectionAmount = ClampReflections(PlayerPrefs.GetFloat(ReflectionKey, DefaultReflectionAmount));
                sunGlintAmount = ClampSunGlint(PlayerPrefs.GetFloat(SunGlintKey, DefaultSunGlintAmount));
                ambientReflectionAmount = ClampAmbientReflection(PlayerPrefs.GetFloat(AmbientReflKey, DefaultAmbientReflectionAmount));
                reflectionFocus = ClampReflectionFocus(PlayerPrefs.GetFloat(ReflFocusKey, DefaultReflectionFocus));
            }
            catch (PlayerPrefsException)
            {
                shadowAmount = DefaultShadowAmount;
                reflectionAmount = DefaultReflectionAmount;
                sunGlintAmount = DefaultSunGlintAmount;
                ambientReflectionAmount = DefaultAmbientReflectionAmount;
                reflectionFocus = DefaultReflectionFocus;
            }
#endif
        }

        static void SaveNow()
        {
            dirty = false;
#if UNITY_6000_0_OR_NEWER
            try
            {
                PlayerPrefs.SetFloat(ShadowKey, shadowAmount);
                PlayerPrefs.SetFloat(ReflectionKey, reflectionAmount);
                PlayerPrefs.SetFloat(SunGlintKey, sunGlintAmount);
                PlayerPrefs.SetFloat(AmbientReflKey, ambientReflectionAmount);
                PlayerPrefs.SetFloat(ReflFocusKey, reflectionFocus);
                PlayerPrefs.Save();
            }
            catch (PlayerPrefsException)
            {
            }
#endif
        }
    }
}
