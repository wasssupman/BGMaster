#ifndef THEME_STYLE_INCLUDED
#define THEME_STYLE_INCLUDED

// Look constants every theme shares. They are NOT material properties on purpose: a property would let
// the themes drift apart. Changing one changes every theme, so it is the user's decision.
// (The band thresholds are a property, _Bands, only until Harbor and the Festival themes agree on one set.)

#define THEME_RIM_EDGE float2(0.85, 0.91)     // grazing-angle glint: where it starts on the silhouette
#define THEME_RIM_LIT  float2(0.18, 0.53)     // ... and only on faces turned to the key light
#define THEME_LUMA half3(0.213, 0.715, 0.072) // saturation pivot

// point-light pools: wrapped diffuse (floors and walls both catch them), then a smooth falloff.
// 2026-11-28 user decision: no hard steps (they drew rings, and nothing was lit past e = 0.06, about 3-4 m).
// 1 - exp(-rate * e) follows the old three-step envelope (0.30 near e 0.13, 0.60 near e 0.4, 0.85 by the light)
// and fades out instead of ending.
#define THEME_POOL_WRAP  half2(0.6, 0.4)
#define THEME_POOL_GAIN  0.85h
#define THEME_POOL_RATE  3.35h

// _ShadowStep: where the filtered cast-shadow attenuation is cut into lit / shadowed
#define THEME_SHADOW_CUT float2(0.45, 0.55)

half ThemePoolFalloff(half e)
{
    return THEME_POOL_GAIN * (1.0h - exp(-THEME_POOL_RATE * e));
}

#endif
