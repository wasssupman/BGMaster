"""The 7 landmark textures of the Steampunk dock (PRODUCTION.md Texture plan, user: "랜드마크 7개 (권장)").

Pure data, shared by steam_textures.py (system python, paints the sheets) and steam_props.py (Blender, maps UVs).

Every landmark sheet except the envelope and the deck is 1024 x 1024 = 4 x 4 regions of 256 px. A region is one
painted material (riveted brass plates, red-brown hull planks, gauge face ...). A part built with sw="<region>"
gets real planar UVs inside that region: each face is projected on its dominant axis at `metres` per region
(shrunk to fit when the part is bigger), so the painted detail keeps a real-world size.
The envelope sheet is one continuous skin (u along the length, v around the section); the deck floor sheet is a
tileable 8 m plank tile (planks run left-right, sparse evenly spaced bolt rows, nothing else).

region entry: name: (cell index 0..15, kind, base rgb, accent rgb, metres per region)
kinds: planks, vplanks, plates, canvas, lattice, gauge, bands, flat, grate, porthole, swirl
"""
GRID = 4
SIZE = 1024

LANDMARKS = {
    "Gondola": dict(mat="MAT_Steam_Gondola", tex="T_SteamGondola_BC", regions={
        "hull": (0, "planks", (0.50, 0.21, 0.16), (0.30, 0.12, 0.10), 2.4),
        "hull_dark": (1, "planks", (0.33, 0.15, 0.12), (0.20, 0.09, 0.08), 2.4),
        "trim": (2, "plates", (0.88, 0.64, 0.26), (0.55, 0.35, 0.14), 1.6),
        "keel": (3, "plates", (0.30, 0.35, 0.45), (0.17, 0.19, 0.27), 2.0),
        "cabin": (4, "vplanks", (0.20, 0.52, 0.52), (0.11, 0.30, 0.33), 2.0),
        "roof": (5, "plates", (0.16, 0.42, 0.44), (0.09, 0.25, 0.28), 2.4),
        "deck": (6, "planks", (0.72, 0.52, 0.32), (0.46, 0.30, 0.18), 2.0),
        "frame": (7, "flat", (0.94, 0.89, 0.76), (0.70, 0.62, 0.50), 1.0),
        "brass": (8, "bands", (0.90, 0.68, 0.30), (0.58, 0.38, 0.16), 1.0),
        "porthole": (9, "porthole", (0.88, 0.64, 0.26), (1.00, 0.72, 0.34), 0.8),
        "rudder": (10, "canvas", (0.80, 0.28, 0.22), (0.95, 0.88, 0.72), 2.0),
        "iron": (11, "plates", (0.26, 0.30, 0.40), (0.15, 0.17, 0.24), 1.6),
    }),
    "Envelope": dict(mat="MAT_Steam_Envelope", tex="T_SteamEnvelope_BC", regions={}),
    "BoilerHouse": dict(mat="MAT_Steam_BoilerHouse", tex="T_SteamBoilerHouse_BC", regions={
        "wall": (0, "plates", (0.30, 0.58, 0.56), (0.17, 0.36, 0.38), 2.6),   # G3 r2 (QA M1): lighter verdigris so the shaded east face is not a black mass
        "boiler": (1, "plates", (0.78, 0.44, 0.24), (0.48, 0.24, 0.12), 1.8),
        "roof": (2, "plates", (0.27, 0.30, 0.40), (0.15, 0.17, 0.24), 2.6),
        "door": (3, "vplanks", (0.52, 0.33, 0.20), (0.32, 0.19, 0.11), 2.0),
        "gauge": (4, "gauge", (0.88, 0.64, 0.26), (0.96, 0.92, 0.80), 0.8),
        "brass": (5, "bands", (0.90, 0.68, 0.30), (0.58, 0.38, 0.16), 1.0),
        "base": (6, "plates", (0.46, 0.50, 0.58), (0.27, 0.30, 0.38), 2.6),   # G3 r2 (QA M1): lit slab top was a near-black mass at the screen edge
        "stack": (7, "bands", (0.24, 0.26, 0.33), (0.13, 0.14, 0.19), 2.0),
        "soot": (8, "plates", (0.20, 0.21, 0.27), (0.11, 0.11, 0.15), 2.0),
        "trim": (9, "flat", (0.93, 0.87, 0.72), (0.70, 0.62, 0.50), 1.0),
        "copper": (10, "bands", (0.80, 0.45, 0.26), (0.50, 0.25, 0.13), 1.0),
        "glassframe": (11, "plates", (0.88, 0.64, 0.26), (0.55, 0.35, 0.14), 0.8),
    }),
    "Crane": dict(mat="MAT_Steam_Crane", tex="T_SteamCrane_BC", regions={
        "pedestal": (0, "plates", (0.18, 0.47, 0.48), (0.10, 0.28, 0.31), 2.0),
        "gear": (1, "plates", (0.90, 0.67, 0.28), (0.58, 0.37, 0.15), 1.2),
        "cab": (2, "vplanks", (0.70, 0.26, 0.20), (0.44, 0.14, 0.12), 1.6),
        "jib": (3, "lattice", (0.20, 0.48, 0.48), (0.10, 0.27, 0.30), 2.0),
        "iron": (4, "plates", (0.28, 0.32, 0.42), (0.16, 0.18, 0.25), 1.6),
        "brass": (5, "bands", (0.90, 0.68, 0.30), (0.58, 0.38, 0.16), 1.0),
        "roof": (6, "plates", (0.14, 0.36, 0.39), (0.08, 0.21, 0.24), 1.6),
        "cable": (7, "flat", (0.18, 0.17, 0.20), (0.10, 0.10, 0.12), 1.0),
    }),
    "MooringTower": dict(mat="MAT_Steam_MooringTower", tex="T_SteamMooringTower_BC", regions={
        "girder": (0, "lattice", (0.16, 0.38, 0.42), (0.09, 0.22, 0.26), 2.5),
        "base": (1, "plates", (0.46, 0.50, 0.58), (0.27, 0.30, 0.38), 2.4),   # G3 r2 (QA M1): same, tower platform top
        "platform": (2, "planks", (0.62, 0.43, 0.27), (0.38, 0.24, 0.14), 2.0),
        "brass": (3, "bands", (0.90, 0.68, 0.30), (0.58, 0.38, 0.16), 1.0),
        "stair": (4, "grate", (0.22, 0.25, 0.33), (0.12, 0.13, 0.18), 1.2),
        "pennant": (5, "canvas", (0.82, 0.26, 0.22), (0.96, 0.90, 0.74), 1.2),
    }),
    "GasTankRack": dict(mat="MAT_Steam_GasTankRack", tex="T_SteamGasTankRack_BC", regions={
        "tank": (0, "plates", (0.34, 0.62, 0.54), (0.18, 0.38, 0.35), 1.6),
        "tank_b": (1, "plates", (0.80, 0.46, 0.26), (0.50, 0.25, 0.13), 1.6),
        "frame": (2, "plates", (0.24, 0.27, 0.36), (0.13, 0.14, 0.20), 1.4),
        "brass": (3, "bands", (0.90, 0.68, 0.30), (0.58, 0.38, 0.16), 0.8),
        "strap": (4, "flat", (0.45, 0.27, 0.18), (0.28, 0.16, 0.10), 0.8),
        "valve": (5, "gauge", (0.88, 0.64, 0.26), (0.96, 0.92, 0.80), 0.6),
        # Rev 1 r1 (QA 8): glass gas tanks - swirling gas behind glass, darker swirl, bright rim highlight
        "glass_teal": (6, "swirl", (0.36, 0.66, 0.62), (0.12, 0.34, 0.38), 1.9),
        "glass_amber": (7, "swirl", (0.88, 0.58, 0.30), (0.50, 0.22, 0.12), 1.9),
    }),
    "DeckFloor": dict(mat="MAT_Steam_DeckFloor", tex="T_SteamDeckFloor_BC", regions={}, tile_m=8.0),
}


def region_rect(index):
    """(u0, v0, u1, v1) of a region cell in 0..1 UV space (row 0 at the top of the image)."""
    c, r = index % GRID, index // GRID
    return (c / GRID, (GRID - 1 - r) / GRID, (c + 1) / GRID, (GRID - r) / GRID)
