"""Texture sheets of the ModernCity theme and the named regions inside them (pixels, top-left origin).

Every sheet is painted by Codex over a guide rendered from the blockout (`mc_guides.py`), so a region's place in the
painting is the place the guide gave it. `mc_kit` maps mesh faces into these rectangles; `mc_textures` fits Codex's
painting to the sheet size. Fallback colours are only for the blockout preview and the guides.
"""

SHEETS = {}


def sheet(name, w, h, wrap="Clamp"):
    SHEETS[name] = dict(size=(w, h), wrap=wrap, regions={})
    return SHEETS[name]["regions"]


def colour(hex_):
    hex_ = hex_.lstrip("#")
    return tuple(int(hex_[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


# --- Ground: one top-down painting of the part of the world the battle camera sees --------------------------------
GROUND_RECT = (-27.0, -11.0, 27.0, 19.4)           # world x0, y0, x1, y1 (metres); 54 x 30.4 = 16:9
sheet("T_MC_Ground", 2048, 1152)

# --- Street furniture atlas: 4 x 4 cells of 512 px ----------------------------------------------------------------
_STREET = [
    [("steel_dark", "#2e3136"), ("steel_light", "#8c9194"), ("wood", "#8c5c38"), ("glass", "#73999e")],
    [("concrete", "#9e998f"), ("canal_wall", "#7f7a70"), ("foliage", "#6b8038"), ("bark", "#594030")],
    [("bike_paint", "#33807f"), ("rubber", "#151517"), ("signals", "#1f1f21"), ("kiosk_front", "#806650")],
    [("pictos", "#264d66"), ("water", "#144d54"), ("canopy", "#99998c"), ("deck", "#66666b")],
]
r = sheet("T_MC_Street", 2048, 2048)
for row, cells in enumerate(_STREET):
    for col, (name, hx) in enumerate(cells):
        r[name] = dict(rect=(col * 512, row * 512, col * 512 + 512, row * 512 + 512), color=colour(hx))
# sub-cells
x0, y0 = 2 * 512, 2 * 512
r["signal_car"] = dict(rect=(x0, y0, x0 + 256, y0 + 512), color=colour("#202024"))
r["signal_walk"] = dict(rect=(x0 + 256, y0, x0 + 512, y0 + 512), color=colour("#202024"))
r["walk_lit"] = dict(rect=(x0 + 256, y0 + 256, x0 + 512, y0 + 512), color=colour("#47e08c"))   # lit green figure
x0, y0 = 0, 3 * 512
for i, (name, hx) in enumerate([("picto_bus", "#24506b"), ("picto_coffee", "#3b3b3b"),
                                ("picto_boat", "#24506b"), ("picto_info", "#24506b")]):
    cx, cy = x0 + (i % 2) * 256, y0 + (i // 2) * 256
    r[name] = dict(rect=(cx, cy, cx + 256, cy + 256), color=colour(hx))
# a near-flat patch in the middle of the water cell (the shader's glint does the rest)
r["water_flat"] = dict(rect=(512 + 192, 1536 + 192, 512 + 320, 1536 + 320), color=colour("#144d54"))

# --- Facades: four shop-building elevations (9 m x 13.36 m each), side wall, roof, shopfront --------------------------
FACADE_W, FACADE_H = 9.0, 13.36                     # metres; 512 x 760 px at ~56.9 px/m
CANOPY_Z = (3.2, 3.45)                              # metres: the canopy slab every elevation leaves room for
r = sheet("T_MC_Facades", 2048, 1152)
for i, (name, hx) in enumerate([("elev_store", "#8f8c86"), ("elev_cafe", "#7a5a48"),
                                ("elev_bakery", "#b8ab92"), ("elev_office", "#59606b")]):
    r[name] = dict(rect=(i * 512, 0, i * 512 + 512, 760), color=colour(hx))
SIDE_BAND = (10.0, 4.0)                             # metres a side-wall band spans (depth x height)
r["side_wall"] = dict(rect=(0, 768, 980, 1152), color=colour("#858079"))
r["roof"] = dict(rect=(996, 768, 1508, 1152), color=colour("#5c5b59"))
r["shopfront"] = dict(rect=(1524, 768, 2036, 1152), color=colour("#3d4a52"))

# --- Vehicles: orthographic views packed on one sheet --------------------------------------------------------------
VEHICLES = {   # length (x), width (y), height (z), metres
    "bus": (10.5, 2.55, 3.15),
    "van": (5.2, 2.0, 2.3),
    "taxi": (4.6, 1.8, 1.5),
    "hatch": (3.9, 1.75, 1.5),
}
VEHICLE_PX = 92.0                                   # px per metre on the vehicle sheet
VEHICLE_COLOURS = {"bus": "#e6e0d1", "van": "#d9d9d6", "taxi": "#e0c060", "hatch": "#7f8f99"}


def _pack_vehicles():
    r = sheet("T_MC_Vehicles", 2048, 1152)
    pad = 14
    x, y, shelf = pad, pad, 0
    for name, (L, W, H) in VEHICLES.items():
        views = [("side", L, H), ("top", L, W), ("nose", W, H), ("tail", W, H)]
        for view, a, b in views:
            w, h = int(round(a * VEHICLE_PX)), int(round(b * VEHICLE_PX))
            if x + w + pad > 2048:
                x, y, shelf = pad, y + shelf + pad, 0
            r[f"{name}_{view}"] = dict(rect=(x, y, x + w, y + h), color=colour(VEHICLE_COLOURS[name]))
            x += w + pad
            shelf = max(shelf, h)
    wheel = int(round(0.9 * VEHICLE_PX))
    if x + 2 * (wheel + pad) > 2048:
        x, y, shelf = pad, y + shelf + pad, 0
    r["wheel"] = dict(rect=(x, y, x + wheel, y + wheel), color=colour("#18181a"))
    r["under"] = dict(rect=(x + wheel + pad, y, x + 2 * wheel + pad, y + wheel), color=colour("#2a2a2c"))
    bottom = max(v["rect"][3] for v in r.values())
    assert bottom <= 1152, f"vehicle sheet overflows: {bottom}"


_pack_vehicles()

# --- Clocktower (harbor 20_Clocktower x 1.5): front elevation, roof plan, clock face, stone patch --------------------
r = sheet("T_MC_Clocktower", 1024, 1536)
r["tower_front"] = dict(rect=(16, 16, 476, 1520), color=colour("#c9b896"))
r["tower_side"] = dict(rect=(508, 16, 968, 1520), color=colour("#c2b08e"))
r["tower_roof"] = dict(rect=(984, 16, 1016, 216), color=colour("#3e7a72"))
r["tower_stone"] = dict(rect=(984, 240, 1016, 440), color=colour("#b5a687"))

# --- Skyline: far city panorama plus four glass-tower facade bays (16 m x 12 m each) --------------------------------
r = sheet("T_MC_Skyline", 2048, 1152)
r["panorama"] = dict(rect=(0, 0, 2048, 768), color=colour("#8b98a6"))
for i, (name, hx) in enumerate([("tower_a", "#5f7a8c"), ("tower_b", "#7f8c99"),
                                ("tower_c", "#4e5f6b"), ("tower_d", "#9aa3a6")]):
    r[name] = dict(rect=(i * 512, 768, i * 512 + 512, 1152), color=colour(hx))

# --- Repeating ground tiles for the world outside the painted ground (crops of the Codex ground painting) ------------
SHEETS["T_MC_Water"] = SHEETS["T_MC_Street"]       # MAT_MC_Water: same painting, glint shader keyword on
SHEETS["T_MC_StreetLit"] = SHEETS["T_MC_Street"]    # MAT_MC_StreetLit: unlit HDR copy (walk light, kiosk window)
SHEETS["T_MC_FacadesLit"] = SHEETS["T_MC_Facades"]  # MAT_MC_FacadesLit: unlit HDR copy (lit shopfronts)
BUS_DOORS = {"rear": (0.091, 0.179), "mid": (0.490, 0.584)}   # door spans on the painted bus side (u, nose at u=1)
BUS_DOOR_Z = (0.27, 2.69)

sheet("T_MC_PlazaTile", 1024, 1024, wrap="Repeat")
sheet("T_MC_AsphaltTile", 1024, 1024, wrap="Repeat")
TILE_M = 8.0                                        # metres per tile repeat


def uv_rect(tex, region, inset=0.015):
    """Region as (u0, v0, u1, v1) in UV space (v up), shrunk by `inset` of its size to keep off the neighbours."""
    s = SHEETS[tex]
    W, H = s["size"]
    x0, y0, x1, y1 = s["regions"][region]["rect"]
    dx, dy = (x1 - x0) * inset, (y1 - y0) * inset
    return ((x0 + dx) / W, 1 - (y1 - dy) / H, (x1 - dx) / W, 1 - (y0 + dy) / H)


def region_colour(tex, region):
    return SHEETS[tex]["regions"][region]["color"]
