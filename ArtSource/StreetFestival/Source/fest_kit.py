"""Modelling kit for the Street Festival props (runs inside Blender).

Every prop is one mesh object whose origin sits at its base centre and whose front faces -Y
(Blender front view). Parts are built straight into one bmesh; each part is UV-placed inside a
single FestivalColors swatch with a 14 px safety margin (see fest_palette.PALETTE).
Material slots: 0 FestivalColors (cel), 1 FestivalGlow (lantern paper / lit windows).
Light sockets are child empties named LGT_<Kind>; Unity turns them into point lights.
Sway: parts built inside `with prop.swaying(...)` get a vertex colour "Sway"
(r = weight, 0 at the hang point; g = phase; b = 0 pendulum .. 1 flutter) that the Festival shaders animate.

Geometry budget: the props are only ever seen through the fixed 2.5D battle camera (ortho half-height 10.6,
pitch ~44 deg), about 50 px per metre at 1080p. Detail below ~2 px is not modelled:
  * bevels thinner than MIN_BEVEL are skipped (a 2.5 cm chamfer is one pixel, but quadruples a box's vertices);
  * round parts get their segment count from their radius (see segs_for);
  * tiny spheres become an octahedron / icosahedron;
  * build() deletes faces that no battle camera in the whole allowed range (CAM_PITCH, perspective, any point
    on screen) and not the dusk sun (TO_SUN) can face, at any of the yaws the layout places the prop at
    (+-YAW_SLACK). So the cull does not change when the camera angle is tuned inside that range: what goes is
    the back (north-facing sides) and the undersides. keep_back=True (props in the south strip, which a steep
    camera sees from the north) keeps the back too. With no yaws given, every yaw counts.

Vertex sharing (Unity duplicates a vertex wherever its normal or UV differs):
  * every part gets ONE uv per swatch: a point inside its palette cell whose position inside the cell is the
    texture phase. The Festival shaders paint the cell themselves by projecting object-space position on the
    face's dominant axis (FestivalSurface.hlsl), so faces no longer need their own UVs;
  * flat parts are exported smooth (shared normals) and flagged with Sway alpha = 0; the shaders rebuild their
    face normal from screen-space derivatives. Smooth parts keep alpha = 1 and real hard edges above SMOOTH_ANGLE.
"""
import bpy, bmesh, math, os, random
import numpy as np
from contextlib import contextmanager
from mathutils import Vector, Matrix, Euler

COLS, ROWS, CELL_PX = 8, 4, 256
MARGIN = 14.0 / CELL_PX          # in cell units
INNER = 1.0 - 2.0 * MARGIN
METERS_PER_CELL = 2.2            # texel scale: one swatch spans 2.2 m before shrinking to fit
MIN_BEVEL = 0.04                 # metres; thinner chamfers are under 2 px from the battle camera
# Battle camera range the cull must hold for (user, 2026-11-25): 2.5D top-down from the south (-Y), pitch
# 30-90 deg, perspective. Half view angles: FOV 27 at 16:9 is 23 x 13.5 deg; a little margin on top.
CAM_PITCH = (30.0, 90.0)
CAM_HALF_FOV = (25.0, 15.0)      # horizontal, vertical, degrees
BACK_RAY = 0.15                  # see Prop._view_dirs
# Battle area, metres, centred on the origin: width along X, depth along Y. Set per theme with set_arena() before
# building (user, 2026-11-27: the size is not fixed). 29 x 12 is what the first themes use.
ARENA_W, ARENA_D = 29.0, 12.0
ARENA_SOUTH_Y = -6.0            # south edge of the battle area; a prop placed south of it keeps its back (keep_back)
REF_ARENA = (29.0, 12.0)        # the area the reference battle camera frames
REF_CAM = (0.0, -23.2, 26.0)    # Blender location of CAM_Battle for REF_ARENA; rot X 42 deg, vertical FOV 27 deg


def set_arena(width, depth):
    """Set the theme's battle-area size. Call it once at the top of the scene script."""
    global ARENA_W, ARENA_D, ARENA_SOUTH_Y
    ARENA_W, ARENA_D, ARENA_SOUTH_Y = float(width), float(depth), -float(depth) / 2.0


def battle_camera_location():
    """Blender location of CAM_Battle for the current battle area: the reference camera moved along its view line
    by the larger of the width and depth ratios (same rule as Unity BattleCameraDefaults.PositionFor)."""
    k = max(ARENA_W / REF_ARENA[0], ARENA_D / REF_ARENA[1])
    return tuple(c * k for c in REF_CAM)
TO_SUN = Vector((-0.42, -0.62, 0.66)).normalized()         # StreetFestivalBuilder "Dusk Light", Blender axes
YAW_SLACK = 15.0                 # degrees a placed prop may still be turned without showing a hole
KEEP_HIDDEN = os.environ.get("FEST_KEEP_HIDDEN") == "1"  # measurement switch: export without the hidden-face cull
SMOOTH_ANGLE = 50                # degrees; an 8-sided cylinder (45 deg) still shades round

MAT_COLORS, MAT_GLOW = "FestivalColors", "FestivalGlow"


def segs_for(r, segs):
    """Segment count for a round part of radius r (m), never more than the caller asked for."""
    want = 6 if r < 0.12 else 8 if r < 0.45 else 10 if r < 1.0 else 12
    return max(3, min(segs, want))


def xform(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot], "XYZ").to_matrix().to_4x4()
            @ Matrix.Diagonal((*scale, 1.0)))


class Prop:
    def __init__(self, name, seed=None):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("FestivalUV")
        self.flat = self.bm.faces.layers.int.new("flat")
        self.rng = random.Random(seed if seed is not None else sum(map(ord, name)) * 7919)
        self.sockets = []
        self.mats = [MAT_COLORS, MAT_GLOW]
        self._sway_stack = []
        self.sway_data = {}

    @contextmanager
    def swaying(self, pivot_z, span, strength=1.0, kind=0.0, up=False):
        """Parts made inside sway around pivot_z: weight grows over `span` metres below it (above it when up)."""
        self._sway_stack.append(dict(pivot=pivot_z, span=max(span, 1e-3), strength=strength, kind=kind, up=up,
                                     phase=self.rng.random()))
        try:
            yield
        finally:
            self._sway_stack.pop()

    # ------------------------------------------------------------------ internals
    # BMesh reuses freed mempool slots, so new faces are not guaranteed to come last:
    # track parts by set difference instead of index ranges.
    def _mark(self):
        return set(self.bm.faces)

    def _since(self, mark):
        return [f for f in self.bm.faces if f not in mark]

    def _wonk(self, rot, wonk):
        if not wonk:
            return rot
        return tuple(r + self.rng.uniform(-wonk, wonk) for r in rot)

    def _finish_part(self, faces, sw, glow, smooth, sw_fn=None):
        faces = [f for f in faces if f.is_valid]
        for f in faces:
            f.normal_update()
            f.material_index = 1 if glow else 0
            f.smooth = smooth
            f[self.flat] = 0 if smooth else 1
        if self._sway_stack:
            c = self._sway_stack[-1]
            for v in {v for f in faces for v in f.verts}:
                d = (v.co.z - c["pivot"]) if c["up"] else (c["pivot"] - v.co.z)
                w = min(1.0, max(0.0, d / c["span"])) * c["strength"]
                self.sway_data[v] = (min(1.0, w), c["phase"], c["kind"])
        groups = {}
        for i, f in enumerate(faces):
            s = sw_fn(f, i) if sw_fn else sw
            groups.setdefault(s, []).append(f)
        for s, fs in groups.items():
            self._uv(fs, s)
        return faces

    def _uv(self, faces, sw):
        """One uv for the whole group: swatch cell + random texture phase (see module doc)."""
        col, row = sw % COLS, sw // COLS
        pu, pv = self.rng.random(), self.rng.random()
        uv = ((col + MARGIN + pu * INNER) / COLS, ((ROWS - 1 - row) + MARGIN + pv * INNER) / ROWS)
        for f in faces:
            for l in f.loops:
                l[self.uv].uv = uv

    def _transform(self, faces, M):
        verts = list({v for f in faces for v in f.verts})
        bmesh.ops.transform(self.bm, matrix=M, verts=verts)
        return verts

    def _bevel(self, faces, offset, segments=1):
        if offset < MIN_BEVEL:
            return
        edges = list({e for f in faces for e in f.edges})
        bmesh.ops.bevel(self.bm, geom=edges, offset=offset, segments=segments, affect="EDGES",
                        profile=0.5, clamp_overlap=True)

    # ------------------------------------------------------------------ primitives
    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), sw=1, bevel=0.0, glow=False, taper=1.0,
            wonk=0.0, smooth=False, base=False, taper_y=None):
        """Axis box of `size`; `loc` is its centre (or base centre when base=True)."""
        m = self._mark()
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=Matrix.Diagonal((*size, 1.0)))
        if taper != 1.0 or taper_y is not None:
            ty = taper if taper_y is None else taper_y
            for v in res["verts"]:
                if v.co.z > 0:
                    v.co.x *= taper; v.co.y *= ty
        self._bevel(self._since(m), min(bevel, min(size) * 0.45), 1)
        faces = self._since(m)
        loc = Vector(loc) + (Vector((0, 0, size[2] / 2)) if base else Vector())
        self._transform(faces, xform(loc, self._wonk(rot, wonk)))
        return self._finish_part(faces, sw, glow, smooth)

    def cyl(self, r, h, loc=(0, 0, 0), rot=(0, 0, 0), sw=1, segs=10, r_top=None, glow=False,
            smooth=True, bevel=0.0, wonk=0.0, auto_segs=True):
        """Cylinder/cone standing on `loc` along local +Z."""
        m = self._mark()
        if auto_segs:  # False when the part must line up with a neighbour's facets
            segs = segs_for(max(r, r_top or 0.0), segs)
        bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r,
                              radius2=r if r_top is None else r_top, depth=h,
                              matrix=Matrix.Translation((0, 0, h / 2)))
        self._bevel(self._since(m), bevel, 1)
        faces = self._since(m)
        self._transform(faces, xform(loc, self._wonk(rot, wonk)))
        return self._finish_part(faces, sw, glow, smooth)

    def sphere(self, r, loc=(0, 0, 0), sw=22, scale=(1, 1, 1), segs=10, glow=False, rot=(0, 0, 0), smooth=True):
        m = self._mark()
        size = r * max(scale)
        if size < 0.05:      # flower heads, studs: 2-5 px dots
            v = [self.bm.verts.new(c) for c in ((r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r))]
            for a, b in ((0, 2), (2, 1), (1, 3), (3, 0)):
                self.bm.faces.new((v[a], v[b], v[4])); self.bm.faces.new((v[b], v[a], v[5]))
        elif size < 0.15:    # fruit, small knobs
            bmesh.ops.create_icosphere(self.bm, subdivisions=1, radius=r)
        else:
            segs = segs_for(size, segs)
            bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=max(4, segs // 2 + 1), radius=r)
        faces = self._since(m)
        self._transform(faces, xform(loc, rot, scale))
        return self._finish_part(faces, sw, glow, smooth)

    def blob(self, r, loc=(0, 0, 0), sw=22, scale=(1, 1, 1), sub=1, glow=False, jitter=0.12):
        """Lumpy icosphere for foliage, fruit piles and sacks."""
        m = self._mark()
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r)
        for v in res["verts"]:
            v.co *= 1.0 + self.rng.uniform(-jitter, jitter)
        faces = self._since(m)
        self._transform(faces, xform(loc, (0, 0, self.rng.uniform(0, 360)), scale))
        return self._finish_part(faces, sw, glow, True)

    def lathe(self, profile, loc=(0, 0, 0), rot=(0, 0, 0), sw=1, segs=12, glow=False, smooth=True,
              cap_bottom=True, cap_top=True, sw_fn=None, scale=(1, 1, 1), auto_segs=True):
        """Revolve [(radius, z), ...] (bottom to top) around local Z."""
        m = self._mark()
        if auto_segs:
            segs = segs_for(max(p[0] for p in profile) * max(scale), segs)
        rings = []
        for r, z in profile:
            ring = []
            for i in range(segs):
                a = 2 * math.pi * i / segs
                ring.append(self.bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            rings.append(ring)
        seg_index = {}
        for j in range(len(rings) - 1):
            for i in range(segs):
                a, b = rings[j][i], rings[j][(i + 1) % segs]
                c, d = rings[j + 1][(i + 1) % segs], rings[j + 1][i]
                f = self.bm.faces.new((a, b, c, d))
                seg_index[f] = i
        if cap_bottom and profile[0][0] > 1e-4:
            f = self.bm.faces.new(list(reversed(rings[0]))); seg_index[f] = -1
        if cap_top and profile[-1][0] > 1e-4:
            f = self.bm.faces.new(rings[-1]); seg_index[f] = -1
        faces = self._since(m)
        bmesh.ops.remove_doubles(self.bm, verts=list({v for f in faces for v in f.verts}), dist=1e-5)
        faces = [f for f in self._since(m) if f.is_valid and f.calc_area() > 1e-9]
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._transform(faces, xform(loc, rot, scale))
        fn = None
        if sw_fn:
            fn = lambda f, i: sw_fn(seg_index.get(f, -1))
        return self._finish_part(faces, sw, glow, smooth, fn)

    def card(self, size, loc=(0, 0, 0), rot=(0, 0, 0), sw=1, glow=False):
        """Single upward-facing quad of size (x, y): paper scraps and other flat litter."""
        m = self._mark()
        sx, sy = size[0] / 2, size[1] / 2
        self.bm.faces.new([self.bm.verts.new(c) for c in ((-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0))])
        faces = self._since(m)
        self._transform(faces, xform(loc, rot))
        return self._finish_part(faces, sw, glow, False)

    def ribbon(self, pts, width, sw=1):
        """Flat upward strip along a ground polyline (dropped streamers): 2 triangles per segment."""
        m = self._mark()
        pts = [Vector(p) for p in pts]
        rows = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            side = Vector((-t.y, t.x, 0.0)).normalized() * (width / 2)
            rows.append((self.bm.verts.new(p - side), self.bm.verts.new(p + side)))
        for (a, b), (c, d) in zip(rows, rows[1:]):
            f = self.bm.faces.new((a, c, d, b))
            if f.normal.z < 0:
                f.normal_flip()
        return self._finish_part(self._since(m), sw, False, False)

    def prism(self, pts2d, depth, loc=(0, 0, 0), rot=(0, 0, 0), sw=8, glow=False, smooth=False):
        """Extrude a 2D outline drawn in the XZ plane by `depth` along +Y (centred)."""
        m = self._mark()
        front = [self.bm.verts.new((x, -depth / 2, z)) for x, z in pts2d]
        back = [self.bm.verts.new((x, depth / 2, z)) for x, z in pts2d]
        n = len(pts2d)
        self.bm.faces.new(front)
        self.bm.faces.new(back[::-1])
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((front[j], front[i], back[i], back[j]))
        faces = self._since(m)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._transform(faces, xform(loc, rot))
        return self._finish_part(faces, sw, glow, smooth)

    def tube(self, pts, radius, sw=25, sides=6, glow=False, smooth=True, sw_fn=None):
        """Sweep a round section along a polyline (ropes, rails, hoops). sw_fn(segment) -> swatch (-1 = caps)
        colours bands without splitting the tube into separately capped pieces."""
        m = self._mark()
        pts = [Vector(p) for p in pts]
        rings = []
        x = None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if x is None:
                up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
                x = t.cross(up).normalized()
            else:   # parallel transport: keep the previous ring's orientation, no twist or flip at bends
                x = (x - t * x.dot(t)).normalized()
            y = t.cross(x).normalized()
            # mitre: at a bend the ring sits on the bisecting plane; stretch it along the bend direction only
            # (by 1/cos(half angle)) so the tube keeps its thickness through the corner
            stretch, bend = 1.0, None
            if 0 < i < len(pts) - 1:
                d0, d1 = (p - pts[i - 1]), (pts[i + 1] - p)
                if d0.length > 1e-9 and d1.length > 1e-9:
                    bend = d1.normalized() - d0.normalized()
                    bend -= t * bend.dot(t)
                    if bend.length > 1e-6:
                        bend.normalize()
                        stretch = min(2.0, 1.0 / max(1e-3, math.cos(d0.angle(d1) / 2)))
                    else:
                        bend = None
            ring = []
            for a in (2 * math.pi * j / sides for j in range(sides)):
                o = (x * math.cos(a) + y * math.sin(a)) * radius
                if bend is not None:
                    o = o + bend * (o.dot(bend) * (stretch - 1.0))
                ring.append(self.bm.verts.new(p + o))
            rings.append(ring)
        seg = {}
        for j in range(len(rings) - 1):
            for k in range(sides):
                seg[self.bm.faces.new((rings[j][k], rings[j][(k + 1) % sides], rings[j + 1][(k + 1) % sides], rings[j + 1][k]))] = j
        self.bm.faces.new(rings[0][::-1]); self.bm.faces.new(rings[-1])
        faces = self._since(m)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        fn = (lambda f, i: sw_fn(seg.get(f, -1))) if sw_fn else None
        return self._finish_part(faces, sw, glow, smooth, fn)

    # ------------------------------------------------------------------ compound helpers
    def lantern(self, loc, r=0.16, h=0.34, sw=10, cap=0, string=0.0, light=None, ribs=True, sway=True):
        """Round paper lantern hanging with its top at loc (z = top)."""
        if sway:
            with self.swaying(loc[2] + string, h + string + 0.1, 1.0, 0.0):
                return self.lantern(loc, r, h, sw, cap, string, light, ribs, sway=False)
        x, y, z = loc
        # One hexagonal lathe: bottom rim, three paper bands, top rim narrowing into the cord (a short
        # cord is part of the neck; only long ones get their own tube).
        neck = string if string <= 0.1 else 0.0
        prof = [(r * 0.6, -h - 0.075), (r * 0.6, -h - 0.03), (r * 0.97, -h * 0.68 - 0.03), (r * 0.94, -h * 0.25 - 0.03),
                (r * 0.55, -0.03), (r * 0.14, neck)]
        faces = self.lathe(prof, loc=(x, y, z), sw=sw, segs=6, glow=True, cap_bottom=False, cap_top=False)
        rims = [f for f in faces if f.calc_center_median().z < z - h - 0.03 + 1e-4 or f.calc_center_median().z > z - 0.03 + 1e-4]
        for f in rims:
            f.material_index = 0
        self._uv(rims, cap)
        if string > 0.1:
            self.tube([(x, y, z + neck), (x, y, z + string)], 0.012, sw=25, sides=3)
        for _ in range(2 + (2 if 0 < string <= 0.1 else 0)):  # the old 4-part lantern drew more swatch phases:
            self.rng.random()                                   # keep every prop's later random choices unchanged
        if light:
            self.socket(light, (x, y, z - h * 0.5))

    def scallops(self, x0, x1, n, y, z, radius, colors, depth=0.035, axis="x"):
        """Row of half-disc valance tabs hanging from z between x0..x1."""
        w = (x1 - x0) / n
        for i in range(n):
            cx = x0 + w * (i + 0.5)
            pts = [(-w / 2, 0)] + [(-w / 2 * math.cos(a), -radius * math.sin(a)) for a in
                                   (math.pi * k / 6 for k in range(1, 6))] + [(w / 2, 0)]
            with self.swaying(z, radius * 1.2, 0.55, 1.0):
                self.prism(pts, depth, loc=(cx, y, z), sw=colors[i % len(colors)])

    def stripes(self, n, size, loc, rot, colors, bevel=0.01):
        """Striped slab of n bands across local X (awnings, skirts)."""
        sx, sy, sz = size
        w = sx / n
        M = xform(loc, rot)
        for i in range(n):
            m = self._mark()
            bmesh.ops.create_cube(self.bm, size=1.0, matrix=Matrix.Diagonal((w * 1.002, sy, sz, 1.0)))
            self._bevel(self._since(m), bevel)
            faces = self._since(m)
            self._transform(faces, M @ Matrix.Translation((-sx / 2 + w * (i + 0.5), 0, 0)))
            self._finish_part(faces, colors[i % len(colors)], False, False)

    def flower_bush(self, loc, r=0.28, leaf=22, flowers=(19, 11, 24), n_flowers=6, sx=1.0, blobs=3):
        with self.swaying(loc[2], r * 1.5, 0.22, 0.0, up=True):
            self._flower_bush(loc, r, leaf, flowers, n_flowers, sx, blobs)

    def _flower_bush(self, loc, r, leaf, flowers, n_flowers, sx, blobs):
        x, y, z = loc
        for k in range(blobs):
            a = k * 2.1 + self.rng.uniform(-0.3, 0.3)
            self.blob(r * self.rng.uniform(0.75, 1.0), loc=(x + math.cos(a) * r * 0.45 * sx, y + math.sin(a) * r * 0.35, z + r * 0.55),
                      sw=leaf if k else 21, scale=(1.1 * sx, 1.0, 0.85))
        for k in range(n_flowers):
            a = self.rng.uniform(0, 2 * math.pi)
            self.sphere(r * 0.2, loc=(x + math.cos(a) * r * 0.75 * sx, y + math.sin(a) * r * 0.6, z + r * self.rng.uniform(0.7, 1.25)),
                        sw=flowers[k % len(flowers)], segs=6)

    def socket(self, kind, loc):
        self.sockets.append((kind, Vector(loc)))

    # ------------------------------------------------------------------ output
    @staticmethod
    def _view_dirs(keep_back):
        """World unit vectors from the scene toward the battle camera: every pitch in CAM_PITCH, every edge and
        centre point of the screen, plus the sun. Without keep_back the rays that come from the north or from
        nearly straight overhead (less than BACK_RAY toward the south) are left out: from there a steep camera
        sees north-facing sides only edge-on, or looks back at props low on screen. That is the back. The margin
        also covers the +-YAW_SLACK turn of a placed prop, which tips a back face slightly toward a sideways ray."""
        th, tv = (math.tan(math.radians(a)) for a in CAM_HALF_FOV)
        out = [np.array(TO_SUN)]
        for p in np.radians(np.linspace(*CAM_PITCH, 13)):
            fwd = np.array((0.0, math.cos(p), -math.sin(p)))      # camera south of the scene, looking north and down
            up = np.array((0.0, math.sin(p), math.cos(p)))
            for s in np.linspace(-1, 1, 5):
                for t in np.linspace(-1, 1, 5):
                    ray = fwd + s * th * np.array((1.0, 0, 0)) + t * tv * up
                    d = -ray / np.linalg.norm(ray)
                    if keep_back or d[1] < -BACK_RAY:
                        out.append(d)
        return np.array(out)

    @classmethod
    def _seen_mask(cls, normals, yaws, keep_back):
        """Per prop-space face normal: can a battle camera in range, or the sun, face it at a placed yaw (deg)?
        Faces pointing up at all are always kept (a top-down camera sees them)."""
        eps = 0.03
        yaws = yaws or range(0, 360, 15)                          # unknown placement: every yaw counts
        dirs = cls._view_dirs(keep_back)
        local = []
        for yaw in set(yaws):
            for k in range(-2, 3):
                a = math.radians(yaw + k * YAW_SLACK / 2)
                c, s = math.cos(a), math.sin(a)
                rz = np.array(((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0)))
                local.append(dirs @ rz)                           # n . (Rz^T d) == (Rz n) . d
        local = np.concatenate(local)
        return ((normals @ local.T) > -eps).any(axis=1) | (normals[:, 2] > eps)

    def build(self, collection, mats, yaws=None, keep_back=False):
        bm = self.bm
        bm.normal_update()
        hard = math.radians(SMOOTH_ANGLE)
        for e in bm.edges:  # hard edges only inside smooth parts; flat parts get their facets in the shader
            lf = e.link_faces
            e.smooth = not (len(lf) == 2 and not lf[0][self.flat] and not lf[1][self.flat]
                            and lf[0].normal.angle(lf[1].normal, 0.0) > hard)
        for f in bm.faces:
            f.smooth = True
        # Normals of the WHOLE part, taken before culling: otherwise the vertex ring next to a culled
        # back half would tilt toward the camera (wrong rim / cel band right at the silhouette).
        lid = bm.loops.layers.int.new("lid")
        for i, l in enumerate(l for f in bm.faces for l in f.loops):
            l[lid] = i
        tmp = bpy.data.meshes.new("_normals")
        bm.to_mesh(tmp)
        ids = [0] * len(tmp.loops)
        tmp.attributes["lid"].data.foreach_get("value", ids)
        full = {i: tuple(c.vector) for i, c in zip(ids, tmp.corner_normals)}
        bpy.data.meshes.remove(tmp)
        hidden = []
        if not KEEP_HIDDEN and len(bm.faces):
            faces = list(bm.faces)
            seen = self._seen_mask(np.array([tuple(f.normal) for f in faces]), yaws, keep_back)
            hidden = [f for f, ok in zip(faces, seen) if not ok]
        bmesh.ops.delete(bm, geom=hidden, context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")   # no loose edges
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.verts.index_update()
        sway = [0.0, 0.0, 0.0, 1.0] * len(bm.verts)
        for v, (w, ph, k) in self.sway_data.items():
            if v.is_valid:
                sway[v.index * 4:v.index * 4 + 3] = (w, ph, k)
        for v in bm.verts:  # alpha: 1 = smooth normals, 0 = flat part (face normal rebuilt in the shader)
            if any(f[self.flat] for f in v.link_faces):
                sway[v.index * 4 + 3] = 0.0
        used = sorted({f.material_index for f in bm.faces})
        remap = {old: new for new, old in enumerate(used)}
        for f in bm.faces:
            f.material_index = remap[f.material_index]
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        ids = [0] * len(me.loops)
        me.attributes["lid"].data.foreach_get("value", ids)
        me.normals_split_custom_set([full[i] for i in ids])
        me.attributes.remove(me.attributes["lid"])
        for old in used:
            me.materials.append(mats[self.mats[old]])
        col = me.color_attributes.new("Sway", "FLOAT_COLOR", "POINT")
        col.data.foreach_set("color", sway)
        me.color_attributes.active_color = col
        me.color_attributes.render_color_index = 0
        ob = bpy.data.objects.new(self.name, me)
        collection.objects.link(ob)
        counts = {}
        for kind, loc in self.sockets:
            counts[kind] = counts.get(kind, 0) + 1
            e = bpy.data.objects.new(f"LGT_{kind}_{counts[kind]:02d}", None)
            e.empty_display_type = "SPHERE"; e.empty_display_size = 0.15
            e.location = loc
            e.parent = ob
            collection.objects.link(e)
        return ob


def south_props(layout):
    """Names of the props with at least one instance in the south strip (they are built with keep_back)."""
    return {e["prop"] for e in layout if e["y"] < ARENA_SOUTH_Y}


def _area(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2


def catenary(x0, x1, sag, n=24, z=0.0, y=0.0):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y, z - sag * 4 * t * (1 - t)))
    return pts
