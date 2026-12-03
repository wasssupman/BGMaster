"""SkyIsland HQ trees and leaf masses (polish 1, 2026-12-02, user: "퀄업에 집중해. 현재의 과한 로폴리버려도된다").

Wood: trunk, limbs and roots are fluted spline tubes (parallel-transport frames, ridges twisting up the wood), fused
by a voxel remesh, smoothed and decimated, then Smart-UV unwrapped. The bark is baked with Cycles from the tubes (the
tiling bark painting along each tube, moss on up-facing wood) onto the fused trunk, times the trunk's own ambient
occlusion (dark crevices between the roots), into the tree's own texture T_SI_<Name>Bark.

Leaves: masses of painted maple-cluster cards (T_SI_Foliage atlas, outlines traced from the painting) spread over
ellipsoids, facing the battle camera; each card carries the ellipsoid's outward normal as a custom normal, so the cel
light shades the mass as one volume (lit upper left, shaded lower right), as in the concept.

Loaded by sky_assets.py (needs its helpers passed in: lib, mk, apply_mods, CARDS).
"""
import math
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

THEME = Path(__file__).resolve().parents[1]
TEX = THEME / "Textures"
TO_CAM = Vector((0.0, -0.666, 0.746))
KEY = Vector((-0.45, -0.25, 0.86)).normalized()      # toward the sun (Unity key light, polish 1)


# --- splines and tubes ------------------------------------------------------------------------------------------
def catmull(ctrl, step):
    """Catmull-Rom through the control points, sampled about `step` apart; returns [(point, s)], s = control index."""
    P = [ctrl[0] + (ctrl[0] - ctrl[1])] + list(ctrl) + [ctrl[-1] + (ctrl[-1] - ctrl[-2])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append((0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                               + (-p0 + 3 * p1 - 3 * p2 + p3) * t3), i - 1 + t))
    out.append((ctrl[-1].copy(), float(len(ctrl) - 1)))
    return out


def frames(pts):
    ts = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    ref = Vector((0, 0, 1)) if abs(ts[0].z) < 0.9 else Vector((1, 0, 0))
    n = (ref - ts[0] * ref.dot(ts[0])).normalized()
    ns = [n]
    for a, b in zip(ts, ts[1:]):
        n = a.rotation_difference(b) @ ns[-1]
        n = (n - b * n.dot(b)).normalized()
        ns.append(n)
    return ts, ns


def fluted(bm, uv, ctrl, radii, rnd, segs=20, step=0.12, tile=1.2, flutes=6, amp=0.10, twist=0.5, aspect=2.0):
    """Closed fluted tube along a Catmull-Rom spline; bark UV u round (tile metres per repeat), v along (the bark
    painting is `aspect` times taller than wide)."""
    ctrl = [Vector(c) for c in ctrl]
    samples = catmull(ctrl, step)
    pts = [p for p, _ in samples]
    rad = []
    for _, s in samples:
        i = min(int(s), len(radii) - 2)
        rad.append(radii[i] + (radii[i + 1] - radii[i]) * (s - i))
    ts, ns = frames(pts)
    along = [0.0]
    for a, b in zip(pts, pts[1:]):
        along.append(along[-1] + (b - a).length)
    ph, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    rings = []
    for i, p in enumerate(pts):
        t, n = ts[i], ns[i]
        b = t.cross(n)
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            rr = rad[i] * (1 + amp * math.sin(flutes * a + twist * along[i] + ph)
                           + 0.35 * amp * math.sin(3 * a - 0.8 * along[i] + ph2))
            ring.append(bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * rr))
        rings.append(ring)
    for i, (ra, rb) in enumerate(zip(rings, rings[1:])):
        c0 = 2 * math.pi * max(rad[i], 0.05) / tile
        for k in range(segs):
            f = bm.faces.new((ra[k], ra[(k + 1) % segs], rb[(k + 1) % segs], rb[k]))
            f.smooth = True
            for lp, (kk, ii) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                lp[uv].uv = (kk / segs * c0, along[ii] / (tile * aspect))
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        f = bm.faces.new(list(reversed(ring)) if rev else ring)
        for lp in f.loops:
            lp[uv].uv = (0.3, 0.3)


# --- the bark bake --------------------------------------------------------------------------------------------------
def _image(path_name, px=None, float_buffer=False):
    name = Path(path_name).name
    img = bpy.data.images.get(name)
    if px is None:
        if img is None:
            img = bpy.data.images.load(str(TEX / name), check_existing=True)
        img.reload()
        return img
    if img is not None:
        bpy.data.images.remove(img)
    return bpy.data.images.new(name, px, px, alpha=False, float_buffer=float_buffer)


def bark_source_material(bark_tex, moss_tex):
    """Tubes' bake source: the tiling bark along each tube, moss where the wood faces up (noisy edge)."""
    m = bpy.data.materials.get("TMP_SI_BarkSource") or bpy.data.materials.new("TMP_SI_BarkSource")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial")
    bsdf = N("ShaderNodeBsdfPrincipled")
    L(bsdf.outputs[0], out.inputs[0])
    uvn = N("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    bark = N("ShaderNodeTexImage")
    bark.image = _image(bark_tex)
    L(uvn.outputs[0], bark.inputs[0])
    geo = N("ShaderNodeNewGeometry")
    tc = N("ShaderNodeTexCoord")
    moss = N("ShaderNodeTexImage")
    moss.image = _image(moss_tex)
    moss.projection = "BOX"
    moss.projection_blend = 0.4
    mscale = N("ShaderNodeVectorMath")
    mscale.operation = "SCALE"
    mscale.inputs[3].default_value = 1 / 1.5
    L(tc.outputs["Object"], mscale.inputs[0])
    L(mscale.outputs[0], moss.inputs[0])
    sep = N("ShaderNodeSeparateXYZ")
    L(geo.outputs["Normal"], sep.inputs[0])
    noise = N("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 4.0
    L(tc.outputs["Object"], noise.inputs["Vector"])
    add = N("ShaderNodeMath")
    add.operation = "ADD"
    L(sep.outputs[2], add.inputs[0])
    sub = N("ShaderNodeMath")
    sub.operation = "MULTIPLY_ADD"                     # (noise - 0.5) * 0.7 + nz
    L(noise.outputs[0], sub.inputs[0])
    sub.inputs[1].default_value = 0.7
    sub.inputs[2].default_value = -0.35
    L(sub.outputs[0], add.inputs[1])
    ramp = N("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.72
    ramp.inputs["From Max"].default_value = 0.95
    ramp.inputs["To Max"].default_value = 0.7
    L(add.outputs[0], ramp.inputs["Value"])
    mix = N("ShaderNodeMix")
    mix.data_type = "RGBA"
    L(ramp.outputs[0], mix.inputs["Factor"])
    L(bark.outputs[0], mix.inputs["A"])
    L(moss.outputs[0], mix.inputs["B"])
    L(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def bake_target_material(name, img):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 1.0
    tex = nt.nodes.new("ShaderNodeTexImage")        # the bake target: not linked (no read-while-write loop)
    tex.image = img
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    nt.nodes.active = tex
    return m


def smart_uv(ob):
    vl = bpy.context.view_layer
    bpy.ops.object.select_all(action="DESELECT")
    ob.hide_set(False)
    ob.select_set(True)
    vl.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.004, area_weight=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")


def bake_bark(src, fused, tex_name, px, ao_strength=0.62):
    """Bark colour from the tubes (selected to active) times the fused trunk's AO -> Textures/<tex_name>.png."""
    import numpy as np
    sc = bpy.context.scene
    engine = sc.render.engine
    sc.render.engine = "CYCLES"
    col = _image(tex_name + ".png", px)
    ao = _image(tex_name + "_ao.png", px, float_buffer=True)
    fused.data.materials.clear()
    fused.data.materials.append(bake_target_material("TMP_SI_BakeTarget", col))
    bk = sc.render.bake
    bk.margin = 6
    bk.use_clear = True
    bk.use_pass_direct = bk.use_pass_indirect = False
    bk.use_pass_color = True
    bk.use_selected_to_active = True
    bk.use_cage = False
    bk.cage_extrusion = 0.18
    bk.max_ray_distance = 0.7                           # the smoothed, fused surface sits off the tubes at forks
    sc.cycles.samples = 4
    bpy.ops.object.select_all(action="DESELECT")
    src.hide_set(False)
    fused.hide_set(False)
    src.select_set(True)
    fused.select_set(True)
    bpy.context.view_layer.objects.active = fused
    bpy.ops.object.bake(type="DIFFUSE", save_mode="INTERNAL")
    bk.use_selected_to_active = False
    fused.data.materials[0].node_tree.nodes.active.image = ao
    light = sc.world.light_settings
    old = light.distance
    light.distance = 0.7
    sc.cycles.samples = 48
    bpy.ops.object.select_all(action="DESELECT")
    fused.select_set(True)
    src.hide_render = True                             # the tubes sit on the fused surface: they would occlude it all
    bpy.ops.object.bake(type="AO", save_mode="INTERNAL")
    src.hide_render = False
    light.distance = old
    sc.render.engine = engine
    c = np.array(col.pixels[:], dtype=np.float32).reshape(px, px, 4)
    a = np.array(ao.pixels[:], dtype=np.float32).reshape(px, px, 4)[..., 0]
    a = np.clip((a - 0.1) / 0.9, 0, 1)
    shade = 1 - ao_strength * (1 - a) ** 1.25
    c[..., :3] *= shade[..., None]
    col.pixels.foreach_set(c.ravel())
    col.filepath_raw = str(TEX / f"{tex_name}.png")
    col.file_format = "PNG"
    col.save()
    bpy.data.images.remove(ao)
    return col


def fused_wood(name, parts, rnd, voxel, target_tris, lib, apply_mods, bark_tex="T_SI_Bark.png",
               moss_tex="T_SI_Grass.png", px=2048):
    """parts: [(ctrl, radii, dict(flutes, amp, twist, segs))]. Returns the fused, unwrapped, baked trunk object."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for ctrl, radii, kw in parts:
        fluted(bm, uv, ctrl, radii, rnd, **kw)
    for n in (name + "_BarkSrc", name + "_Fused"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name + "_BarkSrc")
    bm.to_mesh(me)
    bm.free()
    src = bpy.data.objects.new(name + "_BarkSrc", me)
    lib().objects.link(src)
    me.materials.append(bark_source_material(bark_tex, moss_tex))
    fused = bpy.data.objects.new(name + "_Fused", me.copy())
    lib().objects.link(fused)
    r = fused.modifiers.new("R", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = voxel
    r.adaptivity = 0.0
    s = fused.modifiers.new("S", "SMOOTH")
    s.factor = 0.6
    s.iterations = 4
    apply_mods(fused)
    fused.data.calc_loop_triangles()
    n = len(fused.data.loop_triangles)
    if n > target_tris:
        d = fused.modifiers.new("D", "DECIMATE")
        d.ratio = target_tris / n
        apply_mods(fused)
    for p in fused.data.polygons:
        p.use_smooth = True
    smart_uv(fused)
    bake_bark(src, fused, f"T_SI_{name}Bark", px)
    return src, fused


# --- leaf masses ------------------------------------------------------------------------------------------------------
def fib_sphere(n, rnd):
    pts = []
    off = rnd.random() * 2
    for i in range(n):
        y = 1 - (i + 0.5) / n * 2
        r = math.sqrt(max(0.0, 1 - y * y))
        a = math.pi * (3 - math.sqrt(5)) * (i + off)
        pts.append(Vector((math.cos(a) * r, y, math.sin(a) * r)))   # (x, y, z) with y as the polar axis
    return [Vector((p.x, p.z, p.y)) for p in pts]                    # polar axis -> z


def _shell(bm, uv, card_fn, centre, radii, rnd, density, card_w, palette, under, ground, sway_w, normals, sway,
           flat_bottom, main=None):
    """Cards over one ellipsoid; their normal blends this ellipsoid's with the whole mass's (main = (c, radii))."""
    rx, ry, rz = radii
    p = 1.6
    area = 4 * math.pi * (((rx * ry) ** p + (rx * rz) ** p + (ry * rz) ** p) / 3) ** (1 / p)
    w_mean = (card_w[0] + card_w[1]) / 2
    n = int(density * area / (w_mean * w_mean * 0.5)) + 3
    pts = fib_sphere(n, rnd)
    pts.sort(key=lambda d: d.dot(TO_CAM))                           # back to front
    for d in pts:
        if d.dot(TO_CAM) < -0.3 and rnd.random() < 0.8:
            continue
        at = centre + Vector((d.x * rx, d.y * ry, d.z * rz)) * rnd.uniform(0.8, 1.0)
        if flat_bottom is not None and at.z < flat_bottom:
            at.z = flat_bottom + rnd.uniform(0.0, 0.08)
        nrm = Vector((d.x / rx, d.y / ry, d.z / rz)).normalized()
        if main is not None:
            mc, (mx, my, mz) = main
            q = at - mc
            nm = Vector((q.x / mx ** 2, q.y / my ** 2, q.z / mz ** 2)).normalized()
            nrm = (nrm * 0.45 + nm * 0.55).normalized()
        light = nrm.dot(KEY)
        if light < -0.2:
            card = under if rnd.random() < 0.65 else palette[-1]
        else:
            k = int((1 - (light + 0.2) / 1.2) * len(palette) + rnd.uniform(-0.7, 0.7))
            card = palette[max(0, min(len(palette) - 1, k))]
        w = rnd.uniform(*card_w) * rnd.choice((0.8, 1.0, 1.0, 1.25))
        vs = card_fn(bm, uv, at, w, card, rnd)
        cn = (nrm * 0.8 + TO_CAM * 0.2).normalized()
        ph = rnd.random()
        for v in vs:
            if normals is not None:
                normals[v] = cn
            if sway is not None:
                h = 1.0 if ground is None else min(1.0, max(0.0, (v.co.z - ground) / max(0.3, 2 * rz)))
                sway[v] = (sway_w * h, ph, 0.6, 1.0)


def leaf_mass(bm, uv, card_fn, centre, radii, rnd, density=1.0, card_w=(0.6, 0.8), palette=None, under="leaves_deep",
              ground=None, sway_w=0.45, normals=None, sway=None, flat_bottom=None, lumps=(3, 5)):
    """A lumpy leaf mass: a dark core card, an inner shell, then 3-5 lumps bulging out on the camera side, each with
    its own light and shade (the concept's canopies are bunches of rounded lumps, not one smooth ball).
    card_w: card width in metres; palette: card names from the lit side to the shaded side."""
    rx, ry, rz = radii
    palette = palette or [under]
    core_w = min(2 * rx, 2 * rz) * 0.95
    vs = card_fn(bm, uv, centre + Vector((0, ry * 0.3, -rz * 0.05)), core_w, under, rnd)
    for v in vs:
        if normals is not None:
            normals[v] = (Vector((0.2, 0.3, -0.3)) + TO_CAM * 0.6).normalized()
        if sway is not None:
            sway[v] = (sway_w * 0.4, rnd.random(), 0.4, 1.0)
    main = (centre, radii)
    kw = dict(palette=palette, under=under, ground=ground, sway_w=sway_w, normals=normals, sway=sway,
              flat_bottom=flat_bottom, main=main)
    _shell(bm, uv, card_fn, centre, (rx * 0.78, ry * 0.78, rz * 0.78), rnd, density * 0.6, card_w, **kw)
    n = rnd.randint(*lumps)
    dirs = []
    for d in fib_sphere(n * 6, rnd):
        if d.dot(TO_CAM) > -0.15 and all((d - e).length > 0.75 for e in dirs):
            dirs.append(d)
        if len(dirs) == n:
            break
    for d in dirs:
        s = rnd.uniform(0.48, 0.62)
        c = centre + Vector((d.x * rx, d.y * ry, d.z * rz)) * (1 - s * 0.75)
        _shell(bm, uv, card_fn, c, (rx * s, ry * s, rz * s), rnd, density, card_w, **kw)


# --- tree specs -------------------------------------------------------------------------------------------------------
def wood_parts(rnd, trunk_h, trunk_r, blobs, lean=(0.0, 0.0), roots=(), wall=None, drop=1.3, segs=24, flutes=7):
    """Trunk + limbs into the leaf masses + roots. roots: angles (rad). wall: (face_x(y), top_z) for the old tree,
    whose roots toward -X run over the terrace wall and down its face."""
    parts = []
    n = 6
    ctrl, radii = [], []
    for i in range(n + 1):
        t = i / n
        ctrl.append((lean[0] * t * t + 0.06 * trunk_r * math.sin(t * 5.0), lean[1] * t * t,
                     -0.35 + (trunk_h + 0.35) * t))
        radii.append(trunk_r * (1.0 - 0.42 * t) * (1 + 0.38 * (1 - t) ** 4))
    tw = dict(segs=segs, flutes=flutes, amp=0.12, twist=0.45, step=0.12)
    parts.append((ctrl, radii, tw))
    top = Vector(ctrl[-2])
    for (cx, cy, cz, r) in blobs:
        end = Vector((cx, cy, cz - r * 0.25))
        a = top + Vector((0, 0, -0.3))
        m1 = a.lerp(end, 0.35) + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0.35))
        m2 = a.lerp(end, 0.7) + Vector((0, 0, 0.2))
        parts.append(([a, m1, m2, end], [trunk_r * 0.5, trunk_r * 0.36, trunk_r * 0.24, trunk_r * 0.12],
                      dict(segs=max(10, segs * 2 // 3), flutes=5, amp=0.08, twist=0.6, step=0.12)))
        side = (end - m1).cross(Vector((0, 0, 1)))
        if side.length > 1e-3:
            twig_end = m2 + side.normalized() * r * 0.55 + Vector((0, 0, r * 0.35))
            parts.append(([m1.lerp(m2, 0.5), twig_end], [trunk_r * 0.16, trunk_r * 0.06],
                          dict(segs=10, flutes=4, amp=0.05, twist=0.5, step=0.12)))
    for ang in roots:
        ang += rnd.uniform(-0.06, 0.06)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        sd = Vector((-d.y, d.x, 0)) * rnd.uniform(-0.18, 0.18)
        k = trunk_r / 0.85
        rkw = dict(segs=max(10, segs // 2), flutes=4, amp=0.10, twist=0.3, step=0.1)
        if wall is not None and d.x < -0.75:
            face_x, top_z = wall
            s = 1.0
            while s < 4.0 and (d * s).x > face_x((d * s).y) + 0.22:
                s += 0.05
            edge = d * s
            fx = face_x(edge.y)
            ctrl = [d * 0.15 * k + Vector((0, 0, 1.55 * k)), d * 0.75 * k + Vector((0, 0, 0.8 * k)),
                    d * (0.35 + s * 0.45) + sd + Vector((0, 0, top_z + 0.3)),
                    edge + sd + Vector((0, 0, top_z + 0.17)),
                    Vector((fx - 0.08, edge.y + sd.y, top_z - 0.05)),
                    Vector((fx - 0.13, edge.y + sd.y * 1.2, top_z - 0.55 * drop)),
                    Vector((fx - 0.11, edge.y + sd.y * 1.3, top_z - drop * rnd.uniform(0.85, 1.0)))]
            radii = [0.62 * k, 0.46 * k, 0.32 * k, 0.23 * k, 0.18 * k, 0.12 * k, 0.05 * k]
        else:
            ln = rnd.uniform(0.85, 1.15) * k
            ctrl = [d * 0.15 * k + Vector((0, 0, 1.35 * k)), d * 0.8 * k + Vector((0, 0, 0.6 * k)),
                    d * 1.3 * ln + sd + Vector((0, 0, 0.18 * k)), d * 1.85 * ln + sd * 1.5 + Vector((0, 0, 0.04)),
                    d * 2.3 * ln + sd * 1.2 + Vector((0, 0, -0.16 * k - 0.04))]
            radii = [0.64 * k, 0.48 * k, 0.32 * k, 0.2 * k, 0.1 * k]     # thick buttresses; tips dive in
            fork = ctrl[2]
            side = Vector((-d.y, d.x, 0)) * rnd.choice((-1, 1))
            parts.append(([fork + Vector((0, 0, 0.05 * k)), fork + (d * 0.45 + side * 0.4) * ln + Vector((0, 0, 0.0)),
                           fork + (d * 0.8 + side * 0.75) * ln + Vector((0, 0, -0.12 * k - 0.04))],
                          [0.2 * k, 0.12 * k, 0.05 * k], dict(segs=12, flutes=3, amp=0.08, twist=0.3, step=0.08)))
        parts.append((ctrl, radii, rkw))
    return parts


def old_tree_wall():
    """The terrace wall's front face relative to the old tree's trunk (sky_assemble.WALL_LINE, block depth 0.95)."""
    return (lambda y: -1.85 - (0.18 * y if y > 0 else 0.045 * y)), 0.1
