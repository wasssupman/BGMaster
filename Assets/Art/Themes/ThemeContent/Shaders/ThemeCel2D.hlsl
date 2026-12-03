#ifndef THEME_CEL_2D_INCLUDED
#define THEME_CEL_2D_INCLUDED
// Shared cel shader of the BGMaster themes on the map's URP 2D Renderer (user decision 2026-12-03: one shared shader).
// It is BGMaster "Theme Cel" (same property names and look values) with what the 2D Renderer needs:
//  * no directional light: the sun is _SunDir (towards the sun, world space), its level and tint _KeyLevel / _KeyColor
//    (_KeyResponse 0 = level 1 and white, as Harbor Cel);
//  * no shadow maps: the map's static ground-shadow height map (MapGroundShadowMap) darkens through the bands, as a cast
//    shadow does in Theme Cel (lit x shadow). Only "Theme Cel 2D" takes part; "Theme Cel 2D Far" (cliffs far below,
//    floating rocks) stays out so the 8-bit height range stays short;
//  * no screen-space ink: an inverted-hull outline pass (_InkWidth pixels at 1080 lines, 0 = off);
//  * no scripts in a theme: leaf sway (vertex colour "Sway") and a floating bob (_Bob) run here;
//  * no colour grading on the map camera: _Contrast repeats a theme's post contrast (log space around mid grey).
// Point-light pools are left out (no point lights on the 2D Renderer).
// Define THEME_MAP_SHADOW before including to take part in the ground shadows.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

TEXTURE2D(_BaseMap);
SAMPLER(sampler_BaseMap);
#if defined(THEME_MAP_SHADOW)
TEXTURE2D(_MapShadowHeights);
SAMPLER(sampler_MapShadowHeights);
#endif
CBUFFER_START(UnityPerMaterial)
    float4 _BaseMap_ST;
    half4 _Shade, _Mid, _Sun, _ShadeFloor, _Rim, _GlassColor, _WaterColor, _KeyColor, _InkColor;
    float4 _PaletteTile, _PaletteGrid, _GlassRect, _Bands, _Wind, _SunDir, _Bob;
    half _Saturation, _KeyResponse, _KeyLevel, _Contrast, _PaletteCells, _FacetMode, _LoopAfterEntrance;
    float _SwayAmount, _FlutterAmount, _InkWidth;
#if defined(THEME_MAP_SHADOW)
    float4 _MapShadowRect;
    float4 _MapShadowParams;
#endif
CBUFFER_END
// set by ThemeStage (Somnia.Features.Map.ThemeContent): Time.timeSinceLevelLoad when the entrance settled, 1e9 while it runs
float _ThemeStageSettledTime;

#define THEME_RIM_EDGE float2(0.85, 0.91)
#define THEME_RIM_LIT  float2(0.18, 0.53)
#define THEME_LUMA half3(0.213, 0.715, 0.072)
#define THEME_GRID _PaletteGrid.xy

struct ThemeAttributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; float2 uv : TEXCOORD0; half4 color : COLOR; };
struct ThemeVaryings
{
    float4 positionCS : SV_POSITION;
    float3 positionWS : TEXCOORD0;
    half3 normalWS : TEXCOORD1;
    float2 uv : TEXCOORD2;
    float3 positionOS : TEXCOORD3;
    half smoothPart : TEXCOORD4;
};

float3 ThemeSunDir() { return normalize(_SunDir.xyz); }

// Vertex colour "Sway": r = weight, g = phase, b = slow .. fast (BGMaster ThemeSway.hlsl)
float3 ThemeSway(float3 positionWS, half4 sway)
{
    float t = _Time.y;
    float phase = sway.g * 6.2831853;
    float freq = lerp(1.5, 5.2, sway.b);
    float amount = lerp(_SwayAmount, _FlutterAmount, sway.b) * sway.r;
    float gust = 0.7 + 0.3 * sin(t * 0.43 + positionWS.x * 0.07);
    float2 wind = _Wind.xy;
    float main = sin(t * freq + phase) * gust;
    float side = sin(t * freq * 1.37 + phase * 2.3) * 0.35;
    positionWS.xz += wind * (amount * main) + float2(-wind.y, wind.x) * (amount * side);
    return positionWS;
}

// 0 while the theme's entrance runs, easing to 1 over a second once it settles (_LoopAfterEntrance), else 1
float ThemeLoopWeight()
{
    return _LoopAfterEntrance > 0.5 ? saturate(_Time.y - _ThemeStageSettledTime) : 1.0;
}

// Floating loop: x = metres, y = period (s); the phase comes from the object's position, so a part that also moves
// (an entrance flight) should start its bob after the entrance (_LoopAfterEntrance): it is still by then
float3 ThemeBob(float3 positionWS)
{
    float3 origin = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23);
    float phase = frac(dot(origin, float3(0.131, 0.071, 0.317))) * 6.2831853;
    positionWS.y += _Bob.x * sin(_Time.y * 6.2831853 / max(_Bob.y, 0.1) + phase) * ThemeLoopWeight();
    return positionWS;
}

float3 ThemeWorld(float3 positionOS, half4 color) { return ThemeBob(ThemeSway(TransformObjectToWorld(positionOS), color)); }

ThemeVaryings ThemeVert(ThemeAttributes v)
{
    ThemeVaryings o;
    o.positionWS = ThemeWorld(v.positionOS.xyz, v.color);
    o.positionCS = TransformWorldToHClip(o.positionWS);
    o.normalWS = TransformObjectToWorldNormal(v.normalOS);
    o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
    o.positionOS = v.positionOS.xyz;
    o.smoothPart = v.color.a;
    return o;
}

// _FacetMode 0 = vertex colour alpha decides (> .5 smooth), 1 = every face flat, 2 = every face smooth
half3 ThemeNormalWS(float3 positionWS, half3 normalWS, half smoothPart)
{
    float3 face = normalize(cross(ddy(positionWS), ddx(positionWS)));
    face = dot(face, GetWorldSpaceViewDir(positionWS)) < 0.0 ? -face : face;
    half rounded = _FacetMode > 1.5h ? 1.0h : (_FacetMode > 0.5h ? 0.0h : smoothPart);
    return rounded > 0.5h ? normalize(normalWS) : (half3)face;
}

// Painted swatch colour for a part whose uv points into its palette cell (BGMaster ThemeSurface.hlsl)
half3 ThemePalette(float2 uv, float3 positionOS)
{
    float phaseMargin = _PaletteTile.y;
    float paintMargin = _PaletteTile.z;
    bool mirror = _PaletteTile.w > 0.5;
    float2 c = uv * THEME_GRID;
    float2 cell = floor(c);
    float2 phase = (c - cell - phaseMargin) / (1.0 - 2.0 * phaseMargin);
    float3 p3 = positionOS * length(float3(UNITY_MATRIX_M._m00, UNITY_MATRIX_M._m10, UNITY_MATRIX_M._m20));
    float3 a = abs(cross(ddy(p3), ddx(p3)));
    float2 p = (a.x > 1.02 * max(a.y, a.z)) ? p3.zy : ((a.y * 1.02 >= a.z) ? p3.xz : p3.xy);
    float2 t = p / _PaletteTile.x + phase * (mirror ? 2.0 : 1.0);
    float2 f = mirror ? abs(frac(t * 0.5) * 2.0 - 1.0) : frac(t);
    float inner = 1.0 - 2.0 * paintMargin;
    float2 st = (cell + paintMargin + f * inner) / THEME_GRID;
    float2 k = inner / THEME_GRID;
    return SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, st, ddx(t) * k, ddy(t) * k).rgb;
}

half4 ThemeShade(ThemeVaryings i, half occlusion)
{
    half3 normal = ThemeNormalWS(i.positionWS, i.normalWS, i.smoothPart);
    half lit = saturate(dot(normal, (half3)ThemeSunDir())) * (1.0h - occlusion);
    half3 albedo;
    [branch] if (_PaletteCells > 0.5h)
        albedo = ThemePalette(i.uv, i.positionOS);
    else
        albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb;
    half luma = dot(albedo, THEME_LUMA);
    albedo = max(0, lerp(luma.xxx, albedo, _Saturation));
    half keyLevel = lerp(1.0h, _KeyLevel, _KeyResponse);
    half3 keyTint = lerp(half3(1, 1, 1), _KeyColor.rgb, _KeyResponse);
    half3 shade = albedo * _Shade.rgb + _ShadeFloor.rgb;
    half3 color = lerp(shade, albedo * _Mid.rgb, smoothstep(_Bands.x, _Bands.y, lit));
    color = lerp(color, albedo * _Sun.rgb * keyTint, smoothstep(_Bands.z, _Bands.w, lit));
    color = shade + (color - shade) * keyLevel;
    half3 eye = GetWorldSpaceNormalizeViewDir(i.positionWS);
    half edge = 1 - saturate(dot(eye, normal));
    color += smoothstep(THEME_RIM_EDGE.x, THEME_RIM_EDGE.y, edge) * smoothstep(THEME_RIM_LIT.x, THEME_RIM_LIT.y, lit) * _Rim.rgb * keyLevel;
    #if defined(_GLASS_STRIPES)
    if (i.uv.x >= _GlassRect.x && i.uv.x < _GlassRect.y && i.uv.y >= _GlassRect.z && i.uv.y < _GlassRect.w)
    {
        float horizontal = abs(normal.x) > abs(normal.z) ? i.positionWS.z : i.positionWS.x;
        float stripe = frac(horizontal * .50 + i.positionWS.y * .35);
        half glass = .16 + .25 * smoothstep(.62, .64, stripe) * (1 - smoothstep(.85, .87, stripe));
        color = lerp(color, _GlassColor.rgb, glass);
    }
    #endif
    #if defined(_WATER_GLINT)
    if (normal.y > .8h)
    {
        float2 p = i.positionWS.xz;
        p += float2(_Time.y * .17, .045 * sin(_Time.y * .83 + p.x * .52));
        float band = sin(p.y * 12.7 + 1.25 * sin(p.x * 1.13));
        float islands = sin(p.x * 3.83 + sin(p.y * 2.7)) + .39 * sin(p.x * 7.57 - p.y);
        half streak = smoothstep(.93, .985, band) * smoothstep(.56, .86, islands);
        color = lerp(color, _WaterColor.rgb, streak * .72);
    }
    #endif
    color = 0.18h * pow(max(color, 1e-4h) / 0.18h, _Contrast);
    return half4(color, 1);
}

#if defined(THEME_MAP_SHADOW)
float2 ThemeShadowUV(float3 world)
{
    float3 sun = ThemeSunDir();
    float2 ground = world.xz - world.y * (sun.xz / max(sun.y, 0.05));
    return (ground - _MapShadowRect.xy) * _MapShadowRect.zw;
}

// MapGroundShadowMap's light-space height map (the test of the game's HarborCel)
half ThemeGroundOcclusion(float3 world)
{
    float2 uv = ThemeShadowUV(world);
    if (_MapShadowParams.y <= 0 || any(uv <= 0) || any(uv >= 1)) return 0;
    float receiver = (world.y - _MapShadowParams.x + .035) * _MapShadowParams.y + 1.0 / 255.0;
    float texel = _MapShadowParams.z;
    float2 pixel = uv / texel - .5;
    float2 corner = (floor(pixel) + .5) * texel;
    float2 f = frac(pixel);
    float4 h = float4(
        SAMPLE_TEXTURE2D(_MapShadowHeights, sampler_MapShadowHeights, corner).r,
        SAMPLE_TEXTURE2D(_MapShadowHeights, sampler_MapShadowHeights, corner + float2(texel, 0)).r,
        SAMPLE_TEXTURE2D(_MapShadowHeights, sampler_MapShadowHeights, corner + float2(0, texel)).r,
        SAMPLE_TEXTURE2D(_MapShadowHeights, sampler_MapShadowHeights, corner + texel).r);
    float4 blocked = step(receiver, h);
    return lerp(lerp(blocked.x, blocked.y, f.x), lerp(blocked.z, blocked.w, f.x), f.y);
}

struct ThemeHeightVaryings { float4 positionCS : SV_POSITION; float height : TEXCOORD0; };
ThemeHeightVaryings ThemeHeightVert(ThemeAttributes v)
{
    ThemeHeightVaryings o;
    float3 world = TransformObjectToWorld(v.positionOS.xyz);   // rest pose: the map draws the height map once
    o.positionCS = float4(ThemeShadowUV(world) * 2 - 1, .5, 1);
    #if UNITY_UV_STARTS_AT_TOP
        o.positionCS.y = -o.positionCS.y;
    #endif
    o.height = (world.y - _MapShadowParams.x) * _MapShadowParams.y;
    return o;
}
half4 ThemeHeightFrag(ThemeHeightVaryings i) : SV_Target { return half4(saturate(i.height), 0, 0, 1); }
#endif

half4 Theme2DFrag(ThemeVaryings i) : SV_Target
{
    half occlusion = 0;
    #if defined(THEME_MAP_SHADOW)
        occlusion = ThemeGroundOcclusion(i.positionWS) * smoothstep(0.15h, 0.6h, normalize(i.normalWS).y);
    #endif
    return ThemeShade(i, occlusion);
}

half4 ThemeForwardFrag(ThemeVaryings i) : SV_Target { return ThemeShade(i, 0); }

// Inverted hull: back faces pushed out along the normal by _InkWidth pixels at 1080 lines
struct ThemeInkVaryings { float4 positionCS : SV_POSITION; };
ThemeInkVaryings ThemeInkVert(ThemeAttributes v)
{
    ThemeInkVaryings o;
    float4 cs = TransformWorldToHClip(ThemeWorld(v.positionOS.xyz, v.color));
    float2 dir = mul((float3x3)UNITY_MATRIX_VP, TransformObjectToWorldNormal(v.normalOS)).xy;
    float len = length(dir);
    dir = len > 1e-5 ? dir / len : float2(0, 0);
    cs.xy += dir * (_InkWidth * _ScreenParams.y / 1080.0) * 2.0 / _ScreenParams.xy * cs.w;
    o.positionCS = cs;
    return o;
}
half4 ThemeInkFrag(ThemeInkVaryings i) : SV_Target
{
    clip(_InkWidth - 0.01);
    return half4(_InkColor.rgb, 1);
}
#endif
