# BGMaster Project Overrides

These project conventions win over the generic pack: blender-director, its references, and every specialist skill.

| Topic | Pack says | BGMaster uses |
|---|---|---|
| Viewport screenshot | `get_viewport_screenshot` | the Blender MCP `look` tool, plus scene renders through the battle camera |
| Unity format | GLB/GLTF preferred | one **FBX per prop**: `-Z` forward, `Y` up, baked space transform, unit scale 1 |
| Scale | varies | 1 Blender unit = 1 m = 1 Unity unit |
| Battle area | none | set per theme, `W × D` metres, centred on the origin; no fixed size. Builder: `Theme.ArenaSize`; Blender: `fest_kit.set_arena(W, D)` at the top of the scene script. Bounds, camera distance and framing follow it |
| Battle camera | per asset | one shared perspective camera, `Assets/Art/Themes/BattleCameraDefaults.cs`: FOV 27° (vertical), 48° down. For a 29 × 12 m area it sits at Unity (0, 26, 23.2) = Blender `CAM_Battle` (0, -23.2, 26), rot X 42°; for another size it moves along its view line by `max(W/29, D/12)` (`BattleCameraDefaults.PositionFor`, `fest_kit.battle_camera_location()`), so pixels per metre change by the inverse. New scenes get it from the builder; bridge `camdefaults` re-applies it to the battle scenes |
| Hidden-face cull | none | `fest_kit` deletes only faces no battle camera can face across pitch 30–90° (perspective, whole screen) nor the sun: north-facing backs and undersides. Props with an instance south of the battle area keep their back (`keep_back`). Tuning the camera inside that range needs no re-export |
| Battle props | none | N × M theme props inside the battle area: `battle-props.md` (slot names `SM_Battle_<N>x<M>_<Letter>_<Name>`, 1 m cells, `Battle` group, `BattleProp` component, all four turns complete, not static) |
| Prop budget | standard prop 5k-15k / 500-2k tris | S ≤ 150, M ≤ 600, L ≤ 1,500 tris; facade/stage/truck ≤ 2,000 |
| Scene budget | none | ≤ 30,000 tris and ≤ 35,000 Unity GPU verts; per frame target ≤ 120,000 verts (bridge `frames`) |
| Collections | three different templates | `COL_<Theme>` with `COL_Reference`, `COL_Blockout`, `COL_Geo` (`_North/_South/_West/_East/_Overhead/_Ground/_Battle`), `COL_PropLibrary`, `COL_Lights`, `COL_Cameras` |
| Lookdev loop | 3-5 passes | at most 3 passes, one variable each, capture each |
| LODs | per asset | none: fixed camera, single mesh per prop |
| Art style | pick a style skill (cartoon, anime, hand-painted, ...) | the project style guide `style/style-core.md` (rules S1-S8: cel shading + bold even ink outline) wins over every style skill; role docs are listed inside it |
| Reference / concept image | match it | the **zone map wins**: nothing from the image goes into a `금지` zone |
| Procedure for themes | 7-step director flow / 9-phase template | `scene-refine` → `theme-production` (G0-G7); changes via `theme-revision` |
| Pipeline scripts | manual | `ArtSource/<Theme>/Source/*.py` on `fest_kit`, run inside live Blender via MCP; never reset factory settings |
| Unity assembly | manual | `Assets/Art/Themes/Editor/ThemeSceneBuilder.cs` + a per-theme config; editor bridge `Library/FestivalBridge/<cmd>.cmd` |
| Evidence | screenshots | time-stamped files under `ArtSource/<Theme>/Renders/`, cited as `` `Renders/<file>` `` |
