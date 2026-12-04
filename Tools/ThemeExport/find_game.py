#!/usr/bin/env python3
"""이 컴퓨터에 게임 프로젝트(dreamsquad) 저장소가 있는지 찾는다. 배포 방법을 정하는 데 쓴다(theme-deploy 스킬).

    python3 Tools/ThemeExport/find_game.py            # 찾아서 출력. 종료 코드 0 = 하나, 1 = 없음, 2 = 여럿
    python3 Tools/ThemeExport/find_game.py --save     # 찾은 것(또는 --game <루트>)을 이 컴퓨터용으로 기억

찾는 순서:
1. --game
2. 환경 변수 BGMASTER_GAME_ROOT
3. 기억해 둔 경로. Tools/ThemeExport/game_root.local.json에 있고 git에는 넣지 않는다. 컴퓨터마다 다르기 때문이다.
4. 홈 폴더 아래 4단계까지. 숨김 폴더와 Unity 캐시는 건너뛴다.

게임 저장소로 인정하는 기준: 게임의 공통 틀 사본(Tools/ThemeExport/game_layout.json의 themeContent)에 이 패키지의
MANIFEST.json이 있다.

--save 말고는 아무것도 쓰지 않는다. git은 읽기만 한다.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

BG = Path(__file__).resolve().parents[2]
LAYOUT = json.loads((BG / "Tools" / "ThemeExport" / "game_layout.json").read_text())
LOCAL = BG / "Tools" / "ThemeExport" / "game_root.local.json"
PACKAGE = "Somnia.Features.Map.ThemeContent"
SKIP = {"Library", "Temp", "Logs", "obj", "node_modules", "Applications", "Pictures", "Music", "Movies"}


def is_game(root):
    m = Path(root) / LAYOUT["themeContent"] / "MANIFEST.json"
    try:
        return json.loads(m.read_text()).get("package") == PACKAGE
    except (OSError, ValueError):
        return False


def remembered():
    """기억해 둔 게임 루트. 없거나 더는 게임 저장소가 아니면 None."""
    if LOCAL.exists():
        root = json.loads(LOCAL.read_text()).get("game")
        if root and is_game(root):
            return Path(root)
    return None


def scan(top, depth=4):
    found = []
    top = os.path.abspath(top)
    for root, dirs, _ in os.walk(top):
        level = root[len(top):].count(os.sep)
        if is_game(root):
            found.append(root)
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP] if level < depth else []
    return found


def describe(root):
    version = json.loads((Path(root) / LAYOUT["themeContent"] / "MANIFEST.json").read_text()).get("version")
    branch = subprocess.run(["git", "--no-optional-locks", "-C", root, "rev-parse", "--abbrev-ref", "HEAD"],
                            capture_output=True, text=True).stdout.strip() or "?"
    return f"{root} (공통 틀 {version}, 브랜치 {branch})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", type=Path)
    ap.add_argument("--save", action="store_true", help="찾은 경로를 이 컴퓨터용으로 기억")
    ap.add_argument("--search-root", default=os.path.expanduser("~"), help="찾을 위치(기본: 홈 폴더)")
    a = ap.parse_args()

    candidates, source = [], None
    saved = json.loads(LOCAL.read_text()).get("game") if LOCAL.exists() else None
    for src, value in (("--game", a.game), ("BGMASTER_GAME_ROOT", os.environ.get("BGMASTER_GAME_ROOT")),
                       ("기억해 둔 경로", saved)):
        if value:
            if is_game(value):
                candidates, source = [str(Path(value).resolve())], src
                break
            print(f"참고: {src}의 {value}는 게임 저장소가 아닙니다")
    if not candidates:
        candidates, source = scan(a.search_root), "홈 폴더 검색"

    if len(candidates) == 1:
        print(f"게임 프로젝트 있음({source}): {describe(candidates[0])}")
        print("배포 방법 1: 이 컴퓨터에서 끝까지 배포할 수 있습니다.")
        if a.save:
            LOCAL.write_text(json.dumps({"game": candidates[0]}, indent=1) + "\n")
            print(f"{LOCAL.relative_to(BG)}에 기억했습니다")
        return 0
    if not candidates:
        print("이 컴퓨터에는 게임 프로젝트가 없습니다. 배포 방법 2를 따릅니다.")
        print("- 여기서는 게임용 빌드, 캡처, 커밋, 푸시까지 합니다.")
        print("- 배포는 게임 프로젝트 세션과 연결되어야 합니다. 게임 프로젝트가 있는 개발자 컴퓨터에서 받아서 배포합니다.")
        return 1
    print("게임 저장소가 여러 개입니다. 어느 것을 쓸지 사용자에게 묻고 --game <루트> --save로 기억하세요.")
    for c in candidates:
        print("  " + describe(c))
    return 2


if __name__ == "__main__":
    sys.exit(main())
