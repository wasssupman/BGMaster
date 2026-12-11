"""TrainPlatform: fit Codex's paintings (Textures/src/*.png) into the theme textures (Textures/T_TP_*.png).

    python3 ArtSource/TrainPlatform/Source/tp_textures.py

Scripts only fit what Codex painted (CLAUDE.md, all-images-via-codex): tiles are made seamless by cross-fading each
painting with its half-offset copy toward the edges, then resized; the platform and the two sheets are resized only.
Texture sizes follow the mobile budget (CLAUDE.md §2): 1024 for big tiled surfaces, 512 for small ones.
"""
from pathlib import Path

import numpy as np
from PIL import Image

THEME = Path(__file__).resolve().parents[1]
SRC = THEME / "Textures" / "src"
OUT = THEME / "Textures"

# 2026-12-11: a brushier repaint of the roof and side (src/carroof_b.png, carbody_b.png, stretched 2.4 / 1.8) read as
# dirt (user "존나 지저분해 보이는데"): the calm first tiles stay
# source -> (texture name, size (w, h), seamless tile?)
PLAN = {
    "concrete": ("T_TP_Concrete", (1024, 1024), True),
    "ballast": ("T_TP_Ballast", (1024, 1024), True),
    "metal": ("T_TP_Metal", (512, 512), True),
    "ground": ("T_TP_Ground", (1024, 1024), True),
    "town": ("T_TP_Town", (512, 512), True),
    "foliage": ("T_TP_Foliage", (1024, 1024), True),
    "wood": ("T_TP_Wood", (512, 512), True),
    "tactile": ("T_TP_Tactile", (512, 512), True),
    "carbody": ("T_TP_CarBody", (1024, 1024), True),
    "carroof": ("T_TP_CarRoof", (512, 512), True),
    "platform": ("T_TP_Platform", (2048, 1024), False),
    "train_sheet": ("T_TP_TrainSheet", (1024, 1024), False),
    "prop_sheet": ("T_TP_PropSheet", (1024, 1024), False),
    # NYC restyle (2026-12-08)
    "nyc_sheet": ("T_TP_NYCSheet", (1024, 1024), False),
    "train_graffiti": ("T_TP_TrainGraffiti", (1024, 1024), False),
    "brick": ("T_TP_Brick", (512, 512), True),
    # HQ pass (concept_nyc_hq_20261208-005231): sixteen painted slabs, prop sheet 2, the additive light shaft
    # polish (user 2026-12-08 "바닥 판 그림이 위장무늬처럼"): repainted calm, fine-grained, with worn edge bands
    "slab_atlas_b": ("T_TP_Slabs", (1024, 1024), False),
    # the fire cabinet's hose window (Tripo prop decal, tp_tripo_post.py)
    "hose_window": ("T_TP_HoseWindow", (512, 512), False),
    "nyc_sheet2": ("T_TP_NYCSheet2", (1024, 1024), False),
    "light_shaft": ("T_TP_LightShaft", (256, 256), False),
}


# Unity draft 1 (2026-12-07): the roof read dark brown against the concept's light warm grey roofs
TINT = {"carroof": ((0.86, 0.85, 0.83), 0.45),
        # polish 3 (New York subway look): the off-white car skin pulled toward brushed stainless steel
        "carbody": ((0.70, 0.73, 0.77), 0.55)}
# draft 2: the platform painting read as one flat beige next to the concept's blotchy floor: stretch its contrast
CONTRAST = {"platform": 1.9, "carbody": 1.5, "carroof": 1.4, "concrete": 1.4,
            # HQ pass: Codex's slabs are calmer than the concept's floor
            "slab_atlas": 1.35}
# HQ pass 2 (Unity 011823 next to the concept): the colours matched but the train, roof, stair and slabs read as even
# flat fills where the concept paints big light and violet blotches: stretch the brushwork further
CONTRAST.update({"carbody": 2.0, "carroof": 2.4, "concrete": 1.8, "slab_atlas": 1.9})
# the calm repaint keeps its own contrast; stretching it 1.9x brought the blotches back
CONTRAST["slab_atlas_b"] = 1.35   # Unity 110000: 1.15 read monotonous
# NYC pass (user: "톤도 시안의 톤으로"): the platform a little rosier, as the concept's warm pink-beige concrete
# (the platform's rosy tint moved out of the texture into the theme's lit tint, 2026-12-08)


# HQ pass (Unity 011533 vs concept_nyc_hq_20261208-005231, same regions): the floor matched, but the train read near
# white (201, 171, 169) against the concept's rose-mauve (170, 99, 106), the roof (183, 145, 136) vs (149, 86, 102), the
# stair (190, 146, 128) vs (217, 122, 102). The ratios, applied to the painted colour (colour correction only).
# DAYLIGHT (user 2026-12-08 "너무 석양톤인데 낮으로해"): the sunset ratios are off; the painted colours stay neutral
# (stainless train, grey concrete) and the day light gives the tone. Sunset ratios were carbody (0.85, 0.58, 0.63),
# carroof (0.81, 0.59, 0.75), concrete (1.08, 0.86, 0.82), slab_atlas (1.05, 0.98, 0.93).
MUL = {}


def seamless(a):
    """Make the image tile: one pass per axis. Each pass blends the image with its half-offset copy along that axis,
    the copy (continuous across the border) near the two borders and the original in the middle, where the copy has
    its seam - so neither seam shows (a single 2D blend left the copy's seam cross visible near the borders)."""
    h, w = a.shape[:2]

    def weight(n):
        t = np.linspace(0, 1, n)
        m = np.clip((1 - np.abs(2 * t - 1)) * 2.2, 0, 1)        # 0 at the borders, 1 in the middle
        return m * m * (3 - 2 * m)
    wx = weight(w)[None, :, None]
    a = a * wx + np.roll(a, w // 2, axis=1) * (1 - wx)
    wy = weight(h)[:, None, None]
    return a * wy + np.roll(a, h // 2, axis=0) * (1 - wy)


NAVY = np.array((0.10, 0.17, 0.42), np.float32)


def pack_train_sheet(img):
    """Polish 2: Codex's 2 x 2 train sheet (band, glass / interior, rubber) packed into a 3 x 3 sheet with one more
    cell, the band repainted navy by a luminance-keeping re-tint (the brush blotches stay)."""
    a = np.asarray(img, dtype=np.float32) / 255.0
    h, w = a.shape[:2]
    q = {"band": a[: h // 2, : w // 2], "glass": a[: h // 2, w // 2:], "interior": a[h // 2:, : w // 2],
         "rubber": a[h // 2:, w // 2:]}
    lum = q["band"] @ np.array([0.3, 0.59, 0.11], np.float32)
    q["navy"] = np.clip(NAVY[None, None, :] * (lum / lum.mean())[..., None], 0, 1)
    # NYC restyle: the pink and blue stripes under the windows (same luminance-keeping re-tint)
    q["magenta"] = np.clip(np.array((0.88, 0.30, 0.62), np.float32)[None, None, :] * (lum / lum.mean())[..., None], 0, 1)
    q["blue"] = np.clip(np.array((0.30, 0.52, 0.92), np.float32)[None, None, :] * (lum / lum.mean())[..., None], 0, 1)
    side = w // 3
    out = np.zeros((side * 3, side * 3, 3), np.float32)
    layout = {"band": (0, 0), "glass": (1, 0), "interior": (2, 0), "rubber": (0, 1), "navy": (1, 1),
              "magenta": (2, 1), "blue": (0, 2)}
    for k, (cx, cy) in layout.items():
        cellimg = Image.fromarray((q[k] * 255 + 0.5).astype(np.uint8)).resize((side, side), Image.LANCZOS)
        out[cy * side:(cy + 1) * side, cx * side:(cx + 1) * side] = np.asarray(cellimg, np.float32) / 255.0
    for k in ((1, 2), (2, 2)):                           # unused cells: rubber, so stray UVs stay dark
        cx, cy = k
        out[cy * side:(cy + 1) * side, cx * side:(cx + 1) * side] = out[side:2 * side, 0:side]
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8)).resize(img.size, Image.LANCZOS)


def main():
    done = []
    for src, (name, size, tile) in PLAN.items():
        f = SRC / f"{src}.png"
        if not f.exists():
            continue
        img = Image.open(f).convert("RGB")
        if tile:
            side = min(img.size)
            img = img.crop(((img.width - side) // 2, (img.height - side) // 2,
                            (img.width + side) // 2, (img.height + side) // 2))
            a = np.asarray(img, dtype=np.float32) / 255.0
            img = Image.fromarray((np.clip(seamless(a), 0, 1) * 255 + 0.5).astype(np.uint8))
        img = img.resize(size, Image.LANCZOS)
        if src in CONTRAST:
            a_ = np.asarray(img, dtype=np.float32) / 255.0
            m_ = a_.reshape(-1, 3).mean(axis=0)
            img = Image.fromarray((np.clip(m_ + (a_ - m_) * CONTRAST[src], 0, 1) * 255 + 0.5).astype(np.uint8))
        if src in TINT:                  # tint toward the concept's colour (colour correction only)
            col, k = TINT[src]
            a_ = np.asarray(img, dtype=np.float32) / 255.0
            a_ = a_ * (1 - k) + np.array(col, np.float32) * k
            img = Image.fromarray((np.clip(a_, 0, 1) * 255 + 0.5).astype(np.uint8))
        if src in MUL:
            a_ = np.asarray(img, dtype=np.float32) / 255.0 * np.array(MUL[src], np.float32)
            img = Image.fromarray((np.clip(a_, 0, 1) * 255 + 0.5).astype(np.uint8))
        if src == "train_sheet":
            img = pack_train_sheet(img)
        if src.startswith("slab_atlas"):
            # Blender preview 2026-12-08: the sixteen slabs differed so much the floor read as a checkerboard; keep 40 %
            # of each slab's difference from the atlas mean (the concept's slabs differ only a little)
            a_ = np.asarray(img, dtype=np.float32) / 255.0
            g = a_.reshape(-1, 3).mean(axis=0)
            q = a_.shape[0] // 4
            for r in range(4):
                for c_ in range(4):
                    blk = a_[r * q:(r + 1) * q, c_ * q:(c_ + 1) * q]
                    blk += (g - blk.reshape(-1, 3).mean(axis=0)) * (0.45 if src == "slab_atlas" else 0.1)
            img = Image.fromarray((np.clip(a_, 0, 1) * 255 + 0.5).astype(np.uint8))
        img.save(OUT / f"{name}.png")
        done.append(f"{name} {size[0]}x{size[1]}")
    # Texture pass (user 2026-12-08 "텍스쳐의 질감이 전혀다른데"): the platform from the approved concept's own floor
    # brushwork - a calm floor crop of concept_nyc_20261208-001501 (no props, no shadows), its perspective unwarped
    # (depth stretched by 1/sin 48 deg), made seamless, its mean colour moved to the old platform colour so the scene's
    # warm key light does not double the concept's painted sunset. It covers about 15 x 9 m (tp_scene proj_platform).
    old = np.asarray(Image.open(OUT / "T_TP_Platform.png").convert("RGB"), dtype=np.float32) / 255.0
    con = Image.open(THEME / "Renders" / "concept_nyc_20261208-001501.png").convert("RGB").crop((380, 300, 1240, 720))
    con = con.resize((con.width, int(con.height / 0.743)), Image.LANCZOS)
    side = min(con.size)
    con = con.crop(((con.width - side) // 2, (con.height - side) // 2, (con.width + side) // 2, (con.height + side) // 2))
    c_ = np.asarray(con, dtype=np.float32) / 255.0
    c_ = c_ * (old.reshape(-1, 3).mean(axis=0) / c_.reshape(-1, 3).mean(axis=0))
    # the in-game floor had half the concept's spread: stretch the brush spread (the texture's job). The colour stays
    # neutral; the tone is the theme's lit tint and post (user 2026-12-08: texture = feel, shader values = tone)
    m_ = c_.reshape(-1, 3).mean(axis=0)
    c_ = m_ + (c_ - m_) * 1.9
    c_ = seamless(np.clip(c_, 0, 1))
    Image.fromarray((np.clip(c_, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(
        OUT / "T_TP_Platform.png")
    done.append("T_TP_Platform 1024x1024 (from the concept floor)")
    # NYC pass: dark weathered ties from the wood painting (colour correction only), the platform a little rosier
    w = np.asarray(Image.open(OUT / "T_TP_Wood.png").convert("RGB"), dtype=np.float32) / 255.0
    lum = w @ np.array([0.3, 0.59, 0.11], np.float32)
    ties = np.clip(np.array((0.40, 0.27, 0.19), np.float32)[None, None, :] * (lum / lum.mean())[..., None], 0, 1)
    Image.fromarray((ties * 255 + 0.5).astype(np.uint8)).save(OUT / "T_TP_Ties.png")
    done.append("T_TP_Ties 512x512 (from wood)")
    print("TEXTURES", ", ".join(done))


if __name__ == "__main__":
    main()
