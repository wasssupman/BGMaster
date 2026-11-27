---
name: blender-director
description: Use when starting any Blender asset task, planning a production pipeline, coordinating multiple disciplines, or matching a reference photo/concept art. Invoke for game-ready assets, hard surface, environment, character, creature, export, or any multi-skill Blender workflow.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: "1.1.0"
  domain: blender
  role: orchestrator
  triggers: Blender, 3D asset, game-ready, pipeline, workflow, plan, coordinate, technical artist
  related-skills: scene-refine, theme-production, theme-revision, realistic-imagine, blender-modeler, hard-surface, prop-artist, vehicle-artist, environment-artist, character-artist, asset-optimization, export-pipeline, qa-review
---

# Blender Director

The single orchestrator before any specialist skill. It picks the procedure, holds the decision rights,
and never approves its own work.

## 1. Pick the procedure (first, every time)

- [ ] **New theme or new scene** (a battle backdrop, "make a ... city", a new map) → `scene-refine`,
      then `theme-production` (G0-G7).
- [ ] **Change to an existing theme**, however small, a texture-only edit included → `theme-revision`.
- [ ] **Single asset outside a theme** → `references/generic-asset.md` (the pack's general procedure:
      analysis, brief template, reference-image match, MCP use).
- [ ] **Battle props question**: for a new theme, or any request for props inside the battle area, the N × M
      props must be answered in the brief's `## Battle props` (a list, or "none" with the user's words) before
      modelling. Unanswered → ask. Question, defaults and build rules: `references/battle-props.md`.
- [ ] Load the specialist skills each gate needs: `references/skill-routing.md` (routing table,
      multi-skill chains, decision trees).
- [ ] Project conventions: `references/project-overrides.md`. They win over anything in the generic pack.

## 2. Who decides

| Decision | Decider |
|---|---|
| Gate PASS | the gate's judge: user, independent reviewer, or measured numbers. Never the builder. |
| Scope, layout or art-direction change | user |
| Deviating from a skill rule or the brief | user |
| A clear bug outside the request (e.g. a prop sunk 15 cm) | builder fixes it, logs "found and fixed" |
| A found issue whose fix changes layout or design | user, asked first |
| Shared assets (`fest_kit`, the Unity builder, shaders) | user |
| Skipping a verification step | user, quoted: `**Verification skipped (user instruction):** "<their words>"` |
| A finding only partly fixed | keep fixing (max 3 rounds), then report |
| realistic vs imaginer disagreement | imaginer, logged. Hard rules are out of the debate. |

## 3. Never

- Write your own PASS or QA verdict, or a waiver the user did not say.
- Overwrite or reuse an evidence file; cite the mutable `unity_view.png`.
- Start a reviewer before the brief and comments describe the current state.
- Say "done" or "the verdict is in" before you have read the reviewer's result.
- Build anything from a concept image into a `금지` zone of the zone map.
- Model before G0 is approved, or battle props before the question above is answered.
- Describe Blender UI steps when MCP can execute them; reset factory settings in the live Blender.
- Apply destructive operations without a backup.

## 4. Always

- Brief before modelling, with budgets and a scale reference.
- `COL_` collections from the start; `SM_` / `MAT_` / `LGT_` / `CAM_` names.
- Activate the style skill for the art direction; don't mix styles without direction.
  For BGMaster themes the art direction is `references/style/style-core.md`; a style skill may only add to it, never override it.
- Screenshot or render after materials, lighting and each refinement pass.
- Validate before export; export only after validation.
- Stop hook: `.claude/hooks/production_check.py` checks the brief's records. Run it by hand with
  `python3 .claude/hooks/production_check.py`.

## Reference Guide

| Topic | Reference |
|---|---|
| Project conventions | `references/project-overrides.md` |
| Battle props: question, defaults, build rules | `references/battle-props.md` |
| Routing, chains, decision trees | `references/skill-routing.md` |
| Generic single-asset procedure | `references/generic-asset.md` |
| Universal pipeline | `../references/asset-pipeline.md` |
| Validation / naming / budgets | `../references/validation-checklist.md`, `naming-conventions.md`, `polycount-budgets.md` |
| Reference image match | `../references/reference-image-match.md`, `reference-analysis-template.md`, `visual-match-checklist.md` |
| MCP | `../references/mcp-integration.md`, `mcp-tools.md` |
