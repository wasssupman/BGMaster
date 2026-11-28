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
  related-skills: scene-refine, theme-production, theme-revision, blender-modeler, hard-surface, prop-artist, vehicle-artist, environment-artist, character-artist, asset-optimization, export-pipeline, qa-review
---

# Blender Director

The single orchestrator before any specialist skill. It picks the procedure and loads the specialist skills.
For BGMaster themes the user judges the result by looking; there are no gates or reviewer verdicts.

## 1. Pick the procedure (first, every time)

- [ ] **New theme or new scene** (a battle backdrop, "make a ... city", a new map) → `scene-refine`,
      then `theme-production` (draft → the user looks → polish).
- [ ] **Change to an existing theme**, however small, a texture-only edit included → `theme-revision`.
- [ ] **Single asset outside a theme** → `references/generic-asset.md` (the pack's general procedure:
      analysis, brief template, reference-image match, MCP use).
- [ ] Load the specialist skills each step needs: `references/skill-routing.md` (routing table,
      multi-skill chains, decision trees).
- [ ] Project conventions: `references/project-overrides.md`. They win over anything in the generic pack.

## 2. Who decides

| Decision | Decider |
|---|---|
| Concept approval, draft review, done | user |
| Scope, layout or art-direction change | user |
| A clear bug outside the request | builder fixes it, logs "found and fixed" |
| A found issue whose fix changes layout or design | user, asked first |
| Shared assets (`fest_kit`, the Unity builder, shaders) | user |

## 3. Never

- Say a theme is done before the user has looked at it.
- Overwrite a capture; cite the mutable `unity_view.png`.
- Model a new theme before its concept is approved (`scene-refine`).
- Describe Blender UI steps when MCP can execute them; reset factory settings in the live Blender.
- Apply destructive operations without a backup.

## 4. Always

- Brief before modelling, with a scale reference.
- `COL_` collections from the start; `SM_` / `MAT_` / `LGT_` / `CAM_` names.
- Activate the style skill for the art direction; don't mix styles without direction.
  For BGMaster themes the art direction is `references/style/style-guide.md`; a style skill may only add to it, never override it.
- Screenshot or render after materials, lighting and each refinement pass.
- Validate before export; export only after validation.

## Reference Guide

| Topic | Reference |
|---|---|
| Project conventions | `references/project-overrides.md` |
| Routing, chains, decision trees | `references/skill-routing.md` |
| Generic single-asset procedure | `references/generic-asset.md` |
| Universal pipeline | `../references/asset-pipeline.md` |
| Validation / naming / budgets | `../references/validation-checklist.md`, `naming-conventions.md`, `polycount-budgets.md` |
| Reference image match | `../references/reference-image-match.md`, `reference-analysis-template.md`, `visual-match-checklist.md` |
| MCP | `../references/mcp-integration.md`, `mcp-tools.md` |
