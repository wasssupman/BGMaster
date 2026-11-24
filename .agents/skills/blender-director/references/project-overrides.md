# BGMaster Project Overrides

These project conventions win over the generic pack: blender-director, its references, and every specialist skill.

| Topic | Pack says | BGMaster uses |
|---|---|---|
| Viewport screenshot | `get_viewport_screenshot` | the Blender MCP `look` tool, plus scene renders through the battle camera |
| Unity format | GLB/GLTF preferred | one **FBX per prop**: `-Z` forward, `Y` up, baked space transform, unit scale 1 |
| Scale | varies | 1 Blender unit = 1 m = 1 Unity unit |
| Prop budget | standard prop 5k-15k / 500-2k tris | S ≤ 150, M ≤ 600, L ≤ 1,500 tris; facade/stage/truck ≤ 2,000 |
| Scene budget | none | ≤ 30,000 tris and ≤ 35,000 Unity GPU verts; per frame target ≤ 120,000 verts (bridge `frames`) |
| Collections | three different templates | `COL_<Theme>` with `COL_Reference`, `COL_Blockout`, `COL_Geo` (`_North/_South/_West/_East/_Overhead/_Ground`), `COL_PropLibrary`, `COL_Lights`, `COL_Cameras` |
| Lookdev loop | 3-5 passes | at most 3 passes, one variable each, capture each |
| LODs | per asset | none: fixed camera, single mesh per prop |
| Reference / concept image | match it | the **zone map wins**: nothing from the image goes into a `금지` zone |
| Procedure for themes | 7-step director flow / 9-phase template | `scene-refine` → `theme-production` (G0-G7); changes via `theme-revision` |
| Pipeline scripts | manual | `ArtSource/<Theme>/Source/*.py` on `fest_kit`, run inside live Blender via MCP; never reset factory settings |
| Unity assembly | manual | `Assets/Art/Themes/Editor/ThemeSceneBuilder.cs` + a per-theme config; editor bridge `Library/FestivalBridge/<cmd>.cmd` |
| Evidence | screenshots | time-stamped files under `ArtSource/<Theme>/Renders/`, cited as `` `Renders/<file>` `` |
