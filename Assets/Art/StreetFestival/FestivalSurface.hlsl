#ifndef FESTIVAL_SURFACE_INCLUDED
#define FESTIVAL_SURFACE_INCLUDED

// Vertex-sharing surface helpers for the festival props (see fest_kit.py "Vertex sharing").
// Unity duplicates a vertex wherever its normal or UV differs, so the props carry neither per face:
//  * flat parts (Sway alpha 0) export shared, smoothed normals; the face normal is rebuilt here from
//    screen-space derivatives of the position (exact per triangle: helper lanes stay on the same triangle);
//  * every part has one UV inside its FestivalColors swatch cell; its offset inside the cell is the texture
//    phase. The cell's tileable 228 px square is projected on the face's dominant object-space axis,
//    2.2 m per tile (fest_kit METERS_PER_CELL), exactly like the old per-face UVs.

#define FESTIVAL_GRID float2(8.0, 4.0)
#define FESTIVAL_MARGIN (14.0 / 256.0)
#define FESTIVAL_INNER (1.0 - 2.0 * FESTIVAL_MARGIN)
#define FESTIVAL_METRES 2.2

// World normal: interpolated for smooth parts, derivative face normal (turned to the viewer) for flat ones.
// Derivatives are taken unconditionally so this is safe in any control flow.
half3 FestivalNormalWS(float3 positionWS, half3 normalWS, half smoothPart)
{
    float3 face = normalize(cross(ddy(positionWS), ddx(positionWS)));
    face = dot(face, GetWorldSpaceViewDir(positionWS)) < 0.0 ? -face : face;
    return smoothPart > 0.5h ? normalize(normalWS) : (half3)face;
}

// Painted swatch colour for a part whose uv points into its palette cell.
half3 FestivalPalette(TEXTURE2D_PARAM(tex, samp), float2 uv, float3 positionOS)
{
    float2 cellUV = uv * FESTIVAL_GRID;
    float2 cell = floor(cellUV);
    float2 phase = (cellUV - cell - FESTIVAL_MARGIN) / FESTIVAL_INNER;
    float3 a = abs(cross(ddy(positionOS), ddx(positionOS)));
    // Unity object space is Y-up: keep "v" vertical on walls (wood grain runs horizontally, as in Blender).
    // 2 % bias: 45-degree facets (octagons, chamfers) tie between two axes; without it derivative noise
    // would flip the projection from pixel to pixel. With it every tie resolves the same way.
    float2 p = (a.x > 1.02 * max(a.y, a.z)) ? positionOS.zy : ((a.y * 1.02 >= a.z) ? positionOS.xz : positionOS.xy);
    float2 t = p / FESTIVAL_METRES + phase;
    float2 st = (cell + FESTIVAL_MARGIN + frac(t) * FESTIVAL_INNER) / FESTIVAL_GRID;
    float2 k = FESTIVAL_INNER / FESTIVAL_GRID;   // gradients of the unwrapped coordinate: no mip seam at frac()
    return SAMPLE_TEXTURE2D_GRAD(tex, samp, st, ddx(t) * k, ddy(t) * k).rgb;
}

#endif
