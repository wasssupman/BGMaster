"""SkyIsland mobile set for the dreamsquad client (user 2026-12-03: "모바일 최적화 진행해", "중요한건 현재의 퀄리티를
최대한 유지하는방향에서 탐색해"). Only geometry the game camera cannot resolve is removed.

    /Applications/Blender.app/Contents/MacOS/Blender -b ArtSource/SkyIsland/SkyIsland.blend \
        --python ArtSource/SkyIsland/Source/sky_mobile.py -- [card_tol_px] [max_dev_mm]

Runs on the saved blend in a background process and does not save it. Writes one FBX per asset to
ArtSource/SkyIsland/Export/Mobile (same object, mesh and material names as sky_export.py, so the game's prefab
references hold) and Export/Mobile/report.json.

Budget: the closest game camera (map battle shot, 55 deg, FOV 22, 4:3 .. 21:9) sees the island from about 33 m; on a
1440-line phone that is about 112 px per metre, so 0.5 px is about 4.5 mm.
 * Leaf, grass and fern cards are flat n-gons cut to traced painting outlines (about 135 outline points each). Each
   outline is simplified (Douglas-Peucker) in the atlas' pixel space with card_tol_px (default 1.5 atlas px, a few mm
   on the card); a card is kept as it was if the simplified outline would self-intersect. Positions, uvs, the
   'Sway' colours and the volume normals of the kept points do not change.
 * Bark, sculptures and other solid parts: collapse decimation, the lowest ratio whose 99th-percentile deviation
   from the original surface stays under max_dev_mm (default 4 mm), whose worst point stays under 3x that, and whose
   shading normal (interpolated, at the nearest point) turns at most 6 degrees for 95 % and 12 degrees for 99 % of the
   original points: the cel bands cut N.L, so a turned normal moves a band edge even where the shape holds
   (2026-12-03: at 1/5 the sculptures' bands broke into facets in the game render).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

THEME = Path(bpy.data.filepath).resolve().parent
OUT = THEME / "Export" / "Mobile"
WORLD_MESHES = ["TER_Island_Main", "TER_Terrace", "TER_Island_Neighbour", "SM_SI_TerraceWall"]
CARD_MATS = {"M_SI_Foliage"}
SOLID_DECIMATE = {"M_SI_OldTreeBark", "M_SI_Tree_SmallBark", "M_SI_Tree_RedBark", "M_SI_SculptureA_Ring",
                  "M_SI_SculptureB_Cradle"}
RATIOS = [0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CARD_TOL = float(argv[0]) if len(argv) > 0 else 1.5
MAX_DEV = (float(argv[1]) if len(argv) > 1 else 4.0) / 1000.0


def export(ob, path):
    bpy.ops.object.select_all(action="DESELECT")
    ob.hide_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(
        filepath=str(path), use_selection=True, object_types={"MESH"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="OFF", use_tspace=False,
        colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP", embed_textures=False,
        use_custom_props=False, use_triangles=True)


def tris(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


# ------------------------------------------------------------------ cards
def _dp(pts, idx, tol):
    """Douglas-Peucker on an open chain of 2D points; returns the kept indices (ends included)."""
    if len(idx) < 3:
        return list(idx)
    a, b = pts[idx[0]], pts[idx[-1]]
    ab = b - a
    L = ab.length
    best, far = -1.0, None
    for k in idx[1:-1]:
        p = pts[k]
        d = abs(ab.x * (p.y - a.y) - ab.y * (p.x - a.x)) / L if L > 1e-9 else (p - a).length
        if d > best:
            best, far = d, k
    if best <= tol:
        return [idx[0], idx[-1]]
    m = idx.index(far)
    left = _dp(pts, idx[:m + 1], tol)
    right = _dp(pts, idx[m:], tol)
    return left[:-1] + right


def _segments_cross(p1, p2, p3, p4):
    def orient(a, b, c):
        return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
    d1, d2 = orient(p3, p4, p1), orient(p3, p4, p2)
    d3, d4 = orient(p1, p2, p3), orient(p1, p2, p4)
    return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0)


def _simple(poly):
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        for j in range(i + 2, n):
            if (j + 1) % n == i:
                continue
            if _segments_cross(a, b, poly[j], poly[(j + 1) % n]):
                return False
    return True


def simplify_cards(ob, atlas):
    """Dissolve outline points of every card n-gon (foliage material) that the outline does not need."""
    me = ob.data
    card_slots = {i for i, m in enumerate(me.materials) if m and m.name in CARD_MATS}
    if not card_slots:
        return None
    # remember the volume normals per point (cards were set from per-vertex normals)
    normals = [Vector() for _ in me.vertices]
    for li, loop in enumerate(me.loops):
        normals[loop.vertex_index] += Vector(me.corner_normals[li].vector)
    has_custom = me.has_custom_normals
    bm = bmesh.new()
    bm.from_mesh(me)
    nl = bm.verts.layers.float_vector.new("mob_normal")
    for v in bm.verts:
        v[nl] = normals[v.index].normalized() if normals[v.index].length > 0 else Vector((0, 0, 1))
    uvl = bm.loops.layers.uv.active
    W, H = atlas
    dissolve, kept_faces, fallback, worst_mm, before_pts, after_pts = [], 0, 0, 0.0, 0, 0
    for f in bm.faces:
        if f.material_index not in card_slots or len(f.verts) < 8:
            continue
        loops = list(f.loops)
        pts = [Vector((l[uvl].uv.x * W, l[uvl].uv.y * H)) for l in loops]
        n = len(pts)
        # world metres per atlas pixel on this card (from its longest uv span)
        i0 = max(range(n), key=lambda k: (pts[k] - pts[0]).length)
        span_px = (pts[i0] - pts[0]).length
        span_m = (loops[i0].vert.co - loops[0].vert.co).length
        m_per_px = span_m / span_px if span_px > 1e-6 else 0.0
        # anchors: point 0 and the farthest point; DP each chain of the closed outline
        chain1 = list(range(0, i0 + 1))
        chain2 = list(range(i0, n)) + [0]
        keep = set(_dp(pts, chain1, CARD_TOL)) | set(_dp(pts, chain2, CARD_TOL))
        order = [k for k in range(n) if k in keep]
        if len(order) < 3 or not _simple([pts[k] for k in order]):
            fallback += 1
            continue
        kept_faces += 1
        before_pts += n
        after_pts += len(order)
        worst_mm = max(worst_mm, CARD_TOL * m_per_px * 1000.0)
        for k in range(n):
            if k not in keep and len(loops[k].vert.link_faces) == 1:
                dissolve.append(loops[k].vert)
    bmesh.ops.dissolve_verts(bm, verts=list(set(dissolve)), use_face_split=False, use_boundary_tear=False)
    bm.to_mesh(me)
    bm.free()
    attr = me.attributes.get("mob_normal")
    if has_custom and attr is not None:
        vals = [Vector(a.vector) for a in attr.data]
        me.normals_split_custom_set_from_vertices(vals)
    if attr is not None:
        me.attributes.remove(me.attributes["mob_normal"])
    me.update()
    return dict(cards=kept_faces, kept_as_is=fallback, points_before=before_pts, points_after=after_pts,
                worst_mm=round(worst_mm, 2))


# ------------------------------------------------------------------ solids
def _deviation(tree, mesh, ref_pts, ref_normals):
    """99th-percentile and worst distance, 95th / 99th-percentile normal turn (degrees) at the nearest point."""
    mesh.calc_loop_triangles()
    vn = [Vector(v.normal) for v in mesh.vertices]
    cn = mesh.corner_normals
    d, ang = [], []
    for p, n in zip(ref_pts, ref_normals):
        loc, _fn, fi, dist = tree.find_nearest(p)
        if loc is None:
            continue
        d.append(dist)
        if n is None:
            continue
        tri = mesh.loop_triangles[fi]
        co = [mesh.vertices[k].co for k in tri.vertices]
        w = poly_3d_calc(co, loc)
        m = sum((Vector(cn[l].vector) * wk for l, wk in zip(tri.loops, w)), Vector())
        if m.length > 1e-6:
            ang.append(math.degrees(n.angle(m.normalized(), 0.0)))
    d.sort(); ang.sort()
    q = lambda a, f: a[min(len(a) - 1, int(len(a) * f))] if a else 0.0
    return q(d, 0.99), (d[-1] if d else 0.0), q(ang, 0.95), q(ang, 0.99)


def decimate_solids(ob):
    """Collapse-decimate the faces on SOLID_DECIMATE materials; keep the rest of the object as it is."""
    me = ob.data
    slots = {i for i, m in enumerate(me.materials) if m and m.name in SOLID_DECIMATE}
    if not slots:
        return None
    # split the solid part into its own object
    bpy.ops.object.select_all(action="DESELECT")
    tmp = ob.copy()
    tmp.data = me.copy()
    bpy.context.scene.collection.objects.link(tmp)
    bm = bmesh.new()
    bm.from_mesh(tmp.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in slots], context="FACES")
    bm.to_mesh(tmp.data)
    bm.free()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in slots], context="FACES")
    bm.to_mesh(me)
    bm.free()
    src = tmp.data
    before = tris(src)
    # reference points: vertices and face centres of the original solid part
    ref = [v.co.copy() for v in src.vertices]
    vnorm = [Vector() for _ in src.vertices]
    for li, loop in enumerate(src.loops):
        vnorm[loop.vertex_index] += Vector(src.corner_normals[li].vector)
    ref_n = [n.normalized() if n.length > 1e-6 else None for n in vnorm]
    chosen = None
    for r in RATIOS:
        trial = tmp.copy()
        trial.data = src.copy()
        bpy.context.scene.collection.objects.link(trial)
        mod = trial.modifiers.new("dec", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = r
        mod.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        ev = trial.evaluated_get(dg)
        em = bpy.data.meshes.new_from_object(ev)
        em.calc_loop_triangles()
        tree = BVHTree.FromPolygons([v.co for v in em.vertices], [t.vertices for t in em.loop_triangles])
        p99, worst, a95, a99 = _deviation(tree, em, ref, ref_n)
        bpy.data.objects.remove(trial, do_unlink=True)
        print(f"  {ob.name} ratio {r}: p99 {p99 * 1000:.1f} mm, worst {worst * 1000:.1f} mm, normal p95 {a95:.1f}, p99 {a99:.1f} deg")
        if p99 <= MAX_DEV and worst <= 3 * MAX_DEV and a95 <= 6.0 and a99 <= 12.0:
            chosen = (r, em, p99, worst, a95, a99)
            break
        bpy.data.meshes.remove(em)
    if chosen is None:
        bpy.data.objects.remove(tmp, do_unlink=True)
        # nothing passed: put the original solid part back unchanged
        merge = src
        info = dict(ratio=1.0, tris_before=before, tris_after=before, p99_mm=0, worst_mm=0)
    else:
        r, em, p99, worst, a95, a99 = chosen
        merge = em
        info = dict(ratio=r, tris_before=before, tris_after=tris(em), p99_mm=round(p99 * 1000, 2),
                    worst_mm=round(worst * 1000, 2), normal_p95_deg=round(a95, 1), normal_p99_deg=round(a99, 1))
        bpy.data.objects.remove(tmp, do_unlink=True)
    # join the (decimated) solid part back into the object, materials by name
    part = bpy.data.objects.new("mob_part", merge)
    bpy.context.scene.collection.objects.link(part)
    part.matrix_world = ob.matrix_world
    for i, m in enumerate(merge.materials):
        if m and m.name not in [x.name for x in me.materials if x]:
            me.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    part.select_set(True)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    return info


def signature(ob):
    """Content of an exported mesh, independent of Blender's per-export FBX object IDs (SkyIslandGame copies by it)."""
    import hashlib
    import numpy as np
    me = ob.data
    h = hashlib.sha256()
    h.update(ob.name.encode()); h.update(me.name.encode())
    h.update("|".join(m.name if m else "" for m in me.materials).encode())
    def arr(coll, attr, n, dtype=np.float32, rnd=5):
        a = np.empty(len(coll) * n, dtype)
        coll.foreach_get(attr, a)
        return np.round(a, rnd).tobytes() if dtype == np.float32 else a.tobytes()
    h.update(arr(me.vertices, "co", 3))
    h.update(arr(me.corner_normals, "vector", 3, rnd=4))
    h.update(arr(me.loops, "vertex_index", 1, np.int32))
    h.update(arr(me.polygons, "loop_total", 1, np.int32))
    h.update(arr(me.polygons, "material_index", 1, np.int32))
    for uv in me.uv_layers:
        h.update(uv.name.encode()); h.update(arr(uv.data, "uv", 2))
    for ca in me.color_attributes:
        h.update(ca.name.encode()); h.update(arr(ca.data, "color", 4, rnd=4))
    import numpy
    h.update(numpy.round(numpy.array(ob.matrix_world, dtype=numpy.float32), 5).tobytes())
    return h.hexdigest()


def main():
    vl = bpy.context.view_layer
    for lc in vl.layer_collection.children:
        if lc.name in ("AST_SkyIsland", "SCN_SkyIsland"):
            lc.exclude = False
    vl.update()
    for me in bpy.data.meshes:
        if "Mask" in me.color_attributes:
            me.color_attributes.remove(me.color_attributes["Mask"])
        if "Sway" in me.color_attributes:
            me.color_attributes.active_color_name = "Sway"
    OUT.mkdir(parents=True, exist_ok=True)
    atlas = bpy.data.images.load(str(THEME / "Textures" / "T_SI_Foliage.png"), check_existing=True).size[:]
    lib = [o for o in bpy.data.collections["AST_SkyIsland"].objects if o.type == "MESH"]
    for ob in lib:
        ob.location = (0, 0, 0)
        ob.rotation_euler = (0, 0, 0)
        ob.scale = (1, 1, 1)
    world = [bpy.data.objects[n] for n in WORLD_MESHES]
    vl.update()
    report = {"card_tol_px": CARD_TOL, "max_dev_mm": MAX_DEV * 1000, "assets": {}}
    total_before = total_after = 0
    sigs = []
    for ob in lib + world:
        if ob.name == "SM_SI_SkyBackdrop":
            continue
        if ob.data.users > 1:
            ob.data = ob.data.copy()
        mats_before = sorted(m.name for m in ob.data.materials if m)
        before = tris(ob.data)
        entry = {"tris_before": before}
        c = simplify_cards(ob, atlas)
        if c:
            entry["cards"] = c
        s = decimate_solids(ob)
        if s:
            entry["solid"] = s
        after = tris(ob.data)
        entry["tris_after"] = after
        assert sorted(m.name for m in ob.data.materials if m) == mats_before or s, ob.name
        report["assets"][ob.name] = entry
        total_before += before
        total_after += after
        export(ob, OUT / f"{ob.name}.fbx")
        sigs.append({"name": ob.name, "signature": signature(ob)})
    (OUT / "signatures.json").write_text(json.dumps({"meshes": sorted(sigs, key=lambda m: m["name"])}, indent=1))
    report["library_tris_before"] = total_before
    report["library_tris_after"] = total_after
    (OUT / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(f"MOBILE {total_before} -> {total_after} library triangles (one of each asset)")


main()
