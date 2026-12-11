# BGMaster Project Overrides

These project conventions win over the generic pack: blender-director, its references, and every specialist skill.
Only what the game needs is fixed here; everything else is the theme's and the user's call.

| Topic | Pack says | BGMaster uses |
|---|---|---|
| Scale | varies | 1 Blender unit = 1 m = 1 Unity unit |
| World | per asset | each theme is a 100 × 100 m world centred on the origin |
| Battle area | none | logical only: a `W × D` m rectangle centred on the origin, set by the user per theme (up to about 30 × 20). Nothing that blocks a fight stands on it; its ground is the world's own ground. Builder: `Theme.ArenaSize`; Blender: `fest_kit.set_arena(W, D)` (fest_kit's arena values), helper object `HLP_BattleArea` made by the theme script (hidden in renders) |
| Battle camera | per asset | the shared perspective camera `Assets/Art/Themes/BattleCameraDefaults.cs`: vertical FOV 27°, 48° down, distance scaled to the battle area (`BattleCameraDefaults.PositionFor`, `fest_kit.battle_camera_location()`). An Iso theme (`Source/composition.json`) uses its composition instead: `Tools/Composition/composition.py`, `ThemeStageKit.LoadComposition`, `theme-production/references/composition-iso.md` |
| Isometric | `isometric-style`: a true-iso orthographic camera (54.736° / 30°) | a BGMaster Iso theme is perspective and takes its camera from its composition file (composition-iso.md); use `isometric-style` for shape language only |
| Cinematic | optional | a countdown entrance in the fixed battle view (user, 2026-11-28): during the 5 s countdown the theme's hero object moves in and holds its end state; other props loop; no camera cuts. Timeline, planned in `scene-refine`; meshes it moves are separate objects with pivots where they move |
| Textures | PBR sets | painted base colour per asset or asset family, up to 2048 px, UV-unwrapped; painted by Codex from the style guide, fitted by scripts. Avoid palette-cell texturing; Tripo props: Tripo's texture from a Codex reference image, colour-corrected and shrunk to screen size (`theme-production/references/tripo-props.md`) |
| Art style | pick a style skill | `style/style-guide.md` and its images win over every style skill |
| Unity format | GLB/GLTF preferred | one FBX per asset: `-Z` forward, `Y` up, baked space transform, unit scale 1 |
| Viewport screenshot | `get_viewport_screenshot` | the Blender MCP `look` tool, plus renders through the battle camera |
| Procedure for themes | 7-step director flow | `scene-refine` → `theme-production`; changes via `theme-revision`. The user judges by looking |
| Pipeline scripts | manual | `ArtSource/<Theme>/Source/*.py`, run inside the live Blender via MCP; never reset factory settings |
| Unity assembly | manual | `Assets/Art/Themes/Editor/ThemeSceneBuilder.cs` + a per-theme config; editor bridge `Library/FestivalBridge/<cmd>.cmd` |
| Captures | screenshots | time-stamped files under `ArtSource/<Theme>/Renders/`, never overwritten |
| Performance | tri budgets per tier | the mobile budget in CLAUDE.md §2 (user, 2026-12-07); report it with the draft |
