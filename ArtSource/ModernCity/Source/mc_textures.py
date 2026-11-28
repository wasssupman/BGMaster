"""Fit Codex's paintings to the ModernCity texture sheets (plain Python + Pillow; no drawing).

    python3 mc_textures.py

For each sheet: the newest `paint/<sheet>_codex_*.png` is resized to the sheet's exact size (its regions were painted
over the guide, so they line up) and saved to Assets/Art/ModernCity/Textures/<sheet>.png. The two repeating ground
tiles are crops of the Codex ground painting, mirrored into seamless tiles. Nothing here paints.
"""
import glob, os
from PIL import Image, ImageOps
import mc_regions as R

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "Assets", "Art", "ModernCity", "Textures")
PAINT = os.path.join(HERE, "paint")
# regions Codex painted facing the other way: flipped left-right after fitting (2026-11-28 vehicles: bus nose at left)
MIRROR = {"T_MC_Vehicles": ("bus_side",)}


def newest(sheet):
    files = sorted(glob.glob(os.path.join(PAINT, f"{sheet}_codex_*.png")), key=os.path.getmtime)
    return files[-1] if files else None


def ground_px(x, y, W, H):
    x0, y0, x1, y1 = R.GROUND_RECT
    return (x - x0) / (x1 - x0) * W, (1 - (y - y0) / (y1 - y0)) * H


def mirror_tile(im, size):
    """Seamless tile from a crop: the crop, mirrored right and down (2 x 2), resized to `size`."""
    w, h = im.size
    t = Image.new("RGB", (w * 2, h * 2))
    t.paste(im, (0, 0))
    t.paste(ImageOps.mirror(im), (w, 0))
    t.paste(ImageOps.flip(im), (0, h))
    t.paste(ImageOps.flip(ImageOps.mirror(im)), (w, h))
    return t.resize((size, size), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    done = []
    for sheet, spec in R.SHEETS.items():
        if sheet in ("T_MC_Water", "T_MC_StreetLit", "T_MC_FacadesLit", "T_MC_PlazaTile", "T_MC_AsphaltTile"):
            continue
        src = newest(sheet)
        if not src:
            print("MISSING", sheet)
            continue
        im = Image.open(src).convert("RGB")
        W, H = spec["size"]
        fit = im.resize((W, H), Image.LANCZOS)
        for region in MIRROR.get(sheet, ()):
            box = spec["regions"][region]["rect"]
            fit.paste(ImageOps.mirror(fit.crop(box)), box[:2])
            done.append(f"  mirrored {region} (painted facing the other way)")
        fit.save(os.path.join(OUT, sheet + ".png"))
        done.append(f"{sheet} <- {os.path.basename(src)} {im.size} -> {W}x{H}")
        if sheet == "T_MC_Ground":
            # plaza tile: 4 x 4 m of open square away from props and paths; asphalt: 4 m of lane without markings
            a = ground_px(1.0, -6.5, W, H)
            b = ground_px(5.0, -2.5, W, H)
            plaza = fit.crop((int(a[0]), int(b[1]), int(b[0]), int(a[1])))
            mirror_tile(plaza, 1024).save(os.path.join(OUT, "T_MC_PlazaTile.png"))
            a = ground_px(-6.0, 9.4, W, H)
            b = ground_px(-2.0, 11.4, W, H)
            asphalt = fit.crop((int(a[0]), int(b[1]), int(b[0]), int(a[1])))
            mirror_tile(asphalt, 1024).save(os.path.join(OUT, "T_MC_AsphaltTile.png"))
            done.append("T_MC_PlazaTile, T_MC_AsphaltTile <- crops of T_MC_Ground, mirrored 2x2")
    print("\n".join(done))


if __name__ == "__main__":
    main()
