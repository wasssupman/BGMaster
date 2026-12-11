"""The painted floor: put Codex's painting of the battle view onto the floor texture (theme-production/references/
painted-look.md; user 2026-12-11 "ㄱㄱㄱ", from CityDream polish 7).

Codex repaints the engine's view of the floor (warm pools, contact darkness, surface variation, the far air). Its
light is taken as a smooth gain over the engine's own capture of the same view, carried onto the floor texture
through the ID pass (which texel every screen pixel shows), and multiplied into the floor's own albedo (the tiled
floor rendered from above). Edges, markings and grain stay exact; only Codex's light and colour come through. The
script fits Codex's painting; it draws nothing.

  python3 Tools/FloorPaint/floorpaint.py compose <spec.json> <painting.png> <..._floorbase_<stamp>.png> [<albedo.png>]
      The capture's siblings (_floormask_, _floorid_, _floorframe_ of the same stamp) are read beside it. albedo
      defaults to <src>/floor_albedo_base.png; give the current texture for a correction pass (a capture of the painted
      floor against the same painting). Writes the spec's texture and a time-stamped copy in <src>.
  python3 Tools/FloorPaint/floorpaint.py soften <spec.json> <k> [<source.png>]
      Scales the colour of the painted light by k toward its own luminance gain (brightness kept): Codex tends to paint
      warmer than the approved concept. CityDream: 0.87.
  python3 Tools/FloorPaint/floorpaint.py calm <spec.json> [<radius m> [<source.png>]]
      Takes the cloudy blotches out of the painted light inside each surface (a slab, a lane) and keeps what changes at
      the floor's own edges (slab to slab, joints, kerbs): an edge-aware smoothing of the gain guided by the tiled
      floor. TrainPlatform 2026-12-11 (user "존나 지저분해 보이는데"): Codex's mottling read as grime. Radius 0.5 m.
"""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
Y709 = np.array([0.2126, 0.7152, 0.0722])


def load_spec(path):
    spec = json.loads(Path(path).read_text())
    for key in ("texture", "src", "build"):
        if spec.get(key):
            spec[key] = ROOT / spec[key]
    return spec


def load_rgb(path, size=None):
    im = Image.open(path).convert("RGB")
    if size and im.size != tuple(size):
        if abs(im.size[0] / im.size[1] - size[0] / size[1]) > 0.01:
            raise SystemExit(f"{path}: aspect {im.size} does not match {size}")
        im = im.resize(tuple(size), Image.LANCZOS)
    return np.asarray(im).astype(np.float64) / 255.0


def load_raw(path):
    info = json.loads(Path(path).with_suffix(".json").read_text())
    a = np.fromfile(path, dtype=np.float32).reshape(info["height"], info["width"], 4)
    return a[::-1].astype(np.float64)              # bottom row first -> top row first


def lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def box(x, r):                                     # box blur along both axes (edge-clamped), r in px
    for ax in (0, 1):
        pad = [(0, 0)] * x.ndim
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(x, pad, mode="edge"), axis=ax)
        hi = np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax)
        lo = np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)
        x = (hi - lo) / (2 * r + 1)
    return x


def blur(x, sigma):                                # three box passes ~ a gaussian
    r = max(1, int(round((math.sqrt(4 * sigma * sigma + 1) - 1) / 2)))
    for _ in range(3):
        x = box(x, r)
    return x


def grow(m):                                       # 3 x 3 dilation of a bool mask
    out = m.copy()
    out[1:] |= m[:-1]
    out[:-1] |= m[1:]
    out[:, 1:] |= m[:, :-1]
    out[:, :-1] |= m[:, 1:]
    return out


def stamped(spec, img, kind):
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    Path(spec["src"]).mkdir(parents=True, exist_ok=True)
    img.save(spec["texture"])
    img.save(Path(spec["src"]) / f"floorpaint_{stamp}.png")
    return stamp


# ------------------------------------------------------------------------------------------------------ compose
def compose(spec_path, painting, capture, albedo=None):
    spec = load_spec(spec_path)
    src = Path(spec["src"])
    cap_path = Path(capture)
    sib = lambda kind, ext: cap_path.with_name(cap_path.name.replace("_floorbase_", f"_{kind}_")).with_suffix(ext)
    cap = load_rgb(cap_path)
    H, W = cap.shape[:2]
    pnt = load_rgb(painting, (W, H))
    ids = load_raw(sib("floorid", ".f32"))
    frame = load_raw(sib("floorframe", ".f32"))
    green = load_rgb(sib("floormask", ".png"))
    if ids.shape[:2] != (H, W):
        raise SystemExit(f"ID pass {ids.shape[:2]} does not match the capture {(H, W)}")

    drawn = ids[..., 3] > 0.5
    floor = drawn & (ids[..., 2] > 0.75)
    hero = drawn & (ids[..., 2] > 0.25) & (ids[..., 2] < 0.75)
    nouv = floor & (ids[..., 0] == 0) & (ids[..., 1] == 0)
    if nouv.mean() > 0.001:
        print(f"WARNING {nouv.sum()} floor pixels have no FloorPaintUV (re-export the floor meshes)")
    # the check that the ID pass lines up with the camera's own render: the green mask is where the floor shows
    gmask = (green[..., 1] > 0.8) & (green[..., 0] < 0.25) & (green[..., 2] < 0.25)
    iou = (floor & gmask).sum() / max(1, (floor | gmask).sum())
    print(f"ID pass vs green mask: IoU {iou:.3f} ({floor.mean() * 100:.1f} % of the frame is floor)")
    if iou < 0.85:
        raise SystemExit("the ID pass does not line up with the capture (IoU < 0.85): check FloorPaintKit / the camera")

    # where Codex's light is read: the floor, eroded 2 px (its edges never line up to the pixel), minus the hero and
    # ~24 px round it (it moves in during the countdown: nothing Codex paints by it may stay on the floor)
    m = (blur((floor & ~nouv).astype(np.float64), 1.2) > 0.97)
    m &= ~(blur(hero.astype(np.float64), 12) > 0.02)
    mf = m.astype(np.float64)
    num, den = blur(lin(pnt) * mf[..., None], 8), blur(lin(cap) * mf[..., None], 8)
    cover = blur(mf, 8)
    lg = np.clip(np.log(np.maximum(num, 1e-5) / np.maximum(den, 1e-5)), -1.5, 1.5)

    # into the texture at a quarter of its size (the gain is smooth: 8 px on screen is a few texels here)
    tw, th = spec["size"]
    sw, sh = tw // 4, th // 4

    def bins(u, v):
        ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
        return ok, np.clip((u * sw).astype(int), 0, sw - 1) + sw * np.clip(((1 - v) * sh).astype(int), 0, sh - 1)

    use = m & (cover > 0.3)
    ok, idx = bins(ids[..., 0][use], ids[..., 1][use])
    cnt = np.bincount(idx[ok], minlength=sw * sh).reshape(sh, sw)
    lg_t = np.stack([np.bincount(idx[ok], weights=lg[..., c][use][ok], minlength=sw * sh) for c in range(3)], -1)
    lg_t = lg_t.reshape(sh, sw, 3) / np.maximum(cnt, 1)[..., None]
    valid = cnt > 0
    # what a hidden texel is filled from: open floor only. The floor within ~25 px of a standing thing carries its
    # contact darkness (painted where the camera sees the foot); spread into the floor hidden behind it, it would show
    # as a dark stain from any steeper camera (the game's top-down placement shot). TrainPlatform 2026-12-11.
    ring = blur((drawn & ~floor).astype(np.float64), 10) > 0.05
    ok2, idx2 = bins(ids[..., 0][use & ~ring], ids[..., 1][use & ~ring])
    source = np.bincount(idx2[ok2], minlength=sw * sh).reshape(sh, sw) > 0
    fl = (frame[..., 3] > 0.5) & (frame[..., 2] > 0.75)
    ok, idx = bins(frame[..., 0][fl], frame[..., 1][fl])
    inframe = np.bincount(idx[ok], minlength=sw * sh).reshape(sh, sw) > 0
    inframe = blur(inframe.astype(np.float64), 1.5) > 0.3          # close the sampling gaps

    # surface kinds: the floor's own materials (floor_ids.png): a hidden texel takes the light of the nearest
    # visible texels of its own material (a lawn's pool does not spill onto the road)
    meta = json.loads((src / "floor_ids.json").read_text())
    pal = np.array([c["rgb"] for c in meta["materials"]], dtype=np.float64)
    idim = np.asarray(Image.open(src / "floor_ids.png").convert("RGBA")).astype(np.float64)
    if idim.shape[:2] != (th, tw):
        raise SystemExit(f"floor_ids.png {idim.shape[:2][::-1]} does not match the texture size {tw}x{th}")
    q = idim[2::4, 2::4][:sh, :sw]
    dist = np.linalg.norm(q[..., None, :3] - pal[None, None], axis=-1)
    kind = np.where((q[..., 3] > 127) & (dist.min(-1) < 60), dist.argmin(-1), -1)

    def fill(sigmas, kinds_mask):
        out = np.zeros_like(lg_t)
        done = valid & kinds_mask
        out[done] = lg_t[done]
        known = (source & kinds_mask).astype(np.float64)
        for sigma in sigmas:
            if done[kinds_mask].all():
                break
            wk = blur(known, sigma)
            val = blur(lg_t * known[..., None], sigma) / np.maximum(wk, 1e-6)[..., None]
            new = kinds_mask & ~done & (wk > 0.02)
            out[new] = val[new]
            done |= new
        rest = kinds_mask & ~done
        if rest.any():
            out[rest] = np.median(lg_t[valid], axis=0) if valid.any() else 0.0
        return out

    def fill_all(sigmas):
        out = fill(sigmas, np.ones_like(valid))             # any material: for kinds the frame never shows
        for k in range(len(pal)):
            km = kind == k
            if (source & km).sum() >= 20:
                out[km] = fill(sigmas, km)[km]
        return out

    near, wide = fill_all((2, 4, 8, 16, 32, 64, 128)), fill_all((32, 64, 128))
    # beyond what the frame reaches the painting fades into its wide average over ~2.5 m (CityDream: 150 px)
    d = np.where(inframe, 0, 10 ** 6)
    reach, step = inframe.copy(), 0
    fade = 2.5 * sw / (spec["rect"][1] - spec["rect"][0])
    while not reach.all() and step < int(fade * 6):
        step += 1
        nxt = grow(reach)
        d[nxt & ~reach] = step
        reach = nxt
    w = np.exp(-np.minimum(d, step) / fade)[..., None]
    gain_small = np.exp(blur(wide + w * (near - wide), 1.5))
    gain = np.stack([np.asarray(Image.fromarray(gain_small[..., c].astype(np.float32)).resize((tw, th), Image.BILINEAR))
                     for c in range(3)], -1)
    base = load_rgb(albedo or src / "floor_albedo_base.png", (tw, th))
    img = Image.fromarray((srgb(lin(base) * gain) * 255 + 0.5).astype(np.uint8))
    stamp = stamped(spec, img, "compose")
    g = gain_small[valid]
    print(f"FLOOR PAINT {spec['texture']} copy floorpaint_{stamp}.png | texels seen {valid.mean() * 100:.0f} %, "
          f"in frame {inframe.mean() * 100:.0f} % | gain p5 {np.percentile(g, 5):.2f} p50 {np.percentile(g, 50):.2f} "
          f"p95 {np.percentile(g, 95):.2f}")


# ------------------------------------------------------------------------------------------------------ soften
def soften(spec_path, k, source=None):
    spec = load_spec(spec_path)
    k = float(k)
    t = load_rgb(source or spec["texture"])
    b = load_rgb(Path(spec["src"]) / "floor_albedo_base.png", (t.shape[1], t.shape[0]))
    lt, lb = lin(t), np.maximum(lin(b), 1e-4)
    g = lt / lb
    gy = ((lt @ Y709) / np.maximum(lb @ Y709, 1e-4))[..., None]
    out = srgb(np.clip(lb * (gy + k * (g - gy)), 0, 1))
    stamp = stamped(spec, Image.fromarray((out * 255 + 0.5).astype(np.uint8)), "soften")
    print("FLOOR SOFTEN", k, "from", source or spec["texture"], f"copy floorpaint_{stamp}.png")


# ------------------------------------------------------------------------------------------------------ calm
def calm(spec_path, radius=0.5, source=None):
    """Guided filter (He et al.) of the log gain over the tiled base: flat inside each surface of the base, the base's
    edges kept (eps (0.03)^2 on luminance: joints and slab-to-slab steps stay, a slab's own grain smooths)."""
    spec = load_spec(spec_path)
    t = load_rgb(source or spec["texture"]).astype(np.float32)
    b = load_rgb(Path(spec["src"]) / "floor_albedo_base.png", (t.shape[1], t.shape[0])).astype(np.float32)
    lb = np.maximum(lin(b), 1e-4)
    p = np.log(np.maximum(lin(t), 1e-4) / lb)
    guide = (b @ Y709.astype(np.float32))
    r = max(1, int(round(float(radius) * t.shape[1] / (spec["rect"][1] - spec["rect"][0]))))
    eps = 0.03 ** 2
    mI = box(guide, r)
    vI = box(guide * guide, r) - mI * mI
    out = np.empty_like(p)
    for c in range(3):
        mp = box(p[..., c], r)
        a = (box(guide * p[..., c], r) - mI * mp) / (vI + eps)
        out[..., c] = box(a, r) * guide + box(mp - a * mI, r)
    res = srgb(np.clip(lb * np.exp(out), 0, 1))
    stamp = stamped(spec, Image.fromarray((res * 255 + 0.5).astype(np.uint8)), "calm")
    print(f"FLOOR CALM radius {radius} m ({r} px) from", source or spec["texture"], f"copy floorpaint_{stamp}.png")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "compose" and len(a) in (4, 5):
        compose(*a[1:])
    elif a and a[0] == "soften" and len(a) in (3, 4):
        soften(*a[1:])
    elif a and a[0] == "calm" and len(a) in (2, 3, 4):
        calm(*a[1:])
    else:
        raise SystemExit(__doc__)
