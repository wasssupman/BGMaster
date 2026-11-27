"""Paint the Street Festival textures (system python: numpy + PIL).

Outputs (Assets/Art/StreetFestival/Textures):
  FestivalColors.png  2048x1024  8x4 painted palette swatches (256 px each)
  FestivalPlaza.png   2900x1200  the 29 x 12 m battle floor at 100 px/m
  FestivalStreet.png  1024x1024  tileable street cobbles, 8 m per tile
Swatch ids/colours are mirrored in fest_kit.py (PALETTE) - keep them in sync.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "Assets", "Art", "StreetFestival", "Textures")
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, os.path.dirname(__file__))
from fest_palette import PALETTE, KIND  # noqa: E402

rng = np.random.default_rng(20261123)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def periodic_noise(h, w, scale, seed, aniso=(1.0, 1.0), angle=0.0):
    """Band-limited periodic noise in [-1,1]; scale = feature size in px. `angle` turns the anisotropy
    in frequency space, so the result stays exactly periodic."""
    r = np.random.default_rng(seed)
    fy0 = np.fft.fftfreq(h)[:, None]
    fx0 = np.fft.fftfreq(w)[None, :]
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    fy = (fy0 * ca - fx0 * sa) * aniso[0]
    fx = (fy0 * sa + fx0 * ca) * aniso[1]
    f = np.sqrt(fx * fx + fy * fy)
    f0 = 1.0 / max(scale, 1.0)
    amp = np.exp(-((f / f0) ** 2)) * (f > 0)
    spec = amp * np.exp(2j * np.pi * r.random((h, w)))
    n = np.real(np.fft.ifft2(spec))
    n -= n.mean()
    n /= (np.abs(n).max() + 1e-8)
    return n


def rotate_noise(n, deg):
    img = Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8))
    big = img.resize((img.width * 2, img.height * 2), Image.BICUBIC)
    tiled = Image.new("L", (big.width * 2, big.height * 2))
    for ox in (0, big.width):
        for oy in (0, big.height):
            tiled.paste(big, (ox, oy))
    rot = tiled.rotate(deg, resample=Image.BICUBIC)
    cx, cy = rot.width // 2, rot.height // 2
    crop = rot.crop((cx - big.width // 2, cy - big.height // 2, cx + big.width // 2, cy + big.height // 2))
    crop = crop.resize((n.shape[1], n.shape[0]), Image.BICUBIC)
    return np.asarray(crop, dtype=np.float32) / 127.5 - 1.0


WARM = np.array([1.0, 0.86, 0.70])
COOL = np.array([0.70, 0.74, 1.0])


CELL_PX, MARGIN_PX = 256, 14
TILE_PX = CELL_PX - 2 * MARGIN_PX   # 228: the shaders tile this inner square (FestivalSurface.hlsl)


def paint_swatch(rgb, kind, seed, size=TILE_PX):
    """Exactly periodic swatch (size x size): the shaders wrap it across every prop face."""
    base = np.array(rgb, dtype=np.float32)
    tau = 2 * math.pi / size
    blobs = periodic_noise(size, size, 70, seed)
    strokes = periodic_noise(size, size, 18, seed + 1, aniso=(1.0, 0.18), angle=32)
    fine = periodic_noise(size, size, 2.5, seed + 2)
    val = 1.0 + 0.085 * blobs + 0.055 * strokes + 0.018 * fine
    if kind == "wood":
        grain = periodic_noise(size, size, 10, seed + 3, aniso=(1.0, 0.06))
        y = np.arange(size)[:, None]
        rings = np.sin(y * tau * 13 + grain * 6.0)
        val += 0.07 * grain + 0.045 * smoothstep(0.55, 1.0, rings) * -1.0
    elif kind == "stone":
        speck = periodic_noise(size, size, 5, seed + 4)
        val += 0.05 * speck + 0.04 * periodic_noise(size, size, 30, seed + 5)
    elif kind == "cloth":
        yy, xx = np.mgrid[0:size, 0:size]
        weave = 0.012 * (np.sin(xx * tau * 58) + np.sin(yy * tau * 58))
        val += weave + 0.03 * periodic_noise(size, size, 40, seed + 6)
    elif kind == "glow":
        val = 1.0 + 0.05 * blobs + 0.02 * strokes
    elif kind == "foliage":
        val += 0.07 * periodic_noise(size, size, 14, seed + 7)
    col = base[None, None, :] * val[..., None]
    hue = (0.06 * blobs + 0.04 * strokes)[..., None]
    col = col + hue * (WARM - COOL)[None, None, :] * base.mean()
    return np.clip(col, 0, 1)


def build_palette():
    W, H, CELL = 2048, 1024, 256
    img = np.zeros((H, W, 3), dtype=np.float32)
    for idx, rgb in enumerate(PALETTE):
        c, r = idx % 8, idx // 8
        tile = paint_swatch(rgb, KIND[idx], 100 + idx * 7)
        m = MARGIN_PX  # wrap-padded so bilinear / low mips at the tile edge still read the same tile
        img[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = np.pad(tile, ((m, m), (m, m), (0, 0)), mode="wrap")
    Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "FestivalColors.png"))
    print("palette ok")


def voronoi(h, w, spacing, jitter, seed, periodic=False, chunk=200):
    r = np.random.default_rng(seed)
    gh, gw = int(math.ceil(h / spacing)), int(math.ceil(w / spacing))
    pts = (np.stack(np.mgrid[0:gh, 0:gw], -1).astype(np.float32) + 0.5 + (r.random((gh, gw, 2)) - 0.5) * 2 * jitter) * spacing
    cid = np.arange(gh * gw).reshape(gh, gw)
    F1 = np.full((h, w), 1e9, np.float32); F2 = np.full((h, w), 1e9, np.float32)
    ID = np.zeros((h, w), np.int64); DX = np.zeros((h, w), np.float32); DY = np.zeros((h, w), np.float32)
    for y0 in range(0, h, chunk):
        y1 = min(h, y0 + chunk)
        yy, xx = np.mgrid[y0:y1, 0:w].astype(np.float32)
        gy = np.floor(yy / spacing).astype(int); gx = np.floor(xx / spacing).astype(int)
        f1 = np.full(yy.shape, 1e9, np.float32); f2 = np.full(yy.shape, 1e9, np.float32)
        ids = np.zeros(yy.shape, np.int64); ddx = np.zeros(yy.shape, np.float32); ddy = np.zeros(yy.shape, np.float32)
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                ny, nx = gy + oy, gx + ox
                if periodic:
                    wy, wx = ny % gh, nx % gw
                    py = pts[wy, wx, 0] + (ny - wy) * spacing
                    px = pts[wy, wx, 1] + (nx - wx) * spacing
                    cc = cid[wy, wx]
                else:
                    cy, cx = np.clip(ny, 0, gh - 1), np.clip(nx, 0, gw - 1)
                    valid = (ny == cy) & (nx == cx)
                    py = np.where(valid, pts[cy, cx, 0], 1e6); px = np.where(valid, pts[cy, cx, 1], 1e6)
                    cc = cid[cy, cx]
                dy, dx = yy - py, xx - px
                d = np.sqrt(dx * dx + dy * dy)
                closer = d < f1
                f2 = np.where(closer, f1, np.minimum(f2, d))
                ids = np.where(closer, cc, ids)
                ddx = np.where(closer, dx, ddx); ddy = np.where(closer, dy, ddy)
                f1 = np.where(closer, d, f1)
        F1[y0:y1], F2[y0:y1], ID[y0:y1], DX[y0:y1], DY[y0:y1] = f1, f2, ids, ddx, ddy
    return F1, F2, ID, DX, DY


def cobbles(h, w, spacing, seed, tones, grout, periodic=False, rim=0.13):
    F1, F2, ID, DX, DY = voronoi(h, w, spacing, 0.38, seed, periodic)
    r = np.random.default_rng(seed + 9)
    tone_idx = r.integers(0, len(tones), size=ID.max() + 1)
    jitter = 1.0 + (r.random(ID.max() + 1) - 0.5) * 0.16
    col = np.array(tones, np.float32)[tone_idx[ID]] * jitter[ID][..., None]
    edge = F2 - F1
    # Rounded, pillowy stones: light from the top-left, a soft dark rim bottom-right.
    bevel = np.clip(-(DX + DY) / (spacing * 0.8), -1, 1)
    inner = smoothstep(3.0, 18.0, edge)
    shade = 1.0 + 0.13 * bevel * (1 - 0.5 * inner) - rim * (1 - inner) ** 2
    col = col * shade[..., None]
    gap = 2.2 + 1.6 * (periodic_noise(h, w, 40, seed + 3) * 0.5 + 0.5)
    g = smoothstep(gap - 1.2, gap + 1.6, edge)[..., None]
    col = col * g + np.array(grout, np.float32) * (1 - g)
    return col


def painterly(col, seed, periodic=True):
    h, w = col.shape[:2]
    blobs = periodic_noise(h, w, 90, seed)
    strokes = rotate_noise(periodic_noise(min(h, 512), min(w, 512), 16, seed + 1, aniso=(1.0, 0.2)), 28)
    strokes = np.asarray(Image.fromarray(((strokes * 0.5 + 0.5) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 127.5 - 1
    v = 1.0 + 0.07 * blobs + 0.035 * strokes
    out = col * v[..., None] + (0.05 * blobs)[..., None] * (WARM - COOL)[None, None, :] * 0.3
    return np.clip(out, 0, 1)


def build_street():
    S = 1024
    col = cobbles(S, S, 64, 41, [(0.47, 0.43, 0.53), (0.50, 0.46, 0.55), (0.45, 0.42, 0.53), (0.52, 0.46, 0.51)],
                  (0.25, 0.21, 0.31), periodic=True)
    col = painterly(col, 77)
    Image.fromarray((col * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "FestivalStreet.png"))
    print("street ok")


def build_plaza():
    PX = 100
    W, H = 29 * PX, 12 * PX
    col = cobbles(H, W, 60, 7, [(0.69, 0.63, 0.64), (0.72, 0.65, 0.61), (0.65, 0.61, 0.66), (0.74, 0.68, 0.64), (0.67, 0.62, 0.62)],
                  (0.56, 0.50, 0.54), rim=0.06)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Edge course: large slabs inside the boundary so the battle edge reads at a glance.
    band = 0.55 * PX
    dedge = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy])
    in_band = dedge < band
    along = np.where(np.minimum(yy, H - 1 - yy) < band, xx, yy)
    slab_id = np.floor(along / (1.2 * PX)).astype(int) + np.where(np.minimum(yy, H - 1 - yy) < band, 0, 1000)
    slab_id += np.where(yy < band, 0, 0) + np.where((xx < band) | (xx > W - 1 - band), 5000, 0)
    r = np.random.default_rng(5)
    slab_tone = 0.95 + 0.1 * r.random(int(slab_id.max()) + 1)
    slab = np.array([0.79, 0.72, 0.64], np.float32)[None, None, :] * slab_tone[slab_id][..., None]
    seam_along = np.abs(((along + 0.6 * PX) % (1.2 * PX)) - 0.6 * PX) > (0.6 * PX - 3)
    seam_in = np.abs(dedge - band) < 2.5
    slab = np.where((seam_along | seam_in)[..., None], np.array([0.58, 0.52, 0.52], np.float32), slab)
    outer = dedge < 4
    slab = np.where(outer[..., None], np.array([0.44, 0.37, 0.44], np.float32), slab)
    col = np.where(in_band[..., None], slab, col)
    col = painterly(col, 13)

    # No painted motif on the battle floor (zone map: 전투영역 바닥 금지(합의), Revision 2, 2026-11-27).
    cx, cy = W / 2, H / 2

    # Confetti: small, low saturation (blended towards the stone tone), dense along the edges and sparse in the
    # middle, so it reads as leftovers and not as a battle effect. Petals only near the edges beside the
    # planters (south fence, x = +-5.4, +-11.2 m) and the flower pots (north, x = +-3.3 m).
    img = Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(over)
    stone = np.array([176, 162, 162], np.float32)
    raw = [(214, 46, 62), (244, 190, 66), (36, 156, 160), (240, 140, 170), (250, 236, 200), (150, 120, 210), (240, 120, 40)]
    conf = [tuple(int(v) for v in (np.array(c, np.float32) * 0.55 + stone * 0.45)) for c in raw]
    r = np.random.default_rng(31)
    placed = 0
    stage_x = cx - 11.5 * PX      # the stage stands outside the north-west edge (row 0 = north)
    while placed < 1400:
        x, y = r.random() * W, r.random() * H
        ex = min(x, W - x) / (W / 2); ey = min(y, H - y) / (H / 2)
        p = 0.05 + 0.95 * (1 - min(ex, ey)) ** 5.0                        # mostly the inner ~0.5-1 m along the curb
        if r.random() > p:
            continue
        placed += 1
        L, Wd = r.uniform(7, 11), r.uniform(4, 5.5)
        ang = r.uniform(0, math.pi)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(x + ca * L / 2 * sx - sa * Wd / 2 * sy, y + sa * L / 2 * sx + ca * Wd / 2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c = conf[r.integers(len(conf))]
        dr.polygon(pts, fill=c + (int(r.uniform(150, 200)),))
    # In front of the stage (north-west), a visibly denser drift that fades out, no hard shape.
    for _ in range(420):
        x = stage_x + r.normal(0, 1.5 * PX)
        y = abs(r.normal(0, 0.9 * PX))
        if not (0 <= x < W and 0 <= y < H):
            continue
        L, Wd = r.uniform(7, 11), r.uniform(4, 5.5)
        ang = r.uniform(0, math.pi)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(x + ca * L / 2 * sx - sa * Wd / 2 * sy, y + sa * L / 2 * sx + ca * Wd / 2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        dr.polygon(pts, fill=conf[r.integers(len(conf))] + (int(r.uniform(160, 210)),))
    petal = tuple(int(v) for v in (np.array((244, 160, 186), np.float32) * 0.6 + stone * 0.4))
    sources = [(xm, H - 1) for xm in (-11.2, -5.4, 5.4, 11.2)] + [(xm, 0) for xm in (-3.3, 3.3)]
    for sx_m, sy_px in sources:
        sx_px = cx + sx_m * PX
        for _ in range(14):                                      # a small cluster right beside each planter / pot
            x = sx_px + r.normal(0, 0.28 * PX)
            y = sy_px + (1 if sy_px == 0 else -1) * abs(r.normal(0, 0.3 * PX))
            if not (0 <= x < W and 0 <= y < H):
                continue
            a, b = r.uniform(6, 9), r.uniform(4, 5.5)               # filled teardrop-ish ovals, ~4-6 px on screen
            ang = r.uniform(0, math.pi)
            pts = [(x + a * math.cos(t) * math.cos(ang) - b * math.sin(t) * math.sin(ang) * (1.0 - 0.35 * math.cos(t)),
                    y + a * math.cos(t) * math.sin(ang) + b * math.sin(t) * math.cos(ang) * (1.0 - 0.35 * math.cos(t)))
                   for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
            dr.polygon(pts, fill=petal + (230,))
    over = over.filter(ImageFilter.GaussianBlur(0.6))
    img = Image.alpha_composite(img, over).convert("RGB")
    img.save(os.path.join(OUT, "FestivalPlaza.png"))
    print("plaza ok", img.size)


if __name__ == "__main__":
    which = sys.argv[1:] or ["palette", "street", "plaza"]
    if "palette" in which: build_palette()
    if "street" in which: build_street()
    if "plaza" in which: build_plaza()
