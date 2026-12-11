"""CityDream painted floor (2026-12-11, reports/실시간 3D 그림풍 배경 기법.md option 1, user "ㄱㄱ").

The floor the battle camera sees gets one unique texture, T_CD_FloorPaint (4096 x 2048 over cd_scene.FLOOR_RECT,
70 x 35 m aligned to the iso screen). Its surface is the tiled floor as built (Codex's tile paintings, the road paint,
manholes and drains), rendered straight down; its light is Codex's painting of the battle view
(codex_floorpaint_prompt.md: warm pools, contact darkness, slab and asphalt variation, the far corner's air), taken as
a smooth gain over the engine's own capture of the same view and carried back onto the floor through the iso camera.
Edges, markings and grain stay exact; Codex's light and colour come through. The script only fits Codex's painting.

  base     (Blender)  Blender -b --factory-startup --python cd_floorpaint.py -- base
           builds the scene with the tiled floor (CD_FLOOR_TILES=1), renders the floor's albedo from above to
           Textures/src/floor_albedo_base.png and writes the 16:9 iso camera to Textures/src/floor_camera.json;
           nothing is saved to CityDream.blend.
  compose  (python3)  python3 cd_floorpaint.py compose <painting> <capture> <mask> [<albedo>]
           painting = Codex's painted battle view, capture = the engine's floor-base capture it was painted over,
           mask = the floor-mask capture (green where the floor shows); albedo defaults to floor_albedo_base.png
           (pass the current T_CD_FloorPaint.png for a correction pass against a capture of it).
           Writes Textures/T_CD_FloorPaint.png and a time-stamped copy in Textures/src.
  soften   (python3)  python3 cd_floorpaint.py soften <k> [<source>]
           scales the colour of the painted light by k (luminance kept), toward the concept's calmer colour.
"""
import json
import math
import os
import sys
from datetime import datetime
from pathlib import Path

SRC = Path(__file__).resolve().parent
THEME = SRC.parent
TEX = THEME / "Textures"
BASE = TEX / "src" / "floor_albedo_base.png"
CAMERA = TEX / "src" / "floor_camera.json"
SIZE = (4096, 2048)
FLOOR_OBJECTS = ("SM_CD_Ground", "SM_CD_RoadPaint", "SM_CD_Manholes")


def blender_base():
    import importlib.util
    import bpy
    from mathutils import Vector
    os.environ["CD_FLOOR_TILES"] = "1"
    spec = importlib.util.spec_from_file_location("cd_scene", SRC / "cd_scene.py")
    cs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cs)
    sc = cs.scene_reset()
    cs.build(sc)
    for ob in list(sc.collection.all_objects):         # a list: setting hide_render ends the live iterator early
        ob.hide_render = ob.name not in FLOOR_OBJECTS
    r0, r1, f0, f1 = cs.FLOOR_RECT
    R, F = Vector((*cs.FLOOR_R, 0)), Vector((*cs.FLOOR_F, 0))
    cam_data = bpy.data.cameras.new("CAM_FloorPaint")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = r1 - r0
    cam_data.clip_end = 200.0
    cam = bpy.data.objects.new("CAM_FloorPaint", cam_data)
    sc.collection.objects.link(cam)
    cam.location = R * ((r0 + r1) / 2) + F * ((f0 + f1) / 2) + Vector((0, 0, 40.0))
    cam.rotation_euler = (0.0, 0.0, math.atan2(R.y, R.x))          # image right = R, image up = F (far)
    sc.camera = cam
    try:
        sc.render.engine = "BLENDER_WORKBENCH"
    except TypeError as e:
        raise SystemExit(f"no workbench engine: {e}")
    sh = sc.display.shading
    sh.light = "FLAT"
    sh.color_type = "TEXTURE"
    sc.display.render_aa = "16"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.resolution_x, sc.render.resolution_y = SIZE
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.filepath = str(BASE)
    BASE.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    loc, rot = cs.BO.iso_camera(cs.BO.ISO_PITCH, cs.BO.ISO_YAW, 16 / 9)
    bus = [list(ob.matrix_world @ Vector(c)) for ob in sc.collection.all_objects
           if ob.type == "MESH" and ob.data.name.startswith("SM_CD_Bus")
           and "AST_CityDream" not in [c_.name for c_ in ob.users_collection] for c in ob.bound_box]   # the placed bus
    CAMERA.write_text(json.dumps({
        "bus_box": bus,
        "loc": list(loc), "matrix": [list(r) for r in rot.to_matrix()], "lens_fov": cs.BO.LENS_FOV, "aspect": 16 / 9,
        "rect": list(cs.FLOOR_RECT), "R": list(cs.FLOOR_R), "F": list(cs.FLOOR_F), "z": cs.Z_WALK / 2}, indent=1))
    print("FLOOR BASE", BASE, "CAMERA", CAMERA)


# ------------------------------------------------------------------------------------------------------ compose
def compose(painting, capture, mask, albedo=None):
    import numpy as np
    from PIL import Image

    def load(path, size=None):
        im = Image.open(path).convert("RGB")
        if size and im.size != size:
            if abs(im.size[0] / im.size[1] - size[0] / size[1]) > 0.01:
                raise SystemExit(f"{path}: aspect {im.size} does not match {size}")
            im = im.resize(size, Image.LANCZOS)
        return np.asarray(im).astype(np.float64) / 255.0

    def lin(a):
        return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)

    def srgb(a):
        a = np.clip(a, 0, 1)
        return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)

    def box(x, r):                               # box blur along both axes (edge-clamped), r in px
        for ax in (0, 1):
            pad = [(0, 0)] * x.ndim
            pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(x, pad, mode="edge"), axis=ax)
            hi = np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax)
            lo = np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)
            x = (hi - lo) / (2 * r + 1)
        return x

    def blur(x, sigma):                          # three box passes ~ a gaussian
        r = max(1, int(round((math.sqrt(4 * sigma * sigma + 1) - 1) / 2)))
        for _ in range(3):
            x = box(x, r)
        return x

    cap = load(capture)
    H, W = cap.shape[:2]
    pnt = load(painting, (W, H))
    m = load(mask)
    cam = json.loads(CAMERA.read_text())
    M = np.array(cam["matrix"])
    ty = math.tan(math.radians(cam["lens_fov"]) / 2)
    tx = ty * cam["aspect"]

    def project(P):                                                   # world (..., 3) -> pixel u, v
        q = (P - np.array(cam["loc"])) @ M                            # camera space (columns: right, up, back)
        return ((0.5 + (q[..., 0] / -q[..., 2]) / tx / 2) * W - 0.5, (0.5 - (q[..., 1] / -q[..., 2]) / ty / 2) * H - 0.5)

    # where the floor shows (eroded 2 px: Codex's edges never line up to the pixel), minus the held bus and 24 px
    # round it: the bus drives in, so a shadow Codex paints by it must not stay on the empty road
    floor = ((m[..., 1] > 0.8) & (m[..., 0] < 0.25) & (m[..., 2] < 0.25)).astype(np.float64)
    floor = (blur(floor, 1.2) > 0.97).astype(np.float64)
    from PIL import ImageDraw
    bu, bv = project(np.array(cam["bus_box"]))
    pts = sorted(zip(bu.tolist(), bv.tolist()))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    hull = []
    for seq in (pts, pts[::-1]):                                      # monotone chain convex hull
        part = []
        for p_ in seq:
            while len(part) >= 2 and cross(part[-2], part[-1], p_) <= 0:
                part.pop()
            part.append(p_)
        hull += part[:-1]
    busimg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(busimg).polygon(hull, fill=255)
    busmask = blur(np.asarray(busimg).astype(np.float64) / 255.0, 12) > 0.02
    floor[busmask] = 0.0
    fm = floor[..., None]
    num, den = blur(lin(pnt) * fm, 8), blur(lin(cap) * fm, 8)
    cover = blur(floor, 8)
    lg = np.clip(np.log(np.maximum(num, 1e-5) / np.maximum(den, 1e-5)), -1.5, 1.5)

    # texture space, at a quarter of the texture: the gain is smooth (8 px on screen ~ 0.2 m ~ 3 texels here)
    base = load(albedo or BASE)
    th, tw = base.shape[:2]
    sh, sw = th // 4, tw // 4
    small = np.asarray(Image.fromarray((base * 255).astype(np.uint8)).resize((sw, sh), Image.BOX)).astype(np.float64) / 255
    r0, r1, f0, f1 = cam["rect"]
    R, F = np.array(cam["R"]), np.array(cam["F"])
    rg, fg = np.meshgrid(r0 + (np.arange(sw) + 0.5) / sw * (r1 - r0), f1 - (np.arange(sh) + 0.5) / sh * (f1 - f0))
    u, v = project(np.stack([rg * R[0] + fg * F[0], rg * R[1] + fg * F[1], np.full_like(rg, cam["z"])], -1))

    def sample(img, u, v):                                            # bilinear, edge-clamped
        u = np.clip(u, 0, W - 1.001)
        v = np.clip(v, 0, H - 1.001)
        x0, y0 = np.floor(u).astype(int), np.floor(v).astype(int)
        dx, dy = u - x0, v - y0
        if img.ndim == 3:
            dx, dy = dx[..., None], dy[..., None]
        return (img[y0, x0] * (1 - dx) * (1 - dy) + img[y0, x0 + 1] * dx * (1 - dy)
                + img[y0 + 1, x0] * (1 - dx) * dy + img[y0 + 1, x0 + 1] * dx * dy)

    inframe = (u >= 0) & (u <= W - 1) & (v >= 0) & (v <= H - 1)
    valid = inframe & (sample(cover, u, v) > 0.3)
    lg_t = sample(lg, u, v)
    # surface kinds from the tiled floor's own colours: lawn (green), road (dark, with its markings), sidewalk (light)
    lum = small @ np.array([0.2126, 0.7152, 0.0722])
    green = (small[..., 1] > small[..., 0] * 1.08) & (small[..., 1] > small[..., 2] * 1.15)
    paint = (lum > 0.55) | ((small[..., 0] > 0.55) & (small[..., 2] < small[..., 0] * 0.6))
    road = (lum < 0.40) & ~green
    road = road | (paint & (blur(road.astype(np.float64), 6) > 0.35))
    kinds = [green, road, ~green & ~road & (lum > 0.02)]
    def fill(sigmas):                     # each hidden texel from the nearest scale that has visible texels of its kind
        out = np.zeros_like(lg_t)
        for kind in kinds:
            known = (valid & kind).astype(np.float64)
            done = valid & kind
            out[done] = lg_t[done]
            for sigma in sigmas:
                if done[kind].all():
                    break
                wk = blur(known, sigma)
                val = blur(lg_t * known[..., None], sigma) / np.maximum(wk, 1e-6)[..., None]
                ok = kind & ~done & (wk > 0.02)
                out[ok] = val[ok]
                done |= ok
            rest = kind & ~done
            if rest.any() and known.any():
                out[rest] = np.median(lg_t[known > 0], axis=0)
        return out
    near, wide = fill((3, 6, 12, 24, 48, 96, 192)), fill((48, 96, 192))
    # beyond the 16:9 frame (the 21:9 sides) the painting fades into its wide average over ~150 px of screen
    d_out = np.maximum(np.maximum(-u, u - (W - 1)), np.maximum(-v, v - (H - 1)))
    w = np.exp(-np.maximum(d_out, 0) / 150.0)[..., None]
    gain_small = np.exp(blur(wide + w * (near - wide), 1.5))
    gain = np.stack([np.asarray(Image.fromarray(gain_small[..., c].astype(np.float32)).resize((tw, th), Image.BILINEAR))
                     for c in range(3)], -1)
    result = srgb(lin(base) * gain)
    img = Image.fromarray((result * 255 + 0.5).astype(np.uint8))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    img.save(TEX / "T_CD_FloorPaint.png")
    img.save(TEX / "src" / f"floorpaint_{stamp}.png")
    g = gain_small[valid]
    print("FLOOR PAINT", TEX / "T_CD_FloorPaint.png", f"gain on the visible floor: p5 {np.percentile(g, 5):.2f}"
          f" p50 {np.percentile(g, 50):.2f} p95 {np.percentile(g, 95):.2f}", "copy", stamp)


def soften(k, source=None):
    """Scale the colour of the painted light (the gain of T_CD_FloorPaint, or of `source`, over the tiled base) by k
    toward its own luminance gain, in linear light, so the pools keep their brightness: Codex paints them warmer than
    the approved concept (C* 61 vs 49 beside the subway globes). 0.75 was far too much: the grading amplifies it."""
    import numpy as np
    from PIL import Image
    k = float(k)
    t = np.asarray(Image.open(source or TEX / "T_CD_FloorPaint.png").convert("RGB")).astype(np.float64) / 255
    b = np.asarray(Image.open(BASE).convert("RGB")).astype(np.float64) / 255
    lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    Y = np.array([0.2126, 0.7152, 0.0722])
    lt, lb = lin(t), np.maximum(lin(b), 1e-4)
    g = lt / lb
    gy = ((lt @ Y) / np.maximum(lb @ Y, 1e-4))[..., None]
    out = np.clip(lb * (gy + k * (g - gy)), 0, 1)
    out = np.where(out <= 0.0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - 0.055)
    img = Image.fromarray((out * 255 + 0.5).astype(np.uint8))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    img.save(TEX / "T_CD_FloorPaint.png")
    img.save(TEX / "src" / f"floorpaint_{stamp}.png")
    print("FLOOR SOFTEN", k, "from", source or "T_CD_FloorPaint.png", "copy", stamp)


def extend(old_albedo, old_rect):
    """Grow the painted floor to the current FLOOR_RECT without repainting (2026-12-11, the board grew to 29 x 12 and
    the wider view sees past the old rectangle). The painting is the tiled floor times a smooth light gain; inside the
    old rectangle the gain is recovered exactly (T_CD_FloorPaint over the old albedo, `old_albedo`, at `old_rect`
    "r0,r1,f0,f1"), and beyond it each texel takes the gain of the nearest painted floor of its kind (lawn, road,
    sidewalk), as compose already does past the 16:9 frame. Run after `base` has rendered the new rectangle's albedo."""
    import numpy as np
    from PIL import Image

    def load(path):
        return np.asarray(Image.open(path).convert("RGB")).astype(np.float64) / 255.0

    def lin(a):
        return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)

    def srgb(a):
        a = np.clip(a, 0, 1)
        return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)

    def box(x, r):
        for ax in (0, 1):
            pad = [(0, 0)] * x.ndim
            pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(x, pad, mode="edge"), axis=ax)
            x = (np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax)
                 - np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
        return x

    def blur(x, sigma):
        r = max(1, int(round((math.sqrt(4 * sigma * sigma + 1) - 1) / 2)))
        for _ in range(3):
            x = box(x, r)
        return x

    def quarter(a):                                                   # 4 x 4 mean
        h, w = a.shape[0] // 4, a.shape[1] // 4
        return a[:h * 4, :w * 4].reshape(h, 4, w, 4, -1).mean(axis=(1, 3))

    o0, o1, g0, g1 = (float(v) for v in old_rect.split(","))
    t_old, b_old, b_new = load(TEX / "T_CD_FloorPaint.png"), load(old_albedo), load(BASE)
    lg_old = np.log(np.maximum(quarter(lin(t_old)), 1e-5) / np.maximum(quarter(lin(b_old)), 1e-5))
    oh, ow = lg_old.shape[:2]
    cam = json.loads(CAMERA.read_text())
    r0, r1, f0, f1 = cam["rect"]
    small = quarter(b_new)
    sh, sw = small.shape[:2]
    rg, fg = np.meshgrid(r0 + (np.arange(sw) + 0.5) / sw * (r1 - r0), f1 - (np.arange(sh) + 0.5) / sh * (f1 - f0))
    u = (rg - o0) / (o1 - o0) * ow - 0.5                              # old quarter texel coordinates
    v = (g1 - fg) / (g1 - g0) * oh - 0.5
    inside = (u >= 1) & (u <= ow - 2) & (v >= 1) & (v <= oh - 2)
    uc, vc = np.clip(u, 0, ow - 1.001), np.clip(v, 0, oh - 1.001)
    x0, y0 = np.floor(uc).astype(int), np.floor(vc).astype(int)
    dx, dy = (uc - x0)[..., None], (vc - y0)[..., None]
    lg = (lg_old[y0, x0] * (1 - dx) * (1 - dy) + lg_old[y0, x0 + 1] * dx * (1 - dy)
          + lg_old[y0 + 1, x0] * (1 - dx) * dy + lg_old[y0 + 1, x0 + 1] * dx * dy)
    # surface kinds from the tiled floor's own colours, as compose
    lum = small @ np.array([0.2126, 0.7152, 0.0722])
    green = (small[..., 1] > small[..., 0] * 1.08) & (small[..., 1] > small[..., 2] * 1.15)
    paint = (lum > 0.55) | ((small[..., 0] > 0.55) & (small[..., 2] < small[..., 0] * 0.6))
    road = (lum < 0.40) & ~green
    road = road | (paint & (blur(road.astype(np.float64), 6) > 0.35))
    out = np.where(inside[..., None], lg, 0.0)
    for kind in (green, road, ~green & ~road):
        known = (inside & kind).astype(np.float64)
        done = inside & kind
        for sigma in (3, 6, 12, 24, 48, 96, 192):
            if done[kind].all():
                break
            wk = blur(known, sigma)
            val = blur(lg * known[..., None], sigma) / np.maximum(wk, 1e-6)[..., None]
            ok = kind & ~done & (wk > 0.02)
            out[ok] = val[ok]
            done |= ok
        rest = kind & ~done
        if rest.any() and known.any():
            out[rest] = np.median(lg[known > 0], axis=0)
    # soften only the new part's seam: inside stays exactly the old gain
    soft = blur(out, 1.5)
    out = np.where(inside[..., None], out, soft)
    th, tw = b_new.shape[:2]
    gain = np.stack([np.asarray(Image.fromarray(np.exp(out[..., c]).astype(np.float32)).resize((tw, th), Image.BILINEAR))
                     for c in range(3)], -1)
    result = srgb(lin(b_new) * gain)
    img = Image.fromarray((result * 255 + 0.5).astype(np.uint8))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    img.save(TEX / "T_CD_FloorPaint.png")
    img.save(TEX / "src" / f"floorpaint_{stamp}.png")
    print("FLOOR EXTEND", f"old rect {old_rect} -> {cam['rect']}, texels from the old painting {inside.mean() * 100:.0f} %",
          "copy", stamp)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if args and args[0] == "base":
        blender_base()
    elif args and args[0] == "compose":
        compose(*args[1:])
    elif args and args[0] == "soften":
        soften(*args[1:])
    elif args and args[0] == "extend":
        extend(*args[1:])
    else:
        raise SystemExit(__doc__)
