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
- [ ] 2. **Ask the user**, in two batches (questions 1-3, then 4-6), each question with a recommended default:
      1. battle-area size, width × depth in metres. **There is no fixed size**: every theme sets its own.
         Offer the sizes of the existing themes as examples and take the user's answer.
      2. ideas for required props. Whatever the user answers, step 3 below also builds the place inventory;
         the user's ideas are added to it, they do not replace it.
      3. exclusions: what must NOT appear
      4. time of day and mood. Offer the presets in
         `.agents/skills/blender-director/references/style/moods.md`; the default is the closest one.
         Mood changes brightness and colour only; the style rules S1-S8 stay fixed.
      5. reference images, if any
      6. keep the fixed conditions? These are: no people; 1 unit = 1 m; fixed 2.5D battle camera; south (camera side) ≤ 1.1 m; battle area kept clear; individual props on all four sides.
      Record the answers under `## Scene answers`, and answer 4 also under `## Look`. Put the fixed conditions and exclusions under
      `## Hard rules`, numbered.
- [ ] 3. **Write the scene-concretization prompt** from the request and the answers.
      **Place inventory:** list at least 30 kinds of things that are really found in such a place (fixtures,
      furniture, signs, machines, clutter, plants, light sources), each with the zone it goes in. Write it under
      `## Scene answers` as `Place inventory`. It is the dressing list for G2 and G3: a kind is dropped only
      with a reason written next to it. An empty-looking theme is a defect, the same as a rule break.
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
- **Battle-area size is the user's, per theme.** Write it as `W × D` in `## Scene answers` and
  `## Hard rules`. Every later number comes from it (floor texture size, zone ranges, bounds);
  never assume a size from another theme.

## Concept image prompt (Codex)

- Delegate to Codex through the Codex plugin, for example the `codex:rescue` agent. Give it a prompt
  file written like `ArtSource/StreetFestival/Source/codex_concept_prompt.md`: one image, no code, save
  the PNG to the given path.
- **Attach reference images** (Codex has never seen the project's look; text alone does not carry it):
  - `.agents/skills/blender-director/references/style/ref_full_harbor.png` and `ref_full_street.png`: whole
    frames through the battle camera;
  - two or three of the crops `ref_ink_on_lit.png`, `ref_ink_on_shade.png`, `ref_swatches.png`;
  - any reference image the user gave.
  Say in the prompt what they are for: "match the line and shading method, the painted surface quality and
  how fully the surroundings are dressed; do not copy their colours, time of day, subject or props".
  Record the attached files under `## Concept image`.
- Build the image brief from the zone map **and the place inventory**.
  - **Arena floor:** list what its `허용되는 것` cell allows. Add "no painted motifs, no
    crosswalks, no road markings unless listed". The floor is calm, not blank: ask for a painted surface
    whose stones, tiles or planks read one by one, weaker than the characters.
  - **Surroundings (`허용` zones):** name the inventory items that go in each zone, by name. Describe what
    is there. **Write prohibitions only for the arena floor, the arena edge and the hard rules**; do not
    write lists of things to leave out of the surroundings ("no bins, no posters, no carts").
  - **Imagined elements:** put them only in `허용` zones.
  - **Other requirements:** the fixed camera, the hard rules, and low props on the camera side.
  - **Style block:** end the image brief with the fixed block in
    `.agents/skills/blender-director/references/style/concept-prompt.md`, copied verbatim. Change only
    its `Mood` line. If the image breaks the block, record it as that file says.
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
