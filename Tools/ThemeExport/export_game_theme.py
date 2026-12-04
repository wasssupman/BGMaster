#!/usr/bin/env python3
"""Export a BGMaster game theme to the game project as it is (docs/theme-staging.md).

    python3 Tools/ThemeExport/export_game_theme.py SkyIsland --game /path/to/dreamsquad [--dry-run] [--overwrite-uncommitted]

Reads Assets/Art/<Theme>/Game/EXPORT.json (written by the theme's game build, e.g. SkyIslandGame.Build) and the game's
folder layout from Tools/ThemeExport/game_layout.json (the one file that knows the game's paths). Then:
  * checks every source file and its .meta, and that no exported GUID already lives elsewhere in the game;
  * refuses a game folder that the game owns (it exists, has files and no THEME_MANIFEST.json);
  * reads (never changes) the game's git state of the theme folder and refuses to overwrite uncommitted game
    changes there unless --overwrite-uncommitted (the coordinator decides);
  * checks the game's ThemeContent copy is the version this theme was built against (same MANIFEST);
  * replaces the theme's art folder in the game as a whole (old files the theme no longer has are removed) and writes
    the theme prefab with its .meta (same GUIDs as in BGMaster);
  * writes THEME_MANIFEST.json (+ .meta) in the art folder: theme, BGMaster commit, platform version, file hashes.
    The commit is marked "+ uncommitted changes" when any of these has uncommitted changes in BGMaster: the theme
    folder, the exported sources, the platform (Assets/Art/Themes/ThemeContent), the kit (ThemeStageKit.cs), and the
    build inputs the builder lists in EXPORT.json "inputs" (its ArtSource scripts, .blend, FBX, scenes).
--dry-run prints what would be new, changed, unchanged and removed in the game, and the commit it would record.
It never changes git in either project; the game's coordinator reviews and commits.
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
    ap.add_argument("--game", type=Path, help="게임 루트. 빼면 find_game.py --save로 기억해 둔 경로")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--overwrite-uncommitted", action="store_true",
                    help="replace the theme folder even if the game has uncommitted changes there (coordinator's call)")
    a = ap.parse_args()
    if a.game is None:
        sys.path.insert(0, str(Path(__file__).parent))
        from find_game import remembered
        a.game = remembered()
        if a.game is None:
            sys.exit("--game이 없고 기억해 둔 게임 경로도 없습니다. 먼저 python3 Tools/ThemeExport/find_game.py --save")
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
            problems.append(f"원본이나 .meta가 없습니다: {f['source']}")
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
            problems.append(f"{wanted[g].relative_to(game)}의 GUID {g}를 게임의 {meta.relative_to(game)}가 이미 씁니다")

    # 2b. a folder the game owns (no THEME_MANIFEST.json) is never replaced
    if art.exists() and any(p.is_file() for p in art.rglob("*")) and not (art / "THEME_MANIFEST.json").exists():
        problems.append(f"게임의 {art.relative_to(game)}에 THEME_MANIFEST.json이 없습니다. BGMaster에서 보낸 테마가 아니라 "
                        f"게임이 직접 만든 테마입니다(다른 테마 키를 쓰거나 조율 세션에 물으세요)")

    # 2c. uncommitted game changes in what would be replaced (read-only git)
    rel_art = str(art.relative_to(game))
    game_dirty = subprocess.run(["git", "--no-optional-locks", "-C", str(game), "status", "--porcelain", "--", rel_art, rel_art + ".meta"],
                                capture_output=True, text=True).stdout.rstrip()

    # 3. platform version
    src_manifest = json.loads((BG / "Assets" / "Art" / "Themes" / "ThemeContent" / "MANIFEST.json").read_text())
    game_manifest = platform / "MANIFEST.json"
    if not game_manifest.exists():
        problems.append(f"게임의 {platform.relative_to(game)}에 공통 틀이 없습니다(먼저 공통 틀을 보내세요)")
    else:
        game_version = json.loads(game_manifest.read_text())["version"]
        if game_version.split(".")[:2] != src_manifest["version"].split(".")[:2]:
            problems.append(f"게임의 공통 틀은 {game_version}, BGMaster는 {src_manifest['version']}입니다(먼저 공통 틀을 맞추세요)")
        elif game_version != src_manifest["version"]:
            print(f"참고: 공통 틀 패치 버전이 다릅니다(게임 {game_version}, BGMaster {src_manifest['version']})")

    if problems:
        print("거부:\n  " + "\n  ".join(problems))
        sys.exit(1)

    commit = subprocess.run(["git", "-C", str(BG), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    watched = sorted({f"Assets/Art/{a.theme}", "Assets/Art/Themes/ThemeContent", "Assets/Art/Themes/Editor/ThemeStageKit.cs"}
                     | {f["source"] for f in export["files"]} | set(export.get("platform", [])) | set(export.get("inputs", [])))
    dirty = subprocess.run(["git", "-C", str(BG), "status", "--porcelain", "--", *watched], capture_output=True, text=True).stdout.strip()
    manifest = {"theme": a.theme, "bgmaster": commit + (" + uncommitted changes" if dirty else ""),
                "themeContent": src_manifest["version"],
                "files": {str(d.relative_to(game)): sha(s) for s, d in plan}}
    print(f"{a.theme}: 파일 {len(plan)}개 → {art.relative_to(game)}, 프리팹 {prefab.relative_to(game)}; 공통 틀 {src_manifest['version']}")
    print(f"기록할 BGMaster 커밋: {manifest['bgmaster']}")
    if dirty:
        print("BGMaster에서 커밋 안 된 파일:\n  " + "\n  ".join(dirty.splitlines()))
    if game_dirty:
        print("게임 쪽 테마 폴더에 커밋 안 된 변경:\n  " + "\n  ".join(game_dirty.splitlines()))
    if a.dry_run:
        old = {p.resolve() for p in art.rglob("*") if p.is_file() and p.suffix != ".meta" and p.name != "THEME_MANIFEST.json"} if art.exists() else set()
        new, changed, same = [], [], []
        for s_, d in plan:
            sm, dm = Path(str(s_) + ".meta"), Path(str(d) + ".meta")
            if not d.exists():
                new.append(str(d.relative_to(game)))
            elif sha(d) == sha(s_) and dm.exists() and sha(dm) == sha(sm):
                same.append(str(d.relative_to(game)))
            else:
                changed.append(str(d.relative_to(game)) + ("" if sha(d) != sha(s_) else " (.meta만)"))
        removed = sorted(str(p.relative_to(game.resolve())) for p in old - {d.resolve() for _, d in plan})
        print(f"미리보기: 새로 {len(new)}, 바뀜 {len(changed)}, 그대로 {len(same)}, 지워짐 {len(removed)}")
        tm = art / "THEME_MANIFEST.json"
        before = json.loads(tm.read_text()).get("bgmaster") if tm.exists() else None
        print(f"  THEME_MANIFEST.json: bgmaster {before} → {manifest['bgmaster']}"
              + ("" if before != manifest["bgmaster"] else " (같음)"))
        for label, items in (("새로", new), ("바뀜", changed), ("지워짐", removed)):
            for i in items:
                print(f"  {label}: {i}")
        return
    if game_dirty and not a.overwrite_uncommitted:
        print("거부: 게임 쪽 테마 폴더에 커밋 안 된 변경이 있습니다(위). 조율 세션에 물으세요. "
              "--overwrite-uncommitted를 주면 덮어씁니다.")
        sys.exit(1)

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
    print(f"파일 {len(plan)}개와 그 .meta, 하위 폴더 .meta를 원본에서 보냈습니다")


main()
