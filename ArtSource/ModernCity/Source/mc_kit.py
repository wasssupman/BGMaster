"""Modelling kit for the ModernCity theme (runs inside Blender).

Every asset is one mesh object, origin at its base centre, front facing -Y. Parts are built into one bmesh and get
real UVs: each face is projected on its dominant axis and fitted into a named region of a painted sheet
(`mc_regions.SHEETS`). No palette cells: the sheets are Codex paintings (elevations, plans, material patches).

Vertex colour "Sway" follows the shared Theme Cel contract: r = sway weight, g = phase, b = 0, a = 1 for smooth parts
(foliage) and 0 for flat parts (the shader rebuilds their face normal). "Preview" holds the region fallback colour
for the blockout preview and the guide renders.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(THEME))
ART = os.path.join(ROOT, "Assets", "Art", "ModernCity")
TEX_DIR = os.path.join(ART, "Textures")
RENDERS = os.path.join(THEME, "Renders")
GUIDES = os.path.join(HERE, "guides")
BLEND = os.path.join(THEME, "ModernCity.blend")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
FEST = os.path.join(ROOT, "ArtSource", "StreetFestival", "Source")
if FEST not in sys.path:
    sys.path.append(FEST)

import mc_regions as R          # noqa: E402
import fest_kit                 # noqa: E402  (shared battle area / camera helpers only)

ARENA = (20.0, 15.0)
fest_kit.set_arena(*ARENA)
MAT_PREFIX = "MAT_MC_"
# sun: low late afternoon from the upper left (west-south-west, behind the camera's left shoulder)
SUN_DIR = Vector((0.70, 0.14, -0.70)).normalized()     # direction the light travels (Blender axes)


def mat_name(tex):
    return MAT_PREFIX + tex[len("T_MC_"):]


def xform(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot], "XYZ").to_matrix().to_4x4()
            @ Matrix.Diagonal((*scale, 1.0)))


# direction keys: which face normal maps to which region; plane axes and the flip that reads right from outside
_PLANES = {"-y": (0, 2, False), "+y": (0, 2, True), "+x": (1, 2, False), "-x": (1, 2, True),
           "+z": (0, 1, False), "-z": (0, 1, False)}


def box_map(front, back=None, sides=None, top=None, bottom=None):
    """Region per face direction for a prop whose front faces -Y."""
    back = back or sides or front
    sides = sides or front
    top = top or front
    return {"-y": front, "+y": back, "+x": sides, "-x": sides, "+z": top, "-z": bottom or top}


def vehicle_map(name, tex="T_MC_Vehicles"):
    """Vehicle driving along +X: both flanks use the side view unmirrored (nose at the image's right)."""
    return {"-y": (tex, f"{name}_side", False), "+y": (tex, f"{name}_side", False),
            "+x": (tex, f"{name}_nose", None), "-x": (tex, f"{name}_tail", None),
            "+z": (tex, f"{name}_top", None), "-z": (tex, "under", None)}


def one(tex, region):
    return {k: (tex, region, None) for k in _PLANES}


def _norm_map(m, tex):
    """Entries become (tex, region, flip, frame); frame None = the call's frame."""
    out = {}
    for k, v in m.items():
        if isinstance(v, str):
            v = (tex, v)
        v = tuple(v) + (None,) * (4 - len(v))
        out[k] = v
    return out


class Asset:
    def __init__(self, name, seed=None):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.prev = self.bm.loops.layers.float_color.new("Preview")
        self.flat = self.bm.faces.layers.int.new("flat")
        self.mats = []
        self.sway = {}
        self.sockets = []
        self.rng = random.Random(seed if seed is not None else sum(map(ord, name)) * 7919)

    # ------------------------------------------------------------------ internals
    def _mark(self):
        return set(self.bm.faces)

    def _since(self, mark):
        return [f for f in self.bm.faces if f not in mark and f.is_valid]

    def _slot(self, tex):
        m = mat_name(tex)
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _transform(self, faces, M):
        bmesh.ops.transform(self.bm, matrix=M, verts=list({v for f in faces for v in f.verts}))

    def map_faces(self, faces, mapping, frame=None, smooth=False, sway=None, tex="T_MC_Street"):
        """UV every face into the region its normal's dominant axis picks. `frame` = (min, max) box the regions span
        (default: these faces' bounds)."""
        faces = [f for f in faces if f.is_valid]
        if not faces:
            return faces
        mapping = _norm_map(mapping, tex)
        if frame is None:
            vs = [v.co for f in faces for v in f.verts]
            lo = Vector((min(c.x for c in vs), min(c.y for c in vs), min(c.z for c in vs)))
            hi = Vector((max(c.x for c in vs), max(c.y for c in vs), max(c.z for c in vs)))
        else:
            lo, hi = Vector(frame[0]), Vector(frame[1])
        for f in faces:
            f.normal_update()
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            key = ("+" if n[ax] >= 0 else "-") + "xyz"[ax]
            tex_i, region, flip, fr = mapping[key]
            flo, fhi = (lo, hi) if fr is None else (Vector(fr[0]), Vector(fr[1]))
            size = Vector([max(1e-6, fhi[i] - flo[i]) for i in range(3)])
            a, b, flip_default = _PLANES[key]
            flip = flip_default if flip is None else flip
            u0, v0, u1, v1 = R.uv_rect(tex_i, region)
            col = (*R.region_colour(tex_i, region), 1.0)
            f.material_index = self._slot(tex_i)
            f.smooth = smooth
            f[self.flat] = 0 if smooth else 1
            for l in f.loops:
                c = l.vert.co
                u = (c[a] - flo[a]) / size[a]
                v = (c[b] - flo[b]) / size[b]
                if flip:
                    u = 1 - u
                u, v = min(1, max(0, u)), min(1, max(0, v))
                l[self.uv].uv = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))
                l[self.prev] = col
        if sway:
            pivot, span, phase = sway
            for v in {v for f in faces for v in f.verts}:
                self.sway[v] = (min(1.0, max(0.0, (v.co.z - pivot) / span)), phase)
        return faces

    def map_world(self, faces, tex, rect, region=None):
        """UV by world XY inside `rect` (x0, y0, x1, y1): for painted ground."""
        x0, y0, x1, y1 = rect
        slot = self._slot(tex)
        col = (0.6, 0.6, 0.6, 1.0)
        for f in faces:
            f.material_index = slot
            f[self.flat] = 1
            for l in f.loops:
                c = l.vert.co
                l[self.uv].uv = ((c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0))
                l[self.prev] = col
        return faces

    def map_tiled(self, faces, tex, metres):
        slot = self._slot(tex)
        for f in faces:
            f.material_index = slot
            f[self.flat] = 1
            for l in f.loops:
                c = l.vert.co
                l[self.uv].uv = (c.x / metres, c.y / metres)
                l[self.prev] = (0.55, 0.55, 0.55, 1.0)
        return faces

    # ------------------------------------------------------------------ primitives (each returns its faces)
    def _wonk(self, rot, wonk):
        """Hand-made lean: a small random tilt (degrees) so props are not perfect boxes (style guide 2026-11-28)."""
        if not wonk:
            return rot
        return tuple(r + self.rng.uniform(-wonk, wonk) for r in rot)

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), mapping=None, base=True, taper=1.0, frame=None,
            tex="T_MC_Street", bevel=0.0, wonk=0.0):
        rot = self._wonk(rot, wonk)
        m = self._mark()
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=Matrix.Diagonal((*size, 1.0)))
        if taper != 1.0:
            for v in res["verts"]:
                if v.co.z > 0:
                    v.co.x *= taper
                    v.co.y *= taper
        if bevel > 0.0:
            edges = list({e for f in self._since(m) for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect="EDGES", profile=0.5,
                            clamp_overlap=True)
        faces = self._since(m)
        loc = Vector(loc) + (Vector((0, 0, size[2] / 2)) if base else Vector())
        self._transform(faces, xform(loc, rot))
        return self.map_faces(faces, mapping or one(tex, "concrete"), frame=frame, tex=tex)

    def cyl(self, r, h, loc=(0, 0, 0), rot=(0, 0, 0), mapping=None, segs=8, r_top=None, smooth=False,
            tex="T_MC_Street", frame=None, sway=None, bevel=0.0, wonk=0.0):
        rot = self._wonk(rot, wonk)
        m = self._mark()
        bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r,
                              radius2=r if r_top is None else r_top, depth=h, matrix=Matrix.Translation((0, 0, h / 2)))
        if bevel > 0.0:      # chamfer only the two cap rims
            rims = [e for e in {e for f in self._since(m) for e in f.edges}
                    if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
            bmesh.ops.bevel(self.bm, geom=rims, offset=bevel, segments=1, affect="EDGES", profile=0.5,
                            clamp_overlap=True)
        faces = self._since(m)
        self._transform(faces, xform(loc, rot))
        return self.map_faces(faces, mapping or one(tex, "steel_dark"), frame=frame, smooth=smooth, tex=tex, sway=sway)

    def blob(self, r, loc=(0, 0, 0), scale=(1, 1, 1), mapping=None, tex="T_MC_Street", sub=1, jitter=0.14,
             sway=None):
        m = self._mark()
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r)
        for v in res["verts"]:
            v.co *= 1.0 + self.rng.uniform(-jitter, jitter)
        faces = self._since(m)
        self._transform(faces, xform(loc, (0, 0, self.rng.uniform(0, 360)), scale))
        return self.map_faces(faces, mapping or one(tex, "foliage"), smooth=True, tex=tex, sway=sway)

    def tube(self, pts, radius, mapping=None, sides=6, tex="T_MC_Street"):
        m = self._mark()
        pts = [Vector(p) for p in pts]
        rings, x = [], None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if x is None:
                up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
                x = t.cross(up).normalized()
            else:
                x = (x - t * x.dot(t)).normalized()
            y = t.cross(x).normalized()
            rings.append([self.bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * radius)
                          for a in (2 * math.pi * j / sides for j in range(sides))])
        for j in range(len(rings) - 1):
            for k in range(sides):
                self.bm.faces.new((rings[j][k], rings[j][(k + 1) % sides], rings[j + 1][(k + 1) % sides],
                                   rings[j + 1][k]))
        self.bm.faces.new(rings[0][::-1])
        self.bm.faces.new(rings[-1])
        faces = self._since(m)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return self.map_faces(faces, mapping or one(tex, "steel_dark"), tex=tex)

    def ring(self, r, w, h, loc=(0, 0, 0), segs=8, mapping=None, tex="T_MC_Street"):
        """Flat ring (annulus) slab: inner radius r, width w, thickness h, base at loc."""
        m = self._mark()
        x, y, z = loc
        inner = [self.bm.verts.new((x + r * math.cos(a), y + r * math.sin(a), z)) for a in
                 (2 * math.pi * i / segs + math.pi / segs for i in range(segs))]
        outer = [self.bm.verts.new((x + (r + w) * math.cos(a), y + (r + w) * math.sin(a), z)) for a in
                 (2 * math.pi * i / segs + math.pi / segs for i in range(segs))]
        inner_t = [self.bm.verts.new((v.co.x, v.co.y, z + h)) for v in inner]
        outer_t = [self.bm.verts.new((v.co.x, v.co.y, z + h)) for v in outer]
        for i in range(segs):
            j = (i + 1) % segs
            self.bm.faces.new((inner_t[i], outer_t[i], outer_t[j], inner_t[j]))      # top
            self.bm.faces.new((outer[i], outer[j], outer_t[j], outer_t[i]))          # outside
            self.bm.faces.new((inner[j], inner[i], inner_t[i], inner_t[j]))          # inside
            self.bm.faces.new((inner[i], inner[j], outer[j], outer[i]))              # bottom
        faces = self._since(m)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return self.map_faces(faces, mapping or one(tex, "wood"), tex=tex)

    def quad(self, corners, mapping=None, tex="T_MC_Street", frame=None, facing=None):
        """One polygon; `facing` (vector) flips it to face that way. mapping None = leave unmapped."""
        m = self._mark()
        f = self.bm.faces.new([self.bm.verts.new(c) for c in corners])
        f.normal_update()
        if facing is not None and f.normal.dot(Vector(facing)) < 0:
            f.normal_flip()
        faces = self._since(m)
        if mapping is None:
            return faces
        return self.map_faces(faces, mapping, tex=tex, frame=frame)

    def set_uvs(self, faces, tex, region, uv01):
        """Explicit UVs: uv01(face, loop) -> (u, v) in 0..1 inside the region."""
        u0, v0, u1, v1 = R.uv_rect(tex, region, inset=0.0)
        slot = self._slot(tex)
        col = (*R.region_colour(tex, region), 1.0)
        for f in faces:
            f.material_index = slot
            f[self.flat] = 1
            for l in f.loops:
                u, v = uv01(f, l)
                l[self.uv].uv = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))
                l[self.prev] = col
        return faces

    def prism_xy(self, outline, z0, z1, mapping=None, tex="T_MC_Street", frame=None):
        """Extrude a closed XY outline (counter-clockwise) from z0 to z1."""
        m = self._mark()
        bot = [self.bm.verts.new((x, y, z0)) for x, y in outline]
        top = [self.bm.verts.new((x, y, z1)) for x, y in outline]
        self.bm.faces.new(top)
        self.bm.faces.new(bot[::-1])
        n = len(outline)
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
        faces = self._since(m)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return self.map_faces(faces, mapping or one(tex, "concrete"), tex=tex, frame=frame)

    def append_raw(self, me, M=Matrix(), skip=()):
        """Add an existing mesh's faces (unmapped, minus the polygon indices in `skip`); returns them."""
        m = self._mark()
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(M)
        vmap = {v: self.bm.verts.new(v.co) for v in tmp.verts}
        tmp.faces.ensure_lookup_table()
        for f in tmp.faces:
            if f.index in skip:
                continue
            try:
                self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                pass
        tmp.free()
        return self._since(m)

    def shift(self, faces, offset):
        """Move faces (UVs stay): build a part in its parent's frame, then put the asset origin where it pivots."""
        bmesh.ops.translate(self.bm, vec=Vector(offset), verts=list({v for f in faces for v in f.verts}))

    def socket(self, kind, loc):
        self.sockets.append((kind, Vector(loc)))

    # ------------------------------------------------------------------ append another mesh (harbor reuse)
    def append_mesh(self, me, M=Matrix(), classify=None, tex="T_MC_Street", sway=None, drop=None):
        """Add an existing mesh's faces. classify(face, uv) -> region name per face, from its old palette colour;
        drop(face) -> True leaves a face out."""
        m = self._mark()
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(M)
        old_uv = tmp.loops.layers.uv.active
        vmap = {v: self.bm.verts.new(v.co) for v in tmp.verts}
        groups = {}
        for f in tmp.faces:
            if drop and drop(f):
                continue
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            uv = sum((l[old_uv].uv for l in f.loops), Vector((0, 0))) / len(f.loops) if old_uv else None
            region = classify(f, uv) if classify else "concrete"
            groups.setdefault(region, []).append(nf)
        tmp.free()
        for region, faces in groups.items():
            smooth = region == "foliage"
            self.map_faces(faces, one(tex, region), smooth=smooth, tex=tex,
                           sway=sway if smooth else None)
        return self._since(m)

    # ------------------------------------------------------------------ output
    def build(self, collection):
        bm = self.bm
        bm.normal_update()
        bm.verts.index_update()
        sway = [0.0, 0.0, 0.0, 1.0] * len(bm.verts)
        for v, (w, ph) in self.sway.items():
            if v.is_valid:
                sway[v.index * 4:v.index * 4 + 2] = (w, ph)
        for v in bm.verts:
            if any(f[self.flat] for f in v.link_faces):
                sway[v.index * 4 + 3] = 0.0
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for n in self.mats:
            me.materials.append(material(n))
        col = me.color_attributes.new("Sway", "FLOAT_COLOR", "POINT")
        col.data.foreach_set("color", sway)
        me.color_attributes.active_color_name = "Sway"
        me.color_attributes.render_color_index = me.color_attributes.find("Preview")
        ob = bpy.data.objects.new(self.name, me)
        collection.objects.link(ob)
        counts = {}
        for kind, loc in self.sockets:
            counts[kind] = counts.get(kind, 0) + 1
            e = bpy.data.objects.new(f"LGT_{kind}_{counts[kind]:02d}", None)
            e.empty_display_type = "SPHERE"
            e.empty_display_size = 0.15
            e.location = loc
            e.parent = ob
            collection.objects.link(e)
        return ob


# ---------------------------------------------------------------------- materials
def material(name):
    """MAT_MC_<Sheet>: the painted sheet if it exists in Assets, else the Preview colour attribute."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.9
    tex = "T_MC_" + name[len(MAT_PREFIX):]
    if name == MAT_PREFIX + "Water":
        tex = "T_MC_Street"
    if tex.endswith("Lit"):           # unlit glow copies (MAT_MC_FacadesLit, MAT_MC_StreetLit) of a painted sheet
        tex = tex[:-3]
    path = os.path.join(TEX_DIR, tex + ".png")
    if os.path.exists(path):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(path, check_existing=True)
        node.interpolation = "Linear"
        if R.SHEETS.get(tex, {}).get("wrap") != "Repeat":
            node.extension = "EXTEND"
        nt.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        attr = nt.nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "Preview"
        nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    return m


# ---------------------------------------------------------------------- scene helpers
def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in (parent or bpy.context.scene.collection).children:
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def instance(src, coll, name, loc, yaw=0.0, zone="", scale=1.0):
    ob = bpy.data.objects.new(name, src.data)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    ob.scale = (scale, scale, scale)
    ob["prefab"] = src.name
    ob["zone"] = zone
    coll.objects.link(ob)
    for child in src.children:      # light sockets follow the instance
        e = bpy.data.objects.new(child.name, None)
        e.empty_display_type = "SPHERE"
        e.empty_display_size = 0.15
        e.location = child.location
        e.parent = ob
        coll.objects.link(e)
    return ob


def camera(name, loc, target=None, rot=None, fov_v=27.0, coll=None):
    cam = bpy.data.cameras.new(name)
    cam.sensor_fit = "VERTICAL"
    cam.angle_y = math.radians(fov_v)
    cam.clip_start, cam.clip_end = 0.1, 600
    ob = bpy.data.objects.new(name, cam)
    ob.location = loc
    if target is not None:
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    elif rot is not None:
        ob.rotation_euler = [math.radians(a) for a in rot]
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def battle_camera(coll=None):
    return camera("CAM_Battle", fest_kit.battle_camera_location(), rot=(42.0, 0, 0), coll=coll)
