"""Steampunk airship dock palette: 32 painted swatches (8 x 4 cells of T_SteamColors_BC.png), sRGB 0..1.

Art direction (PRODUCTION.md 화풍, Apricot Harbor + The Dragon Prince): saturated but soft; brass, copper and amber
lamp glow against verdigris teal-green, weathered wood, cream canvas with red patches, blue-grey iron; shadows go
cool in the shader, never black. KIND picks the painted texture of the cell (fest_textures.paint_swatch).
Only the non-landmark props use this atlas; the 7 landmarks have their own textures (steam_textures.py).
"""
PALETTE = [
    # row 0: wood, rope, sacks
    (0.33, 0.20, 0.14), (0.55, 0.35, 0.21), (0.74, 0.53, 0.33), (0.62, 0.26, 0.18),
    (0.70, 0.50, 0.30), (0.78, 0.66, 0.46), (0.80, 0.70, 0.52), (0.93, 0.86, 0.70),
    # row 1: metals
    (0.17, 0.19, 0.27), (0.31, 0.35, 0.44), (0.52, 0.57, 0.66), (0.26, 0.36, 0.48),
    (0.86, 0.63, 0.25), (0.98, 0.83, 0.47), (0.76, 0.42, 0.24), (0.36, 0.64, 0.56),
    # row 2: paint, rubber, glass
    (0.19, 0.53, 0.53), (0.12, 0.32, 0.36), (0.74, 0.25, 0.20), (0.48, 0.15, 0.14),
    (0.95, 0.91, 0.80), (0.14, 0.13, 0.16), (0.22, 0.30, 0.42), (0.95, 0.76, 0.76),
    # row 3: clouds, sky, leather, light
    (0.80, 0.74, 0.92), (0.99, 0.82, 0.66), (0.55, 0.70, 0.93), (0.45, 0.27, 0.18),
    (1.00, 0.70, 0.30), (1.00, 0.86, 0.52), (1.00, 0.62, 0.30), (0.98, 0.97, 0.95),
]
KIND = [
    "wood", "wood", "wood", "wood", "wood", "cloth", "cloth", "cloth",
    "stone", "stone", "plain", "plain", "plain", "plain", "plain", "plain",
    "plain", "plain", "plain", "plain", "cloth", "plain", "plain", "plain",
    "plain", "plain", "plain", "cloth", "glow", "glow", "glow", "plain",
]
(WOOD_DARK, WOOD, WOOD_LIGHT, WOOD_RED, CRATE, ROPE, BURLAP, CANVAS,
 IRON_DARK, IRON, IRON_LIGHT, STEEL_BLUE, BRASS, BRASS_LIGHT, COPPER, VERDIGRIS,
 TEAL, TEAL_DARK, RED, RED_DARK, CREAM, RUBBER, GLASS, CLOUD_PINK,
 CLOUD_LAV, CLOUD_PEACH, SKY, LEATHER, AMBER, LAMP, WINDOW, STEAM) = range(32)
