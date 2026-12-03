"""SkyIsland docx step 03: fit Codex's paintings into low-res repeating patterns (scripts only fit and tile).

    python3 ArtSource/SkyIsland/Source/sky_tiles.py

- tile_*.png (src) -> Textures/T_SI_<Name>.png: seamless by a half-offset cross-fade, 512 px.
- foliage_cards.png (src, magenta ground) -> Textures/T_SI_Foliage.png: magenta keyed to alpha, 4 cards in a 2 x 2
  atlas, 1024 px; plus Textures/foliage_cards.json with each card's outline polygon (uv) for jagged geometry cards.
  The colour under the transparent pixels is bled out from the leaves (darker), because the cards are opaque
  geometry cut to a rough outline and the gaps inside it must read as shadowed leaves, not black.
- redo (2026-12-02, after the user's verdict on the first draft): the concept-matched paintings
  propstone_side / propstone_top / cliff / grass / sky_backdrop (src, stamp REDO) -> T_SI_PropSide (1024, 2 x 2 m,
  moss drips along the top, seamless sideways), T_SI_PropTop (512, mossy tops), T_SI_Cliff and T_SI_Grass (512),
  T_SI_SkyBackdrop (2048 x 1152, the camera-facing matte behind the island).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

THEME = Path(__file__).resolve().parents[1]
SRC, OUT = THEME / "Textures" / "src", THEME / "Textures"
STAMP = "20261202"
REDO = "20261202-1631"
TILES = {"grass": "Grass", "stone": "Stone", "path": "Path", "cliff": "Cliff", "bark": "Bark"}


def seamless(img):
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w, _ = a.shape
    b = np.roll(np.roll(a, h // 2, axis=0), w // 2, axis=1)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.maximum(np.abs(xx / (w - 1) - 0.5), np.abs(yy / (h - 1) - 0.5)) * 2.0   # 0 centre .. 1 edge
    t = np.clip((d - 0.55) / 0.4, 0, 1)
    t = (t * t * (3 - 2 * t))[..., None]
    return Image.fromarray(np.clip(a * (1 - t) + b * t, 0, 255).astype(np.uint8))


def tiles():
    for key, name in TILES.items():
        src = SRC / f"tile_{key}_{STAMP}.png"
        if not src.exists():
            print("MISSING", src)
            continue
        img = Image.open(src)
        s = min(img.size)
        img = img.crop(((img.width - s) // 2, (img.height - s) // 2, (img.width + s) // 2, (img.height + s) // 2))
        out = seamless(img).resize((512, 512), Image.LANCZOS)
        path = OUT / f"T_SI_{name}.png"
        out.save(path)
        print("TILE", path)


def seamless_x(a):
    """Horizontal-only half-offset cross-fade (float array h x w x 3)."""
    h, w, _ = a.shape
    b = np.roll(a, w // 2, axis=1)
    d = np.abs(np.arange(w) / (w - 1) - 0.5) * 2.0
    t = np.clip((d - 0.55) / 0.4, 0, 1)
    t = (t * t * (3 - 2 * t))[None, :, None]
    return a * (1 - t) + b * t


def redo():
    def load(key):
        src = SRC / f"{key}_{REDO}.png"
        return Image.open(src).convert("RGB")

    # stone side: 2 m wide; the painting (3:2) is the top 1.33 m, its bare-stone lower part continues it to 2 m
    side = np.asarray(load("propstone_side").resize((1024, 683), Image.LANCZOS), dtype=np.float32)
    side = seamless_x(side)
    full = np.zeros((1024, 1024, 3), np.float32)
    full[:683] = side
    ext = side[683 - 384:683]                                   # bare stone, 384 rows
    blend = 683 - 640
    full[640:1024] = ext
    for i in range(blend):                                      # soft seam where the copy starts
        t = (i + 0.5) / blend
        full[640 + i] = side[640 + i] * (1 - t) + ext[i] * t
    Image.fromarray(np.clip(full, 0, 255).astype(np.uint8)).save(OUT / "T_SI_PropSide.png")
    print("TILE", OUT / "T_SI_PropSide.png")
    for key, name, px in (("propstone_top", "PropTop", 512), ("cliff", "Cliff", 512), ("grass", "Grass", 512)):
        img = load(key)
        s = min(img.size)
        img = img.crop(((img.width - s) // 2, (img.height - s) // 2, (img.width + s) // 2, (img.height + s) // 2))
        seamless(img).resize((px, px), Image.LANCZOS).save(OUT / f"T_SI_{name}.png")
        print("TILE", OUT / f"T_SI_{name}.png")
    sky = load("sky_backdrop").resize((2048, 1152), Image.LANCZOS)
    sky.save(OUT / "T_SI_SkyBackdrop.png")
    print("SKY", OUT / "T_SI_SkyBackdrop.png")


def bleed(arr, rounds=24, dark=0.72, known_from=128):
    """Fill transparent pixels with the mean of their opaque neighbours, round by round, then darken that fill."""
    rgb = arr[..., :3].astype(np.float32)
    known = arr[..., 3] >= known_from
    filled = known.copy()
    for _ in range(rounds):
        acc = np.zeros_like(rgb)
        cnt = np.zeros(known.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            m = np.roll(np.roll(filled, dy, 0), dx, 1)
            acc += np.roll(np.roll(rgb, dy, 0), dx, 1) * m[..., None]
            cnt += m
        new = (~filled) & (cnt > 0)
        rgb[new] = acc[new] / cnt[new][:, None]
        filled |= new
    rgb[~known] *= dark
    out = arr.copy()
    out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return out


def outline(alpha, step=6):
    """Rough outline polygon (uv 0..1) of the largest opaque blob: radial scan from its centre, every step degrees."""
    ys, xs = np.nonzero(alpha > 127)
    cy, cx = ys.mean(), xs.mean()
    h, w = alpha.shape
    pts = []
    for deg in range(0, 360, step):
        r = np.radians(deg)
        dx, dy = np.cos(r), np.sin(r)
        last = 0.0
        for k in range(1, int(max(h, w))):
            x, y = int(cx + dx * k), int(cy + dy * k)
            if not (0 <= x < w and 0 <= y < h):
                break
            if alpha[y, x] > 127:
                last = k
        x, y = cx + dx * last, cy + dy * last
        pts.append((round(x / w, 4), round(1 - y / h, 4)))
    return pts


def foliage():
    src = SRC / f"foliage_cards_{STAMP}.png"
    if not src.exists():
        print("MISSING", src)
        return
    a = np.asarray(Image.open(src).convert("RGB"), dtype=np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    magenta = (r - g) * 0.5 + (b - g) * 0.5                       # high where the ground is magenta
    alpha = np.clip(255 - (magenta - 60) * 2.2, 0, 255)
    rgba = np.dstack([a, alpha]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    s = min(img.size)
    img = img.crop((0, 0, s, s)).resize((1024, 1024), Image.LANCZOS)
    arr = np.asarray(img).copy()
    arr[arr[..., 3] < 128, :3] = 0                                # no magenta fringe in the colour
    arr = bleed(arr)                                              # gaps inside a card read as shadowed leaves
    img = Image.fromarray(arr, "RGBA")
    img.save(OUT / "T_SI_Foliage.png")
    cards = {}
    names = ["leaves_orange", "leaves_red", "leaves_yellow", "grass_tuft"]
    for i, name in enumerate(names):
        col, row = i % 2, i // 2
        q = arr[row * 512:(row + 1) * 512, col * 512:(col + 1) * 512, 3]
        poly = outline(q)
        cards[name] = {"cell": [col, 1 - row], "outline_uv": poly}
    (OUT / "foliage_cards.json").write_text(json.dumps(cards, indent=1))
    print("FOLIAGE", OUT / "T_SI_Foliage.png", list(cards))


# --- polish 1 (2026-12-02, user: "퀄업에 집중해. 현재의 과한 로폴리버려도된다"): crisp paintings ------------------------
HQ = "20261202-1930"


def _field(h, w, seed, cells=6):
    """Smooth random field 0..1 (bilinear-upsampled random grid, two octaves), wraps in both directions."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for c, amp in ((cells, 0.7), (cells * 3, 0.3)):
        g = rng.random((c, c)).astype(np.float32)
        ys, xs = np.arange(h) / h * c, np.arange(w) / w * c
        y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
        fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        y1, x1 = (y0 + 1) % c, (x0 + 1) % c
        a, b = g[y0][:, x0], g[y0][:, x1]
        cc, d = g[y1][:, x0], g[y1][:, x1]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (cc * (1 - fx) + d * fx) * fy)
    return out


def seamless_crisp(a, seed=1, axes="xy", width=0.035):
    """Half-offset tiling with a ragged, narrow seam (the paint stays crisp; no cross-faded blur band)."""
    h, w, _ = a.shape
    b = a
    if "y" in axes:
        b = np.roll(b, h // 2, axis=0)
    if "x" in axes:
        b = np.roll(b, w // 2, axis=1)
    dx = np.abs(np.arange(w) / (w - 1) - 0.5)[None, :] * 2 if "x" in axes else np.zeros((1, w))
    dy = np.abs(np.arange(h) / (h - 1) - 0.5)[:, None] * 2 if "y" in axes else np.zeros((h, 1))
    d = np.maximum(dx, dy)
    n = _field(h, w, seed) - 0.5
    t = np.clip((d + 0.32 * n - 0.62) / width + 0.5, 0, 1)
    t = (t * t * (3 - 2 * t))[..., None]
    return a * (1 - t) + b * t


def _grade(a, gain):
    return np.clip(a * np.array(gain, np.float32)[None, None, :], 0, 255)


def _save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT / name)
    print("TILE", OUT / name, a.shape[1], "x", a.shape[0])


# card tracing ------------------------------------------------------------------------------------------------------
NB = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]   # clockwise, y down


def _dilate(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dy * dy + dx * dx <= r * r:
                out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def _erode(m, r):
    return ~_dilate(~m, r)


def _components(m):
    """4-connected components, largest first: list of bool masks."""
    lab = np.zeros(m.shape, np.int32)
    comps = []
    h, w = m.shape
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        k = len(comps) + 1
        stack, pix = [(y0, x0)], []
        lab[y0, x0] = k
        while stack:
            y, x = stack.pop()
            pix.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = k
                    stack.append((ny, nx))
        comps.append(pix)
    comps.sort(key=len, reverse=True)
    out = []
    for pix in comps:
        c = np.zeros(m.shape, bool)
        ys, xs = zip(*pix)
        c[list(ys), list(xs)] = True
        out.append(c)
    return out


def _fill_holes(m):
    outside = _components(~m)
    h, w = m.shape
    filled = m.copy()
    for c in outside:
        if not (c[0].any() or c[-1].any() or c[:, 0].any() or c[:, -1].any()):
            filled |= c
    return filled


def _moore(m):
    h, w = m.shape
    ys, xs = np.nonzero(m)
    k = np.lexsort((xs, ys))[0]
    s = (int(ys[k]), int(xs[k]))
    c, bdir, out = s, 6, [s]
    for _ in range(h * w * 2):
        for j in range(8):
            d = (bdir + 1 + j) % 8
            ny, nx = c[0] + NB[d][0], c[1] + NB[d][1]
            if 0 <= ny < h and 0 <= nx < w and m[ny, nx]:
                prev = (bdir + j) % 8
                py, px = c[0] + NB[prev][0], c[1] + NB[prev][1]
                c = (ny, nx)
                bdir = NB.index((py - ny, px - nx))
                break
        else:
            return out
        if c == s:
            return out
        out.append(c)
    return out


def _dp(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = np.array(pts[0], float), np.array(pts[-1], float)
    ab = b - a
    L = np.hypot(*ab)
    best, idx = -1.0, 0
    for i in range(1, len(pts) - 1):
        p = np.array(pts[i], float)
        dist = abs(ab[0] * (a[1] - p[1]) - ab[1] * (a[0] - p[0])) / L if L > 1e-9 else np.hypot(*(p - a))
        if dist > best:
            best, idx = dist, i
    if best > eps:
        return _dp(pts[:idx + 1], eps)[:-1] + _dp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def _simple(poly):
    n = len(poly)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = poly[j], poly[(j + 1) % n]
            if (cross(a, b, c) * cross(a, b, d) < 0) and (cross(c, d, a) * cross(c, d, b) < 0):
                return False
    return True


def trace_polys(alpha, res=256, close=2, eps=1.1, min_area=0.004, max_parts=8):
    """Outline polygons (uv 0..1 in the cell, v up) of the opaque parts of one card cell."""
    h, w = alpha.shape
    k = h // res
    m = alpha[:res * k, :res * k].reshape(res, k, res, k).mean(axis=(1, 3)) > 127
    m = np.pad(m, 4)
    m = _erode(_dilate(m, close), close)
    m = _fill_holes(m)
    polys = []
    for comp in _components(m)[:max_parts]:
        if comp.sum() < min_area * res * res:
            break
        ring = _moore(comp)
        e = eps
        while True:
            pts = _dp(ring + [ring[0]], e)[:-1]
            if len(pts) >= 3 and _simple(pts):
                break
            e *= 1.5
            if e > 20:
                break
        polys.append([(round((x - 4 + 0.5) / res, 4), round(1 - (y - 4 + 0.5) / res, 4)) for y, x in pts])
    return polys


def _key(cell):
    """Magenta ground -> alpha (red and crimson leaves stay opaque: they have no blue over green)."""
    a = cell.astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mag = np.minimum(r - g, b - g)
    alpha = np.clip(255 - (mag - 70) * 2.6, 0, 255)
    edge = alpha < 250
    a[..., 2] = np.where(edge, np.minimum(b, (r + g) / 2 + 25), b)      # despill the fringe
    return np.dstack([a, alpha]).astype(np.uint8)


def hq():
    def load(key):
        return Image.open(SRC / f"hq_{key}_{HQ}.png").convert("RGB")

    def square(img):
        s = min(img.size)
        return img.crop(((img.width - s) // 2, (img.height - s) // 2, (img.width + s) // 2, (img.height + s) // 2))

    # stone side: 2 x 2 m, the painting is the top 1.33 m, its bare stone continues it to 2 m; sideways seamless
    side = np.asarray(load("stone_side").resize((1024, 683), Image.LANCZOS), dtype=np.float32)
    side = seamless_crisp(side, seed=3, axes="x")
    full = np.zeros((1024, 1024, 3), np.float32)
    full[:683] = side
    ext = np.roll(side[683 - 400:683], 512, axis=1)
    full[624:1024] = ext
    blend = 683 - 624
    for i in range(blend):
        t = (i + 0.5) / blend
        full[624 + i] = side[624 + i] * (1 - t) + ext[i] * t
    # the concept's sunlit stone is warm beige-mauve (lit tops about 218, 167, 131), the painting a cooler grey;
    # measured on the Unity capture (polish 1a: tops 191, 157, 148 -> x 1.16, 1.08, 0.89 on top of the first grade)
    WARM = (1.22, 1.03, 0.83)
    _save(_grade(full, WARM), "T_SI_PropSide.png")
    for key, name, px, seed in (("stone_top", "PropTop", 1024, 4), ("cliff", "Cliff", 1024, 5),
                                ("grass", "Grass", 1024, 6), ("plaza", "Plaza", 1024, 7)):
        a = np.asarray(square(load(key)).resize((px, px), Image.LANCZOS), dtype=np.float32)
        a = seamless_crisp(a, seed=seed)
        if name == "PropTop":
            a = _grade(a, WARM)
        if name == "Plaza":                # to the concept's plaza earth (sRGB mean about 200, 152, 128)
            a = _grade(a, np.array((200.0, 152.0, 128.0)) / a.reshape(-1, 3).mean(0))
        _save(a, f"T_SI_{name}.png")
    # bare block tops, slabs and treads (M_SI_Stone): the bare lower part of the stone side painting, tiled both ways
    src = load("stone_side")
    h = src.height
    top = src.crop((0, int(h * 0.36), int(h * 0.64), h)).resize((1024, 1024), Image.LANCZOS)
    _save(_grade(seamless_crisp(np.asarray(top, dtype=np.float32), seed=9), WARM), "T_SI_Stone.png")
    bark = np.asarray(load("bark").resize((512, 1024), Image.LANCZOS), dtype=np.float32)
    _save(seamless_crisp(bark, seed=8), "T_SI_Bark.png")

    # cards: leaves (4) on the top row, plants (grass, fern, flowers, fallen leaves) on the bottom row; 512 px cells
    atlas = np.zeros((1024, 2048, 4), np.uint8)
    cards = {}
    names = {"leaves": ["leaves_orange", "leaves_red", "leaves_yellow", "leaves_deep"],
             "plants": ["grass_tuft", "fern", "flowers", "fallen_leaves"]}
    for row, key in enumerate(("leaves", "plants")):
        img = square(load(key))
        s = img.width // 2
        for i, name in enumerate(names[key]):
            cx, cy = i % 2, i // 2
            cell = img.crop((cx * s, cy * s, (cx + 1) * s, (cy + 1) * s)).resize((512, 512), Image.LANCZOS)
            rgba = _key(np.asarray(cell))
            rgba[rgba[..., 3] < 245, :3] = 0                 # the keyed fringe keeps magenta: repaint it
            rgba = bleed(rgba, rounds=14, known_from=245)
            if name in ("grass_tuft", "fern"):         # standing plants sit a little deeper than the lit lawn
                rgba[..., :3] = np.clip(rgba[..., :3] * np.array([0.84, 0.9, 0.78]), 0, 255).astype(np.uint8)
            atlas[row * 512:(row + 1) * 512, i * 512:(i + 1) * 512] = rgba
            polys = trace_polys(rgba[..., 3], max_parts=8 if name == "fallen_leaves" else 1)
            cards[name] = {"cell": [i, 1 - row], "grid": [4, 2], "polys": polys}
            print("CARD", name, [len(p) for p in polys])
    Image.fromarray(atlas, "RGBA").save(OUT / "T_SI_Foliage.png")
    (OUT / "foliage_cards.json").write_text(json.dumps(cards, indent=1))
    print("FOLIAGE", OUT / "T_SI_Foliage.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1:] or ["tiles", "foliage"]
    if "tiles" in what:
        tiles()
    if "foliage" in what:
        foliage()
    if "redo" in what:
        redo()
    if "hq" in what:
        hq()
