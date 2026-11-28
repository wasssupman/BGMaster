---
name: scene-refine
description: Use FIRST for any new theme or new scene request (e.g. "사이버펑크 도시 느낌으로 만들어봐") - before any Blender work. Asks the user one batch of scene questions (battle-area size, what the world is, must-haves and exclusions, mood, countdown entrance), writes the world plan for a 100 x 100 m world with the battle area inside it, makes the Codex concept image from the style guide, and gets it approved once. Then theme-production builds it. Not for revisions of an existing theme (use theme-revision).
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
      2. what this world is: the place, its story, what makes it special
      3. must-haves and exclusions
      4. time of day and mood
      5. the countdown entrance: during the 5 s countdown before a battle, with the battle camera fixed, which hero
         object moves in and what state it holds (for example a train pulls in and opens its doors, a gate opens, a
         ship docks), and which props loop (sway, flicker, glow)
      6. reference images or games, if any
      Write the answers under `## Answers`.
- [ ] 3. **Write the world plan** under `## World plan`:
      - the 100 × 100 m world and where the battle area sits in it; what ground lies under the battle area (it is
        part of the world: the same street, square, field or deck, painted, never a bordered rectangle)
      - what surrounds it on every side, what the camera sees beyond it, the landmark
      - a place inventory: at least 30 kinds of things really found in such a place, imagined freely for the theme
      - the countdown entrance plan: the hero object's motion over 5 s and the state it holds, the looping props,
        and the meshes and pivots they need (no camera cuts)
- [ ] 4. **Concept image with Codex** (see below). If Codex cannot be used, ask the user: wait, or go on without.
- [ ] 5. **User approval, once:** show the world plan and the concept image together. Change what the user asks.
      Record their words and the image under `## Concept`.

Do not model before step 5.

## Concept image prompt (Codex)

- Delegate to Codex (`codex:rescue`, or `codex-companion.mjs task --write --wait`) with a prompt file:
  one image, no code, save the PNG to `ArtSource/<Theme>/Renders/concept_<yyyyMMdd-HHmmss>.png`.
- **Attach the style guide images** and tell Codex to match their style and finish, not their subjects:
  `.agents/skills/blender-director/references/style/style_guide_sheet.png`, plus `style_guide_modern.png` for a
  modern / present-day theme or `style_guide_harbor.png` otherwise.
  Add the user's reference images.
- Describe the world from the world plan: the ground under the battle area as part of the world, what stands
  around it, the landmark, the light. The camera is the fixed battle camera (perspective, about 48° down, the
  battle area in the middle third of the frame).
- Keep the battle area free of anything that would block a fight; do not draw it as a separate arena.

## Output (in `ArtSource/<Theme>/PRODUCTION.md`)

`## Request`, `## Answers`, `## World plan`, `## Concept`, then `## Log`.
