#!/usr/bin/env python3
"""UserPromptSubmit hook: point Claude at the right procedure (CLAUDE.md section 1). It only adds context; it never
blocks.

* A deploy request (a theme going to the game, dreamsquad) -> `theme-deploy`. Checked first; when it hits, the
  new-theme reminder is not added (a deploy prompt often also says 테마 / 맵 / 제작).
* A new theme / new scene request -> `scene-refine` (or `theme-revision` for a change to an existing theme).

Input: the hook JSON on stdin (`prompt`). Output: hookSpecificOutput.additionalContext, or nothing.
The word lists are tunable defaults.
"""
import json, sys

NOT_HUMAN = ("<task-notification", "<teammate-message", "<cross-session-message", "<agent-message", "<system-reminder")

# Deploy: a strong word alone, or a transfer word together with a game word, unless the prompt is about
# Blender / FBX (those exports and imports stay inside BGMaster).
DEPLOY_STRONG = ["배포", "deploy", "dreamsquad", "드림스쿼드", "게임에 넣", "게임에 올리", "게임에 올려", "게임에 반영",
                 "게임에도 넣", "게임에도 올리", "게임에도 올려", "게임에도 반영", "게임으로 옮", "게임으로 보내",
                 "export_game_theme", "sync_theme_content", "find_game"]
DEPLOY_TRANSFER = ["임포트", "익스포트", "내보내", "내보낸", "들여오", "들여온", "import", "export", "sync", "동기화"]
DEPLOY_GAME = ["게임", "메인 프로젝트", "메인프로젝트", "클라이언트", "game", "themecontent", "공통 틀"]
DEPLOY_NOT = ["fbx", "blender", "블렌더", "glb", "gltf", ".obj"]

PLACE = ["테마", "장면", "씬", "맵", "배경", "전장", "스테이지", "도시", "거리", "마을", "던전", "느낌",
         "theme", "scene", "map", "backdrop", "stage", "level", "arena"]
MAKE = ["만들", "제작", "생성", "구현", "추가", "새로", "새 ", "make", "create", "build", "new"]

DEPLOY_REMINDER = ("This prompt may be about deploying a theme to the game project (dreamsquad) or changing the shared "
                   "ThemeContent platform. If it is, follow the `theme-deploy` skill: game build, game-camera captures "
                   "the user looks at, BGMaster commit, the coordinator's \"진행\", export, handoff. The dreamsquad git "
                   "and map connection belong to its coordinator session. Blender FBX exports and Unity imports "
                   "inside BGMaster are not deploys. If it also asks for a new theme, that starts with `scene-refine`; a "
                   "change to the theme itself comes first through `theme-revision`. "
                   "See CLAUDE.md.")
SCENE_REMINDER = ("This prompt may be a new theme or new scene request. If it is, start with the `scene-refine` skill "
                  "(one batch of questions incl. the battle-area size and the map composition (Standard or Iso), "
                  "the world plan with its structure, a grey "
                  "structure blockout rendered through the battle camera, a Codex concept painted over it, one "
                  "approval) before any asset modelling, then `theme-production` (draft, the user looks, polish). If "
                  "it changes an existing theme, use `theme-revision` instead. See CLAUDE.md.")


def has(text, words):
    return any(w in text for w in words)


def classify(prompt):
    low = prompt.lower()
    if has(low, DEPLOY_STRONG) or (has(low, DEPLOY_TRANSFER) and has(low, DEPLOY_GAME) and not has(low, DEPLOY_NOT)):
        return "deploy"
    if has(low, PLACE) and has(low, MAKE):
        return "scene"
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    prompt = data.get("prompt") if isinstance(data, dict) else None
    if not isinstance(prompt, str):
        return 0
    prompt = prompt.strip()
    if not prompt or prompt.startswith(NOT_HUMAN):
        return 0
    kind = classify(prompt)
    if kind:
        text = DEPLOY_REMINDER if kind == "deploy" else SCENE_REMINDER
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
