"""SkyIsland grey structure blockout (scene-refine step 4, docx 01). Grey masses only: no detail, no textures.

Run in the live Blender via MCP:
    p = "/Users/sy/dev/BGMaster/ArtSource/SkyIsland/Source/sky_blockout.py"
    exec(open(p).read(), {"__name__": "__main__", "__file__": p})
Builds its own scene 'SkyIsland' (other scenes untouched), saves SkyIsland.blend, renders through CAM_Battle.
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
terrain = _load("sky_terrain", SRC / "sky_terrain.py")

ARENA = (21.0, 12.0)                     # user, 2026-12-02 ("21 12 로")
fest_kit.set_arena(*ARENA)

# --- structure (PRODUCTION.md, World plan) -------------------------------------------------------------------
# The battle camera sees the ground from y -9.1 to +14.7; beyond the battle area's top edge only 4-5 m of height
# fits in the frame, so the tall things (terrace, old tree) stand on the right side and the top edge stays low.
# Redo 2026-12-02: the lower-left corner is cut diagonally so its cliff faces the camera, as in the concept (a
# cliff along the left edge itself faces away from a camera at x = 0 and is never seen).
MAIN_OUTLINE = [(-8.0, -10.8), (-12.6, -7.4), (-13.8, -3.4), (-13.5, 0), (-13, 4), (-11, 8.5), (-4, 9.5), (3, 9.2),
                (8, 10.5), (13, 13.5), (18.5, 11), (19.5, 3), (18.5, -5), (15.5, -10.5)]
TERRACE_OUTLINE = [(12.5, -8.5), (16.0, -9.6), (18.4, -4.6), (19.0, 3.0), (18.0, 10.6), (13.2, 12.8),
                   (11.8, 9.0), (12.6, 4.5), (12.2, -1.8)]
TERRACE_Z = 1.5
STEPS = dict(y=(-1.4, 1.2), x0=10.9, x1=12.5, n=4)    # plaza (x 10.9) up to the terrace edge, rising toward +x
TREE = (13.6, 5.4)                       # on the terrace above the steps, roots over the wall (redo: as in the concept)
LANDING = Vector((-10.2, 7.6))
BRIDGE_DIR = Vector((-0.6, 0.8))
BRIDGE_SLABS = 6                         # about 4 in frame, the rest beyond the top-left corner
SLAB = (1.2, 2.0, 0.5)                   # along the bridge, across, thick
SLAB_PITCH = 1.8                         # 0.6 m of air between slabs: stepping stones, not a wall
ISLET = dict(c=(-18.5, 19.0), z=1.8)


def inside(pt, poly):
    x, y = pt
    hit = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def ground_z(x, y):
    return TERRACE_Z if inside((x, y), TERRACE_OUTLINE) else 0.0


def grey(name, v):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (v, v, v, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (v, v, v, 1)
    return m


def scene_reset():
    sc = bpy.data.scenes.get("SkyIsland") or bpy.data.scenes.new("SkyIsland")
    for ob in list(sc.collection.all_objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children):
        bpy.data.collections.remove(c)
    for win in bpy.context.window_manager.windows:
        win.scene = sc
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


def box(c, name, center, size, mat, yaw=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = mesh_obj(c, name, bm, [mat])
    ob.location = center
    ob.rotation_euler.z = yaw
    return ob


def blob(c, name, center, radius, mat, squash=1.0, subdiv=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bmesh.ops.scale(bm, vec=(1, 1, squash), verts=bm.verts)
    ob = mesh_obj(c, name, bm, [mat])
    ob.location = center
    return ob


def cyl(c, name, center, r, h, mat, segs=8):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r * 0.8, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    ob = mesh_obj(c, name, bm, [mat])
    ob.location = center
    return ob


def build(sc):
    g_ground, g_cliff = grey("BLK_Ground", 0.62), grey("BLK_Cliff", 0.36)
    g_prop, g_leaf = grey("BLK_Prop", 0.46), grey("BLK_Foliage", 0.55)
    g_hero, g_cloud = grey("BLK_Hero", 0.5), grey("BLK_Cloud", 0.40)

    c_terr, c_hero = coll(sc, "BLK_Terrain"), coll(sc, "BLK_Hero")
    c_prop, c_sky, c_help = coll(sc, "BLK_Props"), coll(sc, "BLK_Sky"), coll(sc, "HLP")

    # main island (docx 02 method)
    bm = bmesh.new()
    terrain.island(bm, MAIN_OUTLINE, z_top=0.0, cliff=7.0, depth=22.0, seed=3)
    mesh_obj(c_terr, "BLK_Island_Main", bm, [g_ground, g_cliff])

    # raised terrace along the right side, its rock wall facing the plaza
    bm = bmesh.new()
    terrain.plateau(bm, TERRACE_OUTLINE, TERRACE_Z, -0.6, seed=4)
    mesh_obj(c_terr, "BLK_Terrace", bm, [g_ground, g_cliff])

    # stone steps from the plaza up to the terrace (outside the battle area: x > 10.5)
    y0, y1 = STEPS["y"]
    rise, run = TERRACE_Z / STEPS["n"], (STEPS["x1"] - STEPS["x0"]) / STEPS["n"]
    for k in range(STEPS["n"]):
        x_front = STEPS["x0"] + run * k
        h = rise * (k + 1)
        box(c_terr, f"BLK_Step_{k}", ((x_front + STEPS["x1"] + 0.3) / 2, (y0 + y1) / 2, h / 2),
            (STEPS["x1"] + 0.3 - x_front, y1 - y0, h), g_prop)

    # neighbour islet the bridge leads to (beyond the top-left corner of the frame)
    cx, cy = ISLET["c"]
    islet = [(cx - 3.5, cy - 2.2), (cx + 1.5, cy - 3.2), (cx + 3.6, cy), (cx + 2, cy + 3), (cx - 3, cy + 2.8)]
    bm = bmesh.new()
    terrain.island(bm, islet, z_top=ISLET["z"], cliff=4.0, depth=11.0, step=2.0, seed=5)
    mesh_obj(c_terr, "BLK_Island_Neighbour", bm, [g_ground, g_cliff])

    # countdown hero: floating stone slabs from the landing out toward the islet, rising 0.3 m each
    yaw = math.atan2(BRIDGE_DIR.y, BRIDGE_DIR.x)
    edge = LANDING + BRIDGE_DIR * 1.3
    for i in range(BRIDGE_SLABS):
        p = edge + BRIDGE_DIR * (SLAB[0] / 2 + 0.3 + SLAB_PITCH * i)
        top = 0.3 * (i + 1)
        box(c_hero, f"BLK_BridgeSlab_{i}", (p.x, p.y, top - SLAB[2] / 2), SLAB, g_hero, yaw)
    perp = Vector((BRIDGE_DIR.y, -BRIDGE_DIR.x))
    for s, name in ((1, "R"), (-1, "L")):
        p = LANDING + perp * 1.4 * s
        box(c_hero, f"BLK_LandingPillar_{name}", (p.x, p.y, 1.0), (0.6, 0.6, 2.0), g_prop)

    # landmark: old tree on the terrace, its canopy reaching in from the right edge of the frame
    tx, ty = TREE
    cyl(c_prop, "BLK_OldTree_Trunk", (tx, ty, TERRACE_Z), 0.85, 5.0, g_prop)
    for i, (dx, dy, dz, r) in enumerate([(0.6, 1.2, 5.5, 3.6), (-0.8, -0.4, 4.3, 2.2), (-0.6, 2.8, 4.7, 2.6),
                                         (2.4, 0.2, 6.5, 2.8)]):
        blob(c_prop, f"BLK_OldTree_Leaves_{i}", (tx + dx, ty + dy, TERRACE_Z + dz), r, g_leaf, 0.8)

    # smaller trees: terrace back, beside the landing (low enough for the top band)
    for i, (x, y, h, r) in enumerate([(15.8, -6.4, 3.4, 2.2), (15.6, 9.4, 2.2, 1.8), (-12.4, -1.2, 2.6, 1.6)]):
        z = ground_z(x, y)
        cyl(c_prop, f"BLK_Tree_{i}_Trunk", (x, y, z), 0.32, h, g_prop, 6)
        blob(c_prop, f"BLK_Tree_{i}_Leaves", (x, y, z + h + r * 0.5), r, g_leaf, 0.85)

    # rock clusters at the edges (top edge low), low things on the camera side
    rocks = [(13.6, -3.4, 1.3, 1.5), (14.4, -1.9, 0.8, 0.9), (13.4, 6.6, 1.2, 1.3), (11.6, 9.6, 0.9, 0.9),
             (-12.0, -4.6, 1.3, 1.4), (-11.4, 1.6, 0.8, 0.9), (0.2, 8.6, 1.0, 1.1), (2.2, 8.4, 0.7, 0.8),
             (6.8, 9.4, 1.1, 1.2), (-5.8, -8.4, 0.6, 0.6), (5.2, -8.8, 0.7, 0.6), (12.4, -8.0, 1.0, 1.0)]
    for i, (x, y, r, h) in enumerate(rocks):
        box(c_prop, f"BLK_Rock_{i}", (x, y, ground_z(x, y) + h / 2 - 0.1), (r * 1.6, r * 1.3, h), g_prop, 0.4 * i)
    for i, (x, y, r) in enumerate([(-8.6, -8.0, 0.8), (-3.0, -8.8, 0.6), (8.6, -8.2, 0.9), (11.4, -5.4, 0.8),
                                   (-11.9, 4.6, 0.7), (-6.6, 8.6, 0.7), (4.4, 9.0, 0.8), (14.2, 4.6, 1.0),
                                   (11.4, 3.6, 0.6)]):
        blob(c_prop, f"BLK_Bush_{i}", (x, y, ground_z(x, y) + r * 0.4), r, g_leaf, 0.7)
    box(c_prop, "BLK_FallenLog", (15.0, -2.4, TERRACE_Z + 0.35), (3.2, 0.7, 0.7), g_prop, math.radians(70))
    for i, (x, y, h) in enumerate([(-5.4, 8.9, 1.8), (-2.6, 9.0, 1.1)]):
        box(c_prop, f"BLK_BrokenPillar_{i}", (x, y, h / 2), (0.7, 0.7, h), g_prop, 0.3)

    # sky: floating rocks, far islands below, cloud sea
    for i, (x, y, z, r) in enumerate([(-18.5, 2.0, -2.5, 1.4), (-16.6, 11.0, 0.2, 0.9), (-19.0, -5.5, -5.0, 1.8),
                                      (2.0, 16.5, -3.0, 1.2), (9.0, 18.5, -6.0, 1.6), (-6.0, 14.5, -4.0, 0.8),
                                      (-15.5, -10.5, -6.0, 1.2)]):
        bm = bmesh.new()
        terrain.island(bm, [(-r, -r * 0.8), (r, -r), (r * 1.1, r * 0.7), (-r * 0.6, r)], z_top=z, lip=(0.15, 0.1),
                       cliff=r * 0.9, depth=r * 2.4, step=r, seed=10 + i)
        mesh_obj(c_sky, f"BLK_FloatRock_{i}", bm, [g_cliff, g_cliff]).location = (x, y, 0)
    for i, (x, y, z, s) in enumerate([(-30, 42, -22, 9), (22, 48, -26, 12), (-48, 10, -24, 8), (44, 22, -20, 10)]):
        bm = bmesh.new()
        terrain.island(bm, [(-s, -s * 0.6), (s, -s * 0.8), (s * 1.1, s * 0.5), (-s * 0.5, s * 0.9)], z_top=z,
                       cliff=s * 0.6, depth=s * 1.8, step=s * 0.7, seed=20 + i)
        mesh_obj(c_sky, f"BLK_FarIsland_{i}", bm, [g_ground, g_cliff]).location = (x, y, 0)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=100.0)
    mesh_obj(c_sky, "BLK_CloudSea", bm, [g_cloud]).location = (0, 0, -30)

    # helpers: battle area (logical, hidden in renders) and the battle camera
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(ARENA[0], ARENA[1], 1), verts=bm.verts)
    area = mesh_obj(c_help, "HLP_BattleArea", bm, [])
    area.location.z = 0.03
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
    sun.energy = 2.6
    sun.angle = math.radians(2)
    sob = bpy.data.objects.new("LGT_Sun", sun)
    sob.rotation_euler = Vector(fest_kit.TO_SUN).to_track_quat("Z", "Y").to_euler()
    c_help.objects.link(sob)


def occlusion_report(sc):
    """docx 06 checks. Occlusion: rays from the camera to a 0.5 m grid on the battle area, what each hits first.
    Intrusion: meshes (not terrain) whose footprint reaches into the battle area above the ground."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera.matrix_world.translation
    w, d = ARENA[0] / 2, ARENA[1] / 2
    hits, total = {}, 0
    for i in range(int(ARENA[0] * 2) + 1):
        for j in range(int(ARENA[1] * 2) + 1):
            p = Vector((-w + i * 0.5, -d + j * 0.5, 0.0))
            v = p - cam
            origin, dist = cam.copy(), v.length - 0.05
            total += 1
            while True:
                ok, loc, _n, _f, ob, _m = sc.ray_cast(dg, origin, v.normalized(), distance=dist)
                if not ok:
                    break
                if ob.name.startswith(("HLP", "TMP")):
                    dist -= (loc - origin).length + 0.01
                    origin = loc + v.normalized() * 0.01
                    continue
                if not ob.name.startswith(("BLK_Island_Main", "TER_")):
                    hits[ob.name] = hits.get(ob.name, 0) + 1
                break
    occl = sorted(((round(n / total, 3), k) for k, n in hits.items()), reverse=True)
    intr = []
    for ob in sc.collection.all_objects:
        if (ob.type != "MESH" or not ob.visible_get()
                or ob.name.startswith(("HLP", "TMP", "BLK_Island", "BLK_CloudSea", "BLK_Far", "TER_", "SM_SI_SkyBackdrop"))):
            continue
        pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        if not (max(q.z for q in pts) > 0.05 and min(q.x for q in pts) < w and max(q.x for q in pts) > -w
                and min(q.y for q in pts) < d and max(q.y for q in pts) > -d):
            continue
        # bounding boxes overlap: measure how far the mesh itself reaches in (canopies are mostly air)
        mw = ob.matrix_world
        deep = 0.0
        for v in ob.data.vertices:
            q = mw @ v.co
            if q.z > 0.05 and abs(q.x) < w and abs(q.y) < d:
                deep = max(deep, min(w - abs(q.x), d - abs(q.y)))
        if deep > 0.0:
            intr.append(f"{ob.name} {deep:.2f}m")
    return {"occluded": occl, "intrusion": intr}


def area_frame(sc):
    """Overlay for the user's copy only: a thin frame on the battle-area edge."""
    c = coll(sc, "TMP_AreaFrame")
    mat = bpy.data.materials.get("TMP_Frame") or bpy.data.materials.new("TMP_Frame")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.9, 0.15, 0.1, 1)
    bsdf.inputs["Emission Color"].default_value = (0.9, 0.15, 0.1, 1)
    bsdf.inputs["Emission Strength"].default_value = 1.5
    w, d, t = ARENA[0], ARENA[1], 0.12
    for name, ctr, size in (("S", (0, -d / 2, 0.05), (w, t, 0.06)), ("N", (0, d / 2, 0.05), (w, t, 0.06)),
                            ("W", (-w / 2, 0, 0.05), (t, d, 0.06)), ("E", (w / 2, 0, 0.05), (t, d, 0.06))):
        box(c, f"TMP_Frame_{name}", ctr, size, mat)
    return c


def render(sc, stamp):
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    world = sc.world or bpy.data.worlds.new("SkyIsland_World")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.42, 0.50, 0.62, 1)
    bg.inputs["Strength"].default_value = 0.55
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.5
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
    print("OCCLUDE", occlusion_report(sc))
    bpy.ops.wm.save_as_mainfile(filepath=str(THEME / "SkyIsland.blend"))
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
