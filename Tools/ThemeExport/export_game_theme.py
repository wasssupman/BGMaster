#!/usr/bin/env python3
"""BGMaster 게임용 테마를 게임 프로젝트로 그대로 내보낸다 (docs/theme-staging.md, theme-deploy 스킬).

    python3 Tools/ThemeExport/export_game_theme.py SkyIsland [--game <게임 루트>] [--rev <커밋>] [--dry-run]
                                                   [--overwrite-uncommitted] [--overwrite-game-edits] [--allow-older]

무엇을 읽는가
  * 보내는 파일은 작업 폴더가 아니라 BGMaster 커밋(--rev, 기본 HEAD)에서 읽는다. 그래서 보내는 것은 언제나 커밋
    하나와 정확히 같다. 작업 폴더의 커밋 안 된 변경은 보내지 않고 경고만 한다.
  * 목록은 그 커밋의 Assets/Art/<테마>/Game/EXPORT.json(테마의 게임용 빌드가 쓴다)이고, 게임 쪽 경로는
    Tools/ThemeExport/game_layout.json 한 곳에 있다. --game을 빼면 find_game.py --save로 기억해 둔 경로를 쓴다.

거부하는 경우
  * 원본이나 .meta가 그 커밋에 없을 때.
  * 내보낼 GUID를 게임의 다른 곳이 이미 쓸 때.
  * 게임 폴더에 THEME_MANIFEST.json이 없을 때. 그 폴더는 게임이 직접 만든 테마다.
  * 게임 쪽 테마 폴더에 커밋 안 된 변경이 있을 때. 조율 세션이 정하면 --overwrite-uncommitted를 쓴다.
  * 게임 쪽 테마 폴더가 지난 THEME_MANIFEST와 다를 때. 누가 게임에서 파일이나 .meta를 고친 것이다.
    조율 세션이 정하면 --overwrite-game-edits를 쓴다.
  * 게임에 있는 테마의 커밋이 보내려는 커밋의 조상이 아닐 때. 옛 커밋으로 새 테마를 덮는 경우다.
    되돌리기로 정했을 때만 --allow-older를 쓴다.
    이력 재작성 전의 해시는 docs/history-rewrite-*.md 대응표로 찾는다.
  * 게임의 공통 틀(ThemeContent)이 major.minor가 다를 때.

무엇을 쓰는가
  * 게임의 테마 폴더를 통째로 바꾼다(테마에 없는 옛 파일은 지운다). 파일과 .meta는 원본 GUID 그대로이고,
    하위 폴더의 .meta도 원본에서 가져온다.
  * THEME_MANIFEST.json에 다음을 적는다:
    - theme, themeContent
    - bgmaster / bgmasterCommit: 보내는 파일을 마지막으로 바꾼 BGMaster 커밋. HEAD가 아니다. 그래서 내용이 같으면
      기록도 같고, 빈 게임 커밋이 생기지 않는다.
    - files(파일 해시), metaFiles(.meta 해시)
    - composition: EXPORT.json에 구도 객체가 있는 테마(아이소)만. 게임 맵툴(dreamsquad MapThemeComposition)이 읽어
      맵의 배치·전투·결과 샷을 맞추고 허용 범위를 검사한다. 없으면 게임은 스탠다드로 본다.
      모양(게임 세션과 합의, 2026-12-11): {"id", "version", "shot": {pitch, yaw, fov, framingFov, margin,
      verticalMargin, screenY, screenX}, "pitchTolerance", "yawTolerance"}. 보드 크기는 넣지 않는다(게임의 MapTheme).
    - shadowDistance: EXPORT.json에 그림자 거리가 있는 테마만(m, 0보다 큰 숫자; 아이소 테마). 출처는 장면 카메라의
      값(ThemeShadowDistance, 승인 화면이 그린 거리). 최상위에 둔다(composition 밖). 게임 맵툴이 맵의 기본값으로
      채우고, 맵이 다르면 표시한다(게임 세션과 합의, 2026-12-12). 없으면 선언 없음 = 게임 URP 기본.
  * 같은 입력이면 같은 바이트가 나온다.

--dry-run은 쓰지 않고 다음을 보여 준다: 새로·바뀜·그대로·지워짐, THEME_MANIFEST 변화, 경고.
어느 프로젝트에서도 git을 바꾸지 않는다(게임 쪽은 잠금 없이 읽기만 한다). 커밋은 게임 세션이 한다.
"""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

BG = Path(__file__).resolve().parents[2]
LAYOUT = json.loads((BG / "Tools" / "ThemeExport" / "game_layout.json").read_text())
MANIFEST = "THEME_MANIFEST.json"


def git(*args, repo=BG, check=False):
    r = subprocess.run(["git", "--no-optional-locks", "-C", str(repo), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


class Rev:
    """BGMaster 커밋 하나의 파일을 읽는다(git cat-file --batch)."""

    def __init__(self, rev):
        self.sha = git("rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}").stdout.strip()
        if not self.sha:
            sys.exit(f"커밋을 찾을 수 없습니다: {rev}")
        self.proc = subprocess.Popen(["git", "-C", str(BG), "cat-file", "--batch"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE)
        self.cache = {}

    def read(self, path):
        if path not in self.cache:
            self.proc.stdin.write(f"{self.sha}:{path}\n".encode())
            self.proc.stdin.flush()
            header = self.proc.stdout.readline().decode().split()
            if len(header) < 3 or header[1] != "blob":
                self.cache[path] = None
            else:
                data = self.proc.stdout.read(int(header[2]))
                self.proc.stdout.read(1)
                self.cache[path] = data
        return self.cache[path]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def guid(meta_bytes):
    m = re.search(rb"^guid: (\w+)", meta_bytes or b"", re.M)
    return m.group(1).decode() if m else None


COMPOSITION_SHOT = ("pitch", "yaw", "fov", "framingFov", "margin", "verticalMargin", "screenY", "screenX")


def composition_problem(c):
    """EXPORT.json의 구도 객체가 합의한 모양인가. 값의 범위는 게임 맵툴이 다시 본다."""
    if not isinstance(c, dict):
        return "composition이 객체가 아닙니다"
    extra = set(c) - {"id", "version", "shot", "pitchTolerance", "yawTolerance"}
    if extra:
        return f"composition에 합의하지 않은 키가 있습니다: {sorted(extra)}"
    if not isinstance(c.get("id"), str) or not c["id"] or c["id"] == "standard":
        return "composition.id가 비었거나 standard입니다"
    if not isinstance(c.get("version"), int) or c["version"] < 1:
        return "composition.version은 1 이상의 정수여야 합니다"
    shot = c.get("shot")
    if not isinstance(shot, dict) or set(shot) != set(COMPOSITION_SHOT):
        return f"composition.shot의 키가 {list(COMPOSITION_SHOT)}가 아닙니다"
    if not all(isinstance(shot[k], (int, float)) for k in COMPOSITION_SHOT):
        return "composition.shot의 값이 숫자가 아닙니다"
    if shot["screenX"] != 0.5:
        return "composition.shot.screenX는 .5만 됩니다(게임 맵 샷은 화면 가로 가운데만 씀)"
    for k in ("pitchTolerance", "yawTolerance"):
        if not isinstance(c.get(k), (int, float)) or c[k] < 0:
            return f"composition.{k}는 0 이상의 숫자여야 합니다"
    return None


def rewrite_map():
    """이력 재작성 대응표(docs/history-rewrite-*.md): 옛 짧은 해시 → 새 짧은 해시."""
    out = {}
    for doc in (BG / "docs").glob("history-rewrite-*.md"):
        for old, new in re.findall(r"\| `([0-9a-f]{7})` \| `([0-9a-f]{7})` \|", doc.read_text()):
            out[old] = new
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme")
    ap.add_argument("--game", type=Path, help="게임 루트. 빼면 find_game.py --save로 기억해 둔 경로")
    ap.add_argument("--rev", default="HEAD", help="보낼 BGMaster 커밋(기본 HEAD)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--overwrite-uncommitted", action="store_true", help="게임 쪽 미커밋 변경을 덮어씀(조율 세션이 정할 때만)")
    ap.add_argument("--overwrite-game-edits", action="store_true", help="게임에서 고쳐 커밋한 것을 덮어씀(조율 세션이 정할 때만)")
    ap.add_argument("--allow-older", action="store_true", help="게임에 있는 것보다 옛 커밋을 보냄(되돌리기로 정했을 때만)")
    a = ap.parse_args()
    if a.game is None:
        sys.path.insert(0, str(Path(__file__).parent))
        from find_game import remembered
        a.game = remembered()
        if a.game is None:
            sys.exit("--game이 없고 기억해 둔 게임 경로도 없습니다. 먼저 python3 Tools/ThemeExport/find_game.py --save")
    game = a.game.resolve()
    rev = Rev(a.rev)
    export_path = f"Assets/Art/{a.theme}/Game/EXPORT.json"
    export_bytes = rev.read(export_path)
    if export_bytes is None:
        sys.exit(f"커밋 {rev.sha[:7]}에 {export_path}가 없습니다(게임용 빌드를 커밋하세요)")
    export = json.loads(export_bytes)
    art = game / LAYOUT["themeArt"].format(theme=a.theme)
    prefab = game / LAYOUT["themePrefab"].format(theme=a.theme)
    platform = game / LAYOUT["themeContent"]
    problems, warnings = [], []

    # 1. 원본: 커밋에서 읽는다. plan = (원본 경로, 게임 경로, 바이트, .meta 바이트)
    plan = []
    for f in export["files"]:
        data, meta = rev.read(f["source"]), rev.read(f["source"] + ".meta")
        if data is None or meta is None:
            problems.append(f"커밋 {rev.sha[:7]}에 원본이나 .meta가 없습니다: {f['source']}")
            continue
        plan.append((f["source"], prefab if f["role"] == "prefab" else art / f["path"], data, meta))
    # 하위 폴더 .meta도 원본 폴더의 것을 쓴다(폴더 GUID 유지)
    folder_metas = {}
    for src, dst, _, _ in plan:
        sd, dd = Path(src).parent, dst.parent
        while dd != art and art in dd.parents:
            m = rev.read(f"{sd.as_posix()}.meta")
            if m is not None:
                folder_metas[Path(str(dd) + ".meta")] = (f"{sd.as_posix()}.meta", m)
            sd, dd = sd.parent, dd.parent

    # 2. GUID: 내보낼 GUID는 게임에서 내보낼 자리(또는 바뀔 폴더 안)에만 있어야 한다
    replaced = {p.resolve() for p in art.rglob("*.meta")} if art.exists() else set()
    if prefab.exists():
        replaced.add(Path(str(prefab) + ".meta").resolve())
    wanted = {guid(meta): dst for _, dst, _, meta in plan}
    for meta in (game / "Assets").rglob("*.meta"):
        g = guid(meta.read_bytes())
        if g in wanted and meta.resolve() not in replaced and meta.resolve() != Path(str(wanted[g]) + ".meta").resolve():
            problems.append(f"{wanted[g].relative_to(game)}의 GUID {g}를 게임의 {meta.relative_to(game)}가 이미 씁니다")

    # 3. 게임 쪽 폴더: 게임 소유인가, 커밋 안 된 변경, 지난 기록과 다른 수정
    old_manifest = json.loads((art / MANIFEST).read_text()) if (art / MANIFEST).exists() else None
    if art.exists() and any(p.is_file() for p in art.rglob("*")) and old_manifest is None:
        problems.append(f"게임의 {art.relative_to(game)}에 {MANIFEST}이 없습니다. BGMaster에서 보낸 테마가 아니라 "
                        f"게임이 직접 만든 테마입니다(다른 테마 키를 쓰거나 조율 세션에 물으세요)")
    rel_art = str(art.relative_to(game))
    game_dirty = git("status", "--porcelain", "--", rel_art, rel_art + ".meta", repo=game).stdout.rstrip()
    game_edits = []
    if old_manifest is not None:
        recorded = dict(old_manifest.get("files", {}))
        has_meta = "metaFiles" in old_manifest
        recorded.update(old_manifest.get("metaFiles", {}))
        for rel, h in recorded.items():
            p = game / rel
            if not p.exists():
                game_edits.append(f"지워짐 {rel}")
            elif sha(p.read_bytes()) != h:
                game_edits.append(f"바뀜 {rel}")
        for p in sorted(art.rglob("*")):
            rel = str(p.relative_to(game))
            if p.is_file() and not p.name.startswith(MANIFEST) and rel not in recorded and (has_meta or p.suffix != ".meta"):
                game_edits.append(f"추가됨 {rel}")
        if game_edits and not a.overwrite_game_edits:
            problems.append("게임 쪽 테마 폴더가 지난 THEME_MANIFEST와 다릅니다(게임에서 고친 것으로 보임). "
                            "조율 세션에 물으세요. 덮어쓰기로 정했으면 --overwrite-game-edits")

    # 4. 공통 틀 버전(보내는 커밋의 MANIFEST와 게임 사본)
    src_platform = json.loads(rev.read("Assets/Art/Themes/ThemeContent/MANIFEST.json"))
    if not (platform / "MANIFEST.json").exists():
        problems.append(f"게임의 {platform.relative_to(game)}에 공통 틀이 없습니다(먼저 공통 틀을 보내세요)")
    else:
        game_version = json.loads((platform / "MANIFEST.json").read_text())["version"]
        if game_version.split(".")[:2] != src_platform["version"].split(".")[:2]:
            problems.append(f"게임의 공통 틀은 {game_version}, 보내는 커밋은 {src_platform['version']}입니다(먼저 공통 틀을 맞추세요)")
        elif game_version != src_platform["version"]:
            warnings.append(f"공통 틀 패치 버전이 다릅니다(게임 {game_version}, 보내는 커밋 {src_platform['version']})")

    # 5. 출처: 보내는 파일을 마지막으로 바꾼 커밋
    sources = sorted({export_path} | {s for s, _, _, _ in plan} | {s + ".meta" for s, _, _, _ in plan}
                     | {s for s, _ in folder_metas.values()})
    source = git("log", "-1", "--format=%H", rev.sha, "--", *sources, check=True).stdout.strip() or rev.sha
    if not git("branch", "-r", "--contains", source).stdout.strip():
        warnings.append(f"기록할 커밋 {source[:7]}이 원격 브랜치에 없습니다(푸시 전). 다른 사람이 이 커밋을 받을 수 없습니다")
    drift = git("status", "--porcelain", "--", *sources, *export.get("inputs", [])).stdout.rstrip()
    if drift:
        warnings.append(f"작업 폴더의 커밋 안 된 변경은 보내지 않습니다(커밋 {rev.sha[:7]}에서 읽음):\n    "
                        + "\n    ".join(drift.splitlines()))

    # 6. 옛 커밋으로 덮기 방지
    if old_manifest is not None:
        prev = (old_manifest.get("bgmasterCommit") or old_manifest.get("bgmaster", "")).split(" ")[0]
        found = git("rev-parse", "--verify", "--quiet", f"{prev}^{{commit}}").stdout.strip() if prev else ""
        if prev and not found and prev[:7] in rewrite_map():
            mapped = rewrite_map()[prev[:7]]
            warnings.append(f"게임의 기록 {prev[:7]}은 이력 재작성 전 해시입니다. 새 해시 {mapped}로 봅니다")
            found = git("rev-parse", "--verify", "--quiet", f"{mapped}^{{commit}}").stdout.strip()
        if not found:
            warnings.append(f"게임의 기록 {prev[:7] or '(없음)'}을 이 저장소에서 찾을 수 없어 순서를 확인하지 못했습니다")
        elif found != source and git("merge-base", "--is-ancestor", found, source).returncode != 0:
            if not a.allow_older:
                problems.append(f"게임에 있는 테마({found[:7]})가 보내려는 커밋({source[:7]})의 조상이 아닙니다. 더 새 커밋이거나 "
                                f"다른 갈래입니다. BGMaster를 pull했는지 보세요. 되돌리기로 정했으면 --allow-older")

    # 7. 구도(아이소 등): EXPORT.json의 구도 객체를 THEME_MANIFEST로 옮긴다. 없으면 적지 않는다(스탠다드)
    composition = export.get("composition")
    if composition is not None:
        problem = composition_problem(composition)
        if problem:
            problems.append(f"{export_path}: {problem}")

    # 7b. 그림자 거리(아이소 등): 장면 카메라의 값. 숫자이고 0보다 커야 한다. 없으면 적지 않는다(선언 없음)
    shadow = export.get("shadowDistance")
    if shadow is not None and (isinstance(shadow, bool) or not isinstance(shadow, (int, float))
                               or not math.isfinite(shadow) or shadow <= 0):
        problems.append(f"{export_path}: shadowDistance는 0보다 큰 숫자여야 합니다({shadow!r})")

    manifest = {"theme": a.theme, "bgmaster": source[:7], "bgmasterCommit": source,
                "themeContent": src_platform["version"],
                "files": {str(d.relative_to(game)): sha(data) for _, d, data, _ in plan},
                "metaFiles": {**{str(d.relative_to(game)) + ".meta": sha(meta) for _, d, _, meta in plan},
                              **{str(p.relative_to(game)): sha(m) for p, (_, m) in sorted(folder_metas.items())}}}
    if composition is not None:
        # Unity의 JsonUtility는 float를 0.9599999785423279처럼 적는다. 같은 float로 읽히는 짧은 값(유효 숫자 6자리)으로
        def short(v):
            return {k: short(x) for k, x in v.items()} if isinstance(v, dict) else (
                float(f"{v:.6g}") if isinstance(v, float) else v)
        manifest["composition"] = short(composition)
    if shadow is not None and not problems:
        manifest["shadowDistance"] = float(f"{shadow:.6g}")
    manifest_text = json.dumps(manifest, indent=1) + "\n"

    print(f"{a.theme}: 파일 {len(plan)}개 → {art.relative_to(game)}; 공통 틀 {src_platform['version']}; "
          f"읽는 커밋 {rev.sha[:7]}, 기록할 커밋 {source[:7]}")
    if composition is not None and isinstance(composition, dict) and isinstance(composition.get("shot"), dict):
        s = composition["shot"]
        print(f"구도: {composition.get('id')} v{composition.get('version')} (내려다보는 각 {s.get('pitch')}°, "
              f"수평 회전 {s.get('yaw')}°, 렌즈 {s.get('fov')}°; 허용 ±{composition.get('pitchTolerance')}° / "
              f"±{composition.get('yawTolerance')}°) → {MANIFEST}")
    if "shadowDistance" in manifest:
        print(f"그림자 거리: {manifest['shadowDistance']:g} m(장면 카메라, 맵툴 기본값) → {MANIFEST}")
    for w in warnings:
        print("경고: " + w)
    if game_dirty:
        print("게임 쪽 테마 폴더에 커밋 안 된 변경:\n  " + "\n  ".join(game_dirty.splitlines()))
    if game_edits:
        print("게임 쪽 테마 폴더가 지난 기록과 다른 곳:\n  " + "\n  ".join(game_edits))
    if problems:
        print("거부:\n  " + "\n  ".join(problems))
        sys.exit(1)

    if a.dry_run:
        old = {p.resolve() for p in art.rglob("*") if p.is_file() and p.suffix != ".meta" and not p.name.startswith(MANIFEST)} if art.exists() else set()
        new, changed, same = [], [], []
        for _, d, data, meta in plan:
            dm = Path(str(d) + ".meta")
            if not d.exists():
                new.append(str(d.relative_to(game)))
            elif d.read_bytes() == data and dm.exists() and dm.read_bytes() == meta:
                same.append(str(d.relative_to(game)))
            else:
                changed.append(str(d.relative_to(game)) + ("" if d.read_bytes() != data else " (.meta만)"))
        removed = sorted(str(p.relative_to(game)) for p in old - {d.resolve() for _, d, _, _ in plan})
        print(f"미리보기: 새로 {len(new)}, 바뀜 {len(changed)}, 그대로 {len(same)}, 지워짐 {len(removed)}")
        before = (art / MANIFEST).read_text() if (art / MANIFEST).exists() else None
        if before == manifest_text:
            print(f"  {MANIFEST}: 같음")
        else:
            was = old_manifest.get("bgmaster") if old_manifest else None
            extra = "" if (old_manifest or {}).get("metaFiles") else " (+ .meta 해시를 처음 기록)"
            print(f"  {MANIFEST}: bgmaster {was} → {manifest['bgmaster']}{extra}")
            if (old_manifest or {}).get("shadowDistance") != manifest.get("shadowDistance"):
                print(f"  {MANIFEST}: shadowDistance {(old_manifest or {}).get('shadowDistance', '(없음)')} → "
                      f"{manifest.get('shadowDistance', '(없음)')}")
        for label, items in (("새로", new), ("바뀜", changed), ("지워짐", removed)):
            for i in items:
                print(f"  {label}: {i}")
        return
    if game_dirty and not a.overwrite_uncommitted:
        print("거부: 게임 쪽 테마 폴더에 커밋 안 된 변경이 있습니다(위). 조율 세션에 물으세요. "
              "--overwrite-uncommitted를 주면 덮어씁니다.")
        sys.exit(1)

    # 8. 테마 폴더를 통째로 바꾼다. 남는 하위 폴더의 .meta는 지우지 않는다(새로 생기면 GUID가 바뀐다)
    keep_dirs = {d.parent for _, d, _, _ in plan}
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
    for _, d, data, meta in plan:
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_bytes(data)
        Path(str(d) + ".meta").write_bytes(meta)
    for p, (_, m) in folder_metas.items():
        p.write_bytes(m)
    (art / MANIFEST).write_text(manifest_text)
    g = hashlib.md5(f"BGMaster/{a.theme}/THEME_MANIFEST".encode()).hexdigest()
    (art / (MANIFEST + ".meta")).write_text(f"fileFormatVersion: 2\nguid: {g}\nTextScriptImporter:\n  externalObjects: {{}}\n"
                                            "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    print(f"커밋 {rev.sha[:7]}의 파일 {len(plan)}개와 그 .meta, 하위 폴더 .meta {len(folder_metas)}개를 보냈습니다")


main()
