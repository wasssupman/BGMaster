"""Modelling kit for the CartoonSubway theme (runs inside Blender).

Every asset is one mesh built straight into a bmesh, origin at its base centre (or at its pivot, for parts the
cinematic moves), front facing -Y (the battle camera side). Each face gets real UVs into a painted texture
(Textures/T_Sub<Name>_BC.png, painted by Codex, fitted by fit_textures.py) - no palette cells:

  ("tile", su, sv)            planar projection on the face's dominant local axis, su x sv metres per texture repeat
  ("lin", a0, b0, sa, sb, R)  the same projection, but the local window a0..a0+sa, b0..b0+sb lands on atlas rect R
  ("fit", R)                  the face's own extent lands on atlas rect R
  ("pt", u, v)                one texel (small hidden faces only)

Projection axes (local frame, before the part's rotation): faces facing +-Y use (x, z) (mirrored on +Y so the
painting reads the right way round), +-X use (y, z), +-Z use (x, y).
Vertex colour "Sway" (corner colours): rgb 0 = no sway; alpha 0 = flat facets (the Theme Cel shader rebuilds the
face normal), alpha 1 = smooth part. Every mesh carries it, so nothing sways in Unity.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

LIB = "COL_SubLibrary"


def rect_uv(R, fu, fv):
    u0, v0, u1, v1 = R
    return (u0 + (u1 - u0) * fu, v0 + (v1 - v0) * fv)


def _proj(co, n):
    ax = max(range(3), key=lambda i: abs(n[i]))
    if ax == 2:
        return (co.x, co.y) if n.z > 0 else (co.x, -co.y)
    if ax == 1:
        return (co.x, co.z) if n.y < 0 else (-co.x, co.z)
    return (co.y, co.z) if n.x > 0 else (-co.y, co.z)


class Mesh:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.col = self.bm.loops.layers.color.new("Sway")
        self.mats = []
        self.sockets = []          # (kind, (x, y, z))

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, cos, mat, spec, M=None, smooth=False, normal=None):
        """cos: local corner coordinates (CCW seen from outside). spec: uv spec. M: matrix applied after uv."""
        cos = [Vector(c) for c in cos]
        n = normal or (cos[1] - cos[0]).cross(cos[2] - cos[0]).normalized()
        p = [_proj(c, n) for c in cos]
        kind = spec[0]
        if kind == "tile":
            uvs = [(a / spec[1], b / spec[2]) for a, b in p]
        elif kind == "lin":
            _, a0, b0, sa, sb, R = spec
            uvs = [rect_uv(R, (a - a0) / sa, (b - b0) / sb) for a, b in p]
        elif kind == "fit":
            amin, amax = min(a for a, _ in p), max(a for a, _ in p)
            bmin, bmax = min(b for _, b in p), max(b for _, b in p)
            uvs = [rect_uv(spec[1], (a - amin) / max(amax - amin, 1e-6), (b - bmin) / max(bmax - bmin, 1e-6)) for a, b in p]
        elif kind == "uvs":
            uvs = spec[1]
        else:
            uvs = [(spec[1], spec[2])] * len(p)
        if M is not None:
            cos = [M @ c for c in cos]
        vs = [self.bm.verts.new(c) for c in cos]
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(mat)
        f.smooth = smooth
        for l, uv in zip(f.loops, uvs):
            l[self.uv].uv = uv
            l[self.col] = (0.0, 0.0, 0.0, 1.0 if smooth else 0.0)
        return f

    def box(self, size, loc=(0, 0, 0), mat="Concrete", uv=None, rot=(0, 0, 0), skip=(), base=True):
        """size (x, y, z); loc = base centre when base=True. uv: dict side -> spec, sides top bottom front back left
        right, or 'side' / 'all' as fallbacks."""
        sx, sy, sz = (s / 2 for s in size)
        z0, z1 = (0, size[2]) if base else (-sz, sz)
        uv = uv or {"all": ("tile", 2.0, 2.0)}
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        x0, x1, y0, y1 = -sx, sx, -sy, sy
        F = {
            "top": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            "bottom": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
            "front": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            "back": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
            "left": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            "right": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
        }
        for side, cos in F.items():
            if side in skip:
                continue
            spec = uv.get(side) or (uv.get("side") if side in ("front", "back", "left", "right") else None) or uv.get("all") or ("tile", 2.0, 2.0)
            m = mat.get(side, mat.get("all")) if isinstance(mat, dict) else mat
            self.face(cos, m, spec, M)

    def prism(self, poly, y0, y1, mat, cap_uv, side_uv, M=None, skip_caps=False, axis="y"):
        """Polygon in the local XZ plane (CCW seen from -Y), extruded from y0 to y1."""
        n = len(poly)
        front = [(x, y0, z) for x, z in poly]
        back = [(x, y1, z) for x, z in reversed(poly)]
        if not skip_caps:
            self.face(front, mat, cap_uv, M)
            self.face(back, mat, cap_uv, M)
        for i in range(n):
            (xa, za), (xb, zb) = poly[i], poly[(i + 1) % n]
            self.face([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], mat, side_uv, M)

    def cyl(self, r, h, loc=(0, 0, 0), segs=12, mat="Props", side_rect=(0, 0, 1, 1), cap=("pt", .5, .5),
            r_top=None, rot=(0, 0, 0), smooth=True, caps=(True, True)):
        r_top = r if r_top is None else r_top
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        ring0 = [Vector((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), 0)) for i in range(segs)]
        ring1 = [Vector((r_top * math.cos(2 * math.pi * i / segs), r_top * math.sin(2 * math.pi * i / segs), h)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            fa, fb = i / segs, (i + 1) / segs
            uvs = [rect_uv(side_rect, fa, 0), rect_uv(side_rect, fb, 0), rect_uv(side_rect, fb, 1), rect_uv(side_rect, fa, 1)]
            self.face([ring0[i], ring0[j], ring1[j], ring1[i]], mat, ("uvs", uvs), M, smooth=smooth)
        if caps[1] and r_top > 0.001:
            self.face(ring1, mat, cap, M)
        if caps[0]:
            self.face(list(reversed(ring0)), mat, cap, M)

    def socket(self, kind, loc):
        self.sockets.append((kind, loc))

    def finish(self, mats, collection=LIB, smooth_shade=False):
        me = bpy.data.meshes.get(self.name)
        if me is None:
            me = bpy.data.meshes.new(self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        me.materials.clear()          # before to_mesh: clearing slots afterwards resets the face indices
        for m in self.mats:
            me.materials.append(mats[m])
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.get(self.name)
        if ob is None:
            ob = bpy.data.objects.new(self.name, me)
            bpy.data.collections[collection].objects.link(ob)
        ob.data = me
        for c in list(ob.children):
            bpy.data.objects.remove(c, do_unlink=True)
        for i, (kind, loc) in enumerate(self.sockets):
            e = bpy.data.objects.new(f"LGT_{kind}_{i + 1:02d}", None)
            e.empty_display_size = 0.2
            bpy.data.collections[collection].objects.link(e)
            e.parent = ob
            e.location = loc
        ob["sockets"] = [[k, list(l)] for k, l in self.sockets]
        return ob
