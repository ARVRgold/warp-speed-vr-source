#ifndef R24_SUN_HIGHLIGHT_INCLUDED
#define R24_SUN_HIGHLIGHT_INCLUDED

// Cyber Bird switches this on while its moon owns the main directional light.
// Only direct surface reflections receive the gain.
float _R24MoonLightActive;
float R24SunHighlightGain() { return lerp(2.0,2.7,saturate(_R24MoonLightActive)); }

#endif
