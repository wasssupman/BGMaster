"""Phase 2 (scale + blockout), run inside the live Blender through MCP:

    exec(open(".../city_blockout.py").read())

Builds the COL_ hierarchy, the battle camera, a 1.8 m scale figure, the textured arena + street and one box per
layout entry (FOOTPRINT), coloured by zone. Never resets factory settings (that would unload the MCP add-on).
"""
import bpy, math, os, sys, importlib
from mathutils import Vector

SRC = "/Users/sy/dev/BGMaster/ArtSource/CityFestival/Source"
ROOT = "/Users/sy/dev/BGMaster"
sys.path.insert(0, SRC)
import city_layout  # noqa: E402
importlib.reload(city_layout)

ZONE_COLOR = {"North": (0.55, 0.62, 0.95, 1), "South": (1.0, 0.55, 0.2, 1), "West": (0.35, 0.85, 0.75, 1),
              "East": (0.95, 0.45, 0.75, 1), "Overhead": (1.0, 0.9, 0.4, 1), "Ground": (0.5, 0.5, 0.5, 1)}


def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


def clear(c):
    for ob in list(c.objects):
        bpy.data.objects.remove(ob, do_unlink=True)


def hierarchy():
    root = coll("COL_CityFestival")
    out = {n: coll(n, root) for n in ("COL_Reference", "COL_Blockout", "COL_Geo", "COL_PropLibrary", "COL_Lights", "COL_Cameras")}
    for z in ("Ground", "North", "South", "West", "East", "Overhead"):
        out[f"COL_Geo_{z}"] = coll(f"COL_Geo_{z}", out["COL_Geo"])
    return out


def zone_material(zone):
    name = f"MAT_Blockout_{zone}"
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = ZONE_COLOR[zone]
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = ZONE_COLOR[zone]
    return m


def image_material(name, image, repeat):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(ROOT, "Assets/Art/CityFestival/Textures", image), check_existing=True)
    tex.extension = "REPEAT" if repeat else "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    return m


def plane(name, w, d, z, mat, uv_scale, c):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        co = me.vertices[l.vertex_index].co
        uv.data[i].uv = ((co.x + w / 2) / uv_scale[0], (co.y + d / 2) / uv_scale[1])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    return ob


def box(name, w, d, h, c, mat):
    me = bpy.data.meshes.new(name)
    v = [(x * w / 2, y * d / 2, z * h) for z in (0, 1) for y in (-1, 1) for x in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (1, 5, 7, 3), (3, 7, 6, 2), (2, 6, 4, 0)]
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    return ob


def camera(c):
    cam = bpy.data.objects.get("CAM_Battle")
    if cam is None:
        cd = bpy.data.cameras.new("CAM_Battle")
        cam = bpy.data.objects.new("CAM_Battle", cd)
        c.objects.link(cam)
    cd = cam.data
    # same as Unity BattleCameraDefaults: perspective, vertical FOV 27, 48 deg down, Unity (0, 26, 23.2)
    cd.type = "PERSP"
    cd.sensor_fit = "VERTICAL"
    cd.angle_y = math.radians(27.0)
    cd.clip_start, cd.clip_end = 0.1, 200
    cam.location = (0, -23.2, 26.0)
    cam.rotation_euler = (math.radians(42.0), 0, 0)
    bpy.context.scene.camera = cam
    return cam


def run():
    for name in ("Cube", "Light", "Camera"):              # default startup objects
        ob = bpy.data.objects.get(name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)
    C = hierarchy()
    clear(C["COL_Blockout"]); clear(C["COL_Reference"])
    camera(C["COL_Cameras"])
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.unit_settings.system = "METRIC"; sc.unit_settings.scale_length = 1.0
    # scale reference: 1.8 m capsule standing in the arena, and the arena outline gizmo
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.8, location=(-11.0, -3.5, 0.9))
    fig = bpy.context.active_object; fig.name = "REF_Human_1p8m"
    for cc in fig.users_collection: cc.objects.unlink(fig)
    C["COL_Reference"].objects.link(fig)
    ground = C["COL_Blockout"]
    plane("BLK_StreetGround", 60, 40, -0.22, image_material("MAT_Blockout_Street", "T_CityStreet_BC.png", True), (8, 8), ground)
    plane("BLK_ArenaFloor", 29, 12, 0.0, image_material("MAT_Blockout_Plaza", "T_CityPlaza_BC.png", False), (29, 12), ground)
    n = 0
    for e in city_layout.L:
        if e["prop"] in ("SM_StreetGround", "SM_ArenaFloor"):
            continue
        w, d, h = city_layout.FOOTPRINT[e["prop"]]
        zone = e["zone"] or "Ground"
        z0 = e["z"] - (h if zone == "Overhead" else 0)
        ob = box(f"BLK_{e['prop'][3:]}_{n:02d}", w, d, h, C["COL_Blockout"], zone_material(zone))
        ob.location = (e["x"], e["y"], z0 if e["prop"] != "SM_SidewalkBlock" else -0.15 + 0.15)
        ob.rotation_euler = (0, 0, math.radians(e["yaw"]))
        ob.color = ZONE_COLOR[zone]
        n += 1
    print("blockout boxes", n, "layout entries", len(city_layout.L))


run()
