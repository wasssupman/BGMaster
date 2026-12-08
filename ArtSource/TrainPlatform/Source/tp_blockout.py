"""TrainPlatform grey structure blockout (scene-refine step 4). Grey masses only: no detail, no textures.

Run in the live Blender via MCP:
    p = "/Users/sy/dev/BGMaster/ArtSource/TrainPlatform/Source/tp_blockout.py"
    exec(open(p).read(), {"__name__": "__main__", "__file__": p})
Builds its own scene 'TrainPlatform', saves TrainPlatform.blend, renders through CAM_Battle.
Coordinates and levels are the world plan in ../PRODUCTION.md (X right, Y up the screen, Z up).
"""
import importlib.util
import math
import sys
from datetime import datetime
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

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

ARENA = (21.0, 12.0)                     # user, 2026-12-07 ("추천대로")
fest_kit.set_arena(*ARENA)

# levels (world plan)
Z_TOWN = -1.4                            # town and trackbed ground
Z_BALLAST = -1.3
Z_RAIL = -1.1
Z_PLATFORM = 0.0
TRACK_Y = 8.7                            # track centres at +-8.7
GAUGE = 1.435
PLATFORM = dict(x=(-45.0, 45.0), y=(-7.0, 7.0))
CARS_X = (-30.0, -10.0, 10.0, 30.0)      # held position of the 4-car train on the far track
CAR = dict(len=19.5, w=3.1, roof=2.7)
DOORS_LOCAL_X = (-7.2, -2.4, 2.4, 7.2)
# Redo 2026-12-07 (user: the stair direction and the leaning column look wrong): tall things at the frame edge lean
# outward in this 48 deg camera, so the footbridge and the lift stand out of frame and only the stair's foot shows:
# it starts at x -11.5 next to the battle area and climbs away to the left (west) to the bridge.
STAIR = dict(x0=-11.5, x_land0=-16.5, x_land1=-18.0, x1=-23.0, y=(-1.5, 1.5), z_land=3.0, z_top=6.0, steps=10)
BRIDGE = dict(x=(-26.0, -23.0), y=(-16.0, 16.0), z_deck=6.0)
LIFT = dict(x=(-22.0, -20.0), y=(3.0, 5.0))
# Redo 2026-12-07 (user: the right-hand structure looks wrong): from this camera a roof at the frame edge hides what
# stands under it, so the concept invented a slanted lean-to. The canopy now starts at x 17, just out of frame; the
# right edge is open platform with its furniture in the open (PROP_SLOTS).
# Unity draft 2 (2026-12-07): with the sun from the right the canopy's shadow reached the frame with stair-stepped
# shadow-map edges; at x 22 it falls 5.6 m left to x 16.4, outside the frame
CANOPY = dict(x=(22.0, 42.0), y=(-6.5, 6.5), z=(3.6, 3.9), cols_x=(23.0, 31.0, 39.0))
# grey placeholders that fix where the small furniture stands, all outside the battle area (|x| > 10.5)
PROP_SLOTS = {
    "VendingA": ((11.6, 3.0, 0.0), (12.5, 3.75, 1.8)),
    "VendingB": ((12.6, 3.0, 0.0), (13.5, 3.75, 1.8)),
    "Bench": ((11.8, -2.6, 0.0), (13.6, -2.05, 0.85)),
    "BoardPost": ((12.65, -0.06, 0.0), (12.77, 0.06, 2.6)),
    "Board": ((12.55, -0.8, 2.0), (12.85, 0.8, 2.5)),
    "NameBoard": ((-14.0, -4.6, 0.0), (-12.2, -4.45, 1.6)),
    "Bin": ((-11.9, -5.5, 0.0), (-11.5, -5.1, 0.9)),
}
MASTS = [(-20.0, 10.8), (22.0, 10.8), (-24.0, -10.8), (24.0, -10.8)]
FENCE_Y = 12.0
STATION = dict(x=(-34.0, -20.0), y=(14.0, 26.0), top=8.0)   # the footbridge's north end runs into its upper floor
EXIT_PLAZA_X = (-30.0, -19.0)             # south side: no houses here, the bridge's street stair comes down into it
TO_SUN = Vector((0.49, 0.655, 0.574)).normalized()    # late afternoon backlight from behind on the right, 35 deg up:
                                                     # the bridge shadow falls off-frame left, the train's a strip


def grey(name, v):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (v, v, v, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (v, v, v, 1)
    return m


def scene_reset():
    sc = bpy.data.scenes.get("TrainPlatform") or bpy.data.scenes.new("TrainPlatform")
    for ob in list(sc.collection.all_objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children):
        bpy.data.collections.remove(c)
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    # a fresh file's default scene (cube, light, camera) has nothing of ours: drop it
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
    """Axis-aligned box between two opposite corners (any order)."""
    lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
    size = [h - l for l, h in zip(lo, hi)]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = mesh_obj(c, name, bm, [mat])
    ob.location = [(l + h) / 2 for l, h in zip(lo, hi)]
    return ob


def wedge(c, name, x0, x1, y, z0, z1, zb, mat):
    """Ramp along X: top surface from (x0, z0) to (x1, z1), bottom at zb, across y."""
    bm = bmesh.new()
    pts = [(x0, zb), (x1, zb), (x1, z1), (x0, z0)]
    vs = [bm.verts.new((x, yy, z)) for yy in y for x, z in pts]
    a, b = vs[:4], vs[4:]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(c, name, bm, [mat])


def build(sc):
    g_town = grey("BLK_Town", 0.46)
    g_ballast = grey("BLK_Ballast", 0.36)
    g_rail = grey("BLK_Rail", 0.22)
    g_plat = grey("BLK_Platform", 0.64)
    g_strip = grey("BLK_TactileStrip", 0.82)
    g_struct = grey("BLK_Structure", 0.58)
    g_train = grey("BLK_Train", 0.74)
    g_door = grey("BLK_DoorOpen", 0.16)
    g_house = grey("BLK_House", 0.52)
    g_wire = grey("BLK_Wire", 0.18)

    c_world = coll(sc, "BLK_World")
    c_track = coll(sc, "BLK_Track")
    c_plat = coll(sc, "BLK_Platform")
    c_struct = coll(sc, "BLK_Structure")
    c_train = coll(sc, "BLK_Train")
    c_help = coll(sc, "HLP")

    # world ground, fences, houses, station building
    box(c_world, "BLK_Ground", (-50, -50, Z_TOWN - 0.2), (50, 50, Z_TOWN), g_town)
    for s in (-1, 1):
        box(c_world, f"BLK_Fence_{'N' if s > 0 else 'S'}", (-50, s * FENCE_Y - 0.03, Z_TOWN),
            (50, s * FENCE_Y + 0.03, Z_TOWN + 1.8), g_struct)
    rows = [(16, 24), (30, 38)]
    for s in (-1, 1):
        for r, (ya, yb) in enumerate(rows):
            x = -48.0
            i = 0
            while x < 48:
                w = 7.0 + (i * 3 % 4)
                if s > 0 and r == 0 and STATION["x"][0] - 1 < x + w and x < STATION["x"][1] + 1:
                    x = STATION["x"][1] + 2
                    continue
                if s < 0 and r == 0 and EXIT_PLAZA_X[0] < x + w and x < EXIT_PLAZA_X[1]:
                    x = EXIT_PLAZA_X[1] + 1
                    continue
                h = 5.5 + (i * 7 % 3)
                y0, y1 = (ya, yb) if s > 0 else (-yb, -ya)
                box(c_world, f"BLK_House_{'N' if s > 0 else 'S'}{r}_{i}", (x, y0, Z_TOWN), (x + w, y1, Z_TOWN + h),
                    g_house)
                x += w + 2.5
                i += 1
    box(c_world, "BLK_StationBuilding", (STATION["x"][0], STATION["y"][0], Z_TOWN),
        (STATION["x"][1], STATION["y"][1], STATION["top"]), g_house)

    # tracks: ballast bed, two rails each, sleepers every 0.6 m
    for s in (-1, 1):
        cy = s * TRACK_Y
        tag = "N" if s > 0 else "S"
        box(c_track, f"BLK_Ballast_{tag}", (-50, cy - 1.7, Z_TOWN), (50, cy + 1.7, Z_BALLAST), g_ballast)
        for r in (-1, 1):
            ry = cy + r * GAUGE / 2
            box(c_track, f"BLK_Rail_{tag}{'L' if r < 0 else 'R'}", (-50, ry - 0.035, Z_RAIL - 0.15),
                (50, ry + 0.035, Z_RAIL), g_rail)
        bm = bmesh.new()
        x = -49.7
        while x < 50:
            v = [bm.verts.new((x + dx, cy + dy, z)) for z in (Z_BALLAST, Z_RAIL - 0.15)
                 for dx, dy in ((-0.12, -1.25), (0.12, -1.25), (0.12, 1.25), (-0.12, 1.25))]
            bm.faces.new(v[4:])
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((v[i], v[j], v[4 + j], v[4 + i]))
            x += 0.6
        mesh_obj(c_track, f"BLK_Sleepers_{tag}", bm, [g_rail])

    # island platform, coping and tactile strips, end ramps
    px, py = PLATFORM["x"], PLATFORM["y"]
    box(c_plat, "BLK_Platform", (px[0], py[0], Z_TOWN), (px[1], py[1], Z_PLATFORM), g_plat)
    for s in (-1, 1):
        tag = "N" if s > 0 else "S"
        box(c_plat, f"BLK_TactileStrip_{tag}", (px[0] + 1, s * 6.0 - 0.15, Z_PLATFORM),
            (px[1] - 1, s * 6.0 + 0.15, Z_PLATFORM + 0.01), g_strip)
        wedge(c_plat, f"BLK_EndRamp_{'E' if s > 0 else 'W'}", s * px[1], s * (px[1] + 4.0), (-2.0, 2.0),
              Z_PLATFORM, Z_TOWN + 0.05, Z_TOWN, g_plat)

    # stair along the platform centre line, with a landing, rising to the footbridge
    st = STAIR
    for flight, (xa, xb, za, zb) in enumerate(((st["x0"], st["x_land0"], 0.0, st["z_land"]),
                                               (st["x_land1"], st["x1"], st["z_land"], st["z_top"]))):
        n = st["steps"]
        run = (xb - xa) / n
        for k in range(n):
            box(c_struct, f"BLK_Stair{flight}_{k:02d}", (xa + k * run, st["y"][0], Z_PLATFORM),
                (xa + (k + 1) * run, st["y"][1], za + (k + 1) * (zb - za) / n), g_struct)
    box(c_struct, "BLK_StairLanding", (st["x_land0"], st["y"][0], Z_PLATFORM), (st["x_land1"], st["y"][1], st["z_land"]),
        g_struct)
    for s in (-1, 1):
        y0 = st["y"][1] if s > 0 else st["y"][0] - 0.12
        wedge(c_struct, f"BLK_StairWall_{'N' if s > 0 else 'S'}", st["x0"], st["x1"], (y0, y0 + 0.12),
              1.0, st["z_top"] + 1.0, Z_PLATFORM, g_struct)

    # footbridge over the platform and both tracks: deck, walls, roof, piers
    bx, by, bz = BRIDGE["x"], BRIDGE["y"], BRIDGE["z_deck"]
    box(c_struct, "BLK_BridgeDeck", (bx[0], by[0], bz), (bx[1], by[1], bz + 0.4), g_struct)
    box(c_struct, "BLK_BridgeRoof", (bx[0] - 0.2, by[0], bz + 3.0), (bx[1] + 0.2, by[1], bz + 3.2), g_struct)
    box(c_struct, "BLK_BridgeWall_W", (bx[0], by[0], bz + 0.4), (bx[0] + 0.1, by[1], bz + 3.0), g_struct)
    for ya, yb in ((by[0], st["y"][0]), (st["y"][1], by[1])):           # east wall, open where the stair arrives
        box(c_struct, f"BLK_BridgeWall_E{int(ya)}", (bx[1] - 0.1, ya, bz + 0.4), (bx[1], yb, bz + 3.0), g_struct)
    for i, (y, zb) in enumerate(((-13.0, Z_TOWN), (-5.0, Z_PLATFORM), (5.0, Z_PLATFORM), (13.0, Z_TOWN))):
        box(c_struct, f"BLK_BridgePier_{i}", (bx[0] + 0.9, y - 0.4, zb), (bx[1] - 0.9, y + 0.4, bz), g_struct)
    n = 14                                   # street stair at the south end, down to the exit plaza
    for k in range(n):
        y_hi = by[0] - k * 12.0 / n
        box(c_struct, f"BLK_StreetStair_{k:02d}", (bx[0], y_hi - 12.0 / n, Z_TOWN),
            (bx[1], y_hi, bz - (k + 1) * (bz - Z_TOWN) / n + (bz - Z_TOWN) / n), g_struct)
    box(c_struct, "BLK_LiftTower", (LIFT["x"][0], LIFT["y"][0], Z_PLATFORM), (LIFT["x"][1], LIFT["y"][1], bz + 3.2),
        g_struct)

    # canopy over the east end of the platform, columns on the centre line
    cx, cy_, cz = CANOPY["x"], CANOPY["y"], CANOPY["z"]
    box(c_struct, "BLK_CanopyRoof", (cx[0], cy_[0], cz[0]), (cx[1], cy_[1], cz[1]), g_struct)
    for i, x in enumerate(CANOPY["cols_x"]):
        box(c_struct, f"BLK_CanopyCol_{i}", (x - 0.2, -0.2, Z_PLATFORM), (x + 0.2, 0.2, cz[0]), g_struct)

    for nm, (lo, hi) in PROP_SLOTS.items():
        box(c_struct, f"BLK_Slot_{nm}", lo, hi, g_house)

    # overhead line: masts outside the tracks, brackets over the track, contact and messenger wires
    for i, (x, y) in enumerate(MASTS):
        s = 1 if y > 0 else -1
        box(c_struct, f"BLK_Mast_{i}", (x - 0.15, y - 0.15, Z_TOWN), (x + 0.15, y + 0.15, 6.5), g_struct)
        ya, yb = sorted((y, s * (TRACK_Y - 0.4)))
        box(c_struct, f"BLK_MastArm_{i}", (x - 0.05, ya, 4.95), (x + 0.05, yb, 5.05), g_wire)
    for s in (-1, 1):
        for z, nm in ((Z_RAIL + 5.0, "Contact"), (Z_RAIL + 6.1, "Messenger")):
            box(c_struct, f"BLK_Wire{nm}_{'N' if s > 0 else 'S'}", (-50, s * TRACK_Y - 0.015, z - 0.015),
                (50, s * TRACK_Y + 0.015, z + 0.015), g_wire)

    # the train, held state: 4 cars on the far track, floor at platform level, platform-side doors open
    yt0, yt1 = TRACK_Y - CAR["w"] / 2, TRACK_Y + CAR["w"] / 2
    for i, x in enumerate(CARS_X):
        L = CAR["len"] / 2
        box(c_train, f"BLK_Car{i}_Body", (x - L, yt0, Z_PLATFORM), (x + L, yt1, CAR["roof"]), g_train)
        box(c_train, f"BLK_Car{i}_Under", (x - L + 1, yt0 + 0.25, Z_RAIL + 0.15), (x + L - 1, yt1 - 0.25, Z_PLATFORM),
            g_rail)
        for k, dx in enumerate(DOORS_LOCAL_X):
            box(c_train, f"BLK_Car{i}_Door{k}", (x + dx - 0.65, yt0 - 0.03, Z_PLATFORM + 0.05),
                (x + dx + 0.65, yt0, 1.95), g_door)
        if i in (1, 2):
            box(c_train, f"BLK_Car{i}_Pantograph", (x - 1.0, TRACK_Y - 0.6, CAR["roof"]),
                (x + 1.0, TRACK_Y + 0.6, Z_RAIL + 5.0 - 0.02), g_wire)

    # helpers: battle area (logical, hidden in renders), battle camera, sun
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(ARENA[0], ARENA[1], 1), verts=bm.verts)
    area = mesh_obj(c_help, "HLP_BattleArea", bm, [])
    area.location.z = Z_PLATFORM + 0.03
    area.display_type = "WIRE"
    area.hide_render = True

    cam = bpy.data.cameras.new("CAM_Battle")
    cam.sensor_fit = "VERTICAL"
    cam.angle_y = math.radians(27.0)
    cam.clip_start, cam.clip_end = 0.1, 600
    ob = bpy.data.objects.new("CAM_Battle", cam)
    ob.location = fest_kit.battle_camera_location()
    ob.rotation_euler = (math.radians(42.0), 0, 0)
    c_help.objects.link(ob)
    sc.camera = ob

    sun = bpy.data.lights.new("LGT_Sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(2)
    sob = bpy.data.objects.new("LGT_Sun", sun)
    sob.rotation_euler = TO_SUN.to_track_quat("Z", "Y").to_euler()
    c_help.objects.link(sob)


def area_frame(sc):
    """Overlay for the user's copy only: a thin frame on the battle-area edge."""
    c = coll(sc, "TMP_AreaFrame")
    mat = bpy.data.materials.get("TMP_Frame") or bpy.data.materials.new("TMP_Frame")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.9, 0.15, 0.1, 1)
    bsdf.inputs["Emission Color"].default_value = (0.9, 0.15, 0.1, 1)
    bsdf.inputs["Emission Strength"].default_value = 1.5
    w, d, t = ARENA[0] / 2, ARENA[1] / 2, 0.06
    z0, z1 = Z_PLATFORM + 0.02, Z_PLATFORM + 0.08
    for name, lo, hi in (("S", (-w, -d - t, z0), (w, -d + t, z1)), ("N", (-w, d - t, z0), (w, d + t, z1)),
                         ("W", (-w - t, -d, z0), (-w + t, d, z1)), ("E", (w - t, -d, z0), (w + t, d, z1))):
        box(c, f"TMP_Frame_{name}", lo, hi, mat)
    return c


def render(sc, stamp):
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    world = sc.world or bpy.data.worlds.new("TrainPlatform_World")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.60, 0.68, 1)
    bg.inputs["Strength"].default_value = 0.6
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.4
    paths = []
    sc.render.filepath = str(RENDERS / f"structure_{stamp}.png")
    bpy.ops.render.render(write_still=True)
    paths.append(sc.render.filepath)
    frame = area_frame(sc)
    sc.render.filepath = str(RENDERS / f"structure_{stamp}_area.png")
    bpy.ops.render.render(write_still=True)
    paths.append(sc.render.filepath)
    for ob in list(frame.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(frame)
    return paths


def main():
    sc = scene_reset()
    build(sc)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    RENDERS.mkdir(parents=True, exist_ok=True)
    paths = render(sc, stamp)
    bpy.ops.wm.save_as_mainfile(filepath=str(THEME / "TrainPlatform.blend"))
    tris = 0
    for ob in sc.collection.all_objects:
        if ob.type == "MESH":
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    print("CAM", tuple(round(v, 2) for v in sc.camera.location), "TRIS", tris)
    for p in paths:
        print("RENDER", p)


if __name__ == "__main__":
    main()
