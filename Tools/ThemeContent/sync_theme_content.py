#!/usr/bin/env python3
"""ThemeContent sync (BGMaster docs/theme-staging.md).

The original of the map theme platform (Somnia.Features.Map.ThemeContent: MapTheme, ThemeStage, ThemeMotion,
ThemeContentRules, the shared 2D shaders) lives in BGMaster at Assets/Art/Themes/ThemeContent. The game keeps a
hash-pinned copy at Assets/_Project/Runtime/Features/Map/ThemeContent and changes it only through this script.

    python3 Tools/ThemeContent/sync_theme_content.py manifest            # after editing the original
    python3 Tools/ThemeContent/sync_theme_content.py check --dest <game ThemeContent folder>
    python3 Tools/ThemeContent/sync_theme_content.py push  --dest <game ThemeContent folder>

manifest  writes MANIFEST.json (version, file sha256) beside the original.
check     compares the game copy with its own MANIFEST.json and with the original.
push      refuses when the original's MANIFEST is stale, or when the game copy differs from the MANIFEST it was
          synced with (someone edited the copy: change the original instead). Otherwise it replaces the copy's
          files (same names, same .meta GUIDs) and removes files the original no longer has. It never runs git.
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Assets" / "Art" / "Themes" / "ThemeContent"
VERSION = "0.1.2"
MANIFEST = "MANIFEST.json"
SKIP = {".DS_Store"}


def files(folder):
    out = {}
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.name not in SKIP and p.name not in (MANIFEST, MANIFEST + ".meta"):
            out[p.relative_to(folder).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def read_manifest(folder):
    m = folder / MANIFEST
    return json.loads(m.read_text()) if m.exists() else None


def manifest():
    data = {"package": "Somnia.Features.Map.ThemeContent", "version": VERSION, "original": "BGMaster Assets/Art/Themes/ThemeContent",
            "files": files(SOURCE)}
    (SOURCE / MANIFEST).write_text(json.dumps(data, indent=1) + "\n")
    meta = SOURCE / (MANIFEST + ".meta")
    if not meta.exists():   # fixed GUID for the manifest (a TextAsset in Unity)
        meta.write_text("fileFormatVersion: 2\nguid: 5f0d7c1e8a4b4e2f9c3d6a1b2e4f7a90\nTextScriptImporter:\n  externalObjects: {}\n"
                        "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    print(f"MANIFEST {VERSION}: {len(data['files'])} files")


def diff(a, b):
    added = sorted(set(b) - set(a)); removed = sorted(set(a) - set(b))
    changed = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    return added, removed, changed


def check(dest, quiet=False):
    src = read_manifest(SOURCE)
    if src is None or src["files"] != files(SOURCE):
        print("original: MANIFEST is missing or stale (run manifest)")
        return False
    ok = True
    pinned = read_manifest(dest) if dest.exists() else None
    if dest.exists() and pinned is not None:
        a, r, c = diff(pinned["files"], files(dest))
        if a or r or c:
            ok = False
            print(f"game copy edited by hand: added {a}, removed {r}, changed {c}")
    elif dest.exists() and any(dest.iterdir()):
        ok = False
        print("game copy has files but no MANIFEST.json")
    if pinned is not None:
        a, r, c = diff(pinned["files"], src["files"])
        if not quiet:
            print(f"game copy {pinned.get('version')} vs original {src['version']}: added {len(a)}, removed {len(r)}, changed {len(c)}")
    return ok


def push(dest, force=False):
    if not check(dest, quiet=True) and not force:
        sys.exit("refused: fix the original or the game copy first (see above)")
    src = read_manifest(SOURCE)
    dest.mkdir(parents=True, exist_ok=True)
    pinned = read_manifest(dest)
    old = set(pinned["files"]) if pinned else set()
    for rel in src["files"]:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE / rel, target)
    for rel in sorted(old - set(src["files"])):
        (dest / rel).unlink(missing_ok=True)
    for name in (MANIFEST, MANIFEST + ".meta"):
        shutil.copy2(SOURCE / name, dest / name)
    print(f"pushed ThemeContent {src['version']}: {len(src['files'])} files to {dest}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["manifest", "check", "push"])
    ap.add_argument("--dest", type=Path, help="the game's ThemeContent folder")
    ap.add_argument("--game", type=Path, help="the game project root; the folder comes from Tools/ThemeExport/game_layout.json")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.dest is None and a.game is not None:
        layout = json.loads((ROOT / "Tools" / "ThemeExport" / "game_layout.json").read_text())
        a.dest = a.game / layout["themeContent"]
    if a.command == "manifest":
        manifest()
    elif a.dest is None:
        sys.exit("--dest or --game is required")
    elif a.command == "check":
        sys.exit(0 if check(a.dest) else 1)
    else:
        push(a.dest, a.force)


main()
