"""The painted floor, Blender side (theme-production/references/painted-look.md; user 2026-12-11 "ㄱㄱㄱ").

A theme's scene script calls apply() after building its floor meshes; floorpaint.py's `base` step renders the tiled
floor from above. Both read the theme's spec (ArtSource/<Theme>/Source/floorpaint.json):

    {"theme": "...", "build": "ArtSource/<Theme>/Source/<theme>_scene.py",     scene_reset() and build(sc)
     "texture": "ArtSource/<Theme>/Textures/T_<X>_FloorPaint.png", "material": "M_<X>_FloorPaint",
     "src": "ArtSource/<Theme>/Textures/src",                                 base render, ids, copies
     "size": [4096, 2048], "rect": [r0, r1, f0, f1], "yaw": 0,               metres, the rect turned yaw degrees
     "min_up": 0.5,                                                           faces this upward take the paint
     "floor": [mesh objects whose upward faces take the paint],
     "cut": [decal meshes inside the floor (markings, manholes): rendered into the base, cut out where painted],
     "hero": [Unity names of what moves in during the countdown (FloorPaintKit)]}

The rect's u runs along (cos yaw, sin yaw) on the ground, v along (-sin yaw, cos yaw); with yaw 0 and the BGMaster
camera on -Y, u is screen right and v is away from the camera. Always: every floor and cut mesh gets a second UV
set "FloorPaintUV", that planar mapping (Unity reads it in FloorPaintKit's ID pass; continuous, so it adds no vertex
splits). Painted (the texture exists, FLOORPAINT_TILES unset): inside the rect the floor meshes' upward faces take
the floor-paint material with the same mapping as their first UV set, and the cut meshes' faces there go.
"""
import json
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
UV_NAME = "FloorPaintUV"


def load_spec(path):
    spec = json.loads(Path(path).read_text())
    for key in ("texture", "src", "build"):
        if spec.get(key):
            spec[key] = ROOT / spec[key]
    return spec


def axes(spec):
    a = math.radians(spec.get("yaw", 0.0))
    return Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))


def rect_uv(spec, co):
    R, F = axes(spec)
    r0, r1, f0, f1 = spec["rect"]
    return ((co.dot(R) - r0) / (r1 - r0), (co.dot(F) - f0) / (f1 - f0))


def tiles_only(spec):
    return bool(os.environ.get("FLOORPAINT_TILES")) or not Path(spec["texture"]).exists()


def apply(spec, paint_material):
    """See the module text. Returns True when the floor was painted, False when only the UV set was written."""
    paint = not tiles_only(spec)
    R, F = axes(spec)
    r0, r1, f0, f1 = spec["rect"]
    min_up = spec.get("min_up", 0.5)
    names = list(spec["floor"]) + list(spec.get("cut", []))
    for name in names:
        ob = bpy.data.objects.get(name)
        if ob is None or ob.type != "MESH":
            raise RuntimeError(f"floor paint: no mesh object {name}")
        me = ob.data
        if len(me.uv_layers) == 0:
            raise RuntimeError(f"floor paint: {name} has no UVs")
        first = me.uv_layers[0].name
        if UV_NAME not in me.uv_layers:
            me.uv_layers.new(name=UV_NAME, do_init=False)
        mw = ob.matrix_world
        nmat = mw.to_3x3().inverted().transposed()
        bm = bmesh.new()
        bm.from_mesh(me)
        if paint:
            inv = mw.inverted()
            for axis, d in ((R, r0), (R, r1), (F, f0), (F, f1)):
                co, no = inv @ (axis * d), (mw.to_3x3().transposed() @ axis).normalized()
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
        uv0 = bm.loops.layers.uv[first]
        uvp = bm.loops.layers.uv[UV_NAME]
        for f in bm.faces:
            for lp in f.loops:
                lp[uvp].uv = rect_uv(spec, mw @ lp.vert.co)
        if paint:
            def inside(f):
                c = mw @ f.calc_center_median()
                return r0 < c.dot(R) < r1 and f0 < c.dot(F) < f1
            if name in spec["floor"]:
                if paint_material.name not in me.materials:
                    me.materials.append(paint_material)
                mi = list(me.materials).index(paint_material)
                for f in bm.faces:
                    if inside(f) and (nmat @ f.normal).normalized().z >= min_up:
                        f.material_index = mi
                        for lp in f.loops:
                            lp[uv0].uv = lp[uvp].uv
            else:
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if inside(f)], context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.uv_layers.active = me.uv_layers[first]
        me.uv_layers[first].active_render = True
        me.update()
    return paint


def render_base(spec, sc):
    """The tiled floor (built with FLOORPAINT_TILES=1) straight down over the rect, flat colour, to
    <src>/floor_albedo_base.png; then each floor material as a flat ID colour, no anti-aliasing, to <src>/floor_ids.png
    with <src>/floor_ids.json. Changes the scene's render settings and visibility; the caller does not save it."""
    src = Path(spec["src"])
    src.mkdir(parents=True, exist_ok=True)
    names = set(spec["floor"]) | set(spec.get("cut", []))
    obs = [bpy.data.objects[n] for n in names]
    for ob in list(sc.collection.all_objects):          # a list: setting hide_render ends the live iterator early
        ob.hide_render = ob.name not in names
    for vl_child in bpy.context.view_layer.layer_collection.children:
        vl_child.exclude = False
    R, F = axes(spec)
    r0, r1, f0, f1 = spec["rect"]
    W, H = spec["size"]
    if abs(W / H - (r1 - r0) / (f1 - f0)) > 0.01:
        raise SystemExit(f"floor paint: size {W}x{H} does not match the rect {r1 - r0} x {f1 - f0} m")
    top = max((ob.matrix_world @ Vector(c)).z for ob in obs for c in ob.bound_box)
    cam_data = bpy.data.cameras.new("CAM_FloorPaint")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(r1 - r0, f1 - f0)
    cam_data.clip_start, cam_data.clip_end = 0.1, top + 200.0
    cam = bpy.data.objects.new("CAM_FloorPaint", cam_data)
    sc.collection.objects.link(cam)
    cam.location = R * ((r0 + r1) / 2) + F * ((f0 + f1) / 2) + Vector((0, 0, top + 50.0))
    cam.rotation_euler = (0.0, 0.0, math.radians(spec.get("yaw", 0.0)))   # image right = R, image up = F
    sc.camera = cam
    try:
        sc.render.engine = "BLENDER_WORKBENCH"
    except TypeError as e:
        raise SystemExit(f"no workbench engine: {e}")
    sh = sc.display.shading
    sh.light = "FLAT"
    sh.color_type = "TEXTURE"
    for flag in ("show_object_outline", "show_cavity", "show_shadows", "show_specular_highlight", "show_xray"):
        if hasattr(sh, flag):
            setattr(sh, flag, False)
    sc.display.render_aa = "16"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.filepath = str(src / "floor_albedo_base.png")
    bpy.ops.render.render(write_still=True)

    # material IDs: well-separated sRGB colours, set as linear viewport colours so Standard writes them back
    mats = sorted({m.name for ob in obs for m in ob.data.materials if m})
    palette = []
    for i, name in enumerate(mats):
        h = (i * 0.618034) % 1.0
        r, g, b = (_hsv(h, 0.85, 0.95 - 0.35 * ((i // 7) % 2)))
        palette.append((name, [round(r * 255), round(g * 255), round(b * 255)]))
    keep = {}
    for name, rgb in palette:
        m = bpy.data.materials[name]
        keep[name] = tuple(m.diffuse_color)
        m.diffuse_color = (*[_lin(c / 255) for c in rgb], 1.0)
    sh.color_type = "MATERIAL"
    sc.display.render_aa = "OFF"
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = str(src / "floor_ids.png")
    bpy.ops.render.render(write_still=True)
    for name, col in keep.items():
        bpy.data.materials[name].diffuse_color = col
    (src / "floor_ids.json").write_text(json.dumps({"materials": [{"name": n, "rgb": c} for n, c in palette],
                                                   "rect": spec["rect"], "yaw": spec.get("yaw", 0.0),
                                                   "size": [W, H]}, indent=1))
    print("FLOOR BASE", src / "floor_albedo_base.png", "IDS", src / "floor_ids.png", len(mats), "materials")


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _hsv(h, s, v):
    import colorsys
    return colorsys.hsv_to_rgb(h, s, v)


def base_main(spec_path):
    """Blender -b --factory-startup --python Tools/FloorPaint/floorpaint_blender.py -- base <spec>"""
    import importlib.util
    import sys
    sys.dont_write_bytecode = True                     # no __pycache__ beside the theme's scene script
    spec = load_spec(spec_path)
    os.environ["FLOORPAINT_TILES"] = "1"
    mod_spec = importlib.util.spec_from_file_location("theme_scene", spec["build"])
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    sc = mod.scene_reset()
    if sc != bpy.context.scene:
        # background Blender has no window to switch scenes: build in the context scene under the theme's name
        name = sc.name
        bpy.data.scenes.remove(sc)
        bpy.context.scene.name = name
        sc = mod.scene_reset()
    mod.build(sc)
    render_base(spec, sc)


if __name__ == "__main__":
    import sys
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(args) == 2 and args[0] == "base":
        base_main(args[1])
    else:
        raise SystemExit(__doc__)
