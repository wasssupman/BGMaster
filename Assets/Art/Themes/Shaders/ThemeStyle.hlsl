#ifndef THEME_STYLE_INCLUDED
#define THEME_STYLE_INCLUDED

// Look constants every theme shares. They are NOT material properties on purpose: a property would let
// the themes drift apart. Changing one changes every theme, so it is the user's decision.
// (The band thresholds are a property, _Bands, only until Harbor and the Festival themes agree on one set.)

#define THEME_RIM_EDGE float2(0.85, 0.91)     // grazing-angle glint: where it starts on the silhouette
#define THEME_RIM_LIT  float2(0.18, 0.53)     // ... and only on faces turned to the key light
#define THEME_LUMA half3(0.213, 0.715, 0.072) // saturation pivot

// point-light pools: wrapped diffuse (floors and walls both catch them), then three hard steps
#define THEME_POOL_WRAP  half2(0.6, 0.4)
#define THEME_POOL_STEP1 half3(0.060, 0.075, 0.30)   // from, to, weight
#define THEME_POOL_STEP2 half3(0.20, 0.23, 0.30)
#define THEME_POOL_STEP3 half3(0.60, 0.66, 0.25)

// _ShadowStep: where the filtered cast-shadow attenuation is cut into lit / shadowed
#define THEME_SHADOW_CUT float2(0.45, 0.55)

half ThemePoolBand(half e)
{
    return smoothstep(THEME_POOL_STEP1.x, THEME_POOL_STEP1.y, e) * THEME_POOL_STEP1.z
         + smoothstep(THEME_POOL_STEP2.x, THEME_POOL_STEP2.y, e) * THEME_POOL_STEP2.z
         + smoothstep(THEME_POOL_STEP3.x, THEME_POOL_STEP3.y, e) * THEME_POOL_STEP3.z;
}

#endif
