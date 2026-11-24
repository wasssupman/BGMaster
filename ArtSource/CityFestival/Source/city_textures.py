"""Paint the City Festival textures (system python: numpy + PIL).

Outputs (Assets/Art/CityFestival/Textures):
  T_CityColors_BC.png  2048x1024  8x4 tileable palette swatches (228 px tiles, wrap-padded to 256 px cells)
  T_CityPlaza_BC.png   2900x1200  the 29 x 12 m battle floor at 100 px/m: plain painted asphalt of a closed intersection,
                             a white edge line so the battle boundary reads at a glance, worn yellow centre-lane
                             dashes, two manholes and confetti (no mural / zebra crossings: user revision 1)
  T_CityStreet_BC.png  1024x1024  tileable street asphalt, 8 m per tile
Swatch helpers come from the street festival (fest_textures): same painting, same shader contract.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "ArtSource", "StreetFestival", "Source"))
import fest_textures as ft  # noqa: E402  (shared painting helpers)
from city_palette import PALETTE, KIND  # noqa: E402

OUT = os.path.join(ROOT, "Assets", "Art", "CityFestival", "Textures")
os.makedirs(OUT, exist_ok=True)
PX = 100


def save(col, name):
    Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name))
    print(name, "ok")


def build_palette():
    W, H, CELL, m = 2048, 1024, ft.CELL_PX, ft.MARGIN_PX
    img = np.zeros((H, W, 3), np.float32)
    for idx, rgb in enumerate(PALETTE):
        c, r = idx % 8, idx // 8
        tile = ft.paint_swatch(rgb, KIND[idx], 300 + idx * 11)
        img[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = np.pad(tile, ((m, m), (m, m), (0, 0)), mode="wrap")
    save(img, "T_CityColors_BC.png")


def asphalt(h, w, seed, base, periodic, patch_amt=0.08, patch_edge=(0.55, 0.62)):
    """Blue-grey asphalt: aggregate speckle, soft patches, painted strokes."""
    big = ft.periodic_noise(h, w, 120, seed)
    mid = ft.periodic_noise(h, w, 22, seed + 1)
    grit = ft.periodic_noise(h, w, 1.6, seed + 2)
    v = 1.0 + 0.06 * big + 0.04 * mid + 0.05 * grit
    col = np.array(base, np.float32)[None, None, :] * v[..., None]
    patch = ft.smoothstep(*patch_edge, ft.periodic_noise(h, w, 160, seed + 3))   # repaired patches
    col = col * (1 - patch_amt * patch[..., None])
    return ft.painterly(col, seed + 4, periodic=periodic)


def build_street():
    col = asphalt(1024, 1024, 11, (0.25, 0.26, 0.32), True)
    save(col, "T_CityStreet_BC.png")


def build_plaza():
    W, H = 29 * PX, 12 * PX
    # lookdev pass 3: mid value for the fighters. Revision 2 (QA): the hard-edged dark repair patches read as holes /
    # extra shadows under the fighters, so on the arena they are faint and soft.
    col = asphalt(H, W, 21, (0.43, 0.44, 0.52), False, patch_amt=0.025, patch_edge=(0.5, 0.75))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wear = ft.smoothstep(-0.3, 0.6, ft.periodic_noise(H, W, 30, 5)) * 0.35 + 0.2 * ft.smoothstep(0.3, 0.9, ft.periodic_noise(H, W, 5, 6))
    paint = np.zeros((H, W, 3), np.float32)
    alpha = np.zeros((H, W), np.float32)

    def put(mask, rgb, a=0.9):
        nonlocal paint, alpha
        mm = mask.astype(np.float32) * a
        paint = paint * (1 - mm[..., None]) + np.array(rgb, np.float32) * mm[..., None]
        alpha = np.maximum(alpha, mm)

    white, yellow = (0.93, 0.92, 0.88), (0.98, 0.82, 0.25)
    dedge = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy]) / PX
    # battle boundary: a solid white line 25 cm inside the edge
    put((dedge > 0.18) & (dedge < 0.36), white)
    # (user revision 2026-11-23: no centre mural, no zebra crossings - plain road read better)
    # centre lane dashes (yellow) left over from traffic, mostly worn, now running through the middle
    dash = (((xx / PX) % 3.0) < 1.6) & (np.abs(yy / PX - 6.0) < 0.07)
    put(dash & (xx / PX > 4.5) & (xx / PX < 24.5), yellow, 0.7)
    cx, cy = W / 2, H / 2
    a = alpha * (1 - wear)
    lum = col.mean(-1, keepdims=True) / 0.44
    col = col * (1 - a[..., None]) + paint * np.clip(lum, 0.75, 1.15) * a[..., None]

    img = Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(over)
    for mx, my in ((6.2, 4.1), (22.6, 7.9)):                     # manhole covers
        # revision 2 (QA): near-black covers read as holes; now a value step just under the asphalt, light rim
        X, Y, R = mx * PX, my * PX, 0.42 * PX
        dr.ellipse((X - R, Y - R, X + R, Y + R), fill=(92, 95, 110, 255), outline=(132, 134, 146, 255), width=4)
        for k in range(-3, 4):
            dr.line((X - R * 0.75, Y + k * 9, X + R * 0.75, Y + k * 9), fill=(112, 115, 130, 255), width=3)
    r = np.random.default_rng(33)
    conf = [(240, 80, 150), (40, 200, 220), (250, 214, 66), (140, 90, 210), (250, 120, 30), (245, 245, 235)]
    placed = 0
    while placed < 1300:                                           # confetti, denser toward the edges
        x, y = r.random() * W, r.random() * H
        ex = min(x, W - x) / (W / 2); ey = min(y, H - y) / (H / 2)
        p = 0.2 + 0.8 * (1 - min(ex, ey)) ** 1.7
        if r.random() > p:
            continue
        placed += 1
        L, Wd, ang = r.uniform(6, 12), r.uniform(3, 6), r.uniform(0, math.pi)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(x + ca * L / 2 * sx - sa * Wd / 2 * sy, y + sa * L / 2 * sx + ca * Wd / 2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        dr.polygon(pts, fill=conf[r.integers(len(conf))] + (int(r.uniform(180, 240)),))
    over = over.filter(ImageFilter.GaussianBlur(0.6))
    img = Image.alpha_composite(img, over).convert("RGB")
    img.save(os.path.join(OUT, "T_CityPlaza_BC.png"))
    print("T_CityPlaza_BC.png ok", img.size)


if __name__ == "__main__":
    build_palette()
    build_street()
    build_plaza()
