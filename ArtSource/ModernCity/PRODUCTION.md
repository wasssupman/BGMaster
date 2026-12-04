# Production Brief: ModernCity

## Request

> 새로운 방식으로 작업해보자.
> 항구씬 구현 상태를 확인해보고 만들어진 에셋을 기본으로 "현대 도시"를 테마로 변경해보자

> (첫 컨셉을 보고) 기차는 지우고 자동차 도로를 상단에 놓자

## Source check: ApricotHarbor (2026-11-28)

The harbor assets this theme starts from, as found before any work:

- **Scenes:** `Assets/Scenes/ApricotHarbor.unity` (diorama view, Timeline `HarborDay` with 4 Cinemachine shots, 32 s:
  tram line 07, crossing warning, market skiff, sail, gulls) and `Assets/Scenes/ApricotHarborPlaza.unity` (battle
  scene, plaza 29 × 12 m, Timeline `PlazaLife`). Hand-assembled; no `ThemeSceneBuilder`.
- **Source:** `ArtSource/ApricotHarbor/ApricotHarbor.blend` - 24 objects, about 186k tris, transforms applied, merged
  by category. Separate: 8 buildings (`10_Cafe_Marini` … `17_East_Terrace`), `20_Clocktower` (12 m), `21_Tram`,
  `24_Apricot_market`, `25_Harbor_boats`, `25b_Market_skiff`, `04_Stone_bridge`. Merged: `18_Balconies_and_signs`,
  `22_Street_furniture`, `23_Promenade_trees`, `26_Summer_street`. Plaza meshes come only as
  `Unoptimized/Plaza/PlazaQuays.fbx` (no blend): `Old town 22/23/26` (up to 38k tris), tree, quay lamp, seat,
  flower box, mooring pair, bunting, canal water, foundations, landings.
- **Footprint:** foundations about 61 × 41 m, harbor block about 29 × 25 m; the new rule asks for a 100 × 100 m world.
- **Texture:** palette-cell atlas `HarborColors.png` 2048 × 1024 (the method the new rule avoids); painted horizon
  `SummerHorizon.png`.
- **Shading:** theme shaders `HarborCel` + `HarborInk` outline, not the shared Theme Cel.
- **Look:** European old harbor town: gabled slate roofs, chimneys, shutters, striped awnings, vintage tram,
  wooden jetties. The battle plaza has a teal border frame (against the new rule: no bordered battle area).

## Answers

사용자 원문: "전투 영역은 20x 15로 잡고 바닥메세/ 텍스쳐가 전투영역이라고 테마와 분리된상태가 아닌 테마의 세계속의
자연스럽고 연속적인 공간으로 만들어". 나머지 항목은 답이 없어 추천안으로 두었고, 컨셉 승인 때 확인받습니다.

- **Battle area:** 20 × 15 m (사용자)
- **Ground:** 전투영역 바닥의 메시와 텍스처를 따로 만들지 않습니다. 세계의 광장 바닥이 그대로 이어지는 연속 공간입니다(사용자).
- **Asset reuse:** (추천안 가) 항구 테마는 그대로 두고 새 테마 `ModernCity`로 만듭니다. 항구 건물, 트램, 가로시설물의 형태를 바탕으로
  현대식으로 고칩니다(평지붕과 옥상 설비, 굴뚝·덧창 제거, 1층 통유리 상점, 트램 차체는 시내버스의 바탕). 텍스처는 새로 칠합니다.
- **World:** (추천안) 옛 운하 항구 위로 자라난 현대 도시의 물가 광장입니다. 시계탑은 보존된 옛 건물로 남깁니다.
- **Must-haves / exclusions:** 트램(기차)은 없고 화면 위쪽에 자동차 도로를 둡니다(사용자, 첫 컨셉 뒤).
  (추천안) 넣을 것: 자동차 도로와 버스 정류장, 운하, 시계탑, 횡단보도와 신호등, 편의점, 공유 자전거.
  뺄 것: 트램과 선로(사용자), 사람, 실제 브랜드 간판, 전투영역 위의 차량.
- **Time of day / mood:** (추천안) 맑은 늦은 오후. 따뜻한 햇빛, 긴 그림자, 유리 빌딩에 비친 하늘.
- **Cinematic moment:** (추천안) 시작 때 스카이라인과 시계탑에서 광장으로 내려오는 카메라와 정류장에 들어오는 시내버스.
  끝날 때 신호가 바뀌고 버스와 차들이 떠나며 수상택시가 운하를 지나갑니다.
  → 제작 중 바뀐 프로젝트 규칙(2026-11-28 사용자, 커밋 9d63219)에 따라 **카운트다운 등장**으로 바꿨습니다: 전투 카메라 고정,
  카운트다운 5초 동안 시내버스가 왼쪽에서 들어와 정류장에 서고 그대로 머뭅니다. 카메라 전환과 끝 연출은 없습니다.
- **References:** (추천안) 없음. 화풍 시트와 현재 항구 캡처만 씁니다.

## World plan

좌표는 Blender 기준입니다. 원점이 전투영역 가운데, +Y가 화면 위쪽(뒤), -Y가 화면 아래쪽(카메라 쪽)입니다.
전투 카메라(20 × 15 m에 맞춰 1.25배 거리)는 바닥을 y -11.4 ~ +18.3 m, 가로 ±15 m(화면 아래) ~ ±24 m(화면 위)까지 봅니다.

- **The 100 × 100 m world:** 동서로 흐르는 운하와 그 북쪽의 자동차 도로 사이, 길게 뻗은 물가 광장이 세계의 가운데입니다.
  - 물가 광장: x -34 ~ +34, y -10 ~ +8.5. 전투영역(x ±10, y ±7.5)은 이 광장의 한가운데에 있습니다.
  - 자동차 도로: y +8.5 ~ +16.5. 광장 쪽 연석과 버스 정류장(+8.5 ~ +9.5), 왕복 2차로 아스팔트(+9.5 ~ +14), 건너편 보도(+14 ~ +16.5).
    도로는 세계의 동서 끝까지 이어집니다.
  - 상점가: y +16.5부터. 1층 통유리 상점이 줄지어 있고, 그 위로 항구 건물을 고친 4~6층 건물이 섭니다.
  - 운하: y -10 ~ -28. 건너편 둑과 낮은 건물은 y -28 ~ -50.
  - 북쪽 끝 y +35 ~ +50에는 유리 고층 빌딩이 서고, 세계 밖은 그린 원경 판으로 채웁니다.
- **Ground under the battle area:** 물가 광장의 바닥 그대로입니다. 광장 끝(운하 둑, 도로 쪽 연석, 좌우 모서리)까지 한 장으로 이어집니다.
  - 밝고 따뜻한 회색의 큰 콘크리트·화강석 판 느낌입니다. 화풍 가이드에 따라 줄눈이나 돌마다 그은 선은 넣지 않고, 큰 색 면과
    넓은 톤 패치로 칠합니다.
  - 광장 전체에 걸친 큰 형태: 정류장에서 운하 계단으로, 횡단보도에서 수상택시 정류장으로 사람들이 걸어 닳은 옅은 길 두세 줄이
    전투영역을 가로질러 양쪽 프랍 무더기로 이어집니다.
  - 프랍이 남긴 흔적은 프랍 둘레에만 둡니다(나무 아래 낙엽과 흙, 벤치 밑 때, 키오스크 앞 얼룩, 자전거 바퀴 자국, 난간 앞 물자국).
  - 노란 점자블록은 횡단보도 앞에만 있습니다. 전투영역 경계에 맞춘 선, 색 차이, 높이 차이는 없습니다.
  - 제작: 광장 바닥은 하나의 메시이고, 2k 반복 바탕 위에 광장 전체를 덮는 큰 형태 그림(닳은 길, 패치, 흔적)을 겹칩니다.
- **Around it (each side, beyond):**
  - 화면 위쪽: 광장 쪽 연석을 따라 가로등과 가로수 몇 그루, 연석 위 버스 정류장 쉼터와 정차한 시내버스 한 대(위 왼쪽).
    왕복 2차로 아스팔트 도로(흰 중앙선 점선, 정지선)에 승용차와 택시 몇 대. 횡단보도 2곳(x -14, x +14)과 차량·보행자 신호등.
    그 뒤로 건너편 보도와 1층 상점(편의점, 카페, 빵집)의 쇼윈도와 차양이 화면 위 가장자리의 큰 덩어리가 됩니다.
  - 화면 아래쪽: 둑 끝의 철제 난간(약 1 m)과 그 아래 운하 수면 한 줄. 왼쪽 아래(x -16)는 운하로 내려가는 계단, 오른쪽 아래(x +17)는
    수상택시 부잔교 입구와 표지.
  - 화면 왼쪽: 공유 자전거 거치대, 가로수 2그루와 둥근 벤치, 더 왼쪽은 모서리 편의점 건물.
  - 화면 오른쪽: 커피 키오스크(항구 시장 노점을 고친 것)와 테이블 몇 개, 가로수, 운하를 건너는 철제 보행교(x +26).
  - 전투 화면 밖(연출에서만): 옥상 실외기와 물탱크가 있는 상점가 지붕, 시계탑, 유리 고층 빌딩, 운하 건너편 둑, 원경.
- **Landmark:** 보존된 옛 시계탑(항구 `20_Clocktower`, 12 m). x +8, y +24, 상점가 지붕 위로 솟고, 뒤쪽 유리 고층 빌딩과
  옛것과 새것으로 대비됩니다. 전투 화면에는 보이지 않고 연출의 첫 장면과 마지막 장면에 나옵니다.
- **Place inventory (30+):** 괄호는 바탕이 되는 항구 에셋입니다.
  1. 시내버스 (`21_Tram` 차체 비례를 바탕으로) 2. 버스 정류장 쉼터와 전광판 3. 왕복 2차로 도로와 노면 표시 4. 승용차, 택시, 배달 밴
  5. 횡단보도 6. 보행자 신호등 (`Crossing beacons`) 7. 차량 신호등 8. 연석과 빗물받이 9. 공유 자전거 거치대와 자전거
  10. 공유 킥보드 11. 편의점 (항구 건물) 12. 카페 (`10_Cafe_Marini`) 13. 빵집 (`13_Bakery`) 14. 서점 (`11_Bookshop`)
  15. 우체국 (`12_Post_Office`) 16. 호텔 (`15_Hotel`) 17. 개조한 4~6층 건물 (`14/16/17`, `Old town 22/23/26`)
  18. 옥상 실외기 19. 옥상 물탱크 20. 벽걸이 실외기 21. 유리 고층 빌딩(원경) 22. 시계탑 (`20_Clocktower`)
  23. 콘크리트 운하 둑 (`Harbor foundations`) 24. 철제 난간 25. 운하로 내려가는 계단 (`Landings and dock stairs`)
  26. 수상택시와 부잔교 (`25_Harbor_boats`, 잔교) 27. 철제 보행교 (`04_Stone_bridge`) 28. 커피 키오스크 (`24_Apricot_market`)
  29. 가로수와 트리 그레이트 (`Apricot tree`) 30. 콘크리트 플랜터 (`Stone flower box`) 31. 벤치 (`Promenade seat`)
  32. LED 가로등 (`Quay lamp`) 33. 볼라드 (`Mooring pair`) 34. 분리수거 쓰레기통 35. 자판기 36. 소화전
  37. 전기 분전함 38. 디지털 안내판(글자 없는 그림 기호) 39. 지하철 입구 40. 비둘기 떼 (`Gulls`) 41. 그린 원경 판 (`SummerHorizon`)
- **Countdown entrance (2026-11-28 규칙):** 전투 카메라 고정, 카메라 전환 없음.
  - 주인공: 시내버스(`SM_Bus`, 따로 된 메시)가 카운트다운 5초 동안 화면 왼쪽 밖에서 가까운 차선으로 들어와 정류장 앞에 서고, 그대로 머뭅니다.
  - 반복: 건너편 신호의 초록 보행자(`SM_WalkLight`, 따로 된 메시)가 깜빡이고, 가로수가 바람에 흔들리고(셰이더), 운하 물빛이 반짝이고(셰이더),
    먼 차선으로 밴이 가끔 지나갑니다(`ModernCityMotion`).
  - 처음 구상의 스카이라인·거리 높이·시계탑 컷은 쓰지 않습니다. 시계탑과 유리 빌딩, 원경은 세계 안에 남겨 둡니다(전투 화면에는 보이지 않음).
## Concept

`Renders/concept_20261128-185547.png` (1672 × 941), Codex built-in image tool; attached `style_guide_sheet.png`,
`style_guide_modern.png`, harbor `PlazaView.png` and `ApricotHarbor.png`. Prompt `Source/codex_concept_prompt.md`.

- Codex's own notes: the kiosk has two tables instead of three or four; some side shadows fall to the left.
- Seen on first look: one continuous plaza ground with no border; the worn paths are barely visible; the light reads
  more dusky than sunny late afternoon; tree shadows fall left while the sun was asked from the upper left.

User on the first concept: "기차는 지우고 자동차 도로를 상단에 놓자".

**Concept 2:** `Renders/concept_20261128-185920.png`, an edit of the first image with `Source/codex_concept_road_pass.md`.

- Top band: tram, tracks, catenary and tram stop gone; two-lane road with dashed centre line, two crosswalks with
  vehicle and pedestrian signals, a city bus at a glass shelter (upper left), a hatchback, a taxi and a van; street lamps
  and two small trees on the square's curb. The old bus shelter on the left of the square is gone.
- Everything else kept. Tree, bike and table shadows now fall to the lower right; the kiosk still has a shadow patch on its left.

User: "ㄱㄱㄱㄱ" (2026-11-28, approved concept 2 and the world plan; the unanswered questions stay at the recommended defaults).

## Log

- 2026-11-28 scene-refine: brief created, ApricotHarbor source checked (above), questions sent.
- 2026-11-28 scene-refine: answers (20 × 15 m, continuous ground; the rest left at the recommended defaults), world plan
  written; concept requested from Codex with `Source/codex_concept_prompt.md` (style sheet + modern sheet + harbor views attached).
- 2026-11-28 scene-refine: first concept `Renders/concept_20261128-185547.png` shown. User: "기차는 지우고 자동차 도로를 상단에 놓자".
  World plan changed (tram, tracks, catenary and tram stop removed; two-lane car road with bus stop, cars, crosswalks and signals
  at the top; cinematic shots 2 and 4 now use the bus and cars). Concept edit requested with `Source/codex_concept_road_pass.md`
  (same image, top band only, plus the shadow direction fixed).
- 2026-11-28 scene-refine: concept 2 approved ("ㄱㄱㄱㄱ").
- 2026-11-28 theme-production step 1, blockout: built in a separate background Blender (`Source/mc_build.py`; the live
  Blender holds unsaved Subway work and was not touched). World 100 x 100 m from `Source/mc_layout.py`: plaza x +-34,
  y -9.2..8.8, road y 8.8..14.8 (two 3 m lanes), far sidewalk, shop row front y 16.8, canal y -9.2..-27, far bank.
  `HLP_BattleArea` 20 x 15, `CAM_Battle` from `fest_kit.battle_camera_location()` (x1.25 of the reference camera),
  cinematic cameras `CAM_Shot1_Skyline`, `CAM_Shot2_Street`, `CAM_Shot4_Outro`. Captures
  `Renders/blockout_CAM_Battle_20261128-192330.png`, `Renders/blockout_CAM_Battle_20261128-192504.png`.
  Fixes after looking: harbor tree's square planter dropped (a street tree has a grate), corner store pulled into the
  frame, clock dial found on the harbor mesh (radius 1.16 m) and its 4 hand faces removed for animated hands.
- 2026-11-28 step 2, assets: 41 assets (`Source/mc_assets.py`), real UVs into named regions of painted sheets
  (`Source/mc_regions.py`), no palette cells. Harbor geometry reused: `20_Clocktower` (x1.5), `Apricot tree`,
  `Promenade seat`, `Mooring pair`; the rest new, sized from the harbor layout. Guides rendered flat from the blockout
  (`Source/guides/`), Codex painted over them: ground (top-down map with prop footprints), street-furniture atlas,
  shop facades, vehicles, clocktower, skyline (`Source/codex_tex_*.md`, outputs `Source/paint/*_codex_20261128.png`).
  `Source/mc_textures.py` only resizes them to the sheets, mirrors the bus side (Codex painted it facing left) and
  cuts two repeating ground tiles from the ground painting. Scene about 26.6k triangles in Blender.
  Textured preview `Renders/textured_CAM_Battle_20261128-192942.png`, `Renders/textured_CAM_Shot1_Skyline_20261128-192942.png`.
- 2026-11-28 step 4, export: `Source/mc_export.py` - FBX CHECK 41/41, 111 placements in `ModernCityLayout.json`.
  Unity: `Assets/Art/ModernCity/Editor/ModernCityBuilder.cs` (shared builder, painted sheets as ExtraMaterials on Theme Cel),
  `ModernCityIntroBuilder.cs` (intro and outro Timelines), `ModernCityBridge.cs` (theme-local command channel),
  `ModernCityTextureImport.cs` (keeps this theme's sheets at 2048; the shared builder imports extras at 1024).
- 2026-11-28 Unity build 1 (`video.cmd` on the theme bridge, editor open on Subway; Subway reopened after):
  `Renders/unity_view_20261128-193515.png`, cinematic stills `Renders/modern_cinematic_20261128-193516_*.png`.
  Found by looking: the camera was the 29 x 12 reference (`ArenaSize` missing from the builder config - fixed);
  the 13 m corner store's shadow in the low west sun covered half the battle area; colours too orange.
- 2026-11-28 rule change during production (commit 9d63219, user): countdown entrance in the fixed battle view instead
  of a film-style cinematic; style guide redrawn after Lost Castle 2 + Windblown (commit 4a43a23). Applied: the intro /
  outro Timelines and shot cameras removed; `ModernCityEntrance.cs` - 5 s Timeline, the bus drives in from the left
  and holds at the stop; `ModernCityMotion.cs` loops - the far walk figures blink (`SM_WalkLight`, unlit HDR material
  `MAT_MC_StreetLit`), a van passes in the far lane every 16 s; tree sway and canal glint in the shader. Look values per
  the new guide: soft bands (.02, .40, .42, .86), violet shade floor, brighter ambient, bloom .35, ink 3.2 px,
  vignette .14; key light less warm and ~44 deg up from the west. Corner store is now one storey (`SM_CornerStore`).
  The textures were painted before the style-guide redraw (with the previous sheets).
- 2026-11-28 Unity build 2 (draft): battle `Renders/modern_battle_20261128-194000.png` (+ `_nopost`),
  `Renders/unity_view_20261128-193958.png`; entrance stills `Renders/modern_entrance_20261128-194000_{0s,1_5s,3s,5s_hold,9s_loops}.png`;
  video `Renders/modern_entrance_20261128-194000.mp4` (12 s, 20 fps, 960 x 540). Scene 26,584 triangles, 36,318 GPU
  vertices (mesh filters, instances counted). Shown to the user as the draft.
- 2026-11-28 polish 1 (user, on the draft): "바닥텍스쳐에 아무것도 없어서 별로다. 도시의 바닥 느낌 나도록 텍스쳐 바꿔봐".
  - Ground guide (`Source/mc_guides.py`) gained city floor details at fixed places: granite bands along the curb and
    the canal, a yellow tactile strip along the curb, a drain grate line, 5 manholes, 3 utility covers, the yellow dashed
    bus-stop box and two lane arrows on the road, two asphalt patches. The bus now stops at x -7.8 (its rear was on
    the left crosswalk).
  - Codex repainted the ground over it (`Source/codex_tex_T_MC_Ground_r1.md` -> `Source/paint/T_MC_Ground_codex_20261128-195343.png`):
    running-bond stone slabs over the whole square (middle included, low-to-medium contrast joints), cracked and
    replaced slabs, gum spots and stains, interlocking pavers on the far sidewalk, road cracks, oil stains.
    Build `Renders/modern_battle_20261128-195710.png`.
  - Found on looking, fixed (my change in this polish): two north-south tactile strips I had added (to the canal steps
    and the water-taxi gate) plus the curb strip framed the battle area like a yellow border. Codex edit
    (`Source/codex_tex_T_MC_Ground_r2.md` -> `Source/paint/T_MC_Ground_codex_20261128-195812.png`) removed them and put
    short warning pads in front of the steps and the gate; the guide script now draws only the pads.
  - After: `Renders/modern_battle_20261128-195945.png`, entrance `Renders/modern_entrance_20261128-195945_*.png`,
    video `Renders/modern_entrance_20261128-195945.mp4`; before/after `Renders/floor_compare_before_after_20261128-195945.png`.
- 2026-11-28 polish 2 (user asked what else to improve, then "ㄱㄱ" on items 1-3 of the list):
  - Bus entrance: starts with its nose at the left frame edge (Unity x 28), eases to the stop by 4.0 s, then both
    doors slide open toward the tail (4.0-4.7 s) and stay open. Door leaves are separate meshes (`SM_BusDoorRear`,
    `SM_BusDoorMid`, painted like the bus side they cover, parented to the bus in Unity) over dark openings on the
    body. First try showed the vehicle-underside painting in the openings; changed to the dark rubber patch.
  - Props less boxy (style guide 2026-11-28): chamfered edges and a small random lean on the kiosk, bus shelter,
    totem, signal heads, lamp heads, bins, electric cabinet, planters, bike dock, roof AC, gate posts, steps, canal
    coping, shop canopies and parapets, corner store; chamfered bus, van and car bodies.
  - Warm light at the top edge: lit shopfronts (unlit HDR copy of the painted storefront, `MAT_MC_FacadesLit`) with
    two warm point lights per shop (`LGT_Shop`, range 3.4 m), the corner store likewise; the kiosk's service window lit
    (`MAT_MC_StreetLit`) with a `LGT_Kiosk` light. The walk lights use the same unlit material now.
  - Captures: battle `Renders/modern_battle_20261128-203648.png`, entrance `Renders/modern_entrance_20261128-203648_*.png`
    (+ sheet `Renders/entrance_sheet_20261128-203648.png`), video `Renders/modern_entrance_20261128-203648.mp4`,
    before/after `Renders/polish2_compare_before_after_20261128-203648.png`. Scene 31,512 triangles, 47,368 GPU vertices.
- 2026-11-28 user on polish 2: "통과" - the theme is accepted as it stands (`Renders/modern_battle_20261128-203648.png`,
  `Renders/modern_entrance_20261128-203648.mp4`). Left open on the list, not asked for: tree foliage clumps, shelter
  glass, grass and moss in the paving, repainting the street / facade / vehicle sheets after the redrawn style guide,
  a sharper split ground texture, removing the backdrop assets the battle camera never sees.
