"""Map compositions: the camera a theme is built for, shared by Blender scripts and the Unity builders.

Standard themes have no composition file and use fest_kit / BattleCameraDefaults as before. A theme built for another
composition copies its profile (Tools/Composition/<id>.json) to ArtSource/<Theme>/Source/composition.json when
scene-refine starts; every later step reads that pinned copy:

- Blender: `frame`, `blender_camera`, `apply_blender` (CAM_Battle), `seen` (precision zone), `card_yaw` (camera cards).
- Unity: ThemeStageKit.LoadComposition(path) reads the same file; ThemeStageKit.FrameBoard frames it like the game,
  FloorPaintKit.ApplyGameShot maps it into a BGMaster scene (theme-production/references/composition-iso.md §2).

Plain Python (no bpy), so it also runs outside Blender: `python3 Tools/Composition/composition.py` checks the maths
against the numbers CityDream was built and measured with.

The framing is the game's (dreamsquad RuntimeMapVisualCameraFraming.CalculateGridFrame) with the rotation
Euler(pitch, yaw, 0) instead of Euler(pitch, 0, 0). Coordinates here are Blender's, the board centred on the origin:
X east (screen right at yaw 0), Y north (away from the camera), Z up. yaw > 0 turns the camera west of south, so
the board's east end goes to the top right of the screen. The same pose is game Euler(pitch, yaw, 0) and, in a
BGMaster Unity scene (content turned 180 deg), Euler(pitch, 180 + yaw, 0).
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASPECTS = (4 / 3, 16 / 9, 21 / 9)        # the game's supported range, as FloorPaintKit.Aspects


# ------------------------------------------------------------------------------------------------ files
def load(path=None, theme=None):
    """A composition: a profile path, or the theme's pinned copy (ArtSource/<theme>/Source/composition.json)."""
    if theme:
        path = ROOT / "ArtSource" / theme / "Source" / "composition.json"
    comp = json.loads(Path(path).read_text())
    comp["_path"] = str(path)
    return comp


def shot(comp, name="battle"):
    for s in comp["shots"]:
        if s["name"] == name:
            return s
    raise KeyError(f"no shot {name!r} in {comp.get('_path')}")


def board(comp):
    w, d = comp["board"]
    return float(w), float(d)


def board_center(comp):
    """Where the board's centre lies in the theme's world (Blender x, y = game x, z, metres). (0, 0) unless the board
    was grown to one side with the theme left in place (CityDream 29 x 12, 2026-12-11: "boardCenter": [4, 0])."""
    cx, cy = comp.get("boardCenter", (0.0, 0.0))
    return float(cx), float(cy)


# ------------------------------------------------------------------------------------------------ maths
def _rot(pitch, yaw):
    """Camera axes (right, up, forward) for Blender Euler((90 - pitch), 0, -yaw)."""
    p, y = math.radians(90.0 - pitch), math.radians(-yaw)
    cp, sp, cy, sy = math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    # Rz(y) @ Rx(p) applied to the camera's local axes (+X right, +Y up, -Z forward)
    right = (cy, sy, 0.0)
    up = (-sy * cp, cy * cp, sp)
    fwd = (-sy * sp, cy * sp, -cp)
    return right, up, fwd


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def frame(s, aspect, width, depth):
    """Camera location and axes framing the width x depth board the way the game does, relative to the board's centre
    (add board_center for the theme's world)."""
    right, up, fwd = _rot(s["pitch"], s.get("yaw", 0.0))
    tan_y = math.tan(math.radians(s.get("framingFov") or s["fov"]) / 2)
    tan_x = tan_y * aspect
    off = (2 * s["screenY"] - 1) * tan_y
    vm, m = s.get("verticalMargin", 0.0), s["margin"]
    top, bottom = (off + tan_y * vm, off - tan_y * vm) if vm > 0 else (tan_y * m, -tan_y * m)
    off_x = (2 * s.get("screenX", 0.5) - 1) * tan_x
    left, rgt = off_x - tan_x * m, off_x + tan_x * m
    d = 0.1
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * width / 2, sy * depth / 2, 0.0)
            px, py, pz = _dot(c, right), _dot(c, up), _dot(c, fwd)       # pz: along the view, as the game's p.z
            d = max(d, 0.02 - pz, (px - rgt * pz) / (rgt - off_x), (left * pz - px) / (off_x - left),
                    (py - top * pz) / (top - off), (bottom * pz - py) / (off - bottom))
    d *= 1.001
    loc = tuple(-(right[i] * off_x * d + up[i] * off * d) - fwd[i] * d for i in range(3))
    return loc, (right, up, fwd), d


def blender_camera(comp, aspect=16 / 9, name="battle"):
    """(location, rotation_euler XYZ in radians, vertical lens angle in radians) for a Blender camera."""
    s = shot(comp, name)
    loc, _, _ = frame(s, aspect, *board(comp))
    cx, cy = board_center(comp)
    loc = (loc[0] + cx, loc[1] + cy, loc[2])
    euler = (math.radians(90.0 - s["pitch"]), 0.0, math.radians(-s.get("yaw", 0.0)))
    return loc, euler, math.radians(s["fov"])


def apply_blender(cam_obj, comp, aspect=16 / 9, name="battle"):
    """Put a Blender camera object on the composition's shot (vertical sensor fit, the shot's lens)."""
    loc, euler, angle = blender_camera(comp, aspect, name)
    cam_obj.location = loc
    cam_obj.rotation_euler = euler
    cam_obj.data.sensor_fit = "VERTICAL"
    cam_obj.data.angle_y = angle
    return cam_obj


def card_yaw(comp, name="battle"):
    """Z rotation (radians) that turns a camera-facing card (made facing -Y, toward a yaw-0 camera) to this shot."""
    return math.radians(-shot(comp, name).get("yaw", 0.0))


def card_tilt(comp, name="battle"):
    """The shot's pitch in radians, for cards tilted back to face the camera."""
    return math.radians(shot(comp, name)["pitch"])


# ------------------------------------------------------------------------------------------------ precision zone
def _cameras(comp, shots, aspects):
    w, d = board(comp)
    cx, cy = board_center(comp)
    out = []
    for name in shots:
        s = shot(comp, name)
        for a in aspects:
            loc, axes, _ = frame(s, a, w, d)
            loc = (loc[0] + cx, loc[1] + cy, loc[2])
            ty = math.tan(math.radians(s["fov"]) / 2)
            out.append((loc, axes, ty, ty * a))       # lens half-angle tangents
    return out


def seen(points, comp, margin_m=None, shots=None, aspects=ASPECTS, screen_margin=0.0):
    """True when any point, or any point moved up to `margin_m` metres sideways on the ground, lands inside one of
    the shots at one of the aspects. The margin (composition tolerance.zoneMargin, 4 m) covers the game turning or
    tilting its camera inside the stated tolerance. `screen_margin` widens the screen instead (a fraction; CityDream
    was built with 0.04 and no ground margin, and keeps that)."""
    if margin_m is None:
        margin_m = comp.get("tolerance", {}).get("zoneMargin", 0.0)
    shots = shots or [s["name"] for s in comp["shots"]]
    key = (tuple(shots), tuple(aspects))
    cache = comp.setdefault("_cams", {})
    if key not in cache:
        cache[key] = _cameras(comp, shots, aspects)
    m, h = margin_m, margin_m * math.sqrt(0.5)
    moves = [(0.0, 0.0)] + ([(m, 0), (-m, 0), (0, m), (0, -m), (h, h), (h, -h), (-h, h), (-h, -h)] if m > 0 else [])
    grow = 1.0 + screen_margin
    for loc, (right, up, fwd), ty, tx in cache[key]:
        ty, tx = ty * grow, tx * grow
        for pt in points:
            for dx, dy in moves:
                v = (pt[0] + dx - loc[0], pt[1] + dy - loc[1], pt[2] - loc[2])
                z = _dot(v, fwd)
                if z <= 0.1:
                    continue
                if abs(_dot(v, right) / z) < tx and abs(_dot(v, up) / z) < ty:
                    return True
    return False


# ------------------------------------------------------------------------------------------------ self-check
def _selfcheck():
    """The iso profile against CityDream's recorded numbers and the game convention (report: 맵 구도 타입별 파이프라인
    재구성, sections 2 and 5)."""
    comp = load(HERE / "iso.json")
    s = shot(comp, "battle")
    w, d = board(comp)
    fails = []

    def near(label, got, want, tol):
        ok = all(abs(g - x) <= tol for g, x in zip(got, want))
        print(f"  {'ok ' if ok else 'BAD'} {label}: {tuple(round(g, 4) for g in got)} want {want}")
        if not ok:
            fails.append(label)

    for a in ASPECTS:
        loc, (right, up, fwd), dist = frame(s, a, w, d)
        # game convention: X right, Y up, Z north = Blender (x, z, y); the recorded vector is the game's, board-centred
        near(f"game position {a:.3f}", (loc[0], loc[2], loc[1]), (-21.870, 42.277, -37.879), 2e-3)
        near(f"distance {a:.3f}", (dist,), (60.822,), 2e-3)
    # depth of the visible floor at 16:9 (the CityDream record: 50.1-74.2 m)
    loc, (right, up, fwd), _ = frame(s, 16 / 9, w, d)
    ty = math.tan(math.radians(s["fov"]) / 2)
    depths = []
    for vy in (-ty, ty):
        ray = tuple(fwd[i] + up[i] * vy for i in range(3))
        t = -loc[2] / ray[2]
        depths.append(t * _dot(ray, fwd))
    near("floor depth 16:9", sorted(depths), (50.1, 74.2), 0.1)
    # the camera looks north-east: east end of the board at the top right
    near("forward (Blender)", fwd, (0.3536, 0.6124, -0.7071), 1e-4)
    # the precision zone: the board centre is seen, a point 60 m away is not, the margin reaches 4 m past the edge
    edge = None                                   # walking west from the board centre, the first ground point no shot sees
    for k in range(1000):
        x = -k * 0.1
        if not seen([(x, 0.0, 0.0)], comp, margin_m=0.0):
            edge = x
            break
    checks = [("board centre seen", seen([(0.0, 0.0, 0.0)], comp)),
              ("far point unseen", not seen([(80.0, 80.0, 0.0)], comp)),
              ("margin widens the zone", edge is not None and not seen([(edge - 3.5, 0.0, 0.0)], comp, margin_m=0.0)
               and seen([(edge - 3.5, 0.0, 0.0)], comp, margin_m=4.0)
               and not seen([(edge - 10.0, 0.0, 0.0)], comp, margin_m=4.0))]
    for label, ok in checks:
        print(f"  {'ok ' if ok else 'BAD'} {label}")
        if not ok:
            fails.append(label)
    # a yaw-0 shot is fest_kit-like: straight down the board, symmetric left and right
    flat = dict(s, yaw=0.0)
    loc0, _, _ = frame(flat, 16 / 9, w, d)
    near("yaw 0 is centred", (loc0[0],), (0.0,), 1e-6)
    print("composition self-check:", "FAILED " + ", ".join(fails) if fails else "all ok")
    return not fails


if __name__ == "__main__":
    import sys
    sys.exit(0 if _selfcheck() else 1)
