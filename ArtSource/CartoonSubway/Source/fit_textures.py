"""Fit Codex's paintings (Textures/raw/*.png) into the theme textures (Textures/T_Sub<Name>_BC.png).

Scripts only fit, tile and pack the paintings: resize, make the repeat seamless (cross-fade with the half-offset
copy), and pack atlases. Run with the system python3 (PIL + numpy):  python3 fit_textures.py
Atlas rects (u0, v0, u1, v1, v up) are mirrored in subway_scene.py (REG).
"""
import json
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "Textures", "raw")
OUT = os.path.join(HERE, "..", "Textures")


def load(n):
    return Image.open(os.path.join(RAW, n + ".png")).convert("RGB")


def seamless(img, x=True, y=True, feather=0.22):
    """Cross-fade with the half-rolled copy: the rolled copy is continuous across the wrap, the original covers the
    middle where the rolled copy has its seams."""
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    r = a.copy()
    if x:
        r = np.roll(r, w // 2, axis=1)
    if y:
        r = np.roll(r, h // 2, axis=0)

    def ramp(n):
        t = np.abs(np.linspace(-1, 1, n))           # 0 centre .. 1 edge
        return np.clip((t - (1 - 2 * feather)) / (2 * feather), 0, 1)

    m = np.zeros((h, w), np.float32)
    if x:
        m = np.maximum(m, ramp(w)[None, :])
    if y:
        m = np.maximum(m, ramp(h)[:, None])
    m = m[..., None]
    out = a * (1 - m) + r * m
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def save(img, name):
    p = os.path.join(OUT, name + ".png")
    img.save(p)
    print("wrote", p, img.size)


def paste_rect(atlas, img, R):
    """Paste img into atlas rect R = (u0, v0, u1, v1), v up."""
    W, H = atlas.size
    u0, v0, u1, v1 = R
    box = (round(u0 * W), round((1 - v1) * H), round(u1 * W), round((1 - v0) * H))
    atlas.paste(img.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])


def decal_cells():
    """The four decal paintings (boarding mark, puddle, grime, panel joint) keyed off their magenta ground: RGBA."""
    d = np.asarray(load("decals")).astype(np.float32)
    h, w = d.shape[:2]
    dist = np.sqrt(((d - np.array([255, 0, 255], np.float32)) ** 2).sum(-1))
    a = np.clip((dist - 120) / 70, 0, 1)
    # despill: pull the magenta fringe back to grey (no decal colour has both red and blue above green)
    spill = np.clip(np.minimum(d[..., 0], d[..., 2]) - d[..., 1], 0, None)
    d = d - spill[..., None] * np.array([1, 0, 1], np.float32)
    rgba = np.concatenate([d, a[..., None] * 255], -1)
    cells = {}
    for name, (cx, cy) in {"board": (0, 0), "puddle": (1, 0), "grime": (0, 1), "seam": (1, 1)}.items():
        c = rgba[cy * h // 2:(cy + 1) * h // 2, cx * w // 2:(cx + 1) * w // 2]
        ys, xs = np.nonzero(c[..., 3] > 30)
        c = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        cells[name] = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGBA")
    return cells


def stage_dress(ha, lay):
    """Darken the stage toward the left, right and bottom (the lit middle stays), then lay Codex's decals on it at
    their places in metres (floor_layout.json, written by subway_scene.py): panel joints, grime at walls and stair
    feet, puddles round the cones, boarding marks at the train doors."""
    H, W = ha.shape[:2]
    hb = lay["hero"]
    sx = W / (hb["x1"] - hb["x0"])
    sy = H / (hb["y1"] - hb["y0"])
    X = hb["x0"] + (np.arange(W) + .5) / sx
    Y = hb["y1"] - (np.arange(H) + .5) / sy
    side = 1 - .18 * np.clip((np.abs(X) - 6) / 12, 0, 1) ** 1.3           # 1 .. .70 at x +-18
    bottom = 1 - .12 * np.clip((-1 - Y) / (-1 - hb["y0"]), 0, 1) ** 1.2   # 1 .. .78 at the near edge
    ha = ha * (side[None, :] * bottom[:, None])[..., None]
    img = Image.fromarray(np.clip(ha, 0, 255).astype(np.uint8)).convert("RGBA")
    cells = decal_cells()

    def put(cell, x, y, w, d, alpha=1.0, rot=0, mul=0.0):
        c = cells[cell]
        if rot:
            c = c.rotate(rot, expand=True)
        pw, ph = max(2, int(w * sx)), max(2, int(d * sy))
        c = c.resize((pw, ph), Image.LANCZOS)
        if alpha < 1:
            a = np.asarray(c).astype(np.float32)
            a[..., 3] *= alpha
            c = Image.fromarray(a.astype(np.uint8), "RGBA")
        px = int((x - hb["x0"]) * sx - pw / 2)
        py = int((hb["y1"] - y) * sy - ph / 2)
        if mul:   # grime darkens: the painting's shape as a multiply mask (its grey would lighten a dark floor)
            nonlocal_img = np.asarray(img).astype(np.float32)
            pad = int(max(pw, ph) * .2)
            big = Image.new("L", (pw + 2 * pad, ph + 2 * pad), 0)
            big.paste(c.getchannel("A"), (pad, pad))
            soft = big.filter(ImageFilter.GaussianBlur(max(pw, ph) * .06))
            a = np.asarray(soft).astype(np.float32) / 255.0
            px, py, pw, ph = px - pad, py - pad, pw + 2 * pad, ph + 2 * pad
            x0, y0 = max(px, 0), max(py, 0)
            x1, y1 = min(px + pw, W), min(py + ph, H)
            m = a[y0 - py:y1 - py, x0 - px:x1 - px, None]
            nonlocal_img[y0:y1, x0:x1, :3] *= 1 - m * mul
            img.paste(Image.fromarray(nonlocal_img.astype(np.uint8)))
            return
        img.alpha_composite(c, (px, py)) if 0 <= px and 0 <= py and px + pw <= W and py + ph <= H else \
            img.paste(c, (px, py), c)

    # a few long joints (not a grid: a full grid read as battle cells)
    for (x0, x1, y) in lay["seams"]["h"]:
        for xa in np.arange(x0, x1 - .1, 6.0):
            xb = min(xa + 6.0, x1)
            put("seam", (xa + xb) / 2, y, xb - xa + .1, .12, .35)
    for (x, y0, y1) in lay["seams"]["v"]:
        put("seam", x, (y0 + y1) / 2, .12, y1 - y0, .35, rot=90)
    for x, y, w, d in lay["grime"]:
        put("grime", x, y, w, d, mul=.24)
    for x, y, w, d in lay["puddles"]:
        put("puddle", x, y, w, d, .7)
    bd = lay["boarding"]
    for x in lay["doors"]:
        if hb["x0"] + 1 < x < hb["x1"] - 1:
            put("board", x, bd["y"], bd["w"], bd["d"], .9)
    return np.asarray(img.convert("RGB")).astype(np.float32)


def main():
    L = Image.LANCZOS
    floor = seamless(load("floor").resize((2048, 2048), L))
    if os.path.exists(os.path.join(RAW, "floorhero.png")):
        # stage floor (the lit middle of the platform, X -18 .. 18): Codex faded its outer 6% back to the base colour,
        # which read as a lighter frame -> crop it off. The plain floor beyond is toned to the stage's dark rim, so the
        # whole platform follows one value plan (lit middle, darker outside) with no seam.
        hero = load("floorhero")
        w, h = hero.size
        cx, cy = int(w * .075), int(h * .075)
        hero = hero.crop((cx, cy, w - cx, h - cy)).resize((2048, 1024), L)
        ha = np.asarray(hero).astype(np.float32)
        # the painting's value steps (lit middle / darker rim, patches, scuffs) are too gentle to read from the battle
        # camera: widen them 1.8x around the painting's mean colour (hue and brushwork unchanged)
        mean = ha.reshape(-1, 3).mean(0)
        ha = np.clip(mean + (ha - mean) * 1.8, 0, 255)
        lay = json.load(open(os.path.join(HERE, "floor_layout.json")))
        ha = stage_dress(ha, lay)
        b = 40
        rim = np.concatenate([ha[:, :b].reshape(-1, 3), ha[:, -b:].reshape(-1, 3)]).mean(0)
        fa = np.asarray(floor).astype(np.float32)
        fa = fa * (rim / fa.reshape(-1, 3).mean(0))
        floor = Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8))
        # last 3% of the stage's left / right columns ease to the toned floor's mean
        ramp = np.clip(np.minimum(np.arange(2048), 2047 - np.arange(2048)) / 60.0, 0, 1)[None, :, None]
        ha = ha * ramp + rim[None, None, :] * (1 - ramp)
        save(Image.fromarray(np.clip(ha, 0, 255).astype(np.uint8)), "T_SubFloorHero_BC")
    save(floor, "T_SubFloor_BC")
    save(seamless(load("edge").resize((2048, 1024), L), y=False), "T_SubEdge_BC")
    save(seamless(load("wall").resize((2048, 1024), L), y=False), "T_SubWall_BC")
    track = "track2" if os.path.exists(os.path.join(RAW, "track2.png")) else "track"   # final polish: gravel ballast
    tr = np.asarray(seamless(load(track).resize((2048, 1024), L), y=False)).astype(np.float32) * 1.35   # reads in the dark trench
    save(Image.fromarray(np.clip(tr, 0, 255).astype(np.uint8)), "T_SubTrack_BC")
    save(load("column").resize((1024, 2048), L), "T_SubColumn_BC")
    if os.path.exists(os.path.join(RAW, "concrete.png")):
        save(seamless(load("concrete").resize((2048, 2048), L)), "T_SubConcrete_BC")
    if os.path.exists(os.path.join(RAW, "tunnel.png")):
        save(seamless(load("tunnel").resize((2048, 1024), L), y=False), "T_SubTunnel_BC")

    if os.path.exists(os.path.join(RAW, "escalator.png")):
        save(load("escalator").resize((2048, 1024), L), "T_SubEscalator_BC")
    if os.path.exists(os.path.join(RAW, "interior.png")):
        save(load("interior").resize((2048, 1024), L), "T_SubInterior_BC")

    # train atlas: side bay top half, cab front bottom-left, roof / underframe bottom-right
    tr = Image.new("RGB", (2048, 2048), (90, 94, 92))
    paste_rect(tr, load("trainside"), (0, .5, 1, 1))
    paste_rect(tr, load("trainfront"), (0, 0, .5, .5))
    roof = load("trainroof")
    w, h = roof.size
    paste_rect(tr, roof.crop((0, 0, w, h // 2)), (.5, .25, 1, .5))
    paste_rect(tr, roof.crop((0, h // 2, w, h)), (.5, 0, 1, .25))
    save(tr, "T_SubTrain_BC")

    # props atlas: three 2x2 sheets + concrete
    pr = Image.new("RGB", (2048, 2048), (110, 112, 108))
    for n, R in (("propsA", (0, .5, .5, 1)), ("propsB", (.5, .5, 1, 1)), ("propsC", (0, 0, .5, .5)), ("concrete", (.5, 0, 1, .5))):
        if os.path.exists(os.path.join(RAW, n + ".png")):
            paste_rect(pr, load(n), R)
    save(pr, "T_SubProps_BC")

    # second props atlas: propsD (ticket machine, snack vending, news box, boxes) | propsE (glass lift panel, name
    # board, exit sign, poster); the exit sign also on its own for the self-lit sign material
    if os.path.exists(os.path.join(RAW, "propsD.png")):
        p2 = Image.new("RGB", (2048, 1024))
        paste_rect(p2, load("propsD"), (0, 0, .5, 1))
        paste_rect(p2, load("propsE"), (.5, 0, 1, 1))
        save(p2, "T_SubProps2_BC")
        e = load("propsE")
        w, h = e.size
        save(e.crop((0, h // 2, w // 2, h)).resize((512, 512), L), "T_SubSigns_BC")

    # glow swatches (emissive colours only; 4 x 2 cells): the lit parts take one flat colour each
    sw = [(232, 246, 240), (255, 226, 170), (255, 236, 150), (255, 170, 90),
          (255, 70, 60), (90, 255, 140), (255, 150, 40), (7, 9, 17)]   # last: near-black navy (foreground silhouettes)
    g = Image.new("RGB", (512, 256))
    for i, c in enumerate(sw):
        x, y = (i % 4) * 128, (i // 4) * 128
        g.paste(Image.new("RGB", (128, 128), c), (x, y))
    save(g, "T_SubGlow_BC")


if __name__ == "__main__":
    main()
