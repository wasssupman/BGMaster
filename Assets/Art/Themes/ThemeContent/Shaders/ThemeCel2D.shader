Shader "BGMaster/Theme Cel 2D"
{
    // Casts and receives the map's static ground shadows (MapGroundShadowMap).
    // Shared by the BGMaster themes (SkyIsland, ApricotHarborPlaza, ...); see ThemeCel2D.hlsl. Theme values live in
    // the materials. Set _InkWidth 0 and disable the SRPDefaultUnlit pass on materials without an outline.
    Properties
    {
        [MainTexture] _BaseMap("Painted surfaces", 2D) = "white" {}
        _Shade("Shadow tint", Color) = (0.34,0.29,0.56,1)
        _Mid("Half-light tint", Color) = (0.64,0.60,0.86,1)
        _Sun("Lit tint", Color) = (1.0,0.96,0.92,1)
        _ShadeFloor("Shadow floor (added to every shadow)", Color) = (0.09985,0.08610,0.18975,1)
        _Saturation("Painted saturation", Range(0.5,1.6)) = 1.15
        _Rim("Rim glint", Color) = (0.11,0.08,0.05,1)
        _Bands("Band thresholds: half-light from, to; lit from, to", Vector) = (0.15,0.17,0.52,0.545)
        _SunDir("Towards the sun (world)", Vector) = (-0.42,0.8,-0.48,0)
        _KeyResponse("Sun level and tint response (0 = level 1, white)", Range(0,1)) = 1
        _KeyLevel("Sun level (Theme Cel key intensity)", Range(0,2)) = 1
        _KeyColor("Sun tint", Color) = (1,1,1,1)
        _Contrast("Contrast (log space, 1 = none)", Range(0.8,1.3)) = 1
        _Wind("Wind direction (x, z)", Vector) = (0.94,0.34,0,0)
        _SwayAmount("Sway (m)", Range(0,0.4)) = 0
        _FlutterAmount("Flutter (m)", Range(0,0.3)) = 0
        _Bob("Floating bob: metres, period (s)", Vector) = (0,6,0,0)
        [ToggleUI] _LoopAfterEntrance("Bob starts after the theme entrance", Float) = 0
        [ToggleUI] _PaletteCells("Palette cells (uv = swatch cell, painted by projection)", Float) = 0
        [Enum(VertexAlpha,0,Facets,1,Smooth,2)] _FacetMode("Face normals", Float) = 0
        _PaletteTile("Palette tile: metres, phase margin, paint margin, mirror", Vector) = (2.2,0.0546875,0.0546875,0)
        _PaletteGrid("Palette cells: across, down", Vector) = (8,4,0,0)
        [Toggle(_WATER_GLINT)] _Water("Canal glints on upward faces", Float) = 0
        [Toggle(_GLASS_STRIPES)] _Glass("Glass stripes inside the uv rect", Float) = 0
        _GlassRect("Glass uv rect: xMin, xMax, yMin, yMax", Vector) = (0.25,0.375,0.75,1)
        _GlassColor("Glass colour", Color) = (0.537,0.774,0.849,1)
        _WaterColor("Canal glint colour", Color) = (0.780,0.955,0.931,1)
        _InkColor("Outline colour", Color) = (0.12,0.10,0.22,1)
        _InkWidth("Outline width (px at 1080 lines, 0 = none)", Range(0,6)) = 0
        [HideInInspector][NoScaleOffset] _MapShadowHeights("Static shadow heights", 2D) = "black" {}
        [HideInInspector] _MapShadowRect("Shadow area", Vector) = (0,0,0,0)
        [HideInInspector] _MapShadowParams("Shadow height range and texel", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #define THEME_MAP_SHADOW
        #include "ThemeCel2D.hlsl"
        ENDHLSL
        Pass
        {
            Name "ThemeCel2D"
            Tags { "LightMode"="Universal2D" }
            HLSLPROGRAM
            #pragma vertex ThemeVert
            #pragma fragment Theme2DFrag
            #pragma shader_feature_local_fragment _ _WATER_GLINT
            #pragma shader_feature_local_fragment _ _GLASS_STRIPES
            ENDHLSL
        }
        Pass
        {
            Name "ThemeCelForward"
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex ThemeVert
            #pragma fragment ThemeForwardFrag
            #pragma shader_feature_local_fragment _ _WATER_GLINT
            #pragma shader_feature_local_fragment _ _GLASS_STRIPES
            ENDHLSL
        }
        Pass
        {
            Name "ThemeInk"
            Tags { "LightMode"="SRPDefaultUnlit" }
            Cull Front
            HLSLPROGRAM
            #pragma vertex ThemeInkVert
            #pragma fragment ThemeInkFrag
            ENDHLSL
        }
        Pass
        {
            Name "MapGroundShadowCaster"
            Tags { "LightMode"="MapGroundShadowCaster" }
            Cull Off ZWrite Off ZTest Always
            Blend One One
            BlendOp Max
            ColorMask R
            HLSLPROGRAM
            #pragma vertex ThemeHeightVert
            #pragma fragment ThemeHeightFrag
            ENDHLSL
        }
    }
}
