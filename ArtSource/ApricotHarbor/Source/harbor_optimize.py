"""Shared-vertex optimisation of the Apricot Harbor FBX (headless Blender).

    blender -b --factory-startup --python ArtSource/ApricotHarbor/Source/harbor_optimize.py

Input : ArtSource/ApricotHarbor/Unoptimized/ApricotHarbor.fbx, .../Plaza/PlazaQuays.fbx (the original exports)
Output: Assets/Art/ApricotHarbor/ApricotHarbor.fbx, Assets/Art/ApricotHarbor/Plaza/PlazaQuays.fbx

Unity duplicates a vertex wherever its normal or uv differs. Every harbor face is flat-shaded with its own planar
uv, so the original meshes carried ~2.8 GPU vertices per geometric vertex. Per mesh (water is left as it was:
HarborWater keeps per-face uvs and normals):
  1. weld coincident vertices, drop zero-area faces and zero-length edges. Faces that coincide with another face
     (double-sided sheets: sails, signs, awnings, each side with its own swatch) are kept out of the weld,
     otherwise BMesh would merge the pair into one face and the back side would disappear;
  2. ONE uv per (connected part, palette cell): a point inside the cell whose offset is the swatch phase.
     HarborCel (_PaletteCells on) paints the cell by projection and rebuilds facets from derivatives
     (Assets/Art/ApricotHarbor/HarborSurface.hlsl);
  3. planar dissolve: coplanar faces of one part and cell merge (sliver fans, subdivided walls, ...). BMesh can
     lose surface when a merged region is not a simple polygon (the stone bridge arches lost 17 m2), so every
     object is dissolved on a copy and keeps the result only if its surface area is unchanged;
  4. every face smooth, no sharp edge -> shared vertices; re-triangulate (beauty).
Nothing visible is removed: silhouettes, bevels and thin parts (rails, wires) keep their geometry.
Export repeats the original settings (Y up, -Z forward, FBX_SCALE_UNITS: unit scale 100 in the header), and the result is
checked against the original: same global axes, node transforms and per-object bounds.
"""
import bpy, bmesh, math, os, random, sys

sys.path.append(os.path.join(os.path.dirname(bpy.app.binary_path), "..", "Resources",
                             "%d.%d" % bpy.app.version[:2], "scripts", "addons_core"))
from io_scene_fbx import parse_fbx  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
JOBS = [
    ("ArtSource/ApricotHarbor/Unoptimized/ApricotHarbor.fbx", "Assets/Art/ApricotHarbor/ApricotHarbor.fbx"),
    ("ArtSource/ApricotHarbor/Unoptimized/Plaza/PlazaQuays.fbx", "Assets/Art/ApricotHarbor/Plaza/PlazaQuays.fbx"),
]
GRID = (8, 4)
PHASE_MARGIN = 0.06          # HarborSurface.hlsl HARBOR_PHASE_MARGIN
PLANAR_ANGLE = math.radians(0.5)
WATER = ("canal", "water")   # HarborWater objects stay untouched


def gpu_vertex_count(me):
    """Vertices Unity will create: unique (vertex, normal, uv) corners."""
    uv = me.uv_layers.active.data if me.uv_layers.active else None
    cn = me.corner_normals
    return len({(l.vertex_index, tuple(round(c, 4) for c in cn[l.index].vector),
                 tuple(round(c, 5) for c in uv[l.index].uv) if uv else 0) for l in me.loops})


def parts(bm):
    """Connected face groups (through shared vertices)."""
    seen, out = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, group = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            group.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h not in seen:
                        seen.add(h)
                        stack.append(h)
        out.append(group)
    return out


def optimise(ob):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    pos = lambda f: tuple(sorted((round(v.co.x, 5), round(v.co.y, 5), round(v.co.z, 5)) for v in f.verts))
    same = {}
    for f in bm.faces:
        same.setdefault(pos(f), []).append(f)
    sheets = {v for g in same.values() if len(g) > 1 for f in g for v in f.verts}
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v not in sheets], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    rng = random.Random(ob.name)
    for group in parts(bm):
        by_cell = {}
        for f in group:
            cu = sum(l[uv].uv.x for l in f.loops) / len(f.loops)
            cv = sum(l[uv].uv.y for l in f.loops) / len(f.loops)
            cell = (min(GRID[0] - 1, max(0, int(cu * GRID[0]))), min(GRID[1] - 1, max(0, int(cv * GRID[1]))))
            by_cell.setdefault(cell, []).append(f)
        for (cx, cy), faces in by_cell.items():
            inner = 1.0 - 2.0 * PHASE_MARGIN
            point = ((cx + PHASE_MARGIN + rng.random() * inner) / GRID[0], (cy + PHASE_MARGIN + rng.random() * inner) / GRID[1])
            for f in faces:
                for l in f.loops:
                    l[uv].uv = point
    # same part + same cell = same uv: the UV delimit keeps colour boundaries, everything else coplanar merges
    area = sum(f.calc_area() for f in bm.faces)
    trial = bm.copy()
    bmesh.ops.dissolve_limit(trial, angle_limit=PLANAR_ANGLE, use_dissolve_boundaries=False,
                             verts=list(trial.verts), edges=list(trial.edges), delimit={"UV", "MATERIAL"})
    bmesh.ops.triangulate(trial, faces=list(trial.faces), quad_method="BEAUTY", ngon_method="BEAUTY")
    if abs(sum(f.calc_area() for f in trial.faces) - area) <= 5e-4 * max(area, 1.0):
        bm.free()
        bm = trial
    else:
        trial.free()
        print(f"  {ob.name}: planar dissolve would lose surface, kept the original faces")
        bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method="BEAUTY", ngon_method="BEAUTY")
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = True
    bm.to_mesh(me)
    bm.free()
    for name in ("custom_normal", "sharp_edge", "sharp_face"):  # the imported per-face normals would split again
        if name in me.attributes:
            me.attributes.remove(me.attributes[name])


def fbx_signature(path):
    """Global axes + every model's local transform, as written in the file."""
    root, _ = parse_fbx.parse(path)
    sig = {}
    for e in root.elems:
        if e.id == b"GlobalSettings":
            for p in e.elems:
                if p.id == b"Properties70":
                    for q in p.elems:
                        if q.props[0] in (b"UpAxis", b"UpAxisSign", b"FrontAxis", b"FrontAxisSign", b"CoordAxis",
                                          b"CoordAxisSign", b"UnitScaleFactor"):
                            sig[q.props[0].decode()] = tuple(q.props[4:])
        if e.id == b"Objects":
            for o in e.elems:
                if o.id == b"Model":
                    name = o.props[1].split(b"\x00")[0].decode()
                    for p in o.elems:
                        if p.id == b"Properties70":
                            for q in p.elems:
                                if q.props[0].startswith(b"Lcl"):
                                    sig[f"{name}.{q.props[0].decode()}"] = tuple(round(x, 4) for x in q.props[4:])
    return sig


def bounds():
    out = {}
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
            out[ob.name] = tuple(round(min(p[i] for p in pts), 3) for i in range(3)) + \
                tuple(round(max(p[i] for p in pts), 3) for i in range(3))
    return out


def areas():
    """Total surface per object: dropping or merging a face (e.g. one side of a sheet) shows up here."""
    return {ob.name: sum(p.area for p in ob.data.polygons) for ob in bpy.data.objects if ob.type == "MESH"}


def run(src, dst):
    src, dst = os.path.join(ROOT, src), os.path.join(ROOT, dst)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=src)  # custom normals kept: untouched meshes (water) export exactly as before
    before_bounds = bounds()
    before_area = areas()
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"]
    v0 = sum(gpu_vertex_count(ob.data) for ob in meshes)
    t0 = sum(len(p.vertices) - 2 for ob in meshes for p in ob.data.polygons)
    for ob in meshes:
        if any(w in ob.name.lower() for w in WATER):
            print(f"  keep {ob.name} (water)")
            continue
        optimise(ob)
    v1 = sum(gpu_vertex_count(ob.data) for ob in meshes)
    t1 = sum(len(p.vertices) - 2 for ob in meshes for p in ob.data.polygons)
    bpy.ops.export_scene.fbx(filepath=dst, use_selection=False, object_types={"MESH"}, mesh_smooth_type="OFF",
                             apply_scale_options="FBX_SCALE_UNITS",  # as the originals: unit scale in the header
                             use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=False)
    # verification against the original file
    a, b = fbx_signature(src), fbx_signature(dst)
    diff = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
    after_bounds = bounds()
    after_area = areas()
    lost = {k: (round(before_area[k], 3), round(after_area.get(k, 0), 3)) for k in before_area
            if abs(after_area.get(k, 0) - before_area[k]) > 1e-3 * max(1.0, before_area[k])}
    moved = {k: (before_bounds[k], after_bounds.get(k)) for k in before_bounds
             if after_bounds.get(k) is None or max(abs(x - y) for x, y in zip(before_bounds[k], after_bounds[k])) > 0.01}
    print(f"RESULT {os.path.basename(dst)}: gpu verts {v0} -> {v1} ({100 * (v1 - v0) / v0:+.1f}%), "
          f"tris {t0} -> {t1} ({100 * (t1 - t0) / t0:+.1f}%)")
    print(f"VERIFY {os.path.basename(dst)}: header/transform diffs={len(diff)} {list(diff.items())[:3]} | "
          f"objects moved >1cm={len(moved)} {list(moved.items())[:2]} | surface area changed={len(lost)} {list(lost.items())[:3]}")


for src, dst in JOBS:
    run(src, dst)
