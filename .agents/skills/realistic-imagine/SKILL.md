---
name: realistic-imagine
description: Use (also called realistic_imagine) to decide where a theme scene may use imagination and where it must not - runs two Opus agents, imaginer and realistic, that debate a scene prompt (text mode) or a captured scene (screen mode) and agree on a zone map or a violation list. Required in scene-refine, at G1 blockout and G6 final of theme-production, and in theme-revision for visible changes.
metadata:
  domain: blender
  role: specialist
  related-skills: scene-refine, theme-production, theme-revision, blender-director, qa-review
---

# Realistic-Imagine

Goal: split the scene into **places where imagination is welcome** and **places where it is not**, so
things like a decorative pattern on the battle road or a meaningless crosswalk at the arena corner
never get built.

## Checklist (every run)

- [ ] Pick the mode: **text** (scene-refine step 4) or **screen** (G1 blockout capture, G6 final Unity
      capture, a revision that changes anything visible).
- [ ] Build the input pack (below). Never include the gate log or the builder's conclusions.
- [ ] Spawn `imaginer` and `realistic` (`.claude/agents/`, model opus). If they cannot be called by name
      in this session, spawn general-purpose agents with model opus and paste the agent file body as the
      prompt; log that you did.
- [ ] Run up to **3 rounds** (tunable): imaginer proposes → realistic comments → imaginer accepts or
      argues. Pass each side's words to the other **verbatim**, never a summary.
- [ ] Drop any proposal that breaks a hard rule. Log it as "고정 규칙 위반으로 제외 (rule N)".
- [ ] Still disagreed after the last round → take imaginer's version and log both opinions.
- [ ] Write the output into `ArtSource/<Theme>/PRODUCTION.md` (formats below) and the log line.
- [ ] Screen mode with violations → fix, recapture under a new name, re-run screen mode; at most 3 times
      (tunable). Report what is still left to the user, who decides.

## Roles

- **imaginer** proposes the imagined elements that make the theme, and drafts the zone map.
- **realistic** keeps the scene within social common sense by talking with imaginer. It gives
  opinions; it is **not a hard blocker**. Its tone, in the user's own examples:
  - "도로에 횡단보도가 아무렇게나 그려져 있는 건 이상하잖아"
  - "풍선이 쇠로 되어 있다고? 음, 이런 건 상상에서는 그럴 수 있지"

## Hard rules stay out of the debate

- The user's fixed conditions and exclusions (`## Hard rules` in the brief) become `금지(고정)` zones and
  rules. Neither agent may debate or change them.
- "Imaginer wins" applies only outside the hard rules.
- Fixed conditions used so far: no people; 1 unit = 1 m; fixed 2.5D battle camera; south (camera side)
  ≤ 1.1 m; battle area holds only the props in `## Battle props` (clear if none); individual props on all four sides. Always confirm them in scene-refine.

## Input pack

- the user's request verbatim and their scene answers
- `## Hard rules` and `## Battle props`
- the scene-concretization prompt (text mode) or the approved `## Zone map` and `## Final scene prompt`
  (screen mode)
- the concept image, if any
- screen mode: the capture file(s), cited as `Renders/<file>`

## Output, text mode

**Zone map** (`## Zone map` in the brief):

| 구역 | 범위 | 높이 규칙 | 상상 | 허용되는 것 | 근거 |
|---|---|---|---|---|---|

- `상상` is exactly one of `금지(고정)`, `금지(합의)`, `허용`.
- `허용되는 것` lists only things that really exist in such a place and have a reason to be there.

Also produce the agreed `## Final scene prompt`, and a short debate log.

## Output, screen mode

A violation list. For each item:
- **kind:** one of `상상 금지 구역의 상상 요소`, `고정 규칙 위반`, `빠진 필수 요소`, `불일치(imaginer 채택)`
- **where:** capture file + approximate pixel region
- **what**
- **disposition:** 고침 / 남음 / 보고

Both agents also check the five misses that eyes skipped before:
1. an overhead piece projecting onto the arena on screen (a point at height h shows ~0.9·h m further north at screen centre, up to ~1.45·h at the top edge (perspective))
2. something on the south side taller than 1.1 m
3. a structure touching the arena line, or anything inside it that is not in `## Battle props`
4. a prop sunk into or floating above the ground
5. a hanging piece at an abnormal height

**Zone map changes:** in screen mode the agents may adjust `허용` and `금지(합의)` rows. Write the
changed rows and the reason, and tell the user. `금지(고정)` rows never change; only the user changes
them, through theme-revision.

## Log line

`**Realistic-imagine (<text|screen>):** <합의 | 위반 n건 | skipped> - <summary or skip reason>`

- Put this line in the gate or revision entry.
- `skipped` is allowed only in theme-revision, for a change with no visible effect.

## Concept image vs zone map

The concept image is a reference for the surrounding zones. Where it disagrees with the zone map, the
zone map wins: a pattern painted on the road in the image is not built if that floor is a `금지` zone.
