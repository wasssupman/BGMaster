---
name: theme-production
description: Use to build a new BGMaster battle-backdrop theme after scene-refine. Runs gates G0-G7 (scene refinement, blockout, props, dressing and light, export, Unity, QA, hand-off), each with its evidence and its judge, including realistic-imagine screen checks and independent QA. For changes to an existing theme use theme-revision.
metadata:
  domain: blender
  role: orchestrator
  related-skills: scene-refine, realistic-imagine, theme-revision, blender-director, qa-review, lookdev, asset-optimization, unity-export
---

# Theme Production

## Gates (in order; a gate passes only with its evidence and its judge)

- [ ] **G0 Scene refinement**: run `scene-refine` to the end. It needs two user approvals (prompt + zone map, then concept image) or the user's recorded decision to go on without an image. Fill the brief from `references/brief-template.md`. **Judge: user.**
- [ ] **G1 Blockout**: greybox the arena, ground, four zones and the battle props on their cells (`## Battle props`); match `CAM_Battle`; render a time-stamped capture. Run `realistic-imagine` in screen mode on it, then show the capture to the user. **Judge: user.**
- [ ] **G2 Props**: model, clean, UV and assign materials (one FBX-ready mesh per prop, `SM_` names). The build script's budget gate reports 0 FAIL. Render a prop sheet capture. **Judge: the measured numbers.**
- [ ] **G3 Dressing and light**: place on all four sides; light; at most 3 lookdev passes, one variable at a time, a capture each. Then the interim independent review (`qa-reviewer`). **Judge: reviewer.**
- [ ] **G4 Export**: scene totals (tris, GPU verts); export the FBX and layout JSON; the FBX re-import check is all OK. **Judge: the measured numbers.**
- [ ] **G5 Unity**: rebuild through the editor bridge; time-stamped capture (`unity_view_<stamp>.png`); objects / verts / tris and the per-frame `frames` numbers. With battle props: their three marks (component, `Battle` group, manifest) agree. **Judge: the measured numbers.**
- [ ] **G6 QA**: final independent QA (`qa-reviewer`), plus `realistic-imagine` in screen mode on the G5 capture. The log needs `**Visual QA (independent):** <SHIP|SHIP WITH NOTES|NO-SHIP>`. **Judge: reviewer.**
- [ ] **G7 Hand-off**: every gate PASS; report the open notes. **Judge: user.**

## Style checks per gate

Read `../blender-director/references/style/style-core.md` (rules S1-S8) before G0. Role docs are listed
inside it. Brightness, colour and time of day are the theme's own; only S1-S8 are judged.

| Gate | Style work | Rules |
|---|---|---|
| G0 | Mood preset in `## Look`; the concept prompt ends with the fixed style block (`style/concept-prompt.md`) | all |
| G2 | List every part under 0.1 m per prop and move it to texture or enlarge it; textures are broad colour, large mottling, no fine noise (`style/blender.md`) | S5, S6 |
| G3 | Fill `## Look`; check three tones, tinted shadows, calm arena floor in the lookdev captures | S1, S2, S7 |
| G5 | Record in the log: `HarborInkCamera` enabled on the main camera, sun shadow type, Tonemapping from the volume stack (`style/unity-look.md`) | S3, S8 |
| G3, G6 | `qa-reviewer` also answers the 10 questions in `style/qa.md` | S1-S8 |

## Logging a gate

- Tick the box and write the log entry in the **same edit**. The PASS line names the judge:
  - `- **G1 Blockout: PASS (user: "<their words>")**`
  - `- **G3 Dressing and light: PASS (reviewer: <verdict>)**`
  - `- **G4 Export: PASS (measured: <numbers>)**`
- The builder records; it never judges its own gate. A user gate waits for the user's words.
- Cite every capture as `` `Renders/<file>` ``. Never overwrite or reuse evidence. The plain
  `unity_view.png` is a mutable copy and may not be cited.
- A gate reopens only through `theme-revision`, which re-verifies it.

## Order of review (each time a reviewer runs)

1. Update the brief and source comments first, so the reviewer reads the current state.
2. Then start the reviewer. Wait for its result before you report or end the turn.
3. Never say a verdict exists until you have read it.

## Findings loop (G3, G6, realistic-imagine violations)

- Track each finding as `fixed / partial / open`.
- Keep fixing `partial` and `open` items: fix, recapture under a new name, re-review. At most 3 rounds
  (tunable).
- Report what is still left to the user. Never stop at "partly fixed" just to ask.

## Layout numbers are checked by eye

- No measuring script. These are judged by eye:
  - south height ≤ 1.1 m
  - nothing in or touching the arena, except the battle props (checks in `../blender-director/references/battle-props.md`)
  - overhead pieces not projecting onto the arena (a point at height h shows ~0.9·h m further north at screen centre, up to ~1.45·h at the top edge (perspective))
  - props sunk into or floating above the ground
  - hanging pieces at odd heights
- The eyes are the realistic-imagine agents at G1 and G6, `qa-reviewer` at G3 and G6, and the user at G1.
- Past misses: a bulb string across the arena on screen; parasols over 1.1 m; stairs touching the arena
  line; props sunk 15 cm; a bulb string hung at 9.6 m.

## Concept image vs zone map

The zone map wins. Do not copy anything from the concept image into a `금지` zone. This also applies to
`blender-director`'s reference-image workflow.

## Build facts (City Festival layout, reused by new themes)

- Run order inside live Blender (MCP): `build()` → `materials()` → `place()` → `world()` → `render()` /
  `export()`.
  - `place()` wipes `COL_Lights`, which includes the key and rim lights, so always run `world()` after it.
  - Re-exec the scene script in every MCP call; the namespace does not persist.
  - Never reset factory settings.
- Copy the City Festival source layout:
  - `ArtSource/CityFestival/Source/city_*.py` on top of `fest_kit`
  - a `<Theme>Builder.cs` config for `Assets/Art/Themes/Editor/ThemeSceneBuilder.cs`
- Project conventions are in `../blender-director/references/project-overrides.md`.

## Who decides

| Decision | Who |
|---|---|
| Scope, layout or art-direction change | user |
| Deviating from a skill rule or the brief | user |
| A clear bug outside the request (e.g. a prop sunk 15 cm) | fix it, log "found and fixed" |
| A found issue whose fix changes layout or design | ask first |
| Shared assets (`fest_kit`, the Unity builder, shaders) | user |
| Skipping a step | user, quoted: `**Verification skipped (user instruction):** "<their words>"` |
| realistic vs imaginer disagreement | imaginer, logged |
