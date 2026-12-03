"""SkyIsland docx step 04: procedural Blender assets on the shared materials.

Redone 2026-12-02 after the user's verdict on the first draft ("레퍼런스랑 퀄리티 비교하면 쓰레기 수준", "전면재개발해").
The first draft's rocks were lumpy random hulls, its bushes faceted blobs with a few cards. Now, matched to the concept:
- stone (blocks, posts, boulders, bridge slabs, steps, the terrace wall): convex parts with big flat faces, chipped
  corners and a chamfer on every edge (the chamfers catch the light as the concept's pale edge lines). Shared
  materials: M_SI_PropSide on the sides (u along the face, v down from the part's top, so the painted moss drips sit
  on the top edge), M_SI_PropTop on mossy tops (posts, boulders, the wall's crown), M_SI_Stone on bare tops
  (blocks, slabs, treads: the concept's blocks are pale stone on top).
- foliage (bushes, canopies, tufts): cards showing whole painted clumps, cut to the clump outline in geometry (the
  shared cel shader is opaque), all facing the fixed battle camera and layered back to front, so the camera sees the
  painting. Placements keep yaw 0 for them. Colour attribute 'Sway' (r weight, g phase, b flutter) for ThemeSway.

Every asset is one mesh in collection AST_SkyIsland, origin at its base centre (bridge slabs: their centre, the
pivot the countdown moves them about).

    p = "/Users/sy/dev/BGMaster/ArtSource/SkyIsland/Source/sky_assets.py"
    exec(open(p).read(), {"__name__": "__main__", "__file__": p})
"""
import importlib.util
import json
import math
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

SRC = Path(__file__).resolve().parent
THEME = SRC.parent
TO_CAM = Vector((0.0, -0.666, 0.746))          # from the scene toward CAM_Battle (42 deg pitch)
TILE = dict(side=2.0, top=1.5, stone=2.4, bark=1.2)
STONE = ["M_SI_PropSide", "M_SI_PropTop", "M_SI_Stone"]     # 0 side, 1 mossy top, 2 bare paving top
KEEP = {"SM_SI_SculptureA_Ring", "SM_SI_SculptureB_Cradle"}  # Tripo assets live in the same library


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


terrain = _load("sky_terrain", SRC / "sky_terrain.py")
CARDS = json.loads((THEME / "Textures" / "foliage_cards.json").read_text())


# --- materials --------------------------------------------------------------------------------------------------
def mat(name):
    """Placeholder by name; sky_materials.py gives every M_SI_* its real nodes."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if name == "M_SI_Glow":
        bsdf.inputs["Base Color"].default_value = (0.55, 1.0, 0.95, 1)
        bsdf.inputs["Emission Color"].default_value = (0.45, 1.0, 0.92, 1)
        bsdf.inputs["Emission Strength"].default_value = 2.0
    bsdf.inputs["Roughness"].default_value = 1.0
    return m


# --- helpers ----------------------------------------------------------------------------------------------------
def lib():
    c = bpy.data.collections.get("AST_SkyIsland")
    if c is None:
        c = bpy.data.collections.new("AST_SkyIsland")
        bpy.data.scenes["SkyIsland"].collection.children.link(c)
    return c


def mk(name, bm, mats, sway=None, coll=None):
    """Mesh object from bm; material slots compacted to the indices in use (the FBX check compares slots)."""
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.get(name)
    if me:
        bpy.data.meshes.remove(me)
    used = sorted({f.material_index for f in bm.faces})
    remap = {o: n for n, o in enumerate(used)}
    for f in bm.faces:
        f.material_index = remap[f.material_index]
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for i in used:
        me.materials.append(mat(mats[i]))
    if sway is not None:
        attr = me.color_attributes.new("Sway", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(sway):
            attr.data[i].color = c
    ob = bpy.data.objects.new(name, me)
    (coll or lib()).objects.link(ob)
    if coll is None:
        ob.location = (0, -60, 0)                  # the library sits off the island
    return ob


def apply_mods(ob):
    """Bake the object's modifiers into its mesh (custom normals kept), so linked placements share the result."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = new
    bpy.data.meshes.remove(old)
    new.name = ob.name
    return ob


def weighted(ob):
    """Smooth shading with face-area weighted normals: big faces stay flat, the rounded chamfers carry the turn
    (they catch the light as the concept's pale edge lines)."""
    for p in ob.data.polygons:
        p.use_smooth = True
    m = ob.modifiers.new("WN", "WEIGHTED_NORMAL")
    m.mode = "FACE_AREA"
    m.weight = 100
    m.keep_sharp = False
    return apply_mods(ob)


# --- stone ------------------------------------------------------------------------------------------------------
def stone_uv(bm, faces, rnd, top="moss", ztop=None):
    """Side faces: u along the face in 2 m repeats, v down from the part's top (moss drips on the top edge).
    Up faces: mossy top (1.5 m) or bare paving (2.4 m), planar."""
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    zt = ztop if ztop is not None else max(v.co.z for f in faces for v in f.verts)
    ou, ov = rnd.random(), rnd.random()
    for f in faces:
        n = f.normal
        if n.z > 0.62 and top is not None:
            f.material_index = 1 if top == "moss" else 2
            k = TILE["top"] if top == "moss" else TILE["stone"]
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x / k + ou, lp.vert.co.y / k + ov)
            continue
        f.material_index = 0
        t = Vector((-n.y, n.x, 0.0))
        t = t.normalized() if t.length > 1e-3 else Vector((1.0, 0.0, 0.0))
        for lp in f.loops:
            co = lp.vert.co
            lp[uv].uv = ((co.x * t.x + co.y * t.y) / TILE["side"] + ou, 0.995 - (zt - co.z) / TILE["side"])


def stone_part(bm, pts, rnd, bevel, top="moss", ztop=None, merge_deg=3.0, segs=3):
    """Convex stone part through pts: hull, near-coplanar faces merged, every edge rounded (`segs` bevel segments),
    materials and UVs."""
    before = set(bm.faces)
    vs = [bm.verts.new(p) for p in pts]
    hull = bmesh.ops.convex_hull(bm, input=vs, use_existing_faces=False)
    drop = list({g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
    if drop:
        bmesh.ops.delete(bm, geom=drop, context="VERTS")
    faces = [f for f in bm.faces if f not in before]
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(merge_deg), use_dissolve_boundaries=False,
                             verts=list({v for f in faces for v in f.verts}),
                             edges=list({e for f in faces for e in f.edges}))
    faces = [f for f in bm.faces if f not in before]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list({e for f in faces for e in f.edges}), offset=bevel, offset_type="OFFSET",
                        segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        faces = [f for f in bm.faces if f not in before]
    bm.normal_update()
    stone_uv(bm, faces, rnd, top, ztop)
    return faces


def block_pts(w, d, h, rnd, chips=2, chip=0.24, taper=0.06, jit=0.012, z0=0.0):
    """A hewn block: box corners, the top slightly narrower, `chips` top corners knocked off."""
    pts, tops = [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts.append(Vector((sx * w / 2, sy * d / 2, z0)))
            k = 1 - taper * rnd.uniform(0.3, 1.0)
            tops.append(Vector((sx * w / 2 * k, sy * d / 2 * k, z0 + h * rnd.uniform(0.97, 1.03))))
    chipped = rnd.sample(range(4), min(chips, 4))
    for i, c in enumerate(tops):
        if i in chipped:
            s = chip * min(w, d, h) * rnd.uniform(0.7, 1.4)
            pts += [c + Vector((-math.copysign(s, c.x), 0, 0)), c + Vector((0, -math.copysign(s, c.y), 0)),
                    c + Vector((0, 0, -s * rnd.uniform(0.8, 1.3)))]
        else:
            pts.append(c)
    size = max(w, d, h)
    return [p + Vector((rnd.uniform(-jit, jit), rnd.uniform(-jit, jit), rnd.uniform(-jit, jit))) * size for p in pts]


def boulder_pts(r, h, rnd):
    """A gem-like rock as in the concept: a few big facets, widest a little above the ground, a blunt peak."""
    pts = []
    for zf, rf, n in ((0.0, 0.80, rnd.randint(5, 6)), (0.36, 1.0, rnd.randint(5, 6)), (0.76, 0.56, rnd.randint(3, 4))):
        off = rnd.uniform(0, 2 * math.pi)
        for k in range(n):
            a = off + 2 * math.pi * k / n + rnd.uniform(-0.25, 0.25)
            rr = r * rf * rnd.uniform(0.86, 1.05)
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr * rnd.uniform(0.82, 1.0),
                               h * zf * rnd.uniform(0.9, 1.1))))
    pts.append(Vector((rnd.uniform(-0.15, 0.15) * r, rnd.uniform(-0.15, 0.15) * r, h)))
    return pts


def sink(bm, depth):
    for v in bm.verts:
        v.co.z -= depth


def block(name, w, d, h, seed, chips=2, top="moss"):
    rnd = random.Random(seed)
    bm = bmesh.new()
    stone_part(bm, block_pts(w, d, h, rnd, chips), rnd, bevel=min(w, d, h) * 0.085, top=top)
    sink(bm, 0.08)
    return weighted(mk(name, bm, STONE))


def boulder(name, r, h, seed):
    rnd = random.Random(seed)
    bm = bmesh.new()
    stone_part(bm, boulder_pts(r, h, rnd), rnd, bevel=min(r, h) * 0.05, top="moss", merge_deg=6.0, segs=2)
    sink(bm, h * 0.07)
    return weighted(mk(name, bm, STONE))


def post(name, w, h, seed, cap=None):
    """A standing stone post, the top knocked about; cap = (w, h) puts a wider slab on top (bridge landing)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    stone_part(bm, block_pts(w, w * rnd.uniform(0.88, 1.0), h, rnd, chips=3 if cap is None else 1, chip=0.3,
                             taper=0.08), rnd, bevel=w * 0.07, top="moss")
    if cap:
        cw, ch = cap
        stone_part(bm, block_pts(cw, cw * 0.94, ch, rnd, chips=2, chip=0.3, z0=h - 0.02), rnd, bevel=ch * 0.18,
                   top="moss")
    sink(bm, 0.1)
    return weighted(mk(name, bm, STONE))


def bridge_slab(name, seed=31):
    """Pivot at its centre (the countdown flies it in about that point)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    stone_part(bm, block_pts(1.2, 2.0, 0.5, rnd, chips=2, chip=0.35, taper=0.04, z0=-0.25), rnd, bevel=0.05,
               top="moss")
    return weighted(mk(name, bm, STONE))


def steps(name, width=2.6, depth=1.6, height=1.5, n=4, seed=33):
    """Front-bottom centre at the origin, rising toward +X (the top meets the terrace edge)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    run, rise = depth / n, height / n
    for k in range(n):
        x0, x1 = run * k, depth + 0.4
        top = rise * (k + 1)
        pts = block_pts(x1 - x0, width - 0.06 * k, top + 0.3, rnd, chips=1, chip=0.25, taper=0.0, z0=-0.3)
        pts = [p + Vector(((x0 + x1) / 2, 0, 0)) for p in pts]
        stone_part(bm, pts, rnd, bevel=0.06, top="stone", ztop=top + 0.25)
    return weighted(mk(name, bm, STONE))


def wall_blocks(bm, polyline, rnd, height=1.5, rows=2, depth=0.95, out=0.22, skip=None):
    """Big stacked blocks along a polyline (world XY), facing outward to the left of the walking direction."""
    rh = height / rows
    for (ax, ay), (bx, by) in zip(polyline, polyline[1:]):
        a, b = Vector((ax, ay, 0)), Vector((bx, by, 0))
        dvec = b - a
        length = dvec.length
        dvec.normalize()
        nrm = Vector((-dvec.y, dvec.x, 0))
        rot = Matrix.Rotation(math.atan2(dvec.y, dvec.x), 3, "Z")
        for r in range(rows):
            s = rnd.uniform(0.2, 0.7) if r % 2 else 0.0
            while s < length - 0.1:
                bl = min(rnd.uniform(1.0, 1.6), length - s)
                c = a + dvec * (s + bl / 2) + nrm * (out - 0.07 * r + rnd.uniform(-0.05, 0.05))
                s += bl
                if skip and skip(c):
                    continue
                z0 = rh * r - (0.25 if r == 0 else 0.02)
                h = rh + (0.25 if r == 0 else 0.0) + (rnd.uniform(0.05, 0.16) if r == rows - 1 else 0.02)
                pts = block_pts(bl - 0.05, depth, h, rnd, chips=rnd.choice((0, 1, 1, 2)), chip=0.22, taper=0.03,
                                z0=z0)
                pts = [rot @ p + Vector((c.x, c.y, 0)) for p in pts]
                # one top for the whole wall: the moss drips run along its crown, not along every course
                crown = "moss" if r == rows - 1 and rnd.random() < 0.4 else "stone"
                stone_part(bm, pts, rnd, bevel=0.06, top=crown, ztop=height + 0.12)


# --- wood and foliage (polish 1: fused fluted wood with its own baked bark, leaf masses of traced painted cards) ----
trees = _load("sky_trees", SRC / "sky_trees.py")


def poly_card(bm, uv, at, width, card, rnd, spin=0.0, face=None, anchor="centre", part=0):
    """One painted element (T_SI_Foliage atlas) as a flat card cut to its traced outline: `width` wide, centred on `at`
    (anchor 'base': its bottom-centre on `at`), facing `face` (default the battle camera). Returns the card's verts."""
    info = CARDS[card]
    poly = info["polys"][part]
    gx, gy = info["grid"]
    col, row = info["cell"]
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    u0, u1, v0, v1 = min(xs), max(xs), min(ys), max(ys)
    size = width / max(1e-4, u1 - u0)
    cu, cv = (u0 + u1) / 2, (v0 if anchor == "base" else (v0 + v1) / 2)
    nrm = (face or TO_CAM).normalized()
    q = nrm.to_track_quat("Z", "Y") @ Matrix.Rotation(rnd.uniform(-spin, spin), 4, "Z").to_quaternion()
    verts = [(bm.verts.new(at + q @ Vector(((u - cu) * size, (v - cv) * size, 0))), ((col + u) / gx, (row + v) / gy))
             for (u, v) in poly]
    try:
        f = bm.faces.new([v for v, _ in verts])
    except ValueError:
        return []
    for lp, (_, t) in zip(f.loops, verts):
        lp[uv].uv = t
    f.normal_update()
    if f.normal.dot(nrm) < 0:
        f.normal_flip()
    f.smooth = True
    return [v for v, _ in verts]


def leaf_card(bm, uv, at, width, card, rnd):
    return poly_card(bm, uv, at, width, card, rnd, spin=0.55)


def finish(name, bm, mats, normals, sway, coll=None):
    """mk() with the sway colours and per-vertex custom normals (leaf volumes, plants lit like the ground)."""
    bm.verts.index_update()
    verts = list(bm.verts)
    nlist = [tuple(normals.get(v, v.normal)) for v in verts]
    colors = [sway.get(v, (0.0, 0.0, 0.0, 1.0)) for v in verts]
    for f in bm.faces:
        f.smooth = True
    ob = mk(name, bm, mats, sway=colors, coll=coll)
    ob.data.normals_split_custom_set_from_vertices(nlist)
    return ob


def tree(name, trunk_h, trunk_r, blobs, palette, roots=(), seed=40, lean=(0.0, 0.0), wall=None, drop=1.3,
         voxel=0.04, tris=24000, px=2048, card_w=(1.2, 1.7), density=1.0, segs=24):
    """Fused fluted wood with its own baked bark (M_SI_<Key>Bark) + leaf masses over the blobs (M_SI_Foliage)."""
    rnd = random.Random(seed)
    key = name.replace("SM_SI_", "")
    parts = trees.wood_parts(rnd, trunk_h, trunk_r, blobs, lean, roots, wall, drop, segs=segs)
    src, fused = trees.fused_wood(key, parts, rnd, voxel, tris, lib, apply_mods, px=px)
    bm = bmesh.new()
    bm.from_mesh(fused.data)
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.active
    for f in bm.faces:
        f.material_index = 0
    bm.normal_update()
    normals = {v: v.normal.copy() for v in bm.verts}
    sway = {v: (0.0, 0.0, 0.0, 1.0) for v in bm.verts}
    first = len(bm.faces)
    for (cx, cy, cz, r) in blobs:
        trees.leaf_mass(bm, uv, leaf_card, Vector((cx, cy, cz)), (r * 1.05, r, r * 0.8), rnd, density=density,
                        card_w=card_w, palette=palette, under="leaves_deep", ground=cz - r * 1.5, sway_w=0.4,
                        normals=normals, sway=sway)
    bm.faces.ensure_lookup_table()
    for f in list(bm.faces)[first:]:
        f.material_index = 1
    for o in (src, fused):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    return finish(name, bm, [f"M_SI_{key}Bark", "M_SI_Foliage"], normals, sway)


def bush(name, w, palette, seed, h=None, card_w=(0.6, 0.8), density=1.4):
    """A rounded autumn bush sitting on the ground: a leaf mass over a flattened ellipsoid."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    normals, sway = {}, {}
    rz = (h or w * 0.62) / 2
    trees.leaf_mass(bm, uv, leaf_card, Vector((0, 0, rz * 0.95)), (w / 2, w * 0.4, rz), rnd, density=density,
                    card_w=card_w, palette=palette, under="leaves_deep", ground=0.0, sway_w=0.5, normals=normals,
                    sway=sway, flat_bottom=0.18)
    return finish(name, bm, ["M_SI_Foliage"], normals, sway)


PLANT_UP = Vector((0.0, -0.25, 1.0)).normalized()     # plants take the light like the ground they grow from


def plant(name, card, seed, h, n=3, spread=0.7):
    """A tuft / fern / flower clump: `n` crossing cards standing on the ground, the front one facing the camera."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    normals, sway = {}, {}
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))      # side cards first, the front card last
    for i in order:
        k = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        face = Matrix.Rotation(k * spread, 3, "Z") @ Vector((TO_CAM.x, TO_CAM.y, 0.35)).normalized()
        base = Vector((k * h * 0.22, abs(k) * h * 0.12, -0.03))
        w = h * rnd.uniform(0.85, 1.05) * (1.0 if k == 0 else 0.85)
        info = CARDS[card]["polys"][0]
        aspect = (max(p[0] for p in info) - min(p[0] for p in info)) / (max(p[1] for p in info) - min(p[1] for p in info))
        vs = poly_card(bm, uv, base, w * aspect, card, rnd, spin=0.08, face=face, anchor="base")
        ph = rnd.random()
        for v in vs:
            normals[v] = PLANT_UP
            sway[v] = (0.6 * min(1.0, max(0.0, v.co.z / h)), ph, 0.8, 1.0)
    return finish(name, bm, ["M_SI_Foliage"], normals, sway)


def fallen_leaves(name, seed, r=0.6):
    """Loose fallen maple leaves lying flat (each leaf its own card)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    normals = {}
    parts = len(CARDS["fallen_leaves"]["polys"])
    for i in range(7):
        a, d = rnd.uniform(0, 2 * math.pi), r * math.sqrt(rnd.random())
        at = Vector((math.cos(a) * d, math.sin(a) * d * 0.8, 0.015 + 0.004 * i))
        face = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 1.0)).normalized()
        vs = poly_card(bm, uv, at, rnd.uniform(0.2, 0.28), "fallen_leaves", rnd, spin=math.pi, face=face,
                       part=i % parts)
        for v in vs:
            normals[v] = Vector((0, 0, 1))
    return finish(name, bm, ["M_SI_Foliage"], normals, {})


def fallen_log(name, seed=50):
    """A mossy fallen trunk along X: fluted wood, bark along the log, moss on its upper side."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    ctrl = [(x, 0.1 * math.sin(x * 1.3), 0.4) for x in (-1.7, -0.85, 0.0, 0.85, 1.7)]
    trees.fluted(bm, uvl, ctrl, [0.42, 0.45, 0.44, 0.42, 0.38], rnd, segs=28, flutes=8, amp=0.07, twist=0.15,
                 tile=TILE["bark"])
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z > 0.62:
            f.material_index = 1
            for lp in f.loops:
                lp[uvl].uv = (lp.vert.co.x / 2.2, lp.vert.co.y / 2.2)
        else:
            f.material_index = 0
        f.smooth = True
    return mk(name, bm, ["M_SI_Bark", "M_SI_GrassTile"])


def float_rock(name, r, seed, palette=("leaves_yellow", "leaves_orange")):
    """A small floating island: grass top, cliff underside, a little autumn bush on top."""
    bm = bmesh.new()
    outline = [(-r, -r * 0.8), (r * 0.9, -r), (r * 1.1, r * 0.7), (-r * 0.6, r), (-r * 1.05, r * 0.2)]
    outer, c = terrain.island_terrain(bm, outline, z_top=0.0, lip=(0.18, 0.15), cliff=r * 0.9, depth=r * 2.6,
                                      step=max(0.4, r * 0.35), seed=seed, grid=max(0.4, r * 0.4), smooth=2)
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    rnd = random.Random(seed)
    normals, sway = {}, {}
    first_leaf = len(bm.faces)
    bw = r * 1.1
    trees.leaf_mass(bm, uv, leaf_card, Vector((c[0] + r * 0.1, c[1] + r * 0.2, bw * 0.3)), (bw / 2, bw * 0.4, bw * 0.32),
                    rnd, density=1.2, card_w=(0.45 * r, 0.6 * r), palette=list(palette), under="leaves_deep",
                    ground=0.0, normals=normals, sway=sway, flat_bottom=0.1)
    bm.faces.ensure_lookup_table()
    for f in list(bm.faces)[first_leaf:]:
        f.material_index = 2
    ob = finish(name, bm, ["M_SI_GrassTile", "M_SI_Cliff", "M_SI_Foliage"], normals, sway)
    me = ob.data
    keep = {}                                        # write_uv_and_mask rewrites every loop: keep the cards' UVs
    for p in me.polygons:
        if p.material_index == 2:
            keep[p.index] = [tuple(me.uv_layers.active.data[li].uv) for li in p.loop_indices]
    terrain.write_uv_and_mask(me, outer, (-5.0, -5.0, 2.2), lambda x, y, z: (0.0, 0.0), centre=c)
    me.color_attributes.remove(me.color_attributes["Mask"])
    for pi, uvs in keep.items():
        for li, t in zip(me.polygons[pi].loop_indices, uvs):
            me.uv_layers.active.data[li].uv = t
    me.color_attributes.active_color_name = "Sway"
    return ob


def glow_orb(name, r):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    bm.normal_update()
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x / r * 0.5 + 0.5, lp.vert.co.z / r * 0.5 + 0.5)
    return mk(name, bm, ["M_SI_Glow"])


# --- build -----------------------------------------------------------------------------------------------------------
Y, O, R, D = "leaves_yellow", "leaves_orange", "leaves_red", "leaves_deep"     # lit side -> shaded side


def build(only=None):
    """only: a set of asset names to rebuild (the rest stay as they are)."""
    want = (lambda n: True) if only is None else (lambda n: n in only)
    made = []

    def add(name, fn, *a, **kw):
        if want(name):
            made.append(fn(name, *a, **kw))
        elif bpy.data.objects.get(name):
            made.append(bpy.data.objects[name])

    add("SM_SI_Block_L", block, 2.2, 1.8, 1.75, 1)
    add("SM_SI_Block_M", block, 1.65, 1.4, 1.3, 2)
    add("SM_SI_Block_S", block, 1.1, 0.95, 0.8, 3, chips=1)
    add("SM_SI_Block_Flat", block, 1.9, 1.5, 0.65, 4)
    add("SM_SI_Boulder_L", boulder, 1.0, 1.45, 5)
    add("SM_SI_Boulder_M", boulder, 0.75, 1.08, 6)
    add("SM_SI_Boulder_S", boulder, 0.5, 0.7, 7)
    add("SM_SI_Post_Tall", post, 0.72, 2.3, 8)
    add("SM_SI_Post_Short", post, 0.7, 1.6, 9)
    add("SM_SI_LandingPillar", post, 0.58, 1.7, 32, cap=(0.8, 0.26))
    add("SM_SI_BridgeSlab", bridge_slab)
    add("SM_SI_Steps", steps)
    add("SM_SI_FloatRock_S", float_rock, 1.0, 11)
    add("SM_SI_FloatRock_M", float_rock, 1.6, 12)
    add("SM_SI_FloatRock_L", float_rock, 2.6, 13)
    # the landmark: buttress roots spilling over the terrace wall and down its face (concept), big maple masses
    face_x, top_z = trees.old_tree_wall()
    add("SM_SI_OldTree", tree, 4.6, 0.85,
        [(0.95, 1.2, 5.6, 3.2), (-0.4, -0.4, 4.6, 2.0), (-0.8, 2.6, 4.9, 2.4), (2.4, 0.3, 6.4, 2.6)],
        [Y, O, O, R], seed=41, lean=(0.3, 0.4), wall=(face_x, top_z), drop=1.3, segs=28,
        roots=[math.radians(a) for a in (160, 181, 202, 236, 274, 314, 22, 80, 126)],
        voxel=0.035, tris=30000, px=4096, card_w=(1.2, 1.6), density=1.1)
    add("SM_SI_Tree_Small", tree, 2.4, 0.28, [(0.0, 0.0, 3.4, 1.5), (0.6, 0.3, 2.9, 1.0)], [Y, Y, O], seed=42,
        lean=(0.2, 0.0), roots=[math.radians(a) for a in (20, 140, 250, 320)], voxel=0.02, tris=9000, px=1024,
        card_w=(0.7, 0.95), density=1.2, segs=18)
    add("SM_SI_Tree_Red", tree, 2.9, 0.32, [(0.0, 0.0, 3.9, 1.8), (-0.7, 0.4, 3.4, 1.1)], [O, O, R], seed=43,
        lean=(-0.2, 0.1), roots=[math.radians(a) for a in (35, 150, 235, 300)], voxel=0.02, tris=9000, px=1024,
        card_w=(0.75, 1.0), density=1.2, segs=18)
    add("SM_SI_Bush_Orange", bush, 1.5, [Y, O, O, R], 44)
    add("SM_SI_Bush_Red", bush, 1.3, [O, R, R], 45)
    add("SM_SI_Bush_Yellow", bush, 1.2, [Y, Y, O], 46)
    add("SM_SI_Bush_Big", bush, 2.1, [Y, O, R], 47, card_w=(0.7, 0.95))
    add("SM_SI_GrassTuft", plant, "grass_tuft", 48, 0.55)
    add("SM_SI_GrassTuft_Tall", plant, "grass_tuft", 49, 0.85)
    add("SM_SI_Fern", plant, "fern", 51, 0.8, n=3, spread=0.9)
    add("SM_SI_Flowers", plant, "flowers", 52, 0.42, n=2, spread=0.6)
    add("SM_SI_FallenLeaves", fallen_leaves, 53)
    add("SM_SI_FallenLog", fallen_log)
    add("SM_SI_GlowOrb", glow_orb, 0.42)
    add("SM_SI_GlowSeed", glow_orb, 0.26)
    names = {o.name for o in made} | KEEP
    for ob in list(lib().objects):                   # assets that no longer exist
        if ob.type == "MESH" and ob.name not in names:
            me = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if me.users == 0:
                bpy.data.meshes.remove(me)
    for i, ob in enumerate(made):
        ob.location = ((i % 8) * 6.0 - 21, -60 - (i // 8) * 6.0, 0)
    return made


def main(only=None):
    sc = bpy.data.scenes["SkyIsland"]
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    lc = bpy.context.view_layer.layer_collection.children.get("AST_SkyIsland")
    if lc:
        lc.exclude = False                           # bakes and Smart UV need the library in the view layer
    made = build(only)
    total = 0
    for ob in made:
        ob.data.calc_loop_triangles()
        n = len(ob.data.loop_triangles)
        total += n
        print(f"ASSET {ob.name} tris {n} dims {tuple(round(v, 2) for v in ob.dimensions)} mats {[m.name for m in ob.data.materials]}")
    print("ASSETS", len(made), "tris", total)
    if lc:
        lc.exclude = True
    bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main(globals().get("ONLY"))
