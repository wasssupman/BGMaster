"""CartoonSubway scene (runs inside the live Blender via MCP: exec(open(<this file>).read())).

The 100 x 100 m world: an old underground transfer station, one island platform along X, a track each side, the
battle area (24 x 14 m, user) on the platform floor at the origin. Blender axes: +X screen right, +Y away from the
battle camera (screen up), Z up; platform floor at Z 0, rail beds at Z -1.1.
Brief and world plan: ArtSource/CartoonSubway/PRODUCTION.md.

build()   - library meshes (COL_SubLibrary, at the origin), placements (COL_SubWorld), cameras, preview lights
export()  - one FBX per library mesh into Assets/Art/CartoonSubway/Props + CartoonSubwayLayout.json
"""
import bpy, bmesh, math, json, os, sys, importlib
from mathutils import Vector, Matrix, Euler

ROOT = "/Users/sy/dev/BGMaster-run3"
SRC = ROOT + "/ArtSource/CartoonSubway"
TEXDIR = SRC + "/Textures"
UNITY = ROOT + "/Assets/Art/CartoonSubway"
for p in (SRC + "/Source", ROOT + "/ArtSource/StreetFestival/Source"):
    if p not in sys.path:
        sys.path.insert(0, p)
import subway_kit as K
import fest_kit
importlib.reload(K)
importlib.reload(fest_kit)

ARENA = (24.0, 14.0)                 # user, 2026-11-28
fest_kit.set_arena(*ARENA)

# ------------------------------------------------------------------ world dimensions (metres)
PX = 40.0                            # platform / station box half-length (X -40 .. 40)
TUN = 75.0                           # tunnels run out to X +-75 (cinematic only)
FAR_EDGE, NEAR_EDGE = 9.4, -8.6      # platform edges (Y); final polish: near edge 1 m up so the near trench shows
STRIP = 1.2                          # edge strip (tactile + line + lip) width
RAIL_Z = -1.1                        # trench floor
FAR_WALL, NEAR_WALL = FAR_EDGE + 3.4, NEAR_EDGE - 3.4    # inner faces of the side walls (trench 3.4 m wide)
FAR_TRACK = FAR_EDGE + 0.484 * 3.4   # rail centreline (from the painted track bed: rails at v .328 / .64)
NEAR_TRACK = NEAR_EDGE - 0.484 * 3.4
WALL_TOP = 8.0
NEAR_WALL_TOP = 2.6                  # the cut-down near wall (cutaway); a dark railing stands on it
COL_X, COL_Y = (17.0, 29.0), 5.0     # column grid
# train: a bay is one painted side section (trainside.png, aspect 1.5) over the 2.9 m body side
BODY_Z0, BODY_Z1 = -0.34, 2.56       # side panel; the painted door runs v .116 .. .793 -> Z 0.0 .. 1.96
BAY = 1.5 * (BODY_Z1 - BODY_Z0)      # 4.35 m
CAR_BAYS = 4
CAR_LEN = BAY * CAR_BAYS             # 17.4 m
CAR_PITCH = 18.0
HALF_W = 1.5
DOOR_U = (0.374, 0.626)              # painted door frame in the bay (u)
DOOR_V = (0.116, 0.793)

# ------------------------------------------------------------------ atlas rects (u0, v0, u1, v1), see fit_textures.py
def inset(R, e=0.004):
    return (R[0] + e, R[1] + e, R[2] - e, R[3] - e)

REG = {
    # T_SubTrain_BC
    "side": (0.0, 0.5, 1.0, 1.0), "front": inset((0.0, 0.0, 0.5, 0.5)),
    "roof": inset((0.5, 0.25, 1.0, 0.5), 0.002), "under": inset((0.5, 0.0, 1.0, 0.25), 0.002),
    # T_SubProps_BC
    "vend": inset((0, .75, .25, 1)), "bench": inset((.25, .75, .5, 1)), "bin": inset((0, .5, .25, .75)),
    "wet": inset((.25, .5, .5, .75)), "name": inset((.5, .75, .75, 1)), "map": inset((.75, .75, 1, 1)),
    "clock": inset((.5, .5, .75, .75)), "led": inset((.75, .5, 1, .75)), "escal": inset((0, .25, .25, .5)),
    "extin": inset((.25, .25, .5, .5)), "phone": inset((0, 0, .25, .25)), "signal": inset((.25, 0, .5, .25)),
    "pconc": inset((.5, 0, 1, .5)),
    # T_SubProps2_BC (propsD left half, propsE right half)
    "ticket": inset((0, .5, .25, 1)), "snack": inset((.25, .5, .5, 1)), "news": inset((0, 0, .25, .5)),
    "boxes": inset((.25, 0, .5, .5)), "glass": inset((.5, .5, .75, 1)), "name2": inset((.75, .5, 1, 1)),
    "poster": inset((.75, 0, 1, .5)),
}
GLOW = {"fluo": 0, "interior": 1, "head": 2, "vend": 3, "red": 4, "green": 5, "led": 6, "dark": 7}


def glow_pt(name):
    i = GLOW[name]
    return ("pt", (i % 4 + .5) / 4, 1 - (i // 4 + .5) / 2)


def sub(R, fu0, fv0, fu1, fv1):
    """Sub-rect of R by fractions."""
    return K.rect_uv(R, fu0, fv0) + K.rect_uv(R, fu1, fv1)


# texture per material (Unity: MAT_Sub_<Name> + T_Sub<Name>_BC, CartoonSubwayBuilder.ExtraMaterials)
MATS = {"Floor": "T_SubFloor_BC", "Edge": "T_SubEdge_BC", "Wall": "T_SubWall_BC", "Track": "T_SubTrack_BC",
        "Column": "T_SubColumn_BC", "Concrete": "T_SubConcrete_BC", "Tunnel": "T_SubTunnel_BC",
        "Train": "T_SubTrain_BC", "Props": "T_SubProps_BC", "Glow": "T_SubGlow_BC",
        "Interior": "T_SubInterior_BC",
        "Escalator": "T_SubEscalator_BC",
        "FloorHero": "T_SubFloorHero_BC",
        "Props2": "T_SubProps2_BC",        # ticket machine, snack vending, news box, boxes, glass lift, name board, poster
        "Signs": "T_SubSigns_BC"}          # green exit sign (self-lit)   # the lit stage floor X -18 .. 18 (one painting, not tiled)   # escalator tread (grooves, yellow band) + brass handrail strip   # car interior painting, seen through the open doors (Unity: glow shader, low gain)
SHADE = (0.40, 0.46, 0.62)          # cel shadow tint (preview); Unity uses the theme's Shade


# ------------------------------------------------------------------ scene scaffolding
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def layer(name):
    def walk(lc):
        if lc.name == name:
            return lc
        for ch in lc.children:
            r = walk(ch)
            if r:
                return r
    return walk(bpy.context.view_layer.layer_collection)


def clear_collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        return
    for ob in list(c.objects):
        bpy.data.objects.remove(ob, do_unlink=True)


def material(name, tex):
    m = bpy.data.materials.get("MAT_Sub_" + name) or bpy.data.materials.new("MAT_Sub_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    img_node = nt.nodes.new("ShaderNodeTexImage")
    path = f"{TEXDIR}/{tex}.png"
    img = bpy.data.images.get(tex + ".png")
    if img is None and os.path.exists(path):
        img = bpy.data.images.load(path)
    elif img is not None:
        img.filepath = path
        img.reload()
    img_node.image = img
    img_node.interpolation = "Linear"
    if name in ("Glow", "Interior", "Signs"):
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 2.5 if name == "Glow" else 1.0
        nt.links.new(img_node.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        return m
    # preview cel: diffuse light -> two tones -> times the painting, shown as emission
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (*SHADE, 1)
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(img_node.outputs["Color"], mul.inputs[6])
    nt.links.new(ramp.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------ assets
def a_floor():
    """Platform floor between the two edge strips, X -40 .. 40: one painted 18 m tile, continuous through the
    battle area (the battle area is this floor, nothing marks it)."""
    m = K.Mesh("SM_PlatformFloor")
    y0, y1 = NEAR_EDGE + STRIP, FAR_EDGE - STRIP
    # the stage: one painting over X -18 .. 18 (lit middle, darker grimy rim, cracks, scuffs; user 2026-11-28
    # "여기는 지하철 전투씬이다"), the plain floor beyond toned to its rim (fit_textures.py)
    hx = 18.0
    m.face([(-hx, y0, 0), (hx, y0, 0), (hx, y1, 0), (-hx, y1, 0)], "FloorHero",
           ("lin", -hx, y0, 2 * hx, y1 - y0, (0, 0, 1, 1)))
    for xa, xb in ((-PX, -hx), (hx, PX)):
        m.face([(xa, y0, 0), (xb, y0, 0), (xb, y1, 0), (xa, y1, 0)], "Floor", ("tile", 18.0, 18.0))
    return m


def a_edge():
    """Platform edge, built for the far side (edge line at local y 0, platform towards -Y): top strip (tactile,
    white line, lip), the drop face down to the rail bed, a small lip overhang. The near edge is the same mesh,
    yaw 180."""
    m = K.Mesh("SM_PlatformEdge")
    tile = 3.84
    xs = [-PX, PX]
    for xa, xb in zip(xs, xs[1:]):
        # top: v .95 at the inner side .. .5 at the edge  ->  lin window over y -STRIP .. 0
        top = [(xa, -STRIP, 0), (xb, -STRIP, 0), (xb, 0, 0), (xa, 0, 0)]
        uvs = []
        for x, y, _ in top:
            uvs.append((x / tile, 0.95 - 0.45 * (y + STRIP) / STRIP))
        m.face(top, "Edge", ("uvs", uvs))
        face = [(xb, 0, RAIL_Z), (xa, 0, RAIL_Z), (xa, 0, 0), (xb, 0, 0)]
        # face (facing +Y): v 0 .. .5 over Z -1.1 .. 0
        uvs = [(-x / tile, 0.5 * (z - RAIL_Z) / -RAIL_Z) for x, _, z in face]
        m.face(face, "Edge", ("uvs", uvs))
    return m


def a_trackbed():
    """Rail bed with sleepers (painted) and two real rails, X -75 .. 75, for the far track (local y 0 = rail
    centreline, platform side at -y). The near track uses it at yaw 180."""
    m = K.Mesh("SM_TrackBed")
    w = 3.4
    y0 = -(0.484 * w)
    xs = [-TUN, TUN]
    for xa, xb in zip(xs, xs[1:]):
        q = [(xa, y0, 0), (xb, y0, 0), (xb, y0 + w, 0), (xa, y0 + w, 0)]
        uvs = [(x / 5.1, (y - y0) / w) for x, y, _ in q]
        m.face(q, "Track", ("uvs", uvs))
        for ry in (y0 + 0.328 * w, y0 + 0.64 * w):
            m.box((xb - xa, 0.08, 0.16), ((xa + xb) / 2, ry, 0), "Track",
                  {"top": ("pt", 0.3, 1 - 0.36), "all": ("pt", 0.3, 1 - 0.375)}, skip=("bottom",))
    return m


def a_wall(name="SM_SideWall", top=WALL_TOP):
    """Long side wall, inner face at local y 0 facing -Y, Z -1.1 .. top, X -40 .. 40. The far wall is full height;
    the near wall (yaw 180) is cut down to 2 m so the battle camera looks over it (cutaway)."""
    m = K.Mesh(name)
    tile_u, h = 13.65, WALL_TOP - RAIL_Z
    WALL = top
    xs = [-PX, PX]
    for xa, xb in zip(xs, xs[1:]):
        q = [(xa, 0, RAIL_Z), (xb, 0, RAIL_Z), (xb, 0, WALL), (xa, 0, WALL)]
        uvs = [(x / tile_u, (z - RAIL_Z) / h) for x, _, z in q]
        m.face(q, "Wall", ("uvs", uvs))
        if WALL < WALL_TOP:   # cut top: dark, so the bottom of the battle frame stays a dark band
            q = [(xa, 0, WALL), (xb, 0, WALL), (xb, .4, WALL), (xa, .4, WALL)]
            m.face(q, "Tunnel", ("tile", 4.0, 4.0))
    return m


def a_column():
    m = K.Mesh("SM_Column")
    s, h = 1.2, 7.5
    m.box((s, s, h), (0, 0, 0), "Column", {"side": ("fit", (0, 0, 1, 1)), "top": ("pt", .5, .95)}, skip=("bottom",))
    # an orange-banded cap ring where the vault would spring (cinematic shots)
    m.box((s + .16, s + .16, .25), (0, 0, h - .25), "Column", {"side": ("fit", (0, .84, 1, .9)), "all": ("pt", .5, .95)})
    m.box((s + .12, s + .12, .25), (0, 0, 0), "Column", {"side": ("fit", (0, 0.01, 1, 0.07)), "all": ("pt", .5, 0.03)},
          skip=("bottom",))
    return m


# T_SubEscalator_BC (escalator.png): tread v .287 .. 1 (yellow nose band at the bottom, v .287 .. .385),
# brass handrail strip v .111 .. .175, dark grey elsewhere
ESC_TREAD = (0.0, 0.29, 1.0, 1.0)
ESC_YELLOW = ("pt", 0.5, 0.33)
ESC_BRASS = (0.02, 0.115, 0.98, 0.17)
ESC_DARK = ("pt", 0.5, 0.04)


def _tube(m, p0, p1, r, rect, segs=8):
    """Brass tube from p0 to p1 (a cylinder turned onto the segment)."""
    a, b = Vector(p0), Vector(p1)
    d = b - a
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    m.cyl(r, d.length, loc=tuple(a), segs=segs, mat="Escalator", side_rect=rect, cap=("pt", .5, .14), rot=tuple(rot))


def a_stairs():
    """Stairs + escalator up to the concourse, rising toward -X from local x 0 (the foot) to x -12 at Z 6.
    Local y: stairs 0.1 .. 2.2, escalator -2.2 .. -0.1, balustrade walls between and outside.
    Stairs: concrete steps with yellow nosing, a brass centre rail on posts and a brass rail on the outer wall.
    Escalator: metal steps with the painted grooved tread (yellow nose band), comb plate at the foot, black rubber
    handrails on its balustrades."""
    m = K.Mesh("SM_StairBlock")
    n, rise, run = 40, 0.15, 0.3
    conc = ("tile", 3.0, 3.0)
    L, H = n * run, n * rise
    for i in range(n):
        x1 = -i * run
        m.box((run, 2.1, (i + 1) * rise), (x1 - run / 2, 1.15, 0), "Concrete",
              {"top": conc, "front": conc, "right": ("tile", 3.0, 3.0)}, skip=("bottom", "left", "back"))
        # yellow nosing on the step edge
        m.box((.06, 2.1, .03), (x1 - .03, 1.15, (i + 1) * rise), "Escalator", {"all": ESC_YELLOW}, skip=("bottom",))
        # escalator step: riser + grooved tread
        y0, y1, zt = -2.2, -0.2, (i + 1) * rise + .02
        xa, xb = x1 - run, x1
        m.face([(xb, y0, zt - rise), (xb, y1, zt - rise), (xb, y1, zt), (xb, y0, zt)], "Escalator", ESC_DARK)
        tread = [(xa, y0, zt), (xb, y0, zt), (xb, y1, zt), (xa, y1, zt)]
        uvs = [K.rect_uv(ESC_TREAD, (y - y0) / (y1 - y0), (xb - x) / run) for x, y, _ in tread]
        m.face(tread, "Escalator", ("uvs", uvs))
    # escalator comb plate / landing at the foot
    m.box((.9, 2.0, .04), (.45, -1.2, 0), "Escalator", {"top": ("fit", sub(ESC_TREAD, 0, .15, 1, 1)), "all": ESC_DARK},
          skip=("bottom",))
    # balustrades: parallelogram walls 1.05 m above the step line
    top0, top1 = (0.6, 1.05), (-L, H + 1.05)
    for yc in (-2.3, -0.1, 2.3):
        poly = [(0.6, 0.0), top0, top1, (-L, H - 0.9), (-0.3, 0.0)]
        side = ("fit", REG["escal"]) if yc < 0 else ("fit", sub(REG["pconc"], 0, 0, 1, .4))
        m.prism(poly, yc - 0.1, yc + 0.1, "Props", side, ("pt", *K.rect_uv(REG["escal"], .5, .95)))
    # escalator handrails: black rubber on the two escalator balustrades
    rub = ("pt", *K.rect_uv(REG["escal"], .5, .97))
    for yc in (-2.3, -0.1):
        p0 = Vector((top0[0] + .1, yc - .03, top0[1]))
        p1 = Vector((top1[0], yc - .03, top1[1]))
        d = (p1 - p0)
        ang = math.atan2(d.z, -d.x)
        m.box((d.length, .14, .09), tuple((p0 + p1) / 2 - Vector((0, 0, .0))), "Props", {"all": rub},
              rot=(0, ang, 0), base=False)
    # brass rails: on the outer stair wall, and down the middle of the stairs on posts
    _tube(m, (top0[0], 2.3, top0[1] + .06), (top1[0], 2.3, top1[1] + .06), .045, ESC_BRASS)
    slope = H / L
    xs = [0.2 - k * 1.5 for k in range(9)]
    _tube(m, (0.35, 1.15, 0.95), (-L + .1, 1.15, (L - .1) * slope + rise + 0.95), .04, ESC_BRASS)
    for x in xs:
        if x < -L + .3:
            continue
        zs = max(0.0, (-x) * slope) + rise if x < 0 else 0.0
        zr = (-x) * slope + rise + 0.95 if x < 0 else 0.95
        _tube(m, (x, 1.15, zs), (x, 1.15, zr), .03, ESC_BRASS, segs=6)
    return m


def a_lift():
    m = K.Mesh("SM_LiftShaft")
    s, h = 2.0, 6.5
    frame = {"all": ("pt", *K.rect_uv(REG["pconc"], .3, .3))}
    for x in (-s / 2, s / 2):
        for y in (-s / 2, s / 2):
            m.box((.14, .14, h), (x, y, 0), "Props", frame)
    for z in (0, 2.3, h - .14):
        m.box((s, s, .14), (0, 0, z), "Props", frame)
    # glass panes: the painted glass-lift panel (steel frame, pale glass, reflection streaks; final polish, as in the
    # concept)
    win = REG["glass"]
    for side, cos in (("front", [(-s / 2, -s / 2, .14), (s / 2, -s / 2, .14), (s / 2, -s / 2, h), (-s / 2, -s / 2, h)]),
                      ("left", [(-s / 2, s / 2, .14), (-s / 2, -s / 2, .14), (-s / 2, -s / 2, h), (-s / 2, s / 2, h)]),
                      ("right", [(s / 2, -s / 2, .14), (s / 2, s / 2, .14), (s / 2, s / 2, h), (s / 2, -s / 2, h)]),
                      ("back", [(s / 2, s / 2, .14), (-s / 2, s / 2, .14), (-s / 2, s / 2, h), (s / 2, s / 2, h)])):
        m.face(cos, "Props2", ("fit", win))
    # lift doors (steel) on the front
    m.box((1.1, .05, 2.1), (0, -s / 2 - .03, .14), "Props", {"front": ("fit", sub(REG["escal"], .1, .1, .9, .6)),
                                                              "all": ("pt", *K.rect_uv(REG["escal"], .5, .3))})
    return m


def a_vending():
    m = K.Mesh("SM_VendingMachine")
    body = sub(REG["vend"], 0.0, 0.0, 0.03, 1.0)
    m.box((1.0, .8, 1.9), (0, 0, 0), "Props", {"front": ("fit", REG["vend"]), "all": ("fit", body)}, skip=("bottom",))
    m.socket("Vend", (0, -.9, 1.3))
    return m


def a_bench():
    m = K.Mesh("SM_Bench")
    slats = REG["bench"]
    frame = ("pt", *K.rect_uv(REG["bench"], .5, .985))
    m.box((1.8, .45, .06), (0, 0, .42), "Props", {"top": ("fit", slats), "all": frame})
    m.box((1.8, .06, .45), (0, .24, .5), "Props", {"front": ("fit", slats), "all": frame}, rot=(math.radians(-10), 0, 0))
    for x in (-.75, .75):
        m.box((.08, .45, .42), (x, 0, 0), "Props", {"all": frame})
    return m


def a_bin():
    m = K.Mesh("SM_TrashBin")
    m.cyl(.28, .9, segs=10, mat="Props", side_rect=REG["bin"], cap=("pt", *K.rect_uv(REG["bin"], .5, .92)))
    return m


def a_wetsign():
    m = K.Mesh("SM_WetSign")
    h, w, t = .62, .36, math.radians(14)
    for s in (-1, 1):
        R = Euler((s * t, 0, 0)).to_matrix().to_4x4()
        cos = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)]
        if s > 0:
            cos = [(w / 2, 0, 0), (-w / 2, 0, 0), (-w / 2, 0, h), (w / 2, 0, h)]
        y = -s * math.sin(t) * h / 2 * 0
        M = Matrix.Translation((0, s * -.0, 0)) @ R
        m.face(cos, "Props", ("fit", REG["wet"]), M)
        back = list(reversed(cos))
        m.face(back, "Props", ("fit", REG["wet"]), M)
    return m


def a_cone():
    m = K.Mesh("SM_Cone")
    orange = sub(REG["vend"], 0.0, 0.3, 0.03, 0.5)
    m.box((.36, .36, .04), (0, 0, 0), "Props", {"all": ("fit", orange)})
    m.cyl(.15, .5, loc=(0, 0, .04), segs=8, r_top=.03, mat="Props", side_rect=orange, caps=(False, True))
    m.cyl(.105, .1, loc=(0, 0, .2), segs=8, r_top=.085, mat="Wall", side_rect=(.1, .5, .4, .55), caps=(False, False))
    return m


def a_hanging(name, rect, w, h, z0, rod_top=6.5, double=True):
    """Board hanging from two rods (front -Y painted, back the same painting)."""
    m = K.Mesh(name)
    frame = ("pt", *K.rect_uv(REG["pconc"], .2, .2))
    m.box((w, .12, h), (0, 0, z0), "Props2" if rect == REG["name2"] else "Props", {"front": ("fit", rect), "back": ("fit", rect) if double else frame,
                                               "all": frame})
    for x in (-w * .35, w * .35):
        m.box((.04, .04, rod_top - z0 - h), (x, 0, z0 + h), "Props", {"all": frame}, skip=("bottom", "top"))
    return m


def a_clock():
    m = K.Mesh("SM_Clock")
    z = 3.0
    face = REG["clock"]
    m.box((.9, .14, .9), (0, 0, z), "Props", {"front": ("fit", face), "back": ("fit", face),
                                               "all": ("pt", *K.rect_uv(face, .03, .5))})
    m.box((.04, .04, 6.5 - z - .9), (0, 0, z + .9), "Props", {"all": ("pt", *K.rect_uv(face, .03, .5))},
          skip=("bottom", "top"))
    return m


def a_fixture(name="SM_FluoFixture", broken=False):
    """Hanging fluorescent fixture: a grey housing and an exposed tube (glow), rods to the vault.
    broken: the right rod has snapped and the fixture hangs 28 deg down from the left one (it flickers in Unity)."""
    m = K.Mesh(name)
    z = 4.2
    grey = ("pt", *K.rect_uv(REG["pconc"], .6, .6))
    M = None
    if broken:
        piv = Vector((-.6, 0, z + .14))
        M = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(28), 4, "Y") @ Matrix.Translation(-piv)
    def part(size, loc, mat, uv, skip=()):
        if M is None:
            m.box(size, loc, mat, uv, skip=skip)
        else:
            k = K.Mesh("_tmp")
            k.box(size, loc, mat, uv, skip=skip)
            for f in k.bm.faces:
                m.face([M @ v.co for v in f.verts], mat, ("uvs", [tuple(l[k.uv].uv) for l in f.loops]))
            k.bm.free()
    part((1.6, .32, .14), (0, 0, z), "Props", {"all": grey})
    part((1.5, .12, .08), (0, 0, z - .08), "Glow", {"all": glow_pt("fluo")})
    for x in ((-.6,) if broken else (-.6, .6)):
        m.box((.03, .03, 7.0 - z), (x, 0, z + .14), "Props", {"all": grey}, skip=("bottom", "top"))
    if broken:   # the snapped rod stub
        m.box((.03, .03, .5), (.6, 0, 6.5), "Props", {"all": grey}, skip=("bottom", "top"))
    m.socket("Fluo", tuple(M @ Vector((0, 0, z - .3))) if M else (0, 0, z - .3))
    return m


def a_cone_fallen():
    """A knocked-over cone lying on its side (axis along -Y)."""
    m = K.Mesh("SM_ConeFallen")
    orange = sub(REG["vend"], 0.0, 0.3, 0.03, 0.5)
    m.cyl(.15, .5, loc=(0, .25, .15), segs=8, r_top=.03, mat="Props", side_rect=orange, caps=(True, True),
          rot=(math.radians(90), 0, 0))
    m.cyl(.105, .1, loc=(0, .05, .15), segs=8, r_top=.085, mat="Wall", side_rect=(.1, .5, .4, .55), caps=(False, False),
          rot=(math.radians(90), 0, 0))
    m.box((.36, .04, .36), (0, .27, -.03), "Props", {"all": ("fit", orange)}, rot=(0, 0, 0))
    return m


def a_rubble():
    """A small heap of concrete chunks knocked off a column corner (fight damage at the edge of the stage)."""
    import random
    rnd = random.Random(7)
    m = K.Mesh("SM_Rubble")
    conc = ("tile", 1.5, 1.5)
    for i in range(7):
        sz = (rnd.uniform(.18, .42), rnd.uniform(.16, .38), rnd.uniform(.10, .24))
        loc = (rnd.uniform(-.55, .55), rnd.uniform(-.4, .4), -.02)
        rot = (rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), rnd.uniform(0, math.pi))
        m.box(sz, loc, "Concrete", {"all": conc}, rot=rot, skip=("bottom",))
    for i in range(10):     # grit
        loc = (rnd.uniform(-1.0, 1.0), rnd.uniform(-.8, .8), 0)
        m.box((.06, .06, .04), loc, "Concrete", {"all": conc}, rot=(0, 0, rnd.uniform(0, 3)), skip=("bottom",))
    return m


def a_wallbox(name, rect, w, h, d, z0):
    m = K.Mesh(name)
    m.box((w, d, h), (0, 0, z0), "Props", {"front": ("fit", rect), "all": ("fit", sub(rect, 0, 0, .04, 1))},
          skip=("back",))
    return m


def a_mappanel():
    """Line map on a free-standing frame (the far wall is mostly behind the train)."""
    m = K.Mesh("SM_LineMap")
    frame = ("pt", *K.rect_uv(REG["pconc"], .25, .25))
    m.box((1.8, .1, 1.2), (0, 0, 1.0), "Props", {"front": ("fit", REG["map"]), "back": ("fit", REG["map"]), "all": frame})
    for x in (-.8, .8):
        m.box((.08, .08, 1.0), (x, 0, 0), "Props", {"all": frame}, skip=("bottom",))
    return m


def a_signal(name="SM_Signal", green=False):
    m = K.Mesh(name)
    m.box((.45, .2, 1.1), (0, 0, 1.2), "Props", {"front": ("fit", REG["signal"]),
                                                  "all": ("pt", *K.rect_uv(REG["signal"], .05, .5))})
    m.box((.08, .08, 1.2), (0, .05, 0), "Props", {"all": ("pt", *K.rect_uv(REG["signal"], .05, .5))})
    # the lit lamp (glow) over the painted one
    z = 1.2 + (.2 if green else .78) * 1.1
    m.box((.17, .03, .17), (0, -.115, z - .085), "Glow", {"all": glow_pt("green" if green else "red")})
    m.socket("SignalGreen" if green else "Signal", (0, -.4, z))
    return m


def a_catenary():
    """Overhead contact wire + messenger wire over the far track (local y 0), X -75 .. 75, droppers every 7.5 m."""
    m = K.Mesh("SM_Catenary")
    dark = ("pt", *K.rect_uv(REG["under"], .5, .5))
    m.box((2 * TUN, .04, .04), (0, 0, 3.4), "Train", {"all": dark}, skip=("left", "right"))
    m.box((2 * TUN, .04, .04), (0, 0, 4.1), "Train", {"all": dark}, skip=("left", "right"))
    x = -TUN
    while x <= TUN:
        m.box((.03, .03, .66), (x, 0, 3.44), "Train", {"all": dark}, skip=("top", "bottom"))
        x += 7.5
    return m


def a_endwall():
    """Station end wall at the tunnel mouths (built for X +40, facing -X toward the platform): full height above
    the platform, two arched openings over the tracks (Y around FAR_TRACK and NEAR_TRACK)."""
    m = K.Mesh("SM_EndWall")
    conc = ("tile", 4.0, 4.0)
    t = 0.6
    # opening profile in (y, z): arch over each trench
    def arch(y0, y1, spring=3.6, segs=8):
        r = (y1 - y0) / 2
        yc = (y0 + y1) / 2
        pts = [(y0, RAIL_Z), (y0, spring)]
        for i in range(1, segs):
            a = math.pi - math.pi * i / segs
            pts.append((yc + r * math.cos(a), spring + r * math.sin(a)))
        pts += [(y1, spring), (y1, RAIL_Z)]
        return pts
    # wall pieces: solid between and above the openings, built as slabs (x from 0 to t)
    def slab(y0, y1, z0, z1):
        m.box((t, y1 - y0, z1 - z0), (t / 2, (y0 + y1) / 2, z0), "Concrete", {"all": conc})
    # above the platform end: the face toward the platform in station tiles (orange band), the rest concrete
    m.box((t, FAR_EDGE - NEAR_EDGE, WALL_TOP - RAIL_Z), (t / 2, (NEAR_EDGE + FAR_EDGE) / 2, RAIL_Z), {"left": "Wall", "all": "Concrete"},
          {"left": ("lin", 0, RAIL_Z, 13.65, WALL_TOP - RAIL_Z, (0, 0, 1, 1)), "all": conc})
    for (y0, y1) in ((FAR_EDGE, FAR_WALL), (NEAR_WALL, NEAR_EDGE)):
        pts = arch(y0, y1)
        # spandrel above the arch: polygon between the arch and the wall top, extruded along x
        poly = [(y0, WALL_TOP)] + [(y, z) for y, z in pts[1:-1]] + [(y1, WALL_TOP)]
        poly = list(reversed(poly))
        for i in range(len(poly) - 1):
            (ya, za), (yb, zb) = poly[i], poly[i + 1]
            # quad face toward -X (x = 0) between the arch segment and the top
            m.face([(0, ya, za), (0, yb, zb), (0, yb, WALL_TOP), (0, ya, WALL_TOP)][::-1] if ya > yb else
                   [(0, ya, za), (0, yb, zb), (0, yb, WALL_TOP), (0, ya, WALL_TOP)], "Concrete", conc)
        # arch reveal (soffit) through the wall thickness
        for i in range(1, len(pts) - 2):
            (ya, za), (yb, zb) = pts[i], pts[i + 1]
            m.face([(0, ya, za), (t, ya, za), (t, yb, zb), (0, yb, zb)], "Concrete", conc)
    return m


def a_tunnel():
    """Tunnel tube from the station end (local x 0) out to x 35, over one track (local y 0 = rail centreline);
    inner faces only. Built for the right tunnel; the left one is yaw 180."""
    m = K.Mesh("SM_Tunnel")
    L = TUN - PX
    y0, y1 = -(0.484 * 3.4) - 0.1, 0.516 * 3.4 + 0.1
    spring = 3.6
    r = (y1 - y0) / 2
    yc = (y0 + y1) / 2
    prof = [(y0, RAIL_Z), (y0, spring)]
    for i in range(1, 8):
        a = math.pi - math.pi * i / 8
        prof.append((yc + r * math.cos(a), spring + r * math.sin(a)))
    prof += [(y1, spring), (y1, RAIL_Z)]
    for i in range(len(prof) - 1):
        (ya, za), (yb, zb) = prof[i], prof[i + 1]
        for xa in range(0, int(L), 7):
            xb = min(xa + 7, L)
            q = [(xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)]
            uvs = [(x / 12.0, (z - RAIL_Z) / 6.0 if abs(yb - ya) < .2 else (y - y0) / 6.0 + .3) for x, y, z in q]
            m.face(q, "Tunnel", ("uvs", uvs))
    # far end cap (dark)
    m.face([(L, y1, RAIL_Z), (L, y0, RAIL_Z), (L, y0, spring + r), (L, y1, spring + r)], "Tunnel", ("pt", .5, .1))
    return m


def a_vault():
    """Barrel vault and ribs over the station box (cinematic only: the battle camera looks through the cut)."""
    m = K.Mesh("SM_Vault")
    y0, y1, z0, rise = NEAR_WALL - .4, FAR_WALL + .4, WALL_TOP, 2.2
    segs = 10
    conc = ("tile", 5.0, 5.0)
    prof = []
    for i in range(segs + 1):
        t = i / segs
        prof.append((y0 + (y1 - y0) * t, z0 + rise * math.sin(math.pi * t)))
    for xa in range(int(-PX), int(PX), 10):
        xb = xa + 10
        for i in range(segs):
            (ya, za), (yb, zb) = prof[i], prof[i + 1]
            m.face([(xa, yb, zb), (xb, yb, zb), (xb, ya, za), (xa, ya, za)], "Concrete", conc)
    x = -PX + 6
    while x < PX:
        for i in range(segs):
            (ya, za), (yb, zb) = prof[i], prof[i + 1]
            m.box((.5, abs(yb - ya), .35), (x, (ya + yb) / 2, (za + zb) / 2 - .35), "Column",
                  {"all": ("fit", (0, .84, 1, .9))})
        x += 12
    return m


def a_ground():
    """The world's ground beyond the station box: rock at rail-bed level out to the 100 x 100 m edge."""
    m = K.Mesh("SM_WorldGround")
    m.face([(-50, -50, RAIL_Z - .05), (50, -50, RAIL_Z - .05), (50, 50, RAIL_Z - .05), (-50, 50, RAIL_Z - .05)],
           "Tunnel", ("tile", 12.0, 12.0))
    return m


def a_platform_end():
    """Platform body end faces at X +-40 (the platform drops to the rail bed): built for +40, facing +X."""
    m = K.Mesh("SM_PlatformEnd")
    m.face([(0, NEAR_EDGE, RAIL_Z), (0, FAR_EDGE, RAIL_Z), (0, FAR_EDGE, 0), (0, NEAR_EDGE, 0)][::-1], "Edge",
           ("lin", NEAR_EDGE, RAIL_Z, 3.84, -RAIL_Z, (0, 0, 1, .5)))
    return m


def a_paper():
    m = K.Mesh("SM_Newspaper")
    R = sub(REG["news"], .2, .25, .6, .5)     # the grey folded papers inside the news box painting
    w, d = .24, .18     # final polish: smaller and grey (white sheets read as UI icons)
    m.face([(-w, -d, .01), (w, -d, .01), (w, d, .01), (-w, d, .01)], "Props2", ("fit", R))
    m.face([(-w, d, .008), (w, d, .008), (w, -d, .008), (-w, -d, .008)], "Props2", ("fit", R))
    return m


def a_boxmachine(name, rect, size, socket=None, glow_front=False):
    """Machine / box: painted front (-Y), sides from the painting's edge strip."""
    m = K.Mesh(name)
    body = sub(rect, 0.0, 0.0, 0.03, 1.0)
    m.box(size, (0, 0, 0), "Props2", {"front": ("fit", rect), "all": ("fit", body)}, skip=("bottom",))
    if socket:
        m.socket(socket, (0, -size[1] / 2 - .5, size[2] * .7))
    return m


def a_newsbox():
    m = K.Mesh("SM_NewsBox")
    R = REG["news"]
    body = ("fit", sub(R, 0.0, 0.0, 0.04, 1.0))
    m.box((.62, .48, .95), (0, 0, 0), "Props2", {"front": ("fit", sub(R, 0, 0, 1, .8)), "all": body}, skip=("bottom",))
    # slanted lid
    m.box((.66, .56, .08), (0, .02, .95), "Props2", {"top": ("fit", sub(R, 0, .82, 1, 1)), "all": body},
          rot=(math.radians(-14), 0, 0))
    return m


def a_boxes():
    m = K.Mesh("SM_BoxStack")
    R = REG["boxes"]
    low, up = sub(R, 0, 0, 1, .5), sub(R, 0, .5, 1, 1)
    m.box((.9, .7, .6), (0, 0, 0), "Props2", {"top": ("fit", up), "all": ("fit", low)}, skip=("bottom",))
    m.box((.75, .6, .5), (.06, .03, .6), "Props2", {"all": ("fit", up)}, rot=(0, 0, math.radians(12)), skip=("bottom",))
    m.box((.6, .5, .45), (.85, -.1, 0), "Props2", {"all": ("fit", low)}, rot=(0, 0, math.radians(-20)), skip=("bottom",))
    return m


def a_signcolumn():
    """A station column with a line-colour direction sign mounted on its face and a blade sign sticking out
    (left of the stairs: a tall silhouette that reads from above)."""
    m = K.Mesh("SM_SignColumn")
    s, h = 1.2, 7.5
    m.box((s, s, h), (0, 0, 0), "Column", {"side": ("fit", (0, 0, 1, 1)), "top": ("pt", .5, .95)}, skip=("bottom",))
    m.box((s + .12, s + .12, .25), (0, 0, 0), "Column", {"side": ("fit", (0, 0.01, 1, 0.07)), "all": ("pt", .5, 0.03)},
          skip=("bottom",))
    board = REG["name2"]
    frame = ("pt", *K.rect_uv(REG["pconc"], .2, .2))
    m.box((1.5, .1, .8), (0, -s / 2 - .05, 2.4), "Props2", {"front": ("fit", board), "all": frame})
    # blade sign toward the battle side (+X), both faces painted
    m.box((.1, 1.3, .7), (s / 2 + .75, 0, 3.4), "Props2", {"left": ("fit", board), "right": ("fit", board), "all": frame},
          rot=(0, 0, 0))
    m.box((.8, .06, .06), (s / 2 + .4, 0, 4.1), "Props", {"all": frame})
    return m


def a_exitsign():
    m = K.Mesh("SM_ExitSign")
    frame = ("pt", *K.rect_uv(REG["pconc"], .2, .2))
    m.box((1.1, .12, .55), (0, 0, 3.0), "Signs", {"front": ("fit", (0.02, 0.02, .98, .98)),
                                                   "back": ("fit", (0.02, 0.02, .98, .98)), "all": ("pt", .5, .5)})
    for x in (-.4, .4):
        m.box((.03, .03, 6.5 - 3.55), (x, 0, 3.55), "Props", {"all": frame}, skip=("bottom", "top"))
    m.socket("Exit", (0, -.4, 2.9))
    return m


def a_poster():
    m = K.Mesh("SM_Poster")
    frame = ("pt", *K.rect_uv(REG["pconc"], .2, .2))
    m.box((1.3, .06, 1.7), (0, 0, 0), "Props2", {"front": ("fit", REG["poster"]), "all": frame}, skip=("back",))
    return m


def a_fgpillar():
    """Foreground pillar half in the near wall: a near-black silhouette at the bottom corners of the battle frame.
    Unlit (glow material, the near-black swatch): lit by the key from the camera side it read as a blue slab."""
    m = K.Mesh("SM_FgPillar")
    dark = {"all": glow_pt("dark")}
    m.box((1.5, 1.1, 5.6), (0, 0, RAIL_Z), "Glow", dark, skip=("bottom",))
    m.box((1.8, 1.3, .3), (0, 0, RAIL_Z + 5.6), "Glow", dark)
    return m


def a_fgrailing():
    """Railing on the near wall top: posts and two rails, a near-black band along the bottom edge of the battle
    frame (like the harbor's bollard-and-rope band)."""
    m = K.Mesh("SM_FgRailing")
    dark = {"all": glow_pt("dark")}
    top = NEAR_WALL_TOP
    m.box((2 * PX, .08, .08), (0, 0, top + 1.0), "Glow", dark)
    m.box((2 * PX, .06, .06), (0, 0, top + .55), "Glow", dark)
    x = -PX
    while x <= PX + .01:
        m.box((.09, .09, 1.08), (x, 0, top), "Glow", dark, skip=("bottom",))
        x += 1.6
    return m


def a_fluostrip():
    """Ceiling fluorescent row over the far track (the roof band of the battle frame), X -36 .. 36:
    3 m fixtures every 6 m on rods, each with a light socket."""
    m = K.Mesh("SM_FluoStrip")
    grey = ("pt", *K.rect_uv(REG["pconc"], .6, .6))
    z = 3.75
    x = -33.0
    while x <= 33.1:
        m.box((3.0, .34, .14), (x, 0, z), "Props", {"all": grey})
        m.box((2.9, .14, .07), (x, 0, z - .07), "Glow", {"all": glow_pt("fluo")})
        for dx in (-1.2, 1.2):
            m.box((.03, .03, 7.0 - z), (x + dx, 0, z + .14), "Props", {"all": grey}, skip=("bottom", "top"))
        m.socket("Strip", (x, 0, z - .3))
        x += 6.0
    return m


def a_cabletray():
    """Cable tray with cable bundles along the far wall above the train roof (painted tunnel trays)."""
    m = K.Mesh("SM_CableTray")
    for xa in (-PX, 0.0):
        xb = xa + PX
        q = [(xa, 0, 2.75), (xb, 0, 2.75), (xb, 0, 3.25), (xa, 0, 3.25)]
        m.face(q, "Tunnel", ("uvs", [(x / 12.0, .42 + (z - 2.75) / .5 * .2) for x, _, z in q]))
        q = [(xa, 0, 3.25), (xb, 0, 3.25), (xb, .45, 3.25), (xa, .45, 3.25)]
        m.face(q, "Tunnel", ("uvs", [(x / 12.0, .5 + y * .2) for x, y, _ in q]))
    return m


# ---- train
def bay_uv(x0):
    """lin spec mapping a body side window starting at local x0 (bay start) onto the painted bay."""
    return ("lin", x0, BODY_Z0, BAY, BODY_Z1 - BODY_Z0, REG["side"])


def a_car(name, cab=None):
    """One car, centred on its local origin, rail top at local z RAIL_Z (placed at z 0).
    -Y side has real door openings (the doors are separate meshes); +Y side is painted closed doors.
    cab: None, 'L' (cab at -X end) or 'R' (cab at +X end)."""
    m = K.Mesh(name)
    hx = CAR_LEN / 2
    x_start = -hx
    roof_z = BODY_Z1 + 0.3
    # -Y side: per bay, panels around the door opening
    for b in range(CAR_BAYS):
        bx = x_start + b * BAY
        dx0, dx1 = bx + DOOR_U[0] * BAY, bx + DOOR_U[1] * BAY
        dz0 = BODY_Z0 + DOOR_V[0] * (BODY_Z1 - BODY_Z0)
        dz1 = BODY_Z0 + DOOR_V[1] * (BODY_Z1 - BODY_Z0)
        spec = bay_uv(bx)
        y = -HALF_W
        for (xa, xb, za, zb) in ((bx, dx0, BODY_Z0, BODY_Z1), (dx1, bx + BAY, BODY_Z0, BODY_Z1),
                                 (dx0, dx1, dz1, BODY_Z1), (dx0, dx1, BODY_Z0, dz0)):
            m.face([(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)], "Train", spec)
        # door reveal: jambs + head + sill, and the lit interior box behind the opening
        inner = -HALF_W + 0.12
        for cos in ([(dx0, y, dz0), (dx0, inner, dz0), (dx0, inner, dz1), (dx0, y, dz1)],
                    [(dx1, inner, dz0), (dx1, y, dz0), (dx1, y, dz1), (dx1, inner, dz1)],
                    [(dx0, y, dz1), (dx0, inner, dz1), (dx1, inner, dz1), (dx1, y, dz1)][::-1],
                    [(dx0, inner, dz0), (dx0, y, dz0), (dx1, y, dz0), (dx1, inner, dz0)][::-1]):
            m.face(cos, "Train", ("pt", *K.rect_uv(REG["under"], .5, .5)))
        # vestibule (warm lit) seen through the open door
        vx0, vx1 = dx0 - 0.3, dx1 + 0.3
        # windings face into the vestibule (seen from the platform through the open door): the opposite car wall
        # (interior painting, centre window + seat), side walls from the painting's ends, a light strip on the ceiling
        yb = inner + 1.6
        zt = dz1 + .2
        IN = (0.0, 0.0, 1.0, 1.0)
        def iu(fu, z):
            return K.rect_uv(IN, fu, (z - dz0) / (zt - dz0))
        q = [(vx0, yb, dz0), (vx1, yb, dz0), (vx1, yb, zt), (vx0, yb, zt)]
        m.face(q, "Interior", ("uvs", [iu(.30, dz0), iu(.70, dz0), iu(.70, zt), iu(.30, zt)]))
        q = [(vx0, inner, dz0), (vx0, yb, dz0), (vx0, yb, zt), (vx0, inner, zt)]
        m.face(q, "Interior", ("uvs", [iu(.02, dz0), iu(.26, dz0), iu(.26, zt), iu(.02, zt)]))
        q = [(vx1, yb, dz0), (vx1, inner, dz0), (vx1, inner, zt), (vx1, yb, zt)]
        m.face(q, "Interior", ("uvs", [iu(.74, dz0), iu(.98, dz0), iu(.98, zt), iu(.74, zt)]))
        m.face([(vx0, inner, zt), (vx0, yb, zt), (vx1, yb, zt), (vx1, inner, zt)], "Interior",
               ("pt", .5, .985))
        # (no light socket in the car: the interior painting is self-lit, and a point light here drew round
        #  light discs on the outside of the body side)
    # +Y side: painted (doors closed)
    for b in range(CAR_BAYS):
        bx = x_start + b * BAY
        y = HALF_W
        q = [(bx + BAY, y, BODY_Z0), (bx, y, BODY_Z0), (bx, y, BODY_Z1), (bx + BAY, y, BODY_Z1)]
        # mirrored projection on +Y faces: u runs with -x; map so the bay reads the right way round
        uvs = [K.rect_uv(REG["side"], (bx + BAY - x) / BAY, (z - BODY_Z0) / (BODY_Z1 - BODY_Z0)) for x, _, z in q]
        m.face(q, "Train", ("uvs", uvs))
    # roof: chamfers + top, painted roof strip
    for xa in [x_start + i * BAY for i in range(CAR_BAYS)]:
        xb = xa + BAY
        rr = REG["roof"]
        def ru(x, fv):
            return K.rect_uv(rr, (x - xa) / BAY, fv)
        m.face([(xa, -HALF_W, BODY_Z1), (xb, -HALF_W, BODY_Z1), (xb, -1.2, roof_z), (xa, -1.2, roof_z)], "Train",
               ("uvs", [ru(xa, .02), ru(xb, .02), ru(xb, .15), ru(xa, .15)]))
        m.face([(xa, -1.2, roof_z), (xb, -1.2, roof_z), (xb, 1.2, roof_z), (xa, 1.2, roof_z)], "Train",
               ("uvs", [ru(xa, .15), ru(xb, .15), ru(xb, .85), ru(xa, .85)]))
        m.face([(xa, 1.2, roof_z), (xb, 1.2, roof_z), (xb, HALF_W, BODY_Z1), (xa, HALF_W, BODY_Z1)], "Train",
               ("uvs", [ru(xa, .85), ru(xb, .85), ru(xb, .98), ru(xa, .98)]))
    # ends
    prof = [(-HALF_W, BODY_Z0), (HALF_W, BODY_Z0), (HALF_W, BODY_Z1), (1.2, roof_z), (-1.2, roof_z), (-HALF_W, BODY_Z1)]
    for end, sx in (("L", -1), ("R", 1)):
        x = sx * hx
        cos = [(x, y, z) for y, z in prof]
        if sx < 0:
            cos = list(reversed(cos))
        if cab == end:
            # cab: the end pushed out 0.35 m with a raked windscreen; front painting
            xo = x + sx * 0.35
            fr = REG["front"]
            def fu(y, z):
                fy = (y + HALF_W) / (2 * HALF_W)
                if sx < 0:
                    fy = 1 - fy
                return K.rect_uv(fr, fy if sx > 0 else fy, (z - BODY_Z0) / (roof_z - BODY_Z0))
            front = [(xo, y, z) for y, z in prof[:3]] + [(x + sx * .05, 1.2, roof_z), (x + sx * .05, -1.2, roof_z), (xo, -HALF_W, BODY_Z1)]
            fcos = front if sx > 0 else list(reversed(front))
            m.face(fcos, "Train", ("uvs", [fu(c[1], c[2]) for c in fcos]))
            # side cheeks of the nose
            for yy in (-HALF_W, HALF_W):
                q = [(x, yy, BODY_Z0), (xo, yy, BODY_Z0), (xo, yy, BODY_Z1), (x, yy, BODY_Z1)]
                if (yy > 0) == (sx > 0):
                    q = q[::-1]
                m.face(q, "Train", ("fit", sub(REG["side"], .02, .0, .06, 1)))
            # nose roof slope
            q = [(x, -1.2, roof_z), (x + sx * .05, -1.2, roof_z), (x + sx * .05, 1.2, roof_z), (x, 1.2, roof_z)]
            m.face(q if sx > 0 else q[::-1], "Train", ("pt", *K.rect_uv(REG["roof"], .5, .5)))
            for yy, zz in ((-HALF_W, 0), (HALF_W, 0)):
                q = [(x, yy, BODY_Z1), (xo, yy, BODY_Z1), (x + sx * .05, yy * 1.2 / HALF_W, roof_z), (x, yy * 1.2 / HALF_W, roof_z)]
                if (yy > 0) == (sx > 0):
                    q = q[::-1]
                m.face(q, "Train", ("pt", *K.rect_uv(REG["roof"], .5, .5)))
            m.socket("Head", (xo + sx * .3, 0, 0.3))
            # headlights (glow discs)
            for yy in (-1.05, 1.05):
                m.box((.06, .32, .32), (xo + sx * .02, yy, 0.12), "Glow", {"all": glow_pt("head")})
        else:
            m.face(cos, "Train", ("pt", *K.rect_uv(REG["under"], .5, .6)))
    # underframe / bogies
    for xa in [x_start + i * BAY for i in range(CAR_BAYS)]:
        xb = xa + BAY
        for yy, flip in ((-1.3, False), (1.3, True)):
            q = [(xa, yy, RAIL_Z + .16), (xb, yy, RAIL_Z + .16), (xb, yy, BODY_Z0), (xa, yy, BODY_Z0)]
            uvs = [K.rect_uv(REG["under"], (c[0] - xa) / BAY, (c[2] - RAIL_Z - .16) / (BODY_Z0 - RAIL_Z - .16)) for c in q]
            if flip:
                q, uvs = q[::-1], uvs[::-1]
            m.face(q, "Train", ("uvs", uvs))
    m.face([(-hx, -HALF_W, BODY_Z0), (-hx, HALF_W, BODY_Z0), (hx, HALF_W, BODY_Z0), (hx, -HALF_W, BODY_Z0)], "Train",
           ("pt", *K.rect_uv(REG["under"], .5, .5)))
    return m


def a_door(name, half):
    """One door leaf, origin at its closed position's hinge-free centre (it slides along X).
    half 'L' = left leaf (u DOOR_U[0] .. .5), 'R' = right leaf (.5 .. DOOR_U[1])."""
    m = K.Mesh(name)
    u0, u1 = (DOOR_U[0], .5) if half == "L" else (.5, DOOR_U[1])
    w = (u1 - u0) * BAY
    dz0 = BODY_Z0 + DOOR_V[0] * (BODY_Z1 - BODY_Z0)
    dz1 = BODY_Z0 + DOOR_V[1] * (BODY_Z1 - BODY_Z0)
    R = (u0, K.rect_uv(REG["side"], 0, DOOR_V[0])[1], u1, K.rect_uv(REG["side"], 0, DOOR_V[1])[1])
    m.box((w, .05, dz1 - dz0), (0, 0, dz0), "Train", {"front": ("fit", R), "back": ("fit", R),
                                                    "all": ("pt", *K.rect_uv(REG["under"], .5, .5))})
    return m


# ------------------------------------------------------------------ layout
PLACED = []


def put(lib, x, y, z=0.0, yaw=0.0, zone="", name=None, coll_name="COL_SubWorld"):
    src = bpy.data.objects[lib]
    nm = name or f"{lib[3:]}_{sum(1 for p in PLACED if p['prefab'] == lib) + 1:02d}"
    ob = bpy.data.objects.new(nm, src.data)
    bpy.data.collections[coll_name].objects.link(ob)
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, math.radians(yaw))
    PLACED.append(dict(name=nm, prefab=lib, zone=zone, x=x, y=y, z=z, yaw=yaw))
    return ob


def train_layout():
    """4 cars standing at the far platform, cab cars at both ends; door leaves (closed) on the -Y side."""
    xs = [-1.5 * CAR_PITCH, -.5 * CAR_PITCH, .5 * CAR_PITCH, 1.5 * CAR_PITCH]
    libs = ["SM_TrainCabL", "SM_TrainCar", "SM_TrainCar", "SM_TrainCabR"]
    for i, (x, lib) in enumerate(zip(xs, libs)):
        put(lib, x, FAR_TRACK, -RAIL_Z * 0 + 0.0 + (RAIL_Z - RAIL_Z), zone="Train", name=f"Train_Car{i + 1}")
        for b in range(CAR_BAYS):
            bx = x - CAR_LEN / 2 + b * BAY
            for half, u0, u1 in (("L", DOOR_U[0], .5), ("R", .5, DOOR_U[1])):
                cx = bx + (u0 + u1) / 2 * BAY
                put("SM_TrainDoor" + half, cx, FAR_TRACK - HALF_W - .035, 0, zone="Train",
                    name=f"Train_Car{i + 1}_Door{b + 1}{half}")


def layout():
    PLACED.clear()
    clear_collection("COL_SubWorld")
    clear_collection("COL_SubCinematic")
    Z = "Ground"
    put("SM_WorldGround", 0, 0, zone=Z)
    put("SM_PlatformFloor", 0, 0, zone=Z)
    put("SM_PlatformEdge", 0, FAR_EDGE, zone=Z)
    put("SM_PlatformEdge", 0, NEAR_EDGE, yaw=180, zone=Z)
    put("SM_PlatformEnd", PX, 0, zone=Z)
    put("SM_PlatformEnd", -PX, 0, yaw=180, zone=Z)
    put("SM_TrackBed", 0, FAR_TRACK, z=RAIL_Z, zone=Z)
    put("SM_TrackBed", 0, NEAR_TRACK, z=RAIL_Z, yaw=180, zone=Z)
    put("SM_SideWall", 0, FAR_WALL, zone="Back Edge")
    put("SM_SideWallLow", 0, NEAR_WALL, yaw=180, zone="Front Edge")
    put("SM_EndWall", PX, 0, zone="Tunnels")
    put("SM_EndWall", -PX, 0, yaw=180, zone="Tunnels")
    for sx in (1, -1):
        for ty in (FAR_TRACK, NEAR_TRACK):
            put("SM_Tunnel", sx * PX, ty, z=0, yaw=0 if sx > 0 else 180, zone="Tunnels")
    put("SM_Catenary", 0, FAR_TRACK, zone="Overhead")
    # (no catenary over the near track: from the battle camera its wire and droppers drew a line along the bottom
    #  edge strip that read as a border)
    put("SM_Signal", PX - 1.2, FAR_WALL - .3, z=RAIL_Z, zone="Tunnels")
    put("SM_Signal", -PX + 1.2, NEAR_WALL + .3, z=RAIL_Z, yaw=180, zone="Tunnels")
    # columns (none inside the battle area)
    for sx in (1, -1):
        for cx in COL_X:
            for cy in (COL_Y, -COL_Y):
                put("SM_Column", sx * cx, cy, zone="Columns")
    # screen-left: stairs + escalator, lift
    put("SM_StairBlock", -14.0, 0, zone="Screen-Left Side")
    put("SM_SignColumn", -13.7, 3.7, zone="Screen-Left Side")
    put("SM_LiftShaft", -14.4, -4.6, zone="Screen-Left Side")
    put("SM_ExtinguisherBox", -17.0, COL_Y - .62, z=0, zone="Screen-Left Side")
    put("SM_PhoneBox", -17.0, -COL_Y - .62, z=0, zone="Screen-Left Side")
    # screen-right: vending, bench, bin, wet-floor sign, cones
    # top-right cluster against the column: red vending (kept), snack vending, ticket machine, bench
    put("SM_VendingMachine", 14.6, 4.4, yaw=-18, zone="Screen-Right Side")
    put("SM_VendingSnack", 15.75, 4.0, yaw=-14, zone="Screen-Right Side")
    put("SM_TicketMachine", 16.3, 2.6, yaw=-90, zone="Screen-Right Side")
    put("SM_Bench", 15.9, 0.6, yaw=-90, zone="Screen-Right Side")
    # bottom-right cluster: bin, news box, boxes, wet-floor sign, cones
    put("SM_TrashBin", 15.2, -1.5, zone="Screen-Right Side")
    put("SM_NewsBox", 16.1, -2.2, yaw=-90, zone="Screen-Right Side")
    put("SM_BoxStack", 15.9, -3.6, yaw=-80, zone="Screen-Right Side")
    put("SM_WetSign", 13.6, -3.4, yaw=-25, zone="Screen-Right Side")
    put("SM_Cone", 14.4, -4.7, zone="Screen-Right Side")
    put("SM_Cone", 13.5, -5.5, zone="Screen-Right Side")
    put("SM_ConeFallen", 14.8, -6.2, yaw=35, zone="Screen-Right Side")
    # fight damage at the edges of the stage: chunks off two column corners
    put("SM_Rubble", -16.1, -6.0, yaw=20, zone="Screen-Left Side")
    put("SM_Rubble", 16.2, 6.1, yaw=-60, zone="Screen-Right Side")
    put("SM_LineMap", 21.5, 3.0, yaw=-90, zone="Screen-Right Side")
    put("SM_ExitSign", 17.0, 8.0, zone="Overhead")   # over the far edge strip, in front of the right column
    # dark foreground: pillars half in the near wall at the bottom corners of the battle frame
    for x in (-15.0, 15.0):
        put("SM_FgPillar", x, NEAR_WALL - .2, zone="Front Edge")
    put("SM_FgRailing", 0, NEAR_WALL - .2, z=0, zone="Front Edge")
    # roof band over the train: a fluorescent row and the cable tray on the far wall
    put("SM_FluoStrip", 0, FAR_EDGE + .6, zone="Overhead")
    put("SM_CableTray", 0, FAR_WALL - .02, zone="Back Edge")
    # posters on the bare walls (far wall behind the train, end walls)
    for x in (-31.0, -22.0, -4.0, 4.0, 22.0, 31.0):
        put("SM_Poster", x, FAR_WALL - .03, z=.5, zone="Back Edge")
    for sx in (1, -1):
        for y in (-4.0, 4.0):
            put("SM_Poster", sx * (PX - .03), y, z=1.0, yaw=-90 if sx > 0 else 90, zone="Tunnels")
    # signals deep in the tunnels: green for the arriving train
    for x in (54.0, 66.0):
        put("SM_SignalGreen", x, FAR_TRACK + 1.55, z=RAIL_Z, yaw=-90, zone="Tunnels")
        put("SM_SignalGreen", -x, FAR_TRACK + 1.5, z=RAIL_Z, yaw=90, zone="Tunnels")   # the train leaves on the far track
    # hanging boards and fixtures along the far edge (outside the battle area, over the edge strip)
    put("SM_NameBoard", -6.0, 8.3, zone="Overhead")
    put("SM_Clock", 1.5, 8.3, zone="Overhead")
    put("SM_LedBoard", 7.5, 8.3, zone="Overhead")
    for x in (-21, -15, 15, 21, -33, -27, 27, 33):
        put("SM_FluoFixtureBroken" if x == 15 else "SM_FluoFixture", x, 7.4, zone="Overhead")
        put("SM_FluoFixture", x, -7.6, zone="Overhead")
    # a few newspaper sheets at the edges (lifted by the train wind in the cinematic)
    # two sheets in front of the braking-shot camera (x 9 -> -1), one by the near edge that stays
    for i, (x, y, yaw) in enumerate(((4.0, 7.8, 20), (1.5, 7.5, 70))):   # (the near-edge sheet is gone)
        put("SM_Newspaper", x, y, yaw=yaw, zone="Litter")
    train_layout()
    write_floor_layout()
    # cinematic-only geometry
    put("SM_Vault", 0, 0, zone="Cinematic Vault", coll_name="COL_SubCinematic")


def write_floor_layout():
    """Where fit_textures.py paints the decals into the stage floor (metres, Blender X/Y)."""
    doors = []
    for p in PLACED:
        if p["prefab"] == "SM_TrainDoorL":
            doors.append(round(p["x"] + (0.5 - DOOR_U[0]) * BAY / 2, 3))   # the pair's centre
    y0, y1 = NEAR_EDGE + STRIP, FAR_EDGE - STRIP
    data = dict(
        hero=dict(x0=-18.0, x1=18.0, y0=y0, y1=y1),
        doors=doors,
        boarding=dict(y=y1 - .55, w=1.1, d=1.0),
        puddles=[[13.9, -4.4, 1.9, 1.2], [12.9, -6.1, 1.1, .7], [14.6, 3.0, 1.0, .6]],
        grime=[[-13.2, 0.0, 2.4, 5.0], [-13.4, -4.6, 1.8, 2.2], [-13.5, 3.7, 1.6, 1.6], [-16.0, 7.6, 2.4, 1.2],
               [15.8, 7.4, 3.0, 1.3], [15.5, -2.5, 1.8, 3.2], [-8.0, y0 + .4, 3.5, 1.0], [6.0, y0 + .4, 3.0, .9],
               [0.0, y1 - .3, 6.0, .6]],
        seams=dict(h=[[-18.0, -2.0, -3.6], [4.0, 18.0, 3.2]], v=[[9.0, y0, -1.0]]),
    )
    with open(SRC + "/Source/floor_layout.json", "w") as f:
        json.dump(data, f, indent=1)


# ------------------------------------------------------------------ build
LIB_BUILDERS = [
    a_floor, a_edge, a_trackbed, a_wall, lambda: a_wall("SM_SideWallLow", NEAR_WALL_TOP), a_fgrailing, a_column, a_stairs, a_lift, a_vending, a_bench, a_bin, a_wetsign, a_cone,
    lambda: a_hanging("SM_NameBoard", REG["name2"], 4.0, 1.0, 2.9),
    lambda: a_hanging("SM_LedBoard", REG["led"], 2.2, .9, 3.0),
    a_clock, a_fixture, lambda: a_fixture("SM_FluoFixtureBroken", broken=True), a_cone_fallen, a_rubble,
    lambda: a_wallbox("SM_ExtinguisherBox", REG["extin"], .7, .9, .18, .6),
    lambda: a_wallbox("SM_PhoneBox", REG["phone"], .6, .7, .2, 1.0),
    a_mappanel, a_signal, lambda: a_signal("SM_SignalGreen", green=True), a_catenary,
    lambda: a_boxmachine("SM_TicketMachine", REG["ticket"], (1.0, .7, 1.8)),
    lambda: a_boxmachine("SM_VendingSnack", REG["snack"], (1.0, .8, 1.9), socket="Vend"),
    a_newsbox, a_boxes, a_signcolumn, a_exitsign, a_poster, a_fgpillar, a_fluostrip, a_cabletray, a_endwall, a_tunnel, a_vault, a_ground, a_platform_end, a_paper,
    lambda: a_car("SM_TrainCabL", cab="L"), lambda: a_car("SM_TrainCar"), lambda: a_car("SM_TrainCabR", cab="R"),
    lambda: a_door("SM_TrainDoorL", "L"), lambda: a_door("SM_TrainDoorR", "R"),
]


# user 2026-11-28 ("키워"): the right-side props read small from the battle camera -> 1.3x
PROP_SCALE = {"SM_Bench": 1.3, "SM_TrashBin": 1.3, "SM_WetSign": 1.3, "SM_Cone": 1.3, "SM_ConeFallen": 1.3}


def build_library():
    lib = coll(K.LIB)
    for ob in list(lib.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    mats = {n: material(n, t) for n, t in MATS.items()}
    made = []
    for f in LIB_BUILDERS:
        m = f()
        k = PROP_SCALE.get(m.name)
        if k:
            bmesh.ops.scale(m.bm, vec=(k, k, k), verts=m.bm.verts)
            m.sockets = [(kind, tuple(c * k for c in loc)) for kind, loc in m.sockets]
        ob = m.finish(mats)
        made.append(ob.name)
    layer(K.LIB).exclude = True
    return made


def cameras():
    hc = coll("COL_SubHelpers")
    def cam(name, loc, rot_deg, lens_fov=27.0, sensor_fit="VERTICAL"):
        c = bpy.data.objects.get(name)
        if c is None:
            c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
            hc.objects.link(c)
        c.location = loc
        c.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        c.data.sensor_fit = sensor_fit
        c.data.angle = math.radians(lens_fov)
        c.data.clip_end = 300
        return c
    bc = cam("CAM_Battle", fest_kit.battle_camera_location(), (42, 0, 0))
    bpy.context.scene.camera = bc
    cam("CAM_Shot1_Tunnel", (PX - 4.0, FAR_TRACK - 2.6, 0.9), (88, 0, -78), 40)
    cam("CAM_Shot2_Dolly", (4.0, 2.0, 1.1), (86, 0, -10), 40)
    cam("CAM_Shot4_Depart", (-28.0, 2.5, 2.2), (82, 0, -112), 36)
    # battle-area helper (hidden in renders)
    h = bpy.data.objects.get("HLP_BattleArea")
    if h is None:
        me = bpy.data.meshes.new("HLP_BattleArea")
        bm = bmesh.new()
        w, d = ARENA[0] / 2, ARENA[1] / 2
        vs = [bm.verts.new(v) for v in ((-w, -d, .02), (w, -d, .02), (w, d, .02), (-w, d, .02))]
        bm.faces.new(vs)
        bm.to_mesh(me)
        h = bpy.data.objects.new("HLP_BattleArea", me)
        hc.objects.link(h)
    h.display_type = "WIRE"
    h.hide_render = True


def preview_lights():
    """Blender preview: a cool overhead key (from the camera side, high) + the sockets as point lights."""
    lc = coll("COL_SubLights")
    for ob in list(lc.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sun = bpy.data.objects.new("LGT_Key_Sun", bpy.data.lights.new("LGT_Key_Sun", "SUN"))
    lc.objects.link(sun)
    sun.data.energy = 3.0
    sun.data.color = (0.92, 0.97, 1.0)
    sun.data.angle = math.radians(1.0)
    sun.rotation_euler = Euler((math.radians(28), math.radians(-14), math.radians(-24)))
    KIND = {"Fluo": ((0.85, 0.97, 1.0), 120, 6.0), "Vend": ((1.0, .62, .3), 80, 3.0), "Car": ((1, .86, .62), 60, 3.0),
            "Head": ((1, .93, .7), 300, 8.0), "Signal": ((1, .3, .25), 20, 2.0)}
    for ob in bpy.data.collections["COL_SubWorld"].objects:
        src = bpy.data.objects.get(next((p["prefab"] for p in PLACED if p["name"] == ob.name), ""), None)
        if not src:
            continue
        for kind, loc in src.get("sockets", []):
            col, power, rad = KIND.get(kind, KIND["Fluo"])
            L = bpy.data.objects.new(f"PRV_{kind}_{ob.name}", bpy.data.lights.new(f"PRV_{kind}", "POINT"))
            lc.objects.link(L)
            L.data.energy = power
            L.data.color = col
            L.data.shadow_soft_size = 0.1
            L.data.use_custom_distance = True
            L.data.cutoff_distance = rad
            L.location = ob.matrix_world @ Vector(loc)
    # the one light pool over the battle area
    pool = bpy.data.objects.new("PRV_Pool", bpy.data.lights.new("PRV_Pool", "SPOT"))
    lc.objects.link(pool)
    pool.data.energy = 2500
    pool.data.color = (0.9, 1.0, 0.97)
    pool.data.spot_size = math.radians(80)
    pool.data.spot_blend = 0.6
    pool.location = (0, 0, 10)


def world_settings():
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    w = sc.world or bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.03, 0.04, 0.05, 1)
    bg.inputs[1].default_value = 0.5
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    # outlines for the preview (Unity draws its own ink)
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 1.6
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("LineSet")
    ls.select_by_visibility = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_contour = True
    fs.crease_angle = math.radians(120)
    ls.linestyle.color = (0.07, 0.09, 0.13)
    ls.linestyle.thickness = 1.8


def build():
    for c in ("COL_SubWorld", "COL_SubCinematic", "COL_SubHelpers", "COL_SubLights"):
        coll(c)
    coll(K.LIB)
    for ob in ("Cube", "Light", "Camera"):
        o = bpy.data.objects.get(ob)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    made = build_library()
    layout()
    cameras()
    preview_lights()
    world_settings()
    print("library", len(made), "placed", len(PLACED))
    return made


# ------------------------------------------------------------------ export
def export():
    props_out = UNITY + "/Props"
    os.makedirs(props_out, exist_ok=True)
    lc = layer(K.LIB)
    lc.exclude = False
    lib = [ob for ob in bpy.data.collections[K.LIB].objects if ob.type == "MESH"]
    for ob in lib:
        bpy.ops.object.select_all(action="DESELECT")
        for o in [ob] + list(ob.children):
            o.hide_set(False)
            o.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(
            filepath=os.path.join(props_out, ob.name + ".fbx"), use_selection=True,
            object_types={"MESH", "EMPTY"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
            axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
            mesh_smooth_type="FACE", use_tspace=False, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False,
            path_mode="STRIP", embed_textures=False, use_custom_props=False)
    lc.exclude = True
    recs = []
    for p in PLACED:
        recs.append(dict(name=p["name"], prefab=p["prefab"], zone=p["zone"],
                         position=[-p["x"], p["z"], -p["y"]], yaw=-p["yaw"]))
    with open(UNITY + "/CartoonSubwayLayout.json", "w") as f:
        json.dump(dict(arena=dict(width=ARENA[0], depth=ARENA[1]), props=recs), f, indent=1)
    print("exported", len(lib), "meshes,", len(recs), "placements")
    return len(lib), len(recs)
