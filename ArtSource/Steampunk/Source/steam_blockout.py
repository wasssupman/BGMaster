"""G1 blockout for the Steampunk airship dock, run inside the live Blender through MCP:

    exec(open("/Users/sy/dev/BGMaster/ArtSource/Steampunk/Source/steam_blockout.py").read())
    render_capture()        # optional: writes Renders/g1_blockout_<stamp>.png through CAM_Battle

Builds the COL_Steampunk hierarchy, the battle camera, a 1.8 m scale figure, the arena outline, greybox ground
and one box per layout entry (steam_layout.FOOTPRINT), coloured by zone, plus the SSW sun from the zone map.
Never resets factory settings (that would unload the MCP add-on).
"""
import bpy, math, os, sys, importlib, time
from mathutils import Vector

SRC = "/Users/sy/dev/BGMaster/ArtSource/Steampunk/Source"
RENDERS = "/Users/sy/dev/BGMaster/ArtSource/Steampunk/Renders"
sys.path.insert(0, SRC)
import steam_layout  # noqa: E402
importlib.reload(steam_layout)

ZONE_COLOR = {"North": (0.55, 0.62, 0.95, 1), "South": (1.0, 0.55, 0.2, 1), "West": (0.35, 0.85, 0.75, 1),
              "East": (0.95, 0.45, 0.75, 1), "Overhead": (1.0, 0.9, 0.4, 1), "Background": (0.85, 0.85, 0.95, 1)}
GROUND_COLOR = {"SM_DeckFloor": (0.55, 0.38, 0.24, 1), "SM_ArenaFloor": (0.55, 0.38, 0.24, 1),   # same planks as the deck
                "SM_TowerPlinth": (0.30, 0.34, 0.36, 1),
                "SM_Apron": (0.36, 0.40, 0.42, 1), "SM_MachineBase": (0.30, 0.34, 0.36, 1),
                "SM_DeckEdgeTruss": (0.25, 0.28, 0.32, 1), "SM_CloudSea": (0.95, 0.78, 0.80, 1)}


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
    root = coll("COL_Steampunk")
    out = {n: coll(n, root) for n in ("COL_Reference", "COL_Blockout", "COL_Geo", "COL_PropLibrary", "COL_Lights", "COL_Cameras")}
    for z in ("Ground", "North", "South", "West", "East", "Overhead"):
        out[f"COL_Geo_{z}"] = coll(f"COL_Geo_{z}", out["COL_Geo"])
    return out


def flat_material(name, color):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = color
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = 1.0
    return m


def box(name, w, d, h, c, mat):
    me = bpy.data.meshes.new(name)
    v = [(x * w / 2, y * d / 2, z * h) for z in (0, 1) for y in (-1, 1) for x in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (1, 5, 7, 3), (3, 7, 6, 2), (2, 6, 4, 0)]
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    return ob


def envelope(name, w, d, h, c, mat):
    """Box body with narrowed end caps: full section over the middle, the last 1.5 m each end tapers to 50%."""
    me = bpy.data.meshes.new(name)
    xs = (-w / 2, -w / 2 + 1.5, w / 2 - 1.5, w / 2)
    k = (0.5, 1.0, 1.0, 0.5)
    v = []
    for x, t in zip(xs, k):
        for (y, z) in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
            v.append((x, y * d / 2 * t, h / 2 + (z - 0.5) * h * t))
    f = [(0, 3, 2, 1), (12, 13, 14, 15)]
    for i in range(3):
        a = i * 4
        for j in range(4):
            f.append((a + j, a + (j + 1) % 4, a + 4 + (j + 1) % 4, a + 4 + j))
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
    cd.clip_start, cd.clip_end = 0.1, 400
    cam.location = (0, -23.2, 26.0)
    cam.rotation_euler = (math.radians(42.0), 0, 0)
    bpy.context.scene.camera = cam
    return cam


def sun(c, azimuth=200.0, elevation=35.0):
    """Zone map: sun from the SSW (azimuth ~200 deg, clockwise from +Y north), at least 35 deg high."""
    ob = bpy.data.objects.get("LGT_Sun")
    if ob is None:
        ob = bpy.data.objects.new("LGT_Sun", bpy.data.lights.new("LGT_Sun", "SUN"))
        c.objects.link(ob)
    a, e = math.radians(azimuth), math.radians(elevation)
    to_sun = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    ob.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    ob.data.energy = 4.0
    ob.data.color = (1.0, 0.86, 0.66)
    ob.data.angle = math.radians(1.0)
    return ob


def arena_outline(c):
    """Thin red frame on the battle-area line (reference only, never exported)."""
    m = flat_material("MAT_Ref_ArenaLine", (0.9, 0.05, 0.05, 1))
    for n, (x, y, w, d) in enumerate(((0, 6, 29, 0.06), (0, -6, 29, 0.06), (14.5, 0, 0.06, 12), (-14.5, 0, 0.06, 12))):
        ob = box(f"REF_ArenaLine_{n}", w, d, 0.02, c, m)
        ob.location = (x, y, 0.01)


def run():
    C = hierarchy()
    clear(C["COL_Blockout"]); clear(C["COL_Reference"])
    camera(C["COL_Cameras"])
    sun(C["COL_Lights"])
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.unit_settings.system = "METRIC"; sc.unit_settings.scale_length = 1.0
    w = sc.world or bpy.data.worlds.new("WLD_Steampunk")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.75, 0.68, 0.85, 1)
    bg.inputs["Strength"].default_value = 0.6
    fig = box("REF_Human_1p8m", 0.5, 0.5, 1.8, C["COL_Reference"], flat_material("MAT_Ref_Human", (0.1, 0.9, 0.2, 1)))
    fig.location = (-11.0, -3.5, 0.0)
    arena_outline(C["COL_Reference"])
    n = 0
    for e in steam_layout.L:
        if e["prop"] == "SM_MooringLines" or e["prop"].startswith("SM_Steam"):        # world-space line set (G2), no greybox
            continue
        w_, d_, h_ = steam_layout.FOOTPRINT[e["prop"]]
        zone = e["zone"]
        if zone == "Ground":
            mat = flat_material(f"MAT_Blockout_{e['prop'][3:]}", GROUND_COLOR[e["prop"]])
            z0 = e["z"] - h_ if e["prop"] != "SM_DeckEdgeTruss" else e["z"]
        else:
            mat = flat_material(f"MAT_Blockout_{zone}", ZONE_COLOR[zone])
            z0 = e["z"]
        if e["prop"] == "SM_Envelope":
            ob = envelope(f"BLK_{e['prop'][3:]}_{n:02d}", w_, d_, h_, C["COL_Blockout"], mat)
        else:
            ob = box(f"BLK_{e['prop'][3:]}_{n:02d}", w_, d_, h_, C["COL_Blockout"], mat)
        ob.location = (e["x"], e["y"], z0)
        ob.rotation_euler = (0, 0, math.radians(e["yaw"]))
        n += 1
    print("blockout boxes", n, "layout entries", len(steam_layout.L))


def render_capture(tag="g1_blockout"):
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        try:
            sc.render.engine = "BLENDER_EEVEE"
        except TypeError as err:
            print("engine", err)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = os.path.join(RENDERS, f"{tag}_{stamp}.png")
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("capture", path)
    return path


run()
