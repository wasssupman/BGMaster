"""CityDream: Tripo props into the scene (tripo-props.md "형태 만들기" 5 and the common post of "마무리"), theme-local.

Loaded by cd_scene.py: tripo_prop(lib, key, helpers) imports the prop's raw Tripo file from Tripo/raw/, joins it into
one mesh, turns its front to -Y, scales it to its scene size, puts the pivot at the base centre, shrinks and grades its
texture into Textures/T_CD_<Prop>.png, gives it the theme material M_CD_<Prop> and the vertex colour (0, 0, 0, 1).
Returns None when the raw file is not there (the scene then uses its Blender fallback or leaves the prop out).

The import and the colour grade are TrainPlatform's (tp_tripo_post._import / _grade, read-only reuse). The news boxes
and the bench are TrainPlatform's Tripo models (copied raw files; model ids in ../PRODUCTION.md), no new credits.
Sizes are the scene sizes: real size x 1.35 (cd_scene.PROP_SCALE), since the layout carries no scale.
"""
import importlib.util
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

THEME = Path(__file__).resolve().parents[1]
ROOT = THEME.parents[1]
RAW = THEME / "Tripo" / "raw"
TEX = THEME / "Textures"

_spec = importlib.util.spec_from_file_location("tp_tripo_post", ROOT / "ArtSource/TrainPlatform/Source/tp_tripo_post.py")
TPP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TPP)

PROPS = {
    # TrainPlatform's yellow news box (front on +X in Tripo's file: yaw -90); the blue one is its re-tint
    "NewsboxY": dict(name="SM_CD_NewsboxY", raw="newsbox_low.fbx", size=("z", 1.55), yaw=-90, tex=1024),
    "NewsboxB": dict(name="SM_CD_NewsboxB", raw="newsbox_low.fbx", size=("z", 1.55), yaw=-90, tex=1024,
                     recolor=dict(src=48, width=28, dst=212, sat=0.85, val=0.92)),
    "Bench": dict(name="SM_CD_Bench", raw="bench_low.fbx", size=("x", 2.45), yaw=0, tex=1024),
    # new for CityDream (Codex reference Refs/hydrant_ref.png, low-face branch)
    "Hydrant": dict(name="SM_CD_Hydrant", raw="hydrant_low.fbx", size=("z", 1.15), yaw=0, tex=512),
    # polish 1 (user 2026-12-10 "너무 저퀄"): the hero bus, the park tree and the street lamp from Tripo
    # (Codex references Refs/{bus,tree,lamp}_ref.png); yaw set after looking at each import (front/arm toward -X/-Y)
    # Tripo put the bus front on -Y (its left, door-free side on +X): yaw -90 puts the front on -X, that side on -Y
    "Bus": dict(name="SM_CD_BusTripo", raw="bus_low.fbx", size=("x", 12.0), yaw=-90, tex=1024, tris=7000,
                grade=dict(sat=0.55, contrast=1.15),        # Tripo painted the body lilac (the dusk reference): whiter
                # the empty bus is lit inside (concept): Tripo's dark navy glass pixels become a warm interior glow,
                # the frames and pillars stay; those faces go on the unlit material
                glass_warm=True,
                lit=dict(mat="M_CD_BusTripoLit", match=lambda r, g, b: b > r + 0.06 and b > g + 0.04 and 0.16 < max(r, g, b) < 0.5)),
    # Unity polish 1 (161713): lime and 9.7 m wide, it covered the park and the bench: smaller, deeper green
    "Tree": dict(name="SM_CD_TreeTripo", raw="tree_low.fbx", size=("z", 7.2), yaw=0, tex=1024, tris=3000,
                 grade=dict(sat=0.8, mul=(0.58, 0.66, 0.60))),
    # the crook arm came out on +Y: yaw 180 turns it over the road (-Y)
    "Lamp": dict(name="SM_CD_LampTripo", raw="lamp_low.fbx", size=("z", 6.2), yaw=180, tex=512, tris=1200,
                 # the frosted globe glows: its faces on their own unlit material (CityDreamBuilder.LitMaterials)
                 lit=dict(mat="M_CD_LampTripoLit", match=lambda r, g, b: r > 0.72 and g > 0.62 and b > 0.42 and r - b < 0.4)),
}


# polish 2 (user "너무 자글자글"): TrainPlatform's grade sharpens Tripo's soft paint (sharpen .8); in this soft dusk it
# added crunchy texel noise: no sharpening here
for _cfg in PROPS.values():
    _cfg["grade"] = {"sharpen": 0.0, **_cfg.get("grade", {})}


def tri_count(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def glass_faces(me, src):
    """Faces of Tripo's dark navy glass: facing sideways (sides, front, back), at window height (40-85 % of the
    height), their centre texel navy in Tripo's own texture. Wheels, skirt and underside are also navy: excluded."""
    import numpy as np
    sw, sh = src.size
    o = np.array(src.pixels[:], dtype=np.float32).reshape(sh, sw, 4)
    H = max(v.co.z for v in me.vertices)
    uvl = me.uv_layers.active.data
    out = []
    for p in me.polygons:
        if abs(p.normal.z) > 0.55 or not (0.40 * H < p.center.z < 0.85 * H):
            continue
        u = sum(uvl[i].uv[0] for i in p.loop_indices) / p.loop_total
        v = sum(uvl[i].uv[1] for i in p.loop_indices) / p.loop_total
        r, g, b, _ = o[int(v * sh) % sh, int(u * sw) % sw]
        if b > r + 0.06 and b > g + 0.04 and 0.16 < max(r, g, b) < 0.5:
            out.append(p)
    return out


def warm_glass(img, src, me, faces):
    """Within the UV area of the glass faces, Tripo's navy glass texels become a warm amber interior glow keeping the
    painted value variation (colour correction of the Tripo texture; frames and pillars keep their colour)."""
    import numpy as np
    w, h = img.size
    sw, sh = src.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    o = np.array(src.pixels[:], dtype=np.float32).reshape(sh, sw, 4)
    if (sw, sh) != (w, h):
        o = o[(np.arange(h) * sh // h)][:, (np.arange(w) * sw // w)]
    area = np.zeros((h, w), bool)
    uvl = me.uv_layers.active.data
    for p in faces:
        us = [uvl[i].uv[0] for i in p.loop_indices]
        vs = [uvl[i].uv[1] for i in p.loop_indices]
        x0, x1 = int(min(us) * w) - 1, int(max(us) * w) + 2
        y0, y1 = int(min(vs) * h) - 1, int(max(vs) * h) + 2
        area[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = True
    r, g, b = o[..., 0], o[..., 1], o[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    m = area & (b > r + 0.06) & (b > g + 0.04) & (mx > 0.16) & (mx < 0.5)
    t = np.clip((mx - 0.16) / 0.34, 0, 1)
    # Unity polish 1 (161713): a flat bright amber blew out under the bloom; a deeper amber with more value range
    amber = np.stack([0.62 + 0.30 * t, 0.36 + 0.26 * t, 0.16 + 0.14 * t], -1)
    a[..., :3] = np.where(m[..., None], amber, a[..., :3])
    img.pixels.foreach_set(a.ravel())
    print(f"WARM GLASS: {int(m.sum())} texels in {len(faces)} faces")


def tripo_prop(lib, key, helpers):
    cfg = PROPS[key]
    path = RAW / cfg["raw"]
    if not path.exists():
        return None
    MATS, material, set_vcol = helpers["MATS"], helpers["material"], helpers["set_vcol"]
    ob = TPP._import(path)
    tex_img = None
    for m in ob.data.materials:
        if m and m.use_nodes:
            n = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image), None)
            if n:
                tex_img = n.image
                break
    raw_tris = tri_count(ob.data)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    lib.objects.link(ob)
    old = bpy.data.objects.get(cfg["name"])
    if old is not None and old != ob:
        bpy.data.objects.remove(old, do_unlink=True)
    ob.name = cfg["name"]
    me = ob.data
    me.transform(Matrix.Rotation(math.radians(cfg["yaw"]), 4, "Z"))
    ax, size = cfg["size"]
    i = "xyz".index(ax)
    cs = [v.co[i] for v in me.vertices]
    me.transform(Matrix.Scale(size / (max(cs) - min(cs)), 4))
    xs, ys, zs = ([v.co[k] for v in me.vertices] for k in range(3))
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005 * size)
    bm.to_mesh(me)
    bm.free()
    if me.has_custom_normals:
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    # CD_FULL_TRIPO=1: skip the budget reduction (a comparison build, 2026-12-11 "정점제한때문에 퀄이떨어져보이나")
    if cfg.get("tris") and tri_count(me) > cfg["tris"] and not os.environ.get("CD_FULL_TRIPO"):          # budget (CLAUDE.md §2): collapse, keeps the UVs
        mod = ob.modifiers.new("Reduce", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = cfg["tris"] / tri_count(me)
        mod.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        new_me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear()
        ob.data = new_me
        bpy.data.meshes.remove(me)
        me = new_me
    for p in me.polygons:
        p.use_smooth = True
    # polish 2: the decimated tree showed hard facets at 50 deg; leaves shade smooth (soft cel bands)
    me.set_sharp_from_angle(angle=math.radians(180 if key == "Tree" else 50))
    old_me = bpy.data.meshes.get(cfg["name"])
    if old_me is not None and old_me != me and old_me.users == 0:
        bpy.data.meshes.remove(old_me)
    me.name = cfg["name"]
    prop = cfg["name"][len("SM_CD_"):]
    tex_name = f"T_CD_{prop}.png"
    # The graded texture is kept once made (2026-12-11): rebuilding regraded it through TrainPlatform's grade, which
    # changed after these were approved and deployed (and did not reproduce them exactly), so a scene rebuild greyed
    # five props. CD_REGRADE_TRIPO=1 grades them again on purpose.
    if tex_img is not None and (TEX / tex_name).exists() and not os.environ.get("CD_REGRADE_TRIPO"):
        tex_img_keep = None
    else:
        tex_img_keep = tex_img
    if tex_img_keep is not None:
        img = tex_img.copy()
        img.scale(cfg["tex"], cfg["tex"])
        TPP._grade(img, cfg)
        if cfg.get("glass_warm"):
            glass = glass_faces(me, tex_img)
            warm_glass(img, tex_img, me, glass)
        img.filepath_raw = str(TEX / tex_name)
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)
        old_img = bpy.data.images.get(tex_name)
        if old_img is not None:
            old_img.reload()
    mat_name = f"M_CD_{prop}"
    MATS[mat_name] = ((0.6, 0.6, 0.6), tex_name, None)
    tripo_mats = [m for m in me.materials if m]
    me.materials.clear()
    me.materials.append(material(mat_name))
    for p in me.polygons:
        p.material_index = 0
    for m in tripo_mats:
        if m.users == 0:
            bpy.data.materials.remove(m)
    if cfg.get("glass_warm") and tex_img is not None:            # the glass faces glow (unlit), nothing else
        MATS[cfg["lit"]["mat"]] = ((1.0, 0.75, 0.4), tex_name, None)
        me.materials.append(material(cfg["lit"]["mat"]))
        k = len(me.materials) - 1
        for p in glass_faces(me, tex_img):
            p.material_index = k
    elif cfg.get("lit") and tex_img is not None:
        TPP._split_lit(me, tex_img, cfg["lit"], tex_name, MATS, material)
    set_vcol(ob)
    print(f"TRIPO {key}: {cfg['raw']} tris {raw_tris} -> {tri_count(me)}, "
          f"dims {tuple(round(max(v.co[k] for v in me.vertices) - min(v.co[k] for v in me.vertices), 2) for k in range(3))}, tex {tex_name}")
    return ob
