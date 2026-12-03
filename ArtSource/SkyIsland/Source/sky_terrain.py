"""SkyIsland terrain, docx step 02: outline polygon -> fill -> floor mesh -> inset/bevel lip -> lower ring + cliff.

Pure geometry (bmesh). The blockout uses it in grey; step 02 refines the same outlines (floor grid, UV, masks).
Coordinates: Blender metres, origin = battle-area centre, +Y = screen top, +Z = up.
"""
import math
import random

import bmesh
from mathutils import Vector


def signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def ccw(pts):
    pts = [tuple(p) for p in pts]
    return pts if signed_area(pts) > 0 else pts[::-1]


def resample(pts, step):
    """Insert points so no outline edge is longer than step (more facets for the cliff)."""
    out = []
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        n = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


def chaikin(pts, n):
    """Corner-cutting (closed polygon), n rounds: the straight outline segments become a smooth organic rim."""
    for _ in range(n):
        out = []
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts


def wobble(pts, amp, seed):
    """Small outward/inward ripple along the rim (two sine octaves of the arc length)."""
    rnd = random.Random(seed)
    p1, p2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    out, s = [], 0.0
    n = len(pts)
    for i in range(n):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        s += (b - a).length
        t = (c - a).normalized()
        nrm = Vector((t.y, -t.x))                      # outward for a CCW polygon
        k = amp * (0.65 * math.sin(s * 0.9 + p1) + 0.35 * math.sin(s * 2.3 + p2))
        out.append((b.x + nrm.x * k, b.y + nrm.y * k))
    return out


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def inset_poly(pts, d):
    """Offset a CCW polygon inward by d along each corner's bisector."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))      # inward normals of a CCW polygon
        bis = (n1 + n2)
        bis = n1 if bis.length < 1e-6 else bis.normalized()
        k = d / max(0.35, bis.dot(n1))
        q = p1 + bis * k
        out.append((q.x, q.y))
    return out


def pull(pts, c, k):
    return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in pts]


def _ring(bm, pts, z):
    return [bm.verts.new((x, y, z)) for x, y in pts]


def _band(bm, upper, lower, mat):
    """Quads between two rings of equal count, facing outward for CCW rings (upper above lower)."""
    faces = []
    n = len(upper)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((lower[i], lower[j], upper[j], upper[i]))
        f.material_index = mat
        faces.append(f)
    return faces


def island(bm, outline, z_top=0.0, lip=(0.4, 0.35), cliff=7.0, depth=20.0, step=2.5, seed=1,
           top_mat=0, cliff_mat=1):
    """Floating island: flat top, rounded lip, angular cliff ring, underside tapering to a rock tip at z_top-depth."""
    rnd = random.Random(seed)
    base = ccw(outline)
    if smooth:
        base = chaikin(base, smooth)
    outer = resample(base, step)
    if ripple:
        outer = wobble(outer, ripple, seed)
    c = centroid(outer)
    top = inset_poly(outer, lip[0])

    r_top = _ring(bm, top, z_top)
    r_lip = _ring(bm, outer, z_top - lip[1])
    # cliff: a slightly overhanging middle ring and a pulled-in foot, each point jittered for angular facets
    mid, foot = [], []
    for x, y in outer:
        k = 1.0 + rnd.uniform(0.0, 0.035)
        mid.append((c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k))
        k = rnd.uniform(0.88, 0.95)
        foot.append((c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k))
    r_mid = [bm.verts.new((x, y, z_top - cliff * 0.45 + rnd.uniform(-0.6, 0.6))) for x, y in mid]
    r_foot = [bm.verts.new((x, y, z_top - cliff + rnd.uniform(-0.9, 0.9))) for x, y in foot]
    under1 = [bm.verts.new((x, y, z_top - cliff - (depth - cliff) * 0.35 + rnd.uniform(-1, 1)))
              for x, y in pull(outer, c, rnd.uniform(0.6, 0.66))]
    under2 = [bm.verts.new((x, y, z_top - cliff - (depth - cliff) * 0.7 + rnd.uniform(-1, 1)))
              for x, y in pull(outer, c, 0.28)]
    tip = bm.verts.new((c[0] + rnd.uniform(-1, 1), c[1] + rnd.uniform(-1, 1), z_top - depth))

    f_top = bm.faces.new(r_top)
    f_top.material_index = top_mat
    _band(bm, r_top, r_lip, top_mat)
    _band(bm, r_lip, r_mid, cliff_mat)
    _band(bm, r_mid, r_foot, cliff_mat)
    _band(bm, r_foot, under1, cliff_mat)
    _band(bm, under1, under2, cliff_mat)
    n = len(under2)
    for i in range(n):
        bm.faces.new((tip, under2[(i + 1) % n], under2[i])).material_index = cliff_mat
    bmesh.ops.triangulate(bm, faces=[f_top], quad_method="BEAUTY", ngon_method="BEAUTY")
    return outer


def plateau(bm, outline, z_top, z_bottom, lip=(0.3, 0.25), step=2.0, seed=2, top_mat=0, wall_mat=1):
    """A raised ledge standing on other ground: flat top, lip, near-vertical rock wall down to z_bottom."""
    rnd = random.Random(seed)
    outer = resample(ccw(outline), step)
    top = inset_poly(outer, lip[0])
    r_top = _ring(bm, top, z_top)
    r_lip = _ring(bm, outer, z_top - lip[1])
    r_bot = [bm.verts.new((x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.15, 0.15), z_bottom)) for x, y in outer]
    f_top = bm.faces.new(r_top)
    f_top.material_index = top_mat
    _band(bm, r_top, r_lip, top_mat)
    _band(bm, r_lip, r_bot, wall_mat)
    bmesh.ops.triangulate(bm, faces=[f_top], quad_method="BEAUTY", ngon_method="BEAUTY")
    return outer


# --- docx 02 production terrain -------------------------------------------------------------------------------
from mathutils.geometry import delaunay_2d_cdt


def dist_to_poly(p, poly):
    """Distance from 2D point p to the closed polyline poly."""
    best = 1e9
    px, py = p
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % len(poly)]
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1e-9)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return best


def point_in_poly(p, poly):
    x, y = p
    hit = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def floor_cdt(bm, boundary, z, grid=0.8, margin=0.35, seed=7):
    """Constrained Delaunay floor: the boundary polygon (CCW) as the constraint, plus jittered interior grid points.
    Returns the boundary verts in order (for the lip band) and the new faces."""
    rnd = random.Random(seed)
    xs, ys = [p[0] for p in boundary], [p[1] for p in boundary]
    pts = [tuple(p) for p in boundary]
    n = len(pts)
    y = min(ys) + grid * 0.5
    row = 0
    while y < max(ys):
        x = min(xs) + grid * (0.5 + 0.5 * (row % 2))
        while x < max(xs):
            q = (x + rnd.uniform(-0.18, 0.18) * grid, y + rnd.uniform(-0.18, 0.18) * grid)
            if point_in_poly(q, boundary) and dist_to_poly(q, boundary) > margin:
                pts.append(q)
            x += grid
        y += grid * 0.866
        row += 1
    out = delaunay_2d_cdt([Vector(p) for p in pts], [], [list(range(n))], 1, 1e-5, True)
    coords, _edges, faces, orig_verts = out[0], out[1], out[2], out[3]
    verts = [bm.verts.new((c.x, c.y, z)) for c in coords]
    ring = [None] * n
    for out_i, origs in enumerate(orig_verts):
        for o in origs:
            if o < n:
                ring[o] = verts[out_i]
    new_faces = []
    for f in faces:
        try:
            new_faces.append(bm.faces.new([verts[i] for i in f]))
        except ValueError:
            pass
    return ring, new_faces


def island_terrain(bm, outline, z_top=0.0, lip=(0.45, 0.4), cliff=7.0, depth=22.0, step=1.6, seed=1, grid=0.8,
                   top_mat=0, cliff_mat=1, smooth=0, ripple=0.0):
    """docx 02: outline -> constrained triangulation (floor) -> inset/bevel lip -> cliff rings -> rock root.
    Cliff rings alternate in and out a little (rock strata) for angular facets."""
    rnd = random.Random(seed)
    base = ccw(outline)
    if smooth:
        base = chaikin(base, smooth)
    outer = resample(base, step)
    if ripple:
        outer = wobble(outer, ripple, seed)
    c = centroid(outer)
    top = inset_poly(outer, lip[0])
    ring_top, floor_faces = floor_cdt(bm, top, z_top, grid=grid, seed=seed + 100)
    for f in floor_faces:
        f.material_index = top_mat
    r_lip = _ring(bm, outer, z_top - lip[1])
    lip_faces = _band(bm, ring_top, r_lip, top_mat)

    def ring_at(k_lo, k_hi, z, dz):
        pts = []
        for x, y in outer:
            k = rnd.uniform(k_lo, k_hi)
            pts.append(bm.verts.new((c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k, z + rnd.uniform(-dz, dz))))
        return pts

    rings = [r_lip,
             ring_at(1.0, 1.03, z_top - cliff * 0.28, 0.35),     # ledge pushes out
             ring_at(0.975, 1.0, z_top - cliff * 0.52, 0.5),     # strata step back
             ring_at(0.99, 1.025, z_top - cliff * 0.74, 0.5),
             ring_at(0.88, 0.94, z_top - cliff, 0.8),            # foot pulled in
             ring_at(0.6, 0.66, z_top - cliff - (depth - cliff) * 0.35, 1.0),
             ring_at(0.27, 0.31, z_top - cliff - (depth - cliff) * 0.7, 1.0)]
    cliff_faces = []
    for a, b in zip(rings, rings[1:]):
        cliff_faces += _band(bm, a, b, cliff_mat)
    tip = bm.verts.new((c[0] + rnd.uniform(-1, 1), c[1] + rnd.uniform(-1, 1), z_top - depth))
    last = rings[-1]
    for i in range(len(last)):
        f = bm.faces.new((tip, last[(i + 1) % len(last)], last[i]))
        f.material_index = cliff_mat
        cliff_faces.append(f)
    return outer, c


def plateau_terrain(bm, outline, z_top, z_bottom, lip=(0.3, 0.25), step=1.6, seed=2, grid=0.8, top_mat=0, wall_mat=1):
    """Raised ledge: CDT top, lip, near-vertical wall down to z_bottom (buried in the ground below)."""
    rnd = random.Random(seed)
    outer = resample(ccw(outline), step)
    top = inset_poly(outer, lip[0])
    ring_top, faces = floor_cdt(bm, top, z_top, grid=grid, seed=seed + 100)
    for f in faces:
        f.material_index = top_mat
    r_lip = _ring(bm, outer, z_top - lip[1])
    _band(bm, ring_top, r_lip, top_mat)
    r_bot = [bm.verts.new((x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.12, 0.12), z_bottom)) for x, y in outer]
    _band(bm, r_lip, r_bot, wall_mat)
    return outer


def write_uv_and_mask(me, outline, uv_rect, mask_fn, top_mat=0, cliff_tile=4.0, centre=(0.0, 0.0)):
    """Planar UV for floor faces inside uv_rect (x0, y0, size) -> 0..1 for baking; cylindrical tiling UV for the cliff.
    Colour attribute 'Mask' on points: R = rim (1 at the edge, 0 from 2.5 m in), G, B from mask_fn(x, y, z) -> (g, b)."""
    x0, y0, size = uv_rect
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        loops = list(poly.loop_indices)
        if poly.material_index == top_mat:
            for li in loops:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = ((co.x - x0) / size, (co.y - y0) / size)
        else:
            us = []
            for li in loops:
                co = me.vertices[me.loops[li].vertex_index].co
                ang = math.atan2(co.y - centre[1], co.x - centre[0])
                us.append(ang)
            ref = us[0]
            for li, ang in zip(loops, us):
                while ang - ref > math.pi:
                    ang -= 2 * math.pi
                while ang - ref < -math.pi:
                    ang += 2 * math.pi
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (ang * 16.0 / cliff_tile, co.z / cliff_tile)
    attr = me.color_attributes.get("Mask") or me.color_attributes.new("Mask", "FLOAT_COLOR", "POINT")
    for v in me.vertices:
        d = dist_to_poly((v.co.x, v.co.y), outline)
        r = 1.0 - max(0.0, min(1.0, d / 2.5))
        g, b = mask_fn(v.co.x, v.co.y, v.co.z)
        attr.data[v.index].color = (r, g, b, 1.0)
