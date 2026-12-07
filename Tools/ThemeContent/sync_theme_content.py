#!/usr/bin/env python3
"""ThemeContent sync (BGMaster docs/theme-staging.md).

The original of the map theme platform (Somnia.Features.Map.ThemeContent: MapTheme, ThemeStage, ThemeMotion,
ThemeContentRules, the shared Theme Cel / Theme Unlit shaders) lives in BGMaster at Assets/Art/Themes/ThemeContent. The game keeps a
hash-pinned copy (the folder is in Tools/ThemeExport/game_layout.json, "themeContent") and changes it only through
this script.

    python3 Tools/ThemeContent/sync_theme_content.py manifest            # after editing the original
    python3 Tools/ThemeContent/sync_theme_content.py check --game <game project root>
    python3 Tools/ThemeContent/sync_theme_content.py push  --game <game project root>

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
VERSION = "0.2.0"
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
    print(f"MANIFEST {VERSION}: 파일 {len(data['files'])}개")


def ver(v):
    return tuple(int(x) for x in str(v).split("."))


def diff(a, b):
    added = sorted(set(b) - set(a)); removed = sorted(set(a) - set(b))
    changed = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    return added, removed, changed


def check(dest, quiet=False):
    src = read_manifest(SOURCE)
    if src is None or src["files"] != files(SOURCE):
        print("원본: MANIFEST가 없거나 낡았습니다(manifest를 돌리세요)")
        return False
    ok = True
    pinned = read_manifest(dest) if dest.exists() else None
    if dest.exists() and pinned is not None:
        a, r, c = diff(pinned["files"], files(dest))
        if a or r or c:
            ok = False
            print(f"게임 사본을 손으로 고쳤습니다: 추가 {a}, 삭제 {r}, 변경 {c}")
    elif dest.exists() and any(dest.iterdir()):
        ok = False
        print("게임 사본에 파일은 있는데 MANIFEST.json이 없습니다")
    if pinned is not None:
        a, r, c = diff(pinned["files"], src["files"])
        if not (a or r or c):
            state = "원본과 같음"
        elif ver(src["version"]) > ver(pinned["version"]):
            state = "원본이 더 새것: push 필요"
        elif ver(src["version"]) == ver(pinned["version"]):
            ok = False
            state = ("버전은 같은데 파일이 다름: 원본을 고치고 버전을 안 올렸거나(VERSION을 올리세요), "
                     "게임 쪽이 사본과 MANIFEST를 함께 고쳤습니다(원본에 같은 변경을 넣고 VERSION을 올리세요)")
        else:
            ok = False
            state = "게임 사본이 이 원본보다 새것(BGMaster가 옛 브랜치?): push 금지"
        if not quiet or not ok:
            print(f"게임 사본 {pinned.get('version')} / 원본 {src['version']}: 추가 {len(a)}, 삭제 {len(r)}, "
                  f"변경 {len(c)} ({state})")
    return ok


def push(dest, force=False):
    if not check(dest, quiet=True) and not force:
        sys.exit("거부: 위 내용대로 원본이나 게임 사본을 먼저 바로잡으세요")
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
    print(f"공통 틀 {src['version']}을 보냈습니다: 파일 {len(src['files'])}개 → {dest}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["manifest", "check", "push"])
    ap.add_argument("--dest", type=Path, help="the game's ThemeContent folder")
    ap.add_argument("--game", type=Path, help="the game project root; the folder comes from Tools/ThemeExport/game_layout.json")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.dest is None and a.game is None and a.command != "manifest":
        sys.path.insert(0, str(ROOT / "Tools" / "ThemeExport"))
        from find_game import remembered
        a.game = remembered()
    if a.dest is None and a.game is not None:
        layout = json.loads((ROOT / "Tools" / "ThemeExport" / "game_layout.json").read_text())
        a.dest = a.game / layout["themeContent"]
    if a.command == "manifest":
        manifest()
    elif a.dest is None:
        sys.exit("--dest나 --game이 필요합니다(또는 find_game.py --save로 게임 경로를 기억해 두세요)")
    elif a.command == "check":
        sys.exit(0 if check(a.dest) else 1)
    else:
        push(a.dest, a.force)


main()
