"""City Festival palette: 32 painted swatches (8 x 4 cells of CityColors.png), linear-ish sRGB 0..1.

Art direction (stylized-style): architecture is desaturated blue-grey (stable rectangles), the festival layer
carries the saturated accents (neon pink / cyan / lemon, safety orange at the road closure) so the eye reads
"party on top of a city". KIND picks the painted texture of the cell (fest_textures.paint_swatch).
Index constants are used by city_props.py.
"""
PALETTE = [
    # row 0: ground and masonry
    (0.17, 0.18, 0.23), (0.30, 0.31, 0.37), (0.60, 0.61, 0.64), (0.74, 0.70, 0.64),
    (0.86, 0.85, 0.82), (0.60, 0.31, 0.26), (0.41, 0.21, 0.20), (0.36, 0.38, 0.46),
    # row 1: metal, glass, paint
    (0.20, 0.22, 0.28), (0.48, 0.52, 0.59), (0.79, 0.81, 0.85), (0.21, 0.37, 0.52),
    (0.46, 0.66, 0.78), (0.13, 0.53, 0.57), (0.17, 0.22, 0.41), (0.94, 0.93, 0.90),
    # row 2: festival accents
    (0.95, 0.27, 0.56), (0.16, 0.78, 0.87), (0.98, 0.84, 0.24), (0.52, 0.32, 0.79),
    (0.97, 0.47, 0.12), (0.87, 0.21, 0.22), (0.88, 0.84, 0.74), (0.10, 0.10, 0.12),
    # row 3: nature, wood, light
    (0.55, 0.81, 0.27), (0.25, 0.55, 0.33), (0.15, 0.36, 0.27), (0.63, 0.45, 0.29),
    (1.00, 0.83, 0.56), (1.00, 0.36, 0.71), (0.36, 0.94, 1.00), (0.58, 0.58, 1.00),
]
KIND = [
    "stone", "stone", "stone", "stone", "stone", "stone", "stone", "plain",
    "plain", "plain", "plain", "plain", "plain", "plain", "cloth", "plain",
    "cloth", "cloth", "cloth", "cloth", "plain", "plain", "cloth", "plain",
    "foliage", "foliage", "foliage", "wood", "glow", "glow", "glow", "glow",
]
(ASPHALT_DARK, ASPHALT, CONCRETE, CONCRETE_WARM, CURB, BRICK, BRICK_DARK, SLATE,
 STEEL_DARK, STEEL, ALU, GLASS, GLASS_LIGHT, TEAL, NAVY, WHITE,
 PINK, CYAN, LEMON, VIOLET, ORANGE, RED, CANVAS, RUBBER,
 LIME, LEAF, LEAF_DARK, WOOD, BULB, NEON_PINK, NEON_CYAN, SCREEN) = range(32)
