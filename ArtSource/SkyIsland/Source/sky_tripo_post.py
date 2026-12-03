"""SkyIsland docx step 05: post-process a Tripo GLB in the live Blender.

Units/axes/pivot/grounding, mesh check, reduction in Blender (the Tripo plan has no segmentation, so Smart Low Poly
cannot run; user 2026-12-02 "Blender에서 줄이기"), texture shrunk to its screen size, one material per asset.

    p = "/Users/sy/dev/BGMaster/ArtSource/SkyIsland/Source/sky_tripo_post.py"
    g = {"__name__": "__main__", "__file__": p, "ARGS": dict(key="A")}
    exec(open(p).read(), g)
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

THEME = Path(__file__).resolve().parents[1]
ASSETS = {
    # key: GLB, asset name, height (m), yaw (deg, turns the face Tripo put on +X toward the camera at -Y), tris, tex px
    # polish 1 (user: "현재의 과한 로폴리버려도된다"): 24k / 20k tris and 1024 px instead of 5k / 4k and 512
    "A": dict(glb="Tripo/raw/sculpture_A_ring_hd.glb", name="SM_SI_SculptureA_Ring", height=3.2, yaw=-90,
              tris=24000, tex=1024),
    "B": dict(glb="Tripo/raw/sculpture_B_cradle_hd.glb", name="SM_SI_SculptureB_Cradle", height=2.6, yaw=-90,
              tris=20000, tex=1024),
}


def lib_collection():
    sc = bpy.data.scenes["SkyIsland"]
    c = bpy.data.collections.get("AST_SkyIsland")
    if c is None:
        c = bpy.data.collections.new("AST_SkyIsland")
        sc.collection.children.link(c)
    return c


def import_glb(path):
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [bpy.data.objects[n] for n in set(bpy.data.objects.keys()) - before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type != "MESH":
            for ch in o.children:
                ch.parent = None
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    assert len(meshes) == 1, [o.name for o in meshes]
    return meshes[0]


def tri_count(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def process(key):
    cfg = ASSETS[key]
    old = bpy.data.objects.get(cfg["name"])
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ob = import_glb(THEME / cfg["glb"])
    raw_tris = tri_count(ob)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    lib_collection().objects.link(ob)
    ob.name = ob.data.name = cfg["name"]

    # axes and units: bake the import transform, turn to face -Y, scale to the real height, pivot at the base centre
    ob.data.transform(ob.matrix_world)
    ob.matrix_world = Matrix.Identity(4)
    ob.data.transform(Matrix.Rotation(math.radians(cfg["yaw"]), 4, "Z"))
    zs = [v.co.z for v in ob.data.vertices]
    k = cfg["height"] / (max(zs) - min(zs))
    ob.data.transform(Matrix.Scale(k, 4))
    xs, ys, zs = ([v.co[i] for v in ob.data.vertices] for i in range(3))
    ob.data.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))

    # mesh state: merge doubles, then reduce (collapse keeps the UVs, so Tripo's texture stays usable)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    merged = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    merged -= len(bm.verts)
    bm.to_mesh(ob.data)
    bm.free()
    mod = ob.modifiers.new("Reduce", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = min(1.0, cfg["tris"] / max(1, tri_count(ob)))
    mod.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old_me = ob.data
    ob.data = me
    bpy.data.meshes.remove(old_me)
    me.name = cfg["name"]

    # texture: shrink to the screen size and save next to the theme's other textures
    mat = me.materials[0]
    base = "M_" + cfg["name"][3:]
    old_mat = bpy.data.materials.get(base)
    if old_mat is not None and old_mat != mat:            # an earlier run's material: free the name
        old_mat.name = base + "_old"
        if old_mat.users == 0:
            bpy.data.materials.remove(old_mat)
    mat.name = base
    tex = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    img = tex.image
    src_px = tuple(img.size)
    img.scale(cfg["tex"], cfg["tex"])
    # polish 1: Tripo painted the stone violet; pull it to the island's warm stone (less saturation, warmer light)
    import numpy as np
    px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
    luma = px[:, :3] @ np.array([0.3, 0.59, 0.11], np.float32)
    px[:, :3] = luma[:, None] + (px[:, :3] - luma[:, None]) * 0.5
    px[:, :3] = np.clip(px[:, :3] * np.array([1.16, 1.0, 0.84], np.float32), 0, 1)
    img.pixels.foreach_set(px.ravel())
    out = THEME / "Textures" / f"T_{cfg['name'][3:]}.png"
    img.filepath_raw = str(out)
    img.file_format = "PNG"
    img.save()
    img.name = out.stem

    dims = tuple(round(v, 2) for v in ob.dimensions)
    print(f"ASSET {cfg['name']} raw_tris {raw_tris} -> {tri_count(ob)} merged {merged} dims {dims} "
          f"tex {src_px} -> {tuple(img.size)} {out.name}")
    return ob


if __name__ == "__main__":
    args = globals().get("ARGS", {"key": "A"})
    process(args["key"])
    bpy.ops.wm.save_mainfile()
