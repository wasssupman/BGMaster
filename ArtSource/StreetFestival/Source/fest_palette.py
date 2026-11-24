"""Shared palette definition for FestivalColors.png (8 columns x 4 rows, row 0 at the top).

Swatch index = row * 8 + column. Used by fest_textures.py (painting) and fest_kit.py (UV placement).
"""

PALETTE = [
    # row 0 - timber, stone, plaster
    (0.30, 0.18, 0.13), (0.52, 0.31, 0.19), (0.76, 0.55, 0.34), (0.31, 0.30, 0.40),
    (0.55, 0.52, 0.60), (0.80, 0.74, 0.69), (0.94, 0.86, 0.71), (0.56, 0.23, 0.22),
    # row 1 - festival reds and golds, teals
    (0.74, 0.11, 0.17), (0.91, 0.31, 0.18), (0.98, 0.56, 0.16), (0.97, 0.77, 0.26),
    (0.99, 0.93, 0.77), (0.07, 0.33, 0.38), (0.13, 0.58, 0.60), (0.53, 0.85, 0.75),
    # row 2 - dusk cools and foliage
    (0.18, 0.17, 0.39), (0.39, 0.23, 0.56), (0.67, 0.57, 0.85), (0.96, 0.57, 0.69),
    (0.79, 0.21, 0.51), (0.13, 0.33, 0.25), (0.28, 0.58, 0.31), (0.63, 0.80, 0.31),
    # row 3 - cloth, metal, fruit, glow
    (0.95, 0.93, 0.88), (0.17, 0.16, 0.21), (0.79, 0.61, 0.26), (0.71, 0.39, 0.23),
    (0.86, 0.17, 0.15), (0.98, 0.63, 0.13), (0.46, 0.15, 0.43), (1.00, 0.83, 0.47),
]

KIND = [
    "wood", "wood", "wood", "stone", "stone", "stone", "plain", "plain",
    "cloth", "cloth", "cloth", "cloth", "cloth", "cloth", "cloth", "cloth",
    "plain", "cloth", "cloth", "cloth", "cloth", "foliage", "foliage", "foliage",
    "cloth", "plain", "plain", "plain", "plain", "plain", "cloth", "glow",
]

# Friendly names -> swatch index
W_DARK, W_MID, W_LIGHT, ST_DARK, ST_MID, ST_LIGHT, PLASTER, ROOF = range(0, 8)
CRIMSON, RED_ORANGE, ORANGE, GOLD, CREAM, TEAL_DARK, TEAL, MINT = range(8, 16)
INDIGO, VIOLET, LAVENDER, PINK, MAGENTA, LEAF_DARK, LEAF, LIME = range(16, 24)
CLOTH, IRON, BRASS, COPPER, FRUIT_RED, FRUIT_ORANGE, PURPLE, GLOW = range(24, 32)
