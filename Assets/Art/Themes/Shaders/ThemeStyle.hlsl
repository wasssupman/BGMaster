#ifndef THEME_STYLE_INCLUDED
#define THEME_STYLE_INCLUDED

// Look constants every theme shares. They are NOT material properties on purpose: a property would let
// the themes drift apart again. Changing one changes every theme, so it is the user's decision.
// Values: Festival Cel as of 2026-11-27 (Street, City, Steampunk). Harbor Cel used .16/.18 and .54/.565.

#define THEME_BAND_MID float2(0.15, 0.17)     // N.L x shadow: shadow band -> half-light band
#define THEME_BAND_LIT float2(0.52, 0.545)    // half-light band -> lit band
#define THEME_RIM_EDGE float2(0.85, 0.91)     // grazing-angle glint: where it starts on the silhouette
#define THEME_RIM_LIT  float2(0.18, 0.53)     // ... and only on faces turned to the key light

#endif
