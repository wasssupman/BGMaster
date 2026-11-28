"""Build ModernCity from scratch in a background Blender, save ModernCity.blend and render previews.

    Blender -b --factory-startup --python mc_build.py -- [--guides] [--no-render] [--tag NAME]

Runs in its own process (the user's live Blender is not touched). Textures found in Assets/Art/ModernCity/Textures
are used; missing ones fall back to the region colours.
"""
import bpy, math, os, sys
from datetime import datetime
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc_kit as K          # noqa: E402
import mc_layout as L       # noqa: E402
import mc_assets as A       # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
TAG = ARGS[ARGS.index("--tag") + 1] if "--tag" in ARGS else "blockout"

# cinematic camera poses (Blender): (location, target, vertical fov)
SHOTS = {}   # 2026-11-28 rule: countdown entrance in the fixed battle view, no cinematic cameras


def reset():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def build_library():
    lib = K.collection("LIB_ModernCity")
    built = {}
    for name, fn in A.all_assets().items():
        built[name] = fn().build(lib)
    lib.hide_render = True
    lib.hide_viewport = True
    return built


def place(built):
    world = K.collection("WORLD_ModernCity")
    zones = {}
    placed = []
    for e in L.build_layout():
        z = e["zone"] or "Misc"
        if z not in zones:
            zones[z] = K.collection(f"Z_{z}", world)
        src = built[e["prefab"]]
        loc = Vector(e["loc"])
        if e["prefab"] in ("SM_ClockHandHour", "SM_ClockHandMinute"):
            c = A.CLOCK["centre"]
            loc = Vector((L.CLOCKTOWER[0] + c.x, L.CLOCKTOWER[1] + c.y - 0.03, c.z))
        ob = K.instance(src, zones[z], e["name"], loc, e["yaw"], z, e.get("scale", 1.0))
        if e["prefab"] == "SM_ClockHandHour":
            ob.rotation_euler = (0, math.radians(122), 0)       # ~4 o clock, late afternoon
        if e["prefab"] == "SM_ClockHandMinute":
            ob.rotation_euler = (0, math.radians(30), 0)
        placed.append(ob)
    return placed


def helpers():
    h = K.collection("HLP_ModernCity")
    me = bpy.data.meshes.new("HLP_BattleArea")
    w, d = K.ARENA
    me.from_pydata([(-w / 2, -d / 2, 0.02), (w / 2, -d / 2, 0.02), (w / 2, d / 2, 0.02), (-w / 2, d / 2, 0.02)], [],
                   [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("HLP_BattleArea", me)
    ob.display_type = "WIRE"
    ob.hide_render = True
    h.objects.link(ob)
    cams = K.collection("CAM_ModernCity")
    battle = K.battle_camera(cams)
    for name, (loc, tgt, fov) in SHOTS.items():
        K.camera(name, loc, target=tgt, fov_v=fov, coll=cams)
    sun_data = bpy.data.lights.new("Sun", "SUN")
    sun_data.energy = 3.0
    sun = bpy.data.objects.new("Sun", sun_data)
    sun.rotation_euler = K.SUN_DIR.to_track_quat("-Z", "Y").to_euler()
    h.objects.link(sun)
    return battle


def look_settings(sc, textured):
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.display.shading.light = "STUDIO" if textured else "FLAT"
    sc.display.shading.color_type = "TEXTURE" if textured else "VERTEX"
    sc.display.shading.show_shadows = True
    sc.display.shadow_shift = 0.05
    sc.display.light_direction = (-K.SUN_DIR).normalized()
    sc.display.shading.shadow_intensity = 0.45
    sc.display.shading.show_object_outline = False
    sc.display.shading.show_cavity = False
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    sc.world.color = (0.55, 0.62, 0.70)


def render_views(sc, cams, prefix):
    for cam in cams:
        sc.camera = bpy.data.objects[cam]
        path = os.path.join(K.RENDERS, f"{prefix}_{cam}_{STAMP}.png")
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDER", path)


def stats():
    tris = 0
    lines = []
    for ob in bpy.data.collections["LIB_ModernCity"].objects:
        if ob.type == "MESH":
            ob.data.calc_loop_triangles()
            n = len(ob.data.loop_triangles)
            lines.append((n, ob.name))
    for ob in bpy.data.collections["WORLD_ModernCity"].all_objects:
        if ob.type == "MESH":
            tris += len(ob.data.loop_triangles) if ob.data.loop_triangles else 0
    lines.sort(reverse=True)
    print("ASSET TRIS", ", ".join(f"{n}:{c}" for c, n in lines))
    print("SCENE TRIS", tris)


def main():
    reset()
    built = build_library()
    placed = place(built)
    helpers()
    sc = bpy.context.scene
    sc.name = "ModernCity"
    for me in bpy.data.meshes:
        if "Preview" in me.color_attributes:
            me.color_attributes.active_color_name = "Preview"
    stats()
    bpy.ops.wm.save_as_mainfile(filepath=K.BLEND)
    print("SAVED", K.BLEND)
    if "--guide-ground" in ARGS:
        import mc_guides as G
        G.guide_ground(placed)
    if "--guides" in ARGS:
        import mc_guides as G
        G.all_guides(placed)
        G.guide_clocktower(A.harbor_objects()["clocktower"])
    if "--no-render" not in ARGS:
        textured = os.path.isdir(K.TEX_DIR) and any(f.endswith(".png") for f in os.listdir(K.TEX_DIR))
        look_settings(sc, textured)
        render_views(sc, ["CAM_Battle"] + (["CAM_Shot1_Skyline", "CAM_Shot2_Street", "CAM_Shot4_Outro"]
                                           if "--shots" in ARGS else []), TAG)


main()
