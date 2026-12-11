"""CityDream grey structure blockout (scene-refine step 4) with the theme-local iso camera. Grey masses only.

Run in a background Blender (the live one may hold another session's scene):
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        --python ArtSource/CityDream/Source/cd_blockout.py
Builds scene 'CityDream', saves CityDream.blend, renders through CAM_Battle (the iso camera), plus the angle test
(pitch 45, yaw 0/20/30/40) and the sun test (three sun directions). Coordinates are the world plan in
../PRODUCTION.md (X east, Y north, Z up). Theme-local: no shared tool is changed (user, 2026-12-10).
"""
import importlib.util
import math
import sys
from datetime import datetime
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

SRC = Path(__file__).resolve().parent
THEME = SRC.parent
ROOT = THEME.parents[1]
RENDERS = THEME / "Renders"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sys.dont_write_bytecode = True          # fest_kit's __pycache__ is tracked in git; do not rewrite it
fest_kit = _load("fest_kit", ROOT / "ArtSource/StreetFestival/Source/fest_kit.py")

ARENA = (21.0, 12.0)                     # recommended default, user "니가 권장한대로" (2026-12-10)
fest_kit.set_arena(*ARENA)

# ---------------------------------------------------------------- iso camera (theme-local)
# Mirror of the game's board framing (dreamsquad RuntimeMapVisualCameraFraming.CalculateGridFrame, read 2026-12-10)
# with the rotation Euler(pitch, yaw, 0) instead of Euler(pitch, 0, 0). Shot values as the game's battle shots.
ISO_PITCH, ISO_YAW = 45.0, 30.0          # start point (PRODUCTION.md); the angle test renders the alternatives
FRAMING_FOV, LENS_FOV = 24.0, 22.0
MARGIN, V_MARGIN, SCREEN_Y, SCREEN_X = 0.96, 0.64, 0.54, 0.5


def iso_camera(pitch, yaw, aspect, width=ARENA[0], depth=ARENA[1]):
    """Blender location and rotation of a camera south-west of the board (yaw > 0 turns it west), looking down
    `pitch` deg, framing the width x depth board like the game does."""
    rot = Euler((math.radians(90.0 - pitch), 0.0, math.radians(-yaw)), "XYZ")
    m = rot.to_matrix()
    right, up, fwd = m @ Vector((1, 0, 0)), m @ Vector((0, 1, 0)), m @ Vector((0, 0, -1))
    tan_y = math.tan(math.radians(FRAMING_FOV) / 2)
    tan_x = tan_y * aspect
    off = (2 * SCREEN_Y - 1) * tan_y
    top, bottom = off + tan_y * V_MARGIN, off - tan_y * V_MARGIN
    off_x = (2 * SCREEN_X - 1) * tan_x
    left, rgt = off_x - tan_x * MARGIN, off_x + tan_x * MARGIN
    d = 0.1
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = Vector((sx * width / 2, sy * depth / 2, 0.0))
            px, py, pz = c.dot(right), c.dot(up), c.dot(fwd)
            d = max(d, 0.02 - pz, (px - rgt * pz) / (rgt - off_x), (left * pz - px) / (off_x - left),
                    (py - top * pz) / (top - off), (bottom * pz - py) / (off - bottom))
    d *= 1.001
    pivot = -(right * off_x * d + up * off * d)
    return pivot - fwd * d, rot


# ---------------------------------------------------------------- world plan values
Z_ROAD, Z_WALK = 0.0, 0.15
AVENUE_Y = (-7.5, 10.5)                  # roadway; bus lane y 7..10.5
CROSS_X = (12.0, 22.0)                   # north-south street roadway
WALK_N, WALK_S = (10.5, 15.5), (-12.5, -7.5)
LINE_N, LINE_S = 15.5, -12.5             # building lines
PARK = dict(x=(-28.0, 8.0), y=(-30.0, -12.5))
SUBWAY = dict(x=(1.0, 6.0), y=(-10.6, -8.8), depth=3.4)
BUS = dict(x=(-8.5, 3.5), y=(7.4, 10.0), z=(0.35, 3.2))       # held state, front at the west end
SHELTER = dict(x=(-8.0, -4.0), y=(11.0, 12.4), z=2.5)
TO_SUN = {                                                     # scene -> sun
    "A_west_low": Vector((-0.9, -0.3, 0.45)).normalized(),
    "B_behind_camera": Vector((-0.55, -0.65, 0.55)).normalized(),
    "C_south": Vector((0.3, -0.85, 0.7)).normalized(),          # 38 deg up: the park trees' shadows stop short of
                                                                 # the battle area (blockout 2; was 29 deg)
}
SUN_DEFAULT = "C_south"


def grey(name, v):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (v, v, v, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (v, v, v, 1)
    return m


def scene_reset():
    sc = bpy.data.scenes.get("CityDream") or bpy.data.scenes.new("CityDream")
    for ob in list(sc.collection.all_objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children):
        bpy.data.collections.remove(c)
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    default = bpy.data.scenes.get("Scene")
    if default and default != sc and {o.name for o in default.objects} <= {"Cube", "Light", "Camera"}:
        for ob in list(default.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.scenes.remove(default)
    return sc


def coll(sc, name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c


def mesh_obj(c, name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    return ob


def box(c, name, lo, hi, mat):
    lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=[h - l for l, h in zip(lo, hi)], verts=bm.verts)
    ob = mesh_obj(c, name, bm, [mat])
    ob.location = [(l + h) / 2 for l, h in zip(lo, hi)]
    return ob


def cyl(c, name, x, y, z0, z1, r, mat, segs=12, r_top=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r_top is None else r_top,
                          depth=z1 - z0)
    ob = mesh_obj(c, name, bm, [mat])
    ob.location = (x, y, (z0 + z1) / 2)
    return ob


def ball(c, name, x, y, z, r, mat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    ob = mesh_obj(c, name, bm, [mat])
    ob.location = (x, y, z)
    return ob


# ---------------------------------------------------------------- build
def build(sc):
    g = dict(road=grey("BLK_Road", 0.30), walk=grey("BLK_Walk", 0.56), paint=grey("BLK_Paint", 0.86),
             park=grey("BLK_Park", 0.46), bldg=grey("BLK_Building", 0.72), bldg2=grey("BLK_Building2", 0.62),
             shop=grey("BLK_Shopfront", 0.40), iron=grey("BLK_Iron", 0.28), prop=grey("BLK_Prop", 0.50),
             bus=grey("BLK_Bus", 0.88), pit=grey("BLK_Pit", 0.14), tree=grey("BLK_Tree", 0.52),
             far=grey("BLK_Far", 0.80))
    c_ground, c_bldg = coll(sc, "BLK_Ground"), coll(sc, "BLK_Buildings")
    c_street, c_hero, c_help = coll(sc, "BLK_Street"), coll(sc, "BLK_Hero"), coll(sc, "HLP")

    # ground: avenue, cross street, sidewalks, park
    box(c_ground, "BLK_Avenue", (-50, AVENUE_Y[0], -0.3), (50, AVENUE_Y[1], Z_ROAD), g["road"])
    box(c_ground, "BLK_Cross_N", (CROSS_X[0], AVENUE_Y[1], -0.3), (CROSS_X[1], 50, Z_ROAD), g["road"])
    box(c_ground, "BLK_Cross_S", (CROSS_X[0], -50, -0.3), (CROSS_X[1], AVENUE_Y[0], Z_ROAD), g["road"])
    box(c_ground, "BLK_Walk_N_W", (-50, WALK_N[0], -0.3), (CROSS_X[0], WALK_N[1], Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_N_E", (CROSS_X[1], WALK_N[0], -0.3), (50, WALK_N[1], Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_N_Cross_W", (8, WALK_N[1], -0.3), (CROSS_X[0], 50, Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_N_Cross_E", (CROSS_X[1], WALK_N[1], -0.3), (26, 50, Z_WALK), g["walk"])
    sx0, sx1 = SUBWAY["x"]
    sy0, sy1 = SUBWAY["y"]
    box(c_ground, "BLK_Walk_S_W", (-50, WALK_S[0], -0.3), (sx0, WALK_S[1], Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_S_Mid_S", (sx0, WALK_S[0], -0.3), (sx1, sy0, Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_S_Mid_N", (sx0, sy1, -0.3), (sx1, WALK_S[1], Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_S_E0", (sx1, WALK_S[0], -0.3), (CROSS_X[0], WALK_S[1], Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_S_E", (CROSS_X[1], WALK_S[0], -0.3), (50, WALK_S[1], Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_S_Cross_W", (8, -50, -0.3), (CROSS_X[0], WALK_S[0], Z_WALK), g["walk"])
    box(c_ground, "BLK_Walk_S_Cross_E", (CROSS_X[1], -50, -0.3), (26, WALK_S[0], Z_WALK), g["walk"])
    box(c_ground, "BLK_Park", (PARK["x"][0], PARK["y"][0], -0.3), (PARK["x"][1], PARK["y"][1], Z_WALK), g["park"])
    box(c_ground, "BLK_Lot_SW", (-50, -50, -0.3), (PARK["x"][0], WALK_S[0], Z_WALK), g["walk"])
    box(c_ground, "BLK_Lot_S", (PARK["x"][0], -50, -0.3), (8, PARK["y"][0], Z_WALK), g["walk"])

    # road paint: lane dashes, bus-lane line, crosswalks (part of the street, not an arena mark)
    for y in (-4.0, -0.5, 3.0):
        for x in range(-50, 50, 9):
            if CROSS_X[0] - 4 < x < CROSS_X[1] + 1:
                continue
            box(c_ground, f"BLK_Dash_{y}_{x}", (x, y - 0.075, 0.0), (x + 3, y + 0.075, 0.012), g["paint"])
    box(c_ground, "BLK_BusLaneLine_W", (-50, 6.9, 0.0), (8, 7.05, 0.012), g["paint"])
    box(c_ground, "BLK_BusLaneLine_E", (26, 6.9, 0.0), (50, 7.05, 0.012), g["paint"])
    for x0 in (8.3, 22.7):                              # across the avenue, west and east of the intersection
        y = AVENUE_Y[0] + 0.4
        while y < AVENUE_Y[1] - 0.6:
            box(c_ground, f"BLK_Zebra_{x0}_{y:.1f}", (x0, y, 0.0), (x0 + 3.0, y + 0.6, 0.014), g["paint"])
            y += 1.2
    for y0 in (11.5, -11.5):                            # across the cross street
        x = CROSS_X[0] + 0.3
        while x < CROSS_X[1] - 0.5:
            box(c_ground, f"BLK_ZebraX_{y0}_{x:.1f}", (x, y0, 0.0), (x + 0.6, y0 + 3.0, 0.014), g["paint"])
            x += 1.2
    for i, (x, y) in enumerate(((-5.0, 1.6), (4.5, -3.2), (-15.0, -2.0), (16.0, 6.0))):
        cyl(c_ground, f"BLK_Manhole_{i}", x, y, 0.0, 0.016, 0.42, g["iron"], segs=16)

    # subway entrance: a hole in the south sidewalk, stairs down westward, railings on three sides, two lamp posts
    steps = 14
    run = (sx1 - sx0 - 0.6) / steps
    for i in range(steps):
        x_hi = sx1 - i * run
        z_top = Z_WALK - (i + 1) * SUBWAY["depth"] / steps
        box(c_street, f"BLK_SubwayStep_{i:02d}", (x_hi - run, sy0, -SUBWAY["depth"] - 0.3), (x_hi, sy1, z_top),
            g["walk"])
    box(c_street, "BLK_SubwayLanding", (sx0, sy0, -SUBWAY["depth"] - 0.3), (sx0 + 0.6, sy1, -SUBWAY["depth"]), g["walk"])
    for name, lo, hi in (("S", (sx0, sy0 - 0.2, -SUBWAY["depth"] - 0.3), (sx1, sy0, Z_WALK)),
                         ("N", (sx0, sy1, -SUBWAY["depth"] - 0.3), (sx1, sy1 + 0.2, Z_WALK)),
                         ("W", (sx0 - 0.2, sy0, -SUBWAY["depth"] - 0.3), (sx0, sy1, Z_WALK))):
        box(c_street, f"BLK_SubwayWall_{name}", lo, hi, g["pit"])
    box(c_street, "BLK_SubwayDoorway", (sx0 - 0.02, sy0 + 0.1, -SUBWAY["depth"]), (sx0, sy1 - 0.1, -SUBWAY["depth"] + 2.3),
        g["pit"])
    for name, lo, hi in (("S", (sx0 - 0.05, sy0 - 0.05, Z_WALK), (sx1, sy0 + 0.05, Z_WALK + 1.0)),
                         ("N", (sx0 - 0.05, sy1 - 0.05, Z_WALK), (sx1, sy1 + 0.05, Z_WALK + 1.0)),
                         ("W", (sx0 - 0.05, sy0, Z_WALK), (sx0 + 0.05, sy1, Z_WALK + 1.0))):
        box(c_street, f"BLK_SubwayRail_{name}", lo, hi, g["iron"])
    for i, y in enumerate((sy0, sy1)):
        cyl(c_street, f"BLK_SubwayLampPost_{i}", sx1 - 0.15, y, Z_WALK, Z_WALK + 2.2, 0.06, g["iron"], segs=8)
        ball(c_street, f"BLK_SubwayGlobe_{i}", sx1 - 0.15, y, Z_WALK + 2.4, 0.25, g["paint"])

    # north buildings: two blocks, front row on the building line, ground-floor shops, fire escapes, water tanks
    def block_row(tag, x0, x1, widths, heights, depth_front=18.0, corner_low=None):
        x, i = x0, 0
        while x < x1 - 0.5:
            w = min(widths[i % len(widths)], x1 - x)
            h = heights[i % len(heights)]
            if corner_low and x + w >= x1 - 0.5:
                h = corner_low
            mat = g["bldg"] if i % 2 == 0 else g["bldg2"]
            box(c_bldg, f"BLK_{tag}_{i:02d}", (x, LINE_N, Z_WALK), (x + w, LINE_N + depth_front, Z_WALK + h), mat)
            box(c_bldg, f"BLK_{tag}_{i:02d}_Shop", (x + 0.3, LINE_N - 0.05, Z_WALK), (x + w - 0.3, LINE_N + 0.1, Z_WALK + 3.6),
                g["shop"])
            box(c_bldg, f"BLK_{tag}_{i:02d}_Awning", (x + 0.4, LINE_N - 1.3, Z_WALK + 3.0), (x + w - 0.4, LINE_N, Z_WALK + 3.25),
                g["prop"])
            if h > 10 and w >= 6:                       # fire escape: landings every floor from the 2nd, one stack
                fx0, fx1 = x + w / 2 - 2.0, x + w / 2 + 2.0
                fz = Z_WALK + 4.6
                while fz < Z_WALK + h - 2.0:
                    box(c_bldg, f"BLK_{tag}_{i:02d}_FE_{fz:.0f}", (fx0, LINE_N - 1.1, fz), (fx1, LINE_N, fz + 0.12), g["iron"])
                    box(c_bldg, f"BLK_{tag}_{i:02d}_FERail_{fz:.0f}", (fx0, LINE_N - 1.12, fz), (fx1, LINE_N - 1.05, fz + 0.95),
                        g["iron"])
                    fz += 3.2
            if i % 3 == 1 and h > 12:                   # water tank on steel legs on the roof
                tx, ty = x + w / 2, LINE_N + depth_front * 0.6
                box(c_bldg, f"BLK_{tag}_{i:02d}_TankStand", (tx - 1.4, ty - 1.4, Z_WALK + h), (tx + 1.4, ty + 1.4, Z_WALK + h + 2.4),
                    g["iron"])
                cyl(c_bldg, f"BLK_{tag}_{i:02d}_Tank", tx, ty, Z_WALK + h + 2.4, Z_WALK + h + 6.0, 1.8, g["prop"], segs=14)
                cyl(c_bldg, f"BLK_{tag}_{i:02d}_TankRoof", tx, ty, Z_WALK + h + 6.0, Z_WALK + h + 7.0, 1.9, g["prop"], segs=14,
                    r_top=0.1)
            # back row: taller, plain masses
            box(c_bldg, f"BLK_{tag}_{i:02d}_Back", (x, LINE_N + depth_front, Z_WALK),
                (x + w, 50, Z_WALK + h + 8 + 6 * (i % 3)), g["far"])
            x += w
            i += 1

    block_row("NW", -50.0, 8.0, (7.0, 6.0, 8.0, 6.5, 7.5, 6.0, 9.0), (18.0, 15.0, 24.0, 16.0, 21.0, 14.0, 19.0),
              corner_low=11.0)
    block_row("NE", 26.0, 50.0, (8.0, 7.0, 9.0), (20.0, 15.0, 23.0))
    # south blocks: west of the park on the avenue, and beyond the park
    for i, (x0, x1, h) in enumerate(((-50, -42, 17), (-42, -35, 22), (-35, -28, 14))):
        box(c_bldg, f"BLK_SW_{i}", (x0, -30, Z_WALK), (x1, LINE_S, Z_WALK + h), g["bldg"] if i % 2 else g["bldg2"])
    for i, (x0, x1, h) in enumerate(((-28, -18, 20), (-18, -9, 16), (-9, 0, 24), (0, 8, 18))):
        box(c_bldg, f"BLK_S_{i}", (x0, -50, Z_WALK), (x1, PARK["y"][0] - 4, Z_WALK + h), g["bldg"] if i % 2 else g["bldg2"])
    for i, (x0, x1, h) in enumerate(((26, 34, 16), (34, 42, 21), (42, 50, 18))):
        box(c_bldg, f"BLK_SE_{i}", (x0, -50, Z_WALK), (x1, LINE_S, Z_WALK + h), g["bldg"] if i % 2 else g["bldg2"])

    # park: low iron fence with a gate on the sidewalk side, trees set back (y <= -16), benches, lamps
    px0, px1 = PARK["x"]
    py0, py1 = PARK["y"]
    for name, lo, hi in (("N_W", (px0, py1 - 0.3, Z_WALK), (-12.0, py1 - 0.2, Z_WALK + 0.9)),
                         ("N_E", (-9.0, py1 - 0.3, Z_WALK), (px1, py1 - 0.2, Z_WALK + 0.9)),
                         ("E", (px1 - 0.3, py0, Z_WALK), (px1 - 0.2, py1 - 0.2, Z_WALK + 0.9)),
                         ("W", (px0 + 0.2, py0, Z_WALK), (px0 + 0.3, py1 - 0.2, Z_WALK + 0.9))):
        box(c_street, f"BLK_ParkFence_{name}", lo, hi, g["iron"])
    # 2026-12-10 blockout 2: the two trees at (0, -18) and (5.5, -16.5) hid the subway entrance and threw their
    # shadows on the battle area; they moved back to y -24 and below
    for i, (x, y) in enumerate(((-24, -17), (-16, -18), (-8, -17.5), (-20, -24), (-10, -25), (0, -26), (5.0, -24.0))):
        cyl(c_street, f"BLK_TreeTrunk_{i}", x, y, Z_WALK, Z_WALK + 3.2, 0.22, g["iron"], segs=8)
        ball(c_street, f"BLK_TreeCrown_{i}", x, y, Z_WALK + 5.6, 2.8, g["tree"])
    for i, (x, y) in enumerate(((-20, -14.2), (-4, -14.2), (-12, -21))):
        box(c_street, f"BLK_ParkBench_{i}", (x - 1.0, y - 0.3, Z_WALK), (x + 1.0, y + 0.3, Z_WALK + 0.85), g["prop"])
    for i, (x, y) in enumerate(((-14, -14.0), (2, -14.0))):
        cyl(c_street, f"BLK_ParkLamp_{i}", x, y, Z_WALK, Z_WALK + 4.0, 0.08, g["iron"], segs=8)

    # street furniture
    for i, x in enumerate((-40.0, -22.0, -13.0, 5.5, 30.0, 44.0)):       # north sidewalk lamps, arm over the road
        cyl(c_street, f"BLK_Lamp_N_{i}", x, 11.0, Z_WALK, Z_WALK + 8.0, 0.12, g["iron"], segs=8)
        box(c_street, f"BLK_LampArm_N_{i}", (x - 0.1, 8.6, Z_WALK + 7.8), (x + 0.1, 11.0, Z_WALK + 8.0), g["iron"])
    for i, (x, y, arm) in enumerate(((11.4, -8.0, (11.3, -8.0, 11.5, -2.0)), (11.4, 11.0, (11.3, 5.0, 11.5, 11.0)),
                                     (22.6, 11.0, (22.5, 5.0, 22.7, 11.0)), (22.6, -8.0, (22.5, -8.0, 22.7, -2.0)))):
        cyl(c_street, f"BLK_Signal_{i}", x, y, Z_WALK, Z_WALK + 5.6, 0.14, g["iron"], segs=8)
        box(c_street, f"BLK_SignalArm_{i}", (arm[0], arm[1], Z_WALK + 5.3), (arm[2], arm[3], Z_WALK + 5.5), g["iron"])
        box(c_street, f"BLK_SignalHead_{i}", (x - 0.25, y - 0.25, Z_WALK + 3.0), (x + 0.25, y + 0.25, Z_WALK + 4.0), g["prop"])
    cyl(c_street, "BLK_SteamStack", 16.5, 2.0, Z_ROAD, Z_ROAD + 2.4, 0.38, g["prop"], segs=12)
    box(c_street, "BLK_BusStopPole", (-9.7, 11.0, Z_WALK), (-9.6, 11.1, Z_WALK + 3.0), g["iron"])
    sh = SHELTER
    box(c_street, "BLK_ShelterRoof", (sh["x"][0], sh["y"][0], Z_WALK + sh["z"]), (sh["x"][1], sh["y"][1], Z_WALK + sh["z"] + 0.15),
        g["prop"])
    box(c_street, "BLK_ShelterBack", (sh["x"][0], sh["y"][1] - 0.08, Z_WALK), (sh["x"][1], sh["y"][1], Z_WALK + sh["z"]), g["prop"])
    for i, x in enumerate(sh["x"]):
        box(c_street, f"BLK_ShelterSide_{i}", (x - 0.04, sh["y"][0] + 0.4, Z_WALK), (x + 0.04, sh["y"][1], Z_WALK + sh["z"]),
            g["prop"])
    box(c_street, "BLK_ShelterBench", (sh["x"][0] + 0.5, sh["y"][1] - 0.55, Z_WALK), (sh["x"][1] - 0.5, sh["y"][1] - 0.1, Z_WALK + 0.45),
        g["iron"])
    for i, (x, y, w, d, h) in enumerate(((-20.0, 11.0, 0.35, 0.35, 0.8), (-2.0, 11.2, 0.5, 0.45, 1.1), (-1.3, 11.2, 0.5, 0.45, 1.1),
                                         (7.0, 11.2, 0.6, 0.6, 0.9), (-14.0, -8.2, 0.35, 0.35, 0.8), (-3.0, -8.3, 0.5, 0.45, 1.1),
                                         (9.0, -8.3, 0.6, 0.6, 0.9), (-24.0, -8.3, 0.6, 0.45, 1.3))):
        box(c_street, f"BLK_StreetBox_{i}", (x - w / 2, y - d / 2, Z_WALK), (x + w / 2, y + d / 2, Z_WALK + h), g["prop"])
    box(c_street, "BLK_Taxi", (-32.0, 7.8, 0.3), (-27.3, 9.6, 1.5), g["bus"])

    # hero: the empty bus at its held state (front at the west end), doors as separate blocks
    b = BUS
    box(c_hero, "BLK_Bus", (b["x"][0], b["y"][0], b["z"][0]), (b["x"][1], b["y"][1], b["z"][1]), g["bus"])
    box(c_hero, "BLK_BusWindows", (b["x"][0] + 0.3, b["y"][0] - 0.02, 1.5), (b["x"][1] - 0.3, b["y"][1] + 0.02, 2.6), g["shop"])
    for i, x in enumerate((b["x"][0] + 0.9, b["x"][0] + 6.4)):
        box(c_hero, f"BLK_BusDoor_{i}", (x, b["y"][1] - 0.02, b["z"][0]), (x + 1.2, b["y"][1] + 0.03, 2.9), g["pit"])
    for i, x in enumerate((b["x"][0] + 2.2, b["x"][1] - 2.6)):
        for y in b["y"]:
            cyl(c_hero, f"BLK_BusWheel_{i}_{y}", x, y, 0.0, 0.35, 0.5, g["iron"], segs=12).rotation_euler = (
                math.radians(90), 0, 0)
    for ob in c_hero.objects:
        if ob.name.startswith("BLK_BusWheel"):
            ob.location.z = 0.5

    # helpers: battle area (logical, hidden in renders), iso battle camera, sun
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(ARENA[0], ARENA[1], 1), verts=bm.verts)
    area = mesh_obj(c_help, "HLP_BattleArea", bm, [])
    area.location.z = Z_ROAD + 0.03
    area.display_type = "WIRE"
    area.hide_render = True

    cam = bpy.data.cameras.new("CAM_Battle")
    cam.sensor_fit = "VERTICAL"
    cam.angle_y = math.radians(LENS_FOV)
    cam.clip_start, cam.clip_end = 0.1, 600
    ob = bpy.data.objects.new("CAM_Battle", cam)
    c_help.objects.link(ob)
    sc.camera = ob
    set_camera(sc, ISO_PITCH, ISO_YAW)

    sun = bpy.data.lights.new("LGT_Sun", "SUN")
    sun.energy = 3.2
    sun.angle = math.radians(2)
    sob = bpy.data.objects.new("LGT_Sun", sun)
    c_help.objects.link(sob)
    set_sun(SUN_DEFAULT)


def set_camera(sc, pitch, yaw):
    aspect = sc.render.resolution_x / sc.render.resolution_y
    loc, rot = iso_camera(pitch, yaw, aspect)
    sc.camera.location = loc
    sc.camera.rotation_euler = rot


def set_sun(key):
    bpy.data.objects["LGT_Sun"].rotation_euler = TO_SUN[key].to_track_quat("Z", "Y").to_euler()


def area_frame(sc):
    c = coll(sc, "TMP_AreaFrame")
    mat = bpy.data.materials.get("TMP_Frame") or bpy.data.materials.new("TMP_Frame")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.9, 0.15, 0.1, 1)
    bsdf.inputs["Emission Color"].default_value = (0.9, 0.15, 0.1, 1)
    bsdf.inputs["Emission Strength"].default_value = 1.5
    w, d, t = ARENA[0] / 2, ARENA[1] / 2, 0.06
    z0, z1 = Z_ROAD + 0.02, Z_ROAD + 0.08
    for name, lo, hi in (("S", (-w, -d - t, z0), (w, -d + t, z1)), ("N", (-w, d - t, z0), (w, d + t, z1)),
                         ("W", (-w - t, -d, z0), (-w + t, d, z1)), ("E", (w - t, -d, z0), (w + t, d, z1))):
        box(c, f"TMP_Frame_{name}", lo, hi, mat)
    return c


def drop(c):
    for ob in list(c.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(c)


def shoot(sc, path, size):
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return str(path)


def render(sc, stamp):
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    world = sc.world or bpy.data.worlds.new("CityDream_World")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.60, 0.68, 1)
    bg.inputs["Strength"].default_value = 0.6
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.4
    paths = []
    full, small = (1920, 1080), (1280, 720)

    sc.render.resolution_x, sc.render.resolution_y = full
    set_camera(sc, ISO_PITCH, ISO_YAW)
    set_sun(SUN_DEFAULT)
    paths.append(shoot(sc, RENDERS / f"structure_{stamp}.png", full))
    frame = area_frame(sc)
    paths.append(shoot(sc, RENDERS / f"structure_{stamp}_area.png", full))
    # angle test: same sun, the board frame on, pitch 45, yaw 0/20/30/40
    for yaw in (0, 20, 30, 40):
        sc.render.resolution_x, sc.render.resolution_y = small
        set_camera(sc, ISO_PITCH, yaw)
        paths.append(shoot(sc, RENDERS / f"angle_{stamp}_p45_y{yaw:02d}.png", small))
    drop(frame)
    # sun test at the start angle
    sc.render.resolution_x, sc.render.resolution_y = small
    set_camera(sc, ISO_PITCH, ISO_YAW)
    for key in TO_SUN:
        set_sun(key)
        paths.append(shoot(sc, RENDERS / f"sun_{stamp}_{key}.png", small))
    set_sun(SUN_DEFAULT)
    sc.render.resolution_x, sc.render.resolution_y = full
    set_camera(sc, ISO_PITCH, ISO_YAW)
    return paths


def main():
    sc = scene_reset()
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    build(sc)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    RENDERS.mkdir(parents=True, exist_ok=True)
    paths = render(sc, stamp)
    bpy.ops.wm.save_as_mainfile(filepath=str(THEME / "CityDream.blend"))
    tris = 0
    for ob in sc.collection.all_objects:
        if ob.type == "MESH":
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    print("CAM", tuple(round(v, 2) for v in sc.camera.location), tuple(round(math.degrees(a), 1) for a in sc.camera.rotation_euler),
          "TRIS", tris)
    for p in paths:
        print("RENDER", p)


if __name__ == "__main__":
    main()
