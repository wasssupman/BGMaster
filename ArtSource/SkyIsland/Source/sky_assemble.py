"""SkyIsland docx step 06: scene assembly and dressing, plus the checks (grounding, overlap, battle-area intrusion,
camera occlusion). Main pieces first (sculptures, old tree, bridge, steps, wall), then clusters of trees, rocks and
plants at the edges, then the sky. Placed objects share the library meshes (linked duplicates).

    p = "/Users/sy/dev/BGMaster/ArtSource/SkyIsland/Source/sky_assemble.py"
    exec(open(p).read(), {"__name__": "__main__", "__file__": p})
"""
import importlib.util
import json
import math
import random
from datetime import datetime
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

SRC = Path(__file__).resolve().parent
THEME = SRC.parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


blk = _load("sky_blockout", SRC / "sky_blockout.py")
assets = _load("sky_assets", SRC / "sky_assets.py")
AW, AD = blk.ARENA[0] / 2, blk.ARENA[1] / 2
SCULPT_A = (-4.0, 8.8)
SCULPT_B = (-12.1, -4.0)
WALL_LINE = [(16.0, -9.6), (12.5, -8.5), (12.2, -1.8), (12.6, 4.5), (11.8, 9.0), (13.2, 12.8)]
STEPS_AT = (10.9, -0.1)


def ground_z(x, y):
    return blk.ground_z(x, y)


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.data.scenes["SkyIsland"].collection).children.link(c)
    for ob in list(c.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    return c


PLACED = []


def place(c, asset, name, x, y, z=None, yaw=0.0, s=1.0, float_=False):
    src = bpy.data.objects[asset]
    ob = bpy.data.objects.new(name, src.data)
    c.objects.link(ob)
    ob.location = (x, y, ground_z(x, y) if z is None else z)
    ob.rotation_euler.z = yaw
    ob.scale = (s, s, s)
    ob["asset"] = asset
    ob["floats"] = float_
    PLACED.append(ob)
    return ob


def hole_centre(ob, z_lo, z_hi):
    """Centre of the see-through opening of a sculpture (rays along +Y in its local frame at x = 0)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    empty = []
    for i in range(int((z_hi - z_lo) / 0.04)):
        z = z_lo + i * 0.04
        hit, *_ = ev.ray_cast(Vector((0.0, -5.0, z)), Vector((0, 1, 0)))
        if not hit:
            empty.append(z)
    if not empty:
        return None
    zc = (min(empty) + max(empty)) / 2
    xs = []
    for i in range(-40, 41):
        x = i * 0.04
        hit, *_ = ev.ray_cast(Vector((x, -5.0, zc)), Vector((0, 1, 0)))
        if not hit:
            xs.append(x)
    # keep the run of empty x around 0 (the opening), not the air outside the ring
    run = [x for x in xs if abs(x) <= 1.2]
    xc = (min(run) + max(run)) / 2 if run else 0.0
    return Vector((xc, 0.0, zc)), (min(empty), max(empty))


def build_wall():
    """Big stone-block retaining wall in world space along the terrace front, leaving the steps' opening free."""
    rnd = random.Random(34)
    bm = bmesh.new()
    assets.wall_blocks(bm, WALL_LINE, rnd, height=blk.TERRACE_Z, rows=2, depth=0.95, out=0.22,
                       skip=lambda c: -1.7 < c.y < 1.5 and c.x < 13.4)
    ob = assets.mk("SM_SI_TerraceWall", bm, assets.STONE, coll=bpy.data.collections["SCN_Main"])
    ob.location = (0, 0, 0)
    return assets.weighted(ob)


def backdrop(c_sky, sc, dist=150.0, margin=1.06):
    """The camera-facing matte painting (T_SI_SkyBackdrop) behind everything, filling the battle camera's frame."""
    cam = bpy.data.objects["CAM_Battle"]
    frame = cam.data.view_frame(scene=sc)              # camera space, top-right, bottom-right, bottom-left, top-left
    corners = []
    for v in frame:
        k = dist / abs(v.z)
        corners.append(cam.matrix_world @ Vector((v.x * k * margin, v.y * k * margin, -dist)))
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in (corners[2], corners[1], corners[0], corners[3])]   # bl, br, tr, tl
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new("UVMap")
    for lp, t in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = t
    ob = assets.mk("SM_SI_SkyBackdrop", bm, ["M_SI_SkyBackdrop"], coll=c_sky)
    ob.location = (0, 0, 0)
    if ob.data.polygons[0].normal.dot(cam.matrix_world.translation - corners[0]) < 0:
        ob.data.flip_normals()
    return ob


def _plant_ok(x, y, edge=0.35):
    """Ground plants: outside the battle area (more margin on the camera side), on the island, off the terrace rim."""
    if abs(x) < AW + 0.6 and -AD - 0.9 < y < AD + 0.6:
        return False
    outline = blk.MAIN_OUTLINE
    if not blk.inside((x, y), outline) or assets.terrain.dist_to_poly((x, y), outline) < edge:
        return False
    if blk.inside((x, y), blk.TERRACE_OUTLINE) and assets.terrain.dist_to_poly((x, y), blk.TERRACE_OUTLINE) < 0.6:
        return False
    if not blk.inside((x, y), blk.TERRACE_OUTLINE) and assets.terrain.dist_to_poly((x, y), blk.TERRACE_OUTLINE) < 0.9:
        return False                                 # the wall's foot is dressed on its own (wall_foot)
    # the rounded rim (terrain built from the corner-cut outline) lies inside MAIN_OUTLINE: ask the terrain itself
    sc = bpy.data.scenes["SkyIsland"]
    dg = bpy.context.evaluated_depsgraph_get()
    for dx, dy in ((0, 0), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)):
        hit, loc, _n, _i, hob, _m = sc.ray_cast(dg, Vector((x + dx, y + dy, 8.0)), Vector((0, 0, -1)), distance=12.0)
        if not hit or not hob.name.startswith("TER_") or abs(loc.z - ground_z(x, y)) > 0.05:
            return False
    return True


PLANTS = [("SM_SI_GrassTuft", 0.36), ("SM_SI_GrassTuft_Tall", 0.30), ("SM_SI_Fern", 0.14), ("SM_SI_Flowers", 0.20)]


def _pick(rnd, table):
    r, acc = rnd.random() * sum(w for _, w in table), 0.0
    for name, w in table:
        acc += w
        if r <= acc:
            return name
    return table[-1][0]


def tufts(c_dress, rnd):
    """Polish 1: the concept's ground life. Tufts, ferns and white flowers gathered at the foot of every stone and tree,
    a fringe of grass along the island rim and the wall foot, fallen maple leaves under the trees.
    Never scattered over open ground, never in the battle area."""
    n = 0

    def put(asset, x, y, s=1.0, yaw=0.0):
        nonlocal n
        place(c_dress, asset, f"PRP_Plant_{n}", x, y, yaw=yaw, s=s)
        n += 1

    anchors = [o for o in PLACED if o.parent is None and not o.get("floats")
               and any(k in o["asset"] for k in ("Block", "Boulder", "Post", "Pillar", "Sculpture", "Tree", "Steps",
                                                  "FallenLog"))]
    for anc in anchors:
        big = "Tree" in anc["asset"] or "Sculpture" in anc["asset"]
        foot = max(0.6, min(anc.dimensions.x, anc.dimensions.y) * 0.5 * anc.scale.x)
        if "Tree" in anc["asset"]:
            foot = 0.9 if "Old" in anc["asset"] else 0.5
        for _ in range(rnd.randint(4, 6) if big else rnd.randint(2, 4)):
            for _try in range(12):
                ang = rnd.uniform(-2.95, -0.2) if rnd.random() < 0.8 else rnd.uniform(0.0, math.pi)
                d = foot + rnd.uniform(0.05, 0.55)
                x, y = anc.location.x + math.cos(ang) * d, anc.location.y + math.sin(ang) * d
                if _plant_ok(x, y):
                    table = PLANTS if (big or rnd.random() < 0.4) else PLANTS[:2] + PLANTS[3:]
                    put(_pick(rnd, table), x, y, s=rnd.uniform(0.85, 1.25), yaw=rnd.uniform(-0.25, 0.25))
                    break
    # grass along the rim of the island (the concept's lip is fringed with tufts)
    rim = assets.terrain.resample(assets.terrain.ccw(blk.MAIN_OUTLINE), 1.1)
    c = assets.terrain.centroid(rim)
    for (x, y) in rim:
        if rnd.random() < 0.35:
            continue
        v = Vector((c[0] - x, c[1] - y)).normalized() * rnd.uniform(0.6, 1.1)
        if _plant_ok(x + v.x, y + v.y, edge=0.45):
            put("SM_SI_GrassTuft_Tall" if rnd.random() < 0.5 else "SM_SI_GrassTuft", x + v.x, y + v.y,
                s=rnd.uniform(0.9, 1.3), yaw=rnd.uniform(-0.25, 0.25))
    # the wall foot on the plaza side: tufts and ferns against the stone
    for (ax, ay), (bx, by) in zip(WALL_LINE, WALL_LINE[1:]):
        a, b = Vector((ax, ay)), Vector((bx, by))
        dv = b - a
        L = dv.length
        dv.normalize()
        nrm = Vector((-dv.y, dv.x))
        t = rnd.uniform(0.2, 0.8)
        while t < L:
            p = a + dv * t + nrm * rnd.uniform(0.85, 1.15)
            if not (-1.9 < p.y < 1.7) and not (abs(p.x) < AW + 0.35 and abs(p.y) < AD + 0.35):
                put(_pick(rnd, [("SM_SI_GrassTuft_Tall", 0.45), ("SM_SI_Fern", 0.35), ("SM_SI_GrassTuft", 0.2)]),
                    p.x, p.y, s=rnd.uniform(0.9, 1.3), yaw=rnd.uniform(-0.25, 0.25))
            t += rnd.uniform(0.9, 1.5)
    # fallen leaves under the trees
    for tr in [o for o in PLACED if "Tree" in o.get("asset", "") and o.parent is None]:
        r = 2.6 if "Old" in tr["asset"] else 1.6
        for _ in range(5 if "Old" in tr["asset"] else 3):
            for _try in range(10):
                a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.6, r)
                x, y = tr.location.x + math.cos(a) * d, tr.location.y + math.sin(a) * d
                if _plant_ok(x, y, edge=0.3):
                    put("SM_SI_FallenLeaves", x, y, s=rnd.uniform(0.9, 1.4), yaw=rnd.uniform(0, 6.28))
                    break
    return n


def dress(c_main, c_hero, c_dress, c_sky, rnd):
    """Placed after the concept: its things projected through the battle camera onto the ground (redo 2026-12-02)."""
    # --- main pieces ---
    a = place(c_main, "SM_SI_SculptureA_Ring", "PRP_SculptureA_Ring", *SCULPT_A, yaw=math.radians(-8))
    b = place(c_main, "SM_SI_SculptureB_Cradle", "PRP_SculptureB_Cradle", *SCULPT_B, yaw=math.radians(28))
    place(c_main, "SM_SI_OldTree", "PRP_OldTree", *blk.TREE)
    place(c_main, "SM_SI_Steps", "PRP_Steps", *STEPS_AT)
    build_wall()

    # glow cores (looping light), separate objects at each opening
    bpy.context.view_layer.update()
    hc = hole_centre(a, 0.9, 3.0)        # ray_cast works in the placed object's local frame
    orb = place(c_main, "SM_SI_GlowOrb", "FX_GlowOrb_A", 0, 0, 0)
    orb.parent = a
    orb.location = hc[0] if hc else Vector((0, 0, 1.95))
    hb = hole_centre(b, 0.7, 2.4)
    seed = place(c_main, "SM_SI_GlowSeed", "FX_GlowSeed_B", 0, 0, 0)
    seed.parent = b
    seed.location = hb[0] if hb else Vector((0, 0, 1.4))

    # --- countdown hero: bridge slabs and landing posts ---
    yaw = math.atan2(blk.BRIDGE_DIR.y, blk.BRIDGE_DIR.x)
    edge = blk.LANDING + blk.BRIDGE_DIR * 1.3
    for i in range(blk.BRIDGE_SLABS):
        p = edge + blk.BRIDGE_DIR * (blk.SLAB[0] / 2 + 0.3 + blk.SLAB_PITCH * i)
        place(c_hero, "SM_SI_BridgeSlab", f"HERO_BridgeSlab_{i}", p.x, p.y, 0.3 * (i + 1) - 0.25,
              yaw + rnd.uniform(-0.06, 0.06), float_=True)
    perp = Vector((blk.BRIDGE_DIR.y, -blk.BRIDGE_DIR.x))
    for s, nm in ((1, "R"), (-1, "L")):
        p = blk.LANDING + perp * 1.4 * s
        place(c_hero, "SM_SI_LandingPillar", f"HERO_LandingPillar_{nm}", p.x, p.y, yaw=yaw + rnd.uniform(-0.1, 0.1))

    # --- top edge: posts flanking the ring, a heap of big blocks, rocks, autumn bushes behind ---
    stone = [("SM_SI_Post_Tall", -6.4, 8.5, 0.2), ("SM_SI_Post_Short", -1.7, 8.9, -0.15),
             ("SM_SI_Boulder_M", -7.9, 8.5, 0.6), ("SM_SI_Block_L", 0.8, 7.9, 0.12), ("SM_SI_Block_M", 2.1, 8.9, -0.3),
             ("SM_SI_Block_S", 2.6, 7.4, 0.5), ("SM_SI_Boulder_M", 4.6, 8.4, 1.1), ("SM_SI_Block_M", 7.0, 9.0, 0.25),
             ("SM_SI_Boulder_S", 8.4, 8.6, 2.0)]
    for i, (asset, x, y, yw) in enumerate(stone):
        place(c_dress, asset, f"PRP_TopStone_{i}", x, y, yaw=yw)
    for i, (asset, x, y) in enumerate([("SM_SI_Bush_Orange", -0.5, 9.1), ("SM_SI_Bush_Red", 3.4, 9.3),
                                       ("SM_SI_Bush_Yellow", 5.6, 9.5), ("SM_SI_Bush_Red", -8.6, 9.0),
                                       ("SM_SI_Bush_Big", 9.0, 10.2), ("SM_SI_Bush_Yellow", -5.3, 9.3),
                                       ("SM_SI_Bush_Orange", 1.6, 9.4), ("SM_SI_Bush_Red", 6.2, 9.9),
                                       ("SM_SI_Bush_Yellow", -2.8, 9.3), ("SM_SI_Bush_Orange", 4.6, 9.6)]):
        place(c_dress, asset, f"PRP_TopBush_{i}", x, y)
    place(c_dress, "SM_SI_FallenLog", "PRP_FallenLog", 10.7, 9.9, yaw=0.25)

    # --- right: the terrace (old tree, ferns, a small tree), rocks at the wall foot, a tree in the lower corner ---
    place(c_dress, "SM_SI_Tree_Small", "PRP_Tree_Small_0", 16.4, -6.2)
    for i, (asset, x, y) in enumerate([("SM_SI_Bush_Yellow", 15.4, 3.2), ("SM_SI_Bush_Orange", 13.6, -4.4),
                                       ("SM_SI_Bush_Red", 16.6, 0.4), ("SM_SI_Bush_Yellow", 14.0, 9.6),
                                       ("SM_SI_Bush_Orange", 17.2, 8.0)]):
        place(c_dress, asset, f"PRP_TerraceBush_{i}", x, y)
    for i, (asset, x, y, yw) in enumerate([("SM_SI_Block_S", 14.6, 1.2, 0.4), ("SM_SI_Boulder_S", 16.8, -2.8, 1.0),
                                           ("SM_SI_Boulder_M", 15.8, 6.4, 2.2)]):
        place(c_dress, asset, f"PRP_TerraceStone_{i}", x, y, yaw=yw)
    for i, (asset, x, y, yw) in enumerate([("SM_SI_Boulder_M", 11.4, -5.6, 0.3), ("SM_SI_Boulder_S", 11.6, 3.4, 1.4),
                                           ("SM_SI_Boulder_L", 8.9, -8.6, 0.8)]):
        place(c_dress, asset, f"PRP_RightStone_{i}", x, y, yaw=yw)
    place(c_dress, "SM_SI_Tree_Red", "PRP_Tree_Red_0", 13.0, -9.0)
    place(c_dress, "SM_SI_Bush_Orange", "PRP_RightBush_0", 10.6, -9.4)

    # --- left: an autumn tree at the rim, a bush, the big block on the cut corner's cliff ---
    place(c_dress, "SM_SI_Tree_Red", "PRP_Tree_Red_1", -13.25, -0.6)
    place(c_dress, "SM_SI_Bush_Red", "PRP_LeftBush_0", -13.0, 1.9)
    place(c_dress, "SM_SI_Bush_Orange", "PRP_LeftBush_1", -12.2, 4.0)
    for i, (asset, x, y, yw) in enumerate([("SM_SI_Block_M", -11.2, -7.2, 0.45), ("SM_SI_Boulder_S", -12.1, 5.0, 0.3)]):
        place(c_dress, asset, f"PRP_LeftStone_{i}", x, y, yaw=yw)

    # --- bottom (camera side): a loose row of rocks, a few bushes; all low ---
    for i, (asset, x, y, yw) in enumerate([("SM_SI_Boulder_M", -8.3, -8.9, 0.2), ("SM_SI_Block_S", -5.8, -9.1, 0.35),
                                           ("SM_SI_Boulder_M", -2.7, -9.3, 1.3), ("SM_SI_Boulder_S", 5.1, -9.2, 0.7)]):
        place(c_dress, asset, f"PRP_BottomStone_{i}", x, y, yaw=yw)
    for i, (asset, x, y) in enumerate([("SM_SI_Bush_Yellow", -4.3, -9.7), ("SM_SI_Bush_Red", 1.9, -9.6),
                                       ("SM_SI_Bush_Orange", 6.9, -9.7)]):
        place(c_dress, asset, f"PRP_BottomBush_{i}", x, y)
    tufts(c_dress, rnd)

    # --- the neighbour islet and the sky ---
    place(c_dress, "SM_SI_Tree_Small", "PRP_IsletTree", -18.0, 19.6, z=blk.ISLET["z"])
    place(c_dress, "SM_SI_Bush_Orange", "PRP_IsletBush", -16.4, 17.4, z=blk.ISLET["z"])
    for i, (x, y, z, asset, s) in enumerate([
            (-18.5, 2.0, -3.5, "SM_SI_FloatRock_M", 0.9), (-19.5, -6.0, -6.0, "SM_SI_FloatRock_L", 0.8),
            (-15.5, -11.5, -7.0, "SM_SI_FloatRock_S", 1.1), (-7.0, 21.0, -9.0, "SM_SI_FloatRock_S", 1.0),
            (11.0, 25.0, -13.0, "SM_SI_FloatRock_M", 0.8)]):
        place(c_sky, asset, f"SKY_FloatRock_{i}", x, y, z, yaw=0.0, s=s, float_=True)


def checks(sc):
    """docx 06: grounding, overlap, battle-area intrusion, camera occlusion."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ground_objs = {"TER_Island_Main", "TER_Terrace", "TER_Island_Neighbour"}
    floating, sunk = [], []
    for ob in PLACED:
        if ob.get("floats") or ob.parent is not None:
            continue
        x, y, z = ob.location
        hit, loc, _n, _i, hob, _m = sc.ray_cast(dg, Vector((x, y, z + 3.0)), Vector((0, 0, -1)), distance=8.0)
        if not hit:
            floating.append(ob.name)
            continue
        if hob.name not in ground_objs:
            continue
        gap = z - loc.z
        if gap > 0.05:
            floating.append(f"{ob.name}+{gap:.2f}")
        elif gap < -0.4:
            sunk.append(f"{ob.name}{gap:.2f}")
    # overlaps between solid props (bbox footprint, ignoring plants and the sky)
    solid = [o for o in PLACED if o.parent is None and not o.get("floats")
             and not any(k in o["asset"] for k in ("Grass", "Bush", "Fern", "Flowers", "FallenLeaves"))]
    boxes = {}
    for o in solid:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if "Tree" in o["asset"]:                     # canopies overhang on purpose: count the trunk only
            x, y = o.location.x, o.location.y
            boxes[o.name] = (x - 0.9, x + 0.9, y - 0.9, y + 0.9)
            continue
        boxes[o.name] = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts))
    overlaps = []
    names = sorted(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            A, B = boxes[a], boxes[b]
            ox = min(A[1], B[1]) - max(A[0], B[0])
            oy = min(A[3], B[3]) - max(A[2], B[2])
            if ox > 0.3 and oy > 0.3:
                overlaps.append(f"{a}/{b} {ox:.1f}x{oy:.1f}")
    occl = blk.occlusion_report(sc)
    return {"floating": floating, "sunk": sunk, "overlaps": overlaps, **occl}


def lights_and_world(sc):
    world = sc.world
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.52, 0.70, 0.95, 1)
    bg.inputs["Strength"].default_value = 0.9
    sc.view_settings.exposure = 0.0
    sun = bpy.data.objects["LGT_Sun"]
    sun.data.energy = 3.4
    sun.data.color = (1.0, 0.95, 0.86)


def main():
    sc = bpy.data.scenes["SkyIsland"]
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    vl = bpy.context.view_layer
    old_wall = bpy.data.objects.get("SM_SI_TerraceWall")
    if old_wall:
        bpy.data.objects.remove(old_wall, do_unlink=True)
    for name in ("BLK_Terrain", "BLK_Hero", "BLK_Props", "BLK_Sky", "AST_SkyIsland", "SRC_Tripo"):
        lc = vl.layer_collection.children.get(name)
        if lc:
            lc.exclude = True
    c_scn = coll("SCN_SkyIsland")
    c_main, c_hero = coll("SCN_Main", c_scn), coll("SCN_Hero", c_scn)
    c_dress, c_sky = coll("SCN_Dressing", c_scn), coll("SCN_Sky", c_scn)
    PLACED.clear()
    rnd = random.Random(2026)
    dress(c_main, c_hero, c_dress, c_sky, rnd)
    backdrop(c_sky, sc)
    lights_and_world(sc)
    report = checks(sc)
    # a plant on the rounded rim's very edge or brushing the battle area is simply left out
    bad = {n.split("+")[0].split(" ")[0] for n in report["floating"] + report["intrusion"] if n.startswith("PRP_Plant")}
    if bad:
        for name in bad:
            ob = bpy.data.objects[name]
            PLACED.remove(ob)
            bpy.data.objects.remove(ob, do_unlink=True)
        print("PLANTS DROPPED", sorted(bad))
        report = checks(sc)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = THEME / "Renders" / f"draft_blender_{stamp}.png"
    sc.camera = bpy.data.objects["CAM_Battle"]
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    tris = 0
    for ob in sc.objects:
        if ob.type == "MESH" and ob.visible_get():
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    bpy.ops.wm.save_mainfile()
    print("PLACED", len(PLACED), "VISIBLE TRIS", tris)
    print("CHECKS", json.dumps(report, ensure_ascii=False))
    print("RENDER", path)


if __name__ == "__main__":
    main()
