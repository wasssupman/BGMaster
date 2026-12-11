"""Same-spot comparison of a capture with its concept (theme-production/references/painted-look.md; from the CityDream
research, 2026-12-11). Numbers are for finding WHERE the picture differs (light pools, contact darkness, far air,
colour temperature); the user judges by looking. The style guide has no numeric rules.

  python3 Tools/LookCompare/compare.py <regions.json> name=image.png [name=image.png ...] [--sheet out.png]

regions.json (1920 x 1080 pixel polygons; one list for every image, or per image name with "default"):
  {"regions": {"far_sidewalk": [[[0,330],[390,330],[390,470],[0,470]]],
               "lawn": {"concept": [[...]], "default": [[...]]}}}

Per image: the frame and each region in CIELAB (D65): mean L*, its spread, the brush blotches (the spread of L* between
2 and 16 px: painted mottling, not edges or flat fills), the lit quarter's L* and chroma, the shaded quarter's hue and
chroma, lit b* minus shaded b* (warm-cool split), the share of warm and cool pixels. For the unity check put a floor
region and the big object surfaces (roofs, walls, a loud prop) side by side: in one painting their blotches and
chroma sit in one range.
--sheet: each image beside its 4-level grey posterization at 200 px wide: do the big value masses read the same?
"""
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw


def load(path, size=(1920, 1080)):
    im = Image.open(path).convert("RGB")
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im).astype(np.float64) / 255.0


def lab(img):
    lin = np.where(img <= 0.04045, img / 12.92, ((img + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return 116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])


def box(x, r):
    k = 2 * r + 1
    p = np.pad(x, r, mode="edge")
    c = np.pad(np.cumsum(np.cumsum(p, 0), 1), ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def hue(a, b):
    return (math.degrees(math.atan2(b, a)) + 360) % 360


def stats(L, A, B, m, blot=None):
    l, a, b = L[m], A[m], B[m]
    c = np.hypot(a, b)
    p25, p75 = np.percentile(l, [25, 75])
    lo, hi = l <= p25, l >= p75
    hh = (np.degrees(np.arctan2(b, a)) + 360) % 360
    return dict(C=c.mean(), L=l.mean(), sd=l.std(), blot=(blot[m].std() if blot is not None else float("nan")), litL=l[hi].mean(), litC=c[hi].mean(), lit_b=b[hi].mean(),
                shade_h=hue(a[lo].mean(), b[lo].mean()), shadeC=c[lo].mean(), split=b[hi].mean() - b[lo].mean(),
                warm=100 * np.mean((c > 8) & (hh >= 15) & (hh <= 100)), cool=100 * np.mean((c > 8) & (hh >= 240) & (hh <= 345)))


def mask(polys, shape):
    im = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([tuple(q) for q in p], fill=1)
    return np.asarray(im).astype(bool)


def line(name, s):
    return (f"{name:16s} L {s['L']:5.1f} sd {s['sd']:4.1f} blot {s['blot']:4.1f} C {s['C']:4.1f} | lit L {s['litL']:5.1f} C {s['litC']:4.1f} b {s['lit_b']:+5.1f}"
            f" | shade h {s['shade_h']:3.0f} C {s['shadeC']:4.1f} | split {s['split']:4.1f} | warm {s['warm']:3.0f}% cool {s['cool']:3.0f}%")


def main(argv):
    sheet = None
    if "--sheet" in argv:
        i = argv.index("--sheet")
        sheet = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    regions = json.loads(open(argv[0]).read())["regions"]
    images = [a.split("=", 1) for a in argv[1:]]
    thumbs = []
    for name, path in images:
        img = load(path)
        L, A, B = lab(img)
        blot = box(L, 1) - box(L, 8)
        print(f"== {name}: {path}")
        print(line("frame", stats(L, A, B, np.ones(L.shape, bool), blot)))
        for rname, polys in regions.items():
            if isinstance(polys, dict):
                polys = polys.get(name, polys.get("default"))
            print(line(rname, stats(L, A, B, mask(polys, L.shape), blot)))
        t = Image.open(path).convert("RGB").resize((200, round(200 * 1080 / 1920)), Image.LANCZOS)
        g = np.asarray(t.convert("L")).astype(np.float64)
        q = (np.digitize(g, np.percentile(g, [25, 50, 75])) * 85).astype(np.uint8)
        thumbs.append((t, Image.fromarray(q).convert("RGB")))
    if sheet:
        h = thumbs[0][0].size[1]
        out = Image.new("RGB", (404, (h + 4) * len(thumbs)), (255, 255, 255))
        for k, (t, q) in enumerate(thumbs):
            out.paste(t, (0, k * (h + 4)))
            out.paste(q, (204, k * (h + 4)))
        out.save(sheet)
        print("SHEET", sheet)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1:])
