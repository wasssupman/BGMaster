# Production Brief: CartoonSubway

## Request

> 셀셰이딩 + 카툰풍의 지하철 테마를 만들어

## Answers

User: "권장안대로 진행해." (2026-11-28) — every recommended default accepted.

- **Battle area:** 24 × 14 m (user, recommended default)
- **World:** 도심 깊은 곳의 오래된 환승역. 타일 벽, 둥근 아치 천장, 노선 색 띠, 역명판. 낡았지만 정돈된 곳이고, 막차가 끊긴 뒤라 사람이 없음.
- **Must-haves / exclusions:** 꼭: 전동차 1편성, 스크린도어 없는 개방형 승강장 가장자리(노란 점자 블록), 기둥 줄, 역명판, 노선도, 개찰구로 올라가는 계단·에스컬레이터, 자판기, 벤치. 제외: 사람, 글자가 많은 실제 광고, 실제 노선 로고·브랜드.
- **Time of day / mood:** 막차 뒤 새벽 1시. 형광등이 군데군데 깜빡이고, 차갑고 하얀 빛에 노선 색(주황)을 포인트로 씀. 외곽선이 굵은 셀셰이딩 카툰.
- **Cinematic moment:** 시작: 터널 속에서 전조등 빛이 먼저 비치고 전동차가 바람을 일으키며 들어와 섬, 문이 열림. 종료: 전동차가 출발해 터널로 사라지고 형광등이 하나씩 다시 켜짐.
- **References:** 없음. 프로젝트 화풍 시안(`style_guide_sheet.png`, `style_guide_modern.png`, 레퍼런스 게임 Wanderburg, Lost Castle 2)을 기준으로 함.

## World plan

Axes: +X = 화면 오른쪽, +Y = 화면 위(카메라에서 먼 쪽), Z up. The battle camera looks toward +Y from the 화면 아래 side, about 48° down.

- **The 100 × 100 m world:** one long underground station box, cut away for the battle camera.
  The island platform runs the full 100 m along X, 20 m deep (Y −10 … +10), floor at Z 0.
  A track trench lies on each side of it (Y +10 … +15 far track, Y −15 … −10 near track, rail top at Z −1.1).
  Beyond the far track stands the tiled far wall (Y +15 … +16, 9 m high); beyond the near track a low dark wall.
  Both ends (X ±50) close into tunnel portals; each tunnel runs 30 m out past the box for the cinematic.
  Everything beyond the walls (Y > 16, Y < −16) is solid rock/void: dark ground at Z −1.1 out to the 100 m edge.
- **Ground under the battle area:** the platform floor itself, centred at (0, 0): 24 × 14 m (X −12 … +12, Y −7 … +7).
  A single pale grey-green painted floor colour (worn terrazzo), with a few big soft tone patches and a worn walking path
  toward the stairs; no tile lines. The yellow tactile strip runs along both platform edges (Y ±9.4 … ±10), 2.4 m
  outside the battle area, so it frames the fight without being a border.
- **Around it:**
  - 화면 위 구역: far platform edge with the yellow strip, the far track trench, then the tall far wall — white tiles
    painted as a flat colour field, a broad orange line band at 2.5 m, the station-name board (shapes only, no
    readable text), a line map panel, two blank poster frames, a wall clock. When the train stands here it is the
    biggest mass at the top edge of the frame.
  - 화면 왼쪽 구역: the stair + escalator block up to the concourse (X −20 … −32), with a glass-sided lift shaft,
    then columns and the platform running on to the left tunnel portal.
  - 화면 오른쪽 구역: a bench pair and a vending machine (the one warm-orange light accent) against the column at
    X +16, a trash bin and a maintenance corner (mop bucket, wet-floor sign, cones), then the right tunnel portal
    with its red/green signal lights. The train arrives from here.
  - 화면 아래 구역: the near platform edge and yellow strip, the near track trench in deep shadow, a low wall —
    the dark framing mass at the bottom of the frame.
  - Overhead: the vaulted ceiling with ribs and hanging fluorescent fixtures exists only outside the battle camera's
    view (over X < −14 and X > +14 and over the tunnels) so the battle camera sees the floor; the low cinematic
    shots see the vault.
- **Columns:** a row of thick square columns on the platform centreline at X ±16, ±28, ±40 (none inside the battle
  area), each with an orange band and a small hanging sign.
- **Landmark:** the right tunnel portal — a big dark arch in the far wall's end with a red/green signal head,
  where the headlight glow first appears; plus the station-name board on the far wall, framed by the orange band.
- **Light:** cool white fluorescent overall, one light pool over the battle area centre, a couple of fixtures
  flickering at the edges; orange accents only from the line band and the vending machine; tunnels in blue-black.
- **Place inventory (30+):**
  1. rails 2. concrete track bed with sleepers 3. overhead catenary wire and hangers 4. track-side drain gutter
  5. yellow tactile strip 6. platform-edge white warning line 7. rubber gap filler at the edge 8. square columns with
  orange bands 9. vaulted ceiling ribs 10. hanging fluorescent fixtures (some flickering) 11. station-name board
  (graphic shapes only) 12. line map panel 13. wall clock 14. blank poster frames 15. orange line band on the tiles
  16. stairs with handrails 17. escalator pair 18. glass lift shaft 19. benches 20. vending machine 21. trash and
  recycling bins 22. fire extinguisher cabinet 23. emergency phone box 24. CCTV cameras 25. PA speakers
  26. hanging LED destination board (glowing bar, no text) 27. green exit pictogram light 28. tunnel portals
  29. signal heads (red/green) 30. cable trays along tunnel walls 31. ventilation grilles 32. track-side distance
  markers 33. maintenance cart parked in a siding niche 34. mop bucket and wet-floor sign 35. traffic cones
  36. water stains and a drip puddle 37. scattered newspaper sheets (few, for the train wind) 38. the train:
  4 cars × 18 m, rounded cab front with two headlights, sliding doors, orange stripe.
- **Cinematic plan (Timeline + Cinemachine):**
  - **Shot 1, arrival (0–3 s):** low camera inside the right tunnel, looking along the far track toward the
    platform. Headlight glow grows on the tunnel walls and cable trays, the signal turns green, then the train
    cab fills the frame and rushes past. Needs: right tunnel interior (30 m), cable trays, signal head, train cab
    front with headlight cones.
  - **Shot 2, braking (3–6 s):** side dolly along the platform at knee height, the cars sliding past and slowing,
    newspaper sheets lifting in the wind, fixtures flickering. The train stops; the doors slide open.
    Needs: 4 cars with door animation, newspaper cards, flicker on the fixture emissives, vaulted ceiling and columns.
  - **Shot 3, into battle (6–8 s):** crane up and back from the open doors to the fixed battle camera.
  - **Shot 4, ending:** from the battle camera the doors close, the train pulls out into the left tunnel, and the
    dead fixtures come back on one by one. Needs: left tunnel portal and interior, fixture light sequence.

## Concept

`Renders/concept_20261128-152211.png` (Codex, prompt `Source/codex_concept_prompt.md`, style guide images
`style_guide_sheet.png` and `style_guide_modern.png` attached). Shows the battle-start state: the train standing at the
far track with its doors open.

Where the image and the world plan differ (shown to the user with the image):
- 먼 벽 타일에 줄눈이 그려져 있음. 계획은 줄눈 없는 단색 면(옅은 얼룩 정도).
- 화면 오른쪽 터널 입구가 먼 벽 안쪽에 붙어 보임. 계획은 승강장 끝(X +50)의 터널 입구이고, 전투 카메라에서는 오른쪽 깊은 곳에 일부만 보임.
- 천장 형광등은 화면 양쪽 위에 둘만 있음. 계획과 맞음(전투영역 위에는 천장 없음).

User: "권장안대로 진행해." (2026-11-28, 컨셉 승인. 줄눈 없는 벽, 승강장 끝 터널 입구는 계획대로)

## Log

- 2026-11-28 scene-refine: 요청 기록, 질문 한 번에 드림. 사용자: "권장안대로 진행해." 세계 계획 작성.
- 2026-11-28 scene-refine: Codex 컨셉 `Renders/concept_20261128-152211.png` 생성, 사용자 승인 대기.
- 2026-11-28 scene-refine: 사용자 컨셉 승인 ("권장안대로 진행해."). theme-production 시작.
- 2026-11-28 theme-production 1 (blockout + assets): `Source/subway_scene.py` + `Source/subway_kit.py` in the live
  Blender (port 9878), `CartoonSubway.blend`. 33 library meshes, 97 placements, every face UV-mapped into a painted
  texture. Textures: 13 Codex paintings (`Source/tex_prompts/*.md`, style guide + concept attached) ->
  `Textures/raw/`, fitted by `Source/fit_textures.py` into 9 textures up to 2048 px + one glow swatch strip.
  Layout adjustments made for the fixed battle camera (it sees floor Y -10.6 .. +17 and only the lowest 1-2 m of the
  far wall): platform edges at Y +9.4 / -9.6 (19 m deep, tactile strips 1.4-1.6 m outside the battle area), trenches
  3.4 m, near side wall cut to 2 m and no catenary over the near track (its wire read as a border line), name board /
  clock / LED board hang over the far edge strip, so they read in front of the train. Train: 4 cars x 17.4 m, cab cars
  at both ends, 32 separate door leaves.
- 2026-11-28 theme-production 2 (Unity): `Assets/Art/CartoonSubway/Editor/CartoonSubwayBuilder.cs` (shared
  ThemeSceneBuilder unchanged; this config re-imports its textures at 2048), scene `Assets/Scenes/CartoonSubway.unity`.
  Intro Timeline (12 s, play on awake): shot 1 platform-end camera into the right tunnel (red signal, headlight glow,
  cab passes), shot 2 knee-height dolly along the braking train, doors open at 8.2 s, shot 3 crane blend to the battle
  camera; vault ceiling active only until 9.2 s. Outro Timeline (8 s): doors close, train leaves into the left tunnel,
  three dead fluorescent tubes come back on at 4.2 / 5.0 / 5.8 s. Stats: 97 renderers, 8,420 GPU vertices,
  4,576 triangles (vault and tunnels included).
  Captures: `Renders/unity_battle_20261128-154335.png`, `Renders/cine_20261128-154335_*.png` (8 frames, sheet
  `Renders/cine_sheet_20261128-154335.png`), `Renders/cinematic_20261128-154335.mp4` (20 s, intro + outro),
  `Renders/compare_concept_vs_unity_20261128-154335.png`.
  Found and fixed: the first Unity run reopened the scene after the shared build and every later render came out black
  (volume stack unset); those black files were removed. Edge strips built from 10 m pieces drew ink lines at the
  joints; now one quad each.
- 2026-11-28 theme-production 3: draft shown to the user. User: "초안 자체는 좋음. 이어서 진행해." (they had the
  project open in the Unity editor, so builds now go through `Editor/CartoonSubwayBridge.cs`
  (`Library/CartoonSubwayBridge/subrebuild|subvideo|subopen.cmd`) instead of batch mode).
- 2026-11-28 polish 1 (the rough points listed with the draft):
  - open doors: new Codex painting `Textures/raw/interior.png` (prompt `Source/tex_prompts/interior.md`) ->
    `T_SubInterior_BC`, self-lit (glow shader, gain 1.0) on the vestibule walls; the car point lights were removed
    (they drew round light discs on the outside of the body side).
  - lift shaft clad in the column tiles (the dark glass read as a blue box).
  - mood: ambient a little lower, vignette .36 -> .42, light pool 5 -> 7, fluorescent range 6.5 -> 5.
  - cinematic: two newspaper sheets in front of the braking-shot camera are lifted by the train wind (3.6-7.6 s);
    shot 4 camera moved onto the edge strip so the column at x -29 stays out of frame.
  - checked, no change: the vault switching off at 9.2 s is not visible (the camera does not see the ceiling then).
  Captures: `Renders/unity_battle_20261128-162733.png`, `Renders/compare_concept_vs_unity_20261128-162733.png`,
  `Renders/cine_sheet_20261128-162733.png` (+ `cine_20261128-162733_*.png`), `Renders/cinematic_20261128-162733.mp4`.
  Stats unchanged: 97 renderers, 8,420 GPU vertices, 4,576 triangles.
- 2026-11-28 polish 1 shown to the user. User: "1. 키워 2. 글자는 보일 필요 없음 3. 더해" (1 = right-side props
  bigger, 2 = the signs need not be readable: hanging boards stay as they are, 3 = stair / escalator detail).
- 2026-11-28 polish 2:
  - right-side props 1.3x in the mesh (bench, trash bin, wet-floor sign, cones; `PROP_SCALE` in subway_scene.py);
    the vending machine keeps its size.
  - signs: no change (user 2).
  - stairs: yellow nosing on every step, a brass centre rail on posts and a brass rail on the outer wall; escalator:
    40 metal steps with the new Codex tread painting (`Textures/raw/escalator.png`, prompt
    `Source/tex_prompts/escalator.md` -> `T_SubEscalator_BC`, grooves + yellow nose band + brass strip), a comb plate
    at the foot, black rubber handrails on its balustrades (the old flat handrails sat inside the stairs: found and
    fixed).
  Captures: `Renders/unity_battle_20261128-165552.png`, `Renders/compare_concept_vs_unity_20261128-165552.png`,
  `Renders/cine_sheet_20261128-165552.png` (+ `cine_20261128-165552_*.png`), `Renders/cinematic_20261128-165552.mp4`.
  Stats: 97 renderers, 9,808 GPU vertices, 5,348 triangles.
- 2026-11-28 polish 2 shown to the user. User: "더 다듬어봐. 여기는 지하철 전투씬이다."
- 2026-11-28 polish 3 (read as a battle stage, not a quiet station):
  - stage floor: new Codex painting `Textures/raw/floorhero.png` (prompt `Source/tex_prompts/floorhero.md`; first
    try `floorhero_try1.png` was too faint) over X -18 .. 18 -> `T_SubFloorHero_BC`: lit middle, darker grimy rim,
    walking paths, scuffs, cracks, water-stain rings. Fit: its outer 7.5% (faded back to the base colour, read as a
    lighter frame) cropped off, value steps widened 1.8x for the battle camera, the plain floor beyond toned to its rim.
  - fight damage outside the battle area: a fluorescent fixture hanging from one snapped rod
    (`SM_FluoFixtureBroken`, x 15 far edge), a knocked-over cone, concrete chunks at two column feet (`SM_Rubble`).
  - darker framing: the cut top of the near wall is dark tunnel concrete; ambient .27 -> .24, contrast 12 -> 16.
  - found and removed: the 9 m light-pool spot drew nothing (the cel pools only band within ~3 m of a light).
  Captures: `Renders/unity_battle_20261128-172151.png`, `Renders/before_after_polish3_20261128-172151.png`,
  `Renders/compare_concept_vs_unity_20261128-172151.png`, `Renders/cine_sheet_20261128-172151.png`
  (+ `cine_20261128-172151_*.png`), `Renders/cinematic_20261128-172151.mp4`.
  Stats: 100 renderers, 10,572 GPU vertices, 5,748 triangles.
- 2026-11-28 polish 3 shown to the user. User: final polish list of 8 (compared with Lost Castle 2, Wanderburg and the
  harbor scene; shared shader commit 9d28655 now gives smooth point-light pools). Keep: the yellow strips round the
  battle area, the empty middle, the train wall at the top, the red vending machine; nothing on the 24 x 14 area; the
  shared battle camera unchanged.
- 2026-11-28 final polish (all 8, in the user's order):
  1. open doors: interior painting gain 1.3; a warm spot inside every door (16, `Door Lights` under the train), aimed
     out and down -> a warm pool per door on the edge strip; on with the doors in the intro, off in the outro.
  2. value: stage floor darkened toward left / right / bottom in the fit (lit middle kept), three ceiling-strip lights
     over the middle (light only, the ceiling is cut away), ambient .17/.20/.30, key .85, vignette .5.
  3. foreground: near platform edge 1 m up (Y -8.6) so the near trench shows; new Codex track painting with gravel
     ballast (`Textures/raw/track2.png`), five trackside lights; a near-black railing on the near wall and two
     near-black pillars at the bottom corners (unlit glow material, the near-black swatch).
  4. props: right side ticket machine, teal snack vending machine, news box, box stack (new Codex sheet
     `Textures/raw/propsD.png` -> `T_SubProps2_BC`) packed against the edge with the red vending (moved 0.4 m), bench,
     bin, cones; left: glass lift (painted glass panel, `propsE.png`) and a sign column with a line-colour board and a
     blade sign next to the stairs.
  5. floor: Codex decal sheet `Textures/raw/decals.png` composited by fit_textures.py at `Source/floor_layout.json`:
     boarding marks at the 8 doors over the stage, puddles round the cones / wet-floor sign, grime at the stair and
     lift feet and the walls (multiply, softened), three long panel joints (a full grid read as battle cells);
     newspapers smaller and grey, the near-edge sheet removed.
  6. colour: navy shadows (Shade .24/.28/.56), saturation +8, green exit sign (self-lit, `T_SubSigns_BC`) over the
     right end of the far strip as the third colour.
  7. roof band: a fluorescent row over the far track (12 lights) and a cable tray on the far wall; the name board is
     the orange line-colour board (no text).
  8. cinematic: end walls in station tiles, posters on the far and end walls, green signals deep in both tunnels,
     navy fills in the tunnels and under the vault, navy background instead of black (the shared shaders have no fog,
     so no fog was added). New shots instead of the near-duplicates: low sweep past the vending cluster as the doors
     open (6.0-9.2 s), low sweep along the stairs as the dead tubes come back on (outro 5-8 s). The tilted board in
     the old shots was the newspaper in mid-air (now smaller, grey, lifted 0.55 m); the hanging broken fixture is
     intended (polish 3).
  Found and fixed: the intro was posed at exactly its end, where the door-light activation reads as over (no door
  light in the battle state) -> posed 0.05 s before the end.
  Captures: `Renders/unity_battle_20261128-182923.png`, `Renders/before_after_final_20261128-182923.png`,
  `Renders/compare_concept_vs_unity_20261128-182923.png`, `Renders/cine_sheet_20261128-182923.png`
  (+ `cine_20261128-182923_*.png`), `Renders/cinematic_20261128-182923.mp4`.
  Stats: 124 renderers, 13,540 GPU vertices, 7,234 triangles (vault and tunnels included).
- 2026-11-28 final polish shown to the user. User: "너무 어둡다. 주변광이 더 밝게, 사물이 잘 보이는 조명으로."
- 2026-11-28 brighter pass:
  - found and fixed: in the final polish the comment added after Shade/Mid swallowed `Sun = ...` on the same line,
    so the cel lit tone (_Sun) was black on every material - the main cause of the dark picture.
  - shadow tint lifted (Shade .44/.48/.72, Mid .78/.84/.98, ShadeFloor .05/.06/.09 - the cel shader's ambient),
    key 1.05, ambient .36/.40/.52, vignette .34, contrast 10, fluorescent fixtures 2.0 / 6 m, stage-floor edge
    darkening halved (sides 30% -> 18%, bottom 22% -> 12%), door spots 1.5 -> 3.2 so the warm pools still read.
  Captures: `Renders/unity_battle_20261128-184731.png`, `Renders/before_after_brighter_20261128-184731.png`,
  `Renders/compare_concept_vs_unity_20261128-184731.png`, `Renders/cine_sheet_20261128-184731.png`
  (+ `cine_20261128-184731_*.png`), `Renders/cinematic_20261128-184731.mp4`.
- 2026-11-28 brighter pass shown to the user. User: "조명은 일단 이렇게 하고 연출을 손보자. 연출에서 카메라 전환을 영화식으로
  하지 말고, 카운트다운 5초를 하는 동안 전투 뷰에서 전철이 움직이면서 등장하고 문이 열리고, 전철 내부의 불빛이 켜진
  상태를 유지하자. 그 외에 다른 프랍들의 연출은 루프되는 구조면 좋겠다."
- 2026-11-28 staging rework (lighting unchanged):
  - intro = the 5 s countdown in the battle view, no camera track (the cinematic cameras, the vault switching and the
    tunnel shots are gone from the timeline): the train runs in from just right of the frame (70 m, ease-out, stops at
    3.6 s), the doors open 3.8-4.4 s, the door lights come on at 3.8 s and stay on (activation post-playback Active);
    the newspapers lift in the train's wind (0.9-3.9 s).
  - outro kept, also in the battle view only: doors close, door lights off, the train leaves to the left.
  - loops: new runtime component `Assets/Art/CartoonSubway/SubwayLoop.cs` (pure functions of time, runs after
    FestivalAmbience): hanging boards, clock, LED board, exit sign and fixtures sway on their rod tops; the fixture on
    the snapped rod swings 6 deg and flickers; two more tubes flicker; three tubes by the stairs stutter (dying); the
    two vending lights breathe. 28 components.
  Captures: `Renders/countdown_sheet_20261128-185500.png` (+ `countdown_20261128-185500_*.png`,
  `outro_20261128-185500_*.png`), `Renders/unity_battle_20261128-185500.png`, `Renders/cinematic_20261128-185500.mp4`
  (countdown 5 s, 8 s of fight loops, outro 6 s, all through the battle camera).
- 2026-11-28 staging rework shown to the user (waiting for their words).
