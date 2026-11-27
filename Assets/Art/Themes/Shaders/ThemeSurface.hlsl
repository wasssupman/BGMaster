#ifndef THEME_SURFACE_INCLUDED
#define THEME_SURFACE_INCLUDED

// Surface helpers for shared-vertex theme meshes (fest_kit.py "Vertex sharing", harbor_optimize.py).
// Unity duplicates a vertex wherever its normal or uv differs, so the meshes carry neither per face:
//  * the facet normal is rebuilt from screen-space derivatives of the position (exact per triangle);
//  * each part has ONE uv inside its palette cell (8 x 4 grid). The uv's offset inside the cell is the texture
//    phase; the cell's painted square is projected on the facet's dominant object axis.
// Needs _FacetMode, _PaletteTile and _PaletteGrid in the including shader's UnityPerMaterial CBUFFER.
//   _FacetMode    0 = vertex colour alpha decides (alpha > .5 = smooth part), 1 = every face flat, 2 = every face smooth
//   _PaletteTile  x = metres per tile, y = phase margin (where a part's uv sits inside its cell),
//                 z = paint margin (painted square used for tiling), w = 1 mirror-tiled (non-periodic swatches)
//   Festival kit: (2.2, 14/256, 14/256, 0)     Harbor: (3.87, 0.06, 0.05, 1)

#define THEME_GRID _PaletteGrid.xy   // palette cells across and down the atlas (8 x 4 in every theme so far)

// Derivatives are taken unconditionally so this is safe in any control flow.
half3 ThemeNormalWS(float3 positionWS, half3 normalWS, half smoothPart)
{
    float3 face = normalize(cross(ddy(positionWS), ddx(positionWS)));
    face = dot(face, GetWorldSpaceViewDir(positionWS)) < 0.0 ? -face : face;
    half rounded = _FacetMode > 1.5h ? 1.0h : (_FacetMode > 0.5h ? 0.0h : smoothPart);
    return rounded > 0.5h ? normalize(normalWS) : (half3)face;
}

// Painted swatch colour for a part whose uv points into its palette cell.
half3 ThemePalette(TEXTURE2D_PARAM(tex, samp), float2 uv, float3 positionOS)
{
    float phaseMargin = _PaletteTile.y;
    float paintMargin = _PaletteTile.z;
    bool mirror = _PaletteTile.w > 0.5;
    float2 c = uv * THEME_GRID;
    float2 cell = floor(c);
    float2 phase = (c - cell - phaseMargin) / (1.0 - 2.0 * phaseMargin);
    // metres: the FBX nodes may carry the unit scale instead of the vertices
    float3 p3 = positionOS * length(float3(UNITY_MATRIX_M._m00, UNITY_MATRIX_M._m10, UNITY_MATRIX_M._m20));
    float3 a = abs(cross(ddy(p3), ddx(p3)));
    // Unity object space is Y-up: keep "v" vertical on walls. 2 % bias: 45-degree facets tie between two axes;
    // without it derivative noise would flip the projection from pixel to pixel.
    float2 p = (a.x > 1.02 * max(a.y, a.z)) ? p3.zy : ((a.y * 1.02 >= a.z) ? p3.xz : p3.xy);
    float2 t = p / _PaletteTile.x + phase * (mirror ? 2.0 : 1.0);
    float2 f = mirror ? abs(frac(t * 0.5) * 2.0 - 1.0) : frac(t);
    float inner = 1.0 - 2.0 * paintMargin;
    float2 st = (cell + paintMargin + f * inner) / THEME_GRID;
    float2 k = inner / THEME_GRID;   // gradients of the unwrapped coordinate: no mip seam at the folds
    return SAMPLE_TEXTURE2D_GRAD(tex, samp, st, ddx(t) * k, ddy(t) * k).rgb;
}

#endif
