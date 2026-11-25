"""Steampunk scene driver, run inside the live Blender through MCP, one phase per call:

    exec(open("/Users/sy/dev/BGMaster/ArtSource/Steampunk/Source/steam_scene.py").read()); build()
    ...; materials()          # toon preview materials (Unity uses Festival Cel + Harbor Ink)
    ...; place()              # instances from steam_layout + socket lights
    ...; world()              # late-afternoon brass key (azimuth 200, elevation 35), sky, ink (Freestyle)
    ...; render("g2_battlecam")   # time-stamped capture through CAM_Battle
    ...; render_sheet()       # time-stamped prop sheet capture

Textures are painted beforehand with system python: python3 steam_textures.py.
Never calls read_factory_settings: that would unload the MCP add-on of the live session.
    ...; export()             # G4: one FBX per library mesh (+ LGT_ sockets) and SteampunkLayout.json
"""
import bpy, json, math, os, sys, importlib, time
from mathutils import Vector, Matrix, Euler

SRC = "/Users/sy/dev/BGMaster/ArtSource/Steampunk/Source"
ROOT = "/Users/sy/dev/BGMaster"
for _p in (SRC, os.path.join(ROOT, "ArtSource/StreetFestival/Source")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import fest_kit, steam_palette, steam_landmarks, steam_layout, steam_props  # noqa: E402
for _m in (fest_kit, steam_palette, steam_landmarks, steam_layout, steam_props):
    importlib.reload(_m)

# zone map sun: azimuth 200 deg (SSW, clockwise from +Y north), elevation 35 deg. fest_kit keeps the faces the sun
# lights; set at runtime so the shared kit file stays untouched.
SUN_AZ, SUN_EL = 200.0, 35.0
_a, _e = math.radians(SUN_AZ), math.radians(SUN_EL)
TO_SUN = Vector((math.sin(_a) * math.cos(_e), math.cos(_a) * math.cos(_e), math.sin(_e))).normalized()
fest_kit.TO_SUN = TO_SUN

TEX = os.path.join(ROOT, "Assets/Art/Steampunk/Textures")
RENDERS = os.path.join(ROOT, "ArtSource/Steampunk/Renders")
PROPS_OUT = os.path.join(ROOT, "Assets/Art/Steampunk/Props")
LAYOUT_OUT = os.path.join(ROOT, "Assets/Art/Steampunk/SteampunkLayout.json")
ROOTC = "COL_Steampunk"
LANDMARK_MATS = {n: s["mat"] for n, s in steam_landmarks.LANDMARKS.items()}
MATS = ("MAT_Steam_Colors", "MAT_Steam_Glow", "MAT_Steam_Clouds") + tuple(LANDMARK_MATS.values())
LIGHTS = {  # socket kind -> (colour, Blender W, cutoff m)
    # G3 r1: lamp / boiler reach kept short so no warm pool lands on the arena floor (the boiler bounce at 260 W / 5 m
    # spilled an orange patch on the arena's north-west corner in g3r1_base_20261125-145729.png)
    "Lamp": ((1.0, 0.70, 0.38), 80, 3.0), "Lantern": ((1.0, 0.68, 0.36), 40, 2.5),
    "Boiler": ((1.0, 0.58, 0.28), 90, 0.9),    # warm glow on the SM_BoilerFront face only (reach stops at x ~ -14.9, outside the arena)
}
FAR = {"SM_DistantAirship", "SM_CloudSea"}   # beyond the ink depth: no ink line in the preview (G3 QA r1 items 5, 7)
SKIP = {"SM_ArenaFloor"}          # the arena is part of SM_DeckFloor (same planks, no rectangle)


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
        if data is not None and data.users == 0:
            (bpy.data.meshes if isinstance(data, bpy.types.Mesh) else bpy.data.lights).remove(data)


def mats():
    return {n: bpy.data.materials.get(n) or bpy.data.materials.new(n) for n in MATS}


def yaws():
    y = {}
    for e in steam_layout.L:
        y.setdefault(e["prop"], []).append(e["yaw"])
    return y


def _layer(name):
    def find(lc):
        if lc.name == name:
            return lc
        for ch in lc.children:
            r = find(ch)
            if r:
                return r
    return find(bpy.context.view_layer.layer_collection)


def build():
    lib = coll("COL_PropLibrary", bpy.data.collections[ROOTC])
    wipe(lib)
    M, Y = mats(), yaws()
    south = fest_kit.south_props(steam_layout.L)
    rows, total = [], 0
    for name, fn in steam_props.PROPS.items():
        # Revision 1: parts that turn or slide in Unity (SteampunkMotion) keep every face - the cull is decided per yaw
        # and would leave holes once they rotate. Runtime switch only; fest_kit's file stays untouched.
        fest_kit.KEEP_HIDDEN = name in steam_props.SPIN_PROPS
        try:
            ob = fn().build(lib, M, Y.get(name), keep_back=name in south)
        finally:
            fest_kit.KEEP_HIDDEN = False
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        tier = steam_props.TIERS.get(name)
        budget = steam_props.BUDGET.get(tier)
        n = sum(1 for e in steam_layout.L if e["prop"] == name)
        total += tris * n
        rows.append((name, tier or "-", tris, budget or "-", "PASS" if budget is None or tris <= budget else "FAIL", n))
    lib.hide_render = True
    lc = _layer("COL_PropLibrary")
    if lc:
        lc.hide_viewport = True
    for r in rows:
        print("PROP %-20s tier %-2s tris %5d budget %-5s %s x%d" % r)
    missing = sorted({e["prop"] for e in steam_layout.L} - set(steam_props.PROPS) - SKIP)
    print("FAILS", [r[0] for r in rows if r[4] == "FAIL"], "| scene tris (placed)", total, "| layout props without a mesh", missing)
    return rows


# ------------------------------------------------------------------ preview materials
# cel tints: cool lavender-blue shade (never black), warm brass sun (PRODUCTION.md 화풍)
SHADE, MID, SUN = (0.42, 0.42, 0.68, 1), (0.50, 0.54, 1.0, 1), (1.04, 0.98, 0.88, 1)   # G3 r1 lookdev pass 2 (one variable: MID tint, was 0.60, 0.60, 0.88): cast shadows read cool blue-violet like Apricot Harbor
SUN_BAND = 0.36     # ramp position where the sun tint starts (G3 r1 baseline; a lookdev pass may change ONE value)


def _img(name):
    img = bpy.data.images.load(os.path.join(TEX, name + ".png"), check_existing=True)
    img.reload()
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
    tex.image = _img(image)
    tex.extension = "REPEAT" if repeat else "EXTEND"
    if glow:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 2.5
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
    e[1].position, e[1].color = 0.1, MID
    e3 = e.new(SUN_BAND); e3.color = SUN
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    base = _mix(nt, "MULTIPLY", tex.outputs["Color"], ramp.outputs["Color"])
    warm = _mix(nt, "SUBTRACT", s2r.outputs["Color"], (0.5, 0.5, 0.5, 1))
    final = _mix(nt, "ADD", base, _mix(nt, "MULTIPLY", warm, tex.outputs["Color"]), 0.6)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(final, em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])


def materials():
    M = mats()
    toon(M["MAT_Steam_Colors"], "T_SteamColors_BC")
    toon(M["MAT_Steam_Glow"], "T_SteamColors_BC", glow=True)
    for name, spec in steam_landmarks.LANDMARKS.items():
        toon(M[spec["mat"]], spec["tex"], repeat=(name == "DeckFloor"))
    toon(M["MAT_Steam_Clouds"], "T_SteamClouds_BC", repeat=True)
    print("materials", list(M))


# ------------------------------------------------------------------ placement
def place():
    root = bpy.data.collections[ROOTC]
    zones = {z: coll(f"COL_Geo_{z}", bpy.data.collections["COL_Geo"]) for z in ("Ground", "North", "South", "West", "East", "Overhead")}
    lights = coll("COL_Lights", root)
    far = coll("COL_Geo_Far", bpy.data.collections["COL_Geo"])
    wipe(far)
    for c in list(zones.values()):
        wipe(c)
    for ob in list(lights.objects):                  # keep the key / rim suns, drop the socket lights
        if ob.type == "LIGHT" and ob.data.type == "POINT":
            d = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if d.users == 0:
                bpy.data.lights.remove(d)
    lib = {ob.name: ob for ob in bpy.data.collections["COL_PropLibrary"].objects if ob.type == "MESH"}
    counts, records, nl = {}, [], 0
    for e in steam_layout.L:
        if e["prop"] in SKIP or e["prop"] not in lib:
            continue
        m = lib[e["prop"]]
        counts[e["prop"]] = counts.get(e["prop"], 0) + 1
        name = e["name"] or f"{e['prop'][3:]} {counts[e['prop']]:02d}"
        ob = bpy.data.objects.new(name, m.data)
        ob.location = (e["x"], e["y"], e["z"])
        ob.rotation_euler = (0, 0, math.radians(e["yaw"]))
        zone = e["zone"] if e["zone"] in zones else "Ground"
        if e["prop"] in FAR:
            far.objects.link(ob)                  # beyond the ink distance (Unity Harbor Ink skips depth > 68 m)
        else:
            zones[zone].objects.link(ob)
        if e["prop"].startswith("SM_Steam") or e["prop"] in ("SM_CalliopePuff", "SM_PneumaticTube", "SM_TubeCapsule"):
            ob.visible_shadow = False             # steam never casts shadows (Unity: ShadowCastingMode.Off)
        mw = Matrix.Translation((e["x"], e["y"], e["z"])) @ Euler((0, 0, math.radians(e["yaw"]))).to_matrix().to_4x4()
        for child in m.children:
            kind = child.name.split("_")[1]
            col, power, dist = LIGHTS.get(kind, LIGHTS["Lamp"])
            idx = child.name.split(".")[0].split("_")[-1]
            ld = bpy.data.lights.new(f"LGT_{kind}_{name.replace(' ', '')}_{idx}", "POINT")
            ld.color, ld.energy, ld.shadow_soft_size = col, power, 0.08
            ld.use_shadow = False
            try:
                ld.use_custom_distance = True; ld.cutoff_distance = dist
            except Exception:
                pass
            lo = bpy.data.objects.new(ld.name, ld)
            lo.location = mw @ child.location
            lights.objects.link(lo)
            nl += 1
        records.append(dict(name=name, prefab=e["prop"], zone=e["zone"], position=[-e["x"], e["z"], -e["y"]], yaw=-e["yaw"]))
    for cname in ("COL_Blockout", "COL_Reference"):
        c = bpy.data.collections.get(cname)
        if c:
            c.hide_render = True
            lc = _layer(cname)
            if lc:
                lc.hide_viewport = True
    tidy()
    print("placed", len(records), "instances,", nl, "socket lights")
    return records


def tidy():
    """Drop orphan SM_ meshes of earlier builds and give each library mesh its prop's exact name (FBX export, G4)."""
    for me in [m for m in bpy.data.meshes if m.users == 0 and m.name.startswith("SM_")]:
        bpy.data.meshes.remove(me)
    for ob in bpy.data.collections["COL_PropLibrary"].objects:
        if ob.type == "MESH" and ob.data.name != ob.name:
            ob.data.name = ob.name
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ world
def world():
    sc = bpy.context.scene
    lights = bpy.data.collections["COL_Lights"]
    # lighting skill naming (G3 r1): LGT_Key_Sun = the late-afternoon sun (zone map az 200, el 35);
    # LGT_Rim_Back = cool light from the bright sky behind (north-east), edge separation (Dragon Prince rim);
    # fill = the world sky (WLD_Steampunk). Socket lights LGT_<Kind>_* = gas lamps / lanterns / boiler glow.
    for oldname, newname in (("LGT_Sun", None), ("LGT_Key_LateAfternoon", "LGT_Key_Sun"), ("LGT_Rim_Sky", "LGT_Rim_Back")):
        old = bpy.data.objects.get(oldname)
        if old and newname and not bpy.data.objects.get(newname):
            old.name = newname; old.data.name = newname
        elif old:
            d = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if d.users == 0:
                bpy.data.lights.remove(d)
    sun = bpy.data.objects.get("LGT_Key_Sun")
    if sun is None:
        sun = bpy.data.objects.new("LGT_Key_Sun", bpy.data.lights.new("LGT_Key_Sun", "SUN"))
        lights.objects.link(sun)
    sun.data.energy, sun.data.color, sun.data.angle = 3.2, (1.0, 0.84, 0.62), math.radians(0.4)   # G3 r1 lookdev pass 3 (one variable: sun angle, was 1.5): crisp cel cast shadows like Apricot Harbor
    sun.rotation_euler = (-TO_SUN).to_track_quat("-Z", "Y").to_euler()
    rim = bpy.data.objects.get("LGT_Rim_Back")
    if rim is None:
        rim = bpy.data.objects.new("LGT_Rim_Back", bpy.data.lights.new("LGT_Rim_Back", "SUN"))
        lights.objects.link(rim)
    rim.data.energy, rim.data.color, rim.data.use_shadow = 0.7, (0.70, 0.74, 1.0), False
    rim.rotation_euler = Vector((-0.3, -0.8, -0.5)).normalized().to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.get("WLD_Steampunk") or bpy.data.worlds.new("WLD_Steampunk")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.86, 0.74, 0.86, 1)
    bg.inputs[1].default_value = 0.14                              # G3 r2 lookdev (one variable: key/fill ratio, sky fill 0.22 -> 0.14): deeper cool shade accents; G3 lookdev 3 was 0.5 -> 0.22
    sc.world = w
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError as ex:
        print("engine:", ex)
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 60
    sc.render.use_freestyle = True
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(128)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Ink")
    ls.select_by_visibility = True
    far = bpy.data.collections.get("COL_Geo_Far")
    if far:
        ls.select_by_collection, ls.collection, ls.collection_negation = True, far, "EXCLUSIVE"
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("Ink")
    ls.linestyle.color = (0.10, 0.13, 0.23)                       # Harbor Ink colour
    ls.linestyle.thickness = 3.2                                 # lookdev 2: Harbor Ink weight (was 2.0)
    sc.camera = bpy.data.objects["CAM_Battle"]
    print("world ok")


def _stamp():
    return time.strftime("%Y%m%d-%H%M%S")


def render(tag="g2_battlecam"):
    os.makedirs(RENDERS, exist_ok=True)
    sc = bpy.context.scene
    sc.camera = bpy.data.objects["CAM_Battle"]
    path = os.path.join(RENDERS, f"{tag}_{_stamp()}.png")
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("rendered", path)
    return path


def render_sheet(tag="g2_propsheet", cols=8, sx=7.0, sy=10.0, skip=("SM_DeckFloor", "SM_Apron", "SM_MachineBase",
                 "SM_TowerPlinth", "SM_CloudSea", "SM_DeckEdgeTruss", "SM_MooringLines")):
    """Contact sheet of the props through a 3/4 ortho camera, written as <tag>_<stamp>.png. Ground plates and the
    world-space line set are left out (they are judged in the battle-camera capture). Big props scaled down."""
    sc = bpy.context.scene
    root = bpy.data.collections[ROOTC]
    sheet = coll("COL_Sheet", root)
    wipe(sheet)
    sheet.hide_render = False
    lib = [ob for ob in bpy.data.collections["COL_PropLibrary"].objects if ob.type == "MESH" and ob.name not in skip]
    hidden = []
    for c in bpy.data.collections:
        if c.name.startswith("COL_Geo") or c.name in ("COL_Blockout", "COL_Reference"):
            if not c.hide_render:
                c.hide_render = True
                hidden.append(c)
    for i, m in enumerate(lib):
        dims = m.dimensions
        s = min(1.0, 5.0 / max(dims.x, dims.y, 1e-3), 6.0 / max(dims.z, 1e-3))
        ob = bpy.data.objects.new("sheet " + m.name, m.data)
        bc = sum((Vector(c) for c in m.bound_box), Vector()) / 8
        ob.scale = (s, s, s)
        ob.location = ((i % cols) * sx - bc.x * s, -(i // cols) * sy - bc.y * s, -min(c[2] for c in m.bound_box) * s)
        sheet.objects.link(ob)
    rows = math.ceil(len(lib) / cols)
    cam = bpy.data.objects.get("CAM_Sheet") or bpy.data.objects.new("CAM_Sheet", bpy.data.cameras.new("CAM_Sheet"))
    if cam.name not in bpy.data.collections["COL_Cameras"].objects:
        bpy.data.collections["COL_Cameras"].objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = cols * sx + 2
    cam.data.clip_end = 500
    cx, cy = (cols - 1) * sx / 2, -(rows - 1) * sy / 2
    tilt = math.radians(50)                                     # 50 deg from straight down, from the south
    cam.rotation_euler = (tilt, 0, 0)
    fwd = Vector((0, math.sin(tilt), -math.cos(tilt)))
    cam.location = Vector((cx, cy, 2.5)) - fwd * 60
    old_cam, old_res = sc.camera, (sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage)
    sc.camera = cam
    vis_h = rows * sy * math.cos(tilt) + 6.0 * math.sin(tilt) + 4
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2400, int(2400 * vis_h / (cols * sx + 2)), 100
    path = os.path.join(RENDERS, f"{tag}_{_stamp()}.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    sc.camera = old_cam
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = old_res
    sheet.hide_render = True
    for c in hidden:
        c.hide_render = False
    print("sheet", path, len(lib), "props")
    return path


# ------------------------------------------------------------------ export (G4)
def layout_records():
    """Layout entries in Unity space, same naming as place(): position [-x, z, -y], yaw -yaw."""
    lib = {ob.name for ob in bpy.data.collections["COL_PropLibrary"].objects if ob.type == "MESH"}
    counts, records = {}, []
    for e in steam_layout.L:
        if e["prop"] in SKIP or e["prop"] not in lib:
            continue
        counts[e["prop"]] = counts.get(e["prop"], 0) + 1
        name = e["name"] or f"{e['prop'][3:]} {counts[e['prop']]:02d}"
        records.append(dict(name=name, prefab=e["prop"], zone=e["zone"], position=[-e["x"], e["z"], -e["y"]], yaw=-e["yaw"]))
    return records


def export():
    """One FBX per library mesh plus its LGT_ socket empties (project overrides: -Z forward, Y up, baked space
    transform, FBX_SCALE_UNITS, smoothing OFF = custom normals, path_mode STRIP, no embedded textures), then the layout
    JSON for ThemeSceneBuilder. Reference objects (COL_Reference / COL_Blockout) are never exported."""
    os.makedirs(PROPS_OUT, exist_ok=True)
    lib = [ob for ob in bpy.data.collections["COL_PropLibrary"].objects if ob.type == "MESH"]
    lc = _layer("COL_PropLibrary")
    was_hidden, was_excluded = lc.hide_viewport, lc.exclude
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
    lc.hide_viewport, lc.exclude = was_hidden, was_excluded
    records = layout_records()
    with open(LAYOUT_OUT, "w") as f:
        json.dump(dict(arena=dict(width=29.0, depth=12.0),
                       camera=dict(position=[0, 26.0, 23.2], pitch=48.0, fov=27.0, projection="perspective"),
                       props=records), f, indent=1)
    print("exported", len(lib), "props,", len(records), "placements ->", PROPS_OUT, LAYOUT_OUT)
    return len(lib), len(records)
