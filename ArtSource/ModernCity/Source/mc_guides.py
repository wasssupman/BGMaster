"""Guide images for Codex (runs inside Blender, after mc_build has placed the world).

Each sheet is rendered flat (Workbench, object colours, orthographic) at the sheet's pixel size, so a region's
rectangle in the guide is exactly the rectangle mc_kit maps faces into. Codex paints over the guide in the project
style; the guide is never used as a texture.
"""
import bpy, math, os
from mathutils import Vector
import mc_kit as K
import mc_regions as R
import mc_layout as L

MAGENTA = (1.0, 0.0, 1.0)


def _scene(name, w, h):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    for ob in list(sc.collection.objects):
        sc.collection.objects.unlink(ob)
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.film_transparent = False
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "OBJECT"
    sc.display.shading.show_shadows = False
    sc.display.shading.show_cavity = False
    sc.display.shading.show_object_outline = False
    sc.display_settings.display_device = "sRGB"
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.get("GUIDE_World") or bpy.data.worlds.new("GUIDE_World")
    sc.world.color = (0.0, 0.0, 0.0)
    return sc


def _rect(sc, name, x0, y0, x1, y1, color, z=0.0):
    """Flat quad in the XY plane, coloured by object colour."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new(name, me)
    ob.color = (*color, 1.0)
    sc.collection.objects.link(ob)
    return ob


def _disc(sc, name, cx, cy, r, color, z=0.0, n=20):
    me = bpy.data.meshes.new(name)
    verts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    me.from_pydata(verts, [], [tuple(range(n))])
    ob = bpy.data.objects.new(name, me)
    ob.color = (*color, 1.0)
    sc.collection.objects.link(ob)
    return ob


def _ortho(sc, cx, cy, width, height, z=50.0):
    cam = bpy.data.cameras.new(sc.name + "_cam")
    cam.type = "ORTHO"
    cam.ortho_scale = max(width, height)
    cam.sensor_fit = "HORIZONTAL" if width >= height else "VERTICAL"
    cam.clip_start, cam.clip_end = 0.1, 1000
    ob = bpy.data.objects.new(sc.name + "_cam", cam)
    ob.location = (cx, cy, z)
    sc.collection.objects.link(ob)
    sc.camera = ob
    return ob


def _render(sc, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    bpy.ops.render.render(scene=sc.name, write_still=True)
    print("GUIDE", path)


class Sheet:
    """Draw in sheet pixels (top-left origin); 1 px = 0.01 m in the guide scene."""

    def __init__(self, tex, scene_name):
        self.tex = tex
        self.W, self.H = R.SHEETS[tex]["size"]
        self.sc = _scene(scene_name, self.W, self.H)
        self.n = 0
        self.layer = 0

    def _xy(self, x, y):
        return x * 0.01, (self.H - y) * 0.01

    def rect(self, x0, y0, x1, y1, color):
        self.n += 1
        self.layer += 1
        a, b = self._xy(x0, y1)
        c, d = self._xy(x1, y0)
        return _rect(self.sc, f"{self.tex}_{self.n}", a, b, c, d, color, z=self.layer * 0.001)

    def disc(self, cx, cy, r, color):
        self.n += 1
        self.layer += 1
        x, y = self._xy(cx, cy)
        return _disc(self.sc, f"{self.tex}_d{self.n}", x, y, r * 0.01, color, z=self.layer * 0.001)

    def region(self, name):
        return R.SHEETS[self.tex]["regions"][name]["rect"]

    def fill(self, name, color=None):
        x0, y0, x1, y1 = self.region(name)
        return self.rect(x0, y0, x1, y1, color or R.region_colour(self.tex, name))

    def sub(self, name, u0, v0, u1, v1, color):
        """Rectangle inside a region in fractions (u right, v UP from the region's bottom)."""
        x0, y0, x1, y1 = self.region(name)
        return self.rect(x0 + u0 * (x1 - x0), y1 - v1 * (y1 - y0), x0 + u1 * (x1 - x0), y1 - v0 * (y1 - y0), color)

    def render(self):
        _ortho(self.sc, self.W * 0.005, self.H * 0.005, self.W * 0.01, self.H * 0.01)
        _render(self.sc, os.path.join(K.GUIDES, f"guide_{self.tex}.png"))


# ---------------------------------------------------------------------- ground (top-down layout map)
def guide_ground(world_objects):
    x0, y0, x1, y1 = R.GROUND_RECT
    W, H = R.SHEETS["T_MC_Ground"]["size"]
    sc = _scene("GUIDE_Ground", W, H)
    c = R.colour
    plaza, road, walk, water, wall = c("#b9b2a6"), c("#3c3d40"), c("#a9a49b"), c("#1d5a60"), c("#77736b")
    white, yellow, path = c("#e9e7df"), c("#d8b23a"), c("#cbc5b8")
    _rect(sc, "g_water", x0, y0, x1, L.CANAL_N - 0.34, water, -0.02)
    _rect(sc, "g_coping", x0, L.CANAL_N - 0.0, x1, L.CANAL_N + 0.34, wall, 0.0)
    _rect(sc, "g_plaza", x0, L.CANAL_N + 0.34, x1, L.PLAZA_N, plaza, -0.01)
    _rect(sc, "g_curb_s", x0, L.ROAD_S - 0.18, x1, L.ROAD_S, c("#d0cbc0"), 0.0)
    _rect(sc, "g_road", x0, L.ROAD_S, x1, L.ROAD_N, road, -0.01)
    _rect(sc, "g_curb_n", x0, L.ROAD_N, x1, L.ROAD_N + 0.18, c("#d0cbc0"), 0.0)
    _rect(sc, "g_walk", x0, L.ROAD_N + 0.18, x1, y1, walk, -0.01)
    mid = (L.ROAD_S + L.ROAD_N) / 2
    x = x0 + 0.5
    while x < x1:                                   # centre line dashes, interrupted at the crosswalks
        if all(abs(x + 0.8 - cx) > L.CROSSWALK_W / 2 + 1.2 for cx in L.CROSSWALKS):
            _rect(sc, f"g_dash{x:.0f}", x, mid - 0.07, x + 1.6, mid + 0.07, white, 0.01)
        x += 4.0
    for cx in L.CROSSWALKS:
        for k in range(8):                          # zebra stripes across the road
            yy = L.ROAD_S + 0.3 + k * 0.72
            _rect(sc, f"g_zebra{cx}_{k}", cx - L.CROSSWALK_W / 2, yy, cx + L.CROSSWALK_W / 2, yy + 0.4, white, 0.01)
        for yy in (L.ROAD_S - 0.6, L.ROAD_N + 0.2):     # tactile pads at both ends
            _rect(sc, f"g_tact{cx}_{yy}", cx - 1.2, yy, cx + 1.2, yy + 0.4, yellow, 0.01)
        _rect(sc, f"g_stop{cx}a", cx - L.CROSSWALK_W / 2 - 1.4, L.ROAD_S + 0.1, cx - L.CROSSWALK_W / 2 - 1.1,
              mid - 0.1, white, 0.01)
        _rect(sc, f"g_stop{cx}b", cx + L.CROSSWALK_W / 2 + 1.1, mid + 0.1, cx + L.CROSSWALK_W / 2 + 1.4,
              L.ROAD_N - 0.1, white, 0.01)
    # faint worn paths across the plaza (bus stop -> canal steps, crosswalk -> water-taxi gate)
    for name, a, b in (("p1", (-4.0, 7.6), (-14.5, -8.6)), ("p2", (14.0, 8.0), (11.0, -8.6)),
                       ("p3", (-16.0, 8.0), (-15.5, -2.0))):
        a, b = Vector(a), Vector(b)
        d = (b - a)
        n = Vector((-d.y, d.x)).normalized() * 0.9
        me = bpy.data.meshes.new("g_" + name)
        me.from_pydata([(*(a - n), 0.002), (*(a + n), 0.002), (*(b + n), 0.002), (*(b - n), 0.002)], [], [(0, 1, 2, 3)])
        ob = bpy.data.objects.new("g_" + name, me)
        ob.color = (*path, 1.0)
        sc.collection.objects.link(ob)
    # city floor details (2026-11-28 user: "도시의 바닥 느낌 나도록"): granite bands along the curb and the canal, a drain
    # grate line, tactile guide strips, manholes and utility covers; on the road the bus-stop box, lane arrows, patches
    granite, grate, cover, patch = c("#8e897f"), c("#4b4b4e"), c("#5e5b55"), c("#2f3033")
    _rect(sc, "g_band_curb", x0, L.PLAZA_N - 0.95, x1, L.ROAD_S - 0.18, granite, 0.003)
    _rect(sc, "g_tactile_curb", x0, L.PLAZA_N - 0.62, x1, L.PLAZA_N - 0.36, yellow, 0.004)
    _rect(sc, "g_band_canal", x0, L.CANAL_N + 0.34, x1, L.CANAL_N + 1.1, granite, 0.003)
    _rect(sc, "g_drain", x0, L.CANAL_N + 1.2, x1, L.CANAL_N + 1.45, grate, 0.004)
    # only short warning pads at the canal steps and the water-taxi gate: long north-south strips beside the battle area
    # read as a frame around it in the battle view (ground r1, 2026-11-28)
    for name, x in (("steps", (L.STEPS_X[0] + L.STEPS_X[1]) / 2), ("gate", (L.GATE_X[0] + L.GATE_X[1]) / 2)):
        _rect(sc, "g_tactile_" + name, x - 1.2, L.CANAL_N + 1.5, x + 1.2, L.CANAL_N + 2.0, yellow, 0.004)
    _rect(sc, "g_tactile_walk", x0, L.ROAD_N + 0.45, x1, L.ROAD_N + 0.7, yellow, 0.004)
    for i, (mx, my) in enumerate(((-5.5, -2.8), (6.0, 4.2), (5.0, 10.3), (-20.5, 13.3), (-16.0, -6.8))):
        _disc(sc, f"g_manhole{i}", mx, my, 0.42, grate, 0.006)
        _disc(sc, f"g_manhole{i}r", mx, my, 0.34, cover, 0.007)
    for i, (ux, uy) in enumerate(((-11.6, 6.2), (13.4, -5.6), (2.5, 7.0))):
        _rect(sc, f"g_utility{i}", ux - 0.35, uy - 0.35, ux + 0.35, uy + 0.35, cover, 0.006)
    bx0, bx1, by0, by1 = -12.9, -2.1, L.ROAD_S + 0.15, L.ROAD_S + 2.8     # bus-stop box: yellow dashed outline
    xx = bx0
    while xx < bx1:
        _rect(sc, f"g_busbox_s{xx:.1f}", xx, by0, min(bx1, xx + 0.6), by0 + 0.15, yellow, 0.008)
        _rect(sc, f"g_busbox_n{xx:.1f}", xx, by1 - 0.15, min(bx1, xx + 0.6), by1, yellow, 0.008)
        xx += 1.0
    for xx in (bx0, bx1 - 0.15):
        _rect(sc, f"g_busbox_e{xx:.1f}", xx, by0, xx + 0.15, by1, yellow, 0.008)

    def arrow(name, x_tail, x_head, y):
        s = 1 if x_head > x_tail else -1
        _rect(sc, name + "_shaft", min(x_tail, x_head - s * 0.9), y - 0.12, max(x_tail, x_head - s * 0.9), y + 0.12,
              white, 0.008)
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x_head - s * 0.9, y - 0.45, 0.008), (x_head, y, 0.008), (x_head - s * 0.9, y + 0.45, 0.008)],
                       [], [(0, 1, 2)])
        ob = bpy.data.objects.new(name, me)
        ob.color = (*white, 1.0)
        sc.collection.objects.link(ob)
    arrow("g_arrow_e", 7.2, 10.2, L.LANE_EAST)
    arrow("g_arrow_w", -7.2, -10.2, L.LANE_WEST)
    _rect(sc, "g_patch1", -22.5, 12.4, -19.0, 14.3, patch, 0.002)
    _rect(sc, "g_patch2", 17.5, 9.1, 21.0, 10.6, patch, 0.002)
    # where objects stand: their footprints in magenta (trees: only the grate; vehicles: none, they move)
    for ob in world_objects:
        pre = ob.get("prefab", "")
        if pre in ("SM_Ground", "SM_GroundOuter", "SM_CanalWall", "SM_Water", "SM_SkylineCard") or \
                pre in ("SM_Bus", "SM_Taxi", "SM_Hatch", "SM_Van", "SM_WaterTaxi", "SM_ClockHandHour",
                        "SM_ClockHandMinute") or ob.type != "MESH":
            continue
        if pre in ("SM_StreetTree", "SM_StreetLamp", "SM_SignalPole", "SM_BusTotem"):
            p = ob.location
            s = 0.75 * ob.scale.x if pre == "SM_StreetTree" else 0.2
            _rect(sc, "g_base_" + ob.name, p.x - s, p.y - s, p.x + s, p.y + s, MAGENTA, 0.05)
            continue
        inst = bpy.data.objects.new("g_fp_" + ob.name, ob.data)
        inst.matrix_world = ob.matrix_world.copy()
        inst.location.z = 0.05 if pre not in ("SM_LandingSteps", "SM_TaxiLanding") else 2.0
        inst.color = (*MAGENTA, 1.0)
        sc.collection.objects.link(inst)
    _ortho(sc, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z=200.0)
    _render(sc, os.path.join(K.GUIDES, "guide_T_MC_Ground.png"))


# ---------------------------------------------------------------------- street atlas
def guide_street():
    s = Sheet("T_MC_Street", "GUIDE_Street")
    c = R.colour
    for row in R._STREET:
        for name, _ in row:
            s.fill(name)
    s.sub("glass", 0.1, 0.55, 0.9, 0.62, c("#a8c4c6"))              # a glint band
    s.sub("wood", 0.0, 0.32, 1.0, 0.36, c("#6b4428"))               # slat gaps
    s.sub("wood", 0.0, 0.64, 1.0, 0.68, c("#6b4428"))
    s.sub("canal_wall", 0.0, 0.0, 0.03, 1.0, c("#5f5b53"))          # panel joints at the left/right edges
    s.sub("canal_wall", 0.97, 0.0, 1.0, 1.0, c("#5f5b53"))
    s.sub("canal_wall", 0.0, 0.0, 1.0, 0.12, c("#4e5b52"))          # damp band at the water line
    s.sub("deck", 0.0, 0.0, 1.0, 0.08, c("#d8a83a"))                 # yellow safety edge
    s.sub("deck", 0.0, 0.92, 1.0, 1.0, c("#d8a83a"))
    # signals: vehicle head (red dim, amber dim, green lit) and walk head (red figure dim, green figure lit)
    x0, y0, x1, y1 = s.region("signal_car")
    cx = (x0 + x1) / 2
    for k, col in enumerate((c("#5a1e1a"), c("#5a481a"), c("#43e08a"))):
        s.disc(cx, y0 + 90 + k * 165, 62, col)
    x0, y0, x1, y1 = s.region("signal_walk")
    s.rect(x0 + 40, y0 + 40, x1 - 40, y0 + 230, c("#3a1715"))
    s.rect(x0 + 40, y0 + 280, x1 - 40, y1 - 40, c("#1c3a2a"))
    s.rect(x0 + 100, y0 + 310, x1 - 100, y1 - 70, c("#47e08c"))
    # kiosk front: window with warm interior, wood counter, menu board
    s.sub("kiosk_front", 0.06, 0.38, 0.94, 0.86, c("#e3a35e"))
    s.sub("kiosk_front", 0.0, 0.0, 1.0, 0.36, c("#7a5232"))
    s.sub("kiosk_front", 0.0, 0.86, 1.0, 1.0, c("#55575a"))
    # pictograms: dark panels with a white symbol area
    for name in ("picto_bus", "picto_coffee", "picto_boat", "picto_info"):
        s.fill(name)
        s.sub(name, 0.22, 0.22, 0.78, 0.78, c("#e8e8e4"))
    s.sub("water", 0.15, 0.4, 0.45, 0.43, c("#4f8c8e"))
    s.sub("water", 0.55, 0.7, 0.85, 0.73, c("#4f8c8e"))
    s.render()


# ---------------------------------------------------------------------- facades
FACADE_PX = 512 / R.FACADE_W


def guide_facades():
    s = Sheet("T_MC_Facades", "GUIDE_Facades")
    c = R.colour
    glass, warm, sign, dark, frame = c("#33454f"), c("#d69d5a"), c("#d9d4c8"), c("#262a2e"), c("#3a3d42")
    designs = {
        "elev_store": dict(wall=c("#8f8c86"), win="ribbon"),
        "elev_cafe": dict(wall=c("#7a5a48"), win="punched"),
        "elev_bakery": dict(wall=c("#b8ab92"), win="punched"),
        "elev_office": dict(wall=c("#59606b"), win="ribbon"),
    }
    H = R.FACADE_H
    for name, d in designs.items():
        s.fill(name, d["wall"])

        def band(z0, z1, u0, u1, col):
            s.sub(name, u0, z0 / H, u1, z1 / H, col)
        band(0.0, 3.2, 0.03, 0.97, glass)               # storefront glass
        band(0.25, 2.9, 0.06, 0.94, warm if name != "elev_office" else c("#8ea6b0"))   # lit interior
        band(0.0, 2.6, 0.42, 0.58, dark)                # door
        band(3.2, 3.45, 0.0, 1.0, frame)                # canopy line (the modelled canopy sits here)
        band(3.5, 4.25, 0.08, 0.92, sign)               # blank signboard
        for z in (5.3, 9.7):
            if d["win"] == "ribbon":
                band(z, z + 2.3, 0.05, 0.95, glass)
            else:
                for u in (0.08, 0.38, 0.68):
                    band(z, z + 2.2, u, u + 0.24, glass)
        band(H - 0.5, H, 0.0, 1.0, c("#9a968e"))        # parapet
    s.fill("side_wall")
    for u in (0.12, 0.62):
        s.sub("side_wall", u, 0.3, u + 0.18, 0.8, c("#3b4248"))
    s.sub("side_wall", 0.0, 0.0, 1.0, 0.05, c("#6e6a63"))
    s.fill("roof")
    s.sub("roof", 0.1, 0.15, 0.45, 0.5, c("#6a6966"))
    s.sub("roof", 0.6, 0.55, 0.9, 0.85, c("#4d4c4a"))
    s.fill("shopfront")
    s.sub("shopfront", 0.05, 0.05, 0.95, 0.9, glass)
    s.sub("shopfront", 0.1, 0.12, 0.9, 0.82, warm)
    s.render()


# ---------------------------------------------------------------------- vehicles
def guide_vehicles():
    s = Sheet("T_MC_Vehicles", "GUIDE_Vehicles")
    c = R.colour
    glass, lamp, tail, black, teal = c("#28343c"), c("#efe6c4"), c("#b8392d"), c("#141416"), c("#3c8582")
    for key, (Lx, W, H) in R.VEHICLES.items():
        for view in ("side", "top", "nose", "tail"):
            s.fill(f"{key}_{view}")
        side, top, nose, tail_ = (f"{key}_{v}" for v in ("side", "top", "nose", "tail"))
        if key == "bus":
            s.sub(side, 0.04, 1.25 / H, 0.97, 2.65 / H, glass)
            s.sub(side, 0.82, 0.3 / H, 0.9, 2.65 / H, c("#3a4a52"))     # front door
            s.sub(side, 0.42, 0.3 / H, 0.5, 2.65 / H, c("#3a4a52"))     # middle door
            s.sub(side, 0.0, 0.55 / H, 1.0, 0.8 / H, teal)              # teal band
            wheels = (3.0, -2.9)
            r = 0.5
            s.sub(top, 0.12, 0.2, 0.8, 0.8, c("#cfc9bb"))               # roof AC unit
            s.sub(nose, 0.05, 1.2 / H, 0.95, 2.9 / H, glass)
        else:
            low = {"van": 1.2, "taxi": 0.9, "hatch": 0.95}[key]
            s.sub(side, 0.28 if key != "van" else 0.72, (low + 0.06) / H, 0.72 if key != "van" else 0.97,
                  (H - 0.1) / H, glass)
            if key == "van":
                s.sub(side, 0.05, 1.3 / H, 0.65, 1.42 / H, teal)
            wheels = {"van": (1.6, -1.7), "taxi": (1.45, -1.45), "hatch": (1.25, -1.25)}[key]
            r = 0.36 if key == "van" else 0.32
            s.sub(top, 0.62 if key != "van" else 0.84, 0.12, 0.74 if key != "van" else 0.97, 0.88, glass)
            s.sub(nose, 0.08, (low + 0.06) / H, 0.92, (H - 0.12) / H, glass)
        for wx in wheels:
            x0, y0, x1, y1 = s.region(side)
            px = (x1 - x0) / Lx
            s.disc(x0 + (wx + Lx / 2) * px, y1 - r * px, r * px, black)
        x0, y0, x1, y1 = s.region(nose)
        s.sub(nose, 0.06, 0.18, 0.24, 0.3, lamp)
        s.sub(nose, 0.76, 0.18, 0.94, 0.3, lamp)
        s.sub(tail_, 0.06, 0.2, 0.22, 0.34, tail)
        s.sub(tail_, 0.78, 0.2, 0.94, 0.34, tail)
        s.sub(tail_, 0.12, 0.5, 0.88, 0.85, glass)
    s.fill("wheel", black)
    s.disc(*[(a + b) / 2 for a, b in zip(s.region("wheel")[0::2], s.region("wheel")[1::2])], 20, c("#8a8c8e"))
    s.fill("under")
    s.render()


# ---------------------------------------------------------------------- clocktower (the harbor mesh, flat palette)
def guide_clocktower(src):
    """Front and side orthographic views of the harbor clocktower with its own palette texture."""
    tex = "T_MC_Clocktower"
    W, H = R.SHEETS[tex]["size"]
    out = {}
    for view, region in (("front", "tower_front"), ("side", "tower_side")):
        x0, y0, x1, y1 = R.SHEETS[tex]["regions"][region]["rect"]
        sc = _scene(f"GUIDE_Tower_{view}", x1 - x0, y1 - y0)
        sc.display.shading.color_type = "TEXTURE"
        sc.world.color = R.colour("#b5a687")
        ob = bpy.data.objects.new("g_tower_" + view, src.data)
        ob.matrix_world = src.matrix_world.copy()
        sc.collection.objects.link(ob)
        bb = [ob.matrix_world @ Vector(v) for v in ob.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        ctr = (lo + hi) / 2
        cam = bpy.data.cameras.new(sc.name + "_cam")
        cam.type = "ORTHO"
        cam.sensor_fit = "VERTICAL"
        cam.ortho_scale = hi.z - lo.z
        sc.render.pixel_aspect_x = 1.0
        # the region aspect matches the tower's (width / height); stretch with pixel aspect if it does not
        want = (x1 - x0) / (y1 - y0)
        have = ((hi.x - lo.x) if view == "front" else (hi.y - lo.y)) / (hi.z - lo.z)
        sc.render.pixel_aspect_y = 1.0
        sc.render.pixel_aspect_x = max(0.2, min(5.0, have / want)) if abs(have / want - 1) > 0.01 else 1.0
        co = bpy.data.objects.new(sc.name + "_cam", cam)
        if view == "front":
            co.location = (ctr.x, lo.y - 50, ctr.z)
            co.rotation_euler = (math.radians(90), 0, 0)
        else:
            co.location = (hi.x + 50, ctr.y, ctr.z)
            co.rotation_euler = (math.radians(90), 0, math.radians(90))
        sc.collection.objects.link(co)
        sc.camera = co
        path = os.path.join(K.GUIDES, f"guide_tower_{view}.png")
        _render(sc, path)
        out[view] = path
    return out


# ---------------------------------------------------------------------- skyline
def guide_skyline():
    s = Sheet("T_MC_Skyline", "GUIDE_Skyline")
    c = R.colour
    s.fill("panorama", c("#c9cdd0"))
    s.sub("panorama", 0.0, 0.0, 1.0, 0.45, c("#8b98a6"))           # far city band
    for i in range(18):
        u = i / 18 + 0.01
        h = 0.45 + 0.35 * abs(math.sin(i * 1.7))
        s.sub("panorama", u, 0.0, u + 0.04, h, c("#7d8a98"))
    for name in ("tower_a", "tower_b", "tower_c", "tower_d"):
        s.fill(name)
        for k in range(3):
            s.sub(name, 0.0, k / 3 + 0.04, 1.0, k / 3 + 0.08, c("#2f3a42"))   # floor slabs
        for k in range(1, 4):
            s.sub(name, k / 4 - 0.01, 0.0, k / 4 + 0.01, 1.0, c("#2f3a42"))   # mullions
    s.render()


def all_guides(world_objects):
    guide_ground(world_objects)
    guide_street()
    guide_facades()
    guide_vehicles()
    guide_skyline()
