---
name: theme-revision
description: Use for ANY change to an existing BGMaster theme - one with passed gates, or an older theme made before this procedure (StreetFestival, ApricotHarbor, Maeum, UnderworldArchive). No change is too small, a texture-only edit included. Fixed order - scope, fresh Before capture, change, re-verify, After capture, docs, independent QA, findings loop, log; realistic-imagine screen check for every visible change.
metadata:
  domain: blender
  role: orchestrator
  related-skills: theme-production, realistic-imagine, qa-review, blender-director
---

# Theme Revision

## Checklist (fixed order)

- [ ] 1. **Scope**: name the gates (or old phases) the change touches. If the request concerns battle props and
      the brief has no `## Battle props`, ask the question in
      `../blender-director/references/battle-props.md`, get the prop list and placement approved, and record it, with the hard-rule change in the
      user's words, before editing.
- [ ] 2. **Before**: capture the current state through the same camera **before editing**, as a new
      time-stamped file. Never reuse an older capture, even if "nothing changed since".
- [ ] 3. **Change**: apply it, in `Source/*.py` (or the Unity builder), not by hand in the scene.
      Follow the style rules in `../blender-director/references/style/style-core.md`; a change that
      breaks one of S1-S8 needs the user's words.
- [ ] 4. **Re-verify**: re-run the checks of every touched gate (counts, audits, FBX check, Unity numbers).
- [ ] 5. **After**: capture again with the same camera and settings, under a **new file name**.
- [ ] 6. **Docs**: fix the brief tables and source comments that still describe the old state.
      Do this **before** QA, so the reviewer reads the current brief.
- [ ] 7. **QA**:
      - Run `qa-reviewer` on Before and After, and wait for its result. For a visible change, it also
        answers the questions in `../blender-director/references/style/qa.md` (style rules S1-S8 in
        `style/style-core.md`).
      - If the change is visible (floor, props, layout, colour, light), also run `realistic-imagine` in
        screen mode on the After capture.
      - If nothing visible changed, write `**Realistic-imagine (screen):** skipped - <reason>`.
- [ ] 8. **Findings loop**: track each finding as `fixed / partial / open`. Keep fixing (new captures,
      re-review) for at most 3 rounds (tunable), then report what is left. Never stop at "partly fixed"
      to ask.
- [ ] 9. **Log**: write the entry in this shape:

```markdown
- **Revision N (user): <request>.**
  - **Changes:** ...
  - **Before:** `Renders/<file>`
  - **After:** `Renders/<file>`
  - **Docs updated:** ...
  - **QA (independent):** SHIP | SHIP WITH NOTES | NO-SHIP - <reviewer findings>
  - **Realistic-imagine (screen):** <합의 | 위반 n건 | skipped> - <summary or reason>
```

## Older theme without a brief

On its first revision:
1. Create a short `ArtSource/<Theme>/PRODUCTION.md` with:
   - a current-state summary
   - `## Hard rules`
   - `## Zone map`
   - `## Gate log`
   - no gate checkboxes: the theme predates the gates
2. Build the zone map by running `realistic-imagine` (text, then screen) on the Before capture.
3. Then follow the checklist above.

## Evidence rules

- Cite every capture as `` `Renders/<file>` `` (relative to `ArtSource/<Theme>/`), so it can be checked.
- Never overwrite evidence. Unity builds write `unity_view_<stamp>.png`. The plain `unity_view.png` is
  only a "latest" copy and may not be cited.
- Tick a gate checkbox in the same edit that logs it PASS. Name the judge.
- The final QA gate (G6, or phase 12 in the old format) needs
  `**Visual QA (independent):** <verdict> ...` from a separate reviewer agent.
- **Only the user can waive a step.** Record their exact words in quotes:
  `**Verification skipped (user instruction):** "<their words>"`.
  The Stop hook accepts it only if those words appear in a real user message.
- The project Stop hook `.claude/hooks/production_check.py` checks evidence and records only. Run it by
  hand with `python3 .claude/hooks/production_check.py`. Quality is the reviewers' job.
