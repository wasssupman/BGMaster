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
- [ ] **G2 Props**: model, clean, UV and assign materials (one FBX-ready mesh per prop, `SM_` names). Load `prop-artist` (and `vehicle-artist` / `environment-artist` where they fit) before modelling. Every kind in the place inventory is built or has its reason for being dropped. The build script's budget gate reports 0 FAIL. Render a prop sheet capture. **Judge: the measured numbers.**
- [ ] **G3 Dressing and light**: load `set-dressing`, `lighting` and `lookdev` first, and write in the log that you did. Place on all four sides in story clusters; light, with the theme's light sources as point lights; at most 3 lookdev passes, one variable at a time, a capture each. Run the concept comparison and the richness check below. Then the interim independent review (`qa-reviewer`). **Judge: reviewer.**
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
| G2 | List every part under 0.1 m per prop and move it to texture or enlarge it; textures are broad colour with large mottling and brush direction through `paint_swatch`, no fine noise (`style/blender.md`) | S5, S6 |
| G3 | Fill `## Look`; check three tones, tinted shadows, and an arena floor that is calm but painted, in the lookdev captures; open the `ref_*.png` images | S1, S2, S7 |
| G5 | Record in the log: `HarborInkCamera` enabled on the main camera, sun shadow type, Tonemapping from the volume stack (`style/unity-look.md`) | S3, S8 |
| G3, G6 | `qa-reviewer` also answers the 10 questions in `style/qa.md` | S1-S8 |

## What makes the picture (do these; the rules above only say what not to do)

These are how the existing themes got their look. Skipping one is how the Subway theme came out empty.

| Do | How | Where it is |
|---|---|---|
| Paint the palette | every palette cell through `paint_swatch` (blotches, brush direction, material kind), never a flat colour or a plain gradient | `ArtSource/StreetFestival/Source/fest_textures.py`, used as `ft.paint_swatch` by `city_textures.py` and `steam_textures.py` |
| Paint the floor as one big picture | about 100 px per metre over the whole battle area `W × D` of the brief (for example 2900 x 1200 px when it is 29 x 12 m); every stone, tile or plank drawn with its own tone and wear; calm against the characters, never a small blank tile repeated | `build_plaza` in `fest_textures.py`; `ArtSource/ApricotHarbor/Source/BlossomPaving_original.png` |
| Give big props their own texture | the largest things on screen (vehicles, facades, landmarks) get a painted texture of their own through `ExtraMaterials`, not palette cells | `SteampunkBuilder.cs`, `steam_landmarks.py` |
| Place the theme's lights | every lamp, window, sign or fire gets an `LGT_<Kind>_...` socket and a `Lights` entry in the builder; an interior or night theme without point lights is not lit | `fest_kit` light sockets, `ThemeSceneBuilder.Theme.Lights` |
| Keep the colour | builder `Saturation` 1.15 unless the theme has a reason written in `## Look`; compare the capture's colour with the approved concept | `ThemeSceneBuilder.Theme` |
| Dress in clusters | build the place inventory; group props in clusters of 3-7 around a use (a kiosk with its bin and its queue rail), not one of each in a row | `set-dressing` skill |

## Concept comparison and richness check (G3, again at G6)

- Open the approved concept image and your capture side by side. Write a **gap list**: every element, light,
  colour area or surface quality that is in the concept and missing or weaker in the capture. Fix the gaps,
  recapture, at most 3 passes. An element is left out only for the zone map, a hard rule or the user's words,
  and the log says which.
- Open `../blender-director/references/style/ref_full_harbor.png` and `ref_full_street.png` beside your capture.
  Compare three things and write one line each in the log: how painted the surfaces are, how many different
  kinds of things the surroundings hold, how many layers of light there are. Much emptier than both is a
  finding to fix, not a note.
- The zone map still wins inside `금지` zones. Everywhere else the concept is to be matched.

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

The zone map wins **inside `금지` zones**: do not copy anything from the concept image into one. Outside
them the approved concept is the target, checked with the gap list above.

## Build facts (City Festival layout, reused by new themes)

- Run order inside live Blender (MCP): `build()` → `materials()` → `place()` → `world()` → `render()` /
  `export()`.
  - `place()` wipes `COL_Lights`, which includes the key and rim lights, so always run `world()` after it.
  - Re-exec the scene script in every MCP call; the namespace does not persist.
  - Never reset factory settings.
- Set the battle-area size first: `fest_kit.set_arena(W, D)` in the scene script, `ArenaSize = new(W, D)` in the
  builder config, `CAM_Battle` at `fest_kit.battle_camera_location()`. Take every arena number from the brief.
- Copy the City Festival source layout (it is written for 29 × 12 m; replace its arena numbers):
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
