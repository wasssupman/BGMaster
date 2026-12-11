"""TrainPlatform: Tripo props into the scene (tripo-props.md, "형태 만들기" 5 and the common post of "마무리").

Loaded by tp_scene.py: tripo_prop(lib, key, helpers) imports the prop's raw Tripo file from Tripo/raw/, joins it into
one mesh, turns its front to -Y, scales it to its scene size, puts the pivot at the base centre, optionally reduces it
in Blender (collapse, keeps the UVs), shrinks and grades its texture into Textures/T_TP_<Prop>.png, gives it the theme
material M_TP_<Prop> and the vertex colour (0, 0, 0, 1). Returns None when the raw file is not there, so the scene
falls back to the Blender-built prop.

Which version a prop uses: PROPS[key]["use"] names one of its variants; VARIANT_OVERRIDE (set by the caller) wins.
"""
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

THEME = Path(__file__).resolve().parents[1]
RAW = THEME / "Tripo" / "raw"
TEX = THEME / "Textures"

# key: asset name, size = (axis, metres) in the scene (props are drawn 1.8x real size, PROP_SCALE in tp_scene.py),
# yaw (deg) turning the face Tripo made toward -Y, texture px, colour grade, and the variants:
#   raw file, tris = Blender collapse target (None keeps Tripo's mesh)
PROPS = {
    # Tripo put the fronts of the cabinet, the news box and the payphone on +X: yaw -90 turns them to -Y.
    # first test (tripo-props.md "첫 시험"): low = low-face branch (quad FBX); high_blender / high_tripo = the
    # high-face GLB finished to the low branch's triangle count in Blender (collapse) or by Tripo (Smart Low Poly)
    # polish (user 2026-12-08 "1 진행"): Tripo's soft hose window gets Codex's painted one (Textures/src/hose_window.png)
    # as a disc where Tripo painted the beige hose on the front
    # 2026-12-11 unity pass: the loudest prop (chroma 64 after the 0.85 default, target ~50): a deeper, quieter red
    "FireCabinet": dict(name="SM_TP_FireCabinet", size=("z", 2.05), yaw=-90, tex=1024, use="low", grade=dict(sat=0.65),
                        decal=dict(mat="M_TP_HoseWindow", tex="T_TP_HoseWindow.png", grow=1.12,
                                   match=lambda r, g, b: r > 0.45 and g > 0.36 and b > 0.22 and r - g < 0.25
                                   and g - b < 0.32),
                        variants={"low": dict(raw="firecabinet_low.fbx", tris=None),
                                  "high_blender": dict(raw="firecabinet_high.glb", tris=3440),
                                  "high_tripo": dict(raw="firecabinet_slp.glb", tris=None)}),
    "Bench": dict(name="SM_TP_Bench", size=("x", 3.3), yaw=0, tex=1024, use="low",
                  variants={"low": dict(raw="bench_low.fbx", tris=None),
                            "high_blender": dict(raw="bench_high.glb", tris=3030),
                            "high_tripo": dict(raw="bench_slp.glb", tris=None)}),
    # Tripo painted the page edges pale and soft: more contrast so the stacked pages and the string read
    "Bundle": dict(name="SM_TP_Bundle", size=("x", 0.72), yaw=0, tex=512, use="low",
                   grade=dict(contrast=1.9, gamma=1.15),
                   variants={"low": dict(raw="bundle_low.fbx", tris=None)}),
    "NewsboxY": dict(name="SM_TP_NewsboxY", size=("z", 1.98), yaw=-90, tex=1024, use="low",
                     variants={"low": dict(raw="newsbox_low.fbx", tris=None)}),
    # the blue box is the yellow one re-tinted (one Tripo model, two textures)
    "NewsboxB": dict(name="SM_TP_NewsboxB", size=("z", 1.98), yaw=-90, tex=1024, use="low",
                     recolor=dict(src=48, width=28, dst=212, sat=0.85, val=0.92),
                     variants={"low": dict(raw="newsbox_low.fbx", tris=None)}),
    # polish (user 2026-12-08 "2 진행"): the elevated-railway column and the hanging lantern from Tripo. Tripo put the
    # column's lantern arm on +Y (yaw -90 turns it to +X, toward the battle area); the lantern hangs from its top
    "Column": dict(name="SM_TP_Column", size=("z", 7.2), yaw=-90, tex=1024, use="low",
                   variants={"low": dict(raw="column_low.fbx", tris=None)}),
    "Lantern": dict(name="SM_TP_Lantern", size=("z", 1.55), yaw=0, tex=512, use="low", pivot="top",
                    # the amber glass on its own material, made unlit in Unity (TrainPlatformBuilder.LitMaterials)
                    lit=dict(mat="M_TP_LanternLit",
                             match=lambda r, g, b: r > 0.6 and g > 0.38 and b < 0.45 and r - b > 0.3),
                    variants={"low": dict(raw="lantern_low.fbx", tris=None)}),
    "Payphone": dict(name="SM_TP_Payphone", size=("z", 3.0), yaw=-90, tex=1024, use="low",
                     variants={"low": dict(raw="payphone_low.fbx", tris=None)}),
    "Basket": dict(name="SM_TP_Basket", size=("z", 1.5), yaw=0, tex=512, use="low",
                   variants={"low": dict(raw="basket_low.fbx", tris=None)}),
}
VARIANT_OVERRIDE = {}
# Tripo's textures come out soft and pale next to the painted sheets (Unity capture 20261208-104254): every Tripo
# texture gets more contrast and saturation and an unsharp mask; a prop's own "grade" overrides these keys
# 2026-12-11 (user "스타일과 톤이 통일감있다고 보이나" -> "ㄱㄱㄱㄱ"): after the floor was painted, the props read as pure
# primaries floating on a grey floor (red cabinet chroma 76 vs the concept's 44, floor 8 vs 32): saturation 1.2 -> 0.85
DEFAULT_GRADE = dict(contrast=1.3, sat=0.85, sharpen=0.8)


def tri_count(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def _import(path):
    before = set(bpy.data.objects)
    if path.suffix.lower() == ".glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        bpy.ops.import_scene.fbx(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    # bake every mesh's world transform, then drop the empties/armatures
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    assert meshes, f"no mesh in {path.name}"
    if len(meshes) > 1:                                   # parts -> one mesh
        with bpy.context.temp_override(active_object=meshes[0], selected_editable_objects=meshes,
                                       selected_objects=meshes):
            bpy.ops.object.join()
    return meshes[0]


def _grade(img, cfg):
    px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
    rgb = px[:, :3]
    rc = cfg.get("recolor")
    if rc:
        mx, mn = rgb.max(1), rgb.min(1)
        d = np.maximum(mx - mn, 1e-6)
        r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
        h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60.0
        s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
        dist = np.abs((h - rc["src"] + 180) % 360 - 180)
        w = np.clip(1 - (dist - rc["width"]) / 12.0, 0, 1) * np.clip((s - 0.12) / 0.1, 0, 1)
        nh = rc["dst"] / 360.0
        # HSV -> RGB for the one new hue (vectorised over saturation and value)
        sv, vv = np.clip(s * rc["sat"], 0, 1), np.clip(mx * rc["val"], 0, 1)
        hi = nh * 6.0
        i = int(hi) % 6
        f = hi - int(hi)
        p, q, t = vv * (1 - sv), vv * (1 - sv * f), vv * (1 - sv * (1 - f))
        new = np.stack([(vv, t, p), (q, vv, p), (p, vv, t), (p, q, vv), (t, p, vv), (vv, p, q)][i], 1)
        rgb[:] = rgb * (1 - w[:, None]) + new * w[:, None]
    g = {**DEFAULT_GRADE, **cfg.get("grade", {})}
    if g:
        luma = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
        rgb[:] = luma[:, None] + (rgb - luma[:, None]) * g.get("sat", 1.0)
        rgb[:] = rgb * np.array(g.get("mul", (1, 1, 1)), np.float32)
        if "contrast" in g:                               # around the texture's mean grey
            m = float((rgb @ np.array([0.3, 0.59, 0.11], np.float32)).mean())
            rgb[:] = m + (rgb - m) * g["contrast"]
        if "gamma" in g:
            rgb[:] = np.power(np.clip(rgb, 0, 1), g["gamma"])
        if g.get("sharpen"):                              # unsharp mask: Tripo paints soft, the cel look wants crisp
            n = int(round(len(rgb) ** 0.5))
            im = np.clip(rgb, 0, 1).reshape(n, n, 3)
            blur = im.copy()
            for ax in (0, 1):
                blur = sum(np.roll(blur, k, axis=ax) for k in (-2, -1, 0, 1, 2)) / 5.0
            rgb[:] = (im + (im - blur) * g["sharpen"]).reshape(-1, 3)
    px[:, :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(px.ravel())


def _split_lit(me, tex_img, lit, tex_name, MATS, material):
    """Faces Tripo painted in the glowing colour get a second material on the same texture (made unlit in Unity)."""
    w, h = tex_img.size
    px = np.array(tex_img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    uvl = me.uv_layers.active.data
    MATS[lit["mat"]] = ((1.0, 0.75, 0.4), tex_name, None)
    me.materials.append(material(lit["mat"]))
    k = len(me.materials) - 1
    n = 0
    for p in me.polygons:
        u = sum(uvl[i].uv[0] for i in p.loop_indices) / p.loop_total
        v = sum(uvl[i].uv[1] for i in p.loop_indices) / p.loop_total
        if lit["match"](*px[int(v * h) % h, int(u * w) % w, :3]):
            p.material_index = k
            n += 1
    print(f"LIT {lit['mat']}: {n} of {len(me.polygons)} faces")


def _add_decal(ob, tex_img, dec, MATS, material):
    """A painted disc over the area of the front (normal -Y) that Tripo painted in the decal's colour."""
    me = ob.data
    w, h = tex_img.size
    px = np.array(tex_img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    uvl = me.uv_layers.active.data
    hits = []
    for p in me.polygons:
        if p.normal.y > -0.6:
            continue
        u = sum(uvl[i].uv[0] for i in p.loop_indices) / p.loop_total
        v = sum(uvl[i].uv[1] for i in p.loop_indices) / p.loop_total
        r, g, b = px[int(v * h) % h, int(u * w) % w, :3]
        if dec["match"](r, g, b):
            hits.append((p.center.copy(), p.area))
    if not hits:
        print("DECAL: no matching faces")
        return
    for _ in range(2):                                     # keep the main patch: drop stray faces far from it
        tot = sum(a for _, a in hits)
        c = sum((co * a for co, a in hits), Vector()) / tot
        r_ = (tot / math.pi) ** 0.5
        hits = [(co, a) for co, a in hits if (Vector((co.x, co.z)) - Vector((c.x, c.z))).length < r_ * 1.6]
    tot = sum(a for _, a in hits)
    c = sum((co * a for co, a in hits), Vector()) / tot
    r_ = (tot / math.pi) ** 0.5 * dec.get("grow", 1.0)
    y = min(co.y for co, _ in hits) - 0.012
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    n = 24
    vs = [bm.verts.new((c.x + r_ * math.cos(k / n * math.tau), y, c.z + r_ * math.sin(k / n * math.tau)))
          for k in range(n)]
    f = bm.faces.new(vs)                                   # counter-clockwise in x-z: faces -Y
    f.material_index = 1
    for lp in f.loops:
        lp[uv].uv = (0.5 + (lp.vert.co.x - c.x) / (2 * r_), 0.5 + (lp.vert.co.z - c.z) / (2 * r_))
    bm.to_mesh(me)
    bm.free()
    MATS[dec["mat"]] = ((0.8, 0.7, 0.5), dec["tex"], None)
    me.materials.append(material(dec["mat"]))
    print(f"DECAL {dec['mat']}: {len(hits)} faces, centre ({c.x:.2f}, {y:.2f}, {c.z:.2f}), radius {r_:.2f}")


def tripo_prop(lib, key, helpers, variant=None):
    cfg = PROPS[key]
    var = variant or VARIANT_OVERRIDE.get(key) or cfg["use"]
    vc = cfg["variants"][var]
    path = RAW / vc["raw"]
    if not path.exists():
        return None
    MATS, material, set_vcol = helpers["MATS"], helpers["material"], helpers["set_vcol"]

    ob = _import(path)
    tex_img = None
    for m in ob.data.materials:                            # Tripo's own texture, before its material is dropped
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
    z0 = -max(zs) if cfg.get("pivot") == "top" else -min(zs)             # hanging things: pivot at the hook
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, z0)))

    # one mesh: merge the seams Tripo split, clear imported normals; smooth with sharp edges past 50 deg (cel bands)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005 * size)
    bm.to_mesh(me)
    bm.free()
    if me.has_custom_normals:
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if vc.get("tris") and tri_count(me) > vc["tris"]:
        mod = ob.modifiers.new("Reduce", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = vc["tris"] / tri_count(me)
        mod.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        new_me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear()
        ob.data = new_me
        bpy.data.meshes.remove(me)
        me = new_me
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50))
    old_me = bpy.data.meshes.get(cfg["name"])
    if old_me is not None and old_me != me and old_me.users == 0:
        bpy.data.meshes.remove(old_me)
    me.name = cfg["name"]

    # texture: shrink to the screen size, grade, save as the theme texture; theme material in place of Tripo's
    prop = cfg["name"][len("SM_TP_"):]
    tex_name = f"T_TP_{prop}.png"
    if tex_img is not None:
        img = tex_img.copy()
        img.scale(cfg["tex"], cfg["tex"])
        _grade(img, cfg)
        img.filepath_raw = str(TEX / tex_name)
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)
        old_img = bpy.data.images.get(tex_name)
        if old_img is not None:
            old_img.reload()
    mat_name = f"M_TP_{prop}"
    MATS[mat_name] = ((0.6, 0.6, 0.6), tex_name, None)
    tripo_mats = [m for m in me.materials if m]
    me.materials.clear()
    me.materials.append(material(mat_name))
    for p in me.polygons:
        p.material_index = 0
    for m in tripo_mats:
        if m.users == 0:
            bpy.data.materials.remove(m)
    if cfg.get("lit") and tex_img is not None:
        _split_lit(me, tex_img, cfg["lit"], tex_name, MATS, material)
    if cfg.get("decal") and tex_img is not None:
        _add_decal(ob, tex_img, cfg["decal"], MATS, material)
    set_vcol(ob)
    print(f"TRIPO {key}/{var}: {vc['raw']} tris {raw_tris} -> {tri_count(me)}, "
          f"dims {tuple(round(max(v.co[k] for v in me.vertices) - min(v.co[k] for v in me.vertices), 2) for k in range(3))}, tex {tex_name}")
    return ob
