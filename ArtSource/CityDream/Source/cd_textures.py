"""CityDream: fit Codex's paintings (Textures/src/*.png) into the theme textures (Textures/T_CD_*.png).

    python3 ArtSource/CityDream/Source/cd_textures.py

Scripts only fit what Codex painted (all-images-via-codex): tiles are made seamless by cross-fading each painting with
its half-offset copy toward the edges, then resized; the atlases are Codex's paintings resized and packed into cells
(the bus "panel" cell is a crop of Codex's bus bay). Sizes follow the mobile budget (CLAUDE.md §2).
"""
from pathlib import Path

import numpy as np
from PIL import Image

THEME = Path(__file__).resolve().parents[1]
SRC = THEME / "Textures" / "src"
OUT = THEME / "Textures"

TILES = {  # source -> (texture, size)
    # polish 3 (user: "도로의 질감"): Codex's calmer asphalt2 (the concept's road) replaces the blotchy first one
    "asphalt2": ("T_CD_Asphalt", 1024), "sidewalk": ("T_CD_Sidewalk", 1024), "curb": ("T_CD_Curb", 512),
    "brick_red": ("T_CD_BrickRed", 1024), "stone": ("T_CD_Stone", 512), "lawn": ("T_CD_Lawn", 1024),
    "iron_green": ("T_CD_IronGreen", 512), "iron_black": ("T_CD_IronBlack", 512), "road_paint": ("T_CD_Paint", 512),
    "foliage": ("T_CD_Foliage", 1024), "tile_white": ("T_CD_TileWhite", 512),
}
CONTRAST = {"foliage": 1.25}          # polish 2: asphalt 1.35 read as blotchy noise next to the concept's calm road
# Unity draft 2 (20261210-150523): the crowns read dark next to the concept's warm-lit leaves; the lawn too acid
TINT = {"foliage": (1.30, 1.22, 0.95), "lawn": (0.88, 0.86, 0.74),
        # polish 1: the railings and lamp posts read black in the dusk shade; the concept's are a clear bottle green
        "iron_green": (1.45, 1.5, 1.35),
        # polish 2: near-black iron plus the black outline merged into black masses; the concept paints dark slate
        "iron_black": (1.7, 1.62, 1.68), "asphalt2": (1.04, 1.2, 0.95),
        "tile_white": (0.66, 0.56, 0.50)}
# iron (1.9, 1.9, 2.1) read blue. Polish 3: green iron (1.55, 1.75, 1.45) and the asphalt read more saturated than
# the concept's grey-green ironwork and lilac-grey road (measured road mean: concept 96/65/106, Unity 92/52/112). the stair pit's white tile flared white under its light; the concept's pit
# walls are dark and warm


def load(name):
    return np.asarray(Image.open(SRC / f"{name}.png").convert("RGB")).astype(np.float32) / 255.0


def save(a, name, size):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    im.save(OUT / f"{name}.png")
    return name


def seamless(a):
    """Cross-fade with the half-offset copy toward the edges: the edges come from the copy's (seamless) middle."""
    h, w, _ = a.shape
    b = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
    yy = np.abs(np.linspace(-1, 1, h))[:, None]
    xx = np.abs(np.linspace(-1, 1, w))[None, :]
    t = np.clip((np.maximum(yy, xx) - 0.55) / 0.4, 0, 1)[..., None]
    return a * (1 - t) + b * t


def contrast(a, k):
    m = a.mean((0, 1), keepdims=True)
    return m + (a - m) * k


def atlas(cells, n, size):
    """cells: {(col, row): image array}; n x n grid of square cells, row 0 at the top."""
    c = size // n
    out = np.zeros((size, size, 3), np.float32)
    for (col, row), a in cells.items():
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((c, c), Image.LANCZOS)
        out[row * c:(row + 1) * c, col * c:(col + 1) * c] = np.asarray(im).astype(np.float32) / 255.0
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for src, (name, size) in TILES.items():
        if not (SRC / f"{src}.png").exists():
            continue
        a = seamless(load(src))
        if src in CONTRAST:
            a = contrast(a, CONTRAST[src])
        if src in TINT:
            a = a * np.array(TINT[src], np.float32)
        made.append(save(a, name, (size, size)))
        if src == "road_paint":                          # polish 4: the double yellow (Codex's paint, tinted)
            made.append(save(a * np.array((1.0, 0.76, 0.2), np.float32), "T_CD_PaintYellow", (size, size)))
    made.append(save(atlas({(0, 0): load("bay_red_lit"), (1, 0): load("bay_red_dark"),
                            (0, 1): load("bay_tan_lit"), (1, 1): load("bay_tan_dark")}, 2, 2048), "T_CD_Bays", (2048, 2048)))
    made.append(save(atlas({(0, 0): load("shop_diner"), (1, 0): load("shop_laundromat"),
                            (0, 1): load("shop_deli"), (1, 1): load("shop_closed")}, 2, 2048), "T_CD_Shops", (2048, 2048)))
    def whiter(a):
        # polish 3: the bus body read pink; the concept's bus is a cool lilac white. Light pixels lose half their
        # saturation and cool slightly (colour correction of Codex's painting)
        lum = a.mean(-1, keepdims=True)
        t = np.clip((lum - 0.45) / 0.2, 0, 1) * 0.6
        return a * (1 - t) + (lum * np.array([0.98, 0.98, 1.04], np.float32)) * t
    bay = whiter(load("bus_bay"))
    h = bay.shape[0]
    panel = bay[int(h * 0.80):int(h * 0.97)]                 # the white body below the blue stripe
    made.append(save(atlas({(0, 0): bay, (1, 0): whiter(load("bus_front")), (0, 1): whiter(load("bus_rear")), (1, 1): panel}, 2, 1024),
                     "T_CD_Bus", (1024, 1024)))
    made.append(save(load("prop_sheet"), "T_CD_Props", (1024, 1024)))
    print("TEXTURES", ", ".join(made))


main()
