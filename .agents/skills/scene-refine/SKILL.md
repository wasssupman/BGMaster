---
name: scene-refine
description: Use FIRST for any new theme or new scene request (e.g. "사이버펑크 도시 느낌으로 만들어봐") - before any asset modelling. Asks the user one batch of scene questions (battle-area size, map composition (Standard or Iso), what the world is, must-haves and exclusions, mood, countdown entrance), writes the world plan with the structure of a 100 x 100 m world, blocks that structure out in grey boxes and renders it through the battle camera, has Codex paint the concept over that render in the style guide's style, and gets it approved once. Then theme-production builds it. Not for revisions of an existing theme (use theme-revision).
metadata:
  domain: blender
  role: orchestrator
  related-skills: theme-production, theme-revision, blender-director
---

# Scene Refine

Turn the user's words into an approved world before anything is modelled.

## Steps

- [ ] 1. **Keep the request verbatim.** Copy `.agents/skills/theme-production/references/brief-template.md` to
      `ArtSource/<Theme>/PRODUCTION.md` and paste the user's words under `## Request`.
- [ ] 2. **Ask once**, one batch, each question with a recommended default the user can accept with one word:
      1. battle-area size, width × depth in metres (the user decides; up to about 30 × 20)
      2. the map composition: **Standard** (the straight battle camera) or **Iso** (the camera turned 30°, the fight
         running diagonally across the screen). Recommend by `../theme-production/references/composition-iso.md`
         ("추천 기준"); until the game's map shots can turn, recommend Standard and say an Iso theme cannot go to the
         game yet. On Iso, copy `Tools/Composition/iso.json` to `ArtSource/<Theme>/Source/composition.json` and follow
         that file from here on.
      3. what this world is: the place, its story, what makes it special
      4. must-haves and exclusions
      5. time of day and mood
      6. the countdown entrance: during the 5 s countdown before a battle, with the battle camera fixed, which hero
         object moves in and what state it holds (for example a train pulls in and opens its doors, a gate opens, a
         ship docks), and which props loop (sway, flicker, glow)
      7. reference images or games, if any
      Write the answers under `## Answers`.
- [ ] 3. **Write the world plan** under `## World plan`:
      - the 100 × 100 m world and where the battle area sits in it; what ground lies under the battle area (it is
        part of the world: the same street, square, field or deck, painted, never a bordered rectangle)
      - what surrounds it on every side, what the camera sees beyond it, the landmark
      - a place inventory: at least 30 kinds of things really found in such a place, imagined freely for the theme
      - the countdown entrance plan: the hero object's motion over 5 s and the state it holds, the looping props,
        and the meshes and pivots they need (no camera cuts)
      - **the structure** (user, 2026-11-28: "말이 안 되는 구조"는 안 됨), as a plan and a section in words and
        coordinates: what stands on what and what connects to what, the way a real place of this kind is built.
        For example: rails on sleepers in a trackbed, both ends running into tunnels through the end walls; stairs
        leading up through the ceiling to a concourse above, or off the platform end; columns in a row carrying the
        roof; a quay wall dropping to the water; a gate in a wall that the road actually passes through.
- [ ] 4. **Structure blockout.** In the live Blender (MCP), build that structure in grey boxes only (no detail, no
      materials): ground levels, walls, tracks or roads, stairs, columns, the hero object, `HLP_BattleArea`,
      `CAM_Battle` (`fest_kit.set_arena(W, D)`, `fest_kit.battle_camera_location()`; an Iso theme places it with
      `composition.apply_blender`, composition-iso.md §2, and also checks the render for the two Iso blockout rules
      in §4: nothing covering the board, three face values). Render it through the battle
      camera to `ArtSource/<Theme>/Renders/structure_<yyyyMMdd-HHmmss>.png`. Look at it: does every part rest on
      something and lead somewhere, would it work if built? Fix the plan and the boxes until it does.
- [ ] 5. **Concept image with Codex, painted over the blockout** (see below). If Codex cannot be used, ask the
      user: wait, or go on without.
- [ ] 6. **User approval, once:** show the world plan, the structure render and the concept image together.
      Change what the user asks. Record their words and the images under `## Concept`.

Only the grey structure blockout is built before step 6; no assets, textures or dressing.

## Concept image prompt (Codex)

- Delegate to Codex (`codex:rescue`, or `codex-companion.mjs task --write --wait`) with a prompt file:
  one image, no code, save the PNG to `ArtSource/<Theme>/Renders/concept_<yyyyMMdd-HHmmss>.png`.
- **Attach the style guide images** and tell Codex to match their style and finish, not their subjects:
  `.agents/skills/blender-director/references/style/style_guide_sheet.png`, plus `style_guide_modern.png` for a
  modern / present-day theme or `style_guide_harbor.png` otherwise.
  Add the user's reference images.
- **Attach the structure render as the composition**: Codex keeps its camera, layout and every structural part
  (levels, walls, tracks, stairs, columns, openings) where they are and paints the place over it; it may add
  surface detail and small props, never move, remove or invent structure.
- Describe the world from the world plan: the ground under the battle area as part of the world, what stands
  around it, the landmark, the light.
- Keep the battle area free of anything that would block a fight; do not draw it as a separate arena.
- Iso theme: add the two lines of composition-iso.md §4 ("컨셉"): the faces the camera sees, and which way
  directional things face.

## Output (in `ArtSource/<Theme>/PRODUCTION.md`)

`## Request`, `## Answers`, `## World plan`, `## Concept`, then `## Log`.
