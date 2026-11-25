"""City Festival scene driver, run inside the live Blender through MCP, one phase per call:

    exec(open(".../city_scene.py").read()); build()      # phase 3-5: props into COL_PropLibrary, budget table
    ...; materials()                                     # phase 6: preview toon materials (Unity uses the Festival shaders)
    ...; place()                                         # phase 7: instances on all four sides + socket lights
    ...; world()                                         # phase 8: blue hour key, sky, ink (Freestyle)
    ...; export()                                        # phase 10: one FBX per prop + CityLayout.json

Never calls read_factory_settings: that would unload the MCP add-on of the live session.
"""
import bpy, json, math, os, sys, importlib
from mathutils import Vector, Matrix, Euler

SRC = "/Users/sy/dev/BGMaster/ArtSource/CityFestival/Source"
ROOT = "/Users/sy/dev/BGMaster"
for p in (SRC, os.path.join(ROOT, "ArtSource/StreetFestival/Source")):
    if p not in sys.path:
        sys.path.insert(0, p)
import fest_kit, city_palette, city_layout, city_props  # noqa: E402
for m in (fest_kit, city_palette, city_layout, city_props):
    importlib.reload(m)

TEX = os.path.join(ROOT, "Assets/Art/CityFestival/Textures")
PROPS_OUT = os.path.join(ROOT, "Assets/Art/CityFestival/Props")
LAYOUT_OUT = os.path.join(ROOT, "Assets/Art/CityFestival/CityLayout.json")
RENDERS = os.path.join(ROOT, "ArtSource/CityFestival/Renders")
MATS = ("MAT_City_Colors", "MAT_City_Glow", "MAT_City_Plaza", "MAT_City_Street", "MAT_City_GlowSoft")
# light kinds of the LGT_ sockets (Blender preview; StreetFestivalBuilder-style specs live in the Unity theme)
LIGHTS = {
    "Lamp": ((0.86, 0.92, 1.0), 260, 7.0), "Window": ((1.0, 0.76, 0.50), 90, 3.5),
    "Neon": ((1.0, 0.40, 0.75), 70, 3.0), "NeonPink": ((1.0, 0.35, 0.72), 90, 3.5), "NeonCyan": ((0.35, 0.90, 1.0), 90, 3.5),
    "StagePink": ((1.0, 0.35, 0.80), 220, 6.0), "StageCyan": ((0.35, 0.85, 1.0), 220, 6.0), "Bulb": ((1.0, 0.72, 0.42), 70, 3.5),
}


def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in par.children]:
        par.children.link(c)
    return c


def wipe(c):
    for ob in list(c.objects):
        data = ob.data if ob.type in ("MESH", "LIGHT") else None
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and data.users == 0:      # no orphan datablocks: re-runs keep exact LGT_/SM_ names
            (bpy.data.meshes if isinstance(data, bpy.types.Mesh) else bpy.data.lights).remove(data)


def mats():
    out = {}
    for n in MATS:
        out[n] = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    return out


def yaws():
    y = {}
    for e in city_layout.L:
        y.setdefault(e["prop"], []).append(e["yaw"])
    return y


def build():
    lib = coll("COL_PropLibrary", bpy.data.collections["COL_CityFestival"])
    wipe(lib)
    M, Y = mats(), yaws()
    south = fest_kit.south_props(city_layout.L)
    rows, total = [], 0
    for name, fn in city_props.PROPS.items():
        ob = fn().build(lib, M, Y.get(name), keep_back=name in south)
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        tier = city_props.TIERS.get(name)
        budget = city_props.BUDGET.get(tier)
        n = sum(1 for e in city_layout.L if e["prop"] == name)
        total += tris * n
        rows.append((name, tier or "-", tris, budget or "-", "PASS" if budget is None or tris <= budget else "FAIL", n))
    lib.hide_render = True
    for lc in bpy.context.view_layer.layer_collection.children["COL_CityFestival"].children:
        if lc.name == "COL_PropLibrary":
            lc.hide_viewport = True
    for r in rows:
        print("PROP %-20s tier %-2s tris %5d budget %-5s %s x%d" % r)
    print("FAILS", [r[0] for r in rows if r[4] == "FAIL"], "| scene tris (placed)", total)
    return rows


# ------------------------------------------------------------------ preview materials (phase 6)
SHADE, MID, SUN = (0.30, 0.34, 0.62, 1), (0.62, 0.68, 0.95, 1), (0.98, 0.98, 1.05, 1)


def _img(name, repeat):
    img = bpy.data.images.load(os.path.join(TEX, name + ".png"), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    return img


def _mix(nt, blend, a, b, fac=1.0):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"; n.blend_type = blend
    n.inputs[0].default_value = fac
    ins = [s for s in n.inputs if s.type == "RGBA"]
    for sock, val in ((ins[0], a), (ins[1], b)):
        if isinstance(val, tuple):
            sock.default_value = val
        else:
            nt.links.new(val, sock)
    return [s for s in n.outputs if s.type == "RGBA"][0]


def toon(m, image, repeat=False, glow=False):
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = _img(image, repeat)
    tex.extension = "REPEAT" if repeat else "EXTEND"
    if glow:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 3.0
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        return
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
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
    e[1].position, e[1].color = 0.12, MID
    e3 = e.new(0.42); e3.color = SUN
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    base = _mix(nt, "MULTIPLY", tex.outputs["Color"], ramp.outputs["Color"])
    warm = _mix(nt, "SUBTRACT", s2r.outputs["Color"], (0.55, 0.55, 0.55, 1))
    final = _mix(nt, "ADD", base, _mix(nt, "MULTIPLY", warm, tex.outputs["Color"]), 0.8)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(final, em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])


def materials():
    M = mats()
    toon(M["MAT_City_Colors"], "T_CityColors_BC")
    toon(M["MAT_City_Glow"], "T_CityColors_BC", glow=True)
    toon(M["MAT_City_GlowSoft"], "T_CityColors_BC", glow=True)
    toon(M["MAT_City_Plaza"], "T_CityPlaza_BC")
    toon(M["MAT_City_Street"], "T_CityStreet_BC", repeat=True)
    print("materials", list(M))


# ------------------------------------------------------------------ placement (phase 7)
def place():
    root = bpy.data.collections["COL_CityFestival"]
    zones = {z: coll(f"COL_Geo_{z}", bpy.data.collections["COL_Geo"]) for z in ("Ground", "North", "South", "West", "East", "Overhead")}
    lights = coll("COL_Lights", root)
    for c in list(zones.values()) + [lights]:
        wipe(c)
    lib = {ob.name: ob for ob in bpy.data.collections["COL_PropLibrary"].objects if ob.type == "MESH"}
    counts, records, nl = {}, [], 0
    for e in city_layout.L:
        m = lib[e["prop"]]
        counts[e["prop"]] = counts.get(e["prop"], 0) + 1
        name = e["name"] or f"{e['prop'][3:]} {counts[e['prop']]:02d}"
        ob = bpy.data.objects.new(name, m.data)                    # linked mesh data = instance
        ob.location = (e["x"], e["y"], e["z"])
        ob.rotation_euler = (0, 0, math.radians(e["yaw"]))
        zones[e["zone"] or "Ground"].objects.link(ob)
        mw = Matrix.Translation((e["x"], e["y"], e["z"])) @ Euler((0, 0, math.radians(e["yaw"]))).to_matrix().to_4x4()
        for child in m.children:
            kind = child.name.split("_")[1]
            col, power, dist = LIGHTS.get(kind, LIGHTS["Window"])
            idx = child.name.split(".")[0].split("_")[-1]        # socket number without Blender's .00n suffix
            ld = bpy.data.lights.new(f"LGT_{kind}_{name.replace(' ', '')}_{idx}", "POINT")
            ld.color, ld.energy, ld.shadow_soft_size = col, power, 0.08
            try:
                ld.use_custom_distance = True; ld.cutoff_distance = dist
            except Exception:
                pass
            lo = bpy.data.objects.new(ld.name, ld)
            lo.location = mw @ child.location
            lights.objects.link(lo)
            nl += 1
        records.append(dict(name=name, prefab=e["prop"], zone=e["zone"], position=[-e["x"], e["z"], -e["y"]], yaw=-e["yaw"]))
    blk = bpy.context.view_layer.layer_collection.children["COL_CityFestival"].children.get("COL_Blockout")
    if blk:
        blk.hide_viewport = True
        bpy.data.collections["COL_Blockout"].hide_render = True
    print("placed", len(records), "instances,", nl, "socket lights")
    return records


# ------------------------------------------------------------------ world (phase 8)
RIM_ENERGY = 0.8


def world():
    sc = bpy.context.scene
    old = bpy.data.objects.get("LGT_BlueHour")                    # pre-naming-rule key light
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    sun = bpy.data.objects.get("LGT_Key_BlueHour")
    if sun is None:
        sd = bpy.data.lights.new("LGT_Key_BlueHour", "SUN")
        sun = bpy.data.objects.new("LGT_Key_BlueHour", sd)
        bpy.data.collections["COL_Lights"].objects.link(sun)
    sun.data.energy, sun.data.color, sun.data.angle = 1.9, (0.62, 0.72, 1.0), math.radians(2.0)   # lookdev pass 2
    d = Vector((0.42, 0.62, -0.66)).normalized()                  # same key direction as the street festival
    sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    # rim: the lit storefront block behind the arena, low and warm from the north, no shadows (separation)
    rim = bpy.data.objects.get("LGT_Rim_Storefronts")
    if rim is None:
        rd = bpy.data.lights.new("LGT_Rim_Storefronts", "SUN")
        rim = bpy.data.objects.new("LGT_Rim_Storefronts", rd)
        bpy.data.collections["COL_Lights"].objects.link(rim)
    rim.data.energy, rim.data.color = RIM_ENERGY, (1.0, 0.72, 0.55)
    rim.data.use_shadow = False
    rim.rotation_euler = Vector((0.15, -0.85, -0.5)).normalized().to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.get("BlueHour") or bpy.data.worlds.new("BlueHour")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.07, 0.09, 0.20, 1)
    bg.inputs[1].default_value = 0.4
    sc.world = w
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError as ex:
        print("engine:", ex)
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_percentage = 60
    sc.render.use_freestyle = True
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(128)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Ink")
    ls.select_by_visibility = True
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("Ink")
    ls.linestyle.color = (0.06, 0.06, 0.14)
    ls.linestyle.thickness = 2.0
    print("world ok")


def render(name):
    os.makedirs(RENDERS, exist_ok=True)
    path = os.path.join(RENDERS, name)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("rendered", path)


# ------------------------------------------------------------------ export (phase 10)
def export():
    os.makedirs(PROPS_OUT, exist_ok=True)
    lib = [ob for ob in bpy.data.collections["COL_PropLibrary"].objects if ob.type == "MESH"]
    lc = bpy.context.view_layer.layer_collection.children["COL_CityFestival"].children["COL_PropLibrary"]
    lc.hide_viewport = False; lc.exclude = False
    for ob in lib:
        bpy.ops.object.select_all(action="DESELECT")
        for o in [ob] + list(ob.children):
            o.hide_set(False); o.hide_viewport = False; o.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(
            filepath=os.path.join(PROPS_OUT, ob.name + ".fbx"), use_selection=True,
            object_types={"MESH", "EMPTY"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
            axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
            mesh_smooth_type="OFF", use_tspace=False, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False,
            path_mode="STRIP", embed_textures=False, use_custom_props=False)
    lc.hide_viewport = True
    records = []
    counts = {}
    for e in city_layout.L:
        counts[e["prop"]] = counts.get(e["prop"], 0) + 1
        records.append(dict(name=e["name"] or f"{e['prop'][3:]} {counts[e['prop']]:02d}", prefab=e["prop"], zone=e["zone"],
                            position=[-e["x"], e["z"], -e["y"]], yaw=-e["yaw"]))
    with open(LAYOUT_OUT, "w") as f:
        json.dump(dict(arena=dict(width=29.0, depth=12.0),
                       camera=dict(position=[0, 26.0, 23.2], pitch=48.0, fov=27.0, projection="perspective"),
                       props=records), f, indent=1)
    print("exported", len(lib), "props,", len(records), "placements")
