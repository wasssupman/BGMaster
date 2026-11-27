# Production Brief: Neon Block Party (City Festival)

Directed by `blender-director`. Every phase below is a gate: it is ticked only with evidence (counts, file, capture),
and the skill that owns it is loaded before the phase starts.

**Type:** environment theme (battle backdrop) built from individual props
**Target:** Unity 6 URP game, PC; fixed battle camera, since revision 3 the shared perspective `BattleCameraDefaults` (vertical FOV 27 deg, 48 deg down, at (0, 26, 23.2), ~64 px/m at the arena centre); built with the old ortho camera (half-height 10.6, pitch 43.8 deg, ~50 px/m)
**Style:** stylized NPR (Cult of the Lamb / Hades 2 read: chunky silhouettes, painted swatches, cel bands, ink outline)
**Theme:** a downtown intersection closed for a night market / block party at blue hour. No people.
**Scale:** 1 Blender unit = 1 m = 1 Unity unit. Battle area 29 x 12 m, centred on the origin.
**Pivot:** floor contact, base centre; prop front faces Blender -Y (Unity +Z, toward the camera)
**Animation:** none rigged; shader sway (Sway vertex colour) for flags/bulbs, flicker on neon and bulbs
**Export:** one FBX per prop (`-Z` forward, `Y` up, baked space transform, unit scale), layout JSON, Unity prefabs

## Layout rule (user, standing): battle area in the centre, theme props on all four sides
| Zone | Reads as | Height rule | Props |
|---|---|---|---|
| North (back, top of screen) | storefront block | tall allowed | modern storefront facades (glass, neon signs, AC units, rooftop), inflatable exit arch (centre landmark), LED stage with truss + screen, food trucks, speaker stacks |
| South (camera side) | road closure | low only (<= 1.1 m) so the arena stays readable | water-filled barriers, traffic cones, crowd barricades, low planters, A-frame signs, benches, picnic tables without parasols (south-east corner) |
| West | sidewalk corner | medium | bus shelter, vending machines, bike rack + bikes, bins, merch canopy, street lamp |
| East | food court | medium | canopy food tents, traffic-light pole with banners, scooter row in a parking bay |
| Overhead | festival dressing | above 3.2 m, never across the arena on screen (a point at height h shows ~0.9 h m further north at screen centre, up to ~1.45 h at the top edge) | bulb strings along the West / East lamps and across the storefronts, pennant bunting, balloon clusters |
| Arena floor | closed intersection | flat | plain asphalt, white boundary line, worn yellow lane dashes, manholes, confetti, curb ring (mural and crosswalks removed in revision 1) |

## Budgets (ref: polycount-budgets.md, tightened for this camera; see memory festival-geometry-budget)
- **Per prop:** S <= 150 tris, M <= 600, L <= 1,500. Facade/stage/truck <= 2,000.
- **Scene:** <= 30,000 tris and <= 35,000 Unity GPU vertices (after import splits).
- **Per frame:** measured with the bridge `frames` command; target <= 120,000 verts.
- **Geometry rules (fest_kit):**
  - No bevel under 4 cm.
  - Segment count by radius.
  - Shared vertices: one UV per part, plus derivative facets in the shader.
  - Hidden faces removed by camera/sun at the placed yaws.
- **Textures:**
  - `CityColors` palette 2048x1024 (8x4 tileable 228 px cells).
  - `CityPlaza` arena 2900x1200 (100 px/m).
  - `CityStreet` 1024 tile (8 m).
- **Materials:**
  - Props: 2 (CityColors cel, CityGlow neon/bulbs).
  - Ground: 2 (plaza, street).
  - Shared shaders: Theme Cel (since Revision 6; Festival Cel before, same picture) / Festival Glow / Particle; post: HarborInk (silhouette 2.65 px at 1080p, same as every theme; was 3.0 until Revision 5).

## Active skills (pipeline order) and what each one owns
1. blender-director: brief, routing, gates, final sign-off
2. stylized-style: art direction (shape language, palette, NPR rules)
3. genre-action-combat: arena readability (clear floor, low south edge, landmark north)
4. environment-artist: storefront facades, stage, ground and curb
5. prop-artist: street furniture and market props
6. vehicle-artist: food trucks, scooters, bikes
7. uv-workflow: palette-cell UVs (one UV per part)
8. materials: palette swatches, glow/neon, master materials
9. set-dressing + scene-assembly: four-zone placement, collections, layout JSON
10. lighting + lookdev: blue hour key, neon/bulb pools, screenshot compare loop
11. asset-optimization: tris / GPU-vertex / per-frame audit
12. unity-export: FBX export, Unity import, prefabs, scene build
13. qa-review: final ship/no-ship gate

## Pipeline phases (gates)
- [x] 0 Planning: brief written, MCP checked (live Blender 5.2.2, default unsaved scene, safe to use)
- [x] 1 Art direction: style skill loaded, palette (32 swatches) and shape rules written
- [x] 2 Scale + blockout: arena, curb and 4 zones blocked out in live Blender, camera matched, screenshot
- [x] 3 Modeling: every prop built individually (SM_), per-prop tris logged against budget
- [x] 4 Cleanup/topology: no loose geo, normals outward, hidden faces culled
- [x] 5 UVs: one UV per part inside its cell, margins verified
- [x] 6 Materials: palette + glow textures generated, preview materials assigned, screenshot
- [x] 7 Set dressing: layout placed on all four sides, arena clear, screenshot through the battle camera
- [x] 8 Lighting/lookdev: blue hour + neon in Blender preview, compare loop (<= 3 passes)
- [x] 9 Optimization: GPU vertex estimate, scene and per-prop budgets PASS
- [x] 10 Export: FBX + layout JSON; axis/scale verified on re-import
- [x] 11 Unity: scene built, capture, `stats` + `frames` measured
- [x] 12 QA: validation report (validation-checklist.md), visual review, ship verdict

## MCP execution plan
1. Live Blender: save as `ArtSource/CityFestival/CityFestival.blend`. Never reset factory settings, because that would unload the MCP add-on.
2. Create the `COL_CityFestival` hierarchy:
   - `COL_Reference` (battle camera, arena gizmo, 1.8 m human scale capsule)
   - `COL_Blockout`
   - `COL_Geo`, with `COL_Geo_North`, `COL_Geo_South`, `COL_Geo_West`, `COL_Geo_East`, `COL_Geo_Overhead`, `COL_Geo_Ground`
   - `COL_PropLibrary`
   - `COL_Lights`
   - `COL_Cameras`
3. Run the theme scripts (`city_*.py`, built on `fest_kit`) inside the live Blender with `execute_blender_code` so every phase is visible there. Run `look` after the blockout, materials, dressing and lighting phases.
4. Export from the live session, then build the Unity scene through the editor bridge.

## Gate log
(each entry: phase, evidence, decision)
- **Phase 0 Planning: PASS.**
  - Brief written.
  - MCP checked: Blender 5.2.2, add-on v2.0 up to date.
  - Live scene was the default unsaved startup file, so it is safe to use.
- **Phase 1 Art direction: PASS** (stylized-style, genre-action-combat).
  - **Shape language:** architecture uses stable rectangles with oversized signs and frames; food trucks, balloons and bulbs are round and friendly; cones, barriers and pennants are triangles and read as boundaries.
  - **Colour:** architecture is desaturated blue-grey; festival layer accents are neon pink / cyan / lemon; the road closure uses safety orange.
  - **Palette:** `city_palette.py` (32 swatches). `CityColors.png` / `CityPlaza.png` / `CityStreet.png` written by `city_textures.py` (renamed `T_City*_BC.png` in phase 4).
  - **Arena readability:** a white edge line 0.18–0.36 m inside the boundary, zebra crossings on all four sides, the mural kept in the centre (both removed later in revision 1), the floor value kept mid (asphalt 0.36), and props kept off the floor.
  - **Layout change:** the North centre landmark is now the inflatable exit arch (was East). East is the food court.
- **Phase 2 Scale + blockout: PASS** (environment-artist).
  - **Live Blender (MCP):** `CityFestival.blend` saved.
  - **Collections:** `COL_CityFestival` holds `COL_Reference`, `COL_Blockout`, `COL_Geo`/`COL_Geo_{Ground,North,South,West,East,Overhead}`, `COL_PropLibrary`, `COL_Lights` and `COL_Cameras`.
  - **Camera and scale:** `CAM_Battle` uses the Unity framing (ortho 37.69 = 2·10.6·16/9, (0,-25.05,26), 46.2°). `REF_Human_1p8m` is placed in the arena.
  - **Blockout:** 67 boxes from `city_layout.py`, coloured by zone. Evidence: `Renders/phase2_blockout_camera.png`.
  - **Visible ground:** x ±17.8, so the W/E strips are about 3 m and props there stand sideways.
  - **Arena:** fully unobstructed. Only the two overhead bulb strings cross it, and they will be thin.
  - **Modular / instancing:** the sidewalk is a 4 m module (`SM_SidewalkBlock` ×16 instances), and repeated props are instanced (linked mesh data in Blender, prefabs in Unity).
  - **LOD decision:** none. The camera is fixed, so screen size never changes; recorded per environment-artist "LOD planning".
- **Phase 3 Modeling: PASS** (environment-artist, prop-artist, vehicle-artist).
  - **Props:** 31 individual SM_ props in `city_props.py`, built in live Blender into `COL_PropLibrary`.
  - **Budget gate:**
    - First run: 2 FAIL (BalloonCluster 211 > 150, Planter 183 > 150). Fixed by modelling, not by raising the budget: one string bundle and 20-face balloons; one wide planting instead of two. Re-run: 0 FAIL.
    - Largest props: Facade_C 526, Facade_A 502, BulbString_A 734 (L 1500).
    - Placed scene: 9,641 tris against a budget of 30,000.
  - **Vehicle split decision:** vehicle-artist splits body/wheels/glass/lights into separate objects. Here the trucks, scooters and bikes are static set dressing (nothing spins and no glass sorting), so each is one mesh with a Colors + Glow slot.
  - **Silhouette review:** prop sheet looked at in Blender; large props read (facades, arch, stage, both trucks, tents, shelter). Small props are judged at gameplay distance in phase 7.
- **Phase 4 Cleanup/topology: PASS.** Two kit bugs found by the gate and fixed in `fest_kit` (shared with the street festival):
  - **Loose edges:** the hidden-face cull left 2–165 loose edges per prop. These are now deleted.
  - **Twisted/flipped tubes:** tube rings re-chose their frame per point, so bends flipped or twisted (CrowdBarricade 14 flipped faces). Tubes now use parallel transport.
  - **ExitArch:** had 20 degenerate faces (zero-length joint tubes) and 14 internally capped arc pieces. It is now one banded tube using the new `tube(sw_fn)`.
  - **Final audit:** closed-mesh normal flips 0, loose verts/edges 0, degenerate faces 0.
  - **Naming:** materials `MAT_City_{Colors,Glow,Plaza,Street}`, textures `T_City{Colors,Plaza,Street}_BC.png`. Was CityColors / CityColors.png.
- **Phase 5 UVs: PASS** (uv-workflow).
  - **Atlas layout:** palette atlas with one UV per part and swatch, placed inside the 8x4 cell's 14 px margin. Audit: 0 faces with more than one UV, 0 outside the margin. 27 of 32 cells are used by 4,135 faces; the layout is documented in `city_palette.py`.
  - **Texel density:** uniform by construction, because the shader projects 228 px / 2.2 m = 104 px/m. That is slightly below the skill's background tier (128–256), but the camera only resolves ~50 px/m, so texture is about 2x screen (mip ~1). Kept as is.
  - **Seams:** none (one UV per part).
  - **Overlap:** intentional (palette atlas).
  - **Pack efficiency:** n/a for a palette atlas.
  - **Arena and street:** keep real 0–1 / 8 m UVs.
  - **Lightmap UVs:** not needed (realtime lighting only, no baked GI).
- **Phase 6 Materials: PASS** (materials).
  - **Masters:** 2 masters shared by every prop: `MAT_City_Colors` (cel bands, palette projection) and `MAT_City_Glow` (emissive neon/bulbs). Ground adds `MAT_City_Plaza` / `MAT_City_Street`. Max 2 slots per prop, within the standard-prop budget of 1–2.
  - **Vertex colour "Sway":**
    - R: sway weight
    - G: phase (also the candle flicker for glow)
    - B: pendulum / flutter
    - A: flat-part flag (derivative facets)
  - **Preview materials:** Blender preview toon (Shader-to-RGB, 3 steps, true-normal facets) is assigned. Unity uses the Festival Cel/Glow shaders.
  - **Evidence:** `Renders/phase3_6_propsheet_{large,small}.png`, taken with materials. The target-lighting test is in phase 8.
- **Phase 7 Set dressing / assembly: PASS** (set-dressing, scene-assembly).
  - **Instances:** 73 instances (linked mesh data) in `COL_Geo_{Ground,North,South,West,East,Overhead}`, plus 43 socket lights in `COL_Lights`.
  - **Story beats:**
    - North: DJ set about to start (stage, speakers, balloons) and trucks serving.
    - West: commuter corner taken over (shelter, vending, bins, bikes).
    - East: food court (tents, picnic sets, scooters).
    - South: road closure (barriers, cones, barricades, planters, benches, A-frames).
  - **Wear cue:** new individual prop `SM_LitterPatch` ×3 where queues formed, plus confetti in the floor paint.
  - **Hand-placed variation:** barriers and barricades yawed −4..+5°.
  - **Camera check** (`Renders/phase7_dressing_camera.png`):
    - The arena is clear; the south edge stays low; tent roofs only touch the outer boundary strip.
    - Defect caught by the director: the 1.8 m scale capsule stood in the arena. `COL_Reference` is now hidden for viewport and render, and it is not in the export set.
- **Phase 8 Lighting / lookdev: PASS** (lighting, lookdev). EEVEE in-situ rig through `CAM_Battle`, one variable per pass.
  - **Light rig:**
    - `LGT_Key_BlueHour`: sun from behind the camera (same key direction as the street festival, so the kit's culling stays valid).
    - `LGT_Rim_Storefronts`: low warm sun from the north, no shadows, motivated by the lit storefronts; gives separation.
    - 43 socket point lights named `LGT_[Kind]_[Instance]_[n]`, each sitting on a visible fixture (lamp head, neon sign, window, stage can, bulb).
    - Volumetrics considered and rejected: arena readability comes first.
  - **Pass 1** (`Renders/lookdev_pass1.png`): reads well, but too bright and neutral for blue hour; neon and bulbs don't pop. Overall value 107.8.
  - **Pass 2** (light, `Renders/lookdev_pass2.png`): key 2.6 → 1.9 and bluer. Neon and bulb pools now read. Grayscale arena 77 vs north 127; the arena is slightly too dark for fighters.
  - **Pass 3** (material, `Renders/lookdev_pass3.png`): plaza asphalt base 0.36 → 0.43, arena value 89 (mid). Stopped here because it reads.
  - **Checklist:**
    - Values read in grayscale.
    - Emissives are controlled (not blown).
    - Edges catch light: cel rim plus ink.
    - No pure black/white traps.
- **Phase 9 Optimization: PASS** (asset-optimization). Evidence: `Renders/phase9_audit.json`.
  - **Scene totals:** 9,893 tris (budget 30,000) and 11,042 estimated GPU vertices after Unity's normal/UV splits (budget 35,000). For comparison, the street festival is 27,742 tris / 32,394 verts.
  - **Per prop:** every prop is within its tier (build gate). Top GPU vertex users: Facade_C 543×2, Facade_A 514×2, BulbString_A 685.
  - **Audit result:** 0 issues across naming (SM_ / MAT_), unused material slots, and applied transforms (rot 0, scale 1 on the library).
  - **Instancing:** 73 instances share 33 meshes.
  - **Non-manifold:** open borders are intentional; faces that neither the camera nor the sun can reach were removed at the placed yaws. Closed-mesh normals were audited in phase 4.
  - **LODs:** none. The camera is fixed, so screen size never changes (decision logged in phase 2).
  - **Collision:** decorative props get no colliders. The arena gets box colliders (floor and four walls) in the Unity build, as in the street festival.
- **Phase 10 Export: PASS** (unity-export).
  - **Format:** FBX, the project convention (street festival). Settings:
    - `-Z` forward, `Y` up
    - baked space transform
    - `FBX_SCALE_UNITS` (1 Unity unit = 1 m)
    - normals only, no tangents, linear vertex colours
  - **Output:** 33 FBX in `Assets/Art/CityFestival/Props` from the live session, plus `CityLayout.json` (73 placements in Unity space, with zone tags).
  - **Re-import test** (headless Blender):
    - all 33 files match the library bounds within 2 mm
    - LGT_ socket names and positions match
    - materials are only `MAT_City_*`
  - **Unity build code:** the street festival builder was refactored into a shared `Assets/Art/Themes/Editor/ThemeSceneBuilder.cs` with a per-theme `Theme` config. `StreetFestivalBuilder` and the new `CityFestivalBuilder` only hold their settings, so future themes reuse the same build.
- **Phase 11 Unity: PASS** (unity-export).
  - **Regression first:**
    - The shared `ThemeSceneBuilder` rebuilt the street festival with identical results: 80 objects, 32,394 verts, 27,742 tris.
    - `CityFestivalBuilder` built `Assets/Scenes/CityFestival.unity`: 73 objects, 11,033 GPU verts (Blender estimate 11,042), 9,893 tris.
  - **Defect caught on the Unity capture:**
    - The bulbs (~6 px) were swallowed by the 3 px HarborInk silhouette and read as dark dots.
    - Fix: new `MAT_City_GlowSoft` (slot 2 on the bulb strings), with the DepthOnly/DepthNormals passes disabled so the ink pass never sees the bulbs. Valid because depth priming is off on PC_Renderer and Mobile_Renderer.
    - Re-checked on the capture: the bulbs glow.
  - **Per frame** (Play mode, Game view, `frames`):
    - CityFestival: 39,508 verts, 34,478 tris, 217 draw calls, 37 SetPass, 150 shadow casters.
    - Target <= 120,000 verts.
    - Reference, StreetFestival: 115,393 verts / 99,614 tris.
  - **Evidence:** the original phase 11 captures were overwritten by the revision 1 rebuild (fixed file names at the time) and are lost. The surviving captures `Renders/unity_view_20261123-231112.png` and `Renders/unity_floor_debug_20261123-231112.png` show the post-revision floor. The builder now writes time-stamped captures.
- **Phase 12 QA: SHIP WITH NOTES** (qa-review, plus an independent code review).
  - **Screenshots:**
    - Battle-camera beauty: Unity (original capture lost, see phase 11), `Renders/lookdev_pass3.png` (Blender)
    - 3/4 hero angle: `Renders/qa_three_quarter.png`
    - Wireframe overview: `Renders/qa_wireframe_camera.png`
    - Top-down floor: Unity (original capture lost, see phase 11)
  - **Builder's own verdict (2026-11-23):** SHIP WITH NOTES. This was self-approved, so it does not count as the gate; see the next line.
  - **Visual QA (independent):** SHIP WITH NOTES (reviewer agent, 2026-11-24; it saw only the brief, the captures, the checklist and the measured numbers).
    - **0 blockers.** Budgets pass; no floating props, z-fighting or stretched textures.
    - **Major:** the overhead bulb string crosses the whole arena about 1/3 down (`Renders/unity_view_20261123-231112.png`). It is close to the camera, so it will draw over fighters in the north half. The phase 2 decision ("thin, acceptable") is now open; the user decides.
    - **Minor:**
      - The two picnic umbrellas exceed the south 1.1 m rule. They sit at the south-east corner and do not cover the arena.
      - The manholes and the dark stains in the plaza paint read like holes or shadows.
      - The bike rack and the scooter row read as dark scribbles at this camera.
      - The ice-cream truck is pale against the pale shopfront behind it.
      - The stage deck is a muddy orange in Unity but brown in the Blender preview.
      - The stage stairs touch the north arena line.
    - **Notes:** arena mean value 0.32, emissive max 0.82 (not blown); the 2 balloon clusters are outside the battle frame; the bottom ~130 px of the frame is empty road.
  - **Independent code review:** 0 blockers, 3 defects, all fixed and re-verified.
    - The bridge `play` reopened the street festival even after `cityopen`. It now plays the open scene (verified: `cityopen` + `play` gives playing=True, scene=CityFestival).
    - `place()` re-runs leaked light datablocks, giving `.00n` light names. `wipe()` now removes orphan lights, and socket names drop Blender's suffix. Verified: 45 lights, 0 bad names after two re-runs.
    - Tube corners were about 30% thin at bends. Fixed with a mitre stretch along the bend direction (`fest_kit`). Closed-mesh normal audit: only 2 hits, both on single-quad litter cards, which were checked directly (all 9 face up).
  - **Final numbers:**
    - Scene: 9,893 tris and 11,025 GPU verts against 30,000 / 35,000.
    - Per frame: 39.5k verts / 34.5k tris against a 120k target.
    - FBX re-import: 33/33 match.
  - **Validation checklist** (validation-checklist.md):
    - **Scale/transform:** 1 m units, floor pivots, -Y front. Transforms applied.
    - **Topology:** 0 loose, 0 degenerate, 0 flipped (closed audit). Open borders are intentional (camera/sun cull).
    - **UVs:** palette atlas, 1 UV per part inside the margins.
    - **Materials:** 2 masters + ground + GlowSoft, all `MAT_`. Textures named `T_*_BC`.
    - **Organization:** `COL_` hierarchy, `SM_` / `LGT_` / `CAM_` names. Reference collection hidden.
    - **Performance:** within budget; 73 instances of 33 meshes.
    - **Export:** FBX verified in Blender and in the Unity build.
    - **Game-ready:** silhouettes read at the battle camera; the arena is clear; box colliders cover the arena only.
  - **Notes, not blockers:**
    1. East tent roofs overlap the outer boundary strip of the arena slightly (outside the playable area).
    2. The Blender preview shows flat swatches. The painted texture is a Unity shader feature (FestivalSurface).
    3. The shared `fest_kit` fixes (loose edges, tube frames and mitre) reach the street festival only on its next export; its current FBX are unchanged (rebuild regression: identical).
    4. No concept image: Codex quota (until 2026-11-27). Designed from the brief without a reference image.
- **Revision 1 (user): battle floor looked awkward.**
  - **Changes:** removed the centre mural and the zebra crossings near the corners. The yellow lane dashes now run through the middle instead of stopping at the mural gap, and confetti no longer avoids the centre.
  - **Kept:** the white boundary line, worn lane dashes and manholes.
  - **Scope:** texture only (`city_textures.py`, then `T_CityPlaza_BC.png`). Reloaded in the live Blender and rebuilt in Unity.
  - **Process note:** this revision was first applied without re-running the gates; the evidence below was added afterwards (2026-11-24) when the gate check was introduced.
  - **Before:** `Renders/lookdev_pass3.png` (Blender, CAM_Battle, mural + zebra crossings). The pre-revision Unity capture was overwritten and is lost.
  - **After:** `Renders/rev1_after_blender.png` (Blender, same camera and settings), `Renders/unity_view_20261123-231112.png` and `Renders/unity_floor_debug_20261123-231112.png` (Unity).
  - **Docs updated:** brief layout table (arena floor row), phase 1 note, `city_textures.py` docstring.
  - **QA (independent):** SHIP WITH NOTES (reviewer agent, 2026-11-24).
    - **Request done.** A pixel compare in Blender shows changes only at the centre mural and the four corner crosswalk groups. The Unity texture has neither.
    - **Unintended changes:** none.
    - **Floor readability:** variation across the arena halved (std 0.085 → 0.040), so the floor is calm and the boundary still reads on all four sides. It is a little flat.
    - **Open question:** the reviewer asks whether "중앙의 문양" also meant the yellow centre dashes. They were kept.
    - **Reviewer note on timing:** "no Unity capture after the revision". This is answered by the timestamps: `T_CityPlaza_BC.png` was written at 23:10:58 and the Unity capture at 23:11:12, so the capture shows the revised floor.
- **Measurement note (2026-11-24): where the per-frame vertices come from** (`FrameVariantProbe`, Play mode, 90-frame average).
  - Breakdown: shadows ≈ 17.7k (45%), depth prepass ≈ 10k (URP Depth Texture), forward ≈ 11k, particles ≈ 0.9k, ink outline ≈ 0.
  - Static batching is already on and does not reduce GPU vertices. The cheapest lever is the number of shadow cascades or the shadow distance in the shared `PC_RPAsset`. Not changed; awaiting the user.
- **Revision 2 (user: "고쳐" — fix the independent QA findings of 2026-11-24).**
  - **Scope:** phases 3 (stage, truck, scooters, bikes, picnic set), 6 (plaza texture), 7 (layout), 10 (export), 11 (Unity), 12 (QA). The yellow centre dashes were kept: the user did not answer the reviewer's question, and the floor is already plain.
  - **Changes:**
    - **Bulb string:** the front string `SM_BulbString_A` no longer crosses the arena. It is now a 13 m string hung twice, along the West and East lamp pairs (yaw 90).
      - Found on the way: the string meshes already include their 5.3 m top, but the layout added z 4.3 / 4.6 on top. The strings hung at about 9.6 m, which is why the front one projected into the middle of the arena.
      - The side strings now sit at the lamp heads. The back string B is unchanged: it projects onto the storefronts and nothing flagged it.
    - **Picnic sets:** no parasol (they stand in the south strip, 1.1 m rule). A cooler box was added instead.
    - **Plaza floor:** repair patches 8% → 2.5% with soft edges; manholes are now a light cover instead of near-black (`city_textures.py`, plaza only).
    - **Bike rack / scooter row:** parts are now ≥ 4.5–8 cm.
      - Bikes: solid disc wheels with light hubs, light rack hoops, red / cyan frames.
      - Scooters: a painted parking bay, light stems.
    - **Ice-cream truck:** pink body with a white stripe; the scoop is now cyan.
    - **Stage:** slate deck instead of wood; the stairs run along the deck front and end on the sidewalk edge (y 6.5).
    - **Found on the way: sunken props.** Props on the 0.15 m sidewalk slab stood at z 0, sunk 15 cm (which buried the scooter and bike wheels). Props that stand fully on a slab now sit on it (`city_layout.py`); props straddling the slab edge (tents, facades) stay on the road.
  - **Re-verify:**
    - **Build gate:** 0 FAIL. Scene tris 9,833 (budget 30,000).
    - **Topology:** 0 loose verts/edges and 0 degenerate faces on the 6 changed props.
    - **FBX re-import:** 33/33 within 2 mm (new reusable `city_fbx_check.py`).
    - **Unity:** 74 objects, 10,900 GPU verts, 9,833 tris.
    - **Per frame** (FrameVariantProbe, all on): 39,300 verts / 34,507 tris / 221 draw calls.
  - **Process note:** the first after-render was taken before `world()` and came out dark: `place()` wipes `COL_Lights`, which includes the key and rim. It was deleted and re-rendered after `world()`. That order is in the `city_scene.py` docstring.
  - **Docs updated:** brief layout table (North arch, South picnic tables, East, Overhead rule), `city_layout.py` docstring and overhead comment, prop comments in `city_props.py` / `city_textures.py`; Unity builder comment on time-stamped captures.
  - **Before:** `Renders/rev2_before_blender.png`, `Renders/unity_view_20261123-231112.png`
  - **After:** `Renders/rev2_after_blender.png`, `Renders/unity_view_20261124-121034.png`, `Renders/unity_floor_debug_20261124-121034.png`
  - **QA (independent):** SHIP WITH NOTES (reviewer agent, 2026-11-24).
    - **Items 1, 2, 5, 6, 7 fixed:** the arena is clear of the string; no parasols; the magenta truck separates; slate deck; stairs stop on the sidewalk.
    - **Item 3 partly fixed:** the manholes and patches are fixed, but the south-west lamp's realtime shadow lands in the arena as a detached dark blob (`Renders/unity_view_20261124-121034.png` ≈ 300–360, 685–740).
    - **Item 4 partly fixed:** the scooters read now; the bikes read as a pile of dark solid wheels.
    - **Minor regressions:** the side strings' wire cuts vertically through the bus shelter roof and the east tent canopies; confetti on the south road outside the arena (SE); a two-tone band on the stage deck.
    - **Blockers / majors:** none.
    - **Open, for the user:** whether to run a revision 3 for the lamp shadow, the bike tyres and the side-string routing.
- **Revision 3 (user): "모든씬의 카메라와 앞으로 만들 카메라세팅도 기본값으로 너허둬" - the camera the user set by hand in the Street Festival scene becomes the default for every battle scene.**
  - **Changes:** battle camera ortho (half-height 10.6, pitch 43.8 deg, at (0, 26, 25.05)) → perspective, vertical FOV 27 deg, 48 deg down, at (0, 26, 23.2). One source: `Assets/Art/Themes/BattleCameraDefaults.cs`; `ThemeSceneBuilder` builds with it; the editor bridge command `camdefaults` applied it to the City / Street Festival and Apricot Harbor plaza scenes (Main Camera + Cinemachine camera, Brain on, scenes saved). Blender `CAM_Battle` (`city_blockout.py`) and the layout JSON camera block follow it.
  - **Effect on this theme:** the arena now spans almost the full frame width; the West / East strips and the outer storefronts are mostly off screen.
  - **Before:** `Renders/unity_view_20261124-121034.png` (last capture with the old camera; the first bridge before-captures came out black and were deleted)
  - **After:** `Renders/camera_after_CityFestival_20261125-105331.png`
  - **Docs updated:** brief target line and overhead rule (projection now ~0.9 h at screen centre, ~1.45 h at the top edge), `city_layout.py` docstring, brief template hard rule 3, project-overrides, realistic-imagine / theme-production / qa-reviewer / imaginer / realistic camera notes.
  - **Verification skipped (user instruction):** "캡처만 남기고 검수는 생략"
- **Revision 4 (user): "세기 반영되게 바꿔" - the key light's intensity now affects the Festival Cel surfaces.**
  - **Changes:** shared shader `Assets/Art/StreetFestival/FestivalCel.shader` (user decision on a shared asset). The main light's intensity used to be divided out (only its hue was kept), so the builder's `KeyIntensity` did nothing. Now key level = largest channel of colour x intensity; the half-light and lit bands and the rim glint rise above the shadow tint in proportion (1 = the painted tints as before, 0 = all shadow tint). Band thresholds unchanged. No scene, material or builder value changed. Capture-only bridge commands `celbefore` / `celafter` added to `FestivalEditorBridge.cs`.
  - **Effect on this theme:** key intensity 0.85 (colour (.66,.74,1)) now applies: lit and half-lit surfaces are a little darker. Mean RGB 61.4/62.9/105.0 → 58.9/59.8/102.1 (8-bit); shadow areas unchanged.
  - **Before:** `Renders/keylight_before_CityFestival_20261126-172228.png`
  - **After:** `Renders/keylight_after_CityFestival_20261126-172309.png`
  - **Re-verified:** no geometry, layout or material change, so G2-G5 numbers are untouched; shader compiled without errors in the open editor.
  - **Docs updated:** `.agents/skills/blender-director/references/style/unity-look.md` (key light rows), `docs/style-improvement-plan.md` (problem row), shader comments.
  - **Region means (8-bit RGB, before → after):** arena lit floor (400,350)-(1500,800) 61.1/72.7/128.2 → 57.5/68.0/124.0; north props 91.5/76.3/106.5 → 89.8/74.4/104.8; south strip (mostly shade) 33.7/29.9/57.2 → 32.6/28.6/56.4. Difference ×8: `Renders/keylight_diff_x8_CityFestival_20261126-172309.png`.
  - **QA (independent):** SHIP WITH NOTES - no blocker or major; changes only as expected, no banding, blow-out, black areas or bloom change; arena still readable. Findings: unity-look.md line 35 still said KeyIntensity has no effect - fixed; whole-frame means only - fixed (region means + diff image above); City now about 4% darker than when approved, intent to confirm with the user - open (user). Carry-overs (same before and after): dark shadow smear inside the arena's left edge (x 60-160, y 650-720); north light pools reaching past the arena's top edge (x 1250-1400, y 250-330).
  - **Realistic-imagine (screen):** 위반 1건 (기존, 이번 변경과 무관) - round 1 agreed: imaginer and realistic both found only the pre-existing dark smear inside the arena's left edge (no visible caster; reads like a hole or oil stain), already in the before capture; no new or worsened item. Realistic: blue-hour read improved (neon and pools stand out more). Reported to the user, not fixed in this revision.
- **Revision 5 (user): 잉크 굵기 2.65로 통일 — 사용자 결정 "2.65로 통일 (Recommended)" (2026-11-27, 화풍 가이드 S3, A/B: `docs/ink-width-ab-20261127/`).**
  - **Changes:** `Assets/Art/CityFestival/Editor/CityFestivalBuilder.cs`의 `InkWidth`를 3.0에서 2.65로 바꾸고 다시 빌드했습니다(bridge `cityrebuild`). 다른 변경은 없습니다.
  - **Before:** `Renders/revision_before_CityFestival_20261127-105956.png`
  - **After:** `Renders/revision_after_CityFestival_20261127-110044.png`. 빌더 캡처는 `Renders/unity_view_20261127-110038.png`입니다.
  - **A/B captures (capture only):** `Renders/inkab_w1.50_CityFestival_20261127-105231.png`부터 `Renders/inkab_w3.10_CityFestival_20261127-105231.png`까지 6장입니다. 1.5 px와 3.1 px 사이에 바뀐 픽셀은 0.4 %입니다.
  - **Re-verify:** objects 74, GPU verts 10,900, tris 9,833(변화 없음). `MAT_City_Ink` `_Width`는 2.65입니다.
  - **Docs updated:** brief Materials line, `style/unity-look.md` 잉크 행과 테마 표.
  - **QA (independent):** SHIP WITH NOTES - Blocker, Major, Minor 모두 없습니다. Before/After는 굵기 외에 차이가 없습니다.
    - 기존 항목: 무대·스피커가 잉크 색에 가까운 짙은 면이라 외곽선이 안 보임(S4), 노란 차선 점선(S7, 브리프에 있음), 서쪽 바닥의 흐린 그림자 줄, 빛 웅덩이가 전투영역 북쪽 끝으로 번짐, 바리케이드 선 뭉침.
  - **Realistic-imagine (screen):** 위반 0건(신규).
    - 기존 항목(둘 다): 서쪽 바닥 x 55-165, y 650-725의 검은 자국이 구멍이나 기름처럼 읽힘. realistic이 고칠 가치가 가장 크다고 봄.
    - realistic 의견: 차선 점선 양 끝이 갑자기 끊김, 출구 아치 뒤가 가게 벽, 고깔이 흩어져 있음, 낮은 화분이 화분으로 안 읽힘.
    - imaginer: 이 브리프에 `## Zone map`과 `## Hard rules`가 없어 가장자리 판정이 약하다고 지적. 브리프에 있는 머리 위 장식이 화면에 보이지 않음.
- **Revision 6 (user): "ㄱㄱ" - move this theme to the shared cel shader (Uber plan, `docs/style-improvement-plan.md` section 4), with no change to the picture.**
  - **Changes:** `CityFestivalBuilder.cs`: `CelShader = "BGMaster/Theme Cel"`; the painted materials (`MAT_City_Colors`, `MAT_City_Plaza`, `MAT_City_Street`) now point at `Assets/Art/Themes/Shaders/ThemeCel.shader` (added in Steampunk Revision 3; with default properties it computes what Festival Cel computes, including the point-light pools). Applied with `ThemeSceneBuilder.RefreshMaterials` (material assets only); the scene file was not rebuilt or saved. No lighting fix yet (shadow cut, pool sum).
  - **Before:** `Renders/celparity_a2_CityFestival_20261127-144625.png` (second of two captures of the unchanged scene; first: `Renders/celparity_a1_CityFestival_20261127-144625.png`)
  - **After:** `Renders/revision_after_CityFestival_20261127-144817.png`
  - **Re-verified:** scripts and shader compiled without errors in the open editor. Pixel comparison, 1920x1080, pixels differing by more than 2/255: two captures of the unchanged scene 0.323 % (sway and flicker between frames); Before vs After 0.302 %. In-memory switch before applying: `Renders/celparity_b_CityFestival_20261127-144625.png`. Difference x8: `Renders/themecel_diff_x8_CityFestival_20261127-144817.png`. No geometry, layout or material value change.
  - **Not tested:** Mobile renderer (Forward), player build, static batching, SRP Batcher state of the new shader.
  - **Docs updated:** this entry; `.agents/skills/blender-director/references/style/unity-look.md` (shader rows).
  - **QA (independent):** SHIP WITH NOTES - no blocker or major. Minor (fixed): the brief's shader line still said Festival Cel - updated. Differences only on swaying parts (street-light banners, arch knots, tent edge, folded flags in the planters); light pools, cast shadows, cel bands, texture placement and glows match. Reviewer's limit - no difference image of the two unchanged captures, weak wide changes not visible at x8 - answered after the review: noise image `Renders/themecel_noise_x8_CityFestival_20261127-144625.png`; mean difference inside the pool regions is below the noise (pavement 0.55 vs 0.85 /255, truck front 0.11 vs 0.16, battle floor 0.00 vs 0.00). Out of scope, also in Before: overlapping pool blotches (style S1), some reaching inside the arena line. Style questions 9 and 10 not judged (no test-character or `_nopost` capture).
  - **Realistic-imagine (screen):** skipped - the change has no visible effect (Before vs After within frame-to-frame noise).
- **Revision 7 (user): "그냥 다 진행하고 맞춰. 중요한건 uber쉐이더전환이 현재의 비주얼을 깨면안되고 uber이니 범용적기능의 쉐이더여야함" - Theme Cel made general after an isolated design review, with no change to the picture.**
  - **Changes (shared shader and builder, all Theme Cel themes):** `Assets/Art/Themes/Shaders/ThemeCel.shader` and includes: theme-bound constants became properties with the old values as defaults - `_KeyResponse` (1), `_Bands` (.15,.17,.52,.545), `_Wind` (.94,.34), `_PaletteGrid` (8,4), `_GlassColor`, `_WaterColor`; lighting options `_ShadowStep` and `_PoolMerge` added, both off; point-light step values and the shadow cut moved to `ThemeStyle.hlsl`. `ThemeSceneBuilder.cs`: `Theme` fields `ShadeFloor`, `RimGlint`, `KeyResponse`, `Bands`, `ShadowStep`, `PoolMerge`, `Sway`, `Flutter`, `Wind`, `PaletteTile`, `PaletteGrid` are passed to the materials (null = shader default) instead of being reset to defaults; `CelShader` now defaults to Theme Cel. This theme sets none of the new fields, so its materials hold the same values as before.
  - **Before:** `Renders/revision_before_CityFestival_20261127-150632.png` (and `Renders/revision_before_CityFestival_20261127-150638.png`, the same unchanged scene 6 s later, for the frame-to-frame noise)
  - **After:** `Renders/revision_after_CityFestival_20261127-150829.png`
  - **Re-verified:** shader and scripts compiled without errors in the open editor; materials re-applied with `ThemeSceneBuilder.RefreshMaterials`. Pixel comparison, 1920x1080, pixels differing by more than 2/255: the two Before captures 0.239 %; Before vs After 0.211 %. Difference x8: `Renders/themecel2_diff_x8_CityFestival_20261127-150829.png`. Scene file not rebuilt or saved.
  - **Not tested:** Mobile renderer (Forward), player build, static batching, SRP Batcher state; `_ShadowStep` and `_PoolMerge` switched on (no theme uses them yet).
  - **Docs updated:** this entry; `.agents/skills/blender-director/references/style/unity-look.md`; `docs/style-improvement-plan.md` section 4.
  - **QA (independent):** SHIP WITH NOTES - no blocker, major or minor. Differences only on swaying parts (four street-light banners, two arch ornaments, the cloths in two planters, a tent edge); light pools, cast shadows, cel bands and rim, texture placement, outlines and glows match. Reviewer's limit: no Before-vs-Before difference image (added after the review: `Renders/themecel2_noise_x8_CityFestival_20261127-150638.png`). Carry-overs, also in Before: overlapping pool edges on the pavement, some inside the arena's north line (style S1); a dark shadow strip at the arena's lower left.
  - **Realistic-imagine (screen):** skipped - the change has no visible effect (Before vs After within frame-to-frame noise).
