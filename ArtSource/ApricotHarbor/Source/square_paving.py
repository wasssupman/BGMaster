"""Harbor square paving for the 21 x 12 variant (user, 2026-12-02).

The 21 x 12 harbor map has no border around the battle area: one paved town square runs from the north kerb to the
quay coping. This builds a border-free, horizontally tileable paving texture from the harbor court painting
(Assets/Art/ApricotHarbor/Plaza/BlossomPaving.png, Codex-painted, already the blue-grey of Revision 1). The script
only cuts and re-stacks that painting; it draws nothing.

- The court painting is 112 px per metre; paving rows are 56 px (0.5 m) with a 3 px joint between them.
- Each output row is one painted row band, cut at the middle of the joints above and below it, so a stone keeps its
  own rounded corners. The band is cut to the tile width starting on one of its vertical joints, then rolled
  sideways by a random amount: the cut stone meets that joint somewhere inside the tile (a different place in every
  row, so no straight line runs down the repeat), and the tile's own edges continue each other.
- Bands come from the clean part of the painting (no frame, no corner inlays). Neighbouring rows are picked so their
  vertical joints never line up (a running bond).

Output: Assets/Art/ApricotHarbor/Plaza/HarborSquarePaving.png, 2048 x 1792 px = 18.3 x 16 m.
Run from the repository root:  /usr/bin/python3 ArtSource/ApricotHarbor/Source/square_paving.py
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "..", "Assets", "Art", "ApricotHarbor", "Plaza", "BlossomPaving.png")
DST = os.path.join(HERE, "..", "..", "..", "Assets", "Art", "ApricotHarbor", "Plaza", "HarborSquarePaving.png")

PITCH = 56                 # px per row (0.5 m)
FIRST_JOINT_MID = 112      # px: middle of the first full joint line under the frame
ROWS_IN_SOURCE = 20        # full rows between the frame's top and bottom
OUT_W, OUT_ROWS = 2048, 32 # 2048 x 1792 px
CLEAN_X = (60, 3188)       # columns free of the frame
INLAY_X = (300, 2948)      # columns free of the corner inlays (rows near the top and bottom)
INLAY_Y = (300, 1044)      # rows between these are free of the corner inlays
MIN_JOINT_GAP = 40         # px: vertical joints of neighbouring rows stay at least this far apart
MIN_STONE = 48             # px: shortest stone the cut may leave
SEED = 21


def vertical_joints(band):
    """x of the left edge of each vertical joint in a row band (dark columns in the band's middle)."""
    mid = band[18:38].mean(axis=(0, 2))
    dark = mid < np.median(mid) - 8
    xs, x = [], 0
    while x < len(dark):
        if dark[x]:
            xs.append(x)
            while x < len(dark) and dark[x]:
                x += 1
        else:
            x += 1
    return xs


def main():
    src = np.asarray(Image.open(SRC).convert("RGB"))
    rng = np.random.default_rng(SEED)
    bands = []
    for i in range(ROWS_IN_SOURCE):
        y0 = FIRST_JOINT_MID + PITCH * i
        band = src[y0:y0 + PITCH]
        clean = INLAY_Y[0] <= y0 and y0 + PITCH <= INLAY_Y[1]
        lo, hi = CLEAN_X if clean else INLAY_X
        joints = [x for x in vertical_joints(band) if lo <= x and x + OUT_W <= hi]
        if joints:
            bands.append((band, joints))
    out = np.zeros((PITCH * OUT_ROWS, OUT_W, 3), np.uint8)
    prev_joints, prev_band = None, None
    for r in range(OUT_ROWS):
        for _ in range(2000):
            k = int(rng.integers(len(bands)))
            band, starts = bands[k]
            if k == prev_band:
                continue
            x0 = starts[int(rng.integers(len(starts)))]
            inner = [x - x0 for x in vertical_joints(band) if x0 < x < x0 + OUT_W]
            if not inner or OUT_W - inner[-1] < MIN_STONE:
                continue                                    # the cut stone at the end would be a sliver
            shift = int(rng.integers(OUT_W))                # where this row's own seam joint sits in the tile
            row = np.roll(band[:, x0:x0 + OUT_W], shift, axis=1)
            js = vertical_joints(np.concatenate([row, row[:, :64]], axis=1))
            js = sorted(set(j % OUT_W for j in js))
            gaps = [(js[(i + 1) % len(js)] - js[i]) % OUT_W for i in range(len(js))]
            if min(gaps) < MIN_STONE:
                continue                                    # a sliver stone somewhere in the row
            if prev_joints is None or all(min(min(abs(j - p), OUT_W - abs(j - p)) for p in prev_joints) >= MIN_JOINT_GAP
                                          for j in js):
                break
        out[r * PITCH:(r + 1) * PITCH] = row
        prev_joints, prev_band = js, k
    Image.fromarray(out).save(DST)
    print(f"wrote {os.path.normpath(DST)} {out.shape[1]} x {out.shape[0]} from {len(bands)} usable rows")


if __name__ == "__main__":
    main()
