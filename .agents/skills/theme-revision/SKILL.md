---
name: theme-revision
description: Use for ANY change to an existing BGMaster theme (StreetFestival, CityFestival, Steampunk, ApricotHarborPlaza (the 21x12 harbor scene), Maeum, UnderworldArchive, ...). Before capture, change in the source scripts or builder, after capture, show the user, log it.
metadata:
  domain: blender
  role: orchestrator
  related-skills: theme-production, theme-deploy, blender-director
---

# Theme Revision

1. **Before:** capture the current state through the same camera, a new time-stamped file.
2. **Change** it in `Source/*.py` or the Unity builder config, not by hand in the scene.
   - When the user finds the look flat or unlike the concept ("그림 같지 않다", "저퀄", "시안 느낌이 안 난다"), start
     with the diagnosis in `../theme-production/references/painted-look.md` (same spots against the concept), then its
     light values and the floor's last pass.
3. **After:** capture again with the same camera, a new file name.
4. **Show the user** Before and After. The user decides whether it is done or what to polish next.
   - If the theme is already in the game (`Assets/Art/<Theme>/Game/EXPORT.json` exists) and the user says it is done, ask: "게임에도 다시 배포할까요?"
   - On yes, follow `theme-deploy`.
5. **Log** in `ArtSource/<Theme>/PRODUCTION.md` under `## Log` (create a short brief from
   `../theme-production/references/brief-template.md` if the theme has none):

```markdown
- <date> Revision: <the user's request, verbatim>
  - Changes: ...
  - Before: `Renders/<file>`  After: `Renders/<file>`
  - User: "<their words when they looked>"
```

Captures are never overwritten; cite the time-stamped files, not `unity_view.png`.
