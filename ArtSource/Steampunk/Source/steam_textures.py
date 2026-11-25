"""Paint the Steampunk textures (system python: numpy + PIL).   python3 steam_textures.py

Outputs (Assets/Art/Steampunk/Textures):
  T_SteamColors_BC.png        2048x1024  8x4 tileable palette swatches for the non-landmark props (City contract:
                                         228 px tiles wrap-padded to 256 px cells, fest_textures.paint_swatch)
  T_Steam<Landmark>_BC.png    1024x1024  one sheet per landmark (steam_landmarks.LANDMARKS): 4x4 painted material
                                         regions; the envelope is one continuous patched-canvas skin; the deck floor
                                         is a tileable 8 m plank tile (planks left-right + sparse bolt rows only)
Style (PRODUCTION.md 화풍): broad brush-stroke colour fields, no fine noise, no text / numbers / logos.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "ArtSource", "StreetFestival", "Source"))
import fest_textures as ft  # noqa: E402  (shared painting helpers, read-only)
from steam_palette import PALETTE, KIND  # noqa: E402
from steam_landmarks import LANDMARKS, GRID, SIZE  # noqa: E402

OUT = os.path.join(ROOT, "Assets", "Art", "Steampunk", "Textures")
os.makedirs(OUT, exist_ok=True)
R = SIZE // GRID          # 256 px per region


def save(col, name):
    Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name))
    print(name, "ok", col.shape[1], "x", col.shape[0])


def build_palette():
    W, H, CELL, m = 2048, 1024, ft.CELL_PX, ft.MARGIN_PX
    img = np.zeros((H, W, 3), np.float32)
    for idx, rgb in enumerate(PALETTE):
        c, r = idx % 8, idx // 8
        tile = ft.paint_swatch(rgb, KIND[idx], 500 + idx * 13)
        img[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = np.pad(tile, ((m, m), (m, m), (0, 0)), mode="wrap")
    save(img, "T_SteamColors_BC.png")


# ------------------------------------------------------------------ painting helpers
def brushed(h, w, base, seed, amt=1.0, periodic=True):
    """Broad painted colour field: big soft blobs + long diagonal strokes + warm/cool hue drift. No fine grain."""
    base = np.array(base, np.float32)
    blobs = ft.periodic_noise(h, w, max(h, w) * 0.28, seed)
    strokes = ft.periodic_noise(h, w, 22, seed + 1, aniso=(1.0, 0.16), angle=30)
    v = 1.0 + amt * (0.09 * blobs + 0.06 * strokes)
    col = base[None, None, :] * v[..., None]
    hue = (0.07 * blobs + 0.04 * strokes)[..., None]
    col = col + hue * (ft.WARM - ft.COOL)[None, None, :] * base.mean()
    return np.clip(col, 0, 1)


def lerp(a, b, t):
    return a * (1 - t) + b * t


def shade(col, mask, rgb, a=1.0):
    mm = np.clip(mask, 0, 1)[..., None] * a
    return lerp(col, np.array(rgb, np.float32)[None, None, :], mm)


def rivets(img, pts, r, base, accent):
    """Painted rivet heads: dark rim, light top-left dab (drawn with PIL on a uint8 image)."""
    d = ImageDraw.Draw(img)
    hi = tuple(int(min(255, c * 255 * 1.35 + 30)) for c in base)
    lo = tuple(int(c * 255) for c in accent)
    for x, y in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=lo)
        d.ellipse((x - r * 0.75, y - r * 0.85, x + r * 0.35, y + r * 0.25), fill=hi)


def to_img(col):
    return Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8))


def to_arr(img):
    return np.asarray(img.convert("RGB"), np.float32) / 255.0


# ------------------------------------------------------------------ region painters (256 x 256)
def r_planks(base, accent, seed, vertical=False, bolts=False):
    s = R
    col = brushed(s, s, base, seed)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    a = xx if vertical else yy
    n = 6
    pw = s / n
    idx = np.floor(a / pw)
    rng = np.random.default_rng(seed)
    jit = rng.uniform(-0.07, 0.07, n + 1)
    col = col * (1 + jit[idx.astype(int)])[..., None]
    grain = ft.periodic_noise(s, s, 9, seed + 3, aniso=(1.0, 0.07), angle=90 if vertical else 0)
    col = col * (1 + 0.05 * grain)[..., None]
    seam = np.abs(((a / pw) % 1.0) - 0.0)
    seam = np.minimum(seam, 1 - seam) * pw
    col = shade(col, ft.smoothstep(3.0, 0.8, seam), accent, 0.85)
    # staggered butt joints
    b = yy if vertical else xx
    for k in range(n):
        off = (k * 0.37 % 1.0) * s
        jpos = (off + s * 0.55) % s
        m = (np.abs(idx - k) < 0.5) & (np.abs(b - jpos) < 1.6)
        col = shade(col, m.astype(np.float32), accent, 0.7)
    img = to_img(col)
    if bolts:
        pts = [((k + 0.5) * pw, jpos) for k in range(n) for jpos in (s * 0.25, s * 0.75)]
        if not vertical:
            pts = [(y, x) for x, y in pts]
        rivets(img, pts, 3.2, base, accent)
    return to_arr(img)


def r_plates(base, accent, seed, n=2):
    s = R
    col = brushed(s, s, base, seed)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    pw = s / n
    rng = np.random.default_rng(seed + 9)
    for i in range(n):
        for j in range(n):
            m = ((xx // pw) == i) & ((yy // pw) == j)
            col = col * np.where(m, 1 + rng.uniform(-0.06, 0.06), 1.0)[..., None]
    ex = np.minimum((xx % pw), pw - (xx % pw))
    ey = np.minimum((yy % pw), pw - (yy % pw))
    e = np.minimum(ex, ey)
    col = shade(col, ft.smoothstep(3.0, 0.6, e), accent, 0.9)
    # a soft lit bevel along each plate's top-left edge
    hi = np.array(base, np.float32) * 1.25 + 0.05
    col = shade(col, ft.smoothstep(9.0, 3.5, np.minimum(xx % pw, yy % pw)) * (e > 2.5), hi, 0.25)
    img = to_img(col)
    pts = []
    step = pw / 5
    for i in range(n + 1):
        for k in range(int(s / step)):
            c = k * step + step / 2
            pts.append((min(max(i * pw, 7), s - 7), c))
            pts.append((c, min(max(i * pw, 7), s - 7)))
    pts = [(x + (6 if x < 8 else -6 if x > s - 8 else 0), y) for x, y in pts]
    rivets(img, pts, 3.4, base, accent)
    return to_arr(img)


def r_canvas(base, accent, seed):
    s = R
    col = brushed(s, s, base, seed)
    img = to_img(col)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    ac = tuple(int(c * 255) for c in accent)
    for _ in range(3):
        x, y = rng.uniform(20, s - 90, 2)
        w, h = rng.uniform(45, 80, 2)
        d.rectangle((x, y, x + w, y + h), fill=ac)
        for t in np.arange(0, 1, 0.08):         # stitches
            for (ax, ay, bx, by) in ((x, y, x + w, y), (x, y + h, x + w, y + h)):
                px, py = ax + (bx - ax) * t, ay
                d.line((px, py - 3, px + 5, py + 3), fill=(80, 60, 50), width=2)
    col = to_arr(img)
    return ft.painterly(col, seed + 5, periodic=False)


def r_lattice(base, accent, seed):
    s = R
    col = brushed(s, s, base, seed)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    # flange lines along both long edges of a girder + centre rivet row
    for c in (s * 0.12, s * 0.88):
        col = shade(col, ft.smoothstep(4, 1, np.abs(yy - c)), accent, 0.8)
    img = to_img(col)
    rivets(img, [(x, s * 0.5) for x in np.arange(12, s, 24)] + [(x, s * 0.2) for x in np.arange(24, s, 48)]
           + [(x, s * 0.8) for x in np.arange(24, s, 48)], 3.0, base, accent)
    return to_arr(img)


def r_gauge(base, accent, seed):
    """Brass background with one cream dial: tick marks and a needle, no numbers."""
    s = R
    col = brushed(s, s, base, seed)
    img = to_img(col)
    d = ImageDraw.Draw(img)
    cx = cy = s / 2
    Rr = s * 0.42
    dark = (60, 40, 30)
    d.ellipse((cx - Rr, cy - Rr, cx + Rr, cy + Rr), fill=tuple(int(c * 200) for c in base), outline=dark, width=6)
    Ri = Rr * 0.84
    d.ellipse((cx - Ri, cy - Ri, cx + Ri, cy + Ri), fill=tuple(int(c * 255) for c in accent))
    for k in range(13):
        a = math.radians(225 - k * 22.5)
        r0 = Ri * (0.72 if k % 3 == 0 else 0.82)
        d.line((cx + math.cos(a) * r0, cy - math.sin(a) * r0, cx + math.cos(a) * Ri * 0.95, cy - math.sin(a) * Ri * 0.95),
               fill=dark, width=4 if k % 3 == 0 else 2)
    a = math.radians(70)
    d.line((cx, cy, cx + math.cos(a) * Ri * 0.75, cy - math.sin(a) * Ri * 0.75), fill=(170, 40, 30), width=6)
    d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=dark)
    return to_arr(img)


def r_bands(base, accent, seed):
    s = R
    col = brushed(s, s, base, seed)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    for c in (s * 0.18, s * 0.5, s * 0.82):
        col = shade(col, ft.smoothstep(10, 6, np.abs(yy - c)), accent, 0.55)
        col = shade(col, ft.smoothstep(3, 1, np.abs(yy - c + 8)), np.array(base) * 1.3 + 0.05, 0.6)
    # a soft long highlight stroke (polished metal)
    col = shade(col, ft.smoothstep(0.75, 1.0, np.sin(xx / s * math.pi)) * 0.0 + ft.smoothstep(30, 0, np.abs(xx - s * 0.3)) * 0.35,
                (1.0, 0.95, 0.80), 0.35)
    return col


def r_flat(base, accent, seed):
    return brushed(R, R, base, seed)


def r_grate(base, accent, seed):
    s = R
    col = brushed(s, s, base, seed)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    g = np.minimum(np.abs(((xx + yy) / 22) % 1 - 0.5), np.abs(((xx - yy) / 22) % 1 - 0.5))
    return shade(col, ft.smoothstep(0.12, 0.04, g), accent, 0.8)


def r_porthole(base, accent, seed):
    """Brass ring round a warm-lit glass: the lit glass reads as a lamp-lit window (no glyphs)."""
    s = R
    col = brushed(s, s, base, seed)
    img = to_img(col)
    d = ImageDraw.Draw(img)
    cx = cy = s / 2
    d.ellipse((cx - s * 0.44, cy - s * 0.44, cx + s * 0.44, cy + s * 0.44), fill=(90, 58, 30))
    d.ellipse((cx - s * 0.36, cy - s * 0.36, cx + s * 0.36, cy + s * 0.36), fill=tuple(int(c * 255) for c in accent))
    d.ellipse((cx - s * 0.30, cy - s * 0.32, cx - s * 0.08, cy - s * 0.14), fill=(255, 236, 190))
    return to_arr(img)


def r_swirl(base, accent, seed):
    """Glass tank with swirling gas (Rev 1 r1, QA 8): broad curling bands of the darker accent through the lighter
    gas, a bright rim highlight along the top of the glass, soft brushed fields - no blown white, no glyphs."""
    s = R
    col = brushed(s, s, base, seed)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    u, v = xx / s, yy / s
    # Rev 1 r3 (QA 10): curling marbled swirls running diagonally (the first version read as stripes across the tank)
    w = np.sin(2 * math.pi * (1.1 * u + 0.45 * v) + 2.6 * np.sin(2 * math.pi * (0.8 * v - 0.5 * u) + 1.0)
               + 1.3 * np.sin(2 * math.pi * (1.6 * u + 1.2 * v) + 0.4))
    col = shade(col, ft.smoothstep(0.55, 0.95, w), accent, 0.55)                       # dark swirl curls
    col = shade(col, ft.smoothstep(0.75, 0.98, -w) * 0.6, np.minimum(1.0, np.array(base) * 1.18 + 0.06), 0.5)
    col = shade(col, ft.smoothstep(0.06, 0.0, np.abs(v - 0.2)), np.minimum(0.92, np.array(base) * 1.3 + 0.12), 0.75)  # rim highlight
    col = shade(col, ft.smoothstep(0.05, 0.0, np.abs(v - 0.86)), accent, 0.35)
    return ft.painterly(col, seed + 9, periodic=False)


PAINTERS = dict(planks=lambda b, a, s: r_planks(b, a, s), vplanks=lambda b, a, s: r_planks(b, a, s, vertical=True),
                plates=r_plates, canvas=r_canvas, lattice=r_lattice, gauge=r_gauge, bands=r_bands, flat=r_flat,
                grate=r_grate, porthole=r_porthole, swirl=r_swirl)


def build_sheet(name, spec, seed):
    img = np.zeros((SIZE, SIZE, 3), np.float32)
    used = {}
    for rname, (idx, kind, base, accent, _m) in spec["regions"].items():
        used[idx] = PAINTERS[kind](base, accent, seed + idx * 17)
    for idx in range(GRID * GRID):
        c, r = idx % GRID, idx // GRID
        tile = used.get(idx)
        if tile is None:                           # unused cells: neutral painted iron, never black
            tile = r_flat((0.30, 0.34, 0.44), (0.17, 0.19, 0.27), seed + idx)
        img[r * R:(r + 1) * R, c * R:(c + 1) * R] = tile
    save(img, spec["tex"] + ".png")


def build_envelope(spec, seed=900):
    """Continuous skin: u (x) along the envelope, v around it (v 0 = bottom seam, 0.5 = top).
    Cream canvas gores, patches in faded red / teal / ochre with stitches, brass rib bands every ~2 m."""
    S = SIZE
    col = brushed(S, S, (0.93, 0.86, 0.70), seed)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    # gore seams along the length
    gore = np.abs(((yy / (S / 12)) % 1) - 0.5)
    col = shade(col, ft.smoothstep(0.47, 0.5, gore), (0.66, 0.56, 0.42), 0.55)
    # alternating faded red gores near the belly (the bottom quarter faces the camera)
    gidx = (yy // (S / 12)).astype(int)
    col = shade(col, ((gidx % 3) == 1).astype(np.float32), (0.82, 0.36, 0.28), 0.55)
    img = to_img(col)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    cols = [(196, 80, 62), (64, 140, 136), (214, 162, 74), (230, 214, 178)]
    for _ in range(26):
        x, y = rng.uniform(0, S - 120), rng.uniform(0, S - 90)
        w, h = rng.uniform(60, 130), rng.uniform(40, 80)
        c = cols[rng.integers(len(cols))]
        d.rectangle((x, y, x + w, y + h), fill=c)
        for t in np.arange(0, 1.0, 0.07):
            px = x + w * t
            d.line((px, y - 3, px + 6, y + 3), fill=(92, 66, 48), width=2)
            d.line((px, y + h - 3, px + 6, y + h + 3), fill=(92, 66, 48), width=2)
    col = to_arr(img)
    # brass rib bands across the length (vertical in the image), every 1/9 of the length
    for k in range(1, 9):
        c = S * k / 9
        col = shade(col, ft.smoothstep(14, 9, np.abs(xx - c)), (0.90, 0.67, 0.28), 1.0)
        col = shade(col, ft.smoothstep(4, 1, np.abs(xx - c + 9)), (1.0, 0.88, 0.55), 0.8)
        col = shade(col, ft.smoothstep(3, 1, np.abs(xx - c - 11)), (0.50, 0.32, 0.14), 0.8)
    col = ft.painterly(col, seed + 3, periodic=False)
    save(col, spec["tex"] + ".png")


def build_deck(spec, seed=700):
    """Tileable 8 m deck tile at 128 px/m: planks 0.5 m wide running left-right (along x = u), staggered butt
    joints, and one sparse north-south bolt row every 4 m, one bolt per plank (the girders under the planks).
    Seams kept soft so the arena reads as broad painted colour fields (G2 check: 2 m rows read busy). Nothing else: no paint, no
    markings, no plates, no stains (zone map 전투영역 바닥): no blotch / painterly overlay either (G3 QA r1)."""
    S, PX = SIZE, SIZE / spec["tile_m"]
    # G3 QA r1: no large brushed blotches on the arena (they read as stains). Flat plank colour + per-plank variation
    # + grain only.
    # G3 r1 lookdev pass 1: honey-light planks so the arena reads as the light field against the darker iron surround.
    # G3 r2 (QA m4): less saturated, value toward the planned #C48A55 on screen (renders ~ (194, 143, 99)), and
    # hand-painted brushwork in the albedo: long strokes running along the planks at two widths (no blotches, no
    # noise grain), so the field is painted, not one flat procedural colour. Characters must still read on it.
    col = np.ones((S, S, 3), np.float32) * np.array((0.74, 0.57, 0.42), np.float32)[None, None, :]
    stroke_w = ft.periodic_noise(S, S, 60, seed + 11, aniso=(0.10, 1.0))     # wide strokes along the planks
    stroke_n = ft.periodic_noise(S, S, 18, seed + 12, aniso=(0.22, 1.0))     # narrow strokes
    col = col * (1 + 0.06 * stroke_w + 0.035 * stroke_n)[..., None]
    col = col + (0.025 * stroke_w)[..., None] * np.array([0.6, 0.2, -0.5], np.float32)[None, None, :]   # warm/cool drift
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    pw = 0.5 * PX * (S / (0.5 * PX)) / round(S / (0.5 * PX))   # whole planks per tile -> seamless
    n = int(round(S / pw))
    idx = np.floor(yy / pw).astype(int)
    rng = np.random.default_rng(seed)
    jit = rng.uniform(-0.045, 0.045, n + 1)          # per-plank tone, subtle (G3 r2)
    hue = rng.uniform(-0.04, 0.04, n + 1)
    col = col * (1 + jit[idx])[..., None]
    col = col + (hue[idx])[..., None] * np.array([1.0, 0.4, -0.6])[None, None, :] * 0.5
    grain = ft.periodic_noise(S, S, 10, seed + 3, aniso=(0.05, 1.0))   # G3 r2: along the planks (was across)
    col = col * (1 + 0.045 * grain)[..., None]
    e = np.minimum(yy % pw, pw - (yy % pw))
    col = shade(col, ft.smoothstep(2.6, 0.6, e), (0.30, 0.19, 0.12), 0.5)
    # butt joints, staggered per plank, about every 4 m, seamless across the tile
    for k in range(n):
        for j in (rng.uniform(0, S), ):
            for jj in (j, (j + S / 2) % S):
                m = (idx == k) & (np.minimum(np.abs(xx - jj), S - np.abs(xx - jj)) < 1.5)
                col = shade(col, m.astype(np.float32), (0.30, 0.19, 0.12), 0.45)
    img = to_img(col)
    pts = []
    for bx in np.arange(0, S, 4.0 * PX) + 2.0 * PX:      # sparse bolt rows every 4 m along x, one bolt per plank
        for k in range(n):
            pts.append((bx, (k + 0.5) * pw))
    rivets(img, pts, 3.0, (0.55, 0.52, 0.50), (0.20, 0.17, 0.16))
    col = to_arr(img)
    save(col, spec["tex"] + ".png")


def build_clouds(seed=1300):
    """Tileable cloud-sea tile for SM_CloudSea (1024 px, 64 m per tile, Apricot Harbor sky style): a peach-to-
    lavender painted field with brushed cumulus heaps - each heap a stack of soft discs, lit cream-peach on top,
    lavender-violet underneath, broad strokes, no fine grain. Seen only far below the deck (north edge, through
    the south truss)."""
    S = SIZE
    col = brushed(S, S, (0.84, 0.72, 0.86), seed, amt=1.4)
    warm = ft.smoothstep(-0.4, 0.6, ft.periodic_noise(S, S, 260, seed + 1))
    col = lerp(col, np.array([0.99, 0.80, 0.68], np.float32)[None, None, :], (warm * 0.55)[..., None])
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rng = np.random.default_rng(seed)
    for _ in range(46):
        cx, cy, r = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(34, 90)
        for k in range(5):                                   # a heap: several overlapping discs
            ox, oy = rng.uniform(-1.1, 1.1) * r, rng.uniform(-0.5, 0.4) * r
            rr = r * rng.uniform(0.55, 1.0)
            dx = np.minimum(np.abs(xx - (cx + ox) % S), S - np.abs(xx - (cx + ox) % S))
            dy = np.minimum(np.abs(yy - (cy + oy) % S), S - np.abs(yy - (cy + oy) % S))
            d = np.sqrt(dx * dx + dy * dy) / rr
            body = ft.smoothstep(1.0, 0.82, d)
            # lit top (image up = -y), shaded underside
            top = ft.smoothstep(0.2, -0.7, ((yy - (cy + oy)) / rr)) * body
            col = shade(col, body, (0.80, 0.70, 0.90), 0.55)
            col = shade(col, top, (1.0, 0.90, 0.78), 0.75)
    col = ft.painterly(col, seed + 5, periodic=True)
    save(col, "T_SteamClouds_BC.png")


if __name__ == "__main__":
    build_clouds()
    build_palette()
    for i, (name, spec) in enumerate(LANDMARKS.items()):
        if name == "Envelope":
            build_envelope(spec)
        elif name == "DeckFloor":
            build_deck(spec)
        else:
            build_sheet(name, spec, 1000 + i * 101)
