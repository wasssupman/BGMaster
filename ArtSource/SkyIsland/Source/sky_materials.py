"""SkyIsland docx step 03: floor and shared materials.

Ground: base colour -> low-frequency colour variation -> low-res repeating patterns (Codex tiles: grass, stone, path)
-> masks (colour attribute 'Mask': R rim, G stone plaza, B worn path; edges broken by noise). Baked to one texture
(T_SI_Ground) on the floor's planar UV, because the shared Unity cel shader uses vertex colour for sway.
Cliff / Stone / Bark / Grass / PropSide / PropTop: shared tiling materials on metre-based UVs. No PBR.

Redo 2026-12-02 (user: first draft "쓰레기 수준"): the bake is 4096 px (34 m -> 120 px/m; the first draft's 60 px/m
blurred the paving), the paving repeats every 2.4 m (concept-sized stones), the grass / stone edges are clumpy
(two noises, a narrow step) instead of a wide blur, and an ambient-occlusion bake of the dressed island darkens the
ground at the foot of every prop (the concept's contact shading). Run it after sky_assemble.py.

    p = "/Users/sy/dev/BGMaster/ArtSource/SkyIsland/Source/sky_materials.py"
    exec(open(p).read(), {"__name__": "__main__", "__file__": p})
"""
from pathlib import Path

import bpy

THEME = Path(__file__).resolve().parents[1]
TEX = THEME / "Textures"
GROUND_PX = 4096
AO_PX = 2048
GRASS_GAIN = (1.68, 1.47, 0.59, 1.0)    # linear, after the desaturation (measured: Unity capture vs concept; polish 1
                                        # 1d: lawn 8-15 % under the concept -> R x 1.21, G x 1.26 linear)
FLOOR_OBJECTS = ("TER_Island_Main", "TER_Terrace")


def image(name, colorspace="sRGB"):
    img = bpy.data.images.get(name)
    path = TEX / f"{name}.png"
    if img is None or Path(bpy.path.abspath(img.filepath)) != path:
        img = bpy.data.images.load(str(path), check_existing=True)
        img.name = name
    img.colorspace_settings.name = colorspace
    return img


def fresh(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    return m, nt, bsdf


def tiling(name, img_name, scale=(1.0, 1.0)):
    """Shared tiling material on the mesh's UVMap (UV already in tile units)."""
    m, nt, bsdf = fresh(name)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image(img_name)
    nt.links.new(uv.outputs[0], mp.inputs[0])
    nt.links.new(mp.outputs[0], tex.inputs[0])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def ground_source():
    """The layered ground the bake reads (Blender only)."""
    m, nt, bsdf = fresh("M_SI_Ground_Source")
    N, L = nt.nodes, nt.links

    def node(kind, **inputs):
        n = N.new(kind)
        for k, v in inputs.items():
            n.inputs[k].default_value = v
        return n

    pos = N.new("ShaderNodeNewGeometry").outputs["Position"]

    def sample(img_name, metres, angle=0.0, offset=(0.0, 0.0, 0.0)):
        src = pos
        if angle:
            rot = N.new("ShaderNodeVectorRotate")
            rot.rotation_type = "Z_AXIS"
            rot.inputs["Angle"].default_value = angle
            L.new(pos, rot.inputs["Vector"])
            add = node("ShaderNodeVectorMath")
            add.operation = "ADD"
            add.inputs[1].default_value = offset
            L.new(rot.outputs[0], add.inputs[0])
            src = add.outputs[0]
        sc = node("ShaderNodeVectorMath")
        sc.operation = "DIVIDE"
        sc.inputs[1].default_value = (metres, metres, 1)
        L.new(src, sc.inputs[0])
        t = N.new("ShaderNodeTexImage")
        t.image = image(img_name)
        L.new(sc.outputs[0], t.inputs[0])
        return t.outputs["Color"]

    def tile(img_name, metres):
        """Two samples of the pattern (the second turned and shifted), switched by a soft noise: no visible repeat."""
        a = sample(img_name, metres)
        b = sample(img_name, metres, 1.31, (metres * 0.37, metres * 0.71, 0.0))
        sel = node("ShaderNodeMapRange")
        sel.interpolation_type = "SMOOTHSTEP"
        sel.inputs["From Min"].default_value, sel.inputs["From Max"].default_value = 0.44, 0.56
        n = node("ShaderNodeTexNoise", Scale=0.21, Detail=2.0, Roughness=0.5)
        L.new(pos, n.inputs["Vector"])
        L.new(n.outputs["Fac"], sel.inputs["Value"])
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        L.new(sel.outputs["Result"], mx.inputs["Factor"])
        L.new(a, mx.inputs[6])
        L.new(b, mx.inputs[7])
        return mx.outputs[2]

    # paving 3.6 m: about 1 m stones as in the concept (2.4 m read as a fine grid of tiles)
    # polish 1: the plaza earth is its own crisp painting (T_SI_Plaza, worn flagstones ~1 m); T_SI_Stone is now the
    # bare block-top stone
    grass, stone, path = tile("T_SI_Grass", 3.2), tile("T_SI_Plaza", 3.2), tile("T_SI_Plaza", 2.6)

    mask = N.new("ShaderNodeVertexColor")
    mask.layer_name = "Mask"
    sep = N.new("ShaderNodeSeparateColor")
    L.new(mask.outputs["Color"], sep.inputs[0])

    def noise(scale, detail):
        n = node("ShaderNodeTexNoise", Scale=scale, Detail=detail, Roughness=0.55)
        L.new(pos, n.inputs["Vector"])
        return n.outputs["Fac"]

    def broken(chan, n_out, lo, hi, amount, fine=None, fine_amount=0.0):
        """Mask edge broken by noise: smoothstep(lo, hi, chan + (noise - 0.5) * amount [+ (fine - 0.5) * f])."""
        a = node("ShaderNodeMath")
        a.operation = "SUBTRACT"
        a.inputs[1].default_value = 0.5
        L.new(n_out, a.inputs[0])
        b = node("ShaderNodeMath")
        b.operation = "MULTIPLY_ADD"
        b.inputs[1].default_value = amount
        L.new(a.outputs[0], b.inputs[0])
        L.new(chan, b.inputs[2])
        if fine is not None:                           # small scallops: the clumpy edge of grass over stone
            fa = node("ShaderNodeMath")
            fa.operation = "SUBTRACT"
            fa.inputs[1].default_value = 0.5
            L.new(fine, fa.inputs[0])
            fb = node("ShaderNodeMath")
            fb.operation = "MULTIPLY_ADD"
            fb.inputs[1].default_value = fine_amount
            L.new(fa.outputs[0], fb.inputs[0])
            L.new(b.outputs[0], fb.inputs[2])
            b = fb
        s = node("ShaderNodeMapRange")
        s.interpolation_type = "SMOOTHSTEP"
        s.inputs["From Min"].default_value, s.inputs["From Max"].default_value = lo, hi
        L.new(b.outputs[0], s.inputs["Value"])
        return s.outputs["Result"]

    breakup = noise(0.55, 4.0)
    fine = noise(2.6, 6.0)
    plaza = broken(sep.outputs[1], breakup, 0.30, 0.70, 0.8, fine, 0.6)      # polish 1: soft, mottled edge
    # grass patches breaking into the plaza (concept: grass spreads over the stone in big clumpy patches)
    pv = node("ShaderNodeMath")
    pv.operation = "MULTIPLY_ADD"
    pv.inputs[1].default_value = 0.22
    L.new(fine, pv.inputs[0])
    L.new(noise(0.26, 2.0), pv.inputs[2])
    patches = node("ShaderNodeMapRange")
    patches.interpolation_type = "SMOOTHSTEP"
    patches.inputs["From Min"].default_value, patches.inputs["From Max"].default_value = 0.68, 0.80
    patches.inputs["To Min"].default_value, patches.inputs["To Max"].default_value = 1.0, 0.35   # faint smudges
    L.new(pv.outputs[0], patches.inputs["Value"])
    pl = node("ShaderNodeMath")
    pl.operation = "MULTIPLY"
    L.new(plaza, pl.inputs[0])
    L.new(patches.outputs["Result"], pl.inputs[1])
    plaza = pl.outputs[0]
    worn = broken(sep.outputs[2], noise(0.9, 3.0), 0.45, 0.55, 0.8, fine, 0.3)
    rim = broken(sep.outputs[0], breakup, 0.45, 0.9, 0.5)

    def mix(fac, a, b):
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        L.new(fac, mx.inputs["Factor"])
        L.new(a, mx.inputs[6])
        L.new(b, mx.inputs[7])
        return mx.outputs[2]

    # stone sunk under the paint: pull the slab pattern halfway to its mean colour (style guide: calm middle floor)
    calm = N.new("ShaderNodeMix")
    calm.data_type = "RGBA"
    calm.inputs["Factor"].default_value = 0.2        # the plaza painting is already calm; a little more
    calm.inputs[7].default_value = (0.587, 0.312, 0.232, 1)
    L.new(stone, calm.inputs[6])
    stone = calm.outputs[2]
    # olive patches in the grass so it is not one flat yellow-green
    olive_f = node("ShaderNodeMapRange")
    olive_f.interpolation_type = "SMOOTHSTEP"
    olive_f.inputs["From Min"].default_value, olive_f.inputs["From Max"].default_value = 0.50, 0.58
    olive_f.inputs["To Max"].default_value = 0.85
    L.new(noise(0.16, 2.0), olive_f.inputs["Value"])
    olive = node("ShaderNodeMix")
    olive.data_type = "RGBA"
    olive.blend_type = "MULTIPLY"
    olive.inputs[7].default_value = (0.62, 0.78, 0.55, 1)
    L.new(olive_f.outputs["Result"], olive.inputs["Factor"])
    L.new(grass, olive.inputs[6])
    grass = olive.outputs[2]
    # grade the Codex grass to the concept's muted olive-ochre (sRGB 168, 148, 75): less saturated, warmer
    hs = N.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 0.62
    hs.inputs["Hue"].default_value = 0.485
    L.new(grass, hs.inputs["Color"])
    gain = node("ShaderNodeMix")
    gain.data_type = "RGBA"
    gain.blend_type = "MULTIPLY"
    gain.inputs["Factor"].default_value = 1.0
    gain.inputs[7].default_value = GRASS_GAIN
    L.new(hs.outputs["Color"], gain.inputs[6])
    grass = gain.outputs[2]
    # polish 1: sun pools and shaded olive in the lawn (the concept's grass has bright yellow-green patches)
    sun_f = node("ShaderNodeMapRange")
    sun_f.interpolation_type = "SMOOTHSTEP"
    sun_f.inputs["From Min"].default_value, sun_f.inputs["From Max"].default_value = 0.42, 0.66
    L.new(noise(0.2, 2.5), sun_f.inputs["Value"])
    sun_ramp = N.new("ShaderNodeValToRGB")
    sun_ramp.color_ramp.elements[0].color = (0.88, 0.90, 0.84, 1)
    sun_ramp.color_ramp.elements[1].color = (1.22, 1.18, 0.78, 1)
    L.new(sun_f.outputs["Result"], sun_ramp.inputs[0])
    sun = node("ShaderNodeMix")
    sun.data_type = "RGBA"
    sun.blend_type = "MULTIPLY"
    sun.inputs["Factor"].default_value = 1.0
    L.new(grass, sun.inputs[6])
    L.new(sun_ramp.outputs[0], sun.inputs[7])
    grass = sun.outputs[2]
    gcalm = N.new("ShaderNodeMix")                   # quieter strokes: under the slant they read as streaks
    gcalm.data_type = "RGBA"
    gcalm.inputs["Factor"].default_value = 0.3
    L.new(grass, gcalm.inputs[6])
    blur = sample("T_SI_Grass", 3.2 * 9.0)           # the same painting nine times larger: its own soft mean
    L.new(blur, gcalm.inputs[7])
    grass = gcalm.outputs[2]
    col = mix(plaza, grass, stone)
    col = mix(worn, col, path)
    # rim: grass thickens toward the lip and darkens a little
    rim_grass = node("ShaderNodeMix")
    rim_grass.data_type = "RGBA"
    rim_grass.blend_type = "MULTIPLY"
    rim_grass.inputs["Factor"].default_value = 1.0
    rim_grass.inputs[7].default_value = (0.82, 0.86, 0.80, 1)
    L.new(grass, rim_grass.inputs[6])
    col = mix(rim, col, rim_grass.outputs[2])
    # low-frequency colour variation: ~10 m blobs, warm/cool
    low = noise(0.09, 1.0)
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.84, 0.90, 1.0, 1)
    ramp.color_ramp.elements[1].color = (1.10, 1.04, 0.88, 1)
    L.new(low, ramp.inputs[0])
    var = node("ShaderNodeMix")
    var.data_type = "RGBA"
    var.blend_type = "MULTIPLY"
    var.inputs["Factor"].default_value = 1.0
    L.new(col, var.inputs[6])
    L.new(ramp.outputs[0], var.inputs[7])
    L.new(var.outputs[2], bsdf.inputs["Base Color"])
    return m, nt


def _bake(floors, mat_slot0, img, kind, samples):
    nt = mat_slot0.node_tree
    tgt = nt.nodes.new("ShaderNodeTexImage")
    tgt.image = img
    nt.nodes.active = tgt
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.bake.margin = 8
    sc.render.bake.use_clear = True
    if kind == "DIFFUSE":
        sc.render.bake.use_pass_direct = False
        sc.render.bake.use_pass_indirect = False
        sc.render.bake.use_pass_color = True
    bpy.ops.object.select_all(action="DESELECT")
    for ob in floors:
        ob.hide_viewport = False
        ob.select_set(True)
    bpy.context.view_layer.objects.active = floors[0]
    bpy.ops.object.bake(type=kind, save_mode="INTERNAL")
    nt.nodes.remove(tgt)


def _img(name, px):
    img = bpy.data.images.get(name)
    if img is None or tuple(img.size) != (px, px):
        if img:
            bpy.data.images.remove(img)
        img = bpy.data.images.new(name, px, px, alpha=False, float_buffer=(name == "SI_AO_tmp"))
    return img


def bake_ground(src_mat, ao_strength=0.42):
    """Bake the layered ground (diffuse colour) and the dressed island's ambient occlusion on the floor UVMap;
    T_SI_Ground = colour x (1 - strength x (1 - AO)), the AO softened (contact shading, not grain)."""
    import numpy as np
    sc = bpy.context.scene
    engine = sc.render.engine
    sc.render.engine = "CYCLES"
    floors = [bpy.data.objects[n] for n in FLOOR_OBJECTS]
    plain = bpy.data.materials.get("BLK_Cliff")          # no image node: the bake must not write into other slots
    saved = [list(ob.data.materials) for ob in floors]
    for ob in floors:
        ob.data.materials[0] = src_mat
        ob.data.materials[1] = plain
    col = _img("T_SI_Ground", GROUND_PX)
    _bake(floors, src_mat, col, "DIFFUSE", 4)
    ao = _img("SI_AO_tmp", AO_PX)
    light = sc.world.light_settings
    old_dist = light.distance
    light.distance = 1.3                                 # contact range: the foot of rocks, walls and trunks
    _bake(floors, src_mat, ao, "AO", 48)
    light.distance = old_dist
    sc.render.engine = engine
    for ob, mats in zip(floors, saved):
        for k, m in enumerate(mats):
            ob.data.materials[k] = m

    def box(x, r):                                       # separable box blur (Blender's Python has numpy only)
        for ax in (0, 1):
            pad = np.pad(x, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], mode="edge")
            cs = np.cumsum(pad, axis=ax)
            x = (np.take(cs, range(2 * r + 1, cs.shape[ax]), axis=ax) - np.take(cs, range(0, cs.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
        return x
    a = np.array(ao.pixels[:], dtype=np.float32).reshape(AO_PX, AO_PX, 4)[..., 0]
    a = box(box(a, 3), 3)
    k = GROUND_PX // AO_PX
    a = box(np.repeat(np.repeat(a, k, 0), k, 1), 2)
    a = np.clip((a - 0.15) / 0.85, 0, 1)                 # open ground stays 1
    c = np.array(col.pixels[:], dtype=np.float32).reshape(GROUND_PX, GROUND_PX, 4)
    shade = 1.0 - ao_strength * (1.0 - a) ** 1.3
    c[..., :3] *= shade[..., None]
    col.pixels.foreach_set(c.ravel())
    col.filepath_raw = str(TEX / "T_SI_Ground.png")
    col.file_format = "PNG"
    col.save()
    bpy.data.images.remove(ao)
    return col


def backdrop_material():
    """The camera-facing matte behind the island: emission only in Blender (unlit URP material in Unity)."""
    m, nt, bsdf = fresh("M_SI_SkyBackdrop")
    nt.nodes.remove(bsdf)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image("T_SI_SkyBackdrop")
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


TREE_BARKS = ("OldTree", "Tree_Small", "Tree_Red")      # polish 1: each tree's own baked bark (sky_trees.py)


def main(bake=True):
    for img in bpy.data.images:                         # undo any earlier in-memory bake into a shared tile
        if img.name.startswith("T_SI_") and img.name != "T_SI_Ground" and img.filepath:
            img.reload()
    sc = bpy.data.scenes["SkyIsland"]
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    ground = tiling("M_SI_Ground", "T_SI_Ground")
    cliff = tiling("M_SI_Cliff", "T_SI_Cliff")
    grass = tiling("M_SI_GrassTile", "T_SI_Grass")                   # UVs already in 2.2 m repeats
    tiling("M_SI_Stone", "T_SI_Stone")
    tiling("M_SI_Bark", "T_SI_Bark")
    tiling("M_SI_PropSide", "T_SI_PropSide")
    tiling("M_SI_PropTop", "T_SI_PropTop")
    backdrop_material()
    fol = bpy.data.materials.get("M_SI_Foliage")
    if fol is None or not any(n.type == "TEX_IMAGE" for n in fol.node_tree.nodes):
        tiling("M_SI_Foliage", "T_SI_Foliage")
    else:
        next(n for n in fol.node_tree.nodes if n.type == "TEX_IMAGE").image = image("T_SI_Foliage")
    for key in TREE_BARKS:
        if (TEX / f"T_SI_{key}Bark.png").exists():
            tiling(f"M_SI_{key}Bark", f"T_SI_{key}Bark")
    if not bake:
        print("MATERIALS (no bake)")
        return
    src, _ = ground_source()
    bake_ground(src)
    image("T_SI_Ground").reload()
    for name in FLOOR_OBJECTS:
        me = bpy.data.objects[name].data
        me.materials[0], me.materials[1] = ground, cliff
    me = bpy.data.objects["TER_Island_Neighbour"].data
    me.materials[0], me.materials[1] = grass, cliff
    bpy.ops.wm.save_mainfile()
    print("MATERIALS ground baked", TEX / "T_SI_Ground.png")


if __name__ == "__main__":
    main(globals().get("BAKE", True))
