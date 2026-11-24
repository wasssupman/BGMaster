#ifndef HARBOR_SURFACE_INCLUDED
#define HARBOR_SURFACE_INCLUDED

// Shared-vertex harbor meshes (ArtSource/ApricotHarbor/Source/harbor_optimize.py). Unity duplicates a vertex
// wherever its normal or uv differs; the optimised FBX therefore carry smoothed, shared normals and ONE uv per
// connected part and palette cell. With _PaletteCells on, HarborCel rebuilds what those vertices no longer hold:
//  * the facet normal, from screen-space derivatives (exact per triangle: helper lanes stay on the triangle);
//  * the painted swatch: the cell comes from the uv, the uv's offset inside the cell is the texture phase, and the
//    cell's painted square is projected on the facet's dominant object axis at the original ~4.3 m per cell,
//    mirror-tiled because the harbor swatches are not periodic.

#define HARBOR_GRID float2(8.0, 4.0)
#define HARBOR_PHASE_MARGIN 0.06    // harbor_optimize.py PHASE_MARGIN: where a part's uv sits inside its cell
#define HARBOR_PAINT_MARGIN 0.05    // painted square used for tiling (the original uvs stayed >= 0.045 inside)
#define HARBOR_TILE_METRES 3.87     // 0.9 of a cell at the original 4.3 m per cell (same texel density)

float3 HarborFacetNormalWS(float3 positionWS)
{
    float3 n = normalize(cross(ddy(positionWS), ddx(positionWS)));
    return dot(n, GetWorldSpaceViewDir(positionWS)) < 0.0 ? -n : n;
}

half3 HarborPalette(TEXTURE2D_PARAM(tex, samp), float2 uv, float3 positionOS)
{
    float2 c = uv * HARBOR_GRID;
    float2 cell = floor(c);
    float2 phase = (c - cell - HARBOR_PHASE_MARGIN) / (1.0 - 2.0 * HARBOR_PHASE_MARGIN);
    // metres: the FBX nodes may carry the unit scale instead of the vertices
    float3 p3 = positionOS * length(float3(UNITY_MATRIX_M._m00, UNITY_MATRIX_M._m10, UNITY_MATRIX_M._m20));
    float3 a = abs(cross(ddy(p3), ddx(p3)));
    // 2 % bias: 45-degree facets tie between two axes; derivative noise must not flip the projection per pixel
    float2 p = (a.x > 1.02 * max(a.y, a.z)) ? p3.zy : ((a.y * 1.02 >= a.z) ? p3.xz : p3.xy);
    float2 t = p / HARBOR_TILE_METRES + phase * 2.0;
    float2 m = abs(frac(t * 0.5) * 2.0 - 1.0);       // mirrored tiling
    const float inner = 1.0 - 2.0 * HARBOR_PAINT_MARGIN;
    float2 st = (cell + HARBOR_PAINT_MARGIN + m * inner) / HARBOR_GRID;
    float2 k = inner / HARBOR_GRID;                  // gradients of the unwrapped coordinate: no mip seam at the folds
    return SAMPLE_TEXTURE2D_GRAD(tex, samp, st, ddx(t) * k, ddy(t) * k).rgb;
}

#endif
