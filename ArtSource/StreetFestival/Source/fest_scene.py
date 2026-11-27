"""Build the Street Festival scene in Blender (headless).

  blender -b --factory-startup --python fest_scene.py -- [preview] [sheet] [export] [layout] [save]
  layout = write FestivalLayout.json only (no FBX), for placement-only changes
  only=<SM_Name> (with export) = re-export just that prop FBX, so the other FBX stay as they are

Blender layout space: arena centred at the origin, 29 m along X, 12 m along Y, back of the room at +Y.
Unity mapping used for export (FBX -Z forward / Y up, Apply Transform):
  unity_pos = (-x, z, -y), unity_yaw = -blender_yaw
"""
import bpy, json, math, os, sys
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for m in ("fest_palette", "fest_kit", "fest_props"):
    sys.modules.pop(m, None)
import fest_kit, fest_props  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TEX = os.path.join(ROOT, "Assets", "Art", "StreetFestival", "Textures")
PROPS_OUT = os.path.join(ROOT, "Assets", "Art", "StreetFestival", "Props")
LAYOUT_OUT = os.path.join(ROOT, "Assets", "Art", "StreetFestival", "FestivalLayout.json")
RENDERS = os.path.join(ROOT, "ArtSource", "StreetFestival", "Renders")
BLEND_OUT = os.path.join(ROOT, "ArtSource", "StreetFestival", "StreetFestival.blend")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["preview"]

# --------------------------------------------------------------------------- layout
# (prop, x, y, yaw_deg, z)   +Y = back of the room (top of screen), -Y = front (camera side)
L = []
def put(prop, x, y, yaw=0.0, z=0.0, name=None):
    L.append(dict(prop=prop, x=x, y=y, yaw=yaw, z=z, name=name))

put("SM_StreetGround", 0, 0)
put("SM_ArenaFloor", 0, 0)
# back edge: stage, stalls, the gate (exit), drum, banner poles, strings
put("SM_Stage", -11.5, 8.6)   # 8.2 -> 8.6 (Revision 3): the steps kept clear of the north curb band
put("SM_FoodStall_A", -6.2, 7.55)
put("SM_FestivalGate", 0, 7.4, name="Exit Gate")
put("SM_FoodStall_B", 6.2, 7.55)
put("SM_FoodStall_C", 9.7, 7.6, yaw=-3)
put("SM_FestivalDrum", 12.9, 7.4, yaw=-12)
put("SM_BannerPole_A", -14.9, 6.75)
put("SM_BannerPole_B", -4.15, 6.75)
put("SM_BannerPole_B", 4.15, 6.75)
put("SM_BannerPole_A", 14.9, 6.75)
put("SM_LanternString_A", -9.525, 6.75, z=4.2)
put("SM_LanternString_A", 9.525, 6.75, z=4.2)
put("SM_BuntingString_B", -11.5, 9.9, z=4.0)
put("SM_CrateStack", -8.4, 9.3, yaw=8)
put("SM_FlowerPot_A", 3.3, 8.9)
put("SM_FlowerPot_C", -3.3, 8.9)
put("SM_Barrel", 11.4, 9.3)
put("SM_ConfettiPatch", 0, 9.2)
# facades behind, with an alley opening behind the gate
for prop, x in (("SM_Facade_A", -18.9), ("SM_Facade_B", -12.6), ("SM_Facade_D", -6.4),
                ("SM_Facade_C", 5.9), ("SM_Facade_A", 11.9), ("SM_Facade_B", 18.2)):
    put(prop, x, 10.4)
put("SM_LanternString_A", 0, 12.5, z=4.6)
put("SM_BuntingString_B", 0, 15.0, z=4.4)
put("SM_Facade_C", -6.1, 19.0, yaw=0)
put("SM_Facade_A", 6.4, 19.0, yaw=0)
# left side
put("SM_FortuneTent", -17.4, 2.9, yaw=38)
put("SM_LanternPost", -15.35, 1.0)
put("SM_BarrelStack", -16.6, -1.6, yaw=12)
put("SM_CrateStack", -17.9, -3.9, yaw=-20)
put("SM_FlowerPot_B", -15.45, 4.6)
put("SM_FlowerPot_A", -15.45, -3.1)
put("SM_TreePlanter", -17.9, 7.4)
put("SM_ConfettiPatch", -16.2, 0.4)
put("SM_SignPost", -15.5, -5.2, yaw=20)
# right side
put("SM_GameBooth", 17.3, 2.6, yaw=-42)
put("SM_LanternPost", 15.35, -0.6, yaw=180)
put("SM_FruitCart", 16.8, -2.9, yaw=-24)
put("SM_Barrel", 15.7, 5.1)
put("SM_Crate", 16.4, 5.5, yaw=18)
put("SM_FlowerPot_C", 15.45, -5.0)
put("SM_TreePlanter", 18.0, 7.6)
put("SM_ConfettiPatch", 16.0, 0.2)
# corners
put("SM_LanternBollard", -15.2, -6.75)
put("SM_LanternBollard", 15.2, -6.75)
# front edge: low fence with an entrance in the middle, planters, benches
for i in range(6):
    x = -14.3 + 2.0 * i + 1.0
    put("SM_LowFence", x, -7.05)
    put("SM_LowFence", -x, -7.05)
put("SM_LanternBollard", -2.3, -7.05)
put("SM_LanternBollard", 2.3, -7.05)
for x in (-11.2, -5.4, 5.4, 11.2):
    put("SM_Planter", x, -7.75)
put("SM_Bench", -8.3, -8.25, yaw=180)
put("SM_Bench", 8.3, -8.25, yaw=180)
put("SM_FoodTable", -11.4, -10.5)
put("SM_FoodTable", 10.4, -10.3)
put("SM_LanternCluster", -16.3, -9.6, yaw=20)
put("SM_LanternCluster", 16.0, -9.8, yaw=-20)
put("SM_TreePlanter", -5.8, -11.9)
put("SM_TreePlanter", 6.2, -12.1)
put("SM_ConfettiPatch", -6.0, -9.2)
put("SM_ConfettiPatch", 5.5, -9.6)
put("SM_BannerPole_C", 0, -12.9)
put("SM_LanternString_B", -9.8, -12.9, z=4.2)
put("SM_LanternString_B", 9.8, -12.9, z=4.2)

# --------------------------------------------------------------------------- materials
SHADE, MID, SUN = (0.36, 0.33, 0.62, 1), (0.70, 0.66, 0.92, 1), (1.05, 0.92, 0.80, 1)


def _img(name, repeat):
    path = os.path.join(TEX, name + ".png")
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    return img


def _mix(nt, blend, a, b, fac=1.0):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"; n.blend_type = blend
    n.inputs[0].default_value = fac
    ins = [s for s in n.inputs if s.type == "RGBA"]
    outs = [s for s in n.outputs if s.type == "RGBA"]
    for sock, val in ((ins[0], a), (ins[1], b)):
        if isinstance(val, tuple):
            sock.default_value = val
        else:
            nt.links.new(val, sock)
    return outs[0]


def toon_material(name, image, repeat=False, glow=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = _img(image, repeat)
    tex.extension = "REPEAT" if repeat else "EXTEND"
    tex.interpolation = "Linear"
    if glow:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 2.6
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        return m
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    # flat parts share smooth normals (Sway alpha 0): shade them with the true face normal like the Unity shader
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    attr = nt.nodes.new("ShaderNodeVertexColor"); attr.layer_name = "Sway"
    nmix = nt.nodes.new("ShaderNodeMix"); nmix.data_type = "VECTOR"
    nt.links.new(attr.outputs["Alpha"], nmix.inputs[0])
    nt.links.new(geo.outputs["True Normal"], nmix.inputs[4])
    nt.links.new(geo.outputs["Normal"], nmix.inputs[5])
    nt.links.new(nmix.outputs[1], diff.inputs["Normal"])
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(diff.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(s2r.outputs["Color"], bw.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, SHADE
    e[1].position, e[1].color = 0.16, MID
    e3 = e.new(0.52); e3.color = SUN
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    base = _mix(nt, "MULTIPLY", tex.outputs["Color"], ramp.outputs["Color"])
    warm = _mix(nt, "SUBTRACT", s2r.outputs["Color"], (0.55, 0.55, 0.55, 1))
    warm_tex = _mix(nt, "MULTIPLY", warm, tex.outputs["Color"])
    final = _mix(nt, "ADD", base, warm_tex, 0.75)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(final, em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def make_materials():
    return {
        "FestivalColors": toon_material("FestivalColors", "FestivalColors"),
        "FestivalGlow": toon_material("FestivalGlow", "FestivalColors", glow=True),
        "FestivalPlaza": toon_material("FestivalPlaza", "FestivalPlaza"),
        "FestivalStreet": toon_material("FestivalStreet", "FestivalStreet", repeat=True),
    }


# --------------------------------------------------------------------------- scene
LIGHTS = {
    "Lantern": dict(color=(1.0, 0.58, 0.28), power=160, dist=4.5),
    "Big": dict(color=(1.0, 0.55, 0.25), power=420, dist=7.5),
    "Crystal": dict(color=(0.72, 0.55, 1.0), power=110, dist=3.5),
    "Window": dict(color=(1.0, 0.70, 0.42), power=90, dist=3.5),
    "String": dict(color=(1.0, 0.62, 0.32), power=70, dist=3.5),
}


def new_collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_props(mats):
    lib = new_collection("COL_PropLibrary")
    masters = {}
    yaws = {}
    for e in L:  # faces no placement can show (camera or sun) are dropped per prop
        yaws.setdefault(e["prop"], []).append(e["yaw"])
    south = fest_kit.south_props(L)
    for name, fn in fest_props.PROPS.items():
        p = fn()
        p.mats = [m if m in mats else m for m in p.mats]
        ob = p.build(lib, mats, yaws.get(name), keep_back=name in south)
        masters[name] = ob
    lib.hide_render = True
    lib.hide_viewport = True
    return masters


def instance(master, coll, name, x, y, z, yaw):
    ob = bpy.data.objects.new(name, master.data)
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, math.radians(yaw))
    coll.objects.link(ob)
    return ob


def place_layout(masters):
    coll = new_collection("COL_Layout")
    lights = new_collection("COL_Lights")
    counts, records = {}, []
    for e in L:
        m = masters[e["prop"]]
        counts[e["prop"]] = counts.get(e["prop"], 0) + 1
        name = e["name"] or f"{e['prop'][3:]} {counts[e['prop']]:02d}"
        ob = instance(m, coll, name, e["x"], e["y"], e["z"], e["yaw"])
        mw = Matrix.Translation((e["x"], e["y"], e["z"])) @ Euler((0, 0, math.radians(e["yaw"]))).to_matrix().to_4x4()
        for child in m.children:
            kind = child.name.split("_")[1]
            cfg = LIGHTS.get(kind, LIGHTS["Lantern"])
            ld = bpy.data.lights.new(f"{name} {child.name}", "POINT")
            ld.color = cfg["color"]; ld.energy = cfg["power"]
            ld.shadow_soft_size = 0.08
            try:
                ld.use_custom_distance = True; ld.cutoff_distance = cfg["dist"]
            except Exception:
                pass
            lo = bpy.data.objects.new(ld.name, ld)
            lo.location = mw @ child.location
            lights.objects.link(lo)
        records.append(dict(name=name, prefab=e["prop"],
                            position=[-e["x"], e["z"], -e["y"]], yaw=-e["yaw"]))
    return records


def setup_camera_and_world(res=(1920, 1080), pct=60):
    sc = bpy.context.scene
    cam_data = bpy.data.cameras.new("CAM_Battle")
    # same as Unity BattleCameraDefaults: perspective, vertical FOV 27, 48 deg down, Unity (0, 26, 23.2)
    cam_data.type = "PERSP"
    cam_data.sensor_fit = "VERTICAL"
    cam_data.angle_y = math.radians(27.0)
    cam_data.clip_start, cam_data.clip_end = 0.1, 200
    cam = bpy.data.objects.new("CAM_Battle", cam_data)
    cam.location = (0, -23.2, 26.0)
    cam.rotation_euler = (math.radians(42.0), 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun_d = bpy.data.lights.new("LGT_Dusk", "SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.80, 0.70)
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("LGT_Dusk", sun_d)
    d = Vector((0.42, 0.62, -0.66)).normalized()
    sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    world = bpy.data.worlds.new("Dusk")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.10, 0.08, 0.20, 1)
    bg.inputs[1].default_value = 0.35
    sc.world = world
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = pct
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError as ex:
        print("engine:", ex)
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    try:
        sc.render.use_freestyle = True
        fs = bpy.context.view_layer.freestyle_settings
        fs.crease_angle = math.radians(128)
        ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Ink")
        ls.select_by_visibility = True
        ls.select_silhouette = ls.select_border = ls.select_crease = True
        if ls.linestyle is None:
            ls.linestyle = bpy.data.linestyles.new("Ink")
        lst = ls.linestyle
        lst.color = (0.09, 0.06, 0.16)
        lst.thickness = 2.2 * pct / 100 * 1.6
        sc.render.line_thickness_mode = "ABSOLUTE"
    except Exception as ex:
        print("freestyle unavailable:", ex)
    return cam


def render(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("rendered", path)


def render_sheet(masters):
    """Contact sheet of every prop on a turntable-ish 3/4 view for QA."""
    sheet = new_collection("COL_Sheet")
    names = [n for n in masters if n not in ("SM_StreetGround", "SM_ArenaFloor")]
    cols = 8
    for i, n in enumerate(names):
        x = (i % cols) * 7.5
        y = (i // cols) * 9.0
        instance(masters[n], sheet, "sheet " + n, x, y, 0, 0)
    for o in bpy.data.collections["COL_Layout"].objects:
        o.hide_render = True
    for o in bpy.data.collections["COL_Lights"].objects:
        o.hide_render = True
    cam = bpy.context.scene.camera
    rows = math.ceil(len(names) / cols)
    cam.data.ortho_scale = cols * 7.5 + 2
    cx, cy = (cols - 1) * 7.5 / 2, (rows - 1) * 9.0 / 2
    cam.location = (cx, cy - 25.05, 26.0 + 2.0)
    bpy.context.scene.render.resolution_y = int(bpy.context.scene.render.resolution_x * (rows * 9.0 + 6) / (cols * 7.5 + 2) * 0.75)
    render(os.path.join(RENDERS, "prop_sheet.png"))
    for o in sheet.objects:
        o.hide_render = True


ONLY = {a[5:] for a in ARGS if a.startswith("only=")}   # export only these props, e.g. only=SM_LanternBollard


def export(masters, records):
    os.makedirs(PROPS_OUT, exist_ok=True)
    for name, ob in masters.items():
        if ONLY and name not in ONLY:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for o in [ob] + list(ob.children):
            o.hide_set(False); o.hide_viewport = False
            o.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(
            filepath=os.path.join(PROPS_OUT, name + ".fbx"), use_selection=True,
            object_types={"MESH", "EMPTY"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
            axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
            mesh_smooth_type="OFF", use_tspace=False, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False,
            path_mode="STRIP", embed_textures=False, use_custom_props=False)
    write_layout(records)
    print("exported", len(ONLY & set(masters)) if ONLY else len(masters), "props,", len(records), "placements")


def write_layout(records):
    with open(LAYOUT_OUT, "w") as f:
        json.dump(dict(arena=dict(width=29.0, depth=12.0), camera=dict(position=[0, 26.0, 23.2], pitch=48.0, fov=27.0, projection="perspective"),
                       props=records), f, indent=1)


def main():
    reset()
    lib_view = None
    mats = make_materials()
    masters = build_props(mats)
    for coll in bpy.context.view_layer.layer_collection.children:
        if coll.name == "COL_PropLibrary":
            lib_view = coll
    records = place_layout(masters)
    setup_camera_and_world()
    stats = {n: (len(o.data.polygons), sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in masters.items()}
    print("PROP_TRIS", json.dumps({k: v[1] for k, v in stats.items()}))
    print("TOTAL_SCENE_TRIS", sum(stats[e["prop"]][1] for e in L))
    if "save" in ARGS:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    if "preview" in ARGS:
        render(os.path.join(RENDERS, "layout_preview.png"))
    if "export" in ARGS:
        if lib_view:
            lib_view.exclude = False
            bpy.data.collections["COL_PropLibrary"].hide_viewport = False
        export(masters, records)
    if "layout" in ARGS and "export" not in ARGS:
        write_layout(records)
        print("layout written,", len(records), "placements")
    if "sheet" in ARGS:
        render_sheet(masters)


main()
