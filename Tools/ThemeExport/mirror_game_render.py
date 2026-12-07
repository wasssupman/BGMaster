#!/usr/bin/env python3
"""Copy the game's URP settings into BGMaster for the game captures (ThemeStageKit.GameRendering).

The game captures of a theme render with the game's pipeline asset and renderer (Forward, no renderer features, one
shadow cascade, ...), not with BGMaster's (Forward+, SSAO, four soft cascades, a pipeline post profile). This copies
the files listed under "renderPipeline" in game_layout.json, with their .meta (same GUIDs, so the pipeline asset finds
its renderer), into Assets/Settings/GameMirror. Run it again when the game changes those settings. It never runs git.

    python3 Tools/ThemeExport/mirror_game_render.py [--game <game project root>]
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "Assets" / "Settings" / "GameMirror"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", type=Path, help="the game project root (default: the one find_game.py remembered)")
    a = ap.parse_args()
    if a.game is None:
        sys.path.insert(0, str(Path(__file__).parent))
        from find_game import remembered
        a.game = remembered()
    if a.game is None:
        sys.exit("--game가 필요합니다(또는 find_game.py --save로 게임 경로를 기억해 두세요)")
    layout = json.loads((Path(__file__).parent / "game_layout.json").read_text())
    DEST.mkdir(parents=True, exist_ok=True)
    for rel in layout["renderPipeline"]:
        for name in (rel, rel + ".meta"):
            src = a.game / name
            if not src.exists():
                sys.exit(f"게임에 {name}이 없습니다")
            shutil.copy2(src, DEST / Path(name).name)
    print(f"게임 렌더 설정 {len(layout['renderPipeline'])}개를 복사했습니다 → {DEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
