#!/usr/bin/env python3
"""Export a BGMaster game theme to the game project as it is (docs/theme-staging.md).

    python3 Tools/ThemeExport/export_game_theme.py SkyIsland --game /path/to/dreamsquad [--dry-run]

Reads Assets/Art/<Theme>/Game/EXPORT.json (written by the theme's game build, e.g. SkyIslandGame.Build) and the game's
folder layout from Tools/ThemeExport/game_layout.json (the one file that knows the game's paths). Then:
  * checks every source file and its .meta, and that no exported GUID already lives elsewhere in the game;
  * checks the game's ThemeContent copy is the version this theme was built against (same MANIFEST);
  * replaces the theme's art folder in the game as a whole (old files the theme no longer has are removed) and writes
    the theme prefab with its .meta (same GUIDs as in BGMaster);
  * writes THEME_MANIFEST.json (+ .meta) in the art folder: theme, BGMaster commit, platform version, file hashes.
It never runs git; the game's coordinator reviews and commits.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BG = Path(__file__).resolve().parents[2]
LAYOUT = json.loads((BG / "Tools" / "ThemeExport" / "game_layout.json").read_text())


def guid(meta):
    m = re.search(r"^guid: (\w+)", meta.read_text(), re.M)
    return m.group(1) if m else None


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme")
    ap.add_argument("--game", type=Path, required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    game = a.game.resolve()
    export = json.loads((BG / "Assets" / "Art" / a.theme / "Game" / "EXPORT.json").read_text())
    art = game / LAYOUT["themeArt"].format(theme=a.theme)
    prefab = game / LAYOUT["themePrefab"].format(theme=a.theme)
    platform = game / LAYOUT["themeContent"]
    problems = []

    # 1. sources
    plan = []
    for f in export["files"]:
        src = BG / f["source"]
        if not src.exists() or not Path(str(src) + ".meta").exists():
            problems.append(f"missing source or .meta: {f['source']}")
            continue
        dst = prefab if f["role"] == "prefab" else art / f["path"]
        plan.append((src, dst))

    # 2. GUIDs: an exported GUID may only exist in the game at the place it is exported to (or in what is replaced)
    replaced = {p.resolve() for p in art.rglob("*.meta")} if art.exists() else set()
    if prefab.exists():
        replaced.add(Path(str(prefab) + ".meta").resolve())
    wanted = {guid(Path(str(s) + ".meta")): d for s, d in plan}
    for meta in (game / "Assets").rglob("*.meta"):
        g = guid(meta)
        if g in wanted and meta.resolve() not in replaced and meta.resolve() != Path(str(wanted[g]) + ".meta").resolve():
            problems.append(f"GUID {g} of {wanted[g].relative_to(game)} already used by {meta.relative_to(game)}")

    # 3. platform version
    src_manifest = json.loads((BG / "Assets" / "Art" / "Themes" / "ThemeContent" / "MANIFEST.json").read_text())
    game_manifest = platform / "MANIFEST.json"
    if not game_manifest.exists():
        problems.append(f"the game has no ThemeContent at {platform.relative_to(game)} (sync the platform first)")
    else:
        game_version = json.loads(game_manifest.read_text())["version"]
        if game_version.split(".")[:2] != src_manifest["version"].split(".")[:2]:
            problems.append(f"the game's ThemeContent is {game_version}, BGMaster's {src_manifest['version']} (sync the platform first)")
        elif game_version != src_manifest["version"]:
            print(f"note: ThemeContent patch versions differ (game {game_version}, BGMaster {src_manifest['version']})")

    if problems:
        print("refused:\n  " + "\n  ".join(problems))
        sys.exit(1)

    commit = subprocess.run(["git", "-C", str(BG), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(BG), "status", "--porcelain", "--", f"Assets/Art/{a.theme}"], capture_output=True, text=True).stdout.strip()
    manifest = {"theme": a.theme, "bgmaster": commit + (" + uncommitted changes" if dirty else ""),
                "themeContent": src_manifest["version"],
                "files": {str(d.relative_to(game)): sha(s) for s, d in plan}}
    print(f"{a.theme}: {len(plan)} files -> {art.relative_to(game)} and {prefab.relative_to(game)}; platform {src_manifest['version']}")
    if a.dry_run:
        for s, d in plan:
            print(f"  {s.relative_to(BG)} -> {d.relative_to(game)}")
        return

    # 4. replace the art folder as a whole, then copy. The .meta of a subfolder that is still there afterwards is
    # kept (a new one would get a new GUID and show up as a change in the game's history).
    keep_dirs = {d.parent for _, d in plan}
    keep_dirs |= {p for d in list(keep_dirs) for p in d.parents}
    if art.exists():
        for p in sorted(art.rglob("*"), reverse=True):
            if p.is_file():
                folder = p.with_suffix("") if p.suffix == ".meta" else None
                if folder is not None and folder.is_dir() and folder in keep_dirs:
                    continue
                p.unlink()
            elif p.is_dir() and p not in keep_dirs and not any(p.iterdir()):
                p.rmdir()
    for s, d in plan:
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
        shutil.copy2(Path(str(s) + ".meta"), Path(str(d) + ".meta"))
    # the subfolders' .meta come from the source folders too, so the folder GUIDs are the original's
    for s, d in plan:
        sd, dd = s.parent, d.parent
        while dd != art and art in dd.parents:
            src_meta = Path(str(sd) + ".meta")
            if src_meta.exists():
                shutil.copy2(src_meta, Path(str(dd) + ".meta"))
            sd, dd = sd.parent, dd.parent
    (art / "THEME_MANIFEST.json").write_text(json.dumps(manifest, indent=1) + "\n")
    g = hashlib.md5(f"BGMaster/{a.theme}/THEME_MANIFEST".encode()).hexdigest()
    (art / "THEME_MANIFEST.json.meta").write_text(f"fileFormatVersion: 2\nguid: {g}\nTextScriptImporter:\n  externalObjects: {{}}\n"
                                                  "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    print(f"exported {len(plan)} files with their .meta and the subfolders' .meta from the original")


main()
