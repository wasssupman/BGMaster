#!/usr/bin/env python3
"""UserPromptSubmit hook: when a prompt looks like a new theme / new scene request, remind Claude to start with
scene-refine (or theme-revision for a change to an existing theme). It only adds context; it never blocks.

Input: the hook JSON on stdin (`prompt`). Output: hookSpecificOutput.additionalContext, or nothing.
The word lists are tunable defaults: a hit needs a place/scene word AND a making word.
"""
import json, re, sys

PLACE = ["테마", "장면", "씬", "맵", "배경", "전장", "스테이지", "도시", "거리", "마을", "던전", "느낌",
         "theme", "scene", "map", "backdrop", "stage", "level", "arena"]
MAKE = ["만들", "제작", "생성", "구현", "추가", "새로", "새 ", "make", "create", "build", "new"]
NOT_HUMAN = ("<task-notification", "<teammate-message", "<cross-session-message", "<system-reminder")

REMINDER = ("This prompt may be a new theme or new scene request. If it is, start with the `scene-refine` skill "
            "(one batch of questions incl. the battle-area size, the world plan with its structure, a grey structure "
            "blockout rendered through the battle camera, a Codex concept painted over it, one approval) before any "
            "asset modelling, then `theme-production` (draft, the user looks, polish). If it "
            "changes an existing theme, use `theme-revision` instead. See CLAUDE.md.")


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
    low = prompt.lower()
    if any(w in low for w in PLACE) and any(w in low for w in MAKE):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": REMINDER}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
