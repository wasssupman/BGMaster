"""Street Festival prop library. Each function returns an unbuilt fest_kit.Prop.

Conventions: metres, origin at base centre, front faces -Y. Light sockets: LGT_Lantern (warm,
small), LGT_Big (warm, wide), LGT_Crystal (lavender), LGT_Window (dim warm).
"""
import math
from fest_kit import Prop, catenary, segs_for
from fest_palette import *  # noqa: F401,F403

STALL_STYLES = {
    "A": dict(awning=(CRIMSON, CREAM), skirt=(RED_ORANGE, CREAM), sign=CRIMSON, lantern=ORANGE),
    "B": dict(awning=(TEAL, CREAM), skirt=(TEAL_DARK, MINT), sign=TEAL_DARK, lantern=GOLD),
    "C": dict(awning=(VIOLET, GOLD), skirt=(PURPLE, LAVENDER), sign=PURPLE, lantern=CRIMSON),
}


def food_stall(v="A"):
    s = STALL_STYLES[v]
    p = Prop(f"SM_FoodStall_{v}")
    p.box((3.1, 1.85, 0.14), (0, 0, 0), sw=W_DARK, base=True)
    p.box((3.0, 0.1, 2.45), (0, 0.82, 0.14), sw=W_MID, base=True)
    for x in (-1.45, 1.45):
        p.box((0.15, 0.15, 2.3), (x, -0.8, 0.14), sw=W_DARK, base=True, wonk=1.2)
        p.box((0.15, 0.15, 2.75), (x, 0.8, 0.14), sw=W_DARK, base=True, wonk=1.0)
    p.box((2.9, 0.78, 0.92), (0, -0.42, 0.14), sw=W_LIGHT, base=True)
    p.stripes(7, (2.96, 0.05, 0.84), (0, -0.84, 0.6), (0, 0, 0), s["skirt"])
    p.box((3.08, 0.9, 0.09), (0, -0.44, 1.07), sw=W_DARK, base=True)
    # sloped striped awning, low at the front
    ang = math.degrees(math.atan2(0.52, 2.15))
    p.stripes(7, (3.3, 2.2, 0.05), (0, -0.2, 2.62), (-ang, 0, 0), s["awning"])
    p.scallops(-1.65, 1.65, 7, -1.27, 2.36, 0.22, s["awning"][::-1])
    # blank sign board on the roof
    p.box((1.85, 0.07, 0.72), (0, 0.9, 2.86), sw=GOLD, base=True)
    p.box((1.62, 0.09, 0.52), (0, 0.88, 2.96), sw=s["sign"], base=True)
    p.cyl(0.17, 0.05, loc=(0, 0.83, 3.22), rot=(90, 0, 0), sw=CREAM, segs=12)
    for x in (-1.0, 0.0, 1.0):
        p.lantern((x, -1.05, 2.25), r=0.15, h=0.32, sw=s["lantern"], cap=W_DARK, string=0.08,
                  light="Lantern" if x == 0.0 else None)
    if v == "A":  # skewer grill and bowls
        p.box((1.1, 0.45, 0.16), (-0.6, -0.42, 1.16), sw=IRON, base=True)
        p.box((1.0, 0.36, 0.03), (-0.6, -0.42, 1.32), sw=ORANGE, base=True, glow=True)
        for i in range(6):
            p.box((0.05, 0.62, 0.05), (-1.0 + i * 0.16, -0.45, 1.38), sw=W_LIGHT, rot=(0, 0, 6), bevel=0.01)
            p.sphere(0.06, loc=(-1.0 + i * 0.16, -0.45, 1.41), sw=FRUIT_ORANGE if i % 2 else COPPER, segs=6)
        for i, x in enumerate((0.45, 0.85, 1.2)):
            p.lathe([(0.1, 0), (0.17, 0.06), (0.2, 0.14)], loc=(x, -0.5, 1.16), sw=CREAM, segs=10, cap_top=False)
            p.blob(0.14, loc=(x, -0.5, 1.28), sw=(FRUIT_RED, GOLD, LIME)[i], scale=(1, 1, 0.5), sub=1)
    elif v == "B":  # sweets jars and candy cones
        for i, x in enumerate((-1.1, -0.7, -0.3)):
            p.cyl(0.16, 0.42, loc=(x, -0.4, 1.16), sw=(MINT, PINK, GOLD)[i], segs=10)
            p.cyl(0.18, 0.06, loc=(x, -0.4, 1.58), sw=W_DARK, segs=10)
        for i, x in enumerate((0.3, 0.55, 0.8, 1.05)):
            p.cyl(0.09, 0.32, loc=(x, -0.55, 1.16), sw=CREAM, segs=8, r_top=0.12)
            p.blob(0.13, loc=(x, -0.55, 1.55), sw=(PINK, LAVENDER, MINT, PINK)[i], sub=1, jitter=0.18)
    else:  # trinkets: masks and pinwheels on the back wall
        for i, x in enumerate((-1.05, -0.35, 0.35, 1.05)):
            p.cyl(0.2, 0.06, loc=(x, 0.74, 1.75 + (i % 2) * 0.35), rot=(90, 0, 0), sw=(CREAM, GOLD, LAVENDER, CRIMSON)[i], segs=12)
            p.sphere(0.045, loc=(x - 0.07, 0.69, 1.8 + (i % 2) * 0.35), sw=IRON, segs=6)
            p.sphere(0.045, loc=(x + 0.07, 0.69, 1.8 + (i % 2) * 0.35), sw=IRON, segs=6)
        for i, x in enumerate((-0.8, 0.0, 0.8)):
            p.cyl(0.02, 0.5, loc=(x, -0.6, 1.16), sw=W_DARK, segs=5)
            for k in range(4):
                a = k * 90 + 20 * i
                p.prism([(0, 0), (0.17, 0.04), (0.12, 0.15)], 0.02, loc=(x, -0.64, 1.68), rot=(0, a, 0),
                        sw=(CRIMSON, GOLD, TEAL, PINK)[k])
    return p


def stage():
    p = Prop("SM_Stage")
    p.box((5.0, 3.0, 0.58), (0, 0, 0), sw=W_DARK, base=True)
    p.box((5.3, 3.3, 0.13), (0, 0, 0.58), sw=W_LIGHT, base=True)
    for i in range(6):
        p.box((0.03, 3.28, 0.02), (-2.2 + i * 0.88, 0, 0.71), sw=W_MID, base=True, bevel=0)
    p.box((5.34, 0.06, 0.58), (0, -1.66, 0.0), sw=CRIMSON, base=True)
    p.box((5.38, 0.08, 0.1), (0, -1.68, 0.55), sw=GOLD, base=True)
    p.scallops(-2.65, 2.65, 9, -1.72, 0.55, 0.16, (GOLD, CRIMSON))
    p.box((1.5, 0.42, 0.24), (0, -1.95, 0), sw=W_MID, base=True)
    p.box((1.5, 0.4, 0.48), (0, -1.75, 0), sw=W_MID, base=True)
    for x in (-2.45, 2.45):
        p.box((0.22, 0.22, 3.7), (x, 1.45, 0.71), sw=CRIMSON, base=True)
        p.box((0.34, 0.34, 0.18), (x, 1.45, 0.71), sw=GOLD, base=True)
        p.lantern((x, 1.45, 5.32), r=0.26, h=0.48, sw=ORANGE, cap=W_DARK, light="Big" if x < 0 else "Lantern", sway=False)
        p.box((0.06, 0.06, 0.62), (x, 1.45, 4.7), sw=W_DARK, base=True, bevel=0)
    p.box((5.3, 0.26, 0.3), (0, 1.45, 4.42), sw=W_DARK, base=True)
    p.box((4.7, 0.08, 3.5), (0, 1.52, 0.71), sw=PURPLE, base=True)
    for x, a in ((-1.9, 8), (1.9, -8)):
        p.box((1.0, 0.1, 3.3), (x, 1.38, 0.9), rot=(0, a, 0), sw=CRIMSON, base=True, taper=0.55)
    p.scallops(-2.4, 2.4, 8, 1.35, 4.4, 0.2, (GOLD, CRIMSON))
    # drums on stage
    _drum(p, (-0.9, 0.5, 0.71), 0.48)
    for x, r in ((0.6, 0.26), (1.15, 0.22)):
        p.lathe([(r, 0), (r * 1.08, 0.2), (r, 0.42)], loc=(x, 0.3, 0.71), sw=CRIMSON, segs=12)
        p.cyl(r * 1.02, 0.03, loc=(x, 0.3, 1.13), sw=CREAM, segs=12)
    return p


def _drum(p, base, r):
    x, y, z = base
    h = r * 2.6
    for sx in (-1, 1):
        p.box((0.1, 0.1, h * 0.9), (x + sx * r * 0.7, y - 0.2, z), rot=(0, sx * -14, 0), sw=W_DARK, base=True)
        p.box((0.1, 0.1, h * 0.9), (x + sx * r * 0.7, y + 0.2, z), rot=(0, sx * -14, 0), sw=W_DARK, base=True)
    cz = z + h * 0.58
    prof = [(r * 0.88, -r * 0.9), (r, -r * 0.45), (r * 1.06, 0), (r, r * 0.45), (r * 0.88, r * 0.9)]
    n = segs_for(r * 1.06, 14)  # shell and drum heads share one facet count
    p.lathe(prof, loc=(x, y, cz), rot=(0, 90, 0), sw=CRIMSON, segs=n, cap_bottom=False, cap_top=False, auto_segs=False)
    for sx in (-1, 1):
        p.cyl(r * 0.9, 0.04, loc=(x + sx * r * 0.88 - (0.04 if sx > 0 else 0), y, cz), rot=(0, 90, 0), sw=CREAM, segs=n, auto_segs=False)
        for k in range(10):
            a = 2 * math.pi * k / 10
            p.sphere(0.03, loc=(x + sx * r * 0.82, y + math.cos(a) * r * 0.86, cz + math.sin(a) * r * 0.86), sw=BRASS, segs=5)
    p.tube([(x - r * 0.5, y - r * 1.05, cz + r * 0.3), (x, y - r * 1.1, cz - r * 0.2), (x + r * 0.5, y - r * 1.05, cz + r * 0.3)], 0.025, sw=GOLD)


def festival_drum():
    p = Prop("SM_FestivalDrum")
    p.box((1.5, 1.0, 0.12), (0, 0, 0), sw=W_DARK, base=True)
    _drum(p, (0, 0, 0.12), 0.55)
    for x in (-0.25, 0.25):
        p.box((0.05, 0.55, 0.05), (x, -0.62, 0.17), rot=(0, 0, 25 if x < 0 else -20), sw=W_LIGHT, bevel=0.01)
    return p


def festival_gate():
    p = Prop("SM_FestivalGate")
    for x in (-2.6, 2.6):
        p.box((0.75, 0.75, 0.5), (x, 0, 0), sw=ST_MID, base=True, bevel=0.05)
        p.box((0.46, 0.46, 4.4), (x, 0, 0.5), sw=CRIMSON, base=True, taper=0.94)
        p.box((0.36, 0.05, 2.2), (x, -0.25, 1.4), sw=CREAM, base=True)
        p.box((0.4, 0.06, 0.1), (x, -0.27, 3.55), sw=GOLD, base=True)
        p.box((0.4, 0.06, 0.1), (x, -0.27, 1.38), sw=GOLD, base=True)
    p.box((6.0, 0.32, 0.32), (0, 0, 3.75), sw=W_DARK, base=True)
    p.box((7.0, 0.55, 0.36), (0, 0, 4.6), sw=CRIMSON, base=True)
    for x, a in ((-3.6, -14), (3.6, 14)):
        p.box((0.9, 0.56, 0.34), (x, 0, 4.72), rot=(0, a, 0), sw=CRIMSON, base=True)
    p.box((7.6, 1.15, 0.32), (0, 0, 4.96), sw=TEAL_DARK, base=True, taper=0.9, taper_y=0.55)
    for x, a in ((-3.95, -16), (3.95, 16)):
        p.box((0.8, 1.0, 0.24), (x, 0, 5.1), rot=(0, a, 0), sw=TEAL_DARK, base=True)
    p.box((7.0, 0.3, 0.12), (0, 0, 5.28), sw=GOLD, base=True)
    p.box((1.7, 0.16, 0.95), (0, -0.05, 3.98), sw=GOLD, base=True)
    p.box((1.45, 0.18, 0.72), (0, -0.07, 4.09), sw=CRIMSON, base=True)
    p.cyl(0.22, 0.05, loc=(0, -0.17, 4.45), rot=(90, 0, 0), sw=GOLD, segs=12)
    for x in (-1.6, -0.55, 0.55, 1.6):
        p.lantern((x, 0, 3.58), r=0.2, h=0.42, sw=CRIMSON if abs(x) > 1 else ORANGE, cap=W_DARK, string=0.16,
                  light="Lantern" if abs(x) == 1.6 else None)
    return p


def banner_pole(v="A"):
    col = {"A": CRIMSON, "B": TEAL, "C": VIOLET}[v]
    p = Prop(f"SM_BannerPole_{v}")
    p.box((0.55, 0.55, 0.35), (0, 0, 0), sw=ST_MID, base=True, bevel=0.05)
    p.cyl(0.09, 5.4, loc=(0, 0, 0.35), sw=W_DARK, segs=8, r_top=0.07)
    p.box((1.0, 0.08, 0.08), (0.3, 0, 5.05), sw=W_DARK, bevel=0.01)
    p.lathe([(0.05, 0), (0.13, 0.1), (0.09, 0.25), (0.01, 0.42)], loc=(0, 0, 5.7), sw=BRASS, segs=8)
    pts = [(0, 0), (0.8, 0), (0.8, -2.5), (0.4, -2.15), (0, -2.5)]
    with p.swaying(5.0, 2.5, 1.0, 0.4):
        p.prism(pts, 0.035, loc=(-0.07, 0, 5.0), sw=col)
        p.box((0.84, 0.05, 0.1), (0.33, 0, 4.98), sw=GOLD, bevel=0.01)
        p.box((0.84, 0.05, 0.08), (0.33, 0, 3.05), sw=GOLD, bevel=0.01)
        p.cyl(0.18, 0.04, loc=(0.33, -0.04, 4.1), rot=(90, 0, 0), sw=GOLD, segs=10)
    p.box((0.3, 0.06, 0.06), (0, 0, 4.2), sw=IRON, bevel=0)
    return p


FACADES = {
    "A": dict(wall=PINK, roof=ROOF, trim=W_DARK, shutter=TEAL, floors=2, balcony=True, awning=(TEAL, CREAM)),
    "B": dict(wall=PLASTER, roof=TEAL_DARK, trim=W_DARK, shutter=CRIMSON, floors=2, balcony=False, awning=(CRIMSON, CREAM)),
    "C": dict(wall=LAVENDER, roof=VIOLET, trim=W_DARK, shutter=GOLD, floors=3, balcony=True, awning=None),
    "D": dict(wall=MINT, roof=ROOF, trim=W_MID, shutter=VIOLET, floors=2, balcony=False, awning=(GOLD, CREAM)),
}


def facade(v="A", width=6.4):
    s = FACADES[v]
    p = Prop(f"SM_Facade_{v}")
    W, D, FH = width, 4.0, 2.9
    H = FH * s["floors"]
    p.box((W, D, H), (0, D / 2, 0), sw=s["wall"], base=True, bevel=0.04)
    p.box((W + 0.08, D + 0.08, 0.65), (0, D / 2, 0), sw=ST_MID, base=True, bevel=0.04)
    for f in range(1, s["floors"]):
        p.box((W + 0.14, 0.2, 0.22), (0, -0.04, f * FH - 0.11), sw=s["trim"], base=True)
    for x in (-W / 2 + 0.08, W / 2 - 0.08):
        p.box((0.2, 0.2, H), (x, -0.04, 0), sw=s["trim"], base=True)
    # ground floor: door + shop window, lit inside
    p.box((1.0, 0.12, 2.1), (-W * 0.25, -0.02, 0.0), sw=W_DARK, base=True)
    p.box((1.25, 0.1, 2.25), (-W * 0.25, 0.01, 0.0), sw=s["trim"], base=True)
    p.box((1.9, 0.1, 1.2), (W * 0.18, -0.03, 0.75), sw=GLOW, base=True, glow=True)
    p.box((2.1, 0.08, 1.4), (W * 0.18, 0.0, 0.65), sw=s["trim"], base=True)
    p.box((0.06, 0.12, 1.2), (W * 0.18, -0.06, 0.75), sw=s["trim"], base=True, bevel=0)
    p.socket("Window", (W * 0.18, -0.6, 1.3))
    if s["awning"]:
        p.stripes(5, (2.5, 0.9, 0.04), (W * 0.18, -0.42, 2.2), (-18, 0, 0), s["awning"])
        p.scallops(W * 0.18 - 1.25, W * 0.18 + 1.25, 5, -0.86, 2.06, 0.16, s["awning"][::-1])
    # upper windows
    n = 3 if W > 5.5 else 2
    for f in range(1, s["floors"]):
        for i in range(n):
            x = -W / 2 + W * (i + 0.5) / n
            z = f * FH + 0.55
            lit = p.rng.random() < 0.45
            p.box((0.86, 0.12, 1.25), (x, -0.02, z), sw=s["trim"], base=True)
            p.box((0.66, 0.1, 1.05), (x, -0.05, z + 0.1), sw=GLOW if lit else INDIGO, base=True, glow=lit)
            p.box((0.05, 0.12, 1.05), (x, -0.08, z + 0.1), sw=s["trim"], base=True, bevel=0)
            for sx in (-1, 1):
                p.box((0.34, 0.06, 1.12), (x + sx * 0.62, -0.06, z + 0.05), rot=(0, 0, sx * 10), sw=s["shutter"], base=True)
            p.box((0.95, 0.3, 0.2), (x, -0.16, z - 0.18), sw=W_MID, base=True)
            p.flower_bush((x, -0.18, z - 0.02), r=0.17, n_flowers=4, sx=2.0, blobs=2)  # one planting per window box
    if s["balcony"]:
        bx, bz, bw = W * 0.18, FH, 2.2
        p.box((bw, 0.95, 0.14), (bx, -0.45, bz), sw=W_DARK, base=True)
        for i in range(8):
            p.box((0.05, 0.05, 0.72), (bx - bw / 2 + 0.08 + i * (bw - 0.16) / 7, -0.88, bz + 0.14), sw=s["trim"], base=True, bevel=0)
        p.box((bw, 0.08, 0.08), (bx, -0.88, bz + 0.86), sw=s["trim"], base=True)
        p.box((bw * 0.95, 0.03, 0.42), (bx, -0.92, bz + 0.3), sw=CRIMSON, base=True)
    # pitched roof running along X, ridge parallel to the street
    pitch = 34
    run = D / 2 + 0.35
    slope = run / math.cos(math.radians(pitch))
    rise = math.tan(math.radians(pitch)) * (D / 2)
    for sy in (-1, 1):
        cy = D / 2 + sy * (run / 2 - 0.0)
        p.box((W + 0.5, slope, 0.18), (0, cy, H + rise / 2 - 0.12), rot=(sy * -pitch, 0, 0), sw=s["roof"], bevel=0.03)
    for k in range(3):
        t = (k + 1) / 4
        y = -0.35 + t * run * 0.98
        z = H - 0.1 + t * (rise + 0.15) + 0.07
        p.box((W + 0.52, 0.06, 0.07), (0, y, z), rot=(-pitch, 0, 0), sw=s["trim"], bevel=0)
    p.box((W + 0.55, 0.26, 0.2), (0, D / 2, H + rise + 0.03), sw=s["trim"], base=False)
    # gable triangles at the ends
    for sx in (-1, 1):
        p.prism([(-D / 2, 0), (D / 2, 0), (0, rise)], 0.1, loc=(sx * (W / 2 - 0.05), D / 2, H), rot=(0, 0, 90), sw=s["wall"])
    if p.rng.random() < 0.7:
        cx = p.rng.uniform(-W * 0.3, W * 0.3)
        p.box((0.55, 0.55, 1.6), (cx, D / 2 + 0.6, H + rise * 0.3), sw=ST_DARK, base=True)
        p.box((0.7, 0.7, 0.14), (cx, D / 2 + 0.6, H + rise * 0.3 + 1.6), sw=ST_MID, base=True)
    # small hanging lantern by the door
    p.box((0.45, 0.06, 0.06), (-W * 0.25 + 0.75, -0.2, 2.45), sw=IRON, bevel=0)
    p.lantern((-W * 0.25 + 0.95, -0.24, 2.42), r=0.13, h=0.28, sw=ORANGE, cap=IRON, light="Lantern")
    return p


def barrel(p=None, loc=(0, 0, 0), name="SM_Barrel"):
    own = p is None
    p = p or Prop(name)
    x, y, z = loc
    p.lathe([(0.3, 0), (0.35, 0.22), (0.37, 0.45), (0.35, 0.68), (0.3, 0.9)], loc=(x, y, z), sw=W_MID, segs=12,
            sw_fn=lambda i: W_LIGHT if i % 2 == 0 else W_MID)
    for h, r in ((0.12, 0.33), (0.78, 0.33), (0.45, 0.385)):
        p.lathe([(r, -0.04), (r + 0.015, 0), (r, 0.04)], loc=(x, y, z + h), sw=IRON, segs=12, cap_bottom=False, cap_top=False)
    p.cyl(0.27, 0.02, loc=(x, y, z + 0.88), sw=W_DARK, segs=12)
    return p if own else None


def barrel_stack():
    p = Prop("SM_BarrelStack")
    barrel(p, (-0.38, 0, 0)); barrel(p, (0.38, 0.05, 0))
    p.box((1.5, 0.5, 0.06), (0, 0, 0.9), rot=(0, 0, 4), sw=W_LIGHT, base=True)
    barrel(p, (0.05, 0.02, 0.96))
    p.blob(0.24, loc=(0.85, -0.25, 0.2), sw=CREAM, scale=(1, 0.9, 0.85), jitter=0.1)
    p.blob(0.2, loc=(0.75, -0.35, 0.5), sw=W_LIGHT, scale=(1, 0.9, 0.85), jitter=0.1)
    return p


def crate(p=None, loc=(0, 0, 0), s=0.72, rot=0.0, name="SM_Crate", fruit=None):
    own = p is None
    p = p or Prop(name)
    x, y, z = loc
    p.box((s, s, s), (x, y, z), rot=(0, 0, rot), sw=W_LIGHT, base=True, bevel=0.03)
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for k in (-1, 1):
        for axis in (0, 1):
            dx, dy = ((k * s / 2, 0) if axis == 0 else (0, k * s / 2))
            px, py = x + dx * c - dy * sn, y + dx * sn + dy * c
            p.box((0.06 if axis == 0 else s + 0.02, s + 0.02 if axis == 0 else 0.06, 0.08), (px, py, z + s - 0.04),
                  rot=(0, 0, rot), sw=W_MID, bevel=0.01)
            p.box((0.06 if axis == 0 else s + 0.02, s + 0.02 if axis == 0 else 0.06, 0.08), (px, py, z + 0.04),
                  rot=(0, 0, rot), sw=W_MID, bevel=0.01)
    if fruit is not None:
        for i in range(9):
            fx, fy = p.rng.uniform(-s * 0.33, s * 0.33), p.rng.uniform(-s * 0.33, s * 0.33)
            p.sphere(0.11, loc=(x + fx, y + fy, z + s + 0.03 + p.rng.uniform(0, 0.08)), sw=fruit[i % len(fruit)], segs=8)
    return p if own else None


def crate_stack():
    p = Prop("SM_CrateStack")
    crate(p, (-0.4, 0, 0), rot=3); crate(p, (0.4, 0.05, 0), rot=-4)
    crate(p, (0.0, 0.0, 0.72), s=0.66, rot=14, fruit=(FRUIT_RED, FRUIT_ORANGE, LIME))
    crate(p, (1.05, -0.3, 0), s=0.6, rot=22, fruit=(LIME, FRUIT_ORANGE))
    return p


def flower_pot(v="A"):
    p = Prop(f"SM_FlowerPot_{v}")
    p.lathe([(0.22, 0), (0.3, 0.38), (0.34, 0.42), (0.34, 0.5), (0.3, 0.5)], sw=COPPER, segs=12, cap_top=False)
    p.cyl(0.29, 0.02, loc=(0, 0, 0.44), sw=W_DARK, segs=12)
    flowers = {"A": (PINK, CREAM, GOLD), "B": (CRIMSON, GOLD, ORANGE), "C": (LAVENDER, CREAM, PINK)}[v]
    p.flower_bush((0, 0, 0.42), r=0.38, flowers=flowers, n_flowers=10)
    return p


def lantern_post():
    p = Prop("SM_LanternPost")
    p.box((0.5, 0.5, 0.3), (0, 0, 0), sw=ST_MID, base=True, bevel=0.05)
    p.box((0.16, 0.16, 3.2), (0, 0, 0.3), sw=W_DARK, base=True, taper=0.85)
    p.lathe([(0.12, 0), (0.15, 0.1), (0.02, 0.32)], loc=(0, 0, 3.5), sw=BRASS, segs=8)
    p.box((1.0, 0.08, 0.1), (0.45, 0, 3.15), sw=W_DARK, bevel=0.01)
    p.box((0.06, 0.06, 0.6), (0.25, 0, 2.85), rot=(0, 45, 0), sw=W_DARK, bevel=0)
    p.lantern((0.82, 0, 3.08), r=0.22, h=0.46, sw=ORANGE, cap=W_DARK, string=0.08, light="Lantern")
    p.box((0.6, 0.08, 0.08), (-0.22, 0, 2.7), sw=W_DARK, bevel=0.01)
    p.lantern((-0.42, 0, 2.66), r=0.13, h=0.28, sw=CRIMSON, cap=W_DARK)
    return p


def lantern_bollard():
    """Knee-high lantern for the camera-side edge, so nothing tall overlaps the battle floor.
    Total height 1.02 m: south props stay at or under 1.1 m (hard rule 4). Was 1.43 m until Revision 4 (2026-11-27)."""
    p = Prop("SM_LanternBollard")
    p.box((0.42, 0.42, 0.18), (0, 0, 0), sw=ST_MID, base=True, bevel=0.05)
    p.box((0.2, 0.2, 0.36), (0, 0, 0.18), sw=W_DARK, base=True, taper=0.85)
    p.box((0.33, 0.33, 0.05), (0, 0, 0.54), sw=W_DARK, base=True)
    p.lathe([(0.10, 0.0), (0.16, 0.064), (0.17, 0.176), (0.13, 0.272), (0.08, 0.304)], loc=(0, 0, 0.59), sw=ORANGE, segs=10, glow=True)
    p.lathe([(0.11, 0), (0.18, 0.032), (0.025, 0.128)], loc=(0, 0, 0.894), sw=W_DARK, segs=8, smooth=False)
    p.socket("Lantern", (0, 0, 0.74))
    return p


def fortune_tent():
    p = Prop("SM_FortuneTent")
    segs = 10
    stripe = lambda i: PURPLE if i % 2 == 0 else GOLD
    p.cyl(1.5, 0.08, sw=W_DARK, segs=segs, smooth=False)
    p.lathe([(1.38, 0.08), (1.4, 1.0), (1.36, 1.7)], sw=PURPLE, segs=segs, sw_fn=stripe, cap_bottom=False, cap_top=False, smooth=False,
            rot=(0, 0, 18))
    p.lathe([(1.62, 1.62), (1.25, 2.1), (0.72, 2.6), (0.28, 3.05), (0.04, 3.25)], sw=PURPLE, segs=segs, sw_fn=stripe,
            cap_bottom=True, cap_top=False, smooth=False, rot=(0, 0, 18))
    for i in range(segs * 2):
        a = 2 * math.pi * (i + 0.5) / (segs * 2) + math.radians(18)
        with p.swaying(1.64, 0.3, 0.7, 1.0):
            p.prism([(-0.2, 0), (0.2, 0), (0, -0.28)], 0.03, loc=(math.cos(a) * 1.6, math.sin(a) * 1.6, 1.64), rot=(0, 0, math.degrees(a) + 90),
                    sw=GOLD if i % 2 else CRIMSON)
    p.cyl(0.04, 0.6, loc=(0, 0, 3.2), sw=W_DARK, segs=6)
    p.prism([(0.0, 0.0), (0.22, 0.05), (0.3, 0.25), (0.2, 0.45), (0.0, 0.5), (0.12, 0.25)], 0.04, loc=(-0.12, 0, 3.72), sw=BRASS)
    # opening with tied-back flaps
    p.box((1.2, 0.1, 1.55), (0, -1.36, 0.08), sw=INDIGO, base=True)
    for sx in (-1, 1):
        p.prism([(0, 0), (0.42 * sx, 0), (0.12 * sx, 0.8), (0.32 * sx, 1.55), (0, 1.55)], 0.06, loc=(sx * 0.62, -1.42, 0.08), sw=PURPLE)
        p.sphere(0.06, loc=(sx * 0.8, -1.47, 0.85), sw=GOLD, segs=6)
    p.cyl(0.32, 0.62, loc=(0, -1.7, 0), sw=W_MID, segs=10, r_top=0.38)
    p.cyl(0.45, 0.04, loc=(0, -1.7, 0.62), sw=PURPLE, segs=12)
    p.sphere(0.2, loc=(0, -1.7, 0.84), sw=LAVENDER, segs=12, glow=True)
    p.socket("Crystal", (0, -1.9, 1.1))
    return p


def game_booth():
    p = Prop("SM_GameBooth")
    p.box((2.8, 1.7, 0.12), (0, 0, 0), sw=W_DARK, base=True)
    p.box((2.7, 0.1, 2.4), (0, 0.78, 0.12), sw=TEAL_DARK, base=True)
    for x in (-1.32, 1.32):
        p.box((0.1, 1.6, 2.3), (x, 0.0, 0.12), sw=W_MID, base=True)
    p.box((2.7, 0.6, 1.0), (0, -0.5, 0.12), sw=W_LIGHT, base=True)
    p.stripes(6, (2.75, 0.05, 0.9), (0, -0.82, 0.6), (0, 0, 0), (TEAL, CREAM))
    p.box((2.85, 0.7, 0.08), (0, -0.5, 1.12), sw=W_DARK, base=True)
    ang = math.degrees(math.atan2(0.5, 2.0))
    p.stripes(6, (3.0, 2.05, 0.05), (0, -0.15, 2.62), (-ang, 0, 0), (TEAL, CREAM))
    p.scallops(-1.5, 1.5, 6, -1.17, 2.37, 0.2, (CREAM, TEAL))
    for k, z in enumerate((1.35, 1.75, 2.15)):
        p.box((2.5, 0.32, 0.05), (0, 0.6, z), sw=W_LIGHT, base=True, bevel=0.01)
        for i in range(6):
            x = -1.05 + i * 0.42
            kind = (i + k) % 3
            c = (PINK, GOLD, MINT, LAVENDER, CRIMSON, ORANGE)[(i + k * 2) % 6]
            if kind == 0:
                p.blob(0.13, loc=(x, 0.6, z + 0.15), sw=c, scale=(1, 1, 1.05), sub=1, jitter=0.05)
                p.sphere(0.05, loc=(x - 0.09, 0.6, z + 0.28), sw=c, segs=6)
                p.sphere(0.05, loc=(x + 0.09, 0.6, z + 0.28), sw=c, segs=6)
            elif kind == 1:
                pts = [(math.cos(math.pi / 2 + a * math.pi / 5) * (0.16 if a % 2 == 0 else 0.07),
                        math.sin(math.pi / 2 + a * math.pi / 5) * (0.16 if a % 2 == 0 else 0.07)) for a in range(10)]
                p.prism(pts, 0.06, loc=(x, 0.6, z + 0.2), sw=GOLD)
            else:
                p.sphere(0.12, loc=(x, 0.6, z + 0.14), sw=c, segs=10)
    for i in range(5):  # ring-toss bottles
        x = -1.0 + i * 0.5
        p.lathe([(0.07, 0), (0.08, 0.16), (0.03, 0.26), (0.025, 0.34)], loc=(x, -0.55, 1.2), sw=(TEAL, MINT)[i % 2], segs=8)
    for i in range(3):
        a = 2 * math.pi
        pts = [(1.08 + 0.12 * math.cos(2 * math.pi * k / 10), -0.76, 0.6 + i * 0.28 + 0.12 * math.sin(2 * math.pi * k / 10)) for k in range(11)]
        p.tube(pts, 0.018, sw=(CRIMSON, GOLD, VIOLET)[i], sides=5)
    p.lantern((0, -1.0, 2.3), r=0.16, h=0.32, sw=GOLD, cap=W_DARK, string=0.06, light="Lantern")
    return p


def fruit_cart():
    p = Prop("SM_FruitCart")
    p.box((1.9, 1.05, 0.12), (0, 0, 0.62), sw=W_MID, base=True)
    for sy in (-1, 1):
        p.box((1.95, 0.08, 0.32), (0, sy * 0.52, 0.74), sw=W_LIGHT, base=True)
    for sx in (-1, 1):
        p.box((0.08, 1.05, 0.32), (sx * 0.95, 0, 0.74), sw=W_LIGHT, base=True)
    for sy in (-1, 1):
        y = sy * 0.62
        p.lathe([(0.42, -0.05), (0.47, -0.05), (0.47, 0.05), (0.42, 0.05)], loc=(-0.3, y, 0.47), rot=(90, 0, 0), sw=W_DARK, segs=14,
                cap_bottom=False, cap_top=False, smooth=False)
        for k in range(6):
            p.box((0.05, 0.05, 0.84), (-0.3, y, 0.47), rot=(0, k * 30, 0), sw=W_DARK, bevel=0)
        p.cyl(0.09, 0.14, loc=(-0.3, y - 0.07, 0.47), rot=(-90, 0, 0), sw=IRON, segs=8)
    for sy in (-1, 1):
        p.box((1.3, 0.07, 0.07), (1.45, sy * 0.4, 0.72), rot=(0, -8, 0), sw=W_DARK, bevel=0.01)
    p.box((0.08, 0.08, 0.62), (0.85, 0, 0.0), sw=W_DARK, base=True)
    for i in range(34):
        r = math.sqrt(p.rng.random())
        a = p.rng.uniform(0, 2 * math.pi)
        x, y = math.cos(a) * r * 0.75, math.sin(a) * r * 0.36
        z = 0.88 + 0.32 * (1 - r * r) + p.rng.uniform(0, 0.05)
        p.sphere(0.12, loc=(x, y, z), sw=(FRUIT_RED, FRUIT_ORANGE, LIME, FRUIT_RED, GOLD)[i % 5], segs=8)
    p.cyl(0.03, 1.9, loc=(-0.75, 0.42, 0.74), sw=W_DARK, segs=6)
    p.lathe([(1.15, 0), (0.85, 0.22), (0.4, 0.42), (0.03, 0.52)], loc=(-0.75, 0.42, 2.25), sw=CRIMSON, segs=12,
            sw_fn=lambda i: CRIMSON if i % 2 == 0 else CREAM, cap_top=False, smooth=False)
    return p


def low_fence(L=2.0):
    p = Prop("SM_LowFence")
    for x in (-L / 2 + 0.07, L / 2 - 0.07):
        p.box((0.14, 0.14, 0.72), (x, 0, 0), sw=W_DARK, base=True, wonk=1.5)
        p.lathe([(0.1, 0), (0.1, 0.04), (0.01, 0.16)], loc=(x, 0, 0.72), sw=W_DARK, segs=4, rot=(0, 0, 45), smooth=False)
    for z in (0.28, 0.58):
        p.box((L - 0.1, 0.06, 0.1), (0, 0, z), sw=W_LIGHT, wonk=0.8)
    for i in range(5):
        x = -L / 2 + 0.3 + i * (L - 0.6) / 4
        p.box((0.07, 0.04, 0.55), (x, 0.03, 0.06), sw=W_LIGHT, base=True, wonk=2.0)
    return p


def planter(L=1.6):
    p = Prop("SM_Planter")
    p.box((L, 0.55, 0.42), (0, 0, 0), sw=W_MID, base=True)
    p.box((L + 0.08, 0.63, 0.07), (0, 0, 0.42), sw=W_DARK, base=True)
    p.box((L - 0.1, 0.45, 0.03), (0, 0, 0.44), sw=W_DARK, base=True)
    for i in range(3):
        x = -L / 2 + L * (i + 0.5) / 3
        p.flower_bush((x, 0, 0.42), r=0.3, flowers=((PINK, GOLD), (CRIMSON, CREAM), (LAVENDER, GOLD))[i], n_flowers=7)
    return p


def bench():
    p = Prop("SM_Bench")
    for x in (-0.75, 0.75):
        p.box((0.1, 0.42, 0.44), (x, 0, 0), sw=W_DARK, base=True)
        p.box((0.08, 0.08, 0.5), (x, 0.2, 0.44), rot=(-12, 0, 0), sw=W_DARK, base=True)
    for i, y in enumerate((-0.14, 0.0, 0.14)):
        p.box((1.85, 0.12, 0.06), (0, y, 0.44), sw=W_LIGHT, base=True, wonk=0.6)
    for z in (0.66, 0.84):
        p.box((1.85, 0.05, 0.12), (0, 0.24 + (z - 0.6) * 0.2, z), rot=(-12, 0, 0), sw=W_LIGHT, wonk=0.5)
    return p


def lantern_string(L=10.0, sag=0.7, v="A"):
    p = Prop(f"SM_LanternString_{v}")
    pts = catenary(-L / 2, L / 2, sag, n=int(L * 1.5))
    p.tube(pts, 0.014, sw=IRON, sides=3)
    n = int(L / 0.85)
    cols = (ORANGE, CRIMSON, GOLD) if v == "A" else (PINK, ORANGE, CREAM)
    for i in range(1, n):
        t = i / n
        x = -L / 2 + L * t
        z = -sag * 4 * t * (1 - t)
        light = "String" if i in (n // 3, 2 * n // 3) else None
        p.lantern((x, 0, z - 0.05), r=0.13, h=0.28, sw=cols[i % 3], cap=W_DARK, string=0.05, light=light)
    return p


def bunting_string(L=10.0, sag=0.55, v="A"):
    p = Prop(f"SM_BuntingString_{v}")
    pts = catenary(-L / 2, L / 2, sag, n=int(L * 1.5))
    p.tube(pts, 0.012, sw=CREAM, sides=3)
    n = int(L / 0.42)
    cols = (CRIMSON, GOLD, TEAL, CREAM, VIOLET, PINK) if v == "A" else (ORANGE, MINT, PINK, GOLD)
    for i in range(1, n):
        t = i / n
        x = -L / 2 + L * t
        z = -sag * 4 * t * (1 - t)
        with p.swaying(z, 0.42, 1.0, 1.0):
            p.prism([(-0.17, 0), (0.17, 0), (0, -0.42)], 0.015, loc=(x, 0, z), rot=(p.rng.uniform(-6, 6), 0, p.rng.uniform(-8, 8)),
                    sw=cols[i % len(cols)])
    return p


def food_table():
    p = Prop("SM_FoodTable")
    p.cyl(0.08, 0.72, sw=W_DARK, segs=8)
    p.cyl(0.35, 0.05, sw=W_DARK, segs=10)
    p.lathe([(0.74, 0.4), (0.7, 0.6), (0.66, 0.77), (0.0, 0.77)], sw=CLOTH, segs=14, cap_bottom=False, cap_top=False,
            sw_fn=lambda i: CLOTH if i >= 0 else CLOTH)
    p.lathe([(0.75, 0.38), (0.75, 0.46)], sw=CRIMSON, segs=14, cap_bottom=False, cap_top=False)
    for i, (x, y) in enumerate(((-0.25, -0.15), (0.25, 0.1), (0.0, 0.32))):
        p.cyl(0.16, 0.025, loc=(x, y, 0.77), sw=CREAM, segs=10)
        p.blob(0.1, loc=(x, y, 0.84), sw=(FRUIT_ORANGE, GOLD, FRUIT_RED)[i], scale=(1, 1, 0.6), sub=1)
    p.lathe([(0.07, 0), (0.1, 0.1), (0.06, 0.22), (0.07, 0.28)], loc=(0.3, -0.3, 0.77), sw=COPPER, segs=8)
    for k in range(3):
        a = math.radians(-90 + k * 120 + 25)
        x, y = math.cos(a) * 1.05, math.sin(a) * 1.05
        p.cyl(0.22, 0.05, loc=(x, y, 0.42), sw=W_LIGHT, segs=10, smooth=False)
        for j in range(3):
            b = j * 2 * math.pi / 3
            p.box((0.05, 0.05, 0.42), (x + math.cos(b) * 0.13, y + math.sin(b) * 0.13, 0), sw=W_DARK, base=True, bevel=0)
    return p


def lantern_cluster():
    p = Prop("SM_LanternCluster")
    for x in (-0.95, 0.95):
        p.box((0.14, 0.14, 2.5), (x, 0, 0), sw=W_DARK, base=True, wonk=1.0)
        p.box((0.4, 0.4, 0.12), (x, 0, 0), sw=ST_MID, base=True)
    p.box((2.2, 0.14, 0.14), (0, 0, 2.45), sw=W_DARK, bevel=0.02)
    for x, c, r in ((-0.55, CRIMSON, 0.3), (0.0, ORANGE, 0.36), (0.55, GOLD, 0.28)):
        p.lantern((x, 0, 2.38), r=r, h=r * 1.9, sw=c, cap=W_DARK, string=0.04, light="Big" if x == 0 else None)
    for x, y, c in ((-0.6, -0.5, ORANGE), (0.45, -0.6, CRIMSON)):
        p.lathe([(0.12, 0), (0.24, 0.1), (0.26, 0.28), (0.2, 0.44), (0.12, 0.5)], loc=(x, y, 0), sw=c, segs=10, glow=True)
        p.cyl(0.13, 0.05, loc=(x, y, 0.5), sw=W_DARK, segs=10)
    return p


def tree_planter():
    p = Prop("SM_TreePlanter")
    p.box((1.3, 1.3, 0.5), (0, 0, 0), sw=ST_LIGHT, base=True, bevel=0.06)
    p.box((1.15, 1.15, 0.04), (0, 0, 0.5), sw=W_DARK, base=True)
    p.lathe([(0.2, 0.5), (0.16, 1.2), (0.17, 1.8), (0.1, 2.4)], sw=W_DARK, segs=8, rot=(0, 4, 0))
    p.box((0.08, 0.08, 0.8), (0.25, 0, 1.75), rot=(0, 40, 0), sw=W_DARK)
    with p.swaying(2.0, 1.8, 0.45, 0.0, up=True):
        for k in range(8):
            a = k * 2.4
            r = 0.55 + 0.25 * p.rng.random()
            rad = 0.55 if k else 0.0
            p.blob(r, loc=(math.cos(a) * rad, math.sin(a) * rad * 0.8, 2.6 + p.rng.uniform(-0.25, 0.5)), sw=(LEAF, LEAF_DARK, LEAF, LIME)[k % 4],
                   scale=(1.1, 1.0, 0.9), sub=2, jitter=0.08)
        for k in range(14):
            a = p.rng.uniform(0, 2 * math.pi)
            p.sphere(0.08, loc=(math.cos(a) * 1.0, math.sin(a) * 0.85, 2.4 + p.rng.uniform(0, 0.9)), sw=PINK if k % 3 else CREAM, segs=6)
    p.box((0.05, 0.05, 0.5), (0.6, -0.45, 2.05), sw=IRON, bevel=0)
    p.lantern((0.6, -0.45, 1.8), r=0.14, h=0.3, sw=ORANGE, cap=W_DARK, light="Lantern")
    return p


def confetti_patch(radius=1.8):
    p = Prop("SM_ConfettiPatch")
    for i in range(70):
        r = radius * math.sqrt(p.rng.random())
        a = p.rng.uniform(0, 2 * math.pi)
        p.card((0.09, 0.045), (math.cos(a) * r, math.sin(a) * r, 0.006), rot=(0, 0, p.rng.uniform(0, 180)),
               sw=(CRIMSON, GOLD, TEAL, PINK, CREAM, LAVENDER, ORANGE)[i % 7])
    for i in range(5):  # a few dropped paper streamers
        a = p.rng.uniform(0, 2 * math.pi); r = p.rng.uniform(0.2, radius)
        x, y = math.cos(a) * r, math.sin(a) * r
        pts = [(x + 0.12 * k, y + 0.08 * math.sin(k * 1.3), 0.012) for k in range(8)]
        p.ribbon(pts, 0.03, sw=(CRIMSON, GOLD, TEAL, PINK, VIOLET)[i])
    return p


def sign_post():
    p = Prop("SM_SignPost")
    p.box((0.12, 0.12, 2.2), (0, 0, 0), sw=W_DARK, base=True, wonk=1.5)
    for z, a, c in ((1.8, 8, CRIMSON), (1.45, -12, TEAL), (1.1, 5, GOLD)):
        p.prism([(-0.1, -0.12), (0.62, -0.12), (0.78, 0), (0.62, 0.12), (-0.1, 0.12)], 0.05, loc=(0, -0.08, z), rot=(0, 0, a), sw=c)
    return p


def arena_floor():
    """The 29 x 12 battle floor: top face uses FestivalPlaza (0..1), curb blocks use the palette."""
    p = Prop("SM_ArenaFloor")
    import bmesh
    bm = p.bm
    W, D, T = 29.0, 12.0, 0.22
    m = p._mark()
    v = [bm.verts.new(c) for c in ((-W / 2, -D / 2, 0), (W / 2, -D / 2, 0), (W / 2, D / 2, 0), (-W / 2, D / 2, 0))]
    f = bm.faces.new(v)
    p.mats.append("FestivalPlaza")
    f.material_index = 2
    for l in f.loops:
        l[p.uv].uv = ((l.vert.co.x + W / 2) / W, (l.vert.co.y + D / 2) / D)
    # curb blocks around the edge, flush with the floor, stepping down to the street
    rng = p.rng
    def course(x0, x1, y, horizontal):
        n = max(1, round(abs(x1 - x0) / 1.2))
        for i in range(n):
            a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + 1) / n
            c = (a + b) / 2; L = abs(b - a) - 0.03
            sw = ST_LIGHT if i % 3 else ST_MID
            if horizontal:
                p.box((L, 0.38, T + 0.005), (c, y, -T), sw=sw, base=True, bevel=0.035, wonk=0.4)
            else:
                p.box((0.38, L, T + 0.005), (y, c, -T), sw=sw, base=True, bevel=0.035, wonk=0.4)
    course(-W / 2 - 0.38, W / 2 + 0.38, -D / 2 - 0.19, True)
    course(-W / 2 - 0.38, W / 2 + 0.38, D / 2 + 0.19, True)
    course(-D / 2, D / 2, -W / 2 - 0.19, False)
    course(-D / 2, D / 2, W / 2 + 0.19, False)
    return p


def street_ground():
    p = Prop("SM_StreetGround")
    bm = p.bm
    x0, x1, y0, y1, z = -34.0, 34.0, -22.0, 26.0, -0.22
    v = [bm.verts.new(c) for c in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]
    f = bm.faces.new(v)
    p.mats.append("FestivalStreet")
    f.material_index = 2
    for l in f.loops:
        l[p.uv].uv = (l.vert.co.x / 8.0, l.vert.co.y / 8.0)
    return p


PROPS = {
    "SM_FoodStall_A": lambda: food_stall("A"),
    "SM_FoodStall_B": lambda: food_stall("B"),
    "SM_FoodStall_C": lambda: food_stall("C"),
    "SM_Stage": stage,
    "SM_FestivalDrum": festival_drum,
    "SM_FestivalGate": festival_gate,
    "SM_BannerPole_A": lambda: banner_pole("A"),
    "SM_BannerPole_B": lambda: banner_pole("B"),
    "SM_BannerPole_C": lambda: banner_pole("C"),
    "SM_Facade_A": lambda: facade("A", 6.6),
    "SM_Facade_B": lambda: facade("B", 6.0),
    "SM_Facade_C": lambda: facade("C", 5.4),
    "SM_Facade_D": lambda: facade("D", 6.4),
    "SM_Barrel": lambda: barrel(),
    "SM_BarrelStack": barrel_stack,
    "SM_Crate": lambda: crate(fruit=None),
    "SM_CrateStack": crate_stack,
    "SM_FlowerPot_A": lambda: flower_pot("A"),
    "SM_FlowerPot_B": lambda: flower_pot("B"),
    "SM_FlowerPot_C": lambda: flower_pot("C"),
    "SM_LanternPost": lantern_post,
    "SM_LanternBollard": lantern_bollard,
    "SM_FortuneTent": fortune_tent,
    "SM_GameBooth": game_booth,
    "SM_FruitCart": fruit_cart,
    "SM_LowFence": low_fence,
    "SM_Planter": planter,
    "SM_Bench": bench,
    "SM_LanternString_A": lambda: lantern_string(10.8, 0.75, "A"),
    "SM_LanternString_B": lambda: lantern_string(19.6, 1.1, "B"),
    "SM_BuntingString_A": lambda: bunting_string(13.0, 0.7, "A"),
    "SM_BuntingString_B": lambda: bunting_string(6.6, 0.45, "B"),
    "SM_FoodTable": food_table,
    "SM_LanternCluster": lantern_cluster,
    "SM_TreePlanter": tree_planter,
    "SM_ConfettiPatch": confetti_patch,
    "SM_SignPost": sign_post,
    "SM_ArenaFloor": arena_floor,
    "SM_StreetGround": street_ground,
}
