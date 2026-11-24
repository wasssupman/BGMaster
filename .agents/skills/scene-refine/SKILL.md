---
name: scene-refine
description: Use FIRST for any new theme or new scene request (e.g. "사이버펑크 도시 느낌으로 만들어봐") - before any Blender work. Asks the user the scene questions (battle-area size, required props, exclusions, time/mood, references, fixed conditions), writes a scene prompt, runs realistic-imagine to agree a zone map and final scene prompt, gets the prompt approved, makes the Codex concept image and gets it approved. Its result is gate G0 of theme-production. Not for revisions of an existing theme (use theme-revision).
metadata:
  domain: blender
  role: orchestrator
  related-skills: realistic-imagine, theme-production, theme-revision, blender-director
---

# Scene Refine

Turn the user's words into an approved scene before anything is modelled. This is G0 of `theme-production`.

## Checklist (in this order, every new theme or scene)

- [ ] 1. **Keep the request verbatim.** Copy `.agents/skills/theme-production/references/brief-template.md`
      to `ArtSource/<Theme>/PRODUCTION.md` and paste the user's words under `## Request (user, verbatim)`.
- [ ] 2. **Ask the user**, in one batch, each question with a recommended default:
      1. battle-area size. The default is 29 × 12 m.
      2. ideas for required props
      3. exclusions: what must NOT appear
      4. time of day and mood
      5. reference images, if any
      6. keep the fixed conditions? These are: no people; 1 unit = 1 m; fixed 2.5D battle camera; south (camera side) ≤ 1.1 m; battle area kept clear; individual props on all four sides.
      Record the answers under `## Scene answers`. Put the fixed conditions and exclusions under
      `## Hard rules`, numbered.
- [ ] 3. **Write the scene-concretization prompt** from the request and the answers.
- [ ] 4. **Run `realistic-imagine` in text mode.** Write its zone map to `## Zone map`, the agreed prompt to
      `## Final scene prompt`, and the log line.
- [ ] 5. **User approval 1: the final scene prompt** and the zone map. Change what they ask and show it again.
      When they approve, record their words under `## Final scene prompt`. The G0 PASS line is written
      only at the last step, when the box is ticked.
- [ ] 6. **Concept image with Codex**, from the approved prompt (see below).
      If Codex cannot be used (quota, error), **ask the user every time**: wait, or go on without an image.
      Record their words under `## Concept image`.
- [ ] 7. **User approval 2: the concept image.** Save it as `Renders/concept_<yyyyMMdd-HHmmss>.png` and
      cite it under `## Concept image`.
- [ ] Tick `G0 Scene refinement` and log it, with both approvals quoted, in the same edit.

## Rules

- **The zone map beats the concept image.** Where the image shows something in a `금지` zone, such as a
  pattern painted on the arena road, it is not built. Say so in `## Concept image`.
- **Hard rules are never debated.** Only the user changes them.
- **Do not model before G0.** No Blender modelling until both approvals, or until the user's recorded
  decision to go on without an image.
- **Battle-area size is the user's.** If they pick a size other than 29 × 12 m, write it in
  `## Hard rules` and use it in every later gate.

## Concept image prompt (Codex)

- Delegate to Codex through the Codex plugin, for example the `codex:rescue` agent. Give it a prompt
  file written like `ArtSource/StreetFestival/Source/codex_concept_prompt.md`: one image, no code, save
  the PNG to the given path.
- Build the image brief **from the zone map**, not from free imagination.
  - **Arena floor:** list only what its `허용되는 것` cell allows. Add "no painted motifs, no
    crosswalks, no road markings unless listed".
  - **Imagined elements:** put them only in `허용` zones.
  - **Other requirements:** the fixed camera, no people / text / logos, and low props on the camera side.
- **Warning from the street theme:** its prompt asked for "a large painted festival circle motif" on
  the combat floor. That is how the pattern problem started. Never ask for decoration on a `금지` floor.

## Output (in `ArtSource/<Theme>/PRODUCTION.md`, above `## Gate log`)

The sections, in order:
1. `## Request (user, verbatim)`
2. `## Scene answers`
3. `## Hard rules`
4. `## Zone map`
5. `## Final scene prompt`
6. `## Concept image`

They sit above `## Gate log`, so independent reviewers read them and never read the builder's
conclusions.
