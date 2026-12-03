"""SkyIsland docx step 02: battle terrain via Blender MCP.

Outline polygon -> constrained triangulation (floor, ~0.8 m triangles) -> inset/bevel lip -> cliff rings -> rock root,
planar UV (floor, 0..1 for the ground bake) + tiling cliff UV, 'Mask' colour attribute (R rim, G stone plaza, B worn
path). The visual terrain is separate from the battle area (HLP_BattleArea stays a logical helper).

Run in the live Blender via MCP:
    p = "/Users/sy/dev/BGMaster/ArtSource/SkyIsland/Source/sky_terrain_build.py"
    exec(open(p).read(), {"__name__": "__main__", "__file__": p})
"""
import importlib.util
import math
from pathlib import Path

import bmesh
import bpy

SRC = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


blk = _load("sky_blockout", SRC / "sky_blockout.py")         # structure constants (not run)
terrain = _load("sky_terrain", SRC / "sky_terrain.py")

MAIN_UV = (-14.0, -11.5, 34.0)          # x0, y0, size (m): the main floor maps to 0..1 for the 2048 px ground bake
PLAZA = dict(c=(-1.0, 0.2), r=(12.0, 7.6))
PATHS = [((-7.5, 5.0), (-10.2, 7.6)),   # plaza -> bridge landing
         ((8.4, -0.1), (10.9, -0.1)),   # plaza -> foot of the steps
         ((12.6, -0.1), (13.3, 4.3))]   # top of the steps -> old tree


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def seg_dist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def main_mask(x, y, z):
    dx, dy = x - PLAZA["c"][0], y - PLAZA["c"][1]
    th = math.atan2(dy, dx)
    wobble = 1 + 0.08 * math.sin(3 * th + 1.0) + 0.05 * math.sin(7 * th + 2.0) + 0.03 * math.sin(13 * th)
    q = math.hypot(dx / PLAZA["r"][0], dy / PLAZA["r"][1]) / wobble
    g = 1.0 - smoothstep(0.80, 1.06, q)
    # redo: the paving runs out to the bridge landing and the foot of the steps (concept), no separate earth path
    b = max(1.0 - smoothstep(0.6, 1.8, seg_dist((x, y), a, c)) for a, c in PATHS)
    return max(g, b), 0.0


def terrace_mask(x, y, z):
    b = 1.0 - smoothstep(0.5, 1.4, seg_dist((x, y), *PATHS[2]))
    ring = 1.0 - smoothstep(1.6, 2.6, math.hypot(x - blk.TREE[0], y - blk.TREE[1]))   # old paving round the tree
    return max(ring * 0.6, b * 0.8), 0.0


def new_obj(coll, name, bm, mats):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def drop_hidden_floor(bm, poly, inset=0.3):
    """Delete main-floor faces fully under the terrace (never seen; keeps the ground bake free of overlaps)."""
    inner = terrain.inset_poly(terrain.ccw(poly), inset)
    gone = [f for f in bm.faces if f.material_index == 0
            and all(terrain.point_in_poly((v.co.x, v.co.y), inner) for v in f.verts)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    return len(gone)


def main():
    sc = bpy.data.scenes["SkyIsland"]
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    coll = bpy.data.collections.get("TER_Terrain")
    if coll is None:
        coll = bpy.data.collections.new("TER_Terrain")
        sc.collection.children.link(coll)
    for ob in list(coll.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    ground, cliff = bpy.data.materials["BLK_Ground"], bpy.data.materials["BLK_Cliff"]

    # main island
    bm = bmesh.new()
    # polish 1: rounded rim (corner-cut outline, 0.6 m facets, a gentle ripple) instead of straight segments
    outer, centre = terrain.island_terrain(bm, blk.MAIN_OUTLINE, z_top=0.0, cliff=7.0, depth=22.0, seed=3, step=0.6,
                                           grid=0.6, smooth=3, ripple=0.18)
    hidden = drop_hidden_floor(bm, blk.TERRACE_OUTLINE)
    main = new_obj(coll, "TER_Island_Main", bm, [ground, cliff])
    terrain.write_uv_and_mask(main.data, outer, MAIN_UV, main_mask, centre=centre)

    # terrace (its plaza-facing wall becomes a stone-block retaining wall in step 04)
    bm = bmesh.new()
    t_outer = terrain.plateau_terrain(bm, blk.TERRACE_OUTLINE, blk.TERRACE_Z, -0.6, seed=4)
    terr = new_obj(coll, "TER_Terrace", bm, [ground, cliff])
    terrain.write_uv_and_mask(terr.data, t_outer, MAIN_UV, terrace_mask, centre=terrain.centroid(t_outer))

    # neighbour islet
    cx, cy = blk.ISLET["c"]
    islet = [(cx - 3.5, cy - 2.2), (cx + 1.5, cy - 3.2), (cx + 3.6, cy), (cx + 2, cy + 3), (cx - 3, cy + 2.8)]
    bm = bmesh.new()
    # polish 1: a shallow underside (the deep one hung into the top-left corner of the battle view as a big wedge)
    i_outer, i_c = terrain.island_terrain(bm, islet, z_top=blk.ISLET["z"], cliff=1.6, depth=3.4, step=0.6, seed=5,
                                          smooth=3, ripple=0.12)
    isl = new_obj(coll, "TER_Island_Neighbour", bm, [ground, cliff])
    terrain.write_uv_and_mask(isl.data, i_outer, (cx - 5, cy - 5, 2.2), lambda x, y, z: (0.0, 0.0), centre=i_c)  # grass repeats every 2.2 m

    # the blockout's grey terrain steps aside (kept in the file for reference)
    for name in ("BLK_Island_Main", "BLK_Terrace", "BLK_Island_Neighbour"):
        ob = bpy.data.objects.get(name)
        if ob:
            ob.hide_viewport = ob.hide_render = True

    for ob in (main, terr, isl):
        ob.data.calc_loop_triangles()
        print("TERRAIN", ob.name, "tris", len(ob.data.loop_triangles), "verts", len(ob.data.vertices))
    print("hidden floor faces dropped", hidden)
    bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
