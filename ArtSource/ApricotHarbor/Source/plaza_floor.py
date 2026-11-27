"""Harbor plaza floor texture (Revision 1, 2026-11-27).

Builds Assets/Art/ApricotHarbor/Plaza/BlossomPaving.png from the original painted paving
(Source/BlossomPaving_original.png, cream limestone with a blossom medallion in the centre):
  1. the medallion, with its ring and compass points (they reach 262 px from the centre), is covered row by row with
     paving copied from 700 px to its left; each row is replaced between two vertical joints of the copied paving,
     so every seam lies on a joint line;
     the two groups of three small diamonds at the left and right middle are covered the same way (Revision 2);
  2. the stone inside the border frame is turned to a cool blue-grey. The frame (outer rim, teal band, cream line,
     edge diamonds: the outer 52 px) and the inlays inside it (corner brackets and diamonds, side dots: greenish
     pixels) keep the original colours.

Run from the repository root:  /usr/bin/python3 ArtSource/ApricotHarbor/Source/plaza_floor.py
"""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "BlossomPaving_original.png")
DST = os.path.join(HERE, "..", "..", "..", "Assets", "Art", "ApricotHarbor", "Plaza", "BlossomPaving.png")

MEDALLION_REACH = 272       # px: the compass points reach 262 px from the centre
PATCH_SHIFT = 700           # px to the left: where the covering paving comes from (clear of the medallion and
                            # of the three small diamonds at x 425-495)
DIAMOND_GROUPS_X = (458, 2789)   # px: centres of the two groups of three small diamonds, on the joint at mid height
DIAMOND_REACH, DIAMOND_SHIFT = 48, 400
MIN_STONE = 40              # px: shortest stone a seam may leave
SOURCE_MIN, SOURCE_MAX = 512, 1328   # px: columns the copied paving may come from (between the diamonds and the medallion)
STONE_HUE = 215 / 360       # blue-grey
STONE_SAT_MUL, STONE_SAT_ADD = 0.55, 0.03
STONE_VAL_MUL = 0.90
FRAME = 52                  # px from each edge that keep the original colours


def _joints(profile, drop=6.0):
    """(first, last) index of each dark joint line in a brightness profile (runs below median - drop)."""
    return _runs(profile < np.median(profile) - drop)


def _runs(dark):
    out, i = [], 0
    while i < len(dark):
        if dark[i]:
            j = i
            while j + 1 < len(dark) and dark[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def cover(a, cx, cy, reach, shift, source_min, source_max):
    """Cover a round area (centre cx, cy, radius reach) of the paving `a`, in place, row by row with paving from
    `shift` px to the left (negative: from the right), taken only from columns source_min..source_max.

    Each paving row is replaced between two vertical joints, so every seam lies on a real joint line: no cut
    stones, no round trace."""
    g = a.astype(float).mean(2)
    span = reach + 68
    # horizontal joints, measured where the copied paving comes from
    rows = _joints(g[cy - span:cy + span, source_min:source_max].mean(1))
    rows = [(t + cy - span, b + cy - span) for t, b in rows]
    for (t0, b0), (t1, b1) in zip(rows, rows[1:]):
        top, bottom = b0 + 1, t1 - 1                       # stone rows of this band
        dy = 0 if top <= cy <= bottom else min(abs(top - cy), abs(bottom - cy))
        if dy >= reach:
            continue
        half = int((reach ** 2 - dy ** 2) ** 0.5) + 12
        col = g[top + 4:bottom - 3, :].mean(0)             # column brightness of this band
        limit = np.median(col[source_min:source_max]) - 6.0
        joints = [(x0, x1) for x0, x1 in _runs(col < limit)]
        here = joints                                      # joints of the paving in place
        there = [(x0 + shift, x1 + shift) for x0, x1 in joints
                 if source_min <= x0 and x1 <= source_max]  # joints of the copied paving, where they will land

        def near(js, lo, hi):
            return any(x1 >= lo and x0 <= hi for x0, x1 in js)

        def seam(need, side):
            """First joint outwards from `need` that leaves no stone shorter than MIN_STONE on either side.
            side -1: left end of the copied strip (returns its first column); +1: right end (its last column)."""
            lo, hi = source_min + shift, source_max + shift
            cands = []
            for x0, x1 in there:                           # cut on a copied joint: the joint comes along
                edge = x0 if side < 0 else x1
                sliver = near(here, edge - MIN_STONE, edge - 1) if side < 0 else near(here, edge + 1, edge + MIN_STONE)
                cands.append((edge, sliver))
            for x0, x1 in here:                            # cut on a joint in place: the joint stays
                edge = x1 + 1 if side < 0 else x0 - 1
                sliver = near(there, edge, edge + MIN_STONE) if side < 0 else near(there, edge - MIN_STONE, edge)
                cands.append((edge, sliver))
            cands = [c for c in cands if lo <= c[0] <= hi and (c[0] <= need if side < 0 else c[0] >= need)]
            cands.sort(key=lambda c: abs(c[0] - need))
            for edge, sliver in cands:
                if not sliver:
                    return edge
            return cands[0][0]

        left, right = seam(cx - half, -1), seam(cx + half, +1)
        a[t0:b1 + 1, left:right + 1] = a[t0:b1 + 1, left - shift:right + 1 - shift]


def remove_motifs(im):
    """The centre medallion and the two groups of three small diamonds on the middle joint line (Revision 2)."""
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    cover(a, w // 2, h // 2, MEDALLION_REACH, PATCH_SHIFT, SOURCE_MIN, SOURCE_MAX)
    for x in DIAMOND_GROUPS_X:
        from_left = x > w // 2                             # copy from the side towards the centre
        cover(a, x, h // 2, DIAMOND_REACH, DIAMOND_SHIFT if from_left else -DIAMOND_SHIFT,
              x - DIAMOND_SHIFT - 330 if from_left else x + DIAMOND_SHIFT - 330,
              x - DIAMOND_SHIFT + 330 if from_left else x + DIAMOND_SHIFT + 330)
    return Image.fromarray(a)


def recolour_stone(im):
    hsv = np.asarray(im.convert("HSV")).astype(float) / 255
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    stone = ((h > 0.05) & (h < 0.20) & (s < 0.5)).astype(float)
    inlay = ((h >= 0.20) & (h < 0.60) & (s > 0.10)).astype(float)          # brackets, diamonds, dots
    inlay = np.asarray(Image.fromarray((inlay * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3))).astype(float) / 255
    stone = np.asarray(Image.fromarray((stone * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
    stone *= 1 - inlay
    stone[:FRAME, :] = 0; stone[-FRAME:, :] = 0; stone[:, :FRAME] = 0; stone[:, -FRAME:] = 0
    h2 = np.where(stone > 0.5, STONE_HUE, h)
    s2 = s * (1 - stone) + np.clip(s * STONE_SAT_MUL + STONE_SAT_ADD, 0, 1) * stone
    v2 = v * (1 - stone) + np.clip(v * STONE_VAL_MUL, 0, 1) * stone
    out = (np.stack([h2, s2, v2], -1) * 255).astype("uint8")
    return Image.merge("HSV", [Image.fromarray(out[..., i]) for i in range(3)]).convert("RGB")


if __name__ == "__main__":
    floor = recolour_stone(remove_motifs(Image.open(SRC).convert("RGB")))
    floor.save(DST)
    print("wrote", os.path.normpath(DST), floor.size)
