"""ModernCity assets (runs inside Blender). Each function returns an mc_kit.Asset, not yet built.

Harbor reuse: the clocktower (ApricotHarbor.blend `20_Clocktower`, x1.5), the street tree (`Apricot tree`), the
bench (`Promenade seat`) and the mooring bollards (`Mooring pair`) keep their harbor geometry; their palette UVs are
replaced by real UVs into the new painted sheets. Everything else is new, sized from the harbor layout.
"""
import bpy, math, os
from mathutils import Vector, Matrix
import mc_kit as K
import mc_regions as R
import mc_layout as L
from mc_kit import Asset, box_map, vehicle_map, one

HARBOR_BLEND = os.path.join(K.ROOT, "ArtSource", "ApricotHarbor", "ApricotHarbor.blend")
PLAZA_FBX = os.path.join(K.ROOT, "ArtSource", "ApricotHarbor", "Unoptimized", "Plaza", "PlazaQuays.fbx")
HARBOR_COLORS = os.path.join(K.ROOT, "Assets", "Art", "ApricotHarbor", "HarborColors.png")
S = "T_MC_Street"
CLOCK = {}          # clock face centre / radius on the clocktower (asset space), filled by clocktower()

# ---------------------------------------------------------------------- harbor sources
_harbor = {}


def harbor_objects():
    """Harbor source objects (not linked to the scene): clocktower from the blend, props from the plaza FBX."""
    if _harbor:
        return _harbor
    with bpy.data.libraries.load(HARBOR_BLEND, link=False) as (src, dst):
        dst.objects = ["20_Clocktower"]
    _harbor["clocktower"] = dst.objects[0]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=PLAZA_FBX)
    for ob in set(bpy.data.objects) - before:
        for sc in list(ob.users_collection):
            sc.objects.unlink(ob)
        _harbor[ob.name.split(".")[0]] = ob
    return _harbor


_palette = None


def palette(uv):
    """HarborColors colour at a uv (the harbor meshes' palette cells)."""
    global _palette
    if _palette is None:
        img = bpy.data.images.load(HARBOR_COLORS, check_existing=True)
        _palette = (img.size[0], img.size[1], list(img.pixels))
    w, h, px = _palette
    x = min(w - 1, max(0, int(uv.x * w)))
    y = min(h - 1, max(0, int(uv.y * h)))
    i = (y * w + x) * 4
    return px[i], px[i + 1], px[i + 2]


def recentre(ob, scale=1.0):
    """Matrix that bakes the object, scales it, and puts its base centre at the origin."""
    M = Matrix.Diagonal((scale, scale, scale, 1.0)) @ ob.matrix_world
    vs = [M @ v.co for v in ob.data.vertices]
    cx = (min(v.x for v in vs) + max(v.x for v in vs)) / 2
    cy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
    z0 = min(v.z for v in vs)
    return Matrix.Translation((-cx, -cy, -z0)) @ M


def classify_by_colour(rules, default):
    def fn(face, uv):
        if uv is None:
            return default
        r, g, b = palette(uv)
        for test, region in rules:
            if test(r, g, b):
                return region
        return default
    return fn


# ---------------------------------------------------------------------- ground
def ground():
    a = Asset("SM_Ground")
    x0, x1 = R.GROUND_RECT[0], R.GROUND_RECT[2]
    top = R.GROUND_RECT[3]
    rect = R.GROUND_RECT
    up = (0, 0, 1)
    faces = []
    faces += a.quad([(x0, L.CANAL_N, 0), (x1, L.CANAL_N, 0), (x1, L.PLAZA_N, 0), (x0, L.PLAZA_N, 0)], facing=up)
    faces += a.quad([(x0, L.ROAD_S, L.ROAD_Z), (x1, L.ROAD_S, L.ROAD_Z), (x1, L.ROAD_N, L.ROAD_Z),
                     (x0, L.ROAD_N, L.ROAD_Z)], facing=up)
    faces += a.quad([(x0, L.ROAD_N, 0), (x1, L.ROAD_N, 0), (x1, top, 0), (x0, top, 0)], facing=up)
    a.map_world(faces, "T_MC_Ground", rect)
    _curbs(a, x0, x1)
    return a


def _curbs(a, x0, x1):
    step = 4.0
    x = x0
    while x < x1 - 1e-6:
        xe = min(x1, x + step)
        a.quad([(x, L.ROAD_S, 0), (xe, L.ROAD_S, 0), (xe, L.ROAD_S, L.ROAD_Z), (x, L.ROAD_S, L.ROAD_Z)],
               one(S, "concrete"), facing=(0, 1, 0))
        a.quad([(x, L.ROAD_N, 0), (xe, L.ROAD_N, 0), (xe, L.ROAD_N, L.ROAD_Z), (x, L.ROAD_N, L.ROAD_Z)],
               one(S, "concrete"), facing=(0, -1, 0))
        x = xe


def ground_outer():
    a = Asset("SM_GroundOuter")
    gx0, gy0, gx1, gy1 = R.GROUND_RECT
    up = (0, 0, 1)
    plaza, asphalt = [], []
    for xa, xb in ((-50.0, gx0), (gx1, 50.0)):
        plaza += a.quad([(xa, L.CANAL_N, 0), (xb, L.CANAL_N, 0), (xb, L.PLAZA_N, 0), (xa, L.PLAZA_N, 0)], facing=up)
        asphalt += a.quad([(xa, L.ROAD_S, L.ROAD_Z), (xb, L.ROAD_S, L.ROAD_Z), (xb, L.ROAD_N, L.ROAD_Z),
                           (xa, L.ROAD_N, L.ROAD_Z)], facing=up)
        plaza += a.quad([(xa, L.ROAD_N, 0), (xb, L.ROAD_N, 0), (xb, 50, 0), (xa, 50, 0)], facing=up)
        _curbs(a, xa, xb)
        # centre line dashes beyond the painted ground
        x = xa + 1.0
        while x < xb - 1.0:
            a.box((1.6, 0.14, 0.01), (x + 0.8, (L.ROAD_S + L.ROAD_N) / 2, L.ROAD_Z), mapping=one(S, "canopy"))
            x += 4.0
    plaza += a.quad([(gx0, gy1, 0), (gx1, gy1, 0), (gx1, 50, 0), (gx0, 50, 0)], facing=up)
    plaza += a.quad([(-50, -50, 0), (50, -50, 0), (50, L.CANAL_S, 0), (-50, L.CANAL_S, 0)], facing=up)
    a.map_tiled(plaza, "T_MC_PlazaTile", R.TILE_M)
    a.map_tiled(asphalt, "T_MC_AsphaltTile", R.TILE_M)
    return a


def canal_walls():
    a = Asset("SM_CanalWall")
    x = -50.0
    while x < 50.0 - 1e-6:
        xe = x + 4.0
        a.quad([(x, L.CANAL_N, 0), (xe, L.CANAL_N, 0), (xe, L.CANAL_N, -1.7), (x, L.CANAL_N, -1.7)],
               one(S, "canal_wall"), facing=(0, -1, 0))
        a.quad([(x, L.CANAL_S, 0), (xe, L.CANAL_S, 0), (xe, L.CANAL_S, -1.7), (x, L.CANAL_S, -1.7)],
               one(S, "canal_wall"), facing=(0, 1, 0))
        # coping along the plaza edge
        a.box((4.0, 0.34, 0.07), (x + 2.0, L.CANAL_N + 0.17, 0), bevel=0.025, mapping=one(S, "concrete"))
        a.box((4.0, 0.34, 0.07), (x + 2.0, L.CANAL_S - 0.17, 0), bevel=0.025, mapping=one(S, "concrete"))
        x = xe
    return a


def water():
    a = Asset("SM_Water")
    faces = a.quad([(-50, L.CANAL_S, L.WATER_Z), (50, L.CANAL_S, L.WATER_Z), (50, L.CANAL_N, L.WATER_Z),
                    (-50, L.CANAL_N, L.WATER_Z)], facing=(0, 0, 1))
    a.map_faces(faces, one("T_MC_Water", "water_flat"))
    return a


# ---------------------------------------------------------------------- buildings
def shop(name, region):
    a = Asset(name)
    W, D, H = R.FACADE_W, L.SHOP_DEPTH, R.FACADE_H
    full = ((-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    bands = [0.0, 4.45, 8.9, H]
    for i in range(3):
        z0, z1 = bands[i], bands[i + 1]
        side_frame = ((-W / 2, -D / 2, z0), (W / 2, D / 2, z1))
        m = {"-y": ("T_MC_Facades", region, None, full),
             "+y": ("T_MC_Facades", "side_wall", None, side_frame),
             "+x": ("T_MC_Facades", "side_wall", None, side_frame),
             "-x": ("T_MC_Facades", "side_wall", None, side_frame),
             "+z": ("T_MC_Facades", "roof", None, full),
             "-z": ("T_MC_Facades", "roof", None, full)}
        a.box((W, D, z1 - z0), (0, 0, z0), mapping=m)
    # canopy over the shopfront and a parapet cap
    a.box((W - 0.2, 1.3, 0.25), (0, -D / 2 - 0.65, R.CANOPY_Z[0]), bevel=0.05, wonk=0.4,
          mapping=box_map(front="steel_dark", top="canopy", bottom="steel_dark"))
    a.box((W + 0.1, D + 0.1, 0.35), (0, 0, H), bevel=0.08, mapping=box_map(front="concrete", top="concrete"))
    shop_glow(a, region, full)
    return a


def shop_glow(a, region, full):
    """Warm lit shopfront: an unlit copy of the painted storefront just in front of it, and two light sockets
    (the builder turns LGT_Shop into warm point lights) so light pools on the pavement in front."""
    W, D = R.FACADE_W, L.SHOP_DEPTH
    y = -D / 2 - 0.012
    a.quad([(-W / 2 + 0.3, y, 0.3), (W / 2 - 0.3, y, 0.3), (W / 2 - 0.3, y, 2.95), (-W / 2 + 0.3, y, 2.95)],
           {"-y": ("T_MC_FacadesLit", region, None, full)}, facing=(0, -1, 0))
    for x in (-2.4, 2.4):
        a.socket("Shop", (x, -D / 2 - 0.6, 1.5))


def corner_store():
    """The convenience store on the plaza's left corner: one storey (the ground floor of the store elevation), so its
    shadow in the low sun stays off the battle area."""
    a = Asset("SM_CornerStore")
    W, D, H = R.FACADE_W, L.SHOP_DEPTH, R.FACADE_H
    full = ((-W / 2, -D / 2, 0), (W / 2, D / 2, H))
    z1 = 4.45
    side = ((-W / 2, -D / 2, 0), (W / 2, D / 2, z1))
    m = {"-y": ("T_MC_Facades", "elev_store", None, full), "+y": ("T_MC_Facades", "side_wall", None, side),
         "+x": ("T_MC_Facades", "side_wall", None, side), "-x": ("T_MC_Facades", "side_wall", None, side),
         "+z": ("T_MC_Facades", "roof"), "-z": ("T_MC_Facades", "roof")}
    a.box((W, D, z1), mapping=m, bevel=0.1)
    a.box((W - 0.2, 1.3, 0.25), (0, -D / 2 - 0.65, R.CANOPY_Z[0]), bevel=0.05, wonk=0.4,
          mapping=box_map(front="steel_dark", top="canopy", bottom="steel_dark"))
    a.box((W + 0.1, D + 0.1, 0.3), (0, 0, z1), bevel=0.08, mapping=box_map(front="concrete", top="concrete"))
    shop_glow(a, "elev_store", full)
    return a


def walk_light():
    """Lit green walking figure in front of the walk head of SM_SignalPole (same origin): its own mesh so it can blink."""
    a = Asset("SM_WalkLight")
    a.box((0.3, 0.02, 0.32), (0, -0.335, 2.1), mapping=one("T_MC_StreetLit", "walk_lit"))
    return a


def roof_ac():
    a = Asset("SM_RoofAC")
    a.box((1.5, 1.0, 0.95), bevel=0.06, wonk=2.0, mapping=box_map(front="steel_light", top="steel_light"))
    a.cyl(0.36, 0.06, (0, 0, 0.95), segs=10, mapping=one(S, "steel_dark"))
    a.box((0.9, 0.2, 0.2), (0.0, 0.7, 0.0), mapping=one(S, "steel_dark"))
    return a


def water_tank():
    a = Asset("SM_WaterTank")
    for x in (-0.75, 0.75):
        for y in (-0.75, 0.75):
            a.box((0.14, 0.14, 1.3), (x, y, 0), mapping=one(S, "steel_dark"))
    a.cyl(1.15, 2.0, (0, 0, 1.3), segs=12, mapping=one(S, "steel_light"))
    a.cyl(1.2, 0.35, (0, 0, 3.3), r_top=0.2, segs=12, mapping=one(S, "steel_dark"))
    return a


def clocktower():
    a = Asset("SM_Clocktower")
    src = harbor_objects()["clocktower"]
    M = recentre(src, 1.5)
    # front clock: the near-white dial faces near the dial's place in the guide (x ~ 0, z ~ 10.6 m after x1.5);
    # its painted hands (dark faces standing proud of the dial) are removed: animated hands replace them
    me, M3 = src.data, M.to_3x3()
    uvl = me.uv_layers.active
    dial, dark = [], []
    for p in me.polygons:
        n = (M3 @ p.normal).normalized()
        c = M @ p.center
        if n.y < -0.7 and abs(c.x) < 1.9 and abs(c.z - 10.6) < 1.9 and uvl:
            uv = sum((uvl.data[li].uv for li in p.loop_indices), Vector((0, 0))) / p.loop_total
            r, g, b = palette(uv)
            if min(r, g, b) > 0.75:
                dial.append(p)
            elif max(r, g, b) < 0.4:
                dark.append((p, c))
    skip = set()
    if dial:
        big = max(dial, key=lambda p: p.area)
        pts = [M @ me.vertices[vi].co for vi in big.vertices]
        centre = sum(pts, Vector()) / len(pts)
        rad = max((Vector((q.x, q.z)) - Vector((centre.x, centre.z))).length for q in pts)
        dial_y = min(q.y for q in pts)
        for p, c in dark:
            if (Vector((c.x, c.z)) - Vector((centre.x, centre.z))).length < rad * 0.8 and c.y < dial_y - 0.002:
                skip.add(p.index)
        CLOCK.update(centre=Vector((centre.x, dial_y, centre.z)), radius=rad)
    else:
        CLOCK.update(centre=Vector((0, -2.6, 10.6)), radius=1.3)
    print("CLOCK", CLOCK, "hand faces removed", len(skip))
    faces = a.append_raw(src.data, M, skip=skip)
    vs = [v.co for f in faces for v in f.verts]
    lo = Vector((min(c.x for c in vs), min(c.y for c in vs), 0))
    hi = Vector((max(c.x for c in vs), max(c.y for c in vs), max(c.z for c in vs)))
    frame = (lo, hi)
    T = "T_MC_Clocktower"
    roof_z = hi.z * 0.62
    tops = [f for f in faces if f.normal.z > 0.7]
    a.map_faces([f for f in faces if f not in tops], {"-y": (T, "tower_front"), "+y": (T, "tower_side"),
                                                      "+x": (T, "tower_side"), "-x": (T, "tower_side"),
                                                      "+z": (T, "tower_roof"), "-z": (T, "tower_stone")},
                frame=frame, tex=T)
    a.map_faces([f for f in tops if f.calc_center_median().z > roof_z], one(T, "tower_roof"), tex=T)
    a.map_faces([f for f in tops if f.calc_center_median().z <= roof_z], one(T, "tower_stone"), tex=T)
    print("tower bounds", lo, hi)
    return a


def clock_hand(name, length, width):
    """Hand pivoting at its origin (the dial centre); length and width are fractions of the dial radius."""
    a = Asset(name)
    rad = CLOCK.get("radius", 1.3)
    a.box((width * rad, 0.05, length * rad), (0, -0.025, -0.12 * length * rad), mapping=one(S, "steel_dark"))
    return a


def tower(name, region, segments, size=16.0):
    a = Asset(name)
    h = 12.0
    for i in range(segments):
        z0 = i * h
        fr = ((-size / 2, -size / 2, z0), (size / 2, size / 2, z0 + h))
        m = {k: ("T_MC_Skyline", region, None, fr) for k in ("-y", "+y", "+x", "-x")}
        m["+z"] = ("T_MC_Facades", "roof")
        m["-z"] = ("T_MC_Facades", "roof")
        a.box((size, size, h), (0, 0, z0), mapping=m)
    a.box((size * 0.6, size * 0.6, 3.0), (0, 0, segments * h),
          mapping={"-y": ("T_MC_Facades", "side_wall"), "+y": ("T_MC_Facades", "side_wall"),
                   "+x": ("T_MC_Facades", "side_wall"), "-x": ("T_MC_Facades", "side_wall"),
                   "+z": ("T_MC_Facades", "roof"), "-z": ("T_MC_Facades", "roof")})
    return a


def skyline_card():
    a = Asset("SM_SkylineCard")
    rad, z0, z1 = 170.0, -4.0, 92.0
    a0, a1, n = math.radians(25), math.radians(155), 24
    faces = []
    for i in range(n):
        t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        p0 = (rad * math.cos(t0), rad * math.sin(t0))
        p1 = (rad * math.cos(t1), rad * math.sin(t1))
        f = a.quad([(*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1)],
                   facing=(-(p0[0] + p1[0]), -(p0[1] + p1[1]), 0))
        faces += f

    def uv(f, l):
        c = l.vert.co
        t = math.atan2(c.y, c.x)
        return (1 - (t - a0) / (a1 - a0), (c.z - z0) / (z1 - z0))
    a.set_uvs(faces, "T_MC_Skyline", "panorama", uv)
    return a


# ---------------------------------------------------------------------- street furniture
def railing():
    a = Asset("SM_Railing")
    a.box((0.09, 0.09, 1.05), (-1.5, 0, 0), mapping=one(S, "steel_dark"))
    a.cyl(0.07, 0.06, (-1.5, 0, 1.05), segs=6, mapping=one(S, "steel_dark"))
    for z in (0.98, 0.55):
        a.box((3.0, 0.07, 0.07), (0, 0, z), mapping=one(S, "steel_dark"))
    return a


def landing_steps():
    a = Asset("SM_LandingSteps")
    w, n = 4.0, 6
    drop = -L.WATER_Z + 0.1
    for i in range(n):
        z_top = -(i + 1) * drop / n + drop / n * 0.0
        depth = 0.42 * (i + 1)
        a.box((w, depth, 1.8 + z_top), (0, -depth / 2, -1.8), bevel=0.04,
              mapping=box_map(front="concrete", top="concrete", sides="canal_wall"))
    for x in (-w / 2 - 0.2, w / 2 + 0.2):        # cheek walls
        a.box((0.4, 0.42 * n, 1.8), (x, -0.21 * n, -1.8), mapping=box_map(front="canal_wall", top="concrete"))
    return a


def taxi_landing():
    a = Asset("SM_TaxiLanding")
    # pontoon on the water, gangway down from the edge, gate with sign on the plaza edge
    a.box((6.4, 2.4, 0.4), (0, -2.6, L.WATER_Z - 0.15), mapping=box_map(front="steel_dark", top="deck"))
    src = harbor_objects().get("Mooring pair")
    if src:
        M = recentre(src, 1.0)
        for x in (-2.2, 2.2):
            fs = a.append_raw(src.data, Matrix.Translation((x, -3.3, L.WATER_Z + 0.25)) @ M)
            a.map_faces(fs, one(S, "steel_dark"))
    a.box((1.3, 1.9, 0.12), (0.0, -1.0, -0.62), rot=(-36, 0, 0), mapping=box_map(front="deck", top="deck"))
    for x in (-0.68, 0.68):
        a.tube([(x, 0.0, 0.95), (x, -1.9, -0.25)], 0.035, mapping=one(S, "steel_light"))
    for x in (-0.85, 0.85):
        a.box((0.16, 0.16, 1.3), (x, 0.15, 0), bevel=0.03, wonk=1.5, mapping=box_map(front="steel_dark", top="signals"))
    a.box((1.6, 0.08, 0.08), (0, 0.15, 1.3), mapping=one(S, "steel_dark"))
    a.box((0.62, 0.06, 0.62), (0, 0.15, 1.45), bevel=0.02, wonk=2.0, mapping=box_map(front="picto_boat", back="picto_boat",
                                                                 sides="steel_dark", top="steel_dark"))
    a.box((0.06, 0.06, 0.62), (0, 0.15, 1.3), mapping=one(S, "steel_dark"))
    return a


def bus_shelter():
    a = Asset("SM_BusShelter")
    a.box((3.9, 1.6, 0.14), (0, 0.0, 2.45), bevel=0.05, wonk=0.8,
          mapping=box_map(front="steel_dark", top="canopy", bottom="steel_dark"))
    for x in (-1.8, 1.8):
        a.box((0.09, 0.09, 2.45), (x, 0.58, 0), wonk=1.0, mapping=one(S, "steel_dark"))
    a.box((3.5, 0.04, 1.85), (0, 0.6, 0.45), wonk=0.4, mapping=one(S, "glass"))
    a.box((0.04, 1.1, 1.85), (-1.8, 0.05, 0.45), wonk=0.4, mapping=one(S, "glass"))
    a.box((2.6, 0.4, 0.07), (0.3, 0.32, 0.45), bevel=0.025, wonk=1.0, mapping=one(S, "wood"))
    for x in (-0.8, 1.4):
        a.box((0.07, 0.3, 0.45), (x, 0.32, 0), mapping=one(S, "steel_dark"))
    return a


def bus_totem():
    a = Asset("SM_BusTotem")
    a.box((0.16, 0.16, 2.35), wonk=1.5, mapping=one(S, "steel_dark"))
    a.box((0.56, 0.12, 0.56), (0, 0, 1.75), bevel=0.03, wonk=2.0, mapping=box_map(front="picto_bus", back="picto_bus",
                                                           sides="steel_dark", top="steel_dark"))
    a.box((0.5, 0.12, 0.5), (0, 0, 1.15), bevel=0.03, wonk=2.0, mapping=box_map(front="picto_info", back="picto_info",
                                                          sides="steel_dark", top="steel_dark"))
    return a


def signal_pole():
    a = Asset("SM_SignalPole")
    a.cyl(0.08, 4.3, segs=8, wonk=1.2, mapping=one(S, "steel_dark"))
    walk = {"-y": (S, "signal_walk"), "+y": (S, "signals"), "+x": (S, "signals"), "-x": (S, "signals"),
            "+z": (S, "signals"), "-z": (S, "signals")}
    a.box((0.36, 0.24, 0.7), (0, -0.2, 2.1), bevel=0.04, mapping=walk)
    car = {"-x": (S, "signal_car"), "+x": (S, "signals"), "+y": (S, "signals"), "-y": (S, "signals"),
           "+z": (S, "signals"), "-z": (S, "signals")}
    a.box((0.3, 0.36, 0.98), (-0.24, 0, 3.15), bevel=0.04, wonk=2.0, mapping=car)
    return a


def street_lamp():
    a = Asset("SM_StreetLamp")
    a.cyl(0.11, 0.5, segs=8, mapping=one(S, "steel_dark"))
    a.cyl(0.075, 6.0, (0, 0, 0.5), r_top=0.055, segs=8, wonk=1.0, mapping=one(S, "steel_dark"))
    a.box((0.09, 1.25, 0.08), (0, 0.6, 6.35), mapping=one(S, "steel_dark"))
    a.box((0.34, 0.75, 0.12), (0, 1.2, 6.3), bevel=0.03, wonk=2.0, mapping=box_map(front="steel_dark", top="steel_dark",
                                                             bottom="steel_light"))
    return a


def street_tree():
    a = Asset("SM_StreetTree")
    src = harbor_objects().get("Apricot tree")
    M = recentre(src, 1.6)
    rules = [(lambda r, g, b: g > r * 1.05 and g > b * 1.1, "foliage"),
             (lambda r, g, b: r > b + 0.06 and r > 0.18, "bark")]

    def planter_box(f):          # the harbor tree stands in a square planter; a street tree has a grate instead
        c = f.calc_center_median()
        return c.z < 0.9 and Vector((c.x, c.y)).length > 0.28
    a.append_mesh(src.data, M, classify=classify_by_colour(rules, "steel_dark"), sway=(2.0, 3.0, a.rng.random()),
                  drop=planter_box)
    a.box((1.5, 1.5, 0.03), mapping=box_map(front="steel_dark", top="steel_dark"))
    return a


def ring_bench():
    a = Asset("SM_RingBench")
    a.ring(0.72, 0.46, 0.07, (0, 0, 0.42), segs=8, mapping=one(S, "wood"))
    a.ring(0.78, 0.3, 0.3, (0, 0, 0.12), segs=8, mapping=one(S, "steel_dark"))
    return a


def bench():
    a = Asset("SM_Bench")
    src = harbor_objects().get("Promenade seat")
    M = recentre(src, 1.25)
    rules = [(lambda r, g, b: r > b + 0.12 and r > g, "wood")]
    a.append_mesh(src.data, M, classify=classify_by_colour(rules, "steel_dark"))
    return a


def _bike(a, x, y, yaw=0.0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(px, py, pz):        # bike built along +Y, turned by yaw about its own spot
        return (x + px * c - py * s, y + px * s + py * c, pz)
    r = 0.33
    for wy in (-0.52, 0.52):
        pts = [P(0, wy + r * math.cos(t), 0.34 + r * math.sin(t)) for t in
               (2 * math.pi * k / 10 for k in range(11))]
        a.tube(pts, 0.035, sides=4, mapping=one(S, "rubber"))
    frame = [P(0, -0.52, 0.34), P(0, -0.12, 0.86), P(0, 0.34, 0.86), P(0, -0.06, 0.38), P(0, -0.52, 0.34)]
    a.tube(frame, 0.035, sides=4, mapping=one(S, "bike_paint"))
    a.tube([P(0, 0.34, 0.86), P(0, 0.52, 0.34)], 0.03, sides=4, mapping=one(S, "bike_paint"))
    a.tube([P(0, -0.12, 0.86), P(0, -0.16, 0.98)], 0.025, sides=4, mapping=one(S, "steel_dark"))
    a.box((0.12, 0.24, 0.06), P(0, -0.17, 0.98), rot=(0, 0, yaw), mapping=one(S, "rubber"))
    a.tube([P(-0.26, 0.38, 1.02), P(0.26, 0.38, 1.02)], 0.025, sides=4, mapping=one(S, "steel_dark"))
    a.box((0.34, 0.26, 0.2), P(0, 0.62, 0.86), rot=(0, 0, yaw), mapping=one(S, "bike_paint"))


def bike_dock():
    a = Asset("SM_BikeDock")
    a.box((3.6, 0.3, 0.12), bevel=0.04, mapping=box_map(front="steel_dark", top="steel_light"))
    for i, x in enumerate((-1.2, 0.0, 1.2)):
        a.box((0.2, 0.22, 0.85), (x, 0.0, 0.0), bevel=0.03, wonk=2.0, mapping=box_map(front="bike_paint", top="steel_dark"))
        _bike(a, x, -0.75, 0.0)
    return a


def scooter():
    a = Asset("SM_Scooter")
    a.box((0.16, 0.95, 0.07), (0, 0, 0.08), mapping=one(S, "bike_paint"))
    for y in (-0.42, 0.42):
        a.cyl(0.1, 0.06, (0.03, y, 0.1), rot=(0, 90, 0), segs=8, mapping=one(S, "rubber"))
    a.tube([(0, 0.42, 0.12), (0, 0.52, 1.05)], 0.03, sides=4, mapping=one(S, "steel_dark"))
    a.tube([(-0.22, 0.52, 1.05), (0.22, 0.52, 1.05)], 0.025, sides=4, mapping=one(S, "steel_dark"))
    return a


def bin_():
    a = Asset("SM_Bin")
    a.cyl(0.28, 0.85, segs=8, bevel=0.03, wonk=2.5, mapping=one(S, "steel_light"))
    a.cyl(0.31, 0.07, (0, 0, 0.85), segs=8, bevel=0.02, wonk=3.0, mapping=one(S, "steel_dark"))
    return a


def elec_cabinet():
    a = Asset("SM_ElecCabinet")
    a.box((1.1, 0.5, 1.35), bevel=0.06, wonk=1.5, mapping=box_map(front="steel_light", top="steel_light"))
    a.box((1.2, 0.6, 0.06), (0, 0, 1.35), bevel=0.02, wonk=1.5, mapping=one(S, "steel_dark"))
    return a


def planter():
    a = Asset("SM_Planter")
    a.box((1.8, 0.75, 0.55), bevel=0.08, wonk=1.5, mapping=box_map(front="concrete", top="concrete"))
    for i, x in enumerate((-0.55, 0.05, 0.6)):
        a.blob(0.42, (x, 0.0, 0.62), scale=(1.15, 0.85, 0.8), sway=(0.5, 0.8, 0.3 * i))
    return a


def kiosk():
    a = Asset("SM_Kiosk")
    a.box((3.2, 2.4, 2.75), bevel=0.1, mapping=box_map(front="kiosk_front", sides="concrete", top="concrete"))
    body = ((-1.6, -1.2, 0), (1.6, 1.2, 2.75))
    a.quad([(-1.45, -1.215, 1.05), (1.45, -1.215, 1.05), (1.45, -1.215, 2.5), (-1.45, -1.215, 2.5)],
           {"-y": ("T_MC_StreetLit", "kiosk_front", None, body)}, facing=(0, -1, 0))     # lit service window
    a.socket("Kiosk", (0, -1.75, 1.5))
    a.box((3.5, 2.7, 0.2), (0, 0, 2.75), bevel=0.06, wonk=1.0, mapping=box_map(front="steel_dark", top="steel_dark"))
    a.box((3.2, 1.0, 0.08), (0, -1.6, 2.25), rot=(-12, 0, 0), wonk=1.5,
          mapping=box_map(front="canopy", top="canopy", bottom="steel_dark"))
    a.box((2.6, 1.3, 0.38), (0, 0.2, 2.95), bevel=0.06, wonk=1.5, mapping=box_map(front="concrete", top="concrete"))
    for i, x in enumerate((-0.8, 0.0, 0.85)):
        a.blob(0.45, (x, 0.2, 3.4), scale=(1.1, 1.0, 0.75), sway=(3.2, 0.8, 0.2 * i))
    a.box((0.06, 0.95, 0.95), (1.66, 0.35, 1.2), wonk=1.5, mapping={"+x": (S, "picto_coffee"), "-x": (S, "steel_dark"),
                                                            "-y": (S, "steel_dark"), "+y": (S, "steel_dark"),
                                                            "+z": (S, "steel_dark"), "-z": (S, "steel_dark")})
    return a


def cafe_set():
    a = Asset("SM_CafeSet")
    a.cyl(0.42, 0.05, (0, 0, 0.72), segs=10, mapping=one(S, "steel_dark"))
    a.cyl(0.04, 0.72, segs=6, mapping=one(S, "steel_dark"))
    a.cyl(0.25, 0.04, segs=8, mapping=one(S, "steel_dark"))
    for side in (-1, 1):
        cx = side * 0.7
        a.box((0.44, 0.44, 0.05), (cx, 0, 0.44), mapping=one(S, "steel_light"))
        a.box((0.05, 0.44, 0.46), (cx + side * 0.2, 0, 0.49), mapping=one(S, "steel_light"))
        for dx in (-0.18, 0.18):
            for dy in (-0.18, 0.18):
                a.box((0.035, 0.035, 0.44), (cx + dx, dy, 0), mapping=one(S, "steel_dark"))
    return a


def footbridge():
    a = Asset("SM_Footbridge")
    w = L.FOOTBRIDGE_X[1] - L.FOOTBRIDGE_X[0]
    deck_z, y_land, y_far = 4.2, L.CANAL_N + 0.6, L.CANAL_S - 0.4
    y_foot = 0.6
    n = 18
    run = (y_foot - y_land) / n
    for i in range(n):           # stair treads rising southward
        y = y_foot - (i + 0.5) * run
        z = (i + 1) * deck_z / n
        a.box((w - 0.3, run + 0.02, 0.18), (0, y, z - 0.18), mapping=box_map(front="concrete", top="deck"))
    ang = math.degrees(math.atan2(deck_z, y_foot - y_land))
    a.box((w - 0.3, (y_foot - y_land) / math.cos(math.radians(ang)), 0.25),
          (0, (y_foot + y_land) / 2, deck_z / 2 - 0.35), rot=(-ang, 0, 0), base=False,
          mapping=box_map(front="steel_dark", top="steel_dark"))
    a.box((w, y_land - y_far, 0.4), (0, (y_land + y_far) / 2, deck_z - 0.4),
          mapping=box_map(front="steel_dark", top="deck"))
    for y in (y_land, y_far):
        for x in (-w / 2 + 0.3, w / 2 - 0.3):
            a.box((0.45, 0.45, deck_z - 0.4 + 1.7), (x, y, -1.7), mapping=one(S, "concrete"))
    for x in (-w / 2 + 0.06, w / 2 - 0.06):
        top_stair = [(x, y_foot, 1.05), (x, y_land, deck_z + 1.05)]
        a.tube(top_stair, 0.05, mapping=one(S, "steel_light"))
        a.tube([(x, y_land, deck_z + 1.15), (x, y_far, deck_z + 1.15)], 0.07, mapping=one(S, "steel_light"))
        k = 8
        for j in range(k):
            ya = y_land + (y_far - y_land) * j / k
            yb = y_land + (y_far - y_land) * (j + 1) / k
            a.tube([(x, ya, deck_z), (x, yb, deck_z + 1.15)], 0.045, mapping=one(S, "steel_light"))
            a.tube([(x, yb, deck_z), (x, yb, deck_z + 1.15)], 0.045, mapping=one(S, "steel_light"))
        for j in range(1, 6):
            t = j / 6
            a.tube([(x, y_foot + (y_land - y_foot) * t, deck_z * t),
                    (x, y_foot + (y_land - y_foot) * t, deck_z * t + 1.05)], 0.035, mapping=one(S, "steel_light"))
    return a


# ---------------------------------------------------------------------- vehicles
def _wheels(a, xs, half_w, r, wheel_w=0.3):
    for x in xs:
        for side in (-1, 1):
            a.cyl(r, wheel_w, (x, side * (half_w - wheel_w / 2 + 0.06), r), rot=(90, 0, 0), segs=10,
                  mapping={"-y": ("T_MC_Vehicles", "wheel"), "+y": ("T_MC_Vehicles", "wheel"),
                           "+x": ("T_MC_Vehicles", "under"), "-x": ("T_MC_Vehicles", "under"),
                           "+z": ("T_MC_Vehicles", "under"), "-z": ("T_MC_Vehicles", "under")})


def vehicle(name, key):
    a = Asset(name)
    Lx, W, H = R.VEHICLES[key]
    frame = ((-Lx / 2, -W / 2, 0), (Lx / 2, W / 2, H))
    m = vehicle_map(key)
    T = "T_MC_Vehicles"
    if key == "bus":
        a.box((Lx, W, 2.75), (0, 0, 0.28), mapping=m, frame=frame, tex=T, bevel=0.14)
        a.box((Lx - 0.5, W - 0.25, H - 3.03), (-0.1, 0, 3.03), mapping=m, frame=frame, tex=T, bevel=0.05)
        for u0, u1 in R.BUS_DOORS.values():      # dark door openings, covered by the door leaves until they slide
            z0, z1 = R.BUS_DOOR_Z
            a.box(((u1 - u0) * Lx, 0.012, z1 - z0), (-Lx / 2 + (u0 + u1) / 2 * Lx, -W / 2 - 0.006, z0),
                  mapping=one(S, "rubber"))      # dark interior seen through the open door
        _wheels(a, (3.0, -2.9), W / 2, 0.5, 0.32)
    elif key == "van":
        a.box((Lx - 0.8, W, H - 0.3), (-0.4, 0, 0.3), mapping=m, frame=frame, tex=T, bevel=0.12)
        a.box((0.8, W, 0.9), (Lx / 2 - 0.4, 0, 0.3), mapping=m, frame=frame, tex=T, bevel=0.1)
        _wheels(a, (1.6, -1.7), W / 2, 0.36)
    else:
        low = 0.95 if key == "hatch" else 0.9
        a.box((Lx, W, low - 0.25), (0, 0, 0.25), mapping=m, frame=frame, tex=T, bevel=0.08)
        cab_l = 2.3 if key == "hatch" else 2.4
        cab_x = -0.35 if key == "hatch" else -0.1
        a.box((cab_l, W - 0.1, H - low), (cab_x, 0, low), taper=0.82, mapping=m, frame=frame, tex=T, bevel=0.07)
        _wheels(a, (1.25, -1.25) if key == "hatch" else (1.45, -1.45), W / 2, 0.32, 0.24)
        if key == "taxi":
            a.box((0.5, 0.26, 0.16), (cab_x, 0, H), mapping=one(S, "canopy"))
    return a


def bus_door(name, which):
    """One sliding door leaf of the bus: painted like the bus side it covers. Origin on the ground at the leaf's centre
    line (placed at bus position + BUS_DOOR_OFFSET[which]); in Unity it is parented to the bus and slides toward the
    tail to open."""
    a = Asset(name)
    Lx, W, H = R.VEHICLES["bus"]
    frame = ((-Lx / 2, -W / 2, 0), (Lx / 2, W / 2, H))
    u0, u1 = R.BUS_DOORS[which]
    z0, z1 = R.BUS_DOOR_Z
    xc = -Lx / 2 + (u0 + u1) / 2 * Lx
    faces = a.box(((u1 - u0) * Lx, 0.03, z1 - z0), (xc, -W / 2 - 0.027, z0), mapping=vehicle_map("bus"),
                  frame=frame, tex="T_MC_Vehicles")
    a.shift(faces, (-xc, W / 2 + 0.027, 0))
    return a


def bus_door_offset(which):
    Lx, W, H = R.VEHICLES["bus"]
    u0, u1 = R.BUS_DOORS[which]
    return (-Lx / 2 + (u0 + u1) / 2 * Lx, -W / 2 - 0.027, 0.0)


def water_taxi():
    a = Asset("SM_WaterTaxi")
    hull = [(-3.4, -1.15), (2.2, -1.15), (3.6, 0.0), (2.2, 1.15), (-3.4, 1.15)]
    a.prism_xy(hull, -0.35, 0.55, mapping=box_map(front="canopy", sides="canopy", top="deck", bottom="steel_dark"))
    a.prism_xy([(x * 1.01, y * 1.01) for x, y in hull], 0.15, 0.32,
               mapping=box_map(front="bike_paint", sides="bike_paint", top="bike_paint"))
    a.box((3.0, 1.9, 1.15), (-0.6, 0, 0.55), mapping=box_map(front="glass", sides="glass", top="steel_light"))
    a.box((3.3, 2.1, 0.12), (-0.6, 0, 1.7), mapping=box_map(front="steel_light", top="canopy"))
    return a


# ---------------------------------------------------------------------- registry
def all_assets():
    """name -> builder. Order matters only for the harbor import (first use loads it)."""
    return {
        "SM_Ground": ground, "SM_GroundOuter": ground_outer, "SM_CanalWall": canal_walls, "SM_Water": water,
        "SM_ShopStore": lambda: shop("SM_ShopStore", "elev_store"),
        "SM_ShopCafe": lambda: shop("SM_ShopCafe", "elev_cafe"),
        "SM_ShopBakery": lambda: shop("SM_ShopBakery", "elev_bakery"),
        "SM_ShopOffice": lambda: shop("SM_ShopOffice", "elev_office"),
        "SM_CornerStore": corner_store, "SM_WalkLight": walk_light,
        "SM_RoofAC": roof_ac, "SM_WaterTank": water_tank,
        "SM_Clocktower": clocktower,
        "SM_ClockHandHour": lambda: clock_hand("SM_ClockHandHour", 0.5, 0.11),
        "SM_ClockHandMinute": lambda: clock_hand("SM_ClockHandMinute", 0.78, 0.07),
        "SM_TowerA": lambda: tower("SM_TowerA", "tower_a", 5),
        "SM_TowerB": lambda: tower("SM_TowerB", "tower_b", 4),
        "SM_TowerC": lambda: tower("SM_TowerC", "tower_c", 6),
        "SM_TowerD": lambda: tower("SM_TowerD", "tower_d", 3),
        "SM_SkylineCard": skyline_card,
        "SM_Railing": railing, "SM_LandingSteps": landing_steps, "SM_TaxiLanding": taxi_landing,
        "SM_BusShelter": bus_shelter, "SM_BusTotem": bus_totem, "SM_SignalPole": signal_pole,
        "SM_StreetLamp": street_lamp, "SM_StreetTree": street_tree, "SM_RingBench": ring_bench, "SM_Bench": bench,
        "SM_BikeDock": bike_dock, "SM_Scooter": scooter, "SM_Bin": bin_, "SM_ElecCabinet": elec_cabinet,
        "SM_Planter": planter, "SM_Kiosk": kiosk, "SM_CafeSet": cafe_set, "SM_Footbridge": footbridge,
        "SM_Bus": lambda: vehicle("SM_Bus", "bus"), "SM_Van": lambda: vehicle("SM_Van", "van"),
        "SM_Taxi": lambda: vehicle("SM_Taxi", "taxi"), "SM_Hatch": lambda: vehicle("SM_Hatch", "hatch"),
        "SM_WaterTaxi": water_taxi,
        "SM_BusDoorRear": lambda: bus_door("SM_BusDoorRear", "rear"),
        "SM_BusDoorMid": lambda: bus_door("SM_BusDoorMid", "mid"),
    }
