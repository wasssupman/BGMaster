"""Steampunk airship dock props, one SM_ mesh each, built on the festival modelling kit (fest_kit.Prop, read-only).

G2 of PRODUCTION.md. Positions and envelopes come from steam_layout.py (G1, agreed zone map); every prop's origin
sits where the layout puts it: base centre, front toward -Y, real-world scale.
Style (PRODUCTION.md 화풍, Apricot Harbor + The Dragon Prince): big simple chunky low-poly masses, visible flat
facets, exaggerated proportions; small detail (rivets, bolts, grain) is painted in the textures, not modelled.

Materials:
  * ordinary props: MAT_Steam_Colors (palette atlas, one uv per part like City Festival) + MAT_Steam_Glow (lamps);
  * the 7 landmarks (user: "랜드마크 7개 (권장)"): their own MAT_Steam_<Name> with real UVs into the regions of
    T_Steam<Name>_BC (steam_landmarks.py), + Glow + Colors for the odd palette part. The crane base and jib share
    the Crane sheet; the boiler house and its stack share the BoilerHouse sheet.
TIER is the triangle budget (S 150 / M 600 / L 1500 / XL 2000); steam_scene.build() checks it after the cull.
"""
import math, os, sys
import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "StreetFestival", "Source"))
import fest_kit  # noqa: E402
from fest_kit import catenary  # noqa: E402
from steam_palette import *  # noqa: E402,F401,F403
from steam_landmarks import LANDMARKS, region_rect  # noqa: E402

COLORS, GLOW = "MAT_Steam_Colors", "MAT_Steam_Glow"


class Prop(fest_kit.Prop):
    """Palette prop, or a landmark prop when `landmark` names a sheet in steam_landmarks.LANDMARKS.
    In a landmark, sw="<region>" gives the part real planar UVs in that region (material slot 0);
    an int sw is a palette swatch (slot 2); glow parts use the palette through slot 1."""

    def __init__(self, name, landmark=None, seed=None, own=None):
        super().__init__(name, seed)
        self.landmark = landmark
        self.own = own                    # a prop with its own non-landmark material in slot 0 (cloud sea)
        if landmark:
            self.mats = [LANDMARKS[landmark]["mat"], GLOW, COLORS]
        elif own:
            self.mats = [own, GLOW, COLORS]
        else:
            self.mats = [COLORS, GLOW]

    def _uv(self, faces, sw):
        if isinstance(sw, str):
            self._region_uv(faces, sw)
            return
        if self.landmark or self.own:
            for f in faces:
                if f.material_index != 1:
                    f.material_index = 2
        super()._uv(faces, sw)

    def _region_uv(self, faces, region):
        idx, _kind, _b, _a, metres = LANDMARKS[self.landmark]["regions"][region]
        u0, v0, u1, v1 = region_rect(idx)
        pad = 0.05 * (u1 - u0)
        iw, ih = (u1 - u0) - 2 * pad, (v1 - v0) - 2 * pad
        groups = {}
        for f in faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            groups.setdefault(ax, []).append(f)
        for ax, fs in groups.items():
            a, b = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
            co = [(l.vert.co[a], l.vert.co[b]) for f in fs for l in f.loops]
            mu, mv = min(c[0] for c in co), min(c[1] for c in co)
            eu, ev = max(c[0] for c in co) - mu, max(c[1] for c in co) - mv
            su, sv = 1.0 / max(metres, eu, 1e-4), 1.0 / max(metres, ev, 1e-4)
            pu = self.rng.random() * max(0.0, 1.0 - eu * su)
            pv = self.rng.random() * max(0.0, 1.0 - ev * sv)
            for f in fs:
                if f.material_index != 1:
                    f.material_index = 0
                for l in f.loops:
                    x, y = l.vert.co[a], l.vert.co[b]
                    l[self.uv].uv = (u0 + pad + ((x - mu) * su + pu) * iw, v0 + pad + ((y - mv) * sv + pv) * ih)

    def raw(self, faces, smooth=False, mat=0):
        """Finish hand-built faces whose UVs the caller sets: flags, material slot, no palette uv."""
        for f in faces:
            f.normal_update()
            f.material_index = mat
            f.smooth = smooth
            f[self.flat] = 0 if smooth else 1
        return faces

    def quad(self, pts, uvs=None, mat=0):
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        if uvs:
            for l, uv in zip(f.loops, uvs):
                l[self.uv].uv = uv
        return f


TIER = {}


def tier(t):
    def wrap(fn):
        fn.tier = t
        return fn
    return wrap


def ring(p, r, z, sw, h=0.08, segs=10, loc=(0, 0), rot=(0, 0, 0)):
    """Thin band (hoop, flange) around a vertical cylinder of radius r."""
    return p.cyl(r, h, loc=(loc[0], loc[1], z), sw=sw, segs=segs, rot=rot)


def _gear(p, r, t, loc, sw, teeth=10, axis="z", hub_sw=None):
    """Toothed gear disc (cartoon: chunky square teeth) centred on loc; axis = the gear's spin axis (x / y / z)."""
    x, y, z = loc
    d, w = r * 0.22, 2 * math.pi * r / teeth * 0.5
    if axis == "z":
        p.cyl(r, t, loc=(x, y, z - t / 2), sw=sw, segs=max(8, teeth))
    elif axis == "y":
        p.cyl(r, t, loc=(x, y + t / 2, z), rot=(90, 0, 0), sw=sw, segs=max(8, teeth))
    else:
        p.cyl(r, t, loc=(x - t / 2, y, z), rot=(0, 90, 0), sw=sw, segs=max(8, teeth))
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        c, s_ = math.cos(a) * (r + d / 2), math.sin(a) * (r + d / 2)
        if axis == "z":
            p.box((d, w, t), (x + c, y + s_, z), rot=(0, 0, math.degrees(a)), sw=sw)
        elif axis == "y":
            p.box((d, t, w), (x + c, y, z + s_), rot=(0, -math.degrees(a), 0), sw=sw)
        else:
            p.box((t, d, w), (x, y + c, z + s_), rot=(math.degrees(a), 0, 0), sw=sw)
    if hub_sw is not None:
        hr = r * 0.3
        if axis == "z":
            p.cyl(hr, t * 1.6, loc=(x, y, z - t * 0.8), sw=hub_sw, segs=6)
        elif axis == "y":
            p.cyl(hr, t * 1.6, loc=(x, y + t * 0.8, z), rot=(90, 0, 0), sw=hub_sw, segs=6)
        else:
            p.cyl(hr, t * 1.6, loc=(x - t * 0.8, y, z), rot=(0, 90, 0), sw=hub_sw, segs=6)


def _hoop(p, r, th, loc, rot, sw, segs=14):
    """Flat ring (square section th) around local z, turned by rot - armillary rings, flywheel rims."""
    a, b = r - th / 2, r + th / 2
    p.lathe([(a, -th / 2), (b, -th / 2), (b, th / 2), (a, th / 2), (a, -th / 2)], loc=loc, rot=rot, sw=sw, segs=segs,
            cap_bottom=False, cap_top=False, auto_segs=False)


# ====================================================================== ground (environment-artist)
DECK_X, DECK_Y0, DECK_Y1 = 15.3, -8.0, 6.8        # plank deck incl. the 29 x 12 arena (zone map 전투영역 바닥)


def deck_floor():
    """One plank deck under the arena and the strips around it, placed at layout (0, -0.6). Real tiling UVs
    (8 m tile, planks left-right) so the arena is the same planks, not a different rectangle. South edge face
    shows the 0.4 m deck thickness over the open truss."""
    p = Prop("SM_DeckFloor", "DeckFloor")
    oy = -0.6
    T = LANDMARKS["DeckFloor"]["tile_m"]
    x0, x1, y0, y1 = -DECK_X, DECK_X, DECK_Y0 - oy, DECK_Y1 - oy
    top = p.quad([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)],
                 [(x0 / T, (y0 + oy) / T), (x1 / T, (y0 + oy) / T), (x1 / T, (y1 + oy) / T), (x0 / T, (y1 + oy) / T)])
    edge = p.quad([(x0, y0, -0.4), (x1, y0, -0.4), (x1, y0, 0), (x0, y0, 0)],
                  [(x0 / T, 0), (x1 / T, 0), (x1 / T, 0.05), (x0 / T, 0.05)])
    p.raw([top, edge], mat=0)
    return p


def iron_slab(name, w, d, oy=0.0, h=0.45, seams=(2.0, 2.0), sides=("S",), sw=IRON, seam_sw=IRON_DARK):
    """Flat riveted iron ground plate, top at z 0 (apron, machine bases, tower plinth). Plate seams are thin
    flush strips so the material join (zone map 가장자리) reads without a raised frame."""
    p = Prop(name)
    p.box((w, d, h), (0, oy, -h), sw=sw, base=True)
    sx, sy = seams
    nx, ny = max(1, int(w / sx)), max(1, int(d / sy))
    for i in range(1, nx):
        x = -w / 2 + i * w / nx
        p.card((0.06, d - 0.1), (x, oy, 0.006), sw=seam_sw)
    for j in range(1, ny):
        y = oy - d / 2 + j * d / ny
        p.card((w - 0.1, 0.06), (0, y, 0.006), sw=seam_sw)
    return p


def apron():
    """Riveted iron mooring apron y +6.8..+9.0 between the machine bases (x -15.3..+15.3), at layout (0, 7.9)."""
    return iron_slab("SM_Apron", 30.6, 2.2, seams=(2.0, 2.2))


def machine_base():
    """West / East iron base x 15.3..24, y -8.0..+9.0 (placed at (+-19.65, 0.5)): flush with the deck, it closes
    the strip up to the apron edge and down to the deck's south edge."""
    # G3 r3 (QA M1): lighter iron so the slab in the boiler house shadow reads as a cool mid value, not near-black
    return iron_slab("SM_MachineBase", 8.7, 17.0, oy=0.0, seams=(2.9, 2.0), sw=IRON_LIGHT, seam_sw=IRON)


def tower_plinth():
    """West base jutting north under the mooring tower: x -24..-15.3, y 9.0..12.5 (placed at (-19.65, 10.75))."""
    p = iron_slab("SM_TowerPlinth", 8.7, 3.5, h=0.6, seams=(2.9, 3.5))
    for x in (-3.2, 0.0, 3.2):                     # brackets under the overhang
        p.box((0.25, 1.6, 1.2), (x, 0.9, -1.8), sw=IRON_DARK, base=True, taper_y=0.2)
    return p


@tier("L")
def deck_edge_truss():
    """Open riveted truss under the south deck edge (zone map 남: clouds through it). Placed at (0, -7.7), z -4:
    chords + verticals every 4 m + one diagonal per bay."""
    p = Prop("SM_DeckEdgeTruss")
    L, H = 48.0, 3.6
    p.box((L, 0.5, 0.32), (0, 0, H - 0.32), sw=IRON, base=True)
    p.box((L, 0.4, 0.26), (0, 0, 0.0), sw=IRON_DARK, base=True)
    n = 12
    for i in range(n + 1):
        x = -L / 2 + i * L / n
        p.box((0.24, 0.3, H - 0.5), (x, 0, 0.25), sw=IRON, base=True)
    for i in range(n):
        x0 = -L / 2 + i * L / n
        dx = L / n
        ang = math.degrees(math.atan2(H - 0.55, dx)) * (1 if i % 2 else -1)
        ln = math.hypot(dx, H - 0.55)
        p.box((ln, 0.16, 0.16), (x0 + dx / 2, 0, H / 2), rot=(0, ang, 0), sw=IRON_DARK)
    return p


@tier("S")
def cloud_sea():
    """Late-afternoon cloud sea far below the deck (z -28 plate), painted cumulus texture; seen past the north edge
    and through the south truss. Background only."""
    p = Prop("SM_CloudSea", own="MAT_Steam_Clouds")
    T, H = 64.0, 200.0                       # T_SteamClouds_BC tile (G3): painted cumulus field, 64 m per tile
    f = p.quad([(-H, -H, 0), (H, -H, 0), (H, H, 0), (-H, H, 0)],
               [(-H / T, -H / T), (H / T, -H / T), (H / T, H / T), (-H / T, H / T)])
    p.raw([f], mat=0)
    # G3 r1: the 3D cumulus heaps read as flat faceted disks with ink outlines (QA item 5, overview); removed -
    # the brushed cumulus is painted in T_SteamClouds_BC (hand-painted-style: paint values in albedo).
    return p


# ====================================================================== North: the airship
def _loft(p, stations, section, region=None, uv=None, close_ends=True, mat=0, smooth=False):
    """Rings along x: stations [(x, params)], section(params) -> [(y, z), ...] (open profile, same count each).
    uv(x, k) gives the uv of ring point k at station x when the caller owns the UVs; else region planar uvs."""
    m = p._mark()
    rings = []
    for x, prm in stations:
        rings.append([p.bm.verts.new((x, y, z)) for y, z in section(prm)])
    n = len(rings[0])
    faces = []
    closed = section.closed if hasattr(section, "closed") else False
    kk = n if closed else n - 1
    for j in range(len(rings) - 1):
        for k in range(kk):
            k2 = (k + 1) % n
            f = p.bm.faces.new((rings[j][k], rings[j][k2], rings[j + 1][k2], rings[j + 1][k]))
            faces.append((f, j, k))
    caps = []
    if close_ends:
        for j, rev in ((0, True), (len(rings) - 1, False)):
            vs = rings[j][::-1] if rev else rings[j]
            if len({tuple(round(c, 5) for c in v.co) for v in vs}) >= 3:
                try:
                    caps.append(p.bm.faces.new(vs))
                except ValueError:
                    pass
    allf = [f for f, _, _ in faces] + caps
    bmesh.ops.recalc_face_normals(p.bm, faces=allf)
    if uv:
        p.raw(allf, smooth=smooth, mat=mat)
        xs = [s[0] for s in stations]
        for f, j, k in faces:
            for l in f.loops:
                vj = 0 if l.vert in rings[j] else 1
                vk = rings[j + vj].index(l.vert)
                if k == n - 1 and vk == 0:
                    vk = n
                l[p.uv].uv = uv(xs[j + vj], vk)
        for f in caps:
            for l in f.loops:
                l[p.uv].uv = uv(xs[0] if f is caps[0] else xs[-1], 0)
        return allf
    return p._finish_part(allf, region, False, smooth)


@tier("XL")
def gondola():
    """Boat-hull wooden gondola, x -11..+8 (placed at (-1.5, 10.65)): moored alongside the apron, bow east.
    Red-brown planked hull with brass trim, teal cabin with lit windows, portholes, outrigger shafts to the
    end propellers (separate props), stern rudder. Hull bottom hangs below deck level (open air)."""
    p = Prop("SM_Gondola", "Gondola")
    L2 = 9.5
    sts = [(-L2, (1.15, -0.55)), (-8.6, (1.35, -0.9)), (-5.5, (1.4, -1.05)), (0, (1.4, -1.1)), (4.5, (1.35, -1.0)),
           (7.2, (1.0, -0.75)), (8.7, (0.5, -0.35)), (L2, (0.06, 0.1))]

    def sect(prm):
        w, zb = prm
        return [(-w, 0.95), (-w * 0.96, 0.35), (-w * 0.62, zb * 0.75), (0.0, zb), (w * 0.62, zb * 0.75), (w * 0.96, 0.35), (w, 0.95)]
    _loft(p, sts, sect, region="hull")
    p.box((L2 * 2 - 0.6, 0.18, 0.22), (-0.3, -1.36, 0.92), sw="trim")          # gunwale trim (south)
    p.box((L2 * 2 - 0.6, 0.18, 0.22), (-0.3, 1.36, 0.92), sw="trim")
    p.box((L2 * 2 - 0.4, 0.22, 0.25), (-0.2, 0, -1.25), sw="keel")
    p.box((L2 * 2 - 1.2, 2.6, 0.06), (-0.4, 0, 0.92), sw="deck", base=True)     # deck planks
    # cabin + roof
    p.box((10.5, 1.9, 1.25), (-1.2, 0.05, 0.98), sw="cabin", base=True)
    p.box((11.1, 2.3, 0.26), (-1.2, 0.05, 2.23), sw="roof", base=True, taper=0.9)
    for i in range(5):
        x = -5.4 + i * 2.1
        p.box((0.95, 0.06, 0.7), (x, -0.92, 1.25), sw="frame", base=True)
        p.box((0.7, 0.06, 0.48), (x, -0.95, 1.36), sw=WINDOW, base=True, glow=True)
    for x in (-8.0, -6.9, 5.3, 6.4):                                               # portholes on the hull
        p.cyl(0.22, 0.08, loc=(x, -1.38, 0.5), rot=(90, 0, 0), sw="porthole", segs=8)
    # bow / stern rails, outrigger shafts to the end-shaft propellers (props at x -11.6 / +8.6, hub z 1.3)
    p.tube([(5.6, -1.25, 1.0), (5.6, -1.25, 1.5), (8.4, -0.5, 1.5), (8.4, -0.5, 1.0)], 0.04, sw="brass", sides=4)
    p.tube([(-7.0, -1.25, 1.0), (-7.0, -1.25, 1.5), (-9.2, -1.0, 1.5), (-9.2, -1.0, 1.0)], 0.04, sw="brass", sides=4)
    for x0, x1 in ((-9.3, -10.0), (8.9, 10.0)):
        p.tube([(x0, 0, 1.3 - 0.3), (x1, 0, 1.3 - 0.3)], 0.09, sw="brass", sides=6)
        p.box((0.7, 0.14, 0.3), ((x0 + x1) / 2, 0, 0.75), sw="iron", base=True)
    p.prism([(0, 0.6), (0.0, -1.2), (-0.9, -0.9), (-0.7, 0.6)], 0.12, loc=(-L2 + 0.1, 0, 0), sw="rudder")
    return p


@tier("XL")
def envelope():
    """Patched brass-ribbed canvas envelope, x -10..+8 (placed at (-1.0, 11.0), z 3.6). Superellipse section
    (flat-ish belly) so the belly over the apron shows as the curved band at the top edge (zone map 북: 3.5..5 m
    over y +7..+9); ends narrowed. Continuous skin uvs: u along x, v around (0 = bottom)."""
    p = Prop("SM_Envelope", "Envelope")
    RY, RZ, CZ, L2, N = 3.5, 3.0, 2.9, 9.0, 5.0     # N 5: boxy flank, so the belly over the apron is low enough to show
    segs = 16

    def prof(x):
        t = min(1.0, abs(x) / (L2 + 0.25))
        return max(0.05, (1 - t ** 2.6) ** (1 / 2.6))

    xs = [-L2, -8.5, -7.5, -6.0, -4.0, -1.5, 1.5, 4.0, 6.0, 7.5, 8.5, L2]

    def sect(s):
        out = []
        for k in range(segs):
            a = -math.pi / 2 + 2 * math.pi * k / segs        # k = 0 at the bottom
            c, si = math.cos(a), math.sin(a)
            y = RY * s * math.copysign(abs(c) ** (2 / N), c)
            z = CZ + RZ * s * math.copysign(abs(si) ** (2 / N), si)
            out.append((y, z))
        return out
    sect.closed = True
    _loft(p, [(x, prof(x)) for x in xs], sect, uv=lambda x, k: ((x + L2) / (2 * L2), k / segs), mat=0, smooth=True)
    # brass suspension struts down to the gondola roof (gondola y 9.25..12.05, roof z 2.5 -> local z -1.1)
    for x in (-6.5, -2.0, 2.5, 6.0):
        for y in (-0.9, 0.9):
            p.tube([(x, y, 0.15), (x * 0.98, y * 0.9, -1.12)], 0.05, sw=BRASS, sides=4)
    # fill valve over the fill hose (hose at world (1.6, 8.55) -> local (2.6, -2.45))
    p.cyl(0.16, 0.25, loc=(2.6, -2.45, -0.15), sw=BRASS, segs=6)
    return p


@tier("S")
def propeller():
    """Propeller housing on an end shaft, axis along x, hub at z 1.1 (placed z 0.2 -> 1.3). Revision 1: the four brass
    blades with the gear hub are the separate spinning SM_PropellerBlades (placed on this hub)."""
    p = Prop("SM_Propeller")
    p.cyl(0.17, 0.45, loc=(-0.22, 0, 1.1), rot=(0, 90, 0), sw=BRASS, segs=8)
    ring(p, 0.2, 1.1, IRON_DARK, h=0.08, segs=8, loc=(-0.2, 0), rot=(0, 90, 0))
    return p


@tier("S")
def stem_exhaust():
    """Short brass exhaust on the gondola's stern roof (placed z 2.5), venting west (-x) into open air, 0.6 m."""
    p = Prop("SM_StemExhaust")
    p.cyl(0.18, 0.08, sw=IRON_DARK, segs=6)
    p.tube([(0, 0, 0.05), (0, 0, 0.42), (-0.32, 0, 0.5)], 0.1, sw=COPPER, sides=6)
    p.cyl(0.15, 0.12, loc=(-0.32, 0, 0.5), rot=(0, -90, 0), sw=BRASS, segs=6, r_top=0.19)
    return p


@tier("S")
def gangway():
    """Plank gangway from the apron gap onto the gondola deck (placed at (0, 9.15)), rope hand-lines."""
    p = Prop("SM_Gangway")
    p.box((1.2, 1.5, 0.12), (0, 0, 0.12), sw=WOOD_LIGHT, base=True)
    for x in (-0.56, 0.56):
        p.box((0.08, 1.5, 0.16), (x, 0, 0.12), sw=WOOD_DARK, base=True)
        p.cyl(0.035, 0.8, loc=(x, -0.68, 0.2), sw=BRASS, segs=4)
        p.cyl(0.035, 0.8, loc=(x, 0.68, 0.2), sw=BRASS, segs=4)
        p.tube([(x, -0.68, 0.98), (x, 0, 0.9), (x, 0.68, 0.98)], 0.025, sw=ROPE, sides=3)
    return p


@tier("S")
def pipe_bridge_leg():
    """Vertical gas pipe of the gate-shaped pipe bridge (passage 2.4 x 2.1 m), foot plate + flanges."""
    p = Prop("SM_PipeBridgeLeg")
    p.box((0.42, 0.42, 0.08), sw=IRON_DARK, base=True)
    p.cyl(0.14, 2.5, loc=(0, 0, 0.08), sw=COPPER, segs=6)
    for z in (0.5, 1.6):
        ring(p, 0.19, z, BRASS, segs=6)
    return p


@tier("S")
def pipe_bridge_beam():
    """Horizontal crossing of the pipe bridge over the gangway (placed z 2.1), with elbows down into the legs."""
    p = Prop("SM_PipeBridgeBeam")
    p.tube([(-1.35, 0, 0.0), (-1.35, 0, 0.22), (1.35, 0, 0.22), (1.35, 0, 0.0)], 0.14, sw=COPPER, sides=6)
    for x in (-0.6, 0.6):
        p.cyl(0.19, 0.08, loc=(x, 0, 0.22), rot=(0, 90, 0), sw=BRASS, segs=6)
    p.cyl(0.07, 0.2, loc=(-0.85, 0, 0.3), sw=BRASS, segs=6)              # valve stem (Rev 1: off-centre, the dial sits at x 0)
    p.cyl(0.17, 0.04, loc=(-0.85, 0, 0.5), sw=RED, segs=8)               # hand wheel
    return p


@tier("M")
def gas_pipe():
    """Copper gas line along the apron edge (x -12.6..-1.5, y 8.55) on iron saddles, flanges every ~3.7 m."""
    p = Prop("SM_GasPipe")
    L = 11.1
    p.cyl(0.14, L, loc=(-L / 2, 0, 0.26), rot=(0, 90, 0), sw=COPPER, segs=6)
    for i in range(4):
        x = -L / 2 + 0.8 + i * (L - 1.6) / 3
        p.box((0.22, 0.4, 0.14), (x, 0, 0), sw=IRON_DARK, base=True)
        p.cyl(0.2, 0.08, loc=(x + 0.4, 0, 0.26), rot=(0, 90, 0), sw=BRASS, segs=6)
    return p


@tier("S")
def gas_pipe_link():
    """Elbow from the tank rack outlet up into the gas pipe start."""
    p = Prop("SM_GasPipeLink")
    p.tube([(0.2, -0.25, 0.25), (0, -0.1, 0.25), (0, 0.25, 0.26)], 0.12, sw=COPPER, sides=6)
    p.cyl(0.17, 0.1, loc=(0.0, -0.1, 0.18), sw=BRASS, segs=6)
    return p


@tier("S")
def fill_hose():
    """Flexible hose from the top of the flow meter (placed (1.35, 8.55, 2.81), Rev 1) up to the envelope's fill valve
    (world (1.6, 8.55), ~3.45 m)."""
    p = Prop("SM_FillHose")
    p.cyl(0.11, 0.08, sw=BRASS, segs=6)
    p.tube([(0, 0, 0.06), (0.04, 0.04, 0.3), (0.16, 0.05, 0.5), (0.25, 0.0, 0.62)], 0.08, sw=RUBBER, sides=5)
    p.cyl(0.12, 0.1, loc=(0.25, 0, 0.58), sw=BRASS, segs=6)
    return p


@tier("S")
def bollard():
    """Iron mooring bollard with a coil of mooring rope."""
    p = Prop("SM_Bollard")
    p.box((0.5, 0.42, 0.06), sw=IRON_DARK, base=True)
    p.cyl(0.14, 0.45, loc=(0, 0, 0.06), sw=IRON, segs=8, r_top=0.12)
    p.cyl(0.19, 0.08, loc=(0, 0, 0.5), sw=BRASS, segs=8)                    # G3 r2 (n3): brass cap, not a near-black dot
    ring(p, 0.165, 0.3, BRASS_LIGHT, h=0.05, segs=8)                       # Rev 1: brass rivet band
    p.lathe([(0.2, 0.1), (0.27, 0.15), (0.2, 0.2)], loc=(0, 0, 0.0), sw=ROPE, segs=8, cap_bottom=False, cap_top=False)
    return p


@tier("S")
def capstan():
    """Waisted iron capstan drum, brass cap, four wooden bars."""
    p = Prop("SM_Capstan")
    p.lathe([(0.42, 0.0), (0.42, 0.1), (0.28, 0.25), (0.25, 0.5), (0.33, 0.68), (0.33, 0.74)], sw=IRON, segs=8)
    p.cyl(0.3, 0.1, loc=(0, 0, 0.74), sw=BRASS, segs=8)
    for k in range(2):
        p.box((0.85, 0.07, 0.07), (0, 0, 0.82), rot=(0, 0, 45 + 90 * k), sw=WOOD)
    return p


@tier("M")
def north_railing():
    """Apron railing, 14.3 m, posts every 2 m, brass top rail and iron mid rail (1.0 m)."""
    p = Prop("SM_NorthRailing")
    L = 14.3
    n = 7
    for i in range(n + 1):
        x = -L / 2 + i * L / n
        p.cyl(0.055, 0.98, loc=(x, 0, 0), sw=TEAL, segs=4)
    p.tube([(-L / 2, 0, 1.0), (L / 2, 0, 1.0)], 0.045, sw=BRASS, sides=4)
    p.tube([(-L / 2, 0, 0.52), (L / 2, 0, 0.52)], 0.03, sw=IRON_DARK, sides=4)
    return p


@tier("S")
def caged_lamp_low():
    """Low caged gas lamp on the apron railing line, 1.2 m (zone map 북)."""
    p = Prop("SM_CagedLampLow")
    _gear(p, 0.17, 0.08, (0, 0, 0.04), BRASS, teeth=4, axis="z")           # Rev 1: gear-shaped foot
    p.cyl(0.05, 0.82, loc=(0, 0, 0.08), sw=TEAL, segs=4)
    p.cyl(0.13, 0.26, loc=(0, 0, 0.88), sw=LAMP, segs=6, glow=True)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p.box((0.025, 0.025, 0.28), (math.cos(a) * 0.14, math.sin(a) * 0.14, 0.87), sw=BRASS, base=True)
    p.cyl(0.17, 0.08, loc=(0, 0, 1.12), sw=BRASS, segs=6, r_top=0.06)
    p.socket("Lamp", (0, 0, 1.0))
    return p


@tier("L")
def crane_jib():
    """Brass dock crane jib (Crane sheet), 5 m, root on the crane base (east), tip at x ~+12, bottom at 3.6 m."""
    p = Prop("SM_CraneJib", "Crane")
    L = 5.0
    p.box((L, 0.12, 0.12), (0, -0.24, 0.62), sw="jib")
    p.box((L, 0.12, 0.12), (0, 0.24, 0.62), sw="jib")
    p.box((L, 0.5, 0.14), (0, 0, 0.0), sw="jib", base=True, taper=1.0)
    for i in range(6):
        x = -L / 2 + 0.4 + i * (L - 0.8) / 5
        for y in (-0.24, 0.24):
            p.box((0.08, 0.08, 0.62), (x, y, 0.1), sw="jib", base=True)
        if i < 5:
            dx = (L - 0.8) / 5
            for y in (-0.24, 0.24):
                p.box((math.hypot(dx, 0.5), 0.06, 0.06), (x + dx / 2, y, 0.38), rot=(0, 52 if i % 2 else -52, 0), sw="iron")
    p.cyl(0.18, 0.56, loc=(-L / 2 + 0.05, 0.28, 0.15), rot=(90, 0, 0), sw="brass", segs=8)    # tip pulley
    p.box((0.6, 0.6, 0.5), (L / 2 - 0.3, 0, 0.0), sw="cab", base=True)
    return p


@tier("S")
def crane_load():
    """Netted cargo bag hanging from the hook line (placed z 2.0; top ring at 1.08 -> 3.08 m). G3 r3 (QA m1): a warm
    light rope-coloured sack with a BOLD dark net - four thick meridians and two rings, big cells that read at
    ~40 px - and one crate corner poking out."""
    p = Prop("SM_CraneLoad")
    p.blob(0.55, loc=(0, 0, 0.55), sw=ROPE, scale=(1.05, 1.0, 0.88), sub=1, jitter=0.08)         # warm sack body
    for k in range(4):                                                                         # net meridians
        a = math.radians(20 + 90 * k)
        c, s_ = math.cos(a), math.sin(a)
        p.tube([(c * 0.2, s_ * 0.2, 0.08), (c * 0.62, s_ * 0.59, 0.55), (c * 0.08, s_ * 0.08, 1.04)], 0.055,
               sw=RUBBER, sides=3)
    for z, r in ((0.32, 0.55), (0.78, 0.5)):                                                   # net rings
        p.lathe([(r, z - 0.05), (r, z + 0.05)], sw=RUBBER, segs=6, cap_bottom=False, cap_top=False, auto_segs=False)
    p.box((0.3, 0.3, 0.3), (0.38, -0.3, 0.6), rot=(18, 0, 30), sw=CRATE)                     # crate corner poking out
    p.cyl(0.1, 0.08, loc=(0, 0, 1.0), sw=IRON, segs=6)                                        # gather ring
    return p


@tier("S")
def crane_hook_line():
    """Hook and a thick dark line from the load ring (3.1 m) up to the jib tip (3.6 m), placed at z 3.5."""
    p = Prop("SM_CraneHookLine")
    p.cyl(0.045, 0.5, loc=(0, 0, -0.4), sw=RUBBER, segs=4)
    p.box((0.2, 0.12, 0.16), (0, 0, -0.26), sw=BRASS, base=True)
    p.tube([(0, 0, -0.32), (0.08, 0, -0.38), (0.04, 0, -0.43), (-0.03, 0, -0.39)], 0.025, sw=IRON_DARK, sides=4)
    return p


@tier("S")
def gas_buoy():
    """Brass gas buoy floating on a tether just above the clouds, below deck level (zone map 배경)."""
    p = Prop("SM_GasBuoy")
    p.sphere(0.55, loc=(0, 0, 1.0), sw=BRASS, scale=(1.0, 1.0, 1.1), segs=8)
    p.cyl(0.58, 0.1, loc=(0, 0, 0.95), sw=COPPER, segs=8)
    p.cyl(0.12, 0.2, loc=(0, 0, 0.3), sw=IRON_DARK, segs=6)
    p.tube([(0, 0, 0.45), (0, 0, -24.0)], 0.03, sw=ROPE, sides=3)       # G3 r2 (n2): tether down into the cloud sea (z -28)
    p.sphere(0.07, loc=(0, 0, 1.62), sw=LAMP, glow=True)
    for k in range(3):                                                    # Rev 1 r1 (QA 9): 0.5 m teal stabiliser fins
        p.prism([(0.45, 0), (0.95, 0.0), (0.45, 0.55)], 0.04, loc=(0, 0, 0.55), rot=(90, 0, 120 * k), sw=TEAL)
    p.box((0.42, 0.04, 0.18), (0.1, 0, 1.7), sw=TEAL, base=True)        # vane on top
    return p


@tier("M")
def distant_airship():
    """Small airship far below and beyond the deck (left sky gap), seen from above. Rev 1 r3 (QA 2): a lathed hull with
    a blunt rounded nose (east, toward the dock) and a tapering tail (west) with cruciform fins, two brass rib bands,
    paddle discs high on the sides (seen from above), a dark gondola with three amber window dots underneath.
    Hazy mid blue-grey (aerial perspective, never the sky colour). Built without the hidden-face cull (NO_CULL)."""
    p = Prop("SM_DistantAirship")
    prof = [(0.0, -2.0), (0.22, -1.85), (0.55, -1.4), (0.88, -0.6), (1.0, 0.2), (0.98, 0.9), (0.85, 1.45), (0.55, 1.8),
            (0.0, 1.95)]
    p.lathe(prof, loc=(0, 0, 1.7), rot=(0, 90, 0), sw=IRON_LIGHT, segs=10, cap_bottom=False, cap_top=False)
    for x, r in ((-0.6, 0.9), (0.9, 1.0)):
        _hoop(p, r, 0.14, (x, 0, 1.7), (0, 90, 0), BRASS, segs=10)
    for k in range(4):                                                         # cruciform tail fins at the rear (west)
        p.prism([(0, 0), (0.75, 0.0), (0.0, 1.0)], 0.05, loc=(-1.2, 0, 1.7), rot=(90 * k, 0, 180), sw=STEEL_BLUE)
    p.box((1.6, 0.5, 0.42), (0.2, 0, 0.6), sw=IRON_DARK, base=True, taper=0.85)
    for x in (-0.3, 0.2, 0.7):
        p.box((0.2, 0.05, 0.14), (x, -0.26, 0.78), sw=LAMP, base=True, glow=True)
    for s_ in (-1, 1):            # Rev 1 r3: steel-blue paddle discs with brass hubs, toward the stern (a dark disc read as an eye)
        p.cyl(0.32, 0.1, loc=(-0.5, s_ * 0.98, 2.05), rot=(90, 0, 0), sw=STEEL_BLUE, segs=8)
        p.cyl(0.1, 0.12, loc=(-0.5, s_ * 0.99, 2.05), rot=(90, 0, 0), sw=BRASS, segs=6)
    bmesh.ops.scale(p.bm, vec=(0.5, 0.5, 0.5), verts=list(p.bm.verts))        # small: reads far away
    return p


# ====================================================================== West
@tier("XL")
def boiler_house():
    """Riveted boiler house (BoilerHouse sheet), x -21.15..-15.65 world. The camera sees only its east strip,
    so the big copper boiler drum, sight glasses, gauges and whistles sit on the east edge, lit by the boiler glow."""
    p = Prop("SM_BoilerHouse", "BoilerHouse")
    p.box((5.5, 5.0, 0.4), sw="base", base=True)
    p.box((4.3, 4.6, 3.1), (-0.55, 0, 0.4), sw="wall", base=True)
    p.prism([(-2.35, 0), (2.35, 0), (0.0, 1.1)], 4.9, loc=(-0.55, 0, 3.5), rot=(0, 0, 90), sw="roof")
    p.box((4.5, 4.8, 0.18), (-0.55, 0, 3.4), sw="trim", base=True)
    p.box((1.2, 0.08, 2.0), (-1.5, -2.32, 0.4), sw="door", base=True)
    # The big copper boiler drum stands at the house's east edge (local x 1.75 -> world -16.65). G3 r2: its small
    # sight glasses / gauges / whistles did not read at the screen edge; they moved to the separate, oversized
    # SM_BoilerFront cluster standing at this face (QA M1). The steam main still runs to the stack.
    # G3 r2: drum slimmer and 0.55 m further west inside the house (world x -17.9..-16.5) so the SM_BoilerFront
    # cluster stands in front of it at y ~5.9, where the visible west strip is widest.
    DX, DY, R = 1.2, -0.6, 0.72
    p.cyl(R, 2.6, loc=(DX, DY, 0.4), sw="boiler", segs=10)
    p.lathe([(R, 0.0), (R * 0.84, 0.45), (R * 0.47, 0.75), (0.12, 0.85)], loc=(DX, DY, 3.0), sw="boiler", segs=10)
    for z in (0.9, 1.9, 2.8):
        ring(p, R + 0.04, z, "brass", h=0.1, segs=10, loc=(DX, DY))
    p.tube([(DX, DY, 3.7), (1.55, 0.9, 3.9), (1.2, 1.6, 3.9)], 0.14, sw="copper", sides=6)   # steam main to the stack
    return p


@tier("M")
def boiler_front():
    """Boiler front instrument console (G3 r3, QA M1; zone map West row: sight glasses, gauges without numbers,
    whistles). The battle camera sees the west strip only as x 0..60 px and only up to about 2 m at y ~5-6, and
    the tall gas lamp (y 6.6) hides whatever stands north of it. So the console is LOW and spread north-south in
    front of the lamp (placed at (-15.85, 5.4), yaw 0): a big gauge dial turned straight at the camera and a
    whistle bundle beside it at the north end (Rev 1: a 7-pipe steam calliope, puffs SM_CalliopePuff), a short glowing amber
    sight-glass column at the south end. Footprint x -16.30..-15.40 (every vertex x <= -15.36, outside
    the 15.3 band), y 4.45..6.35 (y >= 3.5). Bright brass / cream / amber, not a dark mass."""
    p = Prop("SM_BoilerFront", "BoilerHouse")
    # G3 r3 layout of the console (local; origin world (-15.85, 5.4)): the screen shows this strip only out to
    # x ~ -15.75 at 1 m height near y 6, narrower further south, so the gauge and whistles sit at the north
    # end (y 5.5..6.3, in front of the lamp at 6.6) hugging x -15.4, the amber column at the south end.
    p.box((0.9, 1.9, 0.55), sw="base", base=True)                                       # plinth (above the 0.4 slab)
    p.box((0.5, 0.5, 0.35), (0.1, 0.25, 0.55), sw="brass", base=True, taper=0.7)         # gauge stand
    # dial axis turned straight at the battle camera: rot (54, 0, 27) -> normal (0.37, -0.69, 0.59)
    p.cyl(0.36, 0.08, loc=(0.13, 0.25, 1.12), rot=(54, 0, 27), sw="brass", segs=12)      # gauge rim
    p.cyl(0.31, 0.08, loc=(0.145, 0.22, 1.15), rot=(54, 0, 27), sw="gauge", segs=12)     # big gauge face, ticks only
    p.box((0.04, 0.24, 0.03), (0.17, 0.18, 1.22), rot=(54, 0, 60), sw="soot")             # needle
    # Revision 1: the whistle bundle is a steam calliope - 7 brass pipes rising in a fan behind the dial (world
    # y 5.9..6.25, x <= -15.5, tops 1.35..2.05 m; pieces over 2 m stand at y >= 4.0). Puffs: SM_CalliopePuff.
    # Rev 1 r1 (QA 11): the calliope stands SOUTH of the gauge (world y 4.95..5.35), where the gas-lamp pole (y 6.6)
    # does not cross it on screen; tops 1.35..1.85 m; the sight-glass column moved to the north end.
    for k in range(7):
        dy, ln = -0.45 + k * 0.066, 0.8 + k * 0.083
        p.cyl(0.055, ln, loc=(0.32, dy, 0.55), sw="brass", segs=6)
        p.cyl(0.085, 0.14, loc=(0.32, dy, 0.55 + ln - 0.02), sw="copper", segs=6, r_top=0.05)
    p.box((0.16, 0.5, 0.12), (0.32, -0.25, 0.55), sw="brass", base=True)                  # wind chest
    p.box((0.36, 0.34, 1.2), (0.1, 0.72, 0.55), sw="glassframe", base=True)              # sight-glass frame (north)
    p.cyl(0.12, 1.0, loc=(0.1, 0.72, 0.65), sw=AMBER, segs=6, glow=True)                  # glowing amber column
    p.box((0.44, 0.42, 0.12), (0.1, -0.4, 1.75), sw="brass", base=True)                  # cap
    p.socket("Boiler", (0.13, -0.1, 1.0))                                                 # warm glow on the dial only
    return p


@tier("M")
def boiler_stack():
    """Boiler stack, 14 m (BoilerHouse sheet), cut off by the top corner of the screen."""
    p = Prop("SM_BoilerStack", "BoilerHouse")
    p.cyl(0.62, 0.6, sw="base", segs=8)
    p.cyl(0.5, 13.0, loc=(0, 0, 0.6), sw="stack", segs=8, r_top=0.44)
    for z in (3.0, 6.5, 10.0):
        ring(p, 0.53, z, "brass", h=0.15, segs=8)
    p.cyl(0.46, 0.5, loc=(0, 0, 13.5), sw="soot", segs=8, r_top=0.62)
    return p


@tier("XL")
def mooring_tower():
    """Lattice mooring tower (MooringTower sheet) on the tower plinth; only its foot shows at the top-left corner.
    Four tapering legs, a girder ring every 3 m, X bracing on the south and east faces (the faces the camera
    sees), a stair along the south-east leg, vertical pennants."""
    p = Prop("SM_MooringTower", "MooringTower")
    H, B, T = 22.0, 1.45, 0.75
    legs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in legs:
        p.tube([(sx * B, sy * B, 0), (sx * T, sy * T, H)], 0.16, sw="girder", sides=4, smooth=False)
    p.box((3.4, 3.4, 0.35), sw="base", base=True)
    levels = [3.0, 6.0, 9.0, 12.5, 16.0, 19.5]
    for z in levels:
        w = B - (B - T) * z / H
        for (ax, ay), (bx, by) in zip(legs, legs[1:] + legs[:1]):
            p.tube([(ax * w, ay * w, z), (bx * w, by * w, z)], 0.08, sw="girder", sides=4, smooth=False)
    zs = [0.35] + levels
    for z0, z1 in zip(zs, zs[1:]):
        w0, w1 = (B - (B - T) * z / H for z in (z0, z1))
        for face in ("S", "E"):
            if face == "S":
                a0, b1 = (-w0, -w0, z0), (w1, -w1, z1)
                c0, d1 = (w0, -w0, z0), (-w1, -w1, z1)
            else:
                a0, b1 = (w0, -w0, z0), (w1, w1, z1)
                c0, d1 = (w0, w0, z0), (w1, -w1, z1)
            p.tube([a0, b1], 0.05, sw="girder", sides=3, smooth=False)
            p.tube([c0, d1], 0.05, sw="girder", sides=3, smooth=False)
    p.box((3.0, 3.0, 0.15), (0, 0, 6.0), sw="platform", base=True)
    for k in range(8):                                                     # stair flight on the SE leg
        p.box((0.7, 0.32, 0.06), (B + 0.45, -B + 0.4 * k, 0.4 + 0.36 * k), sw="stair", base=True)
    p.tube([(B + 0.8, -B, 1.3), (B + 0.8, -B + 2.8, 3.8)], 0.03, sw="brass", sides=3)
    for x, z in ((-0.6, 7.5), (0.6, 4.0)):                                 # vertical pennants (no text)
        p.prism([(0, 0), (0.55, 0), (0.55, -1.8), (0.27, -1.4), (0, -1.8)], 0.03, loc=(x, -B - 0.1, z), sw="pennant")
    p.lathe([(0.35, 0), (0.18, 1.2), (0.05, 2.0)], loc=(0, 0, H), sw="brass", segs=6)
    return p


@tier("S")
def tall_gas_lamp():
    """Tall gas lamp, 3.4 m, 0.3 m wide (NW corner in front of the tank rack)."""
    p = Prop("SM_TallGasLamp")
    p.cyl(0.15, 0.25, sw=IRON_DARK, segs=6, r_top=0.1)
    p.cyl(0.06, 2.75, loc=(0, 0, 0.25), sw=TEAL, segs=4)
    p.cyl(0.14, 0.34, loc=(0, 0, 2.95), sw=LAMP, segs=6, glow=True)
    p.cyl(0.15, 0.12, loc=(0, 0, 3.28), sw=BRASS, segs=6, r_top=0.05)
    p.cyl(0.1, 0.06, loc=(0, 0, 2.9), sw=BRASS, segs=6)
    p.socket("Lamp", (0, 0, 3.1))
    return p


@tier("L")
def gas_tank_rack():
    """Two lying riveted gas tanks on a two-tier iron rack (GasTankRack sheet), 2.6 x 1.2 x 2.5, at the apron's
    west end; the outlet valve on the east end feeds the gas pipe link."""
    p = Prop("SM_GasTankRack", "GasTankRack")
    for x in (-1.2, 1.2):
        for y in (-0.5, 0.5):
            p.box((0.12, 0.12, 2.4), (x, y, 0), sw="frame", base=True)
        for z in (0.12, 1.2):
            p.box((0.16, 1.15, 0.12), (x, 0, z), sw="frame", base=True)
    # Revision 1 (imagination boost): the lying tanks are glass gas tanks - the swirling gas glows teal (lower) and
    # amber (upper) through the glass; brass bands and riveted end caps hold them. The glow pulses in Unity
    # (SteampunkMotion GlowPulse, phase-shifted along the gas line up to the envelope).
    # Rev 1 r1 (QA 8): the glass is the painted swirl region (cel-lit, darker swirl, bright rim); only two narrow window
    # bands per tank glow, in deep swatches so the pulse peak never blows white.
    for z, reg, glass, gas in ((0.72, "tank", "glass_teal", TEAL_DARK), (1.82, "tank_b", "glass_amber", WOOD_RED)):
        p.cyl(0.47, 1.9, loc=(-0.95, 0, z), rot=(0, 90, 0), sw=glass, segs=10)
        for x in (-0.4, 0.4):
            p.cyl(0.485, 0.14, loc=(x - 0.07, 0, z), rot=(0, 90, 0), sw=gas, segs=10, glow=True)
        p.lathe([(0.5, 0), (0.35, 0.18), (0.1, 0.25)], loc=(1.1, 0, z), rot=(0, 90, 0), sw=reg, segs=10)
        p.lathe([(0.1, -0.25), (0.35, -0.18), (0.5, 0)], loc=(-1.1, 0, z), rot=(0, 90, 0), sw=reg, segs=10)
        for x in (-0.75, 0.0, 0.75):
            p.cyl(0.52, 0.1, loc=(x, 0, z), rot=(0, 90, 0), sw="strap", segs=10)
        p.cyl(0.08, 0.25, loc=(1.35, 0, z), rot=(0, 90, 0), sw="brass", segs=6)
        p.cyl(0.14, 0.05, loc=(1.48, 0, z), rot=(0, 90, 0), sw="valve", segs=8)
    p.box((2.6, 1.2, 0.08), (0, 0, 2.42), sw="frame", base=True)
    return p


# ====================================================================== East
@tier("XL")
def crane_base():
    """Brass dock crane base (Crane sheet), 2.2 x 2.2 x 3.6, with the exposed slewing gear; the jib sits on top."""
    p = Prop("SM_CraneBase", "Crane")
    p.cyl(1.05, 0.35, sw="iron", segs=8)
    p.cyl(0.8, 2.0, loc=(0, 0, 0.35), sw="pedestal", segs=8, r_top=0.6)
    p.cyl(1.0, 0.28, loc=(0, 0, 2.35), sw="gear", segs=12)
    for k in range(16):                                                    # slewing ring teeth
        a = 2 * math.pi * k / 16
        p.box((0.16, 0.12, 0.28), (math.cos(a) * 1.03, math.sin(a) * 1.03, 2.35), rot=(0, 0, math.degrees(a)), sw="gear", base=True)
    p.box((1.6, 1.5, 0.95), (0.05, 0.1, 2.63), sw="cab", base=True)
    p.box((1.8, 1.7, 0.12), (0.05, 0.1, 3.48), sw="roof", base=True)
    p.box((0.5, 0.06, 0.4), (-0.1, -0.67, 2.95), sw=WINDOW, base=True, glow=True)
    # big drive gear on the south face, meshing with the ring
    p.cyl(0.62, 0.14, loc=(0.2, -0.85, 1.4), rot=(90, 0, 0), sw="gear", segs=12)
    for k in range(12):
        a = 2 * math.pi * k / 12
        p.box((0.14, 0.14, 0.16), (0.2 + math.cos(a) * 0.66, -0.92, 1.4 + math.sin(a) * 0.66), rot=(0, -math.degrees(a), 0), sw="gear")
    p.cyl(0.16, 0.2, loc=(0.2, -0.85, 1.4), rot=(90, 0, 0), sw="brass", segs=6)
    p.box((0.6, 1.2, 0.7), (0.85, 0.1, 2.63), sw="iron", base=True)        # counterweight (east)
    return p


@tier("S")
def crane_work_lamp():
    """Gas work lamp on a bracket at the crane base's south-west corner (3.0..3.6 m)."""
    p = Prop("SM_CraneWorkLamp")
    p.box((0.06, 0.3, 0.06), (0, 0.1, 0.5), sw=IRON_DARK, base=True)
    p.cyl(0.12, 0.26, loc=(0, -0.05, 0.12), sw=LAMP, segs=6, glow=True)
    p.cyl(0.14, 0.1, loc=(0, -0.05, 0.38), sw=BRASS, segs=6, r_top=0.05)
    p.socket("Lamp", (0, -0.05, 0.25))
    return p


def _crate(p, size, loc, rot=0.0, sw=CRATE, slat=WOOD_DARK):
    w, d, h = size
    p.box(size, loc, rot=(0, 0, rot), sw=sw, base=True)
    p.box((w + 0.02, d + 0.02, 0.08), (loc[0], loc[1], loc[2] + h * 0.15), rot=(0, 0, rot), sw=slat, base=True)
    p.box((w + 0.02, d + 0.02, 0.08), (loc[0], loc[1], loc[2] + h * 0.78), rot=(0, 0, rot), sw=slat, base=True)


@tier("S")
def crate_stack():
    p = Prop("SM_CrateStack")
    _crate(p, (0.78, 0.78, 0.8), (-0.38, -0.3, 0))
    _crate(p, (0.75, 0.75, 0.75), (0.4, 0.32, 0), rot=6, sw=WOOD_LIGHT)
    _crate(p, (0.72, 0.72, 0.7), (-0.15, 0.05, 0.8), rot=-8)
    return p


@tier("S")
def crate():
    p = Prop("SM_Crate")
    _crate(p, (1.05, 1.05, 1.05), (0, 0, 0), sw=WOOD_LIGHT)
    return p


@tier("M")
def barrels():
    p = Prop("SM_Barrels")
    for x, sw in ((-0.33, WOOD_RED), (0.33, WOOD)):
        p.lathe([(0.27, 0.0), (0.33, 0.25), (0.34, 0.5), (0.33, 0.75), (0.27, 0.98)], loc=(x, 0, 0), sw=sw, segs=8)
        for z in (0.18, 0.78):
            ring(p, 0.335, z, IRON_DARK, h=0.06, segs=8, loc=(x, 0))
    return p


@tier("S")
def winch():
    p = Prop("SM_Winch")
    for x in (-0.48, 0.48):
        p.box((0.1, 0.9, 0.75), (x, 0, 0), sw=IRON, base=True, taper=0.7)
    p.cyl(0.28, 0.86, loc=(-0.43, 0, 0.55), rot=(0, 90, 0), sw=ROPE, segs=8)
    p.box((0.06, 0.06, 0.4), (0.56, -0.15, 0.55), sw=BRASS, base=True)
    p.box((0.3, 0.06, 0.06), (0.56, -0.15, 0.93), sw=WOOD_DARK)
    return p


@tier("S")
def hand_cart():
    p = Prop("SM_HandCart")
    p.box((1.2, 0.75, 0.1), (0, 0, 0.42), sw=WOOD, base=True)
    for y in (-0.42, 0.42):                       # G3 QA r1: wooden wheels with brass hubs (read as a black hole before)
        p.cyl(0.3, 0.08, loc=(0.15, y, 0.3), rot=(90, 0, 0), sw=WOOD_LIGHT, segs=8)
        p.cyl(0.08, 0.1, loc=(0.15, y - 0.02 * (1 if y < 0 else -1), 0.3), rot=(90, 0, 0), sw=BRASS, segs=6)
    p.box((0.08, 0.08, 0.4), (-0.55, 0, 0.1), sw=IRON_DARK, base=True)
    p.tube([(0.6, -0.3, 0.5), (0.95, -0.3, 0.85)], 0.03, sw=WOOD_DARK, sides=3)
    p.tube([(0.6, 0.3, 0.5), (0.95, 0.3, 0.85)], 0.03, sw=WOOD_DARK, sides=3)
    p.box((0.5, 0.45, 0.35), (-0.2, 0.0, 0.52), sw=BURLAP, base=True, wonk=6)
    return p


@tier("M")
def lift_cage():
    """Cargo-lift cage down the tower (off screen by agreement)."""
    p = Prop("SM_LiftCage")
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box((0.12, 0.12, 3.2), (sx * 1.1, sy * 1.1, 0), sw=IRON_DARK, base=True)
    for z in (0.0, 2.9):
        p.box((2.4, 2.4, 0.15), (0, 0, z), sw=IRON, base=True)
    for sx in (-1, 1):
        p.box((0.04, 2.2, 2.2), (sx * 1.1, 0, 0.4), sw=STEEL_BLUE, base=True)
    p.box((2.2, 0.04, 2.2), (0, 1.1, 0.4), sw=STEEL_BLUE, base=True)
    p.cyl(0.25, 0.25, loc=(0, 0, 3.05), rot=(90, 0, 0), sw=BRASS, segs=8)
    return p


@tier("S")
def wind_mast():
    """Wind mast with a vertical pennant (no text). Revision 1 r1: 2.7 m; the copper airship vane (SM_WindVane) turns at
    2.75 m, between the crane gear (top 2.0 m) and the crane work lamp (3.0..3.6 m), where the camera sees it."""
    p = Prop("SM_WindMast")
    p.box((0.4, 0.4, 0.08), sw=IRON_DARK, base=True)
    p.cyl(0.07, 2.52, loc=(0, 0, 0.08), sw=TEAL, segs=4, r_top=0.05)               # Rev 1 r1 (QA 5): 2.7 m
    p.cyl(0.09, 0.08, loc=(0, 0, 2.6), sw=BRASS, segs=6)
    p.prism([(0, 0), (0.42, 0), (0.42, -1.1), (0.21, -0.85), (0, -1.1)], 0.03, loc=(0.08, -0.05, 2.45), sw=RED)
    return p


# ====================================================================== South (camera side, <= 1.1 m)
@tier("S")
def south_railing():
    """Open iron railing, 13 m, top rail 0.9 m; the posts are separate props every 2 m. Rev 1 r3 (QA 5): the
    pneumatic tube is the separate SM_PneumaticTube, which casts no shadow, so the rail shadow is the thin band it was
    before the tube. North face y -7.76: shadow end -7.76 + 1.34 * 0.92 = -6.53."""
    p = Prop("SM_SouthRailing")
    L = 13.0
    p.tube([(-L / 2, 0, 0.88), (L / 2, 0, 0.88)], 0.04, sw=IRON_DARK, sides=4)
    return p


@tier("M")        # 13 m tube with glass windows
def pneumatic_tube():
    """Pneumatic tube under the south top rail (z 0.66..0.84, d 0.18): brass, with 0.4 m bright teal glass windows
    every 2 m (centres at local x 1.1 + 2k: between the posts on both instances) and a white highlight. Casts no
    shadow (SteampunkBuilder NoShadow; Blender preview visible_shadow off). Capsules: SM_TubeCapsule."""
    p = Prop("SM_PneumaticTube")
    L, TZ = 13.0, 0.75
    p.cyl(0.09, L, loc=(-L / 2, 0, TZ), rot=(0, 90, 0), sw=BRASS, segs=6)
    for k in range(-3, 3):
        x = 1.1 + 2 * k
        p.cyl(0.098, 0.4, loc=(x - 0.2, 0, TZ), rot=(0, 90, 0), sw=VERDIGRIS, segs=6)
        p.box((0.36, 0.035, 0.02), (x, -0.03, TZ + 0.094), sw=STEAM)
        for e in (-0.22, 0.22):
            ring(p, 0.11, TZ, BRASS_LIGHT, h=0.04, segs=6, loc=(x + e - 0.02, 0), rot=(0, 90, 0))
    return p


@tier("S")
def rail_lantern():
    """Railing post topped with a small caged lantern, 1.1 m in total."""
    p = Prop("SM_RailLantern")
    p.box((0.16, 0.16, 0.06), sw=IRON_DARK, base=True)
    p.cyl(0.06, 0.78, loc=(0, 0, 0.06), sw=TEAL, segs=4)
    p.cyl(0.1, 0.18, loc=(0, 0, 0.84), sw=LAMP, segs=6, glow=True)
    p.cyl(0.12, 0.08, loc=(0, 0, 1.02), sw=BRASS, segs=6, r_top=0.04)
    _gear(p, 0.1, 0.05, (0, 0, 0.77), BRASS, teeth=6, axis="z")          # Rev 1: gear crown under the lantern (top stays 1.10)
    p.socket("Lantern", (0, 0, 0.93))
    return p


@tier("S")
def rail_post():
    p = Prop("SM_RailPost")
    p.box((0.16, 0.16, 0.06), sw=IRON_DARK, base=True)
    p.cyl(0.055, 0.8, loc=(0, 0, 0.06), sw=TEAL, segs=4)
    _gear(p, 0.09, 0.05, (0, 0, 0.78), BRASS, teeth=6, axis="z")          # Rev 1: gear crown
    p.sphere(0.07, loc=(0, 0, 0.88), sw=BRASS)
    return p


@tier("S")
def ballast_bags():
    """Three sand ballast bags, <= 0.45 m (front row <= 0.6 m)."""
    p = Prop("SM_BallastBags")
    for x, y, z, s in ((-0.36, 0.02, 0.0, 1.0), (0.34, -0.03, 0.0, 0.95), (0.0, 0.0, 0.22, 0.9)):
        p.blob(0.3 * s, loc=(x, y, z + 0.13), sw=BURLAP, scale=(1.25, 0.95, 0.6), sub=1, jitter=0.1)
    return p


@tier("S")
def tool_chest():
    p = Prop("SM_ToolChest")
    p.box((0.95, 0.45, 0.42), sw=RED, base=True)
    p.box((0.98, 0.48, 0.1), (0, 0, 0.42), sw=RED_DARK, base=True, taper=0.95)
    p.box((0.2, 0.04, 0.12), (0, -0.25, 0.3), sw=BRASS, base=True)
    p.box((0.4, 0.05, 0.03), (0, 0, 0.53), sw=IRON_DARK, base=True)
    p.box((0.34, 0.05, 0.02), (0.18, 0.12, 0.52), rot=(0, 0, 20), sw=BRASS_LIGHT, base=True)     # Rev 1: brass wrench lying flat
    p.prism([(0, 0), (0.1, 0.0), (0.1, 0.05), (0.06, 0.03), (0.04, 0.07), (0, 0.07)], 0.02, loc=(0.32, 0.17, 0.52),
            rot=(90, 0, 20), sw=BRASS_LIGHT)                                                     # open jaw (top 0.55)
    return p


@tier("S")
def hose_reel():
    """Fire hose reel, 1.0 x 0.45 x 0.9 m (north face at y -7.275: shadow stops at -6.07)."""
    p = Prop("SM_HoseReel")
    for x in (-0.44, 0.44):
        p.box((0.06, 0.4, 0.5), (x, 0, 0), sw=IRON_DARK, base=True, taper=0.5)
        ring(p, 0.38, 0.5, BRASS, h=0.05, segs=6, loc=(x - 0.03, 0), rot=(0, 90, 0))     # Rev 1: brass spoked flanges
        p.box((0.04, 0.05, 0.7), (x - 0.03, 0, 0.5), rot=(45 if x < 0 else -45, 0, 0), sw=BRASS_LIGHT)
    p.cyl(0.3, 0.8, loc=(-0.4, 0, 0.5), rot=(0, 90, 0), sw=RED_DARK, segs=8)
    p.cyl(0.33, 0.6, loc=(-0.3, 0, 0.5), rot=(0, 90, 0), sw=CREAM, segs=8)
    p.box((0.12, 0.08, 0.08), (0.5, -0.1, 0.5), sw=BRASS)
    p.cyl(0.09, 0.05, loc=(0.48, 0.06, 0.62), rot=(0, 90, 0), sw=CREAM, segs=6)          # Rev 1: side gauge (plain face)
    return p


# ====================================================================== Steam (G3): soft puffs, Sway flutter, no shadows
def _puffs(p, pts, pivot, sw=STEAM):
    """Rising steam puffs [(x, y, z, r)]; they flutter upward from `pivot` (Sway, kind 1)."""
    with p.swaying(pivot, max(0.3, max(q[2] for q in pts) - pivot + 0.3), 0.6, 1.0, up=True):
        for i, (x, y, z, r) in enumerate(pts):
            p.blob(r, loc=(x, y, z - r * 0.55), sw=sw if i else CREAM, scale=(1.2, 1.0, 0.85), sub=1, jitter=0.1)


@tier("M")
def steam_exhaust():
    """Short puff from the stern exhaust mouth (placed at world (-11.0, 9.6, 3.0)), west of the envelope (x >= -10):
    rising almost straight up, a little north, so on screen it stays off the distant airship; cut by the top edge."""
    p = Prop("SM_SteamExhaust")
    # G3: rises almost straight up and a little north; drifting west it sat on the distant airship on screen
    _puffs(p, [(-0.06, 0.05, 0.08, 0.11), (-0.12, 0.16, 0.22, 0.14), (-0.16, 0.3, 0.36, 0.15)], 0.0)
    return p


@tier("M")
def steam_stack():
    """Steam column from the boiler stack top (placed at world (-17.2, 8.0, 14.0)), drifting north-west, away from
    the arena; off the top of the battle screen, seen in the overview."""
    p = Prop("SM_SteamStack")
    _puffs(p, [(0.0, 0.0, 0.4, 0.45), (-0.4, 0.3, 1.2, 0.7), (-1.0, 0.7, 2.2, 0.9), (-1.8, 1.2, 3.3, 1.0)], 0.0)
    return p


# ====================================================================== Overhead lines (built in world coordinates)
@tier("S")
def mooring_lines():
    """Mooring lines from the envelope to the tower and to the apron bollards (zone map 머리 위). Placed at the
    origin, so the points are world positions; every point is at y >= +7.4 and <= 4.6 m on the apron side,
    so on screen they land north of the arena (point at height h shows ~0.9 h further north)."""
    p = Prop("SM_MooringLines")
    lines = [
        [(-9.6, 10.4, 6.6), (-13.5, 10.6, 8.0), (-16.2, 10.6, 9.5)],          # envelope nose -> tower
        [(-7.5, 8.6, 4.4), (-9.6, 8.0, 2.0), (-11.0, 7.45, 0.55)],            # belly -> bollard x -11
        [(-5.0, 8.3, 4.1), (-5.3, 7.9, 2.2), (-5.5, 7.45, 0.55)],             # belly -> bollard x -5.5
        [(5.0, 8.3, 4.1), (5.3, 7.9, 2.2), (5.5, 7.45, 0.55)],                # belly -> bollard x +5.5
    ]
    for pts in lines:
        p.tube(pts, 0.035, sw=ROPE, sides=3)
    return p


# ====================================================================== Revision 1: imagination boost
# User: "니가 어울리는방향으로 추가해서진행해" (PRODUCTION.md zone map note "Revision 1 zone-map additions").
# Moving parts are separate props built around their pivot (origin = rotation centre, not floor contact) and are
# animated in Unity by SteampunkMotion (Assets/Art/Steampunk/SteampunkMotion.cs); steam_scene.build() keeps all
# their faces (SPIN_PROPS: no hidden-face cull, they turn).
@tier("S")
def propeller_blades():
    """Four brass blades on a gear hub, origin = hub centre (placed on SM_Propeller's hub, z 1.3); spins about x."""
    p = Prop("SM_PropellerBlades")
    _gear(p, 0.16, 0.1, (0.12, 0, 0), BRASS, teeth=4, axis="x")
    p.cyl(0.1, 0.14, loc=(0.17, 0, 0), rot=(0, 90, 0), sw=BRASS_LIGHT, segs=6, r_top=0.03)
    for k in range(4):
        p.box((0.06, 0.3, 0.95), (0.08, 0, 0), rot=(45 + 90 * k, 18, 0), sw=BRASS_LIGHT)
    return p


@tier("S")
def governor():
    """Fly-ball governor column on top of the gas tank rack (placed (-13.9, 7.6, 2.5)); the balls are SM_GovernorSpin."""
    p = Prop("SM_Governor")
    p.cyl(0.15, 0.06, sw=IRON_DARK, segs=8)
    p.cyl(0.045, 0.72, loc=(0, 0, 0.06), sw=BRASS, segs=6)
    p.sphere(0.07, loc=(0, 0, 0.8), sw=BRASS_LIGHT)
    return p


@tier("S")
def governor_spin():
    """Two brass balls on arms + collar, origin on the column at 2.95 m (0.45 above the rack top); spins about z."""
    p = Prop("SM_GovernorSpin")
    p.cyl(0.07, 0.1, loc=(0, 0, 0.1), sw=BRASS, segs=6)
    for sx in (-1, 1):
        p.tube([(0, 0, 0.16), (sx * 0.27, 0, -0.08)], 0.02, sw=BRASS, sides=4)
        p.tube([(0, 0, -0.18), (sx * 0.24, 0, -0.1)], 0.015, sw=IRON_DARK, sides=3)
        p.sphere(0.13, loc=(sx * 0.31, 0, -0.1), sw=BRASS_LIGHT, segs=8)
    p.cyl(0.06, 0.06, loc=(0, 0, -0.21), sw=BRASS, segs=6)
    return p


@tier("S")
def gas_glass():
    """Glass segment on the gas pipe (pipe axis x, centre 0.26 m): the glowing gas shows through; pulses in Unity."""
    p = Prop("SM_GasGlass")
    p.cyl(0.17, 0.34, loc=(-0.17, 0, 0.26), rot=(0, 90, 0), sw=TEAL_DARK, segs=8, glow=True)
    for x in (-0.2, 0.15):
        p.cyl(0.2, 0.05, loc=(x, 0, 0.26), rot=(0, 90, 0), sw=BRASS, segs=8)
    return p


@tier("S")
def gas_glass_v():
    """Vertical glass segment on a pipe-bridge leg (between its brass rings, 0.85..1.25 m)."""
    p = Prop("SM_GasGlassV")
    p.cyl(0.17, 0.4, loc=(0, 0, 0.85), sw=TEAL_DARK, segs=8, glow=True)
    for z in (0.82, 1.22):
        p.cyl(0.2, 0.05, loc=(0, 0, z), sw=BRASS, segs=8)
    return p


DIAL_N = Vector((0.0, -math.sin(math.radians(65)), math.cos(math.radians(65))))   # dial normal, 25 deg up toward the camera
DIAL_U = Vector((0.0, math.cos(math.radians(65)), math.sin(math.radians(65))))    # "12 o'clock" in the dial plane
DIAL_C = Vector((0.0, 0.0, 0.47))


@tier("M")
def bridge_dial():
    """Clock-style brass pressure dial over the pipe bridge (placed (0, 8.55, 2.5)), d 0.9, ticks only, no numbers;
    brass filigree brackets. Top 3.38 m (envelope belly 3.6 m). The needle is SM_DialNeedle."""
    p = Prop("SM_BridgeDial")
    p.cyl(0.08, 0.12, sw=BRASS, segs=6)
    for sx in (-1, 1):                         # Rev 1 r1 (QA 10): slim brass struts (the filigree prisms read as a cream lump)
        p.tube([(sx * 0.3, 0, 0.0), (sx * 0.4, -0.02, 0.18), (sx * 0.38, -0.06, 0.35)], 0.025, sw=BRASS, sides=4)
    p.cyl(0.45, 0.08, loc=tuple(DIAL_C - DIAL_N * 0.04), rot=(65, 0, 0), sw=BRASS, segs=14)
    p.cyl(0.39, 0.06, loc=tuple(DIAL_C + DIAL_N * 0.02), rot=(65, 0, 0), sw=CREAM, segs=14)
    R = Vector((1, 0, 0))
    for k in range(12):                                                    # tick marks only
        a = 2 * math.pi * k / 12
        q = DIAL_C + DIAL_N * 0.085 + (R * math.cos(a) + DIAL_U * math.sin(a)) * 0.32
        p.box((0.05, 0.05, 0.05) if k % 3 else (0.07, 0.07, 0.07), tuple(q), rot=(65, 0, 0), sw=RUBBER)
    return p


@tier("S")
def dial_needle():
    """Red needle + hub, origin at the dial centre just in front of the face; swings in the dial plane."""
    p = Prop("SM_DialNeedle")
    p.box((0.045, 0.3, 0.025), tuple(DIAL_U * 0.12), rot=(65, 0, 0), sw=RED)
    p.cyl(0.045, 0.05, loc=tuple(-DIAL_N * 0.02), rot=(65, 0, 0), sw=BRASS_LIGHT, segs=6)
    return p


@tier("S")
def flow_meter():
    """Brass-caged flow meter on the east pipe-bridge leg top (placed (1.35, 8.55, 2.46)), 0.35 m; the paddle wheel
    inside is SM_FlowPaddle; the fill hose leaves from its top (2.81 m)."""
    p = Prop("SM_FlowMeter")
    p.cyl(0.16, 0.05, sw=BRASS, segs=8)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p.box((0.03, 0.03, 0.26), (math.cos(a) * 0.14, math.sin(a) * 0.14, 0.05), sw=BRASS, base=True)
    p.cyl(0.16, 0.05, loc=(0, 0, 0.3), sw=BRASS, segs=8)
    return p


@tier("S")
def flow_paddle():
    """Teal paddle wheel inside the flow meter cage, origin at its centre (2.635 m); spins about z."""
    p = Prop("SM_FlowPaddle")
    p.cyl(0.02, 0.24, loc=(0, 0, -0.12), sw=IRON_DARK, segs=4)
    for k in range(4):
        p.box((0.24, 0.025, 0.17), (0, 0, 0), rot=(0, 0, 45 * k), sw=SKY)
    return p


@tier("S")
def armillary_rod():
    """Rod from the envelope belly + glowing amber core of the armillary sphere, origin = sphere centre (placed
    (-4.0, 8.3, 3.0): rings reach 2.4..3.6 m, rod into the belly at ~3.77 m)."""
    p = Prop("SM_ArmillaryRod")
    p.cyl(0.03, 0.4, loc=(0, 0, 0.55), sw=BRASS, segs=4)
    p.cyl(0.08, 0.06, loc=(0, 0, 0.6), sw=BRASS, segs=6)
    p.cyl(0.018, 1.1, loc=(0, 0, -0.55), sw=BRASS_LIGHT, segs=4)
    p.sphere(0.13, sw=AMBER, segs=8, glow=True)
    return p


@tier("S")
def armillary_ring1():
    """Outer armillary ring (r 0.6) in the x-z plane, spins about z (globe turn)."""
    p = Prop("SM_ArmillaryRing1")
    _hoop(p, 0.6, 0.06, (0, 0, 0), (90, 0, 0), BRASS)
    return p


@tier("S")
def armillary_ring2():
    """Middle armillary ring (r 0.51), horizontal, tumbles about x."""
    p = Prop("SM_ArmillaryRing2")
    _hoop(p, 0.51, 0.05, (0, 0, 0), (0, 0, 0), COPPER)
    return p


@tier("S")
def armillary_ring3():
    """Inner armillary ring (r 0.43) in the y-z plane, tumbles about y."""
    p = Prop("SM_ArmillaryRing3")
    _hoop(p, 0.43, 0.05, (0, 0, 0), (0, 90, 0), BRASS_LIGHT)
    return p


@tier("M")
def gondola_drive():
    """Exposed brass drive shaft along the gondola's south side above the cabin windows (shaft y 9.35, z 2.05;
    placed at the gondola origin (-1.5, 10.65)), broken at the gangway door (world x -1.4..+1.4), posts down to the
    deck edge, gear housings at world x -8.0, -5.85, +4.5 (the -5.85 box sits between two cabin windows, clear of
    the armillary sphere at x -4.0). The turning gears are SM_GondolaGear."""
    p = Prop("SM_GondolaDrive")
    Y, Z = -1.3, 2.05
    for x0, x1 in ((-9.0, 0.1), (2.9, 9.0)):
        p.cyl(0.075, x1 - x0, loc=(x0, Y, Z), rot=(0, 90, 0), sw=BRASS, segs=6)
    for x in (-8.8, -6.5, -4.35, 0.0, 3.6, 6.0, 8.8):              # posts clear of the cabin windows
        p.cyl(0.05, Z - 0.98, loc=(x, Y, 0.98), sw=IRON_DARK, segs=4)
    for x in (-6.5, -4.35, 6.0):              # Rev 1 r3 (QA 1): flat brass collars on the shaft (no tall dark blocks)
        p.cyl(0.11, 0.12, loc=(x - 0.06, Y, Z), rot=(0, 90, 0), sw=BRASS_LIGHT, segs=6)
    return p


@tier("M")        # Rev 1 r1: a 0.7 m gear with 10 big teeth and spokes, no cull (it turns) - medium mechanical part
def gondola_gear():
    """Brass drive gear on the gondola shaft, faces south (axis y), origin = gear centre; 10 big teeth, a solid brass
    web with a raised rim and a brass boss (Rev 1 r3, QA 1: no dark holes or caps - the old spokes + dark hub read as
    a little figure). Meshes east-west with SM_GondolaPinion beside it."""
    p = Prop("SM_GondolaGear")
    _gear(p, 0.3, 0.07, (0, 0, 0), BRASS, teeth=10, axis="y")
    _hoop(p, 0.25, 0.05, (0, -0.045, 0), (90, 0, 0), BRASS_LIGHT, segs=10)
    p.cyl(0.08, 0.06, loc=(0, -0.04, 0), rot=(90, 0, 0), sw=BRASS_LIGHT, segs=6)
    return p


@tier("M")
def gondola_pinion():
    """Smaller copper gear meshing BESIDE SM_GondolaGear (east-west, same height, centres 0.58 m apart), 8 big teeth,
    solid web, brass boss; turns the other way, faster."""
    p = Prop("SM_GondolaPinion")
    _gear(p, 0.18, 0.07, (0, 0, 0), COPPER, teeth=8, axis="y")
    p.cyl(0.06, 0.06, loc=(0, -0.04, 0), rot=(90, 0, 0), sw=BRASS_LIGHT, segs=6)
    p.cyl(0.04, 0.3, loc=(0, 0.0, 0), rot=(-90, 0, 0), sw=BRASS, segs=4)            # stub axle back into the cabin wall
    return p


@tier("S")
def capstan_flywheel():
    """Horizontal spoked flywheel over a capstan (z 0.9..1.2), origin = wheel centre (1.05 m); spins about z."""
    p = Prop("SM_CapstanFlywheel")
    _hoop(p, 0.42, 0.1, (0, 0, 0), (0, 0, 0), IRON, segs=10)
    for k in range(3):
        p.box((0.8, 0.05, 0.05), (0, 0, 0), rot=(0, 0, 60 * k), sw=BRASS)
    p.cyl(0.07, 0.25, loc=(0, 0, -0.18), sw=BRASS_LIGHT, segs=6)
    return p


@tier("S")
def envelope_lantern():
    """Cold-glowing gas lantern on a chain under the envelope belly (placed bottom at 2.9 m; the chain runs up into
    the belly). Teal gas light, not a flame. Sways (Festival shader sway, pivot at the chain top)."""
    p = Prop("SM_EnvelopeLantern")
    with p.swaying(1.6, 1.6, 0.6, 0.0):
        p.cyl(0.08, 0.05, sw=BRASS, segs=6)
        p.cyl(0.15, 0.28, loc=(0, 0, 0.05), sw=VERDIGRIS, segs=6, glow=True)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            p.box((0.025, 0.025, 0.3), (math.cos(a) * 0.16, math.sin(a) * 0.16, 0.04), sw=BRASS, base=True)
        p.cyl(0.18, 0.08, loc=(0, 0, 0.33), sw=BRASS, segs=6, r_top=0.05)
        p.cyl(0.015, 1.2, loc=(0, 0, 0.41), sw=IRON_DARK, segs=3)
    return p


@tier("S")
def signal_lamp():
    """Shuttered signal lamp on a bracket off the mooring tower's south-east leg (placed (-15.2, 9.6, 2.6), top 3.22 m),
    lens toward the gondola (+x). Slow fade in Unity (>= 3 s, no blinking, no code)."""
    p = Prop("SM_SignalLamp")
    p.box((0.42, 0.4, 0.5), sw=IRON, base=True)
    p.box((0.5, 0.48, 0.1), (0, 0, 0.5), sw=BRASS, base=True, taper=0.8)
    p.cyl(0.19, 0.07, loc=(0.2, 0, 0.27), rot=(0, 90, 0), sw=LAMP, segs=8, glow=True)
    _hoop(p, 0.27, 0.07, (0.26, 0, 0.27), (0, 90, 0), AMBER, segs=10)               # Rev 1 r1 (QA 7): glowing halo ring
    for z in (0.17, 0.37):
        p.box((0.03, 0.4, 0.025), (0.3, 0, z), sw=IRON_DARK)
    p.tube([(-0.2, 0, 0.3), (-0.3, -0.25, 0.3), (-0.35, -0.45, 0.3)], 0.04, sw=IRON_DARK, sides=4)
    return p


@tier("S")
def semaphore_mast():
    """Semaphore mast at the tower plinth edge (placed (-15.3, 9.2)), 3.3 m; the arms are SM_SemaphoreArm."""
    p = Prop("SM_SemaphoreMast")
    p.box((0.3, 0.3, 0.1), sw=IRON_DARK, base=True)
    p.cyl(0.06, 3.15, loc=(0, 0, 0.1), sw=TEAL, segs=4)
    p.sphere(0.07, loc=(0, 0, 3.27), sw=BRASS)
    for z in (2.3, 2.95):
        p.cyl(0.06, 0.08, loc=(0, -0.04, z), rot=(90, 0, 0), sw=BRASS, segs=6)
    return p


@tier("S")
def semaphore_arm():
    """Semaphore arm (red with a cream band), pivot at the origin on the mast's south face, points east (+x)."""
    p = Prop("SM_SemaphoreArm")
    # Rev 1 r1 (QA 7): brass arm with a black band and a round black end plate (red read as the tower pennants)
    p.box((0.72, 0.04, 0.1), (0.38, 0, 0), sw=BRASS)
    p.box((0.12, 0.045, 0.11), (0.5, 0, 0), sw=RUBBER)
    p.cyl(0.14, 0.035, loc=(0.85, 0.02, 0), rot=(90, 0, 0), sw=RUBBER, segs=8)
    _hoop(p, 0.14, 0.03, (0.85, 0.0, 0), (90, 0, 0), BRASS_LIGHT, segs=8)
    p.cyl(0.09, 0.04, loc=(-0.1, 0.02, 0), rot=(90, 0, 0), sw=IRON_DARK, segs=6)
    return p


@tier("M")        # a 1.4 m wheel on screen: medium prop by size
def crane_big_gear():
    """Crane-base gear wheel d 1.4 (placed centre (16.1, 6.8, 1.3), z 0.6..2.0, x 15.4..16.8), faces south, axle back
    into the crane base; spins slowly."""
    p = Prop("SM_CraneBigGear")
    _gear(p, 0.62, 0.15, (0, 0, 0), BRASS, teeth=14, axis="y", hub_sw=IRON_DARK)
    for k in range(4):
        p.box((1.1, 0.17, 0.09), (0, -0.01, 0), rot=(0, 45 * k, 0), sw=BRASS_LIGHT)
    p.cyl(0.08, 0.3, loc=(0, 0.05, 0), rot=(-90, 0, 0), sw=IRON_DARK, segs=6)
    return p


@tier("S")
def wind_vane():
    """Copper airship weather vane on the wind mast top (placed (15.6, 6.5, 2.75), yaw 180: nose west, body inside the
    screen, side profile to the camera), radius <= 0.26 so it never reaches x < 15.3; below the crane work lamp."""
    p = Prop("SM_WindVane")
    p.cyl(0.025, 0.15, loc=(0, 0, -0.1), sw=BRASS, segs=4)
    p.sphere(0.09, loc=(0.02, 0, 0.07), sw=COPPER, scale=(2.6, 1.0, 1.0), segs=8)
    p.prism([(0, 0), (0.1, 0.0), (0.0, 0.11)], 0.02, loc=(-0.16, 0, 0.07), rot=(90, 0, 180), sw=COPPER)   # tail: radius 0.26 -> x >= 15.34
    p.box((0.08, 0.06, 0.04), (0.04, 0, -0.03), sw=BRASS_LIGHT)
    return p


@tier("S")
def tube_receiver():
    """Pneumatic-tube receiver on the south rail (placed (+-11.0, -7.5)), 0.5 x 0.45 x 0.88 m; north face -7.275,
    shadow end -6.10. Brass box, wide funnel mouth, a small bell."""
    p = Prop("SM_TubeReceiver")
    # Rev 1 r1 (QA 6): lighter brass body and a wide brass funnel mouth with a small bell, no dark navy top; top 0.88 m
    p.box((0.5, 0.45, 0.56), sw=BRASS, base=True, taper=0.9)
    p.box((0.52, 0.47, 0.05), (0, 0, 0.56), sw=COPPER, base=True)
    p.lathe([(0.12, 0.0), (0.2, 0.1), (0.23, 0.16)], loc=(0, 0, 0.61), sw=BRASS_LIGHT, segs=8, cap_top=False)
    p.cyl(0.13, 0.02, loc=(0, 0, 0.62), sw=IRON_DARK, segs=8)                       # mouth opening
    p.sphere(0.06, loc=(0, 0.14, 0.82), sw=BRASS_LIGHT)
    p.cyl(0.1, 0.16, loc=(0, -0.08, 0.75), rot=(90, 0, 0), sw=BRASS, segs=6)
    return p


@tier("S")
def tube_capsule():
    """Brass capsule riding the pneumatic tube (r 0.1 over the 0.09 glass tube), origin = centre; slides along x."""
    p = Prop("SM_TubeCapsule")
    p.cyl(0.1, 0.3, loc=(-0.15, 0, 0), rot=(0, 90, 0), sw=BRASS_LIGHT, segs=6)
    ring(p, 0.105, 0.0, COPPER, h=0.05, segs=6, loc=(-0.02, 0), rot=(0, 90, 0))
    return p


@tier("S")
def telegraph():
    """Engine-order telegraph by the south rail (placed (-1.0, -7.59)), 0.4 x 0.28 x 0.98 m. Rev 1 QA-by-eye: the first
    version (round dial facing the camera, two dark ticks, red knob in the middle) read as a little face, which hard
    rule 1 forbids - so the dial now lies tilted up like a deck instrument with ticks only along its upper arc, and
    the single lever (SM_TelegraphLever) stands at the east side. North face -7.45: shadow end -6.13."""
    p = Prop("SM_Telegraph")
    p.box((0.4, 0.28, 0.08), sw=IRON_DARK, base=True)
    p.cyl(0.08, 0.6, loc=(0, 0, 0.08), sw=BRASS, segs=6, r_top=0.06)
    n = Vector((0.0, -math.sin(math.radians(55)), math.cos(math.radians(55))))     # dial normal: south and up, toward the camera
    u = Vector((0.0, math.cos(math.radians(55)), math.sin(math.radians(55))))      # dial "up" in its plane
    c0 = Vector((0.0, 0.0, 0.68))
    p.cyl(0.19, 0.1, loc=tuple(c0), rot=(55, 0, 0), sw=BRASS, segs=10)              # dial housing, tilted up
    p.cyl(0.155, 0.03, loc=tuple(c0 + n * 0.1), rot=(55, 0, 0), sw=CREAM, segs=10)
    for k in range(5):                                                               # ticks on the upper arc only
        a = math.radians(30 + 30 * k)
        q = c0 + n * 0.135 + (Vector((1, 0, 0)) * math.cos(a) + u * math.sin(a)) * 0.12
        p.box((0.025, 0.025, 0.025), tuple(q), rot=(55, 0, 0), sw=RUBBER)
    p.cyl(0.04, 0.12, loc=(0.18, 0, 0.66), rot=(0, 90, 0), sw=IRON_DARK, segs=6)    # lever hub on the east side
    return p


@tier("S")
def telegraph_lever():
    """Telegraph lever on the east side hub, pivot at the origin (world (-0.76, -7.59, 0.66)); handle up, brass grip
    with a red tip; swings now and then about x."""
    p = Prop("SM_TelegraphLever")
    p.box((0.03, 0.03, 0.26), (0, 0, 0.13), sw=IRON_DARK)
    p.cyl(0.03, 0.08, loc=(0, 0, 0.24), sw=BRASS_LIGHT, segs=6)
    p.sphere(0.03, loc=(0, 0, 0.33), sw=RED)
    return p


@tier("S")
def calliope_puff():
    """One steam puff over a calliope pipe (origin at the pipe mouth); scaled in a short burst by SteampunkMotion
    so the pipes puff one after another. Stays at x <= -15.36."""
    p = Prop("SM_CalliopePuff")
    p.blob(0.1, loc=(-0.02, 0, 0.1), sw=CREAM, scale=(1.2, 1.0, 0.9), sub=1, jitter=0.1)
    p.blob(0.08, loc=(-0.05, 0.02, 0.24), sw=STEAM, scale=(1.2, 1.0, 0.9), sub=1, jitter=0.1)
    return p


PROPS = {
    "SM_DeckFloor": deck_floor,
    "SM_Apron": apron,
    "SM_MachineBase": machine_base,
    "SM_TowerPlinth": tower_plinth,
    "SM_DeckEdgeTruss": deck_edge_truss,
    "SM_CloudSea": cloud_sea,
    "SM_Gondola": gondola,
    "SM_Envelope": envelope,
    "SM_Propeller": propeller,
    "SM_StemExhaust": stem_exhaust,
    "SM_Gangway": gangway,
    "SM_PipeBridgeLeg": pipe_bridge_leg,
    "SM_PipeBridgeBeam": pipe_bridge_beam,
    "SM_GasPipe": gas_pipe,
    "SM_GasPipeLink": gas_pipe_link,
    "SM_FillHose": fill_hose,
    "SM_Bollard": bollard,
    "SM_Capstan": capstan,
    "SM_NorthRailing": north_railing,
    "SM_CagedLampLow": caged_lamp_low,
    "SM_CraneJib": crane_jib,
    "SM_CraneLoad": crane_load,
    "SM_CraneHookLine": crane_hook_line,
    "SM_GasBuoy": gas_buoy,
    "SM_DistantAirship": distant_airship,
    "SM_BoilerHouse": boiler_house,
    "SM_BoilerFront": boiler_front,
    "SM_BoilerStack": boiler_stack,
    "SM_MooringTower": mooring_tower,
    "SM_TallGasLamp": tall_gas_lamp,
    "SM_GasTankRack": gas_tank_rack,
    "SM_CraneBase": crane_base,
    "SM_CraneWorkLamp": crane_work_lamp,
    "SM_CrateStack": crate_stack,
    "SM_Crate": crate,
    "SM_Barrels": barrels,
    "SM_Winch": winch,
    "SM_HandCart": hand_cart,
    "SM_LiftCage": lift_cage,
    "SM_WindMast": wind_mast,
    "SM_SouthRailing": south_railing,
    "SM_RailLantern": rail_lantern,
    "SM_RailPost": rail_post,
    "SM_BallastBags": ballast_bags,
    "SM_ToolChest": tool_chest,
    "SM_HoseReel": hose_reel,
    "SM_MooringLines": mooring_lines,
    "SM_SteamExhaust": steam_exhaust,
    "SM_SteamStack": steam_stack,
    # Revision 1 (imagination boost)
    "SM_PropellerBlades": propeller_blades,
    "SM_Governor": governor,
    "SM_GovernorSpin": governor_spin,
    "SM_GasGlass": gas_glass,
    "SM_GasGlassV": gas_glass_v,
    "SM_BridgeDial": bridge_dial,
    "SM_DialNeedle": dial_needle,
    "SM_FlowMeter": flow_meter,
    "SM_FlowPaddle": flow_paddle,
    "SM_ArmillaryRod": armillary_rod,
    "SM_ArmillaryRing1": armillary_ring1,
    "SM_ArmillaryRing2": armillary_ring2,
    "SM_ArmillaryRing3": armillary_ring3,
    "SM_GondolaDrive": gondola_drive,
    "SM_GondolaGear": gondola_gear,
    "SM_GondolaPinion": gondola_pinion,
    "SM_CapstanFlywheel": capstan_flywheel,
    "SM_EnvelopeLantern": envelope_lantern,
    "SM_SignalLamp": signal_lamp,
    "SM_SemaphoreMast": semaphore_mast,
    "SM_SemaphoreArm": semaphore_arm,
    "SM_CraneBigGear": crane_big_gear,
    "SM_WindVane": wind_vane,
    "SM_TubeReceiver": tube_receiver,
    "SM_TubeCapsule": tube_capsule,
    "SM_Telegraph": telegraph,
    "SM_TelegraphLever": telegraph_lever,
    "SM_CalliopePuff": calliope_puff,
    "SM_PneumaticTube": pneumatic_tube,
}
# props that turn / slide in Unity (SteampunkMotion): built without the hidden-face cull
SPIN_PROPS = {"SM_PropellerBlades", "SM_GovernorSpin", "SM_DialNeedle", "SM_FlowPaddle", "SM_ArmillaryRing1",
              "SM_ArmillaryRing2", "SM_ArmillaryRing3", "SM_GondolaGear", "SM_GondolaPinion", "SM_CapstanFlywheel", "SM_SemaphoreArm",
              "SM_CraneBigGear", "SM_WindVane", "SM_TubeCapsule", "SM_TelegraphLever",
              "SM_DistantAirship"}     # Rev 1 r1: the far airship drifts and read as an empty ring with the cull
TIERS = {name: getattr(fn, "tier", None) for name, fn in PROPS.items()}
BUDGET = {"S": 150, "M": 600, "L": 1500, "XL": 2000}
LANDMARK_PROPS = {"SM_Gondola": "Gondola", "SM_Envelope": "Envelope", "SM_BoilerHouse": "BoilerHouse",
                  "SM_BoilerFront": "BoilerHouse", "SM_BoilerStack": "BoilerHouse", "SM_CraneBase": "Crane", "SM_CraneJib": "Crane",
                  "SM_MooringTower": "MooringTower", "SM_GasTankRack": "GasTankRack", "SM_DeckFloor": "DeckFloor"}
