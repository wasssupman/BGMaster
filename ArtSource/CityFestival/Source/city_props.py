"""City Festival props, one SM_ mesh each, built on the festival modelling kit (fest_kit.Prop).

Phase 3 (modeling) of PRODUCTION.md. Owners: environment-artist (facades, stage, ground, sidewalk),
prop-artist (street furniture, market), vehicle-artist (food trucks, scooters, bikes).
Every prop: base centre at the origin, front toward -Y, real-world scale, palette swatches from city_palette.
TIER is the triangle budget from the brief (S 150 / M 600 / L 1500 / XL 2000); city_scene checks it.

Camera notes that drive the modelling (battle camera looks down ~44 deg from -Y):
* only faces toward -Y, up, or the sides show; the kit deletes the rest per placement yaw;
* faces pointing straight down never show, so emissive strips sit on front/side faces, not under lamps;
* vehicles are static set dressing: one mesh with a Colors + Glow slot instead of vehicle-artist's
  body/wheel/glass split (nothing spins or needs sorting) - logged in PRODUCTION.md.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "StreetFestival", "Source"))
import fest_kit  # noqa: E402
from fest_kit import catenary  # noqa: E402
from city_palette import *  # noqa: E402,F401,F403


class Prop(fest_kit.Prop):
    def __init__(self, name, seed=None):
        super().__init__(name, seed)
        self.mats = ["MAT_City_Colors", "MAT_City_Glow"]


TIER = {}


def tier(t):
    def wrap(fn):
        fn.tier = t
        return fn
    return wrap


# ------------------------------------------------------------------ ground (environment-artist)
def arena_floor():
    """29 x 12 battle floor: one face with CityPlaza (0..1 uv), flush with the road."""
    p = Prop("SM_ArenaFloor")
    bm = p.bm
    W, D = 29.0, 12.0
    f = bm.faces.new([bm.verts.new(c) for c in ((-W / 2, -D / 2, 0), (W / 2, -D / 2, 0), (W / 2, D / 2, 0), (-W / 2, D / 2, 0))])
    p.mats.append("MAT_City_Plaza")
    f.material_index = 2
    for l in f.loops:
        l[p.uv].uv = ((l.vert.co.x + W / 2) / W, (l.vert.co.y + D / 2) / D)
    return p


def street_ground():
    p = Prop("SM_StreetGround")
    bm = p.bm
    x0, x1, y0, y1, z = -36.0, 36.0, -22.0, 28.0, -0.02
    f = bm.faces.new([bm.verts.new(c) for c in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))])
    p.mats.append("MAT_City_Street")
    f.material_index = 2
    for l in f.loops:
        l[p.uv].uv = (l.vert.co.x / 8.0, l.vert.co.y / 8.0)
    return p


@tier("S")
def sidewalk_block():
    """4 m sidewalk module: raised slab, light kerb on the road side, two paving joints."""
    p = Prop("SM_SidewalkBlock")
    p.box((4.0, 3.8, 0.15), (0, 0.1, 0), sw=CONCRETE, base=True)
    p.box((4.0, 0.22, 0.17), (0, -1.9, 0), sw=CURB, base=True)
    for x in (-1.0, 1.0):
        p.card((0.03, 3.6), (x, 0.1, 0.152), sw=SLATE)
    p.card((3.9, 0.03), (0, 0.2, 0.152), sw=SLATE)
    return p


# ------------------------------------------------------------------ North: storefront block
FACADES = {
    "A": dict(floors=3, wall=BRICK, trim=STEEL_DARK, shop=BULB, sign=NEON_PINK, awning=(PINK, WHITE), blade=NEON_CYAN, roof="ac"),
    "B": dict(floors=2, wall=CONCRETE, trim=NAVY, shop=SCREEN, sign=NEON_CYAN, awning=(CYAN,), blade=None, roof="billboard"),
    "C": dict(floors=3, wall=TEAL, trim=WHITE, shop=BULB, sign=LEMON, awning=(LEMON, WHITE), blade=NEON_PINK, roof="tank"),
    "D": dict(floors=2, wall=SLATE, trim=ALU, shop=NEON_PINK, sign=NEON_PINK, awning=(VIOLET,), blade=None, roof="ac"),
}


@tier("XL")
def facade(v):
    s = FACADES[v]
    p = Prop(f"SM_Facade_{v}")
    W, D, FH = 6.4, 4.0, 3.2
    H = FH * s["floors"] + 0.4
    p.box((W, D, H), (0, D / 2, 0), sw=s["wall"], base=True)
    p.box((W + 0.12, 0.3, 0.35), (0, -0.05, H), sw=s["trim"], base=True)               # parapet
    for f in range(1, s["floors"]):
        p.box((W + 0.06, 0.14, 0.16), (0, -0.04, f * FH), sw=s["trim"], base=True)     # floor band
    # ground floor storefront: lit glass, mullions, door, frame
    p.box((W - 0.5, 0.12, 2.7), (0, -0.02, 0), sw=s["trim"], base=True)
    p.box((W * 0.62, 0.08, 2.0), (-0.55, -0.1, 0.35), sw=s["shop"], base=True, glow=True)
    for x in (-2.1, -1.0, 0.1, 1.0):
        p.box((0.07, 0.1, 2.0), (x - 0.55 + 0.55, -0.15, 0.35), sw=s["trim"], base=True)
    p.box((0.95, 0.1, 2.15), (2.25, -0.1, 0.0), sw=GLASS, base=True)                    # door
    p.box((0.06, 0.12, 0.3), (1.9, -0.16, 1.0), sw=ALU, base=True)                       # handle
    p.socket("Window", (-0.55, -0.8, 1.4))
    # sign box with neon lettering
    p.box((W * 0.78, 0.26, 0.62), (0, -0.16, 2.72), sw=STEEL_DARK, base=True)
    x = -W * 0.33
    rng = p.rng
    while x < W * 0.31:
        w = rng.uniform(0.18, 0.42)
        p.box((w, 0.04, rng.uniform(0.28, 0.42)), (x + w / 2, -0.31, 2.84), sw=s["sign"], base=True, glow=True)
        x += w + 0.08
    p.socket("Neon", (0, -0.7, 3.0))
    # awning over the storefront
    cols = s["awning"]
    if len(cols) > 1:
        p.stripes(7, (W * 0.66, 1.0, 0.05), (-0.55, -0.55, 2.45), (-14, 0, 0), list(cols))
    else:
        p.box((W * 0.66, 1.0, 0.06), (-0.55, -0.55, 2.42), rot=(-14, 0, 0), sw=cols[0])
        p.box((W * 0.66, 0.04, 0.2), (-0.55, -1.03, 2.2), sw=cols[0], base=True)
    # upper floor windows (some lit), sills, AC units
    n = 3
    for f in range(1, s["floors"]):
        for i in range(n):
            x = -W / 2 + W * (i + 0.5) / n
            z = f * FH + 0.75
            p.box((1.3, 0.12, 1.55), (x, -0.03, z), sw=s["trim"], base=True)
            lit = rng.random() < 0.45
            p.box((1.1, 0.06, 1.35), (x, -0.08, z + 0.1), sw=BULB if lit else GLASS, base=True, glow=lit)
            p.box((0.05, 0.08, 1.35), (x, -0.12, z + 0.1), sw=s["trim"], base=True)
            p.box((1.4, 0.22, 0.08), (x, -0.1, z - 0.06), sw=s["trim"], base=True)
            if rng.random() < 0.35:
                p.box((0.7, 0.45, 0.45), (x + 0.2, -0.3, z - 0.62), sw=ALU, base=True)
                p.card((0.5, 0.3), (x + 0.2, -0.531, z - 0.4), rot=(90, 0, 0), sw=STEEL)
    # vertical blade sign
    if s["blade"] is not None:
        p.box((0.14, 0.7, 2.2), (W / 2 - 0.45, -0.45, FH + 0.4), sw=STEEL_DARK, base=True)
        p.box((0.16, 0.56, 1.9), (W / 2 - 0.45, -0.45, FH + 0.55), sw=s["blade"], base=True, glow=True)
        p.socket("Neon", (W / 2 - 0.45, -1.1, FH + 1.5))
    p.cyl(0.07, H, loc=(-W / 2 + 0.2, -0.08, 0), sw=STEEL)                                  # downpipe
    # roof furniture
    top = H + 0.35
    if s["roof"] == "ac":
        p.box((1.4, 1.0, 0.8), (-1.6, 1.8, top - 0.35), sw=ALU, base=True)
        p.box((0.9, 0.9, 0.6), (1.2, 2.6, top - 0.35), sw=STEEL, base=True)
    elif s["roof"] == "tank":
        p.cyl(0.8, 1.4, loc=(1.4, 2.0, top + 0.6), sw=WOOD, segs=8)
        for dx in (-0.6, 0.6):
            p.box((0.08, 0.08, 0.95), (1.4 + dx, 2.0, top - 0.35), sw=STEEL_DARK, base=True)
        p.lathe([(0.85, 0), (0.0, 0.45)], loc=(1.4, 2.0, top + 2.0), sw=STEEL_DARK, segs=8, cap_bottom=False, smooth=False)
    elif s["roof"] == "billboard":
        for dx in (-1.6, 1.6):
            p.box((0.12, 0.12, 1.2), (dx, 1.2, top - 0.35), sw=STEEL_DARK, base=True)
        p.box((4.2, 0.2, 1.8), (0, 1.2, top + 0.8), sw=STEEL_DARK, base=True)
        p.box((3.9, 0.06, 1.55), (0, 1.07, top + 0.92), sw=SCREEN, base=True, glow=True)
        p.box((1.6, 0.04, 0.4), (-0.8, 1.03, top + 1.5), sw=NEON_PINK, base=True, glow=True)
        p.box((1.1, 0.04, 0.3), (0.9, 1.03, top + 1.1), sw=LEMON, base=True, glow=True)
    return p


@tier("XL")
def exit_arch():
    """Inflatable arch, the north landmark and the exit: puffy pillars, striped arc, glowing banner."""
    p = Prop("SM_ExitArch")
    span, top, r = 6.2, 4.6, 0.5
    for sx in (-1, 1):
        x = sx * span / 2
        p.box((1.0, 1.0, 0.35), (x, 0, 0), sw=STEEL_DARK, base=True)                     # water weight
        p.lathe([(0.55, 0.3), (0.62, 0.9), (0.55, 1.5), (0.62, 2.1), (0.55, 2.7), (0.5, 3.2)], loc=(x, 0, 0),
                sw=PINK, segs=8, cap_bottom=False, cap_top=False, sw_fn=lambda i: PINK if i % 2 else VIOLET)
    # arc: one tube along a half ellipse from pillar top to pillar top, coloured in bands
    n = 14
    pts = [(math.cos(math.pi * k / n) * span / 2, 0, top - 1.4 + math.sin(math.pi * k / n) * 1.4) for k in range(n + 1)]
    p.tube(pts, r, sw=CYAN, sides=8, sw_fn=lambda j: (CYAN, LEMON, PINK)[j % 3] if j >= 0 else CYAN)
    # banner under the arc
    p.box((4.4, 0.08, 0.8), (0, -0.25, 2.9), sw=NAVY, base=True)
    x = -1.8
    for w in (0.36, 0.3, 0.42, 0.3, 0.38, 0.46, 0.32, 0.36):
        p.box((w, 0.04, 0.42), (x + w / 2, -0.31, 3.08), sw=NEON_PINK if x < 0 else NEON_CYAN, base=True, glow=True)
        x += w + 0.08
    for sx in (-1, 1):
        p.tube([(sx * 2.2, -0.25, 3.7), (sx * 2.6, -0.2, 4.4)], 0.015, sw=STEEL_DARK, sides=3)
    p.socket("NeonPink", (-1.2, -1.0, 3.3))
    p.socket("NeonCyan", (1.2, -1.0, 3.3))
    return p


@tier("L")
def stage():
    """Pop-up stage: deck, stairs, truss towers and beam, LED wall, light cans, DJ table."""
    p = Prop("SM_Stage")
    W, D, DH = 6.0, 3.2, 1.0
    p.box((W, D, DH), (0, 0.2, 0), sw=STEEL_DARK, base=True)
    # revision 2 (QA): the wood deck went muddy orange under the blue key in Unity; stage decks are painted grey
    p.box((W + 0.05, D + 0.05, 0.06), (0, 0.2, DH - 0.06), sw=SLATE, base=True)
    p.box((W, 0.04, 0.12), (0, -1.43, DH - 0.2), sw=LEMON, base=True)                      # deck lip
    # stairs run along the deck front, rising toward stage right: 0.4 m deep, so at the placed stage they end on the
    # sidewalk edge (y 6.5) instead of reaching the arena line (revision 2, QA)
    for i in range(3):
        p.box((0.45, 0.4, DH * (i + 1) / 4), (W / 2 - 0.3 - 0.45 * (2 - i), -1.6, 0), sw=STEEL, base=True)
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.2)
        p.box((0.34, 0.34, 5.0), (x, 1.5, 0), sw=ALU, base=True)
        p.box((0.2, 0.36, 4.6), (x, 1.5, 0.2), sw=STEEL_DARK, base=True)                   # truss void
        p.box((0.36, 0.36, 0.3), (x, -1.1, DH), sw=ALU, base=True)
    p.box((W + 0.2, 0.34, 0.34), (0, 1.5, 4.8), sw=ALU, base=True)
    p.box((W + 0.2, 0.36, 0.14), (0, 1.5, 4.9), sw=STEEL_DARK, base=True)
    # LED wall with content blocks
    p.box((4.8, 0.16, 2.5), (0, 1.75, DH + 0.5), sw=STEEL_DARK, base=True)
    p.box((4.5, 0.06, 2.25), (0, 1.64, DH + 0.62), sw=SCREEN, base=True, glow=True)
    for x, z, w, h, c in ((-1.2, 2.3, 1.3, 0.5, NEON_PINK), (0.9, 2.6, 1.6, 0.4, NEON_CYAN), (0.0, 1.9, 2.6, 0.18, LEMON)):
        p.box((w, 0.03, h), (x, 1.6, z), sw=c, base=True, glow=True)
    # light cans hanging from the beam, aimed at the deck
    for i, x in enumerate((-2.2, -0.75, 0.75, 2.2)):
        p.cyl(0.13, 0.32, loc=(x, 1.25, 4.45), rot=(-35, 0, 0), sw=RUBBER, segs=6)
        p.cyl(0.11, 0.03, loc=(x, 1.08, 4.31), rot=(-35, 0, 0), sw=NEON_CYAN if i % 2 else NEON_PINK, segs=6, glow=True)
    p.socket("StagePink", (-1.5, 0.2, 3.6))
    p.socket("StageCyan", (1.5, 0.2, 3.6))
    # DJ table
    p.box((1.8, 0.7, 0.95), (0.3, -0.2, DH), sw=STEEL_DARK, base=True)
    p.box((1.7, 0.03, 0.12), (0.3, -0.56, DH + 0.7), sw=NEON_CYAN, base=True, glow=True)
    p.box((0.5, 0.35, 0.06), (0.0, -0.2, DH + 0.95), sw=STEEL, base=True)
    p.box((0.38, 0.28, 0.05), (0.75, -0.2, DH + 0.95), sw=ALU, base=True)
    return p


@tier("S")
def speaker_stack():
    p = Prop("SM_SpeakerStack")
    p.box((0.9, 0.8, 1.05), (0, 0, 0), sw=RUBBER, base=True)
    p.box((0.8, 0.7, 0.9), (0, 0.05, 1.05), sw=RUBBER, base=True)
    for z, r in ((0.5, 0.3), (1.5, 0.27)):
        p.cyl(r, 0.04, loc=(0, -0.4 if z < 1 else -0.3, z), rot=(90, 0, 0), sw=STEEL_DARK, segs=8)
    p.box((0.5, 0.04, 0.08), (0, -0.33, 1.82), sw=NEON_CYAN, base=True, glow=True)
    return p


# ------------------------------------------------------------------ vehicles (vehicle-artist)
TRUCKS = {
    "A": dict(body=PINK, stripe=WHITE, sign="cone", window=BULB, menu=NEON_CYAN),     # ice cream (rev 2: pink body,
    #      the white one vanished against the pale shopfront behind it)
    "B": dict(body=LEMON, stripe=TEAL, sign="burger", window=BULB, menu=NEON_CYAN),   # burgers
}


@tier("L")
def food_truck(v):
    s = TRUCKS[v]
    p = Prop(f"SM_FoodTruck_{v}")
    z0 = 0.45
    p.box((4.0, 2.3, 2.45), (-0.6, 0, z0), sw=s["body"], base=True, bevel=0.12)            # box body
    p.box((1.35, 2.2, 1.65), (2.05, 0, z0), sw=s["body"], base=True, bevel=0.14)            # cab
    p.box((0.08, 1.9, 0.75), (2.72, 0, z0 + 0.8), sw=GLASS, base=True)                      # windshield
    p.box((0.8, 0.06, 0.6), (2.1, -1.11, z0 + 0.85), sw=GLASS, base=True)                   # cab side window
    p.box((4.0, 0.04, 0.22), (-0.6, -1.17, z0 + 0.5), sw=s["stripe"], base=True)            # livery stripe
    p.box((0.3, 2.3, 0.25), (2.78, 0, z0 - 0.05), sw=STEEL, base=True)                      # bumper
    for y in (-0.75, 0.75):
        p.box((0.05, 0.3, 0.18), (2.75, y, z0 + 0.45), sw=BULB, base=True, glow=True)        # headlights
    for x in (-1.8, 1.9):
        p.cyl(0.42, 0.28, loc=(x, -0.9, 0.42), rot=(90, 0, 0), sw=RUBBER, segs=8)
        p.cyl(0.2, 0.03, loc=(x, -1.17, 0.42), rot=(90, 0, 0), sw=ALU, segs=6)
    # serving window, counter, awning flap, menu board
    p.box((2.3, 0.06, 1.0), (-0.7, -1.15, z0 + 1.0), sw=STEEL_DARK, base=True)
    p.box((2.1, 0.06, 0.85), (-0.7, -1.17, z0 + 1.07), sw=s["window"], base=True, glow=True)
    p.box((2.4, 0.38, 0.06), (-0.7, -1.32, z0 + 1.0), sw=ALU, base=True)
    p.box((2.5, 0.9, 0.05), (-0.7, -1.55, z0 + 2.12), rot=(-62, 0, 0), sw=s["stripe"])
    p.box((0.75, 0.04, 0.95), (1.0, -1.18, z0 + 1.0), sw=s["menu"], base=True, glow=True)
    p.socket("Window", (-0.7, -1.9, z0 + 1.5))
    # roof sign
    rz = z0 + 2.45
    if s["sign"] == "cone":
        p.lathe([(0.02, 0.0), (0.34, 0.95)], loc=(-0.6, 0, rz), sw=WOOD, segs=8, cap_bottom=False)
        p.sphere(0.4, loc=(-0.6, 0, rz + 1.2), sw=CYAN, segs=8)
        p.sphere(0.32, loc=(-0.6, 0, rz + 1.62), sw=WHITE, segs=8)
        p.sphere(0.08, loc=(-0.6, 0, rz + 1.98), sw=RED)
    else:
        p.cyl(0.62, 0.2, loc=(-0.6, 0, rz + 0.25), sw=WOOD, segs=10, r_top=0.66)
        p.cyl(0.66, 0.08, loc=(-0.6, 0, rz + 0.45), sw=LIME, segs=10)
        p.cyl(0.6, 0.16, loc=(-0.6, 0, rz + 0.53), sw=BRICK_DARK, segs=10)
        p.sphere(0.62, loc=(-0.6, 0, rz + 0.72), scale=(1, 1, 0.55), sw=WOOD, segs=10)
        for dx in (-0.3, 0.3):
            p.box((0.16, 0.16, 0.25), (-0.6 + dx, 0, rz), sw=STEEL_DARK, base=True)
    p.box((0.7, 0.5, 0.45), (-2.85, 0, z0), sw=STEEL, base=True)                            # generator
    return p


@tier("M")
def scooter_row():
    """Rev 2 (QA): at ~50 px/m 2-5 cm parts + the 3 px ink read as scribbles. Parts are now >= 8 cm, stems light
    (ALU) so they separate from the dark wheels, and the scooters stand in a painted parking bay (a readable shape)."""
    p = Prop("SM_ScooterRow")
    p.box((2.5, 1.3, 0.02), (0, -0.05, 0), sw=SLATE, base=True)                              # parking bay
    p.box((2.5, 0.06, 0.021), (0, -0.67, 0), sw=WHITE, base=True)
    for i, x in enumerate((-0.75, 0.0, 0.75)):
        c = (LIME, CYAN, LIME)[i]
        p.box((0.22, 0.95, 0.1), (x, 0, 0.12), sw=c, base=True)
        for y in (-0.42, 0.42):
            p.cyl(0.14, 0.09, loc=(x - 0.045, y, 0.14), rot=(0, 90, 0), sw=RUBBER, segs=8)
        p.tube([(x, -0.42, 0.2), (x, -0.5, 1.05)], 0.045, sw=ALU, sides=4)
        p.box((0.56, 0.08, 0.08), (x, -0.5, 1.05), sw=ALU, base=True)
        p.box((0.16, 0.04, 0.12), (x, -0.55, 0.85), sw=BULB, base=True, glow=True)
    return p


@tier("M")
def bike_rack():
    """Rev 2 (QA): solid wheels (a filled disc reads at 33 px, a 5 cm ring did not), 4.5 cm frames in bright
    colours, light rack hoops."""
    p = Prop("SM_BikeRack")
    for x in (-0.8, 0.0, 0.8):
        p.tube([(x, -0.35, 0), (x, -0.35, 0.75), (x, 0.35, 0.75), (x, 0.35, 0)], 0.045, sw=ALU, sides=4)
    for x, c in ((-0.4, RED), (0.4, CYAN)):
        for y in (-0.55, 0.55):
            p.cyl(0.33, 0.07, loc=(x - 0.035, y, 0.34), rot=(0, 90, 0), sw=RUBBER, segs=10)
            p.cyl(0.11, 0.09, loc=(x - 0.045, y, 0.34), rot=(0, 90, 0), sw=ALU, segs=6)
        p.tube([(x, -0.55, 0.34), (x, 0.0, 0.62), (x, 0.55, 0.34)], 0.045, sw=c, sides=4)
        p.tube([(x, 0.0, 0.62), (x, -0.1, 0.34), (x, -0.55, 0.34)], 0.045, sw=c, sides=4)
        p.box((0.09, 0.28, 0.07), (x, 0.0, 0.75), sw=RUBBER, base=True)
        p.box((0.5, 0.08, 0.07), (x, -0.5, 0.86), sw=ALU, base=True)
        p.tube([(x, -0.55, 0.34), (x, -0.5, 0.86)], 0.045, sw=c, sides=4)
    return p


# ------------------------------------------------------------------ street furniture (prop-artist)
@tier("S")
def street_lamp():
    p = Prop("SM_StreetLamp")
    p.cyl(0.2, 0.35, sw=STEEL_DARK, segs=6)
    p.cyl(0.09, 5.3, loc=(0, 0, 0.35), sw=STEEL_DARK, segs=6, r_top=0.06)
    p.box((0.12, 1.0, 0.1), (0, -0.45, 5.45), sw=STEEL_DARK, base=True)
    p.box((0.34, 0.62, 0.14), (0, -1.0, 5.36), sw=STEEL, base=True)
    p.box((0.3, 0.56, 0.06), (0, -1.0, 5.3), sw=BULB, base=True, glow=True)
    p.socket("Lamp", (0, -1.0, 5.0))
    with p.swaying(4.4, 1.4, 0.5, 1.0):
        p.box((0.62, 0.03, 1.25), (0.42, 0, 3.1), sw=CYAN, base=True)
        p.box((0.62, 0.035, 0.22), (0.42, 0, 3.6), sw=PINK, base=True)
    p.box((0.75, 0.05, 0.05), (0.42, 0, 4.36), sw=STEEL_DARK, base=True)
    return p


@tier("S")
def traffic_light():
    p = Prop("SM_TrafficLight")
    p.cyl(0.11, 5.0, sw=STEEL_DARK, segs=6)
    p.box((0.12, 2.6, 0.12), (0, -1.3, 4.6), sw=STEEL_DARK, base=True)
    p.box((0.36, 0.32, 1.0), (0, -2.35, 3.65), sw=NAVY, base=True)
    for i, (z, c, on) in enumerate(((4.4, RED, True), (4.12, LEMON, False), (3.84, LIME, False))):
        p.box((0.24, 0.05, 0.22), (-0.19, -2.35, z), rot=(0, 0, 90), sw=c, base=True, glow=on)
        p.box((0.05, 0.24, 0.22), (0, -2.52, z), sw=c, base=True, glow=on)
    p.box((0.3, 0.25, 0.45), (0.0, -0.18, 2.4), sw=NAVY, base=True)                          # walk signal
    p.box((0.22, 0.04, 0.32), (0.0, -0.32, 2.46), sw=NEON_PINK, base=True, glow=True)
    p.socket("NeonPink", (0, -2.8, 4.3))
    with p.swaying(4.0, 1.3, 0.5, 1.0):
        p.box((0.03, 0.6, 1.2), (0.0, -0.45, 2.8), sw=PINK, base=True)
    return p


@tier("S")
def water_barrier():
    p = Prop("SM_WaterBarrier")
    prof = [(-1.0, 0), (1.0, 0), (0.92, 0.12), (0.92, 0.62), (0.78, 0.8), (-0.78, 0.8), (-0.92, 0.62), (-0.92, 0.12)]
    p.prism([(x, z) for x, z in prof], 0.55, sw=ORANGE)
    for x in (-0.45, 0.45):
        p.box((0.5, 0.57, 0.16), (x, 0, 0.36), sw=WHITE, base=True)
    p.box((0.3, 0.12, 0.08), (0.0, 0, 0.8), sw=ORANGE, base=True)
    return p


@tier("S")
def traffic_cone():
    p = Prop("SM_TrafficCone")
    p.box((0.42, 0.42, 0.05), (0, 0, 0), sw=RUBBER, base=True)
    p.lathe([(0.17, 0.05), (0.13, 0.28), (0.09, 0.45), (0.03, 0.7)], sw=ORANGE, segs=6, cap_bottom=False,
            sw_fn=None)
    p.lathe([(0.115, 0.32), (0.1, 0.42)], sw=WHITE, segs=6, cap_bottom=False, cap_top=False, scale=(1.02, 1.02, 1))
    return p


@tier("M")
def crowd_barricade():
    p = Prop("SM_CrowdBarricade")
    W, H = 2.2, 1.05
    p.tube([(-W / 2, 0, 0.12), (-W / 2, 0, H), (W / 2, 0, H), (W / 2, 0, 0.12)], 0.03, sw=ALU, sides=4)
    p.tube([(-W / 2, 0, 0.2), (W / 2, 0, 0.2)], 0.025, sw=ALU, sides=4)
    for i in range(10):
        x = -W / 2 + W * (i + 0.5) / 10
        p.box((0.02, 0.02, H - 0.25), (x, 0, 0.2), sw=ALU, base=True)
    for x in (-W / 2 + 0.1, W / 2 - 0.1):
        p.box((0.1, 0.7, 0.05), (x, 0, 0), sw=STEEL, base=True)
        p.box((0.05, 0.05, 0.14), (x, 0, 0.0), sw=STEEL, base=True)
    p.box((1.5, 0.03, 0.45), (0, -0.04, 0.45), sw=PINK, base=True)                            # sponsor banner
    p.box((0.9, 0.035, 0.14), (0, -0.05, 0.6), sw=WHITE, base=True)
    return p


@tier("S")
def planter():
    p = Prop("SM_Planter")
    p.box((1.6, 0.8, 0.5), (0, 0, 0), sw=CONCRETE, base=True)
    p.box((1.62, 0.82, 0.06), (0, 0, 0.5), sw=CURB, base=True)
    p.flower_bush((0, 0, 0.5), r=0.34, leaf=LEAF, flowers=(PINK, LEMON, WHITE, VIOLET), n_flowers=5, sx=1.9, blobs=2)
    return p


@tier("S")
def bench():
    p = Prop("SM_Bench")
    for x in (-0.7, 0.7):
        p.box((0.12, 0.5, 0.42), (x, 0, 0), sw=CONCRETE, base=True)
    for i, y in enumerate((-0.17, 0.0, 0.17)):
        p.box((1.8, 0.14, 0.05), (0, y, 0.42), sw=WOOD, base=True)
    for z in (0.58, 0.72):
        p.box((1.8, 0.04, 0.1), (0, 0.24, z), sw=WOOD, base=True)
    for x in (-0.7, 0.7):
        p.box((0.06, 0.05, 0.4), (x, 0.25, 0.45), sw=STEEL_DARK, base=True)
    return p


@tier("S")
def aframe_sign():
    p = Prop("SM_AFrameSign")
    for s, c in ((-1, NAVY), (1, NAVY)):
        p.box((0.55, 0.04, 0.95), (0, s * 0.16, 0), rot=(s * -10, 0, 0), sw=c, base=True)
    p.box((0.42, 0.02, 0.5), (0, -0.21, 0.32), rot=(10, 0, 0), sw=RUBBER, base=True)
    for z, w, c in ((0.65, 0.3, NEON_PINK), (0.52, 0.22, NEON_CYAN), (0.42, 0.26, LEMON)):
        p.box((w, 0.02, 0.05), (0, -0.23 + (z - 0.4) * 0.17, z), rot=(10, 0, 0), sw=c, base=True, glow=True)
    return p


@tier("S")
def balloon_cluster():
    p = Prop("SM_BalloonCluster")
    p.box((0.3, 0.3, 0.12), (0, 0, 0), sw=STEEL_DARK, base=True)
    cols = (PINK, CYAN, LEMON, VIOLET, WHITE, PINK)
    with p.swaying(0.12, 2.6, 0.6, 0.0, up=True):
        # one string bundle: single 1 cm strings would be half a pixel from the battle camera
        p.tube([(0, 0, 0.12), (0, 0, 1.9)], 0.012, sw=WHITE, sides=3)
        for k, c in enumerate(cols):
            a = k * 2.4
            r = 0.12 + 0.2 * (k % 3) / 2
            x, y, z = math.cos(a) * r, math.sin(a) * r * 0.8, 2.15 + 0.32 * ((k * 5) % 3) / 2
            p.blob(0.2, loc=(x, y, z), sw=c, scale=(1, 1, 1.2), sub=1, jitter=0.02)   # 20-face balloon
    return p


@tier("M")
def bus_shelter():
    p = Prop("SM_BusShelter")
    L, D, H = 3.6, 1.5, 2.5
    for x in (-L / 2 + 0.06, L / 2 - 0.06):
        p.box((0.08, 0.08, H), (x, 0.6, 0), sw=STEEL_DARK, base=True)
        p.box((0.08, 0.08, H), (x, -0.6, 0), sw=STEEL_DARK, base=True)
    p.box((L + 0.2, D + 0.2, 0.12), (0, 0, H), sw=STEEL_DARK, base=True)
    p.box((L + 0.22, D + 0.22, 0.04), (0, 0, H + 0.12), sw=TEAL, base=True)
    p.box((L - 0.1, 0.04, 1.9), (0, 0.62, 0.35), sw=GLASS_LIGHT, base=True)                 # back glass
    p.box((0.05, 1.1, 1.9), (-L / 2 + 0.06, 0.0, 0.35), sw=STEEL_DARK, base=True)           # ad lightbox
    p.box((0.06, 1.0, 1.75), (-L / 2 + 0.04, 0.0, 0.42), sw=NEON_PINK, base=True, glow=True)
    p.box((0.06, 1.0, 1.75), (-L / 2 + 0.1, 0.0, 0.42), sw=SCREEN, base=True, glow=True)
    p.socket("NeonPink", (-L / 2 - 0.6, 0, 1.4))
    p.box((2.2, 0.4, 0.06), (0.4, 0.38, 0.45), sw=WOOD, base=True)                          # seat
    for x in (-0.5, 1.3):
        p.box((0.06, 0.3, 0.45), (x, 0.4, 0), sw=STEEL_DARK, base=True)
    p.box((0.9, 0.06, 0.28), (0.6, -0.72, H - 0.3), sw=NAVY, base=True)                     # route sign
    return p


@tier("S")
def vending_machine():
    p = Prop("SM_VendingMachine")
    p.box((1.0, 0.75, 1.85), (0, 0, 0), sw=RED, base=True)
    p.box((0.72, 0.06, 1.15), (-0.08, -0.38, 0.55), sw=BULB, base=True, glow=True)
    for z in (0.8, 1.1, 1.4):
        p.box((0.68, 0.07, 0.04), (-0.08, -0.4, z), sw=STEEL_DARK, base=True)
    p.box((0.16, 0.05, 0.5), (0.37, -0.39, 0.9), sw=STEEL_DARK, base=True)
    p.box((0.6, 0.06, 0.18), (-0.08, -0.39, 0.15), sw=RUBBER, base=True)
    p.box((0.9, 0.05, 0.2), (0, -0.39, 1.68), sw=WHITE, base=True)
    p.socket("Window", (0, -0.8, 1.2))
    return p


@tier("S")
def bins():
    p = Prop("SM_Bins")
    for x, c in ((-0.32, LEAF), (0.32, NAVY)):
        p.cyl(0.27, 0.9, loc=(x, 0, 0), sw=c, segs=8)
        p.cyl(0.3, 0.1, loc=(x, 0, 0.9), sw=STEEL_DARK, segs=8, r_top=0.24)
        p.box((0.25, 0.03, 0.16), (x, -0.27, 0.55), sw=WHITE, base=True)
    return p


@tier("M")
def canopy_tent(v):
    cols = {"A": (VIOLET, CYAN, NEON_CYAN), "B": (RED, LEMON, NEON_PINK)}[v]
    p = Prop(f"SM_CanopyTent_{v}")
    S, H = 3.0, 2.2
    for x in (-S / 2 + 0.05, S / 2 - 0.05):
        for y in (-S / 2 + 0.05, S / 2 - 0.05):
            p.box((0.06, 0.06, H), (x, y, 0), sw=ALU, base=True)
    p.lathe([(2.15, 0.0), (0.0, 0.75)], loc=(0, 0, H), rot=(0, 0, 45), sw=cols[0], segs=4, cap_bottom=False,
            smooth=False, sw_fn=lambda i: cols[i % 2])
    with p.swaying(H, 0.3, 0.5, 1.0):
        for y, rot in ((-S / 2, 0),):
            p.box((S, 0.03, 0.28), (0, y - 0.02, H - 0.28), sw=cols[0], base=True)
        p.box((S * 0.6, 0.035, 0.16), (0, -S / 2 - 0.04, H - 0.22), sw=WHITE, base=True)
    # table with goods
    p.box((2.4, 0.75, 0.75), (0, -0.9, 0), sw=WHITE, base=True)
    p.box((2.42, 0.03, 0.35), (0, -1.28, 0.4), sw=cols[1], base=True)
    rng = p.rng
    for i in range(5):
        x = -0.95 + i * 0.48
        if v == "A":
            p.box((0.3, 0.3, rng.uniform(0.1, 0.3)), (x, -0.9, 0.75), sw=(CYAN, PINK, LEMON, VIOLET, WHITE)[i], base=True)
        else:
            p.cyl(0.14, 0.12, loc=(x, -0.9, 0.75), sw=(WOOD, LEMON, RED, WOOD, LIME)[i], segs=6)
    p.box((1.0, 0.05, 0.45), (0, -S / 2 + 0.05, 1.55), sw=cols[2], base=True, glow=True)    # neon menu
    p.socket("Bulb", (0, -0.6, 1.9))
    return p


@tier("M")
def picnic_set():
    p = Prop("SM_PicnicSet")
    p.box((1.7, 0.75, 0.06), (0, 0, 0.72), sw=WOOD, base=True)
    for y in (-0.62, 0.62):
        p.box((1.7, 0.28, 0.05), (0, y, 0.43), sw=WOOD, base=True)
    for x in (-0.65, 0.65):
        p.box((0.06, 1.5, 0.06), (x, 0, 0.36), sw=STEEL_DARK, base=True)
        p.box((0.06, 0.06, 0.72), (x, 0, 0), sw=STEEL_DARK, base=True)
    # rev 2 (QA): no parasol - the sets stand in the south strip, where nothing may rise above 1.1 m
    p.box((0.42, 0.36, 0.3), (0.0, -0.95, 0), sw=CYAN, base=True)                           # cooler box
    p.box((0.44, 0.38, 0.05), (0.0, -0.95, 0.3), sw=WHITE, base=True)
    for x, y, c in ((-0.4, 0.1, RED), (0.35, -0.15, LEMON)):
        p.cyl(0.05, 0.14, loc=(x, y, 0.78), sw=c, segs=6)
    return p


@tier("S")
def litter_patch():
    """Wear cue (set-dressing): dropped flyers and paper cups around the food and the stage."""
    p = Prop("SM_LitterPatch")
    rng = p.rng
    for i in range(9):
        a, r = rng.uniform(0, 2 * math.pi), 1.1 * math.sqrt(rng.random())
        p.card((0.21, 0.15), (math.cos(a) * r, math.sin(a) * r, 0.006), rot=(0, 0, rng.uniform(0, 180)),
               sw=(PINK, CYAN, LEMON, WHITE, VIOLET)[i % 5])
    for i in range(5):
        a, r = rng.uniform(0, 2 * math.pi), 0.9 * math.sqrt(rng.random())
        p.cyl(0.04, 0.1, loc=(math.cos(a) * r, math.sin(a) * r, 0.04), rot=(90, 0, rng.uniform(0, 180)),
              sw=(WHITE, RED, WHITE, LEMON, WHITE)[i], segs=5)
    return p


# ------------------------------------------------------------------ overhead dressing
@tier("L")
def bulb_string(v, anchors, top, sag):
    """Bulb string draped over anchor xs (lamp heads), bulbs every 0.55 m, 1 light per ~7 m."""
    p = Prop(f"SM_BulbString_{v}")
    p.mats.append("MAT_City_GlowSoft")      # slot 2: bulbs are ~6 px, an ink ring would swallow them (Unity)
    x0 = anchors[0]
    n_lights = 0
    for a, b in zip(anchors, anchors[1:]):
        L = b - a
        pts = catenary(a, b, sag * L / 10, n=max(4, int(L * 1.2)), z=top)
        p.tube(pts, 0.012, sw=RUBBER, sides=3)
        n = int(L / 0.55)
        for i in range(1, n):
            t = i / n
            x = a + L * t
            z = top - sag * L / 10 * 4 * t * (1 - t)
            with p.swaying(z, 0.2, 0.6, 0.0):
                for f in p.sphere(0.065, loc=(x, 0, z - 0.1), sw=(BULB, BULB, NEON_PINK, BULB, NEON_CYAN)[i % 5], glow=True):
                    f.material_index = 2
            if i % 12 == 6:
                p.socket("Bulb", (x, 0, z - 0.2))
                n_lights += 1
    return p


@tier("M")
def bunting():
    p = Prop("SM_Bunting")
    L, sag = 32.0, 0.9
    pts = catenary(-L / 2, L / 2, sag, n=24)
    p.tube(pts, 0.01, sw=WHITE, sides=3)
    n = int(L / 0.45)
    cols = (PINK, CYAN, LEMON, VIOLET, WHITE, ORANGE)
    for i in range(1, n):
        t = i / n
        x = -L / 2 + L * t
        z = -sag * 4 * t * (1 - t)
        with p.swaying(z, 0.35, 1.0, 1.0):
            p.prism([(-0.15, 0), (0.15, 0), (0, -0.35)], 0.01, loc=(x, 0, z), sw=cols[i % len(cols)])
    return p


PROPS = {
    "SM_ArenaFloor": arena_floor,
    "SM_StreetGround": street_ground,
    "SM_SidewalkBlock": sidewalk_block,
    "SM_Facade_A": lambda: facade("A"),
    "SM_Facade_B": lambda: facade("B"),
    "SM_Facade_C": lambda: facade("C"),
    "SM_Facade_D": lambda: facade("D"),
    "SM_ExitArch": exit_arch,
    "SM_Stage": stage,
    "SM_SpeakerStack": speaker_stack,
    "SM_FoodTruck_A": lambda: food_truck("A"),
    "SM_FoodTruck_B": lambda: food_truck("B"),
    "SM_StreetLamp": street_lamp,
    "SM_TrafficLight": traffic_light,
    "SM_BalloonCluster": balloon_cluster,
    "SM_BusShelter": bus_shelter,
    "SM_VendingMachine": vending_machine,
    "SM_Bins": bins,
    "SM_BikeRack": bike_rack,
    "SM_CanopyTent_A": lambda: canopy_tent("A"),
    "SM_CanopyTent_B": lambda: canopy_tent("B"),
    "SM_ScooterRow": scooter_row,
    "SM_PicnicSet": picnic_set,
    "SM_WaterBarrier": water_barrier,
    "SM_TrafficCone": traffic_cone,
    "SM_CrowdBarricade": crowd_barricade,
    "SM_Planter": planter,
    "SM_Bench": bench,
    "SM_AFrameSign": aframe_sign,
    "SM_LitterPatch": litter_patch,
    # side strings (placed at yaw 90 on the West / East lamp pairs, south lamp -> north lamp); back string
    # strung across the storefronts. Rev 2: the old front string crossed the arena on screen.
    "SM_BulbString_A": lambda: bulb_string("A", (-6.4, 6.6), 5.3, 0.45),
    "SM_BulbString_B": lambda: bulb_string("B", (-15.4, -4.4, 4.4, 15.6), 5.3, 0.6),
    "SM_Bunting": bunting,
}
TIERS = {"SM_ArenaFloor": None, "SM_StreetGround": None, "SM_SidewalkBlock": "S", "SM_Facade_A": "XL", "SM_Facade_B": "XL",
         "SM_Facade_C": "XL", "SM_Facade_D": "XL", "SM_ExitArch": "XL", "SM_Stage": "L", "SM_SpeakerStack": "S",
         "SM_FoodTruck_A": "L", "SM_FoodTruck_B": "L", "SM_StreetLamp": "S", "SM_TrafficLight": "S",
         "SM_BalloonCluster": "S", "SM_BusShelter": "M", "SM_VendingMachine": "S", "SM_Bins": "S", "SM_BikeRack": "M",
         "SM_CanopyTent_A": "M", "SM_CanopyTent_B": "M", "SM_ScooterRow": "M", "SM_PicnicSet": "M",
         "SM_WaterBarrier": "S", "SM_TrafficCone": "S", "SM_CrowdBarricade": "M", "SM_Planter": "S", "SM_Bench": "S",
         "SM_AFrameSign": "S", "SM_LitterPatch": "S", "SM_BulbString_A": "L", "SM_BulbString_B": "L", "SM_Bunting": "M"}
BUDGET = {"S": 150, "M": 600, "L": 1500, "XL": 2000}
