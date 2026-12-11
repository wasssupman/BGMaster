"""CityDream scene (theme-production steps 2-3): the approved structure (cd_blockout.py) built as real meshes with
UVs and the theme materials. World meshes are built in place (WLD_CityDream); the bus, its door leaves and the street
furniture are library assets (AST_CityDream, at the origin) placed as linked copies in SCN_* collections, each carrying
the custom property 'asset' for the export.

Run in a background Blender (the live one may hold another session's scene):
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python ArtSource/CityDream/Source/cd_scene.py
Builds scene 'CityDream', saves CityDream.blend, renders through CAM_Battle (the theme-local iso camera).
Theme-local (user 2026-12-10): no shared tool is changed; the iso camera comes from cd_blockout.iso_camera.
Textures: Textures/T_CD_*.png (Codex paintings fitted by cd_textures.py); placeholder colours where one is missing.
"""
import importlib.util
import math
import os
import sys
from datetime import datetime
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

SRC = Path(__file__).resolve().parent
THEME = SRC.parent
ROOT = THEME.parents[1]
RENDERS = THEME / "Renders"
TEX = THEME / "Textures"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sys.dont_write_bytecode = True
BO = _load("cd_blockout", SRC / "cd_blockout.py")      # structure constants, iso camera (its main() does not run)

# ----------------------------------------------------------------------------------------------- the game shot
# Precision goes where the game shot sees (CLAUDE.md §2): the iso battle camera at 21:9, 16:9 and 4:3. Elements no
# shot sees get their cheap form (painted bay, no fire-escape balusters).
# The shared zone test (Tools/Composition) on the pinned composition. CityDream was built with a 4 % screen margin and
# no ground margin and keeps that; new themes use the composition's ground margin (tolerance.zoneMargin, 4 m).
def seen(points, margin=0.04):
    """True when any point lands inside any of the three shots (with a small margin)."""
    return BO.composition.seen(points, BO.COMP, margin_m=0.0, screen_margin=margin)


def frame_ground(aspect, u, v):
    """The ground point (x, y) the battle camera sees at screen fraction (u, v) from the top left."""
    loc, rot = BO.iso_camera(BO.ISO_PITCH, BO.ISO_YAW, aspect)
    ty = math.tan(math.radians(BO.LENS_FOV) / 2)
    m = rot.to_matrix()
    d = m @ Vector(((2 * u - 1) * ty * aspect, (1 - 2 * v) * ty, -1.0))
    t = -loc.z / d.z
    return loc.x + t * d.x, loc.y + t * d.y


# ----------------------------------------------------------------------------------------------- materials
# name: (placeholder colour, texture file or None, metres per UV unit for box-mapped tiles)
MATS = {
    "M_CD_Asphalt": ((0.30, 0.28, 0.33), "T_CD_Asphalt.png", 8.0),
    "M_CD_Sidewalk": ((0.66, 0.63, 0.62), "T_CD_Sidewalk.png", 3.0),
    "M_CD_Curb": ((0.55, 0.54, 0.56), "T_CD_Curb.png", 1.0),
    "M_CD_BrickRed": ((0.55, 0.30, 0.24), "T_CD_BrickRed.png", 1.4),
    "M_CD_Stone": ((0.80, 0.76, 0.68), "T_CD_Stone.png", 1.5),
    "M_CD_Lawn": ((0.38, 0.42, 0.24), "T_CD_Lawn.png", 4.0),
    "M_CD_IronGreen": ((0.16, 0.26, 0.20), "T_CD_IronGreen.png", 1.0),
    "M_CD_IronBlack": ((0.10, 0.10, 0.13), "T_CD_IronBlack.png", 1.0),
    "M_CD_Paint": ((0.88, 0.86, 0.82), "T_CD_Paint.png", 1.0),
    "M_CD_PaintYellow": ((0.95, 0.74, 0.22), "T_CD_PaintYellow.png", 1.0),
    "M_CD_Foliage": ((0.30, 0.38, 0.20), "T_CD_Foliage.png", 2.5),
    "M_CD_TileWhite": ((0.86, 0.85, 0.80), "T_CD_TileWhite.png", 1.2),
    # 2026-12-11: the floor the battle camera sees, one unique painted texture (apply_floor_paint, cd_floorpaint.py)
    "M_CD_FloorPaint": ((0.40, 0.37, 0.42), "T_CD_FloorPaint.png", None),
    # painted atlases (Codex, packed by cd_textures.py): 2 x 2 window bays, 2 x 2 shopfronts, 2 x 2 bus, 3 x 3 props
    "M_CD_Bays": ((0.55, 0.34, 0.28), "T_CD_Bays.png", None),
    "M_CD_BaysLit": ((1.0, 0.75, 0.40), "T_CD_Bays.png", None),           # unlit in Unity: the lit window glass
    # 2026-12-11 (user "창문에 이상한 텍스쳐도 없애자. 그냥 불투명하게"): the dark windows' glass, flat unlit in Unity
    "M_CD_GlassDark": ((0.13, 0.12, 0.22), None, None),
    "M_CD_ShopsLit": ((1.0, 0.78, 0.45), "T_CD_Shops.png", None),         # unlit in Unity: the shopfronts glow
    "M_CD_Bus": ((0.88, 0.88, 0.90), "T_CD_Bus.png", None),
    "M_CD_BusLit": ((1.0, 0.80, 0.50), "T_CD_Bus.png", None),             # unlit in Unity: the lit bus windows (flat)
    "M_CD_BusFrontLit": ((1.0, 0.80, 0.50), "T_CD_Bus.png", None),        # unlit in Unity: windscreen + destination sign
    "M_CD_Props": ((0.60, 0.55, 0.50), "T_CD_Props.png", None),
    "M_CD_PropsLit": ((1.0, 0.70, 0.35), "T_CD_Props.png", None),         # unlit in Unity: signals, globes
    "M_CD_Steam": ((0.9, 0.9, 0.95), "T_CD_Props.png", None),             # additive unlit in Unity: steam
    "M_CD_Haze": ((0.8, 0.7, 0.9), "T_CD_Props.png", None),               # additive unlit in Unity, lilac: the haze
    "M_CD_Halo": ((1.0, 0.8, 0.5), "T_CD_Props.png", None),               # additive unlit in Unity, warm: lamp glow
}

BAY_CELLS = {"red_lit": (0, 0), "red_dark": (1, 0), "tan_lit": (0, 1), "tan_dark": (1, 1)}
SHOP_CELLS = {"diner": (0, 0), "laundromat": (1, 0), "deli": (0, 1), "closed": (1, 1)}
BUS_CELLS = {"bay": (0, 0), "front": (1, 0), "rear": (0, 1), "panel": (1, 1)}
PROP_CELLS = {"ped": (0, 0), "signal": (1, 0), "manhole": (2, 0), "globe": (0, 1), "stack": (1, 1),
              "awning_blue": (2, 1), "awning_red": (0, 2), "glass": (1, 2), "steam": (2, 2)}
# where the window glass sits inside a bay cell (u0, u1, v0, v1 of the cell), read off Codex's paintings
WINDOW_RECT = (0.36, 0.64, 0.19, 0.74)


def cell_rect(sheet, name, margin=0.01):
    cells, n = {"bays": (BAY_CELLS, 2), "shops": (SHOP_CELLS, 2), "bus": (BUS_CELLS, 2), "props": (PROP_CELLS, 3)}[sheet]
    c, r = cells[name]
    m = margin / n
    u0, u1 = c / n + m, (c + 1) / n - m
    v1, v0 = 1 - r / n - m, 1 - (r + 1) / n + m          # image rows run top-down, uv v runs bottom-up
    return u0, u1, v0, v1


def cell(sheet, name, fit=None, at=None, sub=None):
    """UV projector into one cell. fit = (a0, a1, b0, b1, (ia, ib)) maps the face's local axis range onto the cell (or
    onto the sub-rectangle `sub` of it); without fit the face takes a small patch around `at` (default the middle)."""
    u0, u1, v0, v1 = cell_rect(sheet, name)
    if sub:
        su0, su1, sv0, sv1 = sub
        u0, u1, v0, v1 = u0 + (u1 - u0) * su0, u0 + (u1 - u0) * su1, v0 + (v1 - v0) * sv0, v0 + (v1 - v0) * sv1

    def proj(co, nrm):
        if fit is None:
            su, sv = at or (0.5, 0.5)
            return (u0 + (u1 - u0) * (su + 0.04 * ((co.x + co.y) * 0.37 % 1.0) - 0.02),
                    v0 + (v1 - v0) * (sv + 0.04 * ((co.z + co.x) * 0.53 % 1.0) - 0.02))
        a0, a1, b0, b1, (ia, ib) = fit
        ta = (co[ia] - a0) / (a1 - a0)
        tb = (co[ib] - b0) / (b1 - b0)
        return (u0 + (u1 - u0) * min(1, max(0, ta)), v0 + (v1 - v0) * min(1, max(0, tb)))
    return proj


def material(name):
    col, tex, _ = MATS[name]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.95
    m.diffuse_color = (*col, 1)
    img_node = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    path = TEX / tex if tex else None
    lit = name.endswith("Lit") or name in ("M_CD_Steam", "M_CD_Haze", "M_CD_Halo")
    if path and path.exists():
        img = bpy.data.images.get(tex) or bpy.data.images.load(str(path))
        img.reload()
        if img_node is None:
            img_node = nt.nodes.new("ShaderNodeTexImage")
        img_node.image = img
        nt.links.new(img_node.outputs["Color"], bsdf.inputs["Base Color"])
        if lit:                                            # Blender preview of the Unity unlit materials
            nt.links.new(img_node.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.2
    else:
        if img_node is not None:
            nt.nodes.remove(img_node)
        bsdf.inputs["Base Color"].default_value = (*col, 1)
        if lit:
            bsdf.inputs["Emission Color"].default_value = (*col, 1)
            bsdf.inputs["Emission Strength"].default_value = 1.0
    if name in ("M_CD_Steam", "M_CD_Haze", "M_CD_Halo"):
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        tr = next((n for n in nt.nodes if n.type == "BSDF_TRANSPARENT"), None) or nt.nodes.new("ShaderNodeBsdfTransparent")
        em = next((n for n in nt.nodes if n.type == "EMISSION"), None) or nt.nodes.new("ShaderNodeEmission")
        add = next((n for n in nt.nodes if n.type == "ADD_SHADER"), None) or nt.nodes.new("ShaderNodeAddShader")
        if img_node is not None:
            nt.links.new(img_node.outputs["Color"], em.inputs["Color"])
        em.inputs["Strength"].default_value = 0.6
        nt.links.new(tr.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            pass
    return m


# ----------------------------------------------------------------------------------------------- mesh builder
class MB:
    """Accumulates boxes and custom faces into one bmesh; UVs per face (box-mapped tiles or a custom projector)."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _uv_faces(self, faces, mat, proj):
        scale = MATS[mat][2] or 1.0
        for f in faces:
            f.material_index = self.mi(mat)
            n = f.normal
            a = max(range(3), key=lambda i: abs(n[i]))
            for lp in f.loops:
                co = lp.vert.co
                if proj is not None:
                    lp[self.uv].uv = proj(co, n)
                elif a == 2:
                    lp[self.uv].uv = (co.x / scale, co.y / scale)
                elif a == 0:
                    lp[self.uv].uv = (co.y / scale, co.z / scale)
                else:
                    lp[self.uv].uv = (co.x / scale, co.z / scale)

    def box(self, lo, hi, mat, bevel=0.0, proj=None, bevel_segs=1, skip=()):
        """Box between two corners. skip: face directions to drop ('-z', '+y', ...)."""
        lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
        before = set(self.bm.faces)
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = res["verts"]
        bmesh.ops.scale(self.bm, vec=[h - l for l, h in zip(lo, hi)], verts=vs)
        bmesh.ops.translate(self.bm, vec=[(l + h) / 2 for l, h in zip(lo, hi)], verts=vs)
        if bevel > 0:
            edges = list({e for v in vs for e in v.link_edges})
            res_b = bmesh.ops.bevel(self.bm, geom=edges + vs, offset=bevel, segments=bevel_segs, affect="EDGES",
                                    profile=0.5, clamp_overlap=True)
            if bevel_segs > 1:
                for f in res_b["faces"]:
                    f.smooth = True
        faces = [f for f in self.bm.faces if f not in before]
        self.bm.normal_update()
        if skip:
            dirs = {"-x": (0, -1), "+x": (0, 1), "-y": (1, -1), "+y": (1, 1), "-z": (2, -1), "+z": (2, 1)}
            drop = [f for f in faces if any(f.normal[dirs[s][0]] * dirs[s][1] > 0.99 for s in skip)]
            bmesh.ops.delete(self.bm, geom=drop, context="FACES")
            faces = [f for f in faces if f.is_valid]
        self._uv_faces(faces, mat, proj)
        return faces

    def quad(self, pts, mat, uvs=None, proj=None):
        """One face through 4 points (counter-clockwise seen from its front); uvs in the same order."""
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(mat)
        f.normal_update()
        if uvs is not None:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv].uv = uv
        else:
            self._uv_faces([f], mat, proj)
        return f

    def rect_y(self, x0, x1, z0, z1, y, mat, rect, facing=-1):
        """A wall quad in the plane y, facing -Y (facing=-1) or +Y, mapped onto the uv rectangle (u0, u1, v0, v1)."""
        u0, u1, v0, v1 = rect
        if facing < 0:
            return self.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat,
                             [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        return self.quad([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], mat,
                         [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def rect_x(self, y0, y1, z0, z1, x, mat, rect, facing=-1):
        """A wall quad in the plane x facing -X (facing=-1, u runs toward +y... seen from -X, left is +y) or +X."""
        u0, u1, v0, v1 = rect
        if facing < 0:
            return self.quad([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], mat,
                             [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        return self.quad([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], mat,
                         [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def poly(self, pts_lo, pts_hi, mat, proj=None, caps=True):
        """Prism between two equal-length rings of points (bottom, top)."""
        a = [self.bm.verts.new(p) for p in pts_lo]
        b = [self.bm.verts.new(p) for p in pts_hi]
        faces = [self.bm.faces.new(a[::-1]), self.bm.faces.new(b)] if caps else []
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((a[i], a[j], b[j], b[i])))
        self.bm.normal_update()
        self._uv_faces(faces, mat, proj)
        return faces

    def cyl(self, center, r, h, mat, segs=8, axis="Z", proj=None, r_top=None, caps=True):
        res = bmesh.ops.create_cone(self.bm, cap_ends=caps, segments=segs, radius1=r, radius2=r if r_top is None else r_top,
                                    depth=h)
        vs = res["verts"]
        if axis == "Y":
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"), verts=vs)
        elif axis == "X":
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=vs)
        bmesh.ops.translate(self.bm, vec=center, verts=vs)
        faces = list({f for v in vs for f in v.link_faces})
        self.bm.normal_update()
        self._uv_faces(faces, mat, proj)
        return faces

    def blob(self, center, radius, squash, mat, subdiv=1, proj=None):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=subdiv, radius=radius)
        vs = res["verts"]
        bmesh.ops.scale(self.bm, vec=(1, 1, squash), verts=vs)
        bmesh.ops.translate(self.bm, vec=center, verts=vs)
        faces = list({f for v in vs for f in v.link_faces})
        self.bm.normal_update()
        self._uv_faces(faces, mat, proj)
        return faces

    def bar(self, p0, p1, w, mat, proj=None):
        """A square bar of width w from p0 to p1 (any direction)."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-6:
            return []
        z = d.normalized()
        x = z.cross(Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))).normalized() * (w / 2)
        y = z.cross(x).normalized() * (w / 2)
        ring = [x + y, -x + y, -x - y, x - y]
        return self.poly([p0 + c for c in ring], [p1 + c for c in ring], mat, proj)

    def finish(self, coll, smooth_angle=None):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        if smooth_angle is not None:
            for p in me.polygons:
                p.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        return ob


def set_vcol(ob, rgba=(0, 0, 0, 1), name="Sway"):
    me = ob.data
    ca = me.color_attributes.get(name) or me.color_attributes.new(name, "FLOAT_COLOR", "CORNER")
    for d in ca.data:
        d.color = rgba
    me.color_attributes.active_color_name = name


def sway_by_height(ob, z0, z1, phase_seed=0.0):
    """Sway vertex colour (r = weight 0 at z0 .. 1 at z1, g = phase from position, b = 0 pendulum)."""
    me = ob.data
    ca = me.color_attributes.get("Sway") or me.color_attributes.new("Sway", "FLOAT_COLOR", "CORNER")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            w = min(1.0, max(0.0, (v.z - z0) / (z1 - z0)))
            ph = ((v.x * 0.13 + v.y * 0.29 + phase_seed) % 1.0)
            ca.data[li].color = (w, ph, 0.0, 1.0)
    me.color_attributes.active_color_name = "Sway"


def scene_reset():
    sc = bpy.data.scenes.get("CityDream") or bpy.data.scenes.new("CityDream")
    for ob in list(sc.collection.all_objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children_recursive):
        bpy.data.collections.remove(c)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    default = bpy.data.scenes.get("Scene")
    if default and default != sc:
        for ob in list(default.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.scenes.remove(default)
    return sc


def coll(parent, name):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


# ----------------------------------------------------------------------------------------------- world: ground
Z_WALK = BO.Z_WALK
CURB_W = 0.3                                   # granite curb top strip on the sidewalk edge


def build_ground(c):
    """Asphalt (avenue, cross street), sidewalks with granite curbs, the park lawn, the lots beyond: one continuous
    ground. The subway stair is a hole in the south sidewalk."""
    b = MB("SM_CD_Ground")
    ay0, ay1 = BO.AVENUE_Y
    cx0, cx1 = BO.CROSS_X
    # roadways: top faces only (nothing below shows)
    for lo, hi in (((-50, ay0), (50, ay1)), ((cx0, ay1), (cx1, 50)), ((cx0, -50), (cx1, ay0))):
        b.quad([(lo[0], lo[1], 0), (hi[0], lo[1], 0), (hi[0], hi[1], 0), (lo[0], hi[1], 0)], "M_CD_Asphalt")
    # sidewalk slabs: top = flags, sides = curb (only the sides facing the road show)
    sx0, sx1 = BO.SUBWAY["x"]
    sy0, sy1 = BO.SUBWAY["y"]
    slabs = [
        ((-50, BO.WALK_N[0]), (cx0, BO.WALK_N[1])), ((cx1, BO.WALK_N[0]), (50, BO.WALK_N[1])),
        ((8, BO.WALK_N[1]), (cx0, 50)), ((cx1, BO.WALK_N[1]), (26, 50)),
        ((-50, BO.WALK_S[0]), (sx0, BO.WALK_S[1])), ((sx0, BO.WALK_S[0]), (sx1, sy0)), ((sx0, sy1), (sx1, BO.WALK_S[1])),
        ((sx1, BO.WALK_S[0]), (cx0, BO.WALK_S[1])), ((cx1, BO.WALK_S[0]), (50, BO.WALK_S[1])),
        ((8, -50), (cx0, BO.WALK_S[0])), ((cx1, -50), (26, BO.WALK_S[0])),
        ((-50, -50), (BO.PARK["x"][0], BO.WALK_S[0])), ((BO.PARK["x"][0], -50), (8, BO.PARK["y"][0])),
    ]
    for (x0, y0), (x1, y1) in slabs:
        b.box((x0, y0, -0.25), (x1, y1, Z_WALK), "M_CD_Sidewalk", skip=("-z",))
    for f in b.bm.faces:                                   # the slab sides are the curb faces
        if f.material_index == b.mi("M_CD_Sidewalk") and abs(f.normal.z) < 0.5:
            f.material_index = b.mi("M_CD_Curb")
            b._uv_faces([f], "M_CD_Curb", None)
    # granite curb top strips along the roadway edges
    for (x0, x1, y) in ((-50, cx0, BO.WALK_N[0]), (cx1, 50, BO.WALK_N[0]), (-50, cx0, BO.WALK_S[1]), (cx1, 50, BO.WALK_S[1])):
        y0, y1 = (y, y + CURB_W) if y > 0 else (y - CURB_W, y)
        b.box((x0, y0, Z_WALK - 0.02), (x1, y1, Z_WALK + 0.012), "M_CD_Curb", skip=("-z",))
    for (x, ya, yb) in ((cx0, BO.WALK_N[0], 50), (cx1, BO.WALK_N[0], 50), (cx0, -50, BO.WALK_S[1]), (cx1, -50, BO.WALK_S[1])):
        x0, x1 = (x - CURB_W, x) if x == cx0 else (x, x + CURB_W)
        b.box((x0, ya, Z_WALK - 0.02), (x1, yb, Z_WALK + 0.012), "M_CD_Curb", skip=("-z",))
    # park lawn (same height as the sidewalk)
    px0, px1 = BO.PARK["x"]
    py0, py1 = BO.PARK["y"]
    b.quad([(px0, py0, Z_WALK), (px1, py0, Z_WALK), (px1, py1, Z_WALK), (px0, py1, Z_WALK)], "M_CD_Lawn")
    return b.finish(c)


# Road layout (polish 4, user: "도로에 양차선이없고 ... 하수구는 어떤 의미로 박혀있는거지 ... 실재성이 낮은듯").
# The avenue is two-way, right-hand traffic: eastbound on the south half (y -7.5..1.0: three lanes), westbound on the
# north half (y 1.0..10.5: two lanes and the curbside bus lane 7.0..10.5, where the bus stops). The side street
# (x 12..22) is two-way, one lane each way (southbound x 12..17, northbound 17..22).
CENTRE_Y = 1.03                    # the avenue's double yellow
LANE_DASH_Y = (-4.6, -1.8, 4.0)    # white lane dashes (3 m dash, 9 m cycle)
BUS_LANE_Y = 7.0                   # solid white bus-lane line
CENTRE_X = 17.0                    # the side street's double yellow
# stop bars before each approach's crosswalk (x0, y0, x1, y1)
STOP_BARS = ((7.0, -7.5, 7.5, CENTRE_Y),            # eastbound, before the west crosswalk
             (26.2, CENTRE_Y, 26.7, 10.5),           # westbound, before the east crosswalk
             (12.0, 15.2, CENTRE_X, 15.7),           # southbound, before the north crosswalk
             (CENTRE_X, -12.5, 22.0, -12.0))         # northbound, before the south crosswalk
# manholes with a reason: the sewer runs under the avenue's centre (access at the intersection and every ~30 m),
# the steam main's leaking manhole carries the striped stack (STACK_AT)
SEWER_MH = ((17.0, 1.6), (-13.0, 2.4), (-43.0, 2.4), (47.0, 2.4))
STACK_AT = (-12.6, -6.0)           # in the eastbound curb lane, west of the battle area, coned off
# storm-drain inlets in the gutter at the corners, upstream of each crosswalk
DRAINS = ((7.6, 10.2, "x"), (7.6, -7.2, "x"), (26.4, 10.2, "x"), (26.4, -7.2, "x"), (12.3, 16.2, "y"), (21.7, -13.2, "y"))


# BUS ONLY markings (x of the word BUS, x of ONLY): west of the held bus, and between the bus and the crosswalk
BUS_ONLY_AT = ((-13.4, -15.8), (8.0, 5.8))      # the east one clears the held bus (rear at x 3.5)
# tactile pads (x0, y0, x1, y1) on the sidewalk at each crosswalk landing, 0.6 m deep from the curb
TACTILE = tuple([(x + 0.3, 10.5, x + 2.7, 11.1) for x in (8.3, 22.7)] + [(x + 0.3, -8.1, x + 2.7, -7.5) for x in (8.3, 22.7)]
                + [(11.4, y + 0.3, 12.0, y + 2.7) for y in (11.5, -11.5)] + [(22.0, y + 0.3, 22.6, y + 2.7) for y in (11.5, -11.5)])


def road_word(b, word, x_near, yc, width, length, z):
    """A road word marking for westbound drivers: Blender's font turned into flat white faces, stretched along the
    lane (`length` m, the letters' tops toward -X) and fitted across it (`width` m), its near (east) edge at x_near."""
    cu = bpy.data.curves.new("TXT_" + word, "FONT")
    cu.body = word
    cu.align_x = "CENTER"
    tmp = bpy.data.objects.new("TXT_" + word, cu)
    bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    us = [v.co.x for v in me.vertices]
    vs = [v.co.y for v in me.vertices]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    for p in me.polygons:
        pts = []
        for vi in p.vertices:
            co = me.vertices[vi].co
            u = (co.x - u0) / (u1 - u0) - 0.5            # across the lane: reading direction = driver's right = +Y
            v = (co.y - v0) / (v1 - v0)                  # along the lane: letter tops away from the driver = -X
            pts.append((x_near - v * length, yc + u * width, z))
        f = b.bm.faces.new([b.bm.verts.new(q) for q in pts])
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
        b._uv_faces([f], "M_CD_Paint", None)
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)


def build_paint(c):
    """Road paint: the avenue's double yellow, lane dashes, the bus-lane line, stop bars, the side street's double
    yellow, the crosswalk bars; the manholes (sewer line, steam) and the gutter drain inlets."""
    b = MB("SM_CD_RoadPaint")
    z = 0.006
    cx0, cx1 = BO.CROSS_X

    def flat(x0, y0, x1, y1, mat="M_CD_Paint", proj=None):
        b.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, proj=proj)

    for y in LANE_DASH_Y:                                # lane dashes stop at the stop bars and the intersection
        for x in range(-50, 50, 9):
            if x + 3 > 6.5 and x < 27.5:
                continue
            flat(x, y - 0.075, x + 3, y + 0.075)
    for xa, xb in ((-50, 8.1), (25.9, 50)):             # the avenue's double yellow, the bus-lane line
        flat(xa, CENTRE_Y - 0.17, xb, CENTRE_Y - 0.05, "M_CD_PaintYellow")
        flat(xa, CENTRE_Y + 0.05, xb, CENTRE_Y + 0.17, "M_CD_PaintYellow")
        flat(xa, BUS_LANE_Y - 0.1, xb, BUS_LANE_Y + 0.1)
    for ya, yb in ((15.8, 50), (-50, -12.6)):           # the side street's double yellow
        flat(CENTRE_X - 0.17, ya, CENTRE_X - 0.05, yb, "M_CD_PaintYellow")
        flat(CENTRE_X + 0.05, ya, CENTRE_X + 0.17, yb, "M_CD_PaintYellow")
    for x0, y0, x1, y1 in STOP_BARS:
        flat(x0, y0, x1, y1)
    for x0 in (8.3, 22.7):
        y = BO.AVENUE_Y[0] + 0.4
        while y < BO.AVENUE_Y[1] - 0.6:
            flat(x0, y, x0 + 3.0, y + 0.6)
            y += 1.2
    for y0 in (11.5, -11.5):
        x = cx0 + 0.3
        while x < cx1 - 0.5:
            flat(x, y0, x + 0.6, y0 + 3.0)
            x += 1.2
    # polish 5: BUS ONLY lettering in the curbside bus lane, read by westbound drivers (letters' tops toward the west,
    # BUS nearer the driver), and yellow tactile pads at each crosswalk landing on the sidewalk. The lane's red paint
    # was taken out again (user 2026-12-10 "버스스탑 빨간색은 지워바")
    yc = (BUS_LANE_Y + 0.1 + BO.AVENUE_Y[1]) / 2
    for x_bus, x_only in BUS_ONLY_AT:
        for word, x0 in (("BUS", x_bus), ("ONLY", x_only)):
            road_word(b, word, x0, yc, 2.3, 1.8, 0.009)
    for (x0, y0, x1, y1) in TACTILE:
        b.box((x0, y0, Z_WALK), (x1, y1, Z_WALK + 0.012), "M_CD_PaintYellow", skip=("-z",))
    ob = b.finish(c)

    m = MB("SM_CD_Manholes")
    for (x, y) in SEWER_MH:
        r = 0.45
        m.cyl((x, y, 0.004), r, 0.012, "M_CD_Props", segs=16,
              proj=cell("props", "manhole", fit=(x - r, x + r, y - r, y + r, (0, 1))))
    for (x, y, along) in DRAINS:                         # a cast-iron grate in the gutter: frame and five bars
        L, W = 0.95, 0.5
        dx, dy = (L / 2, W / 2) if along == "x" else (W / 2, L / 2)
        m.box((x - dx, y - dy, 0.0), (x + dx, y + dy, 0.012), "M_CD_IronBlack", skip=("-z",))
        for k in range(5):
            t = -0.36 + 0.18 * k
            if along == "x":
                m.box((x + t * L / 0.9 - 0.025, y - dy + 0.06, 0.012), (x + t * L / 0.9 + 0.025, y + dy - 0.06, 0.02),
                      "M_CD_Curb", skip=("-z",))
            else:
                m.box((x - dx + 0.06, y + t * L / 0.9 - 0.025, 0.012), (x + dx - 0.06, y + t * L / 0.9 + 0.025, 0.02),
                      "M_CD_Curb", skip=("-z",))
    m.finish(c)
    return ob


# ----------------------------------------------------------------------------------------------- the painted floor
# 2026-12-11 (reports/실시간 3D 그림풍 배경 기법.md option 1, user "ㄱㄱ"): the cel shader lights a flat floor with one
# value and the engine's pools are added light (pink-white on the lilac ground), so the floor the battle camera sees
# carries one unique painted texture with the light a painter adds: warm pools, contact darkness, slab and asphalt
# variation, the far corner's air. cd_floorpaint.py makes it: the tiled floor rendered from above, lit by Codex's
# painting of the battle view. The rectangle is aligned to the iso screen (yaw 30) and covers the 21:9 frame's floor
# (67.3 x 34.2 m) with a margin: 70 x 35 m on 4096 x 2048 (58.5 px/m).
# 2026-12-11, board 29 x 12: the wider view sees r -36.6..43.6, f -16.1..24.6; 85 x 42.5 m (48.2 px/m, the screen is
# ~38 px/m at 1080p). The painting was grown, not repainted: cd_floorpaint.py extend (old rect -35, 35, -16.5, 18.5).
FLOOR_R = (math.cos(math.radians(BO.ISO_YAW)), -math.sin(math.radians(BO.ISO_YAW)))   # screen right, on the ground
FLOOR_F = (-FLOOR_R[1], FLOOR_R[0])                                                   # away from the camera
FLOOR_RECT = (-38.0, 47.0, -16.6, 25.9)                                               # r0, r1, f0, f1 (m)
FLOOR_TEX = TEX / "T_CD_FloorPaint.png"


def floor_rf(x, y):
    return x * FLOOR_R[0] + y * FLOOR_R[1], x * FLOOR_F[0] + y * FLOOR_F[1]


def apply_floor_paint(objs):
    """Inside FLOOR_RECT: the ground's upward faces take M_CD_FloorPaint with planar UVs (curb sides keep their tile);
    the road paint, manholes and drains are in that painting, so their own faces there go. Skipped with CD_FLOOR_TILES=1
    (cd_floorpaint.py renders that tiled floor as the painting's base) or while the texture does not exist."""
    if os.environ.get("CD_FLOOR_TILES") or not FLOOR_TEX.exists():
        return False
    r0, r1, f0, f1 = FLOOR_RECT
    mat = material("M_CD_FloorPaint")
    for ob in objs:
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        for axis, d in ((FLOOR_R, r0), (FLOOR_R, r1), (FLOOR_F, f0), (FLOOR_F, f1)):
            n = Vector((axis[0], axis[1], 0.0))
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * d, plane_no=n)
        inside = []
        for f in bm.faces:
            c = f.calc_center_median()
            r, fw = floor_rf(c.x, c.y)
            if r0 < r < r1 and f0 < fw < f1:
                inside.append(f)
        if ob.name == "SM_CD_Ground":
            if mat.name not in me.materials:
                me.materials.append(mat)
            mi = list(me.materials).index(mat)
            uv = bm.loops.layers.uv.active
            for f in inside:
                if f.normal.z < 0.9 or f.calc_center_median().z < -0.05:
                    continue
                f.material_index = mi
                for lp in f.loops:
                    r, fw = floor_rf(lp.vert.co.x, lp.vert.co.y)
                    lp[uv].uv = ((r - r0) / (r1 - r0), (fw - f0) / (f1 - f0))
        else:
            bmesh.ops.delete(bm, geom=inside, context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.update()
    return True


# ----------------------------------------------------------------------------------------------- world: buildings
FLOOR_H, SHOP_H = 3.2, 4.0
BAY_W = 3.2


REVEAL = 0.2                                   # window and shop recess depth (m)
SHOP_GLASS_V = 0.70                            # the shop paintings: glass and door below this v, sign band above
SIGN_V = 0.84


def sub(rect, su0, su1, sv0, sv1):
    u0, u1, v0, v1 = rect
    return (u0 + (u1 - u0) * su0, u0 + (u1 - u0) * su1, v0 + (v1 - v0) * sv0, v0 + (v1 - v0) * sv1)


def window_bay(b, x0, x1, z0, z1, y, key, lit):
    """One storey bay: the brick wall painted round a real window opening, the reveals (brick), the glass set back by
    REVEAL (lit glass on the unlit material), a stone sill and lintel. Polish 1 (user 2026-12-10 "너무 저퀄"): flat
    painted bays read as wallpaper; the camera sees the reveals."""
    r = cell_rect("bays", key)
    wu0, wu1, wv0, wv1 = WINDOW_RECT
    wx0, wx1 = x0 + (x1 - x0) * wu0, x0 + (x1 - x0) * wu1
    wz0, wz1 = z0 + (z1 - z0) * wv0, z0 + (z1 - z0) * wv1
    if not seen([(x0, y, z0), (x1, y, z0), (x0, y, z1), (x1, y, z1)]):
        # outside every game shot: the painted bay and, when lit, its glowing glass (budget: GPU vertices)
        b.rect_y(x0, x1, z0, z1, y, "M_CD_Bays", r)
        if lit:
            b.rect_y(wx0, wx1, wz0, wz1, y - 0.015, "M_CD_BaysLit", sub(r, wu0, wu1, wv0, wv1))
        return
    # wall round the opening: left, right, below, above
    b.rect_y(x0, wx0, z0, z1, y, "M_CD_Bays", sub(r, 0, wu0, 0, 1))
    b.rect_y(wx1, x1, z0, z1, y, "M_CD_Bays", sub(r, wu1, 1, 0, 1))
    b.rect_y(wx0, wx1, z0, wz0, y, "M_CD_Bays", sub(r, wu0, wu1, 0, wv0))
    b.rect_y(wx0, wx1, wz1, z1, y, "M_CD_Bays", sub(r, wu0, wu1, wv1, 1))
    # reveals (inner faces of the opening)
    yi = y + REVEAL
    b.quad([(wx0, y, wz0), (wx0, yi, wz0), (wx0, yi, wz1), (wx0, y, wz1)], "M_CD_BrickRed", proj=None)
    b.quad([(wx1, yi, wz0), (wx1, y, wz0), (wx1, y, wz1), (wx1, yi, wz1)], "M_CD_BrickRed", proj=None)
    b.quad([(wx0, y, wz0), (wx1, y, wz0), (wx1, yi, wz0), (wx0, yi, wz0)], "M_CD_Stone", proj=None)
    b.quad([(wx0, yi, wz1), (wx1, yi, wz1), (wx1, y, wz1), (wx0, y, wz1)], "M_CD_BrickRed", proj=None)
    b.rect_y(wx0, wx1, wz0, wz1, yi, "M_CD_BaysLit" if lit else "M_CD_GlassDark", sub(r, wu0, wu1, wv0, wv1))
    # stone sill and lintel
    b.box((wx0 - 0.12, y - 0.14, wz0 - 0.12), (wx1 + 0.12, y + 0.02, wz0), "M_CD_Stone", bevel=0.03)
    b.box((wx0 - 0.16, y - 0.1, wz1), (wx1 + 0.16, y + 0.02, wz1 + 0.2), "M_CD_Stone", bevel=0.03)


def awning(b, ax0, ax1, y, za, out, cell_name):
    """A canvas awning: a curved slope from the wall (za) out `out` m, a scalloped valance; stripes repeat every 1.5 m."""
    r = cell_rect("props", cell_name)
    prof = [(0.0, 0.0), (0.35 * out, -0.08), (0.7 * out, -0.26), (out, -0.55)]           # (out, down) along the slope
    n = max(1, round((ax1 - ax0) / 1.5))
    w = (ax1 - ax0) / n
    for k in range(n):
        x0, x1 = ax0 + k * w, ax0 + (k + 1) * w
        for j in range(len(prof) - 1):
            (o0, d0), (o1, d1) = prof[j], prof[j + 1]
            v0, v1 = r[2] + (r[3] - r[2]) * (1 - j / 3), r[2] + (r[3] - r[2]) * (1 - (j + 1) / 3)
            b.quad([(x0, y - o1, za + d1), (x1, y - o1, za + d1), (x1, y - o0, za + d0), (x0, y - o0, za + d0)],
                   "M_CD_Props", [(r[0], v1), (r[1], v1), (r[1], v0), (r[0], v0)])
        # valance with two scallops per segment
        zt, zb = za + prof[-1][1], za + prof[-1][1] - 0.32
        yv = y - out
        pts = [(x0, zt), (x1, zt)]
        b.quad([(x0, yv, zb + 0.08), (x1, yv, zb + 0.08), (x1, yv, zt), (x0, yv, zt)], "M_CD_Props",
               [(r[0], r[2]), (r[1], r[2]), (r[1], r[2] + 0.02), (r[0], r[2] + 0.02)])
        for t in range(2):
            xa, xb = x0 + w * t / 2, x0 + w * (t + 1) / 2
            xm = (xa + xb) / 2
            f = b.bm.faces.new([b.bm.verts.new((xa, yv, zb + 0.08)), b.bm.verts.new((xm, yv, zb - 0.05)),
                                b.bm.verts.new((xb, yv, zb + 0.08))][::-1])
            f.material_index = b.mi("M_CD_Props")
            for lp in f.loops:
                lp[b.uv].uv = (r[0] + (r[1] - r[0]) * 0.5, r[2] + 0.01)
    for xs in (ax0, ax1):                                   # side cheeks
        pts = [(xs, y, za)] + [(xs, y - o, za + d) for o, d in prof[1:]] + [(xs, y - out, za + prof[-1][1] - 0.24)]
        if xs == ax1:
            pts = pts[::-1]
        f = b.bm.faces.new([b.bm.verts.new(p) for p in pts])
        f.material_index = b.mi("M_CD_Props")
        for lp in f.loops:
            lp[b.uv].uv = (r[0] + (r[1] - r[0]) * 0.5, r[2] + (r[3] - r[2]) * 0.5)


def facade_building(b, x0, x1, y, h, brick, lit_ratio, seed, shop, awn, face=-1, fire_escape=True, depth=18.0,
                    ac=True):
    """One walk-up on the building line y (front facing -Y): brick box (sides, roof), window bays with real openings
    (lit windows glow), a recessed shopfront with its sign band, an awning, a stone cornice, a fire escape. Returns the
    point in front of the shop for its light socket."""
    y_back = y + depth
    zb = Z_WALK
    # Codex painted the "tan" bays in red-brown brick too: every side wall is red brick (the bay variants differ)
    b.box((x0, y, zb - 0.2), (x1, y_back, zb + h), "M_CD_BrickRed", skip=("-y", "-z"))
    floors = max(1, int((h - SHOP_H - 0.8) // FLOOR_H))
    bays = max(1, round((x1 - x0) / BAY_W))
    bw = (x1 - x0) / bays
    rnd = (seed * 9301 + 49297) % 233280
    z_top = zb + SHOP_H + floors * FLOOR_H
    for k in range(floors):
        z0 = zb + SHOP_H + k * FLOOR_H
        for i in range(bays):
            rnd = (rnd * 9301 + 49297) % 233280
            lit = (rnd / 233280.0) < lit_ratio
            key = f"{brick}_{'lit' if lit else 'dark'}"
            bx0, bx1 = x0 + i * bw, x0 + (i + 1) * bw
            window_bay(b, bx0, bx1, z0, z0 + FLOOR_H, y, key, lit)
            if not lit and ac and (rnd % 3 == 0) and k < 3 and seen([((bx0 + bx1) / 2, y, z0 + 1.0)]):
                cxw = (bx0 + bx1) / 2
                zs = z0 + FLOOR_H * WINDOW_RECT[2]
                b.box((cxw - 0.36, y - 0.42, zs + 0.02), (cxw + 0.36, y + 0.1, zs + 0.5), "M_CD_Stone", bevel=0.04)
    # parapet above the top floor (brick), stone cornices
    b.rect_y(x0, x1, z_top, zb + h, y, "M_CD_BrickRed", (x0 / 1.4, x1 / 1.4, z_top / 1.4, (zb + h) / 1.4))
    b.box((x0 - 0.05, y - 0.45, z_top - 0.05), (x1 + 0.05, y + 0.2, z_top + 0.35), "M_CD_Stone", bevel=0.06)
    b.box((x0 - 0.05, y - 0.25, zb + h - 0.05), (x1 + 0.05, y + 0.2, zb + h + 0.25), "M_CD_Stone", bevel=0.05)
    # ground floor: brick piers at both ends, a dark sign-band cornice, the shopfront set back REVEAL*2
    zs = zb + SHOP_H - 0.25
    b.box((x0, y - 0.16, zb), (x0 + 0.38, y, zs + 0.25), "M_CD_BrickRed", bevel=0.03)
    b.box((x1 - 0.38, y - 0.16, zb), (x1, y, zs + 0.25), "M_CD_BrickRed", bevel=0.03)
    # a plate behind each pier: the box has no front wall on the ground floor (the shop is set back), so a line of sight
    # past a pier's bevelled back edge reached the open box (empty pixels in the game's fill test, 2026-12-11)
    for px0, px1 in ((x0, x0 + 0.38), (x1 - 0.38, x1)):
        b.rect_y(px0, px1, zb, zs + 0.3, y + 0.02, "M_CD_BrickRed", (px0 / 1.4, px1 / 1.4, zb / 1.4, (zs + 0.3) / 1.4))
    b.box((x0, y - 0.3, zs), (x1, y, zs + 0.3), "M_CD_IronBlack", bevel=0.04)
    sx0, sx1 = x0 + 0.38, x1 - 0.38
    sr = cell_rect("shops", shop)
    zg = zb + (zs - zb) * 0.82                              # top of the glass; the sign band above it, on the wall
    yi = y + 2 * REVEAL
    b.rect_y(sx0, sx1, zb, zg, yi, "M_CD_ShopsLit", sub(sr, 0, 1, 0, SHOP_GLASS_V))
    b.rect_y(sx0, sx1, zg, zs, y, "M_CD_ShopsLit", sub(sr, 0, 1, SHOP_GLASS_V, SIGN_V))
    b.quad([(sx0, y, zb), (sx0, yi, zb), (sx0, yi, zg), (sx0, y, zg)], "M_CD_IronBlack")
    b.quad([(sx1, yi, zb), (sx1, y, zb), (sx1, y, zg), (sx1, yi, zg)], "M_CD_IronBlack")
    b.quad([(sx0, yi, zg), (sx1, yi, zg), (sx1, y, zg), (sx0, y, zg)], "M_CD_IronBlack")
    b.box((sx0, y - 0.04, zb), (sx1, yi, zb + 0.08), "M_CD_Stone")                      # threshold
    if awn:
        awning(b, x0 + 0.45, x1 - 0.45, y - 0.02, zs - 0.05, 1.35, awn)
    # fire escape: landings at every upper floor, rails, stairs between them, a drop ladder under the first
    if fire_escape and floors >= 2 and (x1 - x0) >= 6.0:
        fx0, fx1 = (x0 + x1) / 2 - 2.1, (x0 + x1) / 2 + 2.1
        d = 1.15
        for k in range(floors):
            zl = zb + SHOP_H + k * FLOOR_H + 0.05
            if not seen([(fx0, y - d, zl), (fx1, y - d, zl), (fx0, y - d, zl + 1.0), (fx1, y - d, zl + 1.0)]):
                continue
            b.box((fx0, y - d, zl - 0.06), (fx1, y, zl), "M_CD_IronBlack")
            # polish 2 (user "너무 자글자글"): nine 4 cm balusters a landing aliased into a black grid; a rail, a
            # mid rail and four posts, thicker, read as the concept's open ironwork
            b.box((fx0, y - d, zl + 0.92), (fx1, y - d + 0.08, zl + 1.0), "M_CD_IronBlack")
            b.box((fx0, y - d, zl + 0.42), (fx1, y - d + 0.06, zl + 0.48), "M_CD_IronBlack")
            for xb in (fx0, fx1 - 0.08):
                b.box((xb, y - d, zl + 0.92), (xb + 0.08, y, zl + 1.0), "M_CD_IronBlack")
            for j in range(4):
                xb = fx0 + (fx1 - fx0 - 0.07) * j / 3
                b.box((xb, y - d, zl), (xb + 0.07, y - d + 0.07, zl + 0.95), "M_CD_IronBlack")
            if k + 1 < floors:
                zn = zl + FLOOR_H
                xa, xe = (fx0 + 0.3, fx1 - 1.2) if k % 2 == 0 else (fx1 - 0.3, fx0 + 1.2)
                for yy in (y - 0.95, y - 0.35):
                    b.bar((xa, yy, zl), (xe, yy, zn), 0.06, "M_CD_IronBlack")
                for t in range(1, 5):
                    f = t / 5
                    xm, zm = xa + (xe - xa) * f, zl + (zn - zl) * f
                    b.box((xm - 0.12, y - 0.95, zm - 0.02), (xm + 0.12, y - 0.35, zm + 0.02), "M_CD_IronBlack")
        zl = zb + SHOP_H + 0.05
        for xx in (fx1 - 0.75, fx1 - 0.35):
            b.box((xx, y - d + 0.1, zl - 1.6), (xx + 0.04, y - d + 0.14, zl), "M_CD_IronBlack")
        for t in range(1, 6):
            b.box((fx1 - 0.75, y - d + 0.1, zl - 1.6 + t * 0.28), (fx1 - 0.31, y - d + 0.14, zl - 1.57 + t * 0.28),
                  "M_CD_IronBlack")
    return ((x0 + x1) / 2, y - 1.4, zb + 1.0)


def water_tank(b, x, y, z):
    for dx in (-1.1, 1.1):
        for dy in (-1.1, 1.1):
            b.box((x + dx - 0.08, y + dy - 0.08, z), (x + dx + 0.08, y + dy + 0.08, z + 2.4), "M_CD_IronBlack")
    b.box((x - 1.5, y - 1.5, z + 2.3), (x + 1.5, y + 1.5, z + 2.45), "M_CD_IronBlack")
    b.cyl((x, y, z + 4.2), 1.75, 3.5, "M_CD_Stone", segs=12)
    b.cyl((x, y, z + 6.4), 1.85, 0.9, "M_CD_IronBlack", segs=12, r_top=0.12)


NW_ROW = [  # (width, height, brick, shop, awning, lit ratio); polish 1: the concept lights nearly every window
    (7.0, 18.0, "red", "laundromat", "awning_blue", 0.75), (6.0, 15.0, "tan", "closed", None, 0.6),
    (8.0, 24.0, "red", "deli", "awning_red", 0.8), (6.5, 16.0, "tan", "laundromat", "awning_blue", 0.7),
    (7.5, 21.0, "red", "deli", "awning_red", 0.75), (6.0, 14.0, "tan", "closed", None, 0.6),
    (9.0, 19.0, "red", "laundromat", "awning_blue", 0.8),
]
NE_ROW = [(8.0, 20.0, "tan", "diner", "awning_red", 0.8), (7.0, 15.0, "red", "deli", "awning_blue", 0.7),
          (9.0, 23.0, "tan", "closed", None, 0.6)]


def build_buildings(c):
    """North blocks on the building line y 15.5 (the walk-ups whose ground floors and fire escapes the camera sees),
    the corner diner at the intersection, back rows, and plain masses for the south blocks."""
    b = MB("SM_CD_BuildingsN")
    shops = []
    x, i = -50.0, 0
    while x < 8.0 - 0.5:
        w, h, brick, shop, awn, lit = NW_ROW[i % len(NW_ROW)]
        w = min(w, 8.0 - x)
        if x + w >= 8.0 - 0.5:                                    # the corner building: a lower diner block
            h, brick, shop, awn, lit = 11.4, "tan", "diner", "awning_red", 0.7
        shops.append(facade_building(b, x, x + w, BO.LINE_N, h, brick, lit, i + 3, shop, awn))
        if i % 3 == 1 and h > 12:
            water_tank(b, x + w / 2, BO.LINE_N + 11.0, Z_WALK + h)
        x += w
        i += 1
    x, i = 26.0, 0
    while x < 50 - 0.5:
        w, h, brick, shop, awn, lit = NE_ROW[i % len(NE_ROW)]
        w = min(w, 50 - x)
        shops.append(facade_building(b, x, x + w, BO.LINE_N, h, brick, lit, i + 11, shop, awn))
        x += w
        i += 1
    ob = b.finish(c)

    # back rows and the south blocks: brick masses with window bays on their camera-facing sides (south, west)
    m = MB("SM_CD_BuildingsFar")
    def mass(x0, x1, y0, y1, h, brick, bays_south=True, bays_west=True):
        m.box((x0, y0, Z_WALK - 0.2), (x1, y1, Z_WALK + h), "M_CD_BrickRed", skip=("-z",))
        if bays_south or bays_west:
            for k in range(int((h - 1.0) // FLOOR_H)):
                z0 = Z_WALK + 1.0 + k * FLOOR_H
                if bays_south:
                    n = max(1, round((x1 - x0) / BAY_W))
                    for j in range(n):
                        key = f"{brick}_{'lit' if (j * 7 + k * 3 + int(x0)) % 5 < 2 else 'dark'}"
                        m.rect_y(x0 + (x1 - x0) * j / n, x0 + (x1 - x0) * (j + 1) / n, z0, z0 + FLOOR_H, y0 - 0.01,
                                 "M_CD_Bays", cell_rect("bays", key))
                if bays_west:
                    n = max(1, round((y1 - y0) / BAY_W))
                    for j in range(n):
                        key = f"{brick}_{'lit' if (j * 5 + k * 3 + int(y0)) % 6 < 2 else 'dark'}"
                        m.rect_x(y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n, z0, z0 + FLOOR_H, x0 - 0.01,
                                 "M_CD_Bays", cell_rect("bays", key))
    x, i = -50.0, 0
    while x < 8.0 - 0.5:
        w = [7.0, 6.0, 8.0, 6.5, 7.5, 6.0, 9.0][i % 7]
        w = min(w, 8.0 - x)
        mass(x, x + w, BO.LINE_N + 18.0, 50.0, [26, 30, 22, 34, 28, 24, 31][i % 7], "tan" if i % 2 else "red")
        x += w
        i += 1
    for i, (x0, x1, h) in enumerate(((26, 34, 30), (34, 42, 26), (42, 50, 33))):
        mass(x0, x1, BO.LINE_N + 18.0, 50.0, h, "red" if i % 2 else "tan")
    for i, (x0, x1, h) in enumerate(((-50, -42, 17), (-42, -35, 22), (-35, -28, 14))):
        mass(x0, x1, -30.0, BO.LINE_S, h, "red" if i % 2 else "tan", bays_south=False)
    # Unity draft 1 (20261210-145930): blocks 16-24 m tall just behind the park threw their shadows (south sun, 38 deg)
    # 26 m north over the park, the sidewalk and the avenue's lower left: lower and further back (shadow ends in the park)
    for i, (x0, x1, h) in enumerate(((-28, -18, 12), (-18, -9, 10), (-9, 0, 14), (0, 8, 11))):
        mass(x0, x1, -50.0, -42.0, h, "red" if i % 2 else "tan", bays_south=False)
    for i, (x0, x1, h) in enumerate(((26, 34, 16), (34, 42, 21), (42, 50, 18))):
        mass(x0, x1, -50.0, BO.LINE_S, h, "red" if i % 2 else "tan", bays_south=False)
    m.finish(c)
    return ob, shops


# ----------------------------------------------------------------------------------------------- world: park, subway
def build_park(c):
    """Low black iron fence round the park (pickets with spear tips, two rails, posts with ball caps), a gate on the
    sidewalk side. Pickets only where the game shot sees them (east part); rails and posts all round."""
    b = MB("SM_CD_ParkFence")
    px0, px1 = BO.PARK["x"]
    py0, py1 = BO.PARK["y"]
    yN, xE, xW = py1 - 0.25, px1 - 0.25, px0 + 0.25
    H = 1.15
    runs = [((xW, yN), (-12.0, yN)), ((-9.0, yN), (xE, yN)), ((xE, yN), (xE, py0)), ((xW, py0), (xW, yN))]
    for (ax, ay), (bx, by) in runs:
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        for zr in (0.22, H - 0.18):
            b.bar((ax, ay, Z_WALK + zr), (bx, by, Z_WALK + zr), 0.05, "M_CD_IronBlack")
        n = int(L // 2.4)
        for k in range(n + 1):
            x, y = ax + ux * L * k / max(n, 1), ay + uy * L * k / max(n, 1)
            b.box((x - 0.06, y - 0.06, Z_WALK), (x + 0.06, y + 0.06, Z_WALK + H + 0.05), "M_CD_IronBlack")
            b.blob((x, y, Z_WALK + H + 0.12), 0.09, 1.0, "M_CD_IronBlack", subdiv=1)
        seen = (ax > -16 or bx > -16) and min(ay, by) > -26     # pickets only in the game shot
        if not seen:
            continue
        step = 0.34                                      # polish 2: 4 cm pickets every 0.2 m aliased; 6 cm every 0.34 m
        for k in range(1, int(L / step)):
            x, y = ax + ux * step * k, ay + uy * step * k
            if x < -16 or y < -26:
                continue
            b.box((x - 0.03, y - 0.03, Z_WALK + 0.05), (x + 0.03, y + 0.03, Z_WALK + H), "M_CD_IronBlack")
            # spear tip
            b.poly([(x - 0.05, y - 0.05, Z_WALK + H), (x + 0.05, y - 0.05, Z_WALK + H),
                    (x + 0.05, y + 0.05, Z_WALK + H), (x - 0.05, y + 0.05, Z_WALK + H)],
                   [(x - 0.002, y - 0.002, Z_WALK + H + 0.12), (x + 0.002, y - 0.002, Z_WALK + H + 0.12),
                    (x + 0.002, y + 0.002, Z_WALK + H + 0.12), (x - 0.002, y + 0.002, Z_WALK + H + 0.12)],
                   "M_CD_IronBlack", caps=False)
    return b.finish(c)


def build_subway(c):
    """The subway stair: a hole in the south sidewalk, granite steps down westward to a landing and a dark doorway,
    white-tiled pit walls, green iron railings on three sides (open at the east end), two globe lamps at the top."""
    b = MB("SM_CD_SubwayEntrance")
    sx0, sx1 = BO.SUBWAY["x"]
    sy0, sy1 = BO.SUBWAY["y"]
    D = BO.SUBWAY["depth"]
    steps = 14
    run = (sx1 - sx0 - 0.8) / steps
    for i in range(steps):
        x_hi = sx1 - i * run
        z_top = Z_WALK - (i + 1) * D / steps
        b.box((x_hi - run, sy0, z_top - 0.25), (x_hi, sy1, z_top), "M_CD_Curb", skip=("-z", "-y", "+y"))
    b.box((sx0, sy0, -D - 0.3), (sx0 + 0.8, sy1, Z_WALK - D), "M_CD_Curb", skip=("-z",))
    # pit walls (inner faces), tiled
    b.rect_y(sx0, sx1, -D - 0.3, Z_WALK, sy0, "M_CD_TileWhite", (sx0 / 1.2, sx1 / 1.2, -D / 1.2, Z_WALK / 1.2), facing=1)
    b.rect_y(sx0, sx1, -D - 0.3, Z_WALK, sy1, "M_CD_TileWhite", (sx0 / 1.2, sx1 / 1.2, -D / 1.2, Z_WALK / 1.2), facing=-1)
    b.rect_x(sy0, sy1, -D - 0.3, Z_WALK, sx0, "M_CD_TileWhite", (sy0 / 1.2, sy1 / 1.2, -D / 1.2, Z_WALK / 1.2), facing=1)
    b.rect_x(sy0 + 0.2, sy1 - 0.2, Z_WALK - D, Z_WALK - D + 2.3, sx0 + 0.01, "M_CD_IronBlack", (0, 1, 0, 1), facing=1)
    # railings (polish 3, user: "지하도 느낌이 개구린데"): the concept's heavy green ironwork: a green plinth, a broad
    # top rail and a bottom rail, square posts with caps at the corners and every 1.25 m, balusters every 0.2 m
    H = 1.1
    sides = (((sx0, sy0), (sx1, sy0)), ((sx0, sy1), (sx1, sy1)), ((sx0, sy0), (sx0, sy1)))
    for (ax, ay), (bx, by) in sides:
        b.box((min(ax, bx) - 0.16, min(ay, by) - 0.16, Z_WALK), (max(ax, bx) + 0.16, max(ay, by) + 0.16, Z_WALK + 0.2),
              "M_CD_IronGreen", bevel=0.03)
        b.bar((ax, ay, Z_WALK + H), (bx, by, Z_WALK + H), 0.11, "M_CD_IronGreen")
        b.bar((ax, ay, Z_WALK + 0.32), (bx, by, Z_WALK + 0.32), 0.06, "M_CD_IronGreen")
        L = math.hypot(bx - ax, by - ay)
        nb = int(L / 0.2)
        for k in range(1, nb):
            x, y = ax + (bx - ax) * k / nb, ay + (by - ay) * k / nb
            b.box((x - 0.025, y - 0.025, Z_WALK + 0.2), (x + 0.025, y + 0.025, Z_WALK + H), "M_CD_IronGreen")
        npo = max(1, round(L / 1.25))
        for k in range(npo + 1):
            x, y = ax + (bx - ax) * k / npo, ay + (by - ay) * k / npo
            b.box((x - 0.075, y - 0.075, Z_WALK + 0.2), (x + 0.075, y + 0.075, Z_WALK + H + 0.1), "M_CD_IronGreen", bevel=0.015)
            b.box((x - 0.1, y - 0.1, Z_WALK + H + 0.1), (x + 0.1, y + 0.1, Z_WALK + H + 0.17), "M_CD_IronGreen", bevel=0.02)
            b.blob((x, y, Z_WALK + H + 0.24), 0.07, 1.0, "M_CD_IronGreen", subdiv=1)
    # globe lamps at the stair top: fluted base, post, collar, a big warm globe
    for y in (sy0, sy1):
        x = sx1 - 0.05
        b.cyl((x, y, Z_WALK + 0.42), 0.17, 0.44, "M_CD_IronGreen", segs=8, r_top=0.12)
        b.cyl((x, y, Z_WALK + 1.5), 0.075, 1.75, "M_CD_IronGreen", segs=8, r_top=0.06)
        b.cyl((x, y, Z_WALK + 2.42), 0.12, 0.12, "M_CD_IronGreen", segs=8)
        b.blob((x, y, Z_WALK + 2.78), 0.33, 1.0, "M_CD_PropsLit", subdiv=2, proj=cell("props", "globe"))
        b.cyl((x, y, Z_WALK + 3.14), 0.05, 0.1, "M_CD_IronGreen", segs=6)
    return b.finish(c)


# draft 2 (Unity 20261210-150523 next to the concept): the concept frames the bottom with full, leafy crowns; two
# low-poly blobs read as dark boulders. More, smaller clumps per crown, and two more trees near the bottom edge
# (their shadows, sun 38 deg, end on the south sidewalk; their crowns stay clear of the subway stair on screen)
TREES = [(-24, -17, 1.0), (-16, -18, 1.1), (-8, -17.5, 1.0), (-20, -24, 1.15), (-10, -25, 1.0), (0, -26, 1.1),
         (5.0, -24.0, 0.95), (4.2, -21.5, 0.9), (-3.5, -21.0, 1.0)]   # (4.2, -21.5): clear of the bench
CROWN = [(0, 0, 5.9, 1.9), (1.4, 0.4, 5.3, 1.45), (-1.3, -0.5, 5.4, 1.5), (0.4, -1.3, 5.6, 1.4), (-0.5, 1.2, 5.7, 1.4),
         (0.6, 0.3, 7.0, 1.35), (-0.6, -0.4, 6.9, 1.3), (1.1, -0.9, 6.4, 1.2), (-1.0, 0.8, 6.5, 1.2)]


def build_trees(c, trees=None):
    """Park trees: a dark trunk with two limbs and a crown of chunky leaf clumps (sway vertex colour on the crown)."""
    b = MB("SM_CD_Trees")
    for i, (x, y, s) in enumerate(TREES if trees is None else trees):
        b.cyl((x, y, Z_WALK + 1.6 * s), 0.24 * s, 3.2 * s, "M_CD_IronBlack", segs=7, r_top=0.17 * s)
        for dx, dy in ((0.9, 0.3), (-0.7, -0.5)):
            b.bar((x, y, Z_WALK + 2.6 * s), (x + dx * s, y + dy * s, Z_WALK + 4.0 * s), 0.16 * s, "M_CD_IronBlack")
        for k, (dx, dy, dz, r) in enumerate(CROWN):
            j = ((i * 7 + k * 3) % 5 - 2) * 0.08
            b.blob((x + (dx + j) * s, y + (dy - j) * s, Z_WALK + dz * s), r * s * (1 + j * 0.5), 0.82, "M_CD_Foliage",
                   subdiv=1)
    ob = b.finish(c, smooth_angle=70)
    sway_by_height(ob, Z_WALK + 3.5, Z_WALK + 8.0)
    return ob


# ----------------------------------------------------------------------------------------------- library assets
BUS_L, BUS_W, BUS_H, BUS_Z = 12.0, 2.6, 3.2, 0.32      # length, width, roof height, body bottom
BUS_BAY = 2.0
DOORS_X = (-4.8, 0.6)                                  # local door centres (front door near the front at -x)
DOOR_W = 1.1


def build_bus(lib):
    """The empty city bus at its held state, front at local -X (it drives west), doors on the far (+Y) curb side.
    Polish 3 (user: "버스... 개구린데"): the Tripo bus read soft and blobby with a flat amber band. Built crisp from the
    concept instead, in three parts so the windows can sit in: a lower body (white skirt and blue stripe of Codex's
    bus bay), the window band (white pillars, the painted window with its dark frame and the lit empty seats recessed
    4 cm on the unlit material, black reveals), and the roof with rounded shoulders; the painted front (lit windscreen
    with the destination sign) and rear; roof pods with grilles, black wheel arches, tyres and light hubs."""
    b = MB("SM_CD_Bus")
    hl, hw = BUS_L / 2, BUS_W / 2
    z0, zt, R = BUS_Z, BUS_H, 0.36
    zw0 = z0 + (zt - z0) * 0.40                          # window sill
    zw1 = zt - R - 0.05                                  # window head (the roof shoulder starts above)
    rb = cell_rect("bus", "bay")

    def bv(u0, u1, v0, v1):                               # a sub-rectangle of the bus bay cell
        return (rb[0] + (rb[1] - rb[0]) * u0, rb[0] + (rb[1] - rb[0]) * u1,
                rb[2] + (rb[3] - rb[2]) * v0, rb[2] + (rb[3] - rb[2]) * v1)
    LOWER, GLASS, WHITE = bv(0, 1, 0.03, 0.42), bv(0.017, 0.977, 0.427, 0.907), bv(0.48, 0.5, 0.95, 0.97)
    white = cell("bus", "bay", at=(0.5, 0.96))

    def face(pts, mat, want, uvs=None):                  # one quad turned to face `want`
        f = b.quad(pts, mat, uvs)
        if f.normal.dot(Vector(want)) < 0:
            f.normal_flip()
        return f

    # lower body and roof (the window band between them is built per bay)
    b.box((-hl, -hw, z0), (hl, hw, zw0), "M_CD_Bus", proj=white)
    zs = zt - R
    prof = [(hw, zw1)] + [(hw - R + R * math.cos(math.radians(t)), zs + R * math.sin(math.radians(t))) for t in (0, 30, 60, 90)]
    ring = prof + [(-y, z) for y, z in reversed(prof)]
    b.poly([(-hl, y, z) for y, z in ring], [(hl, y, z) for y, z in ring], "M_CD_Bus", proj=white)
    # windows every 1.25 m as in the concept; each shows half of Codex's 2 m window painting (pole and lamp, or the
    # seats), so the painting keeps its proportions
    n = int(round((BUS_L - 2.0) / 1.25))
    bw = (BUS_L - 2.0) / n
    xa0 = -hl + 1.2                                      # first bay starts behind the windscreen
    halves = (bv(0.03, 0.50, 0.427, 0.907), bv(0.49, 0.965, 0.427, 0.907))
    for side in (-1, 1):
        y = side * (hw + 0.012)
        yi = side * (hw - 0.04)
        for i in range(n):
            x0, x1 = xa0 + i * bw, xa0 + (i + 1) * bw
            b.rect_y(x0, x1, z0 + 0.04, zw0, y, "M_CD_Bus", bv(0, 0.62, 0.03, 0.42) if i % 2 else bv(0.38, 1, 0.03, 0.42),
                     facing=side)
            if side > 0 and any(x0 < dx + DOOR_W / 2 + 0.1 and x1 > dx - DOOR_W / 2 - 0.1 for dx in DOORS_X):
                b.rect_y(x0, x1, zw0, zw1, y, "M_CD_Bus", WHITE, facing=side)   # door bays: the door overlay below
                continue
            gx0, gx1 = x0 + 0.08, x1 - 0.08
            b.rect_y(x0, gx0, zw0, zw1, y, "M_CD_Bus", WHITE, facing=side)
            b.rect_y(gx1, x1, zw0, zw1, y, "M_CD_Bus", WHITE, facing=side)
            b.rect_y(gx0, gx1, zw0, zw1, yi, "M_CD_BusLit", halves[(i + (side > 0)) % 2], facing=side)
            face([(gx0, y, zw0), (gx1, y, zw0), (gx1, yi, zw0), (gx0, yi, zw0)], "M_CD_IronBlack", (0, 0, 1))
            face([(gx0, y, zw1), (gx1, y, zw1), (gx1, yi, zw1), (gx0, yi, zw1)], "M_CD_IronBlack", (0, 0, -1))
            face([(gx0, y, zw0), (gx0, yi, zw0), (gx0, yi, zw1), (gx0, y, zw1)], "M_CD_IronBlack", (1, 0, 0))
            face([(gx1, y, zw0), (gx1, yi, zw0), (gx1, yi, zw1), (gx1, y, zw1)], "M_CD_IronBlack", (-1, 0, 0))
        for xa, xb in ((-hl, xa0), (xa0 + n * bw, hl)):  # solid panels at both ends of the band
            b.rect_y(xa, xb, z0 + 0.04, zw0, y, "M_CD_Bus", bv(0, 0.5, 0.03, 0.42), facing=side)
            b.rect_y(xa, xb, zw0, zw1, y, "M_CD_Bus", WHITE, facing=side)
    for dx in DOORS_X:                                   # far-side door openings (the leaves slide over them)
        b.rect_y(dx - DOOR_W / 2, dx + DOOR_W / 2, z0 + 0.04, zw1, hw + 0.02, "M_CD_BusLit", bv(0.03, 0.2, 0.5, 0.9), facing=1)
    # front: the painted face (stripe, headlights) below, the lit windscreen and destination sign above; rear painted
    fr, rr = cell_rect("bus", "front"), cell_rect("bus", "rear")

    def fv(r, v0, v1):
        return (r[0], r[1], r[2] + (r[3] - r[2]) * v0, r[2] + (r[3] - r[2]) * v1)
    xf = -hl - 0.012
    b.rect_x(-hw, hw, z0 + 0.04, zw0, xf, "M_CD_Bus", fv(fr, 0.03, 0.47), facing=-1)
    # 2026-12-11: its own material, so the painted destination sign stays when the side glass goes flat
    b.rect_x(-hw + 0.04, hw - 0.04, zw0, zt - 0.08, xf - 0.002, "M_CD_BusFrontLit", fv(fr, 0.47, 0.985), facing=-1)
    b.rect_x(-hw, hw, z0 + 0.04, zt - 0.08, hl + 0.012, "M_CD_Bus", fv(rr, 0.02, 0.985), facing=1)
    # roof pods (a grille on each), bumpers, mirrors
    for x0, x1 in ((-3.6, -1.0), (1.2, 4.2)):
        b.box((x0, -0.82, zt - 0.04), (x1, 0.82, zt + 0.28), "M_CD_Bus", bevel=0.09, bevel_segs=2, proj=white)
        b.box((x1 - 1.0, -0.5, zt + 0.28), (x1 - 0.2, 0.5, zt + 0.3), "M_CD_IronBlack")
    b.box((-hl - 0.14, -hw + 0.02, z0 - 0.02), (-hl + 0.02, hw - 0.02, z0 + 0.28), "M_CD_IronBlack", bevel=0.04)
    b.box((hl - 0.02, -hw + 0.02, z0 - 0.02), (hl + 0.14, hw - 0.02, z0 + 0.28), "M_CD_IronBlack", bevel=0.04)
    for side in (-1, 1):
        b.box((-hl - 0.32, side * (hw + 0.18) - 0.05, 2.0), (-hl - 0.2, side * (hw + 0.18) + 0.05, 2.55), "M_CD_IronBlack")
        b.bar((-hl + 0.02, side * (hw - 0.1), 2.45), (-hl - 0.26, side * (hw + 0.18), 2.45), 0.05, "M_CD_IronBlack")
    # wheels: a black arch, the tyre in front of it, a light hub
    for x in (-hl + 2.3, hl - 2.9):
        for side in (-1, 1):
            ya = side * (hw + 0.016)
            arc = [(x + 0.66 * math.cos(math.radians(t)), 0.5 + 0.66 * math.sin(math.radians(t))) for t in range(0, 181, 20)]
            pts = [(x + 0.66, z0 + 0.04)] + arc + [(x - 0.66, z0 + 0.04)]
            f = b.bm.faces.new([b.bm.verts.new((px, ya, pz)) for px, pz in pts])
            f.normal_update()
            if f.normal.y * side < 0:
                f.normal_flip()
            f.material_index = b.mi("M_CD_IronBlack")
            for lp in f.loops:
                lp[b.uv].uv = (0.5, 0.5)
            b.cyl((x, side * (hw - 0.12), 0.5), 0.5, 0.3, "M_CD_IronBlack", segs=16, axis="Y")
            b.cyl((x, side * (hw + 0.04), 0.5), 0.19, 0.02, "M_CD_IronGreen", segs=12, axis="Y")   # a dark hub (stone read yellow)
    ob = b.finish(lib, smooth_angle=35)
    set_vcol(ob)
    return ob


def build_bus_door(lib):
    """One glass door leaf (the far side). Pivot at the leaf's centre bottom; the entrance slides it toward the door
    centre to close it."""
    b = MB("SM_CD_BusDoor")
    w, h = DOOR_W / 2, BUS_H - 0.42 - BUS_Z
    b.box((-w / 2, -0.03, 0), (w / 2, 0.03, h), "M_CD_IronBlack", skip=("-z",))
    win = cell_rect("bus", "bay")
    b.rect_y(-w / 2 + 0.06, w / 2 - 0.06, 0.25, h - 0.1, 0.035, "M_CD_BusLit",
             (win[0] + 0.02, win[0] + 0.12, win[2] + (win[3] - win[2]) * 0.5, win[3] - 0.02), facing=1)
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_shelter(lib):
    """Bus shelter: four black posts, a glass roof with a black rim, a glass back (+Y, to the buildings) and sides,
    a bench inside. Origin at the centre of its footprint."""
    b = MB("SM_CD_Shelter")
    L, D, H = 4.0, 1.4, 2.5
    g = cell("props", "glass")
    for x in (-L / 2, L / 2):
        for y in (-D / 2, D / 2):
            b.box((x - 0.05, y - 0.05, 0), (x + 0.05, y + 0.05, H), "M_CD_IronBlack")
    b.box((-L / 2 - 0.15, -D / 2 - 0.2, H), (L / 2 + 0.15, D / 2 + 0.05, H + 0.14), "M_CD_IronBlack", bevel=0.03)
    b.box((-L / 2 - 0.08, -D / 2 - 0.13, H + 0.14), (L / 2 + 0.08, D / 2 - 0.02, H + 0.16), "M_CD_Props", proj=g)
    b.box((-L / 2, D / 2 - 0.03, 0.15), (L / 2, D / 2 + 0.01, H - 0.05), "M_CD_Props", proj=g)
    for x in (-L / 2, L / 2):
        b.box((x - 0.02, -D / 2 + 0.35, 0.15), (x + 0.02, D / 2, H - 0.05), "M_CD_Props", proj=g)
    b.box((-L / 2 + 0.4, D / 2 - 0.45, 0.42), (L / 2 - 0.4, D / 2 - 0.08, 0.48), "M_CD_IronBlack")
    for x in (-L / 2 + 0.6, L / 2 - 0.6):
        b.box((x - 0.04, D / 2 - 0.4, 0), (x + 0.04, D / 2 - 0.1, 0.42), "M_CD_IronBlack")
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


LAMP_HEAD = (0.0, -1.05, 5.15)                         # the lantern globe centre, local (the arm reaches -Y)


def build_lamp(lib):
    """New York cast-iron street lamp: fluted base, tapering green post, a crook arm over the road (-Y) carrying a
    lantern with a glowing globe. Origin at the post foot."""
    b = MB("SM_CD_StreetLamp")
    b.cyl((0, 0, 0.45), 0.24, 0.9, "M_CD_IronGreen", segs=8, r_top=0.17)
    b.cyl((0, 0, 0.95), 0.2, 0.12, "M_CD_IronGreen", segs=8)
    b.cyl((0, 0, 3.4), 0.1, 4.9, "M_CD_IronGreen", segs=8, r_top=0.07)
    b.blob((0, 0, 5.9), 0.1, 1.0, "M_CD_IronGreen", subdiv=1)
    # crook: an arc from the post top over to -Y, ending above the lantern
    pts = []
    R = 0.55
    for k in range(7):
        a = math.pi * k / 6
        pts.append(Vector((0, -R + R * math.cos(a) - 0.0, 5.7 + R * math.sin(a) * 0.9)))
    pts = [Vector((0, 0, 5.7))] + [Vector((0, p.y - R, p.z)) for p in pts]
    pts = [Vector((0, 0, 5.75)), Vector((0, -0.25, 6.05)), Vector((0, -0.6, 6.15)), Vector((0, -0.9, 6.0)),
           Vector((0, -1.05, 5.75)), Vector((0, -1.05, 5.55))]
    for p0, p1 in zip(pts, pts[1:]):
        b.bar(p0, p1, 0.07, "M_CD_IronGreen")
    hx, hy, hz = LAMP_HEAD
    b.cyl((hx, hy, hz + 0.33), 0.2, 0.1, "M_CD_IronGreen", segs=8, r_top=0.08)
    b.blob((hx, hy, hz), 0.26, 1.15, "M_CD_PropsLit", subdiv=2, proj=cell("props", "globe"))
    b.cyl((hx, hy, hz - 0.3), 0.08, 0.08, "M_CD_IronGreen", segs=8)
    ob = b.finish(lib, smooth_angle=50)
    set_vcol(ob)
    return ob


def build_signal_pole(lib):
    """Black traffic-signal pole with a mast arm along local +Y and a three-lamp signal head at its end (lamps facing
    -X, the camera side). Origin at the pole foot."""
    b = MB("SM_CD_SignalPole")
    b.cyl((0, 0, 0.3), 0.22, 0.6, "M_CD_IronBlack", segs=8, r_top=0.16)
    b.cyl((0, 0, 3.0), 0.13, 5.4, "M_CD_IronBlack", segs=8, r_top=0.1)
    b.bar((0, 0, 5.35), (0, 6.0, 5.55), 0.12, "M_CD_IronBlack")
    b.bar((0, 0, 4.7), (0, 1.6, 5.4), 0.06, "M_CD_IronBlack")
    for y in (3.4, 5.6):                                   # two signal heads on the arm
        b.box((-0.2, y - 0.17, 4.2), (0.2, y + 0.17, 5.35), "M_CD_IronBlack", bevel=0.03)
        b.rect_x(y - 0.15, y + 0.15, 4.25, 5.3, -0.205, "M_CD_PropsLit", cell_rect("props", "signal"), facing=-1)
    # polish 4: the side street's traffic has its own head on the pole, facing along local +Y (the far-side approach)
    b.box((-0.17, 0.14, 3.4), (0.17, 0.46, 4.45), "M_CD_IronBlack", bevel=0.03)
    b.rect_y(-0.14, 0.14, 3.45, 4.4, 0.465, "M_CD_PropsLit", cell_rect("props", "signal"), facing=1)
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_ped_signal(lib):
    """Pedestrian signal head (glowing orange hand on the -X and -Y faces), clamped to a pole at 2.6-3.1 m. Origin at
    the pole axis, ground level; it blinks in Unity (ThemeMotion Blink)."""
    b = MB("SM_CD_PedSignal")
    b.box((-0.38, -0.38, 2.55), (-0.12, -0.12, 3.05), "M_CD_IronBlack", bevel=0.02)
    r = cell_rect("props", "ped")
    b.rect_x(-0.36, -0.14, 2.58, 3.02, -0.385, "M_CD_PropsLit", r, facing=-1)
    b.rect_y(-0.36, -0.14, 2.58, 3.02, -0.385, "M_CD_PropsLit", r, facing=-1)
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_stack(lib):
    """The orange-and-white striped steam stack standing on a manhole in the street."""
    b = MB("SM_CD_SteamStack")
    r = cell_rect("props", "stack")
    stripes = lambda co, n: (r[0] + (r[1] - r[0]) * ((math.atan2(co.y, co.x) / math.tau) % 1.0),
                             r[2] + (r[3] - r[2]) * min(1, max(0, co.z / 2.4)))
    b.cyl((0, 0, 1.2), 0.38, 2.4, "M_CD_Props", segs=14, proj=stripes, caps=False)
    b.cyl((0, 0, 2.43), 0.42, 0.08, "M_CD_IronBlack", segs=14)
    b.cyl((0, 0, 0.06), 0.5, 0.1, "M_CD_IronBlack", segs=14)
    r_ = 0.62                                            # polish 4: the leaking steam manhole it stands on
    b.cyl((0, 0, 0.008), r_, 0.016, "M_CD_Props", segs=16, proj=cell("props", "manhole", fit=(-r_, r_, -r_, r_, (0, 1))))
    ob = b.finish(lib, smooth_angle=50)
    set_vcol(ob)
    return ob


def build_cone(lib):
    """Polish 4: an orange traffic cone with white bands (the stack's striped paint) on a black square base. The crews
    cone off the steam stack in its lane, which says what it is."""
    b = MB("SM_CD_Cone")
    b.box((-0.2, -0.2, 0.0), (0.2, 0.2, 0.05), "M_CD_IronBlack", bevel=0.015)
    b.cyl((0, 0, 0.4), 0.15, 0.7, "M_CD_Props", segs=10, r_top=0.035, caps=False, proj=cell("props", "stack", at=(0.5, 0.5)))
    r = cell_rect("props", "stack")
    for f in b.bm.faces:                                 # bands: the stack cell's stripes run up the cone
        if f.material_index == b.mi("M_CD_Props"):
            for lp in f.loops:
                co = lp.vert.co
                lp[b.uv].uv = (r[0] + (r[1] - r[0]) * 0.5, r[2] + (r[3] - r[2]) * min(1, max(0, (co.z - 0.05) / 0.7)) * 0.5)
    ob = b.finish(lib, smooth_angle=60)
    set_vcol(ob)
    return ob


def build_steam(lib):
    """Two soft puff cards over the stack in the local XZ plane (facing -Y; placed turned to the camera), additive in
    Unity; ThemeMotion makes them breathe."""
    b = MB("SM_CD_Steam")
    r = cell_rect("props", "steam")
    for (x0, x1, z0, z1) in ((-1.0, 1.3, 2.2, 4.6), (-0.4, 1.9, 3.4, 5.6)):
        b.quad([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], "M_CD_Steam",
               [(r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3])])
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_haze(lib):
    """A big soft puff card (additive, tinted blue-lilac in Unity) for the dream city's hazy far end. 2026-12-11
    (research, reports/실시간 3D 그림풍 배경 기법.md): the upright cards rose out of the frame top (their centres
    projected above it), so the far corner was only L* 1.3 over the road against the concept's 11.6. Now it faces the
    iso camera like the halo (pitched back 45 deg, turned by the placement's yaw), origin at its centre."""
    b = MB("SM_CD_Haze")
    r = cell_rect("props", "steam", margin=0.04)              # a soft puff on black: no card edge shows
    p = math.radians(BO.ISO_PITCH)
    right = Vector((1, 0, 0))
    up = Vector((0, math.cos(p), math.sin(p)))               # the camera's up vector before the yaw
    w, h = 8.0, 7.0
    pts = [-right * w - up * h, right * w - up * h, right * w + up * h, -right * w + up * h]
    b.quad([tuple(v) for v in pts], "M_CD_Haze", [(r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3])])
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_halo(lib, size=1.5):
    """A warm glow card round a lamp (additive in Unity), facing the iso camera: pitched back 45 deg here, turned by
    the placement's yaw (-30). Polish 1: the concept's lamps glow; the cel lamps alone read as dots."""
    b = MB("SM_CD_Halo")
    r = cell_rect("props", "steam", margin=0.04)              # a soft puff on black: no card edge shows
    p = math.radians(BO.ISO_PITCH)
    right = Vector((1, 0, 0))
    up = Vector((0, math.cos(p), math.sin(p)))               # the camera's up vector before the yaw
    h = size / 2
    pts = [-right * h - up * h, right * h - up * h, right * h + up * h, -right * h + up * h]
    b.quad([tuple(v) for v in pts], "M_CD_Halo", [(r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3])])
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_basket(lib):
    """Wire-mesh litter basket: three hoops, 16 slanted wires, a solid bottom band. Origin at its foot."""
    b = MB("SM_CD_Basket")
    H, r0, r1 = 1.0, 0.27, 0.34
    segs = 16
    for z, r in ((0.08, r0), (H * 0.5, (r0 + r1) / 2), (H, r1)):
        ring = [(r * math.cos(k / segs * math.tau), r * math.sin(k / segs * math.tau)) for k in range(segs)]
        for k in range(segs):
            (xa, ya), (xb, yb) = ring[k], ring[(k + 1) % segs]
            b.bar((xa, ya, z), (xb, yb, z), 0.035, "M_CD_IronBlack")
    for k in range(segs):
        a0, a1 = k / segs * math.tau, (k + 1.5) / segs * math.tau
        b.bar((r0 * math.cos(a0), r0 * math.sin(a0), 0.08), (r1 * math.cos(a1), r1 * math.sin(a1), H), 0.022, "M_CD_IronBlack")
    b.cyl((0, 0, 0.06), r0, 0.12, "M_CD_IronBlack", segs=12)
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_hydrant(lib):
    """Fallback hydrant (Blender) when the Tripo one is not there: red barrel, bonnet, two side nozzles."""
    b = MB("SM_CD_Hydrant")
    red = cell("props", "awning_red", at=(0.5, 0.6))
    b.cyl((0, 0, 0.07), 0.24, 0.14, "M_CD_Props", segs=10, proj=red)
    b.cyl((0, 0, 0.55), 0.17, 0.85, "M_CD_Props", segs=10, proj=red)
    b.blob((0, 0, 1.0), 0.19, 0.7, "M_CD_Stone", subdiv=1)
    b.cyl((0, 0, 1.17), 0.05, 0.12, "M_CD_Stone", segs=6)
    for a in (0, math.pi):
        b.cyl((0.22 * math.cos(a), 0.22 * math.sin(a), 0.72), 0.08, 0.16, "M_CD_Stone", segs=8, axis="X")
    ob = b.finish(lib, smooth_angle=50)
    set_vcol(ob)
    return ob


def light_bus_windows(ob):
    """The Tripo bus's dark side glass (camera side, -Y, and both ends) gets the painted lit interior: faces whose
    texture is dark and blue-grey, facing sideways, take M_CD_BusLit with the bus bay's window mapped every 2 m."""
    me = ob.data
    mat = me.materials[0]
    node = next((n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image), None)
    if node is None:
        return
    img = node.image
    w, h = img.size
    import numpy as np
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    uvl = me.uv_layers.active.data
    me.materials.append(material("M_CD_BusLit"))
    k = len(me.materials) - 1
    rb = cell_rect("bus", "bay")
    win = (rb[0], rb[1], rb[2] + (rb[3] - rb[2]) * 0.45, rb[3] - (rb[3] - rb[2]) * 0.04)
    zs = [v.co.z for v in me.vertices]
    H = max(zs)
    glass = []
    for p in me.polygons:
        if p.normal.y > -0.55 or not (0.35 * H < p.center.z < 0.85 * H):
            continue
        u = sum(uvl[i].uv[0] for i in p.loop_indices) / p.loop_total
        v = sum(uvl[i].uv[1] for i in p.loop_indices) / p.loop_total
        r, g, b, _ = px[int(v * h) % h, int(u * w) % w]
        if max(r, g, b) < 0.42 and b >= r - 0.02:
            glass.append(p)
    if not glass:
        print("BUS GLASS: none found")
        return
    z0 = min(me.vertices[i].co.z for p in glass for i in p.vertices)
    z1 = max(me.vertices[i].co.z for p in glass for i in p.vertices)
    # one warm patch of the painted interior (the decimated glass is a mesh of triangles: a tiled picture broke up)
    pu, pv = win[0] + (win[1] - win[0]) * 0.22, win[2] + (win[3] - win[2]) * 0.62
    for p in glass:
        p.material_index = k
        for j, li in enumerate(p.loop_indices):
            uvl[li].uv = (pu + 0.004 * (j % 2), pv + 0.004 * (j // 2))
    print(f"BUS GLASS: {len(glass)} faces lit, z {z0:.2f}-{z1:.2f}")


def lamp_head_from_mesh(ob):
    """LAMP_HEAD (the globe centre, local) from the Tripo lamp: the far end of the crook arm, a little below it."""
    global LAMP_HEAD
    vs = [v.co for v in ob.data.vertices]
    H = max(v.z for v in vs)
    top = [v for v in vs if v.z > 0.55 * H]
    far = max(top, key=lambda v: v.x * v.x + v.y * v.y)
    near = [v for v in top if (Vector((v.x, v.y)) - Vector((far.x, far.y))).length < 0.35]
    LAMP_HEAD = (sum(v.x for v in near) / len(near), sum(v.y for v in near) / len(near),
                 min(v.z for v in near) + 0.25)
    print(f"LAMP HEAD {tuple(round(c, 2) for c in LAMP_HEAD)} of height {H:.2f}")


def place(coll_, asset, loc, yaw=0.0, name=None):
    ob = bpy.data.objects.new(name or asset.name, asset.data)
    ob.location = loc
    ob.rotation_euler.z = yaw
    ob["asset"] = asset.name
    coll_.objects.link(ob)
    return ob


# ----------------------------------------------------------------------------------------------- scene
BUS_AT = ((BO.BUS["x"][0] + BO.BUS["x"][1]) / 2, (BO.BUS["y"][0] + BO.BUS["y"][1]) / 2)   # held centre (-2.5, 8.7)
PROP_SCALE = 1.35                       # small street furniture drawn bigger than life (style guide: chunky); baked
                                        # into the meshes (the layout carries no scale): cd_tripo_post sizes, basket


def build(sc):
    c_world = coll(sc.collection, "WLD_CityDream")
    lib = coll(sc.collection, "AST_CityDream")
    c_hero = coll(sc.collection, "SCN_Hero")
    c_props = coll(sc.collection, "SCN_Props")
    c_help = coll(sc.collection, "HLP")

    build_ground(c_world)
    build_paint(c_world)
    apply_floor_paint([bpy.data.objects[n] for n in ("SM_CD_Ground", "SM_CD_RoadPaint", "SM_CD_Manholes")])
    _, shops = build_buildings(c_world)
    build_park(c_world)
    build_subway(c_world)
    tree = None

    # hero: the bus at its held state, door leaves open (slid apart, toward the door edges)
    TP = _load("cd_tripo_post", SRC / "cd_tripo_post.py")
    helpers = dict(MATS=MATS, material=material, set_vcol=set_vcol)
    # polish 1 (user "너무 저퀄"): the Tripo bus in place of the rounded box; its camera-side glass shows the lit,
    # empty interior (the bus bay painting) on the unlit material
    # polish 3 (user: the bus "개구린데"): the crisp Blender bus with Codex's painted bays; the Tripo bus (soft,
    # blobby, its glass a flat band) is kept in Tripo/raw but not used
    bus = build_bus(lib)
    leaf = build_bus_door(lib)
    bx, by = BUS_AT
    place(c_hero, bus, (bx, by, 0.0), name="BUS_Body")
    for k, dx in enumerate(DOORS_X):
        for s, side in ((-1, "L"), (1, "R")):
            open_x = dx + s * (DOOR_W / 2 + DOOR_W / 4 - 0.05)          # slid outward along the body
            place(c_hero, leaf, (bx + open_x, by + BUS_W / 2 + 0.06, BUS_Z), name=f"BUS_Door{k}_{side}")

    # street furniture
    def tp(key, fallback):
        ob = TP.tripo_prop(lib, key, helpers)
        return ob if ob is not None else fallback()

    shelter = build_shelter(lib)
    lamp = TP.tripo_prop(lib, "Lamp", helpers)
    if lamp is not None:
        lamp_head_from_mesh(lamp)
    else:
        lamp = build_lamp(lib)
    sig, ped = build_signal_pole(lib), build_ped_signal(lib)
    stack, steam, haze = build_stack(lib), build_steam(lib), build_haze(lib)
    basket = build_basket(lib)
    hydrant = tp("Hydrant", lambda: build_hydrant(lib))
    news_y = tp("NewsboxY", lambda: None)
    news_b = tp("NewsboxB", lambda: None)
    bench = tp("Bench", lambda: None)

    place(c_props, shelter, (-6.0, 11.75, Z_WALK), name="PRP_Shelter")
    for i, x in enumerate((-33.0, -15.8, 6.2, 30.0, 44.0)):
        place(c_props, lamp, (x, 10.95, Z_WALK), name=f"PRP_Lamp{i}")
    # signal poles: south-west corner (arm north over the avenue), north-west corner (arm south), north-east, south-east
    for i, (x, y, yaw) in enumerate(((11.3, -8.1, 0.0), (11.3, 11.1, math.pi), (22.7, 11.1, math.pi), (22.7, -8.1, 0.0))):
        place(c_props, sig, (x, y, Z_WALK), yaw, name=f"PRP_Signal{i}")
        # polish 4: each corner's walk signal faces the people waiting across its two crosswalks
        place(c_props, ped, (x, y, Z_WALK), (math.pi, math.pi / 2, 0.0, -math.pi / 2)[i], name=f"PRP_Ped{i}")
    tree = TP.tripo_prop(lib, "Tree", helpers)
    if tree is not None:
        # the Tripo tree where the game shot sees it (x > -12, y > -27); the far ones stay Blender silhouettes
        sway_by_height(tree, 3.2, 8.6)
        near = [t for t in TREES if seen([(t[0], t[1], Z_WALK + 5.5), (t[0] + 2.5, t[1] + 2.5, Z_WALK + 7.5)])]
        for i, (x, y, sc_) in enumerate(near):
            place(c_props, tree, (x, y, Z_WALK), math.radians((i * 67 + 20) % 360), name=f"PRP_Tree{i}")
        build_trees(c_world, [t for t in TREES if t not in near])
    else:
        build_trees(c_world)
    # polish 4: the stack stood alone mid-intersection ("횡단보도 중간에 있는 프랍이 뭔지"); it now stands on its
    # leaking steam manhole in the eastbound curb lane, coned off in a taper toward the oncoming (west) traffic
    sx, sy = STACK_AT
    place(c_props, stack, (sx, sy, 0.0), name="PRP_SteamStack")
    place(c_props, steam, (sx, sy, 0.0), math.radians(-BO.ISO_YAW), name="PRP_Steam")
    cone = build_cone(lib)
    for k, (dx, dy) in enumerate(((-3.4, -0.4), (-2.3, 0.3), (-1.2, 0.9), (0.2, 1.15), (1.5, 0.7), (1.3, -0.8))):
        place(c_props, cone, (sx + dx, sy + dy, 0.0), math.radians(k * 37), name=f"PRP_Cone{k}")
    # the dream city's hazy end: soft lilac puffs far up the avenue (east) and up the cross street, turned to the camera
    # draft 1: the cards stood beyond the frame; they now stand inside its upper-right corner (the avenue's far end)
    # 2026-12-11: camera-facing cards over the ground points the frame's upper-right corner sees (16:9 corner
    # (31.7, 3.6), 21:9 corner (38.6, -0.4), right edge 30 % down (22.2, -6.3), top edge 70 % across (18.4, 11.3)),
    # each lifted 8 m toward the camera along its sight line so the card's lower half clears the ground
    # 2026-12-11 (board 29 x 12): the points come from the frame itself (screen fractions from the top left), so the
    # cards follow the camera: the 16:9 and 21:9 corners, the right edge 30 % down, the top edge 70 % across
    cam_loc, _ = BO.iso_camera(BO.ISO_PITCH, BO.ISO_YAW, 16 / 9)
    haze_points = [frame_ground(16 / 9, .97, .06), frame_ground(21 / 9, .98, .10), frame_ground(16 / 9, .99, .30),
                   frame_ground(16 / 9, .70, .02)]
    for i, (x, y) in enumerate(haze_points):
        g = Vector((x, y, 0.0))
        place(c_props, haze, g + (cam_loc - g).normalized() * 8.0, math.radians(-BO.ISO_YAW), name=f"PRP_Haze{i}")
    # north sidewalk cluster west of the shelter (the concept's lamp, hydrant, news boxes, basket)
    place(c_props, hydrant, (-14.3, 11.05, Z_WALK), math.radians(15), name="PRP_Hydrant0")
    if news_b is not None:
        place(c_props, news_b, (-13.05, 11.35, Z_WALK), 0.0, name="PRP_NewsboxB")
    if news_y is not None:
        place(c_props, news_y, (-11.85, 11.35, Z_WALK), 0.0, name="PRP_NewsboxY")
    place(c_props, basket, (-10.55, 11.2, Z_WALK), name="PRP_Basket0")
    # south sidewalk: a hydrant and a basket by the corner; the park bench
    place(c_props, hydrant, (-2.6, -8.25, Z_WALK), math.radians(-20), name="PRP_Hydrant1")
    # polish 4: it stood on the crosswalk landing; now by the curb west of the subway stair (people coming up)
    place(c_props, basket, (-0.4, -8.2, Z_WALK), name="PRP_Basket1")
    if bench is not None:
        place(c_props, bench, (2.0, -14.8, Z_WALK), math.pi, name="PRP_Bench")
    halo = build_halo(lib)
    for ob in list(c_props.objects):
        if ob.name.startswith("PRP_Lamp"):
            place(c_props, halo, ob.location + Vector(LAMP_HEAD), math.radians(-BO.ISO_YAW), name=f"PRP_HaloLamp{ob.name[8:]}")
    for k, y in enumerate(BO.SUBWAY["y"]):
        place(c_props, halo, (BO.SUBWAY["x"][1] - 0.05, y, Z_WALK + 2.78), math.radians(-BO.ISO_YAW), name=f"PRP_HaloGlobe{k}")
    lib.hide_render = True
    bpy.context.view_layer.layer_collection.children["AST_CityDream"].exclude = True

    # light sockets for Unity (empties; the theme builder puts point lights on them)
    def socket(name, loc):
        e = bpy.data.objects.new(name, None)
        e.location = loc
        e.empty_display_size = 0.3
        c_help.objects.link(e)
    # 2026-12-11 (research): at 1 m up and 1.4 m off the shopfront the pool overflowed the front and blew the north
    # sidewalk white; 2.4 m up and 2.9 m out (mid-sidewalk) it spreads a wide, soft pool (all shops face -Y)
    for k, (x, y, z) in enumerate(shops):
        if -40 < x < 40:
            socket(f"LGT_Shop_{k}", (x, y - 1.5, Z_WALK + 2.25))
    for ob in list(c_props.objects):
        if ob.name.startswith("PRP_Lamp"):
            socket(f"LGT_Lamp_{ob.name[8:]}", ob.location + Vector(LAMP_HEAD))
    for k, y in enumerate(BO.SUBWAY["y"]):
        socket(f"LGT_Globe_{k}", (BO.SUBWAY["x"][1] - 0.05, y, Z_WALK + 2.78))
    # polish 1: the concept's stair glows warm from below
    socket("LGT_Stair_0", ((BO.SUBWAY["x"][0] + BO.SUBWAY["x"][1]) / 2 - 0.8, sum(BO.SUBWAY["y"]) / 2, -2.2))

    # helpers: battle area, the iso battle camera, the low south sun
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(BO.ARENA[0], BO.ARENA[1], 1), verts=bm.verts)
    me = bpy.data.meshes.new("HLP_BattleArea")
    bm.to_mesh(me)
    bm.free()
    area = bpy.data.objects.new("HLP_BattleArea", me)
    c_help.objects.link(area)
    area.location = (BO.ARENA_CENTER[0], BO.ARENA_CENTER[1], 0.03)
    area.display_type = "WIRE"
    area.hide_render = True
    cam = bpy.data.cameras.new("CAM_Battle")
    cam.sensor_fit = "VERTICAL"
    cam.angle_y = math.radians(BO.LENS_FOV)
    cam.clip_start, cam.clip_end = 0.1, 600
    co = bpy.data.objects.new("CAM_Battle", cam)
    c_help.objects.link(co)
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    loc, rot = BO.iso_camera(BO.ISO_PITCH, BO.ISO_YAW, 1920 / 1080)
    co.location, co.rotation_euler = loc, rot
    sun = bpy.data.lights.new("LGT_Sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(2)
    sun.color = (1.0, 0.82, 0.62)
    so = bpy.data.objects.new("LGT_Sun", sun)
    so.rotation_euler = BO.TO_SUN[BO.SUN_DEFAULT].to_track_quat("Z", "Y").to_euler()
    c_help.objects.link(so)


def render(sc, stamp, tag="scene"):
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    world = sc.world or bpy.data.worlds.new("CityDream_World")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.50, 0.44, 0.62, 1)
    bg.inputs["Strength"].default_value = 0.55
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.2
    sc.render.filepath = str(RENDERS / f"{tag}_{stamp}.png")
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath


def stats(sc):
    tris = 0
    for ob in sc.collection.all_objects:
        if ob.type == "MESH" and not ob.hide_render and ob.visible_get():
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    return tris


def main():
    sc = scene_reset()
    build(sc)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    RENDERS.mkdir(parents=True, exist_ok=True)
    path = render(sc, stamp)
    bpy.ops.wm.save_as_mainfile(filepath=str(THEME / "CityDream.blend"))
    print("TRIS(placed)", stats(sc), "RENDER", path)


if __name__ == "__main__":
    main()
