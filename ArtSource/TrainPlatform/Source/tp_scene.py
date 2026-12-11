"""TrainPlatform scene (theme-production steps 2-3): the approved structure (tp_blockout.py) built as real meshes with
UVs and the theme materials. World meshes are built in place; the train cars, door leaves and small props are library
assets (collection AST_TrainPlatform, at the origin) placed by empties-free linked copies in SCN_* collections, each
carrying the custom property 'asset' for the export.

Run in the live Blender via MCP:
    p = "/Users/sy/dev/BGMaster/ArtSource/TrainPlatform/Source/tp_scene.py"
    exec(open(p).read(), {"__name__": "__main__", "__file__": p})
Builds scene 'TrainPlatform' (replaces the blockout objects), saves TrainPlatform.blend, renders through CAM_Battle.
"""
import importlib.util
import math
import sys
from datetime import datetime
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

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
BO = _load("tp_blockout", SRC / "tp_blockout.py")      # structure constants and helpers (its main() does not run)
fest_kit = BO.fest_kit

# ----------------------------------------------------------------------------------------------- materials
# name: (placeholder colour, texture file or None, metres per UV unit for box-mapped tiles)
MATS = {
    "M_TP_Platform": ((0.80, 0.74, 0.66), "T_TP_Platform.png", None),
    "M_TP_Concrete": ((0.72, 0.68, 0.63), "T_TP_Concrete.png", 2.0),
    "M_TP_Ballast": ((0.45, 0.40, 0.37), "T_TP_Ballast.png", 1.6),
    "M_TP_Metal": ((0.36, 0.37, 0.42), "T_TP_Metal.png", 1.0),
    "M_TP_Ground": ((0.52, 0.50, 0.38), "T_TP_Ground.png", 4.0),
    "M_TP_Town": ((0.72, 0.62, 0.56), "T_TP_Town.png", 4.0),
    "M_TP_Foliage": ((0.42, 0.56, 0.30), "T_TP_Foliage.png", None),
    "M_TP_Wood": ((0.70, 0.42, 0.22), "T_TP_Wood.png", 0.8),
    "M_TP_Tactile": ((0.92, 0.74, 0.20), "T_TP_Tactile.png", 0.9),
    "M_TP_CarBody": ((0.88, 0.87, 0.85), "T_TP_CarBody.png", 3.0),
    "M_TP_CarRoof": ((0.70, 0.70, 0.72), "T_TP_CarRoof.png", 3.0),
    # painted sheets (Codex): 2 x 2 train cells, 3 x 3 prop cells; faces map into one cell each (see cell())
    "M_TP_TrainSheet": ((0.20, 0.55, 0.58), "T_TP_TrainSheet.png", None),
    "M_TP_PropSheet": ((0.85, 0.82, 0.76), "T_TP_PropSheet.png", None),
    # the same sheet, made unlit in Unity: the board's screen and the amber lamp glow (TrainPlatformBuilder.LitMaterials)
    "M_TP_PropSheetLit": ((1.0, 0.90, 0.70), "T_TP_PropSheet.png", None),
    # NYC restyle (user 2026-12-08, concept_nyc_20261208-001501): Codex sheets for the New York props and graffiti
    "M_TP_NYCSheet": ((0.20, 0.30, 0.25), "T_TP_NYCSheet.png", None),
    "M_TP_TrainGraffiti": ((0.78, 0.79, 0.81), "T_TP_TrainGraffiti.png", None),
    # 2026-12-11 the painted floor (theme-production/references/painted-look.md, user "ㄱㄱㄱ"): one unique texture over
    # the floor the shots see, made by Tools/FloorPaint from Codex's painting of the battle view (floorpaint.json)
    "M_TP_FloorPaint": ((0.80, 0.74, 0.66), "T_TP_FloorPaint.png", None),
    "M_TP_Brick": ((0.55, 0.30, 0.24), "T_TP_Brick.png", 3.0),
    "M_TP_Ties": ((0.36, 0.24, 0.17), "T_TP_Ties.png", 0.8),
    # HQ pass (concept_nyc_hq_20261208-005231): slab atlas (4 x 4 painted slabs), prop sheet 2, its unlit copy
    "M_TP_Slabs": ((0.72, 0.62, 0.58), "T_TP_Slabs.png", None),
    "M_TP_Sheet2": ((0.20, 0.30, 0.28), "T_TP_NYCSheet2.png", None),
    "M_TP_Sheet2Lit": ((1.0, 0.75, 0.40), "T_TP_NYCSheet2.png", None),
    "M_TP_Shaft": ((1.0, 0.8, 0.5), "T_TP_LightShaft.png", None),
    # the lower faces of the roof's rounded shoulders: the roof texture, held at half-light in Unity (form shadow)
    "M_TP_CarRoofShade": ((0.55, 0.56, 0.62), "T_TP_CarRoof.png", 3.0),
}

# cell names -> (column, row) from the top-left, and the grid size
# polish 2: 3 x 3 train sheet, packed by tp_textures.py from Codex's 2 x 2 painting plus a navy re-tint of its band
TRAIN_CELLS = {"band": (0, 0), "glass": (1, 0), "interior": (2, 0), "rubber": (0, 1), "navy": (1, 1),
               "magenta": (2, 1), "blue": (0, 2)}
NYC_CELLS = {"sign": (0, 0), "zebra": (1, 0), "payphone": (2, 0), "newsY": (0, 1), "newsB": (1, 1), "green": (2, 1),
             "mesh": (0, 2), "tags": (1, 2), "throwup": (2, 2)}
GRAFFITI_CELLS = {"pieceA": (0, 0), "pieceB": (1, 0), "tags": (0, 1), "bare": (1, 1)}
SLAB_CELLS = {f"s{r}{c}": (c, r) for r in range(4) for c in range(4)}
NYC2_CELLS = {"iron": (0, 0), "hose": (1, 0), "stripes": (2, 0), "papertop": (0, 1), "paperside": (1, 1),
              "brass": (2, 1), "lantern": (0, 2), "wood": (1, 2), "grout": (2, 2)}
PROP_CELLS = {"board": (0, 0), "clock": (1, 0), "nameboard": (2, 0), "extinguisher": (0, 1), "lamp": (1, 1),
              "vendfront": (2, 1), "vendblue": (0, 2), "rubber": (1, 2), "white": (2, 2)}


def cell(sheet, name, fit=None, at=None):
    """UV projector into one cell of a painted sheet. fit = (a0, a1, b0, b1, axes): maps the face's local axis range
    onto the cell (front images); without fit the face is squeezed to the cell's middle (flat colour areas)."""
    cells, n = {"train": (TRAIN_CELLS, 3), "prop": (PROP_CELLS, 3), "nyc": (NYC_CELLS, 3),
                "graffiti": (GRAFFITI_CELLS, 2), "slab": (SLAB_CELLS, 4), "nyc2": (NYC2_CELLS, 3)}[sheet]
    c, r = cells[name]
    # margin inside the cell, against bleeding; the repainted slabs (slab_atlas_b) keep their light worn edge band,
    # so their margin only skips the thin seam between the painted cells
    m = (0.03 if sheet == "slab" else 0.06) / n
    u0, u1 = c / n + m, (c + 1) / n - m
    v1, v0 = 1 - r / n - m, 1 - (r + 1) / n + m    # image rows run top-down, uv v runs bottom-up

    def proj(co, nrm):
        if fit is None and at is not None:
            # a small patch around a chosen point of the cell (where its base paint is, e.g. beside a window)
            su, sv = at
            return (u0 + (u1 - u0) * (su + 0.04 * ((co.x + co.y) * 0.37 % 1.0)),
                    v0 + (v1 - v0) * (sv + 0.1 * ((co.z + co.x) * 0.53 % 1.0)))
        if fit is None:
            # a small patch in the middle of the cell, varied a little by position for painted variation
            return (u0 + (u1 - u0) * (0.35 + 0.3 * ((co.x + co.y) * 0.37 % 1.0)),
                    v0 + (v1 - v0) * (0.35 + 0.3 * ((co.z + co.x) * 0.53 % 1.0)))
        a0, a1, b0, b1, axes = fit
        ia, ib = axes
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
    if path and path.exists():
        img = bpy.data.images.get(tex) or bpy.data.images.load(str(path))
        img.reload()
        if img_node is None:
            img_node = nt.nodes.new("ShaderNodeTexImage")
        img_node.image = img
        nt.links.new(img_node.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        if img_node is not None:
            nt.nodes.remove(img_node)
        bsdf.inputs["Base Color"].default_value = (*col, 1)
    if name == "M_TP_Shaft" and img_node is not None:
        # Blender preview only: additive (transparent + emission); Unity makes it an additive unlit material
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        tr = next((n for n in nt.nodes if n.type == "BSDF_TRANSPARENT"), None) or nt.nodes.new("ShaderNodeBsdfTransparent")
        em = next((n for n in nt.nodes if n.type == "EMISSION"), None) or nt.nodes.new("ShaderNodeEmission")
        add = next((n for n in nt.nodes if n.type == "ADD_SHADER"), None) or nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(img_node.outputs["Color"], em.inputs["Color"])
        em.inputs["Strength"].default_value = 0.8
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

    def box(self, lo, hi, mat, bevel=0.0, proj=None, bevel_segs=1):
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
            if bevel_segs > 1:                     # rounded edges: shade the bevel smooth, keep the flat faces flat
                for f in res_b["faces"]:
                    f.smooth = True
        # every face this box made (a bevel replaces the original faces with new ones)
        faces = [f for f in self.bm.faces if f not in before]
        self.bm.normal_update()
        self._uv_faces(faces, mat, proj)
        return faces

    def poly(self, pts_lo, pts_hi, mat, proj=None):
        """Prism between two equal-length rings of points (bottom, top)."""
        a = [self.bm.verts.new(p) for p in pts_lo]
        b = [self.bm.verts.new(p) for p in pts_hi]
        faces = [self.bm.faces.new(a[::-1]), self.bm.faces.new(b)]
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((a[i], a[j], b[j], b[i])))
        self.bm.normal_update()
        self._uv_faces(faces, mat, proj)
        return faces

    def cyl(self, center, r, h, mat, segs=8, axis="Z", proj=None):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=h)
        vs = res["verts"]
        if axis == "Y":
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Vector((1, 0, 0)).to_track_quat("Z", "Y").to_matrix()
                             if False else __import__("mathutils").Matrix.Rotation(math.radians(90), 3, "X"), verts=vs)
        elif axis == "X":
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "Y"),
                             verts=vs)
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

    def finish(self, coll, smooth_angle=None, scale=1.0):
        if scale != 1.0:
            bmesh.ops.scale(self.bm, vec=(scale, scale, scale), verts=self.bm.verts)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        if smooth_angle is not None:
            for p in me.polygons:
                p.use_smooth = False
        return ob


def set_vcol(ob, rgba=(0, 0, 0, 1), name="Sway"):
    me = ob.data
    ca = me.color_attributes.get(name) or me.color_attributes.new(name, "FLOAT_COLOR", "CORNER")
    for d in ca.data:
        d.color = rgba
    me.color_attributes.active_color_name = name


# ----------------------------------------------------------------------------------------------- scene
def scene_reset():
    sc = bpy.data.scenes.get("TrainPlatform") or bpy.data.scenes.new("TrainPlatform")
    for ob in list(sc.collection.all_objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children_recursive):
        bpy.data.collections.remove(c)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for win in bpy.context.window_manager.windows:
        win.scene = sc
    return sc


def coll(parent, name):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


# platform top texture: x -20..20 across u (repeats beyond), y -7.5..7.5 across v
def proj_platform(co, n):
    if abs(n.z) > 0.5:
        return (co.x / 9.5, co.y / 9.0)           # the concept-floor texture: a square of about 9.5 x 9 m, repeating
    s = MATS["M_TP_Concrete"][2]
    return ((co.x if abs(n.y) > abs(n.x) else co.y) / s, co.z / s)



# ---- HQ floor: concrete slabs with real joints (concept_nyc_hq_20261208-005231) ------------------------------------
SLAB = 2.64                              # 5 rows across the 13.2 m between the coping stones (the concept's big slabs)
CALM = ["s00", "s01", "s02", "s03", "s30", "s31"]
VARIED = ["s10", "s11", "s12", "s13", "s20", "s21", "s23", "s33"]
DAMP = ["s22", "s21", "s20"]
DRAINS = [(-9.24, 5.28), (9.24, -5.28)]        # slab centres that carry the drain grate (where the concept has them)


def build_slabs(c):
    """The platform top as separate slabs with 5 cm joints over the dark grout. Each slab takes one painted slab of
    the atlas, turned a quarter turn at random: calm slabs in the battle area (mostly), cracked, patched, stained and
    worn ones toward the edges, damp ones along the platform edges, two drain grates near the edges."""
    import random
    rnd = random.Random(11)
    m = MB("SM_TP_Slabs")
    gap = 0.06
    ny = 5
    grout = cell("nyc2", "grout")
    y_lo = -SLAB * ny / 2
    nx = 22                                # 58 m of slabs: the shots see about +-22 m of platform
    x_lo = -SLAB * nx / 2
    for i in range(nx):
        for j in range(ny):
            cx, cy = x_lo + (i + 0.5) * SLAB, y_lo + (j + 0.5) * SLAB
            in_battle = abs(cx) < 10.5 and abs(cy) < 6.0
            edge_row = j in (0, ny - 1)
            if any(abs(cx - dx) < 0.01 and abs(cy - dy) < 0.01 for dx, dy in DRAINS):
                name = "s32"
            elif edge_row and rnd.random() < 0.45:
                name = rnd.choice(DAMP)
            elif in_battle:
                name = rnd.choice(CALM) if rnd.random() < 0.8 else rnd.choice(VARIED)
            else:
                name = rnd.choice(VARIED) if rnd.random() < 0.55 else rnd.choice(CALM)
            rot = rnd.randrange(4) if name != "s32" else 0
            # slab_atlas_b (2026-12-08): the whole slab, its painted worn edge band included (the old atlas cropped
            # inside a harsh light rim: (-0.08, 1.08))
            fit = cell("slab", name, (0.0, 1.0, 0.0, 1.0, (0, 1)))
            h = SLAB / 2 - gap / 2

            def proj(co, n, cx=cx, cy=cy, h=h, rot=rot, fit=fit):
                u, v = (co.x - cx) / (2 * h) + 0.5, (co.y - cy) / (2 * h) + 0.5
                if abs(n.z) < 0.5:
                    return grout(co, n)          # the joint walls: dark, so the joints read as lines
                for _ in range(rot):
                    u, v = v, 1.0 - u
                return fit(Vector((u, v, 0.0)), n)
            # a small chamfer: the slab edges catch the light (the concept's light rims) and give the ink its lines
            for f in m.box((cx - h, cy - h, -0.035), (cx + h, cy + h, 0.0), "M_TP_Slabs", bevel=0.022, proj=proj):
                if f.normal.z < -0.5:
                    m.bm.faces.remove(f)     # the underside is never seen
    # beyond the shots: one plate per end in a calm slab's paint (silhouette and colour only)
    for s_ in (-1, 1):
        xa, xb = s_ * (-x_lo + 0.025), s_ * 44.9
        for f in m.box((xa, y_lo + 0.025, -0.035), (xb, -y_lo - 0.025, 0.0), "M_TP_Slabs", proj=cell("slab", "s01")):
            if f.normal.z < -0.5:
                m.bm.faces.remove(f)
    ob = m.finish(c)
    set_vcol(ob)
    return ob

def build_world(sc, c):
    """Ground, platform, tracks, fences, overhead line, stair, and the off-frame massing."""
    Z_TOWN, Z_BALLAST, Z_RAIL, TY = BO.Z_TOWN, BO.Z_BALLAST, BO.Z_RAIL, BO.TRACK_Y
    # town ground, a hole-free sheet under everything
    g = MB("TER_TP_Ground")
    g.box((-50, -50, Z_TOWN - 0.3), (50, 50, Z_TOWN), "M_TP_Ground")
    g.finish(c)

    # island platform: concrete body, painted top, chamfered coping
    p = MB("SM_TP_Platform")
    (x0, x1), (y0, y1) = BO.PLATFORM["x"], BO.PLATFORM["y"]
    faces = p.box((x0, y0, Z_TOWN), (x1, y1, -0.035), "M_TP_Concrete", bevel=0.06)
    grout = cell("nyc2", "grout")
    for f in faces:
        if f.is_valid and f.normal.z > 0.5 and f.calc_center_median().z > -0.05:   # the top under the slabs (-0.035)
            f.material_index = p.mi("M_TP_Sheet2")
            for lp in f.loops:
                lp[p.uv].uv = grout(lp.vert.co, f.normal)
    for s in (-1, 1):   # staff ramps at the platform ends
        xa, xb = s * x1, s * (x1 + 4.0)
        p.poly([(xa, -2, Z_TOWN), (xb, -2, Z_TOWN), (xb, 2, Z_TOWN), (xa, 2, Z_TOWN)][::s],
               [(xa, -2, 0.0), (xb, -2, Z_TOWN + 0.05), (xb, 2, Z_TOWN + 0.05), (xa, 2, 0.0)][::s], "M_TP_Concrete")
    for s in (-1, 1):   # coping stones along the edges, a hair proud; the yellow tactile band a metre inside
        p.box((x0 + 0.1, s * 6.62, -0.06), (x1 - 0.1, s * 7.03, 0.014), "M_TP_Concrete", bevel=0.025)
        p.box((x0 + 1.0, s * 6.0 - 0.18, 0.0), (x1 - 1.0, s * 6.0 + 0.18, 0.012), "M_TP_Tactile")
    p.finish(c)
    build_slabs(c)

    # tracks: ballast bed, concrete sleepers, rails, a cable trough on the outer side
    for s, tag in ((1, "N"), (-1, "S")):
        t = MB(f"SM_TP_Track_{tag}")
        cy = s * TY
        t.poly([(-50, cy - 1.8, Z_TOWN), (50, cy - 1.8, Z_TOWN), (50, cy + 1.8, Z_TOWN), (-50, cy + 1.8, Z_TOWN)],
               [(-50, cy - 1.5, Z_BALLAST), (50, cy - 1.5, Z_BALLAST), (50, cy + 1.5, Z_BALLAST),
                (-50, cy + 1.5, Z_BALLAST)], "M_TP_Ballast")
        # 2026-12-08 budget: the sleepers were 36 % of the GPU vertices (100 m x 2 tracks); they are modelled only where
        # the game shots look (|x| < 26 m covers 21:9 at the far track), the ballast colour carries the rest
        x = -25.7
        while x < 26:
            t.box((x - 0.12, cy - 1.25, Z_BALLAST - 0.02), (x + 0.12, cy + 1.25, Z_RAIL - 0.16), "M_TP_Ties",
                  bevel=0.02)
            x += 0.6
        for r in (-1, 1):
            ry = cy + r * BO.GAUGE / 2
            t.box((-50, ry - 0.04, Z_RAIL - 0.16), (50, ry + 0.04, Z_RAIL), "M_TP_Metal", bevel=0.015)
        ty = cy + s * 2.0
        t.box((-50, ty - 0.22, Z_TOWN), (50, ty + 0.22, Z_TOWN + 0.28), "M_TP_Concrete", bevel=0.03)
        # third rail on the outer side (New York cars take power from it), on chairs, under a wooden cover board
        ry = cy + s * 1.55
        t.box((-50, ry - 0.05, Z_RAIL - 0.08), (50, ry + 0.05, Z_RAIL + 0.04), "M_TP_Metal", bevel=0.01)
        x = -25.0
        while x < 26:
            t.box((x - 0.08, ry - 0.12, Z_BALLAST), (x + 0.08, ry + 0.12, Z_RAIL - 0.08), "M_TP_Metal")
            t.box((x - 0.05, ry + s * 0.15, Z_BALLAST), (x + 0.05, ry + s * 0.25, Z_RAIL + 0.20), "M_TP_Metal")
            x += 3.0
        t.box((-50, ry - 0.22, Z_RAIL + 0.16), (50, ry + 0.22, Z_RAIL + 0.21), "M_TP_Wood", bevel=0.01)
        t.finish(c)

    # weeds: tufts at the foot of the platform wall and along the near ballast's outer edge (concept)
    w = MB("SM_TP_Weeds")
    import random
    rnd = random.Random(7)
    for yb in (-7.25, -10.45, 7.25):
        x = -24.0
        while x < 24.0:
            x += rnd.uniform(1.2, 3.4)
            cy_ = yb + rnd.uniform(-0.15, 0.15)
            h = rnd.uniform(0.25, 0.45)
            for k in range(4):                   # a fan of blades, leaning out (4: GPU vertex budget)
                ang = k / 4 * math.tau + rnd.uniform(-0.3, 0.3)
                dx, dy = math.cos(ang) * h * 0.45, math.sin(ang) * h * 0.45
                tri = [(x - 0.035, cy_, Z_BALLAST), (x + 0.035, cy_, Z_BALLAST), (x + dx, cy_ + dy, Z_BALLAST + h)]
                w.poly(tri, [(px_, py_ + 0.015, pz_) for px_, py_, pz_ in tri], "M_TP_Foliage",
                       proj=lambda co, n: ((co.x * 0.7) % 1.0, 0.2 + (co.z - Z_BALLAST) * 1.2))
    ob = w.finish(c)
    me = ob.data
    ca = me.color_attributes.new("Sway", "FLOAT_COLOR", "CORNER")
    for poly in me.polygons:
        for li in poly.loop_indices:
            z = me.vertices[me.loops[li].vertex_index].co.z
            ca.data[li].color = (max(0.0, min(0.5, (z - Z_BALLAST) * 1.5)), (poly.index % 5) / 5.0, 1.0, 1.0)
    me.color_attributes.active_color_name = "Sway"

    # trackside fences: posts every 3 m and a mesh panel
    for s, tag in ((1, "N"), (-1, "S")):
        f = MB(f"SM_TP_Fence_{tag}")
        fy = s * BO.FENCE_Y
        x = -49.5
        while x < 50:
            f.box((x - 0.05, fy - 0.05, Z_TOWN), (x + 0.05, fy + 0.05, Z_TOWN + 1.85), "M_TP_Metal")
            x += 3.0
        for z in (0.35, 1.05, 1.75):
            f.box((-50, fy - 0.03, Z_TOWN + z - 0.04), (50, fy + 0.03, Z_TOWN + z + 0.04), "M_TP_Metal")
        f.finish(c)

    # NYC restyle (2026-12-08): no overhead line; New York cars take power from the third rail (tracks above)


    # platform stair: solid steps, side walls with a handrail on top, climbing west to the footbridge
    st = BO.STAIR
    sm = MB("SM_TP_Stair")
    for (xa, xb, za, zb) in ((st["x0"], st["x_land0"], 0.0, st["z_land"]), (st["x_land1"], st["x1"], st["z_land"], st["z_top"])):
        n = st["steps"]
        for k in range(n):
            sm.box((xa + k * (xb - xa) / n, st["y"][0], 0.0), (xa + (k + 1) * (xb - xa) / n, st["y"][1],
                   za + (k + 1) * (zb - za) / n), "M_TP_Concrete", bevel=0.025)
    sm.box((st["x_land0"], st["y"][0], 0.0), (st["x_land1"], st["y"][1], st["z_land"]), "M_TP_Concrete", bevel=0.025)
    for (xa, xb, za, zb) in ((st["x0"], st["x_land0"], 0.0, st["z_land"]), (st["x_land1"], st["x1"], st["z_land"], st["z_top"])):
        n = st["steps"]
        for k in range(n):
            xe = xa + k * (xb - xa) / n                 # front edge of tread k (the stair climbs toward -x)
            ze = za + (k + 1) * (zb - za) / n
            sm.box((xe - 0.07, st["y"][0] + 0.05, ze - 0.01), (xe + 0.0, st["y"][1] - 0.05, ze + 0.02), "M_TP_Tactile")
    for s in (-1, 1):
        y0 = st["y"][1] if s > 0 else st["y"][0] - 0.16
        pts = [(st["x0"], 0.0), (st["x1"], 0.0), (st["x1"], st["z_top"] + 1.0), (st["x0"], 1.0)]
        sm.poly([(x, y0, z) for x, z in pts], [(x, y0 + 0.16, z) for x, z in pts], "M_TP_Concrete")
        # handrail on the wall top
        sm.poly([(x, y0 + 0.02, z + 0.02) for x, z in ((st["x0"], 1.0), (st["x1"], st["z_top"] + 1.0),
                                                        (st["x1"], st["z_top"] + 1.08), (st["x0"], 1.08))],
                [(x, y0 + 0.14, z + 0.02) for x, z in ((st["x0"], 1.0), (st["x1"], st["z_top"] + 1.0),
                                                        (st["x1"], st["z_top"] + 1.08), (st["x0"], 1.08))], "M_TP_Metal")
    sm.finish(c)

    # off-frame massing: footbridge, lift, canopy, station building, houses (silhouettes and colour only)
    m = MB("SM_TP_Massing")
    bx, by, bz = BO.BRIDGE["x"], BO.BRIDGE["y"], BO.BRIDGE["z_deck"]
    m.box((bx[0], by[0], bz), (bx[1], by[1], bz + 0.4), "M_TP_Concrete")
    m.box((bx[0] - 0.2, by[0], bz + 3.0), (bx[1] + 0.2, by[1], bz + 3.25), "M_TP_Town")
    m.box((bx[0], by[0], bz + 0.4), (bx[0] + 0.1, by[1], bz + 3.0), "M_TP_Town")
    for ya, yb in ((by[0], st["y"][0]), (st["y"][1], by[1])):
        m.box((bx[1] - 0.1, ya, bz + 0.4), (bx[1], yb, bz + 3.0), "M_TP_Town")
    for y, zb in ((-13.0, Z_TOWN), (-5.0, 0.0), (5.0, 0.0), (13.0, Z_TOWN)):
        m.box((bx[0] + 0.9, y - 0.4, zb), (bx[1] - 0.9, y + 0.4, bz), "M_TP_Concrete")
    n = 14
    for k in range(n):
        y_hi = by[0] - k * 12.0 / n
        m.box((bx[0], y_hi - 12.0 / n, Z_TOWN), (bx[1], y_hi, bz - k * (bz - Z_TOWN) / n), "M_TP_Concrete")
    m.box((BO.LIFT["x"][0], BO.LIFT["y"][0], 0.0), (BO.LIFT["x"][1], BO.LIFT["y"][1], bz + 3.2), "M_TP_Town")
    cx, cy_, cz = BO.CANOPY["x"], BO.CANOPY["y"], BO.CANOPY["z"]
    m.box((cx[0], cy_[0], cz[0]), (cx[1], cy_[1], cz[1]), "M_TP_Town", bevel=0.05)
    for x in BO.CANOPY["cols_x"]:
        m.box((x - 0.18, -0.18, 0.0), (x + 0.18, 0.18, cz[0]), "M_TP_Metal")
    sx, sy = BO.STATION["x"], BO.STATION["y"]
    m.box((sx[0], sy[0], Z_TOWN), (sx[1], sy[1], BO.STATION["top"]), "M_TP_Town", bevel=0.1)
    for s in (-1, 1):
        for r, (ya, yb) in enumerate(((16, 24), (30, 38))):
            x, i = -48.0, 0
            while x < 48:
                w = 7.0 + (i * 3 % 4)
                if s > 0 and r == 0 and sx[0] - 1 < x + w and x < sx[1] + 1:
                    x = sx[1] + 2
                    continue
                if s < 0 and r == 0 and BO.EXIT_PLAZA_X[0] < x + w and x < BO.EXIT_PLAZA_X[1]:
                    x = BO.EXIT_PLAZA_X[1] + 1
                    continue
                h = 5.5 + (i * 7 % 3)
                y0, y1 = (ya, yb) if s > 0 else (-yb, -ya)
                m.box((x, y0, Z_TOWN), (x + w, y1, Z_TOWN + h), "M_TP_Town", bevel=0.08)
                ridge = (y0 + y1) / 2   # gable roof along x
                m.poly([(x - 0.3, y0 - 0.3, Z_TOWN + h), (x + w + 0.3, y0 - 0.3, Z_TOWN + h),
                        (x + w + 0.3, y1 + 0.3, Z_TOWN + h), (x - 0.3, y1 + 0.3, Z_TOWN + h)],
                       [(x - 0.3, ridge - 0.01, Z_TOWN + h + 2.2), (x + w + 0.3, ridge - 0.01, Z_TOWN + h + 2.2),
                        (x + w + 0.3, ridge + 0.01, Z_TOWN + h + 2.2), (x - 0.3, ridge + 0.01, Z_TOWN + h + 2.2)],
                       "M_TP_Town")
                x += w + 2.5
                i += 1
    m.finish(c)


def build_trees(c):
    """A row of trees behind the north fence: only their lower crowns show at the top edge."""
    t = MB("SM_TP_Trees_N")
    xs = [-18.5, -13.0, -6.5, -1.0, 4.5, 10.5, 16.0, 21.5]
    for i, x in enumerate(xs):
        y = 13.2 + (i % 3) * 0.6
        t.box((x - 0.18, y - 0.18, BO.Z_TOWN), (x + 0.18, y + 0.18, BO.Z_TOWN + 2.6), "M_TP_Wood")
        for k, (dx, dz, r) in enumerate(((0, 3.4, 1.8), (-1.1, 2.7, 1.3), (1.2, 2.9, 1.4))):
            t.blob((x + dx, y + 0.3 * k, BO.Z_TOWN + dz), r, 0.8, "M_TP_Foliage", subdiv=1,
                   proj=lambda co, n: ((co.x * 0.25) % 1.0, (co.z * 0.25) % 1.0))
    ob = t.finish(c)
    # sway: trunks still, crowns sway by height
    me = ob.data
    ca = me.color_attributes.new("Sway", "FLOAT_COLOR", "CORNER")
    fol = me.materials.find("M_TP_Foliage")
    for poly in me.polygons:
        for li in poly.loop_indices:
            z = me.vertices[me.loops[li].vertex_index].co.z
            w = max(0.0, min(1.0, (z - (BO.Z_TOWN + 1.5)) / 4.0)) if poly.material_index == fol else 0.0
            ca.data[li].color = (w, (poly.index % 7) / 7.0, 0.3, 1.0)
    me.color_attributes.active_color_name = "Sway"
    return ob


# ----------------------------------------------------------------------------------------------- train
# Polish 3 (user 2026-12-08: "다시 뉴욕이 subway느낌으로", after the KTX pass): a New York subway car look without any
# brand mark or route sign - stainless steel body with horizontal fluting along the lower sides, four double sliding
# doors per side, black-framed windows with a thin coloured stripe under them, flat cab ends with a storm door, a
# blank lit destination sign and headlights, two rooftop air-conditioning units, no pantograph (third-rail cars).
CAR_HALF = BO.CAR["len"] / 2
YT0, YT1 = BO.TRACK_Y - BO.CAR["w"] / 2, BO.TRACK_Y + BO.CAR["w"] / 2
DOOR_W, DOOR_H = 1.3, 1.95
DOORS = BO.DOORS_LOCAL_X                 # four double doors per side
LEAF = DOOR_W / 2
WALL_TOP = BO.CAR["roof"] - 0.30
UNDER = -0.10                            # the body side ends a little below the floor; equipment shows below


def by_normal(front, other, axis=1, sign=-1):
    """Projector: 'front' on faces whose normal points along sign*axis, 'other' elsewhere."""
    return lambda co, n: front(co, n) if n[axis] * sign > 0.5 else other(co, n)


def roof_profile(y0, y1, top, wall_top):
    """Arched roof (user 2026-12-08: "실제 전철은 적절히 곡면이 섞여있는 형태"): quarter-ellipse shoulders rising from
    the wall tops into a gently curved crown, instead of two flat chamfers and a flat top."""
    # Unity 110000: a 0.3 m rise stayed in one cel band and read flat; the shoulder now starts just above the door
    # frames and rounds over 0.6 m, so its near side turns far enough from the sun to take the next band
    zw, ry = wall_top - 0.28, 0.6
    rz = (top - 0.07) - zw
    left = [(y0 - 0.02 + ry - ry * math.cos(t), zw + rz * math.sin(t))
            for t in (i / 5 * math.pi / 2 for i in range(6))]
    ya, yb = y0 - 0.02 + ry, y1 + 0.02 - ry
    crown = [(ya + (yb - ya) * k / 6, top - 0.07 + 0.07 * math.sin(math.pi * k / 6)) for k in range(1, 6)]
    right = [(y0 + y1 - y, z) for y, z in reversed(left)]
    return left + crown + right


def rrect(cx, cz, hw, hh, r, segs=3):
    """Rounded rectangle in the x-z plane (counter-clockwise from the lower right corner)."""
    pts = []
    for qx, qz, a0 in ((1, -1, -math.pi / 2), (1, 1, 0.0), (-1, 1, math.pi / 2), (-1, -1, math.pi)):
        ox, oz = cx + qx * (hw - r), cz + qz * (hh - r)
        for i in range(segs + 1):
            a = a0 + i / segs * math.pi / 2
            pts.append((ox + r * math.cos(a), oz + r * math.sin(a)))
    return pts


def prism_xz(c, pts, y_front, y_back, mat, proj, smooth_sides=False):
    """A flat shape in x-z (rrect) given depth along y: front and back caps and its side walls."""
    faces = c.poly([(x, y_back, z) for x, z in pts], [(x, y_front, z) for x, z in pts], mat, proj=proj)
    bmesh.ops.recalc_face_normals(c.bm, faces=faces)
    if smooth_sides:
        for f in faces[2:]:
            f.smooth = True
    return faces


def frame_ring(c, outer, inner, y_front, y_back, mat, proj):
    """A window frame: the band between two rounded rectangles, front face and outer edge, given depth along y."""
    bm = c.bm
    of = [bm.verts.new((x, y_front, z)) for x, z in outer]
    inf = [bm.verts.new((x, y_front, z)) for x, z in inner]
    ob = [bm.verts.new((x, y_back, z)) for x, z in outer]
    ib = [bm.verts.new((x, y_back, z)) for x, z in inner]
    faces, n = [], len(outer)
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new((of[i], of[j], inf[j], inf[i])))       # front band
        faces.append(bm.faces.new((ob[i], ob[j], of[j], of[i])))         # outer edge
        faces.append(bm.faces.new((inf[i], inf[j], ib[j], ib[i])))       # inner reveal
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    for f in faces[1::3] + faces[2::3]:
        f.smooth = True
    bm.normal_update()
    c._uv_faces(faces, mat, proj)
    return faces


SKIRT_Z = 0.22                           # the side rounds inward below this height (tumblehome) down to UNDER


def skirt(c, a, b, y0, mat, proj):
    """The lower edge of a side panel: a quarter ellipse turning 0.12 m inward from SKIRT_Z down to UNDER."""
    outer = [(y0 + 0.12 * (1 - math.cos(t)), SKIRT_Z - (SKIRT_Z - UNDER) * math.sin(t))
             for t in (i / 4 * math.pi / 2 for i in range(5))]
    ring = outer + [(y + 0.08, z) for y, z in reversed(outer)]
    faces = c.poly([(a, y, z) for y, z in ring], [(b, y, z) for y, z in ring], mat, proj=proj)
    bmesh.ops.recalc_face_normals(c.bm, faces=faces)
    for f in faces[2:6]:
        f.smooth = True
    return faces


def fluting(c, a, b, y0, z0=0.0, z1=0.86, mat="M_TP_CarBody", proj=None):
    """Horizontal stainless corrugations along the lower side (proud ribs: the ink draws their creases). On a panel
    with graffiti the ribs carry the same projection, so the paint runs over them."""
    z = z0 + 0.04
    while z + 0.05 < z1:
        c.box((a + 0.03, y0 - 0.014, z), (b - 0.03, y0 + 0.01, z + 0.05), mat, proj=proj)
        z += 0.12


# graffiti per car variant (concept_nyc_20261208-001501: one medium piece per car below the windows, a few tags):
# panel index (0..4 from the -x end) -> cell of the train graffiti sheet
GRAFFITI = {"A": {1: "pieceA", 3: "tags"}, "B": {2: "pieceB", 0: "tags", 4: "tags"}}


def build_car(lib, variant):
    """One car (its centre at x 0) on the far track: the platform-side wall with four door openings, windows,
    fluting, the pink and blue stripes and its graffiti; the roof with two AC units; underfloor equipment."""
    c = MB(f"SM_TP_Car{variant}")
    y0, y1, roof, L = YT0, YT1, BO.CAR["roof"], CAR_HALF
    edges = [-L] + [v for dx in DOORS for v in (dx - DOOR_W / 2, dx + DOOR_W / 2)] + [L]
    panels = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    rub = cell("train", "rubber")
    for pi, (a, b) in enumerate(panels):
        g = GRAFFITI[variant].get(pi)
        if g:
            m_ = (a + b) / 2                   # the square painting over the middle 1.7 m (no stretch); the
            gp = cell("graffiti", g, (m_ - 0.85, m_ + 0.85, UNDER - 0.2, 0.98, (0, 2)))   # clamped edges are bare steel
            c.box((a, y0, SKIRT_Z), (b, y0 + 0.08, 0.86), "M_TP_TrainGraffiti", proj=gp)
            skirt(c, a, b, y0, "M_TP_TrainGraffiti", gp)
            c.box((a, y0, 0.86), (b, y0 + 0.08, WALL_TOP), "M_TP_CarBody")
        else:
            # user 2026-12-08 ("그라피티 봐바 자글자글한게"): the 2.4 cm fluting ribs drew an ink crease and a shadow-map
            # sliver each, chopping the graffiti into stripes and peppering the car with shadow acne. The corrugation
            # is painted (the sheet's bare stainless cell) instead of built.
            bare = cell("graffiti", "bare", (a, b, UNDER - 0.2, 0.98, (0, 2)))
            c.box((a, y0, SKIRT_Z), (b, y0 + 0.08, 0.86), "M_TP_TrainGraffiti", proj=bare)
            skirt(c, a, b, y0, "M_TP_TrainGraffiti", bare)
            c.box((a, y0, 0.86), (b, y0 + 0.08, WALL_TOP), "M_TP_CarBody")
        c.box((a + 0.02, y0 - 0.012, 0.88), (b - 0.02, y0 + 0.01, 0.925), "M_TP_TrainSheet", proj=cell("train", "blue"))
        c.box((a + 0.02, y0 - 0.012, 0.935), (b - 0.02, y0 + 0.01, 0.98), "M_TP_TrainSheet",
              proj=cell("train", "magenta"))
        w = min(b - a - 0.7, 2.2)
        m_ = (a + b) / 2
        # rounded-corner window in a rounded rubber frame (was square boxes)
        inner = rrect(m_, 1.43, w / 2, 0.35, 0.13)
        prism_xz(c, inner, y0 - 0.012, y0 + 0.01, "M_TP_TrainSheet",
                 cell("train", "glass", (m_ - w / 2, m_ + w / 2, 1.08, 1.78, (0, 2))))
        frame_ring(c, rrect(m_, 1.43, w / 2 + 0.07, 0.42, 0.2), inner, y0 - 0.03, y0 + 0.01, "M_TP_TrainSheet", rub)
        c.box((m_ - 0.035, y0 - 0.025, 1.08), (m_ + 0.035, y0 + 0.01, 1.78), "M_TP_TrainSheet", proj=rub)
    for dx in DOORS:
        c.box((dx - DOOR_W / 2, y0, DOOR_H), (dx + DOOR_W / 2, y0 + 0.08, WALL_TOP), "M_TP_CarBody")
        for lo, hi in (((dx - DOOR_W / 2 - 0.06, y0 - 0.02, 0.0), (dx - DOOR_W / 2, y0 + 0.08, DOOR_H + 0.06)),
                       ((dx + DOOR_W / 2, y0 - 0.02, 0.0), (dx + DOOR_W / 2 + 0.06, y0 + 0.08, DOOR_H + 0.06)),
                       ((dx - DOOR_W / 2, y0 - 0.02, DOOR_H), (dx + DOOR_W / 2, y0 + 0.08, DOOR_H + 0.06))):
            c.box(lo, hi, "M_TP_TrainSheet", proj=rub)
    c.box((-L, y1 - 0.08, UNDER), (L, y1, WALL_TOP), "M_TP_CarBody")          # far wall (unseen)
    for s in (-1, 1):
        c.box((s * L - 0.05, y0 + 0.10, UNDER), (s * L + 0.05, y1, WALL_TOP), "M_TP_CarBody")
        # rounded corner post where the side meets the end (no sharp box corner at the car joints)
        cp = c.cyl((s * L, y0 + 0.08, (SKIRT_Z + WALL_TOP) / 2), 0.1, WALL_TOP - SKIRT_Z, "M_TP_CarBody", segs=12)
        for f in cp:
            f.smooth = abs(f.normal.z) < 0.5
    prof = roof_profile(y0, y1, roof, WALL_TOP)
    rf = c.poly([(-L, y, z) for y, z in prof], [(L, y, z) for y, z in prof], "M_TP_CarRoof",
                proj=lambda co, n: (co.x / 3.0, (co.y + co.z) / 3.0))      # continuous over the arch
    bmesh.ops.recalc_face_normals(c.bm, faces=rf)
    for f in rf[2:-1]:
        f.smooth = True
    # the three steepest segments of each shoulder take the shade material (a form-shadow band along the roof edge;
    # two read as a hairline from the battle camera, Unity 110910)
    shade_i = c.mi("M_TP_CarRoofShade")
    n_side = len(rf) - 3
    for k in (0, 1, 2, n_side - 3, n_side - 2, n_side - 1):
        rf[2 + k].material_index = shade_i
    for yy in (y0, y1):                        # drip rails along the roof edge
        c.box((-L, yy - 0.04, WALL_TOP - 0.34), (L, yy + 0.04, WALL_TOP - 0.28), "M_TP_CarBody")
    # interior seen through the open doors: floor, long bench seats under the windows, ceiling
    c.box((-L + 0.1, y0 + 0.1, -0.02), (L - 0.1, y1 - 0.1, 0.0), "M_TP_TrainSheet", proj=cell("train", "interior"))
    c.box((-L + 0.1, y1 - 0.2, 0.0), (L - 0.1, y1 - 0.1, WALL_TOP - 0.05), "M_TP_TrainSheet",
          proj=cell("train", "interior"))
    c.box((-L + 0.1, y1 - 0.65, 0.0), (L - 0.1, y1 - 0.2, 0.45), "M_TP_TrainSheet", proj=cell("train", "interior"))
    c.box((-L + 0.1, y0 + 0.1, WALL_TOP - 0.1), (L - 0.1, y1 - 0.1, WALL_TOP - 0.05), "M_TP_TrainSheet",
          proj=cell("train", "interior"))
    # underfloor: equipment boxes between the trucks, two trucks with wheel sets and third-rail shoe beams
    for ex0, ex1 in ((-5.6, -1.4), (0.6, 4.8)):
        c.box((ex0, y0 + 0.35, BO.Z_RAIL + 0.55), (ex1, y1 - 0.35, UNDER), "M_TP_Metal", bevel=0.04)
    for bx in (-L + 2.6, L - 2.6):
        c.box((bx - 1.25, y0 + 0.2, BO.Z_RAIL + 0.15), (bx + 1.25, y1 - 0.2, UNDER - 0.05), "M_TP_Metal", bevel=0.05)
        for wx in (bx - 0.9, bx + 0.9):
            c.cyl((wx, (y0 + y1) / 2, BO.Z_RAIL + 0.43), 0.43, BO.GAUGE + 0.2, "M_TP_Metal", segs=10, axis="Y")
        c.box((bx - 0.35, y0 - 0.05, BO.Z_RAIL + 0.05), (bx + 0.35, y0 + 0.2, BO.Z_RAIL + 0.2), "M_TP_TrainSheet",
              proj=rub)                     # shoe beam reaching toward the third rail
    # two rooftop air-conditioning units with grilles
    for ac in (-5.2, 5.2):
        c.box((ac - 1.6, y0 + 0.5, roof - 0.12), (ac + 1.6, y1 - 0.5, roof + 0.32), "M_TP_CarRoof", bevel=0.14,
              bevel_segs=3)                                                   # rounded housing
        for k in range(6):
            gx = ac - 1.3 + k * 0.24
            c.box((gx, y0 + 0.7, roof + 0.32), (gx + 0.13, y1 - 0.7, roof + 0.36), "M_TP_TrainSheet", proj=rub)
        c.cyl((ac + 0.85, BO.TRACK_Y, roof + 0.35), 0.3, 0.06, "M_TP_TrainSheet", segs=12, proj=rub)
    ob = c.finish(lib)
    set_vcol(ob)
    return ob


def build_cab(lib, side):
    """Flat cab end on an outer car: a storm door in the middle, a window each side of it, a blank lit destination
    sign above, a lit route-marker disc (blank), two headlights low, a bumper (anticlimber) across the bottom."""
    c = MB(f"SM_TP_Cab{side}")
    s = 1 if side == "R" else -1
    yc = BO.TRACK_Y
    x0 = s * CAR_HALF
    xa, xb = sorted((x0, x0 + s * 0.08))
    xo = sorted((x0 + s * 0.08, x0 + s * 0.11))
    c.box((xa, YT0, UNDER), (xb, YT1, WALL_TOP), "M_TP_CarBody")
    fluting_end = cell("train", "rubber")
    c.box((xo[0], yc - 0.42, 0.0), (xo[1], yc + 0.42, 1.95), "M_TP_CarBody", bevel=0.01)          # storm door
    c.box((xo[0] + s * 0.005, yc - 0.28, 1.15), (xo[1] + s * 0.01, yc + 0.28, 1.75), "M_TP_TrainSheet",
          proj=cell("train", "glass", (yc - 0.28, yc + 0.28, 1.15, 1.75, (1, 2))))
    for yy in (yc - 0.95, yc + 0.95):                                                         # side windows
        c.box((xo[0], yy - 0.4, 1.12), (xo[1], yy + 0.4, 1.78), "M_TP_TrainSheet",
              proj=cell("train", "glass", (yy - 0.4, yy + 0.4, 1.12, 1.78, (1, 2))))
    c.box((xo[0], yc - 0.95 - 0.38, 1.90), (xo[1], yc - 0.95 + 0.38, 2.15), "M_TP_PropSheetLit",
          proj=cell("prop", "board"))                                                         # destination sign
    c.cyl(((xo[0] + xo[1]) / 2, yc + 0.95, 2.03), 0.12, 0.04, "M_TP_PropSheetLit", segs=10, axis="X",
          proj=cell("prop", "lamp"))                                                          # route marker
    for yy in (yc - 1.15, yc + 1.15):
        c.box((xo[0], yy - 0.12, 0.35), (xo[1] + s * 0.02, yy + 0.12, 0.55), "M_TP_PropSheetLit", bevel=0.01,
              proj=cell("prop", "board"))                                                     # headlights
    c.box((min(xo[0], xo[1] + s * 0.15), YT0 + 0.1, -0.05), (max(xo[0], xo[1] + s * 0.15), YT1 - 0.1, 0.12),
          "M_TP_TrainSheet", proj=fluting_end)                                                # anticlimber
    ob = c.finish(lib)
    set_vcol(ob)
    return ob


def build_gangway(lib):
    """Dark diaphragm between two cars (origin at the car joint)."""
    g = MB("SM_TP_Gangway")
    g.box((-0.3, YT0 + 0.45, 0.05), (0.3, YT1 - 0.45, 2.15), "M_TP_TrainSheet", bevel=0.04, proj=cell("train", "rubber"))
    ob = g.finish(lib)
    set_vcol(ob)
    return ob


def build_door_leaf(lib, side):
    """One door leaf, closed in its half of the door (origin = door centre); open, it has slid LEAF outward into a
    pocket behind the wall. Stainless with a window and the stripe."""
    d = MB(f"SM_TP_DoorLeaf{side}")
    xa, xb = (-DOOR_W / 2, 0.0) if side == "L" else (0.0, DOOR_W / 2)
    d.box((xa, YT0 + 0.09, 0.02), (xb, YT0 + 0.13, DOOR_H - 0.02), "M_TP_CarBody")
    wa, wb = (xa + 0.12, xb - 0.08) if side == "L" else (xa + 0.08, xb - 0.12)
    d.box((wa, YT0 + 0.075, 1.08), (wb, YT0 + 0.09, 1.72), "M_TP_TrainSheet",
          proj=cell("train", "glass", (wa, wb, 1.08, 1.72, (0, 2))))
    ob = d.finish(lib)
    set_vcol(ob)
    return ob


# ----------------------------------------------------------------------------------------------- small props
# draft 2 (2026-12-07): next to the concept the props read small; chunky, slightly exaggerated (style guide)
PROP_SCALE = 1.8                         # HQ pass: the HQ concept's props are a third bigger again

def build_board_post(lib):
    """Departure board on a slim post, a round clock and an amber approach lamp, a fire extinguisher box."""
    b = MB("SM_TP_BoardPost")
    b.box((-0.06, -0.06, 0.0), (0.06, 0.06, 2.95), "M_TP_Metal", bevel=0.015)
    b.box((-0.16, -0.16, 0.0), (0.16, 0.16, 0.1), "M_TP_Metal", bevel=0.02)
    face = cell("prop", "board", (0.85, -0.85, 2.0, 2.52, (1, 2)))
    faces = b.box((-0.18, -0.85, 2.0), (0.18, 0.85, 2.52), "M_TP_PropSheet", bevel=0.03,
                  proj=lambda co, n: face(co, n) if abs(n.x) > 0.5 else cell("prop", "rubber")(co, n))
    for f in faces:                      # the screen faces glow (unlit in Unity)
        if f.is_valid and abs(f.normal.x) > 0.5:
            f.material_index = b.mi("M_TP_PropSheetLit")
    b.box((-0.05, -0.05, 2.52), (0.05, 0.05, 2.62), "M_TP_Metal")
    clock = cell("prop", "clock", (-0.25, 0.25, 2.53, 3.03, (0, 2)))
    b.cyl((0.0, -0.17, 2.78), 0.25, 0.1, "M_TP_PropSheet", segs=14, axis="Y",
          proj=lambda co, n: clock(co, n) if abs(n.y) > 0.5 else cell("prop", "white")(co, n))
    ext = cell("prop", "extinguisher", (-0.13, 0.13, 0.25, 0.78, (0, 2)))
    b.box((-0.13, -0.28, 0.25), (0.13, -0.08, 0.78), "M_TP_PropSheet", bevel=0.02,
          proj=by_normal(ext, cell("prop", "extinguisher")))
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_lamp(lib):
    """The amber approach lamp on top of the board post: its own asset so it can blink (ThemeMotion Blink)."""
    b = MB("SM_TP_Lamp")
    b.box((-0.08, -0.08, 2.95), (0.08, 0.08, 3.14), "M_TP_PropSheetLit", bevel=0.025, proj=cell("prop", "lamp"))
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_name_board(lib):
    n_ = MB("SM_TP_NameBoard")
    for x in (-0.82, 0.82):
        n_.box((x - 0.05, -0.05, 0.0), (x + 0.05, 0.05, 0.72), "M_TP_Metal", bevel=0.01)
    face = cell("prop", "nameboard", (-0.95, 0.95, 0.68, 1.6, (0, 2)))
    n_.box((-0.95, -0.07, 0.68), (0.95, 0.07, 1.6), "M_TP_PropSheet", bevel=0.03,
           proj=lambda co, n: face(co, n) if abs(n.y) > 0.5 else cell("prop", "white")(co, n))
    ob = n_.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_vending(lib, name, side_cell):
    """Drink vending machine, front to -y (towards the camera), origin at the base centre."""
    v = MB(name)
    front = cell("prop", "vendfront", (-0.45, 0.45, 0.08, 1.8, (0, 2)))
    v.box((-0.45, -0.375, 0.08), (0.45, 0.375, 1.8), "M_TP_PropSheet", bevel=0.035,
          proj=by_normal(front, cell("prop", side_cell)))
    v.box((-0.42, -0.35, 0.0), (0.42, 0.35, 0.08), "M_TP_PropSheet", proj=cell("prop", "rubber"))
    v.box((-0.47, -0.395, 1.8), (0.47, 0.395, 1.87), "M_TP_PropSheet", bevel=0.02, proj=cell("prop", side_cell))
    v.box((0.22, -0.41, 0.72), (0.40, -0.37, 1.02), "M_TP_PropSheet", bevel=0.01, proj=cell("prop", "white"))
    v.box((-0.33, -0.43, 0.24), (0.33, -0.37, 0.30), "M_TP_PropSheet", bevel=0.01, proj=cell("prop", "rubber"))
    ob = v.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_bench(lib):
    """Platform bench, 1.8 m, seat facing -y; cast end frames and four wooden slats."""
    b = MB("SM_TP_Bench")
    # cast end frame, side profile (y, z): front leg curling into the armrest, back leg rising into the back post
    frame = [(-0.30, 0.0), (-0.17, 0.0), (-0.15, 0.34), (0.13, 0.34), (0.16, 0.0), (0.29, 0.0), (0.25, 0.40),
             (0.31, 0.88), (0.21, 0.90), (0.15, 0.46), (-0.13, 0.46), (-0.17, 0.58), (-0.31, 0.66), (-0.33, 0.58),
             (-0.24, 0.53)]
    for x in (-0.78, 0.78):
        b.poly([(x - 0.05, y_, z_) for y_, z_ in frame], [(x + 0.05, y_, z_) for y_, z_ in frame], "M_TP_Metal")
        b.box((x - 0.05, -0.2, 0.36), (x + 0.05, 0.2, 0.42), "M_TP_Metal", bevel=0.015)       # seat rail
    for y_a, y_b in ((-0.22, -0.03), (0.0, 0.17)):
        b.box((-0.92, y_a, 0.42), (0.92, y_b, 0.48), "M_TP_Wood", bevel=0.02)
    for z_a, z_b in ((0.56, 0.67), (0.71, 0.82)):
        b.box((-0.92, 0.17, z_a), (0.92, 0.22, z_b), "M_TP_Wood", bevel=0.02)
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_bin(lib):
    b = MB("SM_TP_Bin")
    b.cyl((0, 0, 0.03), 0.23, 0.06, "M_TP_Metal", segs=10)
    b.cyl((0, 0, 0.43), 0.21, 0.74, "M_TP_Wood", segs=10,
          proj=lambda co, n: (co.z / 0.8, (math.atan2(co.y, co.x) / math.tau) * 1.4) if abs(n.z) < 0.5 else (0.5, 0.5))
    b.cyl((0, 0, 0.83), 0.235, 0.07, "M_TP_Metal", segs=10)
    for hz in (0.24, 0.62):
        b.cyl((0, 0, hz), 0.222, 0.05, "M_TP_Metal", segs=10)
    b.blob((0, 0, 0.86), 0.22, 0.55, "M_TP_Metal", subdiv=1)
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob



# ---- New York props (concept_nyc_20261208-001501) --------------------------------------------------------------
def build_newsbox(lib, name, cell_name):
    """Coin-operated newspaper box on four short legs, front to -y."""
    v = MB(name)
    front = cell("nyc", cell_name, (-0.28, 0.28, 0.2, 1.05, (0, 2)))
    paint = cell("nyc", cell_name, at=(0.04, 0.45))       # the box's paint beside the window, not the window
    v.box((-0.28, -0.24, 0.2), (0.28, 0.24, 1.05), "M_TP_NYCSheet", bevel=0.03, proj=by_normal(front, paint))
    v.box((-0.30, -0.26, 1.05), (0.30, 0.26, 1.10), "M_TP_NYCSheet", bevel=0.015, proj=paint)
    for lx in (-0.22, 0.22):
        for ly in (-0.18, 0.18):
            v.box((lx - 0.03, ly - 0.03, 0.0), (lx + 0.03, ly + 0.03, 0.2), "M_TP_Metal")
    ob = v.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_payphone(lib):
    """Old public payphone on a dark green post, front to -y, under a small hood."""
    b = MB("SM_TP_Payphone")
    b.box((-0.06, -0.06, 0.0), (0.06, 0.06, 1.0), "M_TP_NYCSheet", proj=cell("nyc", "green"))
    b.box((-0.14, -0.14, 0.0), (0.14, 0.14, 0.08), "M_TP_NYCSheet", bevel=0.02, proj=cell("nyc", "green"))
    front = cell("nyc", "payphone", (-0.22, 0.22, 1.0, 1.65, (0, 2)))
    b.box((-0.22, -0.16, 1.0), (0.22, 0.12, 1.65), "M_TP_NYCSheet", bevel=0.03,
          proj=by_normal(front, cell("nyc", "payphone", at=(0.04, 0.5))))
    b.box((-0.27, -0.22, 1.65), (0.27, 0.15, 1.72), "M_TP_Metal", bevel=0.02)
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_sign_post(lib):
    """Dark green steel post with a black station sign (blank stripe bars) facing the camera and a black-and-white
    conductor's zebra board below it; the amber lamp (its own asset) sits on top."""
    b = MB("SM_TP_SignPost")
    green = cell("nyc", "green")
    b.box((-0.07, -0.07, 0.0), (0.07, 0.07, 2.95), "M_TP_NYCSheet", bevel=0.015, proj=green)
    b.box((-0.16, -0.16, 0.0), (0.16, 0.16, 0.12), "M_TP_NYCSheet", bevel=0.02, proj=green)
    sign = cell("nyc", "sign", (-0.8, 0.8, 2.15, 2.65, (0, 2)))
    b.box((-0.8, -0.22, 2.1), (0.8, 0.16, 2.7), "M_TP_NYCSheet", bevel=0.03, proj=by_normal(sign, cell("nyc", "mesh")))
    zebra = cell("nyc", "zebra", (-0.32, 0.32, 1.2, 1.85, (0, 2)))
    b.box((-0.32, -0.16, 1.2), (0.32, -0.08, 1.85), "M_TP_NYCSheet", proj=by_normal(zebra, cell("nyc", "zebra")))
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_station_sign(lib):
    """Black New York station sign on two dark green posts, face to -y (blank: stripe bars, blank route circles)."""
    b = MB("SM_TP_StationSign")
    for x in (-0.85, 0.85):
        b.box((x - 0.05, -0.05, 0.0), (x + 0.05, 0.05, 1.6), "M_TP_NYCSheet", bevel=0.01, proj=cell("nyc", "green"))
    face = cell("nyc", "sign", (-0.95, 0.95, 0.75, 1.55, (0, 2)))
    b.box((-0.95, -0.07, 0.75), (0.95, 0.07, 1.55), "M_TP_NYCSheet", bevel=0.02, proj=by_normal(face, cell("nyc", "mesh")))
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def tube(b, pts, frames, w, d, mat, proj, closed=False):
    """A bar of rectangular section swept through points; frames[i] = (u, v): the section's two axes there."""
    rings = []
    for c, (u, v) in zip(pts, frames):
        rings.append([b.bm.verts.new(c + u * su * w + v * sv * d) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    faces = []
    n = len(rings) if closed else len(rings) - 1
    for s in range(n):
        r0, r1 = rings[s], rings[(s + 1) % len(rings)]
        for i in range(4):
            j = (i + 1) % 4
            faces.append(b.bm.faces.new((r0[i], r0[j], r1[j], r1[i])))
    bmesh.ops.recalc_face_normals(b.bm, faces=faces)
    for f in faces:
        f.smooth = True
    b.bm.normal_update()
    b._uv_faces(faces, mat, proj)
    return faces


def build_basket(lib):
    """Round New York wire litter basket: a see-through diamond lattice of flat bars between a rolled top rim, a
    middle band and a foot ring, on a solid base. Tripo filled the lattice in solid (basket_low.fbx, 2026-12-08), so
    it is built here with real holes."""
    b = MB("SM_TP_Basket")
    green, mat = cell("nyc", "green"), "M_TP_NYCSheet"
    H, R0, R1 = 0.86, 0.24, 0.30                       # height, foot and top radius
    rad = lambda z: R0 + (R1 - R0) * z / H
    N, TW, SEG = 12, math.radians(80), 6                # bars each way, twist over the lattice height, segments
    z0, z1 = 0.07, 0.84
    for fam, sgn in enumerate((1, -1)):
        off = 0.004 if fam else -0.004                   # the two families a hair apart where they cross
        for k in range(N):
            th0 = (k + 0.5 * fam) * math.tau / N
            pts, frames = [], []
            for s in range(SEG + 1):
                t = s / SEG
                z = z0 + (z1 - z0) * t
                th = th0 + sgn * TW * t
                r = rad(z) + off
                radial = Vector((math.cos(th), math.sin(th), 0.0))
                dz = z1 - z0
                tang = Vector((-r * math.sin(th) * sgn * TW + (R1 - R0) / H * dz * math.cos(th),
                               r * math.cos(th) * sgn * TW + (R1 - R0) / H * dz * math.sin(th), dz)).normalized()
                pts.append(Vector((r * math.cos(th), r * math.sin(th), z)))
                frames.append((radial.cross(tang).normalized(), radial))
            tube(b, pts, frames, 0.012, 0.007, mat, green)
    for z, w, d in ((0.86, 0.022, 0.02), (0.45, 0.014, 0.012), (0.07, 0.02, 0.016)):     # rolled rim, band, foot ring
        pts, frames = [], []
        for s in range(16):
            th = s * math.tau / 16
            radial = Vector((math.cos(th), math.sin(th), 0.0))
            pts.append(radial * (rad(z) + 0.006) + Vector((0, 0, z)))
            frames.append((Vector((0, 0, 1)), radial))
        tube(b, pts, frames, w, d, mat, green, closed=True)
    b.cyl((0, 0, 0.035), R0 + 0.008, 0.07, mat, segs=16, proj=green)                 # solid base
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob

def build_graffiti_walls(c):
    """Graffiti on the camera-facing side wall of the stair and two tags on the platform's near face (thin decals,
    the paint from the NYC sheet: a throw-up with tags on the stair, small tags on the platform)."""
    g = MB("SM_TP_GraffitiWalls")
    st = BO.STAIR
    yw = st["y"][0] - 0.16 - 0.012
    x0, xe = st["x0"], st["x0"] - 5.0
    ztop = 1.0 + (x0 - xe) * (st["z_top"] + 1.0 - 1.0) / (x0 - st["x1"])
    pts = [(x0, 0.03), (xe, 0.03), (xe, ztop - 0.08), (x0, 0.95)]
    g.poly([(x, yw, z) for x, z in pts], [(x, yw + 0.01, z) for x, z in pts], "M_TP_NYCSheet",
           proj=cell("nyc", "throwup", (xe, x0, 0.0, ztop, (0, 2))))
    # HQ pass: the concept has graffiti on the stair's far wall too: tags on the north wall's inner face, the band
    # between the treads and the wall top along the first flight (v runs from the tread line to the wall top)
    yn = st["y"][1] - 0.012
    top = lambda x: 1.0 + (x0 - x) / (x0 - st["x1"]) * st["z_top"]
    tread = lambda x: (x0 - x) / (x0 - st["x_land0"]) * st["z_land"]
    xl = st["x_land0"]
    pts = [(x0, 0.03), (xl, tread(xl) + 0.03), (xl, top(xl) - 0.08), (x0, top(x0) - 0.08)]
    tags = cell("nyc", "tags", (0.0, 1.0, 0.0, 1.0, (0, 1)))
    g.poly([(x, yn, z) for x, z in pts], [(x, yn - 0.01, z) for x, z in pts], "M_TP_NYCSheet",
           proj=lambda co, n: tags(Vector(((x0 - co.x) / (x0 - xl) * 0.6,
                                           (co.z - tread(co.x)) / max(0.3, top(co.x) - tread(co.x)), 0.0)), n))
    # (the two tags on the platform's near face read as pink rectangles in Unity: removed)
    ob = g.finish(c)
    set_vcol(ob)
    return ob


def build_brick_row(c):
    """Brick walk-ups right behind the north fence and trees: only their lower walls show at the top edge."""
    b = MB("SM_TP_BrickRow")
    x = -34.0
    k = 0
    while x < 34.0:
        w = 7.0 + (k * 5 % 4)
        b.box((x, 14.6, BO.Z_TOWN), (x + w, 17.0, BO.Z_TOWN + 11.0 + (k % 3)), "M_TP_Brick", bevel=0.05)
        x += w + 0.6
        k += 1
    ob = b.finish(c)
    set_vcol(ob)
    return ob


# ---- HQ props (concept_nyc_hq_20261208-005231) ----------------------------------------------------------------------
COL_ARM = 0.95                           # lantern arm reach from the column axis
HANG_Z = 3.55                            # the lantern's hanging point


def build_column(lib):
    """Old elevated-station column, chunky as in the concept: dark green riveted plates (an H section: web and two
    flanges) on a stepped plinth, riveted collars, a flared capital with four curled knee brackets reaching up out of
    the frame, and a scrolled lantern arm to +x."""
    b = MB("SM_TP_Column")
    iron = cell("nyc2", "iron")
    W = 0.46                                             # half width of the flanges
    b.box((-0.66, -0.66, 0.0), (0.66, 0.66, 0.34), "M_TP_Sheet2", bevel=0.05, proj=iron)
    b.box((-0.52, -0.52, 0.34), (0.52, 0.52, 0.52), "M_TP_Sheet2", bevel=0.04, proj=iron)
    z, seg = 0.52, 1.0
    while z < 8.0:                                       # riveted plates: the rivets run down the plate edges
        z1 = min(8.0, z + seg)
        for sx in (-1, 1):                               # the two flanges
            fit = lambda co, n, z=z, z1=z1: cell("nyc2", "iron", (-W, W, z, z1, (1, 2)))(co, n) \
                if abs(n.x) > 0.5 else cell("nyc2", "iron", (-0.1, 0.1, z, z1, (0, 2)))(co, n)
            b.box((sx * W - 0.09, -W, z), (sx * W + 0.09, W, z1), "M_TP_Sheet2", proj=fit)
        fitw = lambda co, n, z=z, z1=z1: cell("nyc2", "iron", (-W, W, z, z1, (0, 2)))(co, n)
        b.box((-W + 0.09, -0.08, z), (W - 0.09, 0.08, z1), "M_TP_Sheet2", proj=fitw)        # the web
        z = z1
    for zc in (1.52, 3.0, 4.6):                          # collars
        b.box((-W - 0.08, -W - 0.08, zc - 0.07), (W + 0.08, W + 0.08, zc + 0.07), "M_TP_Sheet2", bevel=0.02, proj=iron)
    for w, z0, z1 in ((W + 0.06, 6.0, 6.16), (W + 0.16, 6.16, 6.34), (W + 0.28, 6.34, 6.54)):
        b.box((-w, -w, z0), (w, w, z1), "M_TP_Sheet2", bevel=0.03, proj=iron)
    prof = [(W, 6.54), (1.9, 6.54), (1.9, 6.38), (1.3, 6.28), (0.85, 6.0), (0.55, 5.5), (W, 4.9)]
    for ax in range(4):
        ca, sa = math.cos(ax * math.pi / 2), math.sin(ax * math.pi / 2)
        lo = [(r * ca + 0.06 * sa, r * sa - 0.06 * ca, zz) for r, zz in prof]
        hi = [(r * ca - 0.06 * sa, r * sa + 0.06 * ca, zz) for r, zz in prof]
        b.poly(lo, hi, "M_TP_Sheet2", proj=iron)
        b.cyl((0.95 * ca, 0.95 * sa, 5.95), 0.16, 0.14, "M_TP_Sheet2", segs=10, axis="Y" if ax % 2 == 0 else "X",
              proj=iron)
    b.box((-2.0, -0.26, 6.54), (2.0, 0.26, 7.6), "M_TP_Sheet2", bevel=0.03, proj=iron)    # girder stubs, off frame
    b.box((-0.26, -2.0, 6.54), (0.26, 2.0, 7.6), "M_TP_Sheet2", bevel=0.03, proj=iron)
    # lantern arm to +x: a bar with a curled strut under it
    b.box((W, -0.06, HANG_Z + 0.02), (COL_ARM + 0.1, 0.06, HANG_Z + 0.13), "M_TP_Sheet2", bevel=0.015, proj=iron)
    strut = [(W, HANG_Z - 0.75), (W + 0.1, HANG_Z - 0.4), (W + 0.32, HANG_Z - 0.1), (COL_ARM - 0.05, HANG_Z + 0.02),
             (COL_ARM - 0.2, HANG_Z + 0.02), (W + 0.25, HANG_Z - 0.2), (W + 0.06, HANG_Z - 0.45), (W, HANG_Z - 0.6)]
    b.poly([(x, -0.04, zz) for x, zz in strut], [(x, 0.04, zz) for x, zz in strut], "M_TP_Sheet2", proj=iron)
    ob = b.finish(lib)
    set_vcol(ob)
    return ob


def build_lantern(lib):
    """Hanging globe lantern, origin at its hanging point: a chain link, a brass cap with a dark roof, a round amber
    glass globe (unlit in Unity) under an iron cage of four ribs and a ring, a brass finial."""
    b = MB("SM_TP_Lantern")
    brass = cell("nyc2", "brass")
    iron = cell("nyc2", "iron")
    b.cyl((0, 0, -0.07), 0.03, 0.14, "M_TP_Sheet2", segs=6, proj=iron)                      # link
    roof = [(0.22 * math.cos(a), 0.22 * math.sin(a), -0.24) for a in [k * math.pi / 4 for k in range(8)]]
    top = [(0.05 * math.cos(a), 0.05 * math.sin(a), -0.13) for a in [k * math.pi / 4 for k in range(8)]]
    b.poly(roof, top, "M_TP_Sheet2", proj=iron)
    b.cyl((0, 0, -0.27), 0.2, 0.06, "M_TP_Sheet2", segs=12, proj=brass)
    glow = cell("nyc2", "lantern", at=(0.45, 0.45))                 # the bright middle of the painted glass
    b.blob((0, 0, -0.5), 0.2, 1.15, "M_TP_Sheet2Lit", subdiv=2, proj=glow)
    for k in range(4):                                               # cage ribs
        a = k * math.pi / 2 + math.pi / 4
        b.box((0.19 * math.cos(a) - 0.015, 0.19 * math.sin(a) - 0.015, -0.7),
              (0.19 * math.cos(a) + 0.015, 0.19 * math.sin(a) + 0.015, -0.3), "M_TP_Sheet2", proj=iron)
    b.cyl((0, 0, -0.5), 0.215, 0.04, "M_TP_Sheet2", segs=12, proj=iron)                     # cage ring
    b.cyl((0, 0, -0.74), 0.11, 0.06, "M_TP_Sheet2", segs=10, proj=brass)
    b.cyl((0, 0, -0.81), 0.035, 0.1, "M_TP_Sheet2", segs=6, proj=brass)
    ob = b.finish(lib, scale=1.8)                  # the concept's lanterns are big
    set_vcol(ob)
    return ob


def build_fire_cabinet(lib):
    """Red fire hose cabinet standing on the floor on a low iron foot, front to -y: hose behind a small window
    (painted), a standpipe with a brass valve wheel beside it, a pipe elbow into the floor."""
    b = MB("SM_TP_FireCabinet")
    front = cell("nyc2", "hose", (-0.38, 0.38, 0.14, 1.08, (0, 2)))
    red = cell("nyc2", "hose", at=(0.03, 0.5))
    iron = cell("nyc2", "iron")
    b.box((-0.42, -0.2, 0.0), (0.42, 0.2, 0.14), "M_TP_Sheet2", bevel=0.02, proj=iron)
    b.box((-0.38, -0.17, 0.14), (0.38, 0.17, 1.08), "M_TP_Sheet2", bevel=0.035, proj=by_normal(front, red))
    b.box((-0.41, -0.2, 1.08), (0.41, 0.2, 1.14), "M_TP_Sheet2", bevel=0.015, proj=red)
    b.cyl((0.52, 0.0, 0.62), 0.055, 1.24, "M_TP_Sheet2", segs=8, proj=red)                  # standpipe
    b.cyl((0.52, -0.09, 0.9), 0.12, 0.04, "M_TP_Sheet2", segs=10, axis="Y", proj=cell("nyc2", "brass"))
    b.box((0.44, -0.08, 0.0), (0.6, 0.08, 0.06), "M_TP_Sheet2", proj=iron)
    b.cyl((-0.5, 0.0, 0.45), 0.045, 0.9, "M_TP_Sheet2", segs=8, proj=iron)                  # drain pipe
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def slant_bar(b, p0, p1, w, d, mat, proj):
    """A bar from p0 to p1 (both (x, y, z)) with a w x d section, as a prism."""
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    side = ax.cross(Vector((1, 0, 0)))
    if side.length < 1e-3:
        side = ax.cross(Vector((0, 1, 0)))
    side.normalize()
    up = side.cross(ax).normalized()
    ring = [side * w / 2 + up * d / 2, -side * w / 2 + up * d / 2, -side * w / 2 - up * d / 2, side * w / 2 - up * d / 2]
    b.poly([tuple(p0 + r) for r in ring], [tuple(p1 + r) for r in ring], mat, proj=proj)


def build_barrier(lib):
    """Wooden sawhorse barricade: two orange-and-white striped rails on two A-frame legs, rails along x."""
    b = MB("SM_TP_Barrier")
    wood = cell("nyc2", "wood")
    for z0, z1 in ((0.78, 0.98), (0.46, 0.62)):
        face = cell("nyc2", "stripes", (-0.75, 0.75, z0 - 0.25, z1 + 0.25, (0, 2)))
        b.box((-0.75, -0.035, z0), (0.75, 0.035, z1), "M_TP_Sheet2", bevel=0.012,
              proj=by_normal(face, cell("nyc2", "stripes", at=(0.1, 0.5))))
    for x in (-0.6, 0.6):
        for sy in (-1, 1):
            slant_bar(b, (x, sy * 0.34, 0.0), (x, sy * 0.05, 1.0), 0.07, 0.06, "M_TP_Sheet2", wood)
        b.box((x - 0.035, -0.22, 0.3), (x + 0.035, 0.22, 0.36), "M_TP_Sheet2", proj=wood)
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_bundle(lib):
    """Bundle of newspapers tied with string: printed top, stacked page edges on the sides."""
    b = MB("SM_TP_Bundle")
    top = cell("nyc2", "papertop", (-0.2, 0.2, -0.15, 0.15, (0, 1)))
    side_x = cell("nyc2", "paperside", (-0.2, 0.2, 0.0, 0.25, (0, 2)))
    side_y = cell("nyc2", "paperside", (-0.15, 0.15, 0.0, 0.25, (1, 2)))
    b.box((-0.2, -0.15, 0.0), (0.2, 0.15, 0.25), "M_TP_Sheet2", bevel=0.015,
          proj=lambda co, n: top(co, n) if abs(n.z) > 0.5 else (side_x(co, n) if abs(n.y) > 0.5 else side_y(co, n)))
    ob = b.finish(lib, scale=PROP_SCALE)
    set_vcol(ob)
    return ob


def build_light_shaft(lib):
    """A soft sunbeam: a slanted quad standing in the x-z plane, additive and unlit in Unity (no shadow, no outline);
    its top leans to -x so the beam falls from the upper left as in the concept."""
    b = MB("SM_TP_LightShaft")
    h, w, lean = 9.0, 10.0, -3.8
    vs = [b.bm.verts.new(v) for v in ((-w / 2, 0, 0), (w / 2, 0, 0), (lean + w / 2, 0, h), (lean - w / 2, 0, h))]
    f = b.bm.faces.new(vs)
    f.material_index = b.mi("M_TP_Shaft")
    for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[b.uv].uv = uv
    ob = b.finish(lib)
    set_vcol(ob)
    return ob

def place(coll_, asset, loc, yaw=0.0, name=None):
    ob = bpy.data.objects.new(name or asset.name, asset.data)
    ob.location = loc
    ob.rotation_euler.z = yaw
    ob["asset"] = asset.name
    coll_.objects.link(ob)
    return ob


def build(sc):
    c_world = coll(sc.collection, "WLD_TrainPlatform")
    lib = coll(sc.collection, "AST_TrainPlatform")
    c_train = coll(sc.collection, "SCN_Train")
    c_props = coll(sc.collection, "SCN_Props")
    c_help = coll(sc.collection, "HLP")

    build_world(sc, c_world)
    build_trees(c_world)
    build_brick_row(c_world)
    build_graffiti_walls(c_world)
    # the painted floor: the floor meshes get the FloorPaintUV set, and inside the rect the paint once it exists
    FP = _load("floorpaint_blender", ROOT / "Tools" / "FloorPaint" / "floorpaint_blender.py")
    FP.apply(FP.load_spec(SRC / "floorpaint.json"), material("M_TP_FloorPaint"))

    cars = {"A": build_car(lib, "A"), "B": build_car(lib, "B")}
    leaf_l, leaf_r = build_door_leaf(lib, "L"), build_door_leaf(lib, "R")
    place(c_train, build_cab(lib, "L"), (BO.CARS_X[0], 0, 0), name="TRN_Car0_Cab")
    place(c_train, build_cab(lib, "R"), (BO.CARS_X[-1], 0, 0), name="TRN_Car3_Cab")
    gw = build_gangway(lib)
    for k in range(len(BO.CARS_X) - 1):
        place(c_train, gw, ((BO.CARS_X[k] + BO.CARS_X[k + 1]) / 2, 0, 0), name=f"TRN_Gangway{k}")
    for i, x in enumerate(BO.CARS_X):
        place(c_train, cars["AB"[i % 2]], (x, 0, 0), name=f"TRN_Car{i}")
        for k, dx in enumerate(DOORS):
            # held state: open (each leaf slid 0.65 m into its pocket); the entrance animates from closed
            place(c_train, leaf_l, (x + dx - LEAF, 0, 0), name=f"TRN_Car{i}_Door{k}_L")
            place(c_train, leaf_r, (x + dx + LEAF, 0, 0), name=f"TRN_Car{i}_Door{k}_R")

    slots = BO.PROP_SLOTS
    ctr = lambda k: ((slots[k][0][0] + slots[k][1][0]) / 2, (slots[k][0][1] + slots[k][1][1]) / 2, 0.0)
    place(c_props, build_sign_post(lib), (12.71, 0.0, 0.0), name="PRP_SignPost")
    place(c_props, build_lamp(lib), (12.71, 0.0, 0.0), name="PRP_Lamp")
    place(c_props, build_station_sign(lib), (ctr("NameBoard")[0], -4.52, 0.0), name="PRP_StationSign")
    # HQ pass: spaced for the bigger prop scale
    # Tripo props (tripo-props.md; 2026-12-08 user: Pro account, "tripo 사용해서 다시해봐"): the Tripo mesh when its raw
    # file is in Tripo/raw/, else the Blender-built prop
    TP = _load("tp_tripo_post", SRC / "tp_tripo_post.py")
    TP.VARIANT_OVERRIDE.update(globals().get("TRIPO_VARIANTS", {}))
    helpers = dict(MATS=MATS, material=material, set_vcol=set_vcol)

    def tp(key, fallback):
        ob = TP.tripo_prop(lib, key, helpers)
        return ob if ob is not None else fallback()

    place(c_props, tp("NewsboxY", lambda: build_newsbox(lib, "SM_TP_NewsboxY", "newsY")), (11.55, 3.45, 0.0),
          name="PRP_NewsboxY")
    place(c_props, tp("NewsboxB", lambda: build_newsbox(lib, "SM_TP_NewsboxB", "newsB")), (12.72, 3.45, 0.0),
          name="PRP_NewsboxB")
    place(c_props, tp("Payphone", lambda: build_payphone(lib)), (13.85, 3.45, 0.0), name="PRP_Payphone")
    vb = ctr("VendingB")                 # scaled 1.25 the two machines would overlap by 0.125 m: step B right

    bench, basket = tp("Bench", lambda: build_bench(lib)), build_basket(lib)      # basket: Blender lattice
    place(c_props, bench, ctr("Bench"), name="PRP_Bench")
    place(c_props, basket, ctr("Bin"), name="PRP_Basket")

    # HQ pass (concept_nyc_hq_20261208-005231): columns and lanterns at the upper corners, a cluster on each side
    col, lan = tp("Column", lambda: build_column(lib)), tp("Lantern", lambda: build_lantern(lib))
    # the Tripo column's lantern arm: its hook tip is the vertex reaching furthest along +x in the arm's height band
    if col.data.materials and col.data.materials[0].name == "M_TP_Column":
        top = max(v.co.z for v in col.data.vertices)
        arm = [v.co for v in col.data.vertices if 0.45 * top < v.co.z < 0.85 * top]
        tip = max(arm, key=lambda co: co.x)
        hook = min((co for co in arm if co.x > tip.x - 0.12), key=lambda co: co.z)
        arm_x, hang_z = tip.x - 0.04, hook.z
        print(f"COLUMN hook at x {arm_x:.2f} z {hang_z:.2f}")
    else:
        arm_x, hang_z = COL_ARM, HANG_Z
    bar, shaft = build_barrier(lib), build_light_shaft(lib)
    # first test: Tripo's bundle read as a grey block next to the painted Blender one -> the Blender bundle
    bun, cab = build_bundle(lib), tp("FireCabinet", lambda: build_fire_cabinet(lib))
    bun_h = round(max(v.co.z for v in bun.data.vertices) * 0.97, 3)              # the second bundle of a pile sits on the first
    for nm, (x, y), yaw in (("L", (-14.4, 4.5), 0.0), ("R", (14.9, 1.7), math.pi)):
        place(c_props, col, (x, y, 0.0), yaw, name=f"PRP_Column{nm}")
        place(c_props, lan, (x + (arm_x if yaw == 0.0 else -arm_x), y, hang_z), name=f"PRP_Lantern{nm}")
    place(c_props, cab, (-13.2, 4.5, 0.0), name="PRP_FireCabinet")
    place(c_props, bench, (-13.0, -2.45, 0.0), name="PRP_Bench2")
    place(c_props, bar, (-11.15, -3.75, 0.0), math.radians(75), name="PRP_BarrierL")
    place(c_props, bar, (12.6, -4.3, 0.0), math.radians(17), name="PRP_BarrierR")
    for i, (x, y, z, yaw) in enumerate(((-12.3, -3.35, 0.0, 0.3), (-12.25, -3.3, bun_h, -0.2), (-12.95, -3.55, 0.0, 1.2),
                                        (11.45, -3.6, 0.0, 0.4), (11.5, -3.55, bun_h, -0.1))):
        place(c_props, bun, (x, y, z), yaw, name=f"PRP_Bundle{i}")
    place(c_props, basket, (14.3, -1.2, 0.0), name="PRP_Basket2")
    place(c_props, shaft, (-12.6, 3.2, 0.0), name="PRP_ShaftA")
    place(c_props, shaft, (-10.7, 2.4, 0.0), name="PRP_ShaftB")
    lib.hide_render = True
    bpy.context.view_layer.layer_collection.children["AST_TrainPlatform"].exclude = True

    # helpers: battle area, battle camera, sun (as in the blockout)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(BO.ARENA[0], BO.ARENA[1], 1), verts=bm.verts)
    me = bpy.data.meshes.new("HLP_BattleArea")
    bm.to_mesh(me)
    bm.free()
    area = bpy.data.objects.new("HLP_BattleArea", me)
    c_help.objects.link(area)
    area.location.z = 0.03
    area.display_type = "WIRE"
    area.hide_render = True
    cam = bpy.data.cameras.new("CAM_Battle")
    cam.sensor_fit = "VERTICAL"
    cam.angle_y = math.radians(27.0)
    cam.clip_start, cam.clip_end = 0.1, 600
    co = bpy.data.objects.new("CAM_Battle", cam)
    co.location = fest_kit.battle_camera_location()
    co.rotation_euler = (math.radians(42.0), 0, 0)
    c_help.objects.link(co)
    sc.camera = co
    sun = bpy.data.lights.new("LGT_Sun", "SUN")
    sun.energy = 3.2
    sun.angle = math.radians(2)
    sun.color = (1.0, 0.86, 0.68)
    so = bpy.data.objects.new("LGT_Sun", sun)
    so.rotation_euler = BO.TO_SUN.to_track_quat("Z", "Y").to_euler()
    c_help.objects.link(so)


def render(sc, stamp, tag="scene"):
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    world = sc.world or bpy.data.worlds.new("TrainPlatform_World")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.62, 0.62, 0.72, 1)
    bg.inputs["Strength"].default_value = 0.7
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.3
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
    path = render(sc, stamp)
    bpy.ops.wm.save_as_mainfile(filepath=str(THEME / "TrainPlatform.blend"))
    print("TRIS(placed)", stats(sc), "RENDER", path)


if __name__ == "__main__":
    main()
