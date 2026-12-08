# Production Brief: ApricotHarbor

이 테마는 관문 절차(`theme-production`) 이전에 만들어졌습니다. 그래서 관문 체크박스가 없고, 변경은 `theme-revision`으로만 합니다.
독립 검수자는 `## Gate log` 위만 읽습니다. 이 테마는 프로젝트 화풍의 참고 씬입니다(`style-core.md`).

## Request (user, verbatim)

> 제작 당시 원문은 남아 있지 않습니다(이 절차 이전).
> Revision 2 (2026-11-27): 바닥 좌우의 작은 마름모 점에 대해 "지워", 잔교 위 사람 형체(`Fishmonger`)에 대해 "지워".
> Revision 1 (2026-11-27): "항구에 바닥 색깔좀 바꿔봐" → 색 후보 3개 미리보기 뒤 "A로 적용해". 문양 질문의 답: "문양을 지운다".

## Current state (2026-11-27, Revision 2 이후)

- **장면:** 맑은 아침의 운하 항구 광장. 사람 없음(Revision 2에서 생선 장수 형체 3개를 지움).
- **씬 (2026-12-07 사용자: "21x12가 메인임 다른 항구는 지워도 무방"):** 항구 테마의 원본 장면은 `Assets/Scenes/ApricotHarborPlaza21x12.unity` 하나입니다. 테두리 없는 한 광장, 전투영역 21 × 12, 양옆 가구를 안쪽으로 3 m. 고칠 때는 이 장면을 직접 고칩니다.
  - 예전 장면 `ApricotHarborPlaza.unity`(29 × 12 광장)와 `ApricotHarbor.unity`(광장 없는 항구 전경), 29 × 12에서 21 × 12를 만들던 `HarborSquare21.cs`는 지웠습니다. 필요하면 git 기록에 있습니다.
  - 게임용 테마(`ApricotHarborPlaza`)는 `ApricotHarborPlazaGame`이 이 장면에서 만듭니다.
- **전투영역:** 직사각형 돌 포장 광장. 바닥은 차가운 회청색 돌이고 문양이 없습니다(Revision 1에서 크림색 석회암과 가운데 벚꽃 문양을 바꿈, Revision 2에서 좌우 가운데의 작은 마름모 점 3개씩을 지움). 청록 테두리선이 광장을 두릅니다.
  - 텍스처는 `Assets/Art/ApricotHarbor/Plaza/BlossomPaving.png`이고, `Source/plaza_floor.py`가 원본 `Source/BlossomPaving_original.png`에서 만듭니다.
  - 재질은 `Plaza/BlossomLimestone.mat`(URP SimpleLit)입니다.
- **화면 위쪽(뒤):** 광장 뒤 보도(벤치, 화분, 가로등, 볼라드), 그 뒤 찻길(횡단보도 2곳, 노면전차와 정류장 표지, 건널목 신호기), 그 뒤 줄무늬 차양 상점들.
- **화면 아래쪽(카메라 쪽):** 모래색 부두 가장자리, 밧줄로 이은 계선주, 운하로 내려가는 돌계단, 나무 잔교 2개, 청록 운하.
- **화면 왼쪽/오른쪽:** 나무와 건물 모서리가 화면 끝에 걸립니다.
- **조립:** 빌더 없이 손으로 만든 씬과 재질입니다. 메시는 `ArtSource/ApricotHarbor/Source/harbor_optimize.py`의 결과물입니다.

## Hard rules

이 절차의 표준 고정 조건입니다. realistic-imagine 토론 밖이며, 사용자만 바꿉니다. (사용자 확인을 받지 않은 표준 문구입니다.)

1. No people.
2. 1 Blender unit = 1 m = 1 Unity unit.
3. Fixed battle camera `BattleCameraDefaults`: perspective, vertical FOV 27°, 48° down. A point at height h shows ~0.9·h m further north at screen centre, up to ~1.45·h at the top edge.
4. South (camera side) props ≤ 1.1 m.
5. The battle area holds only the props listed in `## Battle props`; everything else stays out.
6. Individually built theme props on all four sides.

## Battle props

none. 이 테마는 전투영역 프랍 규격(`battle-props.md`) 이전에 만들어졌고, 전투영역 안에 프랍이 없습니다.

## Zone map

realistic-imagine 텍스트 모드 1라운드 합의(2026-11-27). 이미 지어진 장면을 적은 것이고, 새로 만들 목록이 아닙니다. 화면 검수 결과는 Gate log에 있습니다.

| 구역 | 범위 | 높이 규칙 | 상상 | 허용되는 것 | 근거 |
|---|---|---|---|---|---|
| 전투영역 바닥 | 청록 테두리선 안쪽의 직사각형 광장 | 바닥면. 돋을새김이나 데칼 없음 | 금지(고정) | 차가운 회청색 돌 포장과 줄눈만. 가운데 벚꽃 문양(꽃잎, 원형 테, 나침반 꼭짓점)과 좌우 가운데의 작은 마름모 점은 없음. 문양이 있던 자리도 주변과 같은 직사각 줄눈으로 이어짐(원형 자국이나 색이 다른 조각 없음). 새 무늬, 글자 없음 | 사용자 "A로 적용해", "문양을 지운다" |
| 전투영역 프랍 | 전투영역 안 | 해당 없음 | 금지(고정) | 없음 (`## Battle props`: none) | 고정 규칙 5 |
| 전투영역 가장자리 | 청록 테두리선부터 보도 시설물 줄 앞까지의 모래색 띠(아래쪽은 부두 가장자리 앞까지) | 바닥면. 선 위에 세우는 구조물 없음 | 금지(합의) | 지금 있는 청록 테두리선, 모서리의 마름모 상감, 변의 작은 마름모 점. 모래색 띠는 색을 바꾸지 않음 | 광장 경계가 읽혀야 합니다. 모래색 띠가 회청색 광장과 회청색 찻길을 갈라 줍니다 |
| 화면 위쪽(북) | 보도 시설물 줄, 찻길, 상점 줄 | 제한 없음. 화면에서 광장 선 아래로 내려오지 않음 | 허용 | 벤치, 화분, 가로등, 볼라드, 노면전차와 정류장 표지, 건널목 신호기, 횡단보도 2곳, 줄무늬 차양 상점 | 전투영역 밖이고 카메라 반대쪽 |
| 화면 아래쪽(남) | 부두 가장자리, 계단, 잔교, 운하 | 1.1 m 이하 (고정) | 허용 (높이 안에서) | 계선주와 밧줄, 돌계단, 나무 잔교 2개, 청록 운하 물결 | 고정 규칙 4 |
| 화면 왼쪽/오른쪽(서/동) | 광장 좌우 바깥부터 화면 끝까지 | 위쪽 절반은 북쪽 규칙, 아래쪽 절반은 1.1 m 이하 | 허용 | 나무, 건물 모서리, 화분 | 고정 규칙 6 |
| 머리 위 | 광장 위 공중 | 화면에서 광장에 드리워 보이는 것 없음 | 금지(합의) | 지금은 없음. 가로등 머리, 전차 집전봉, 차양은 북쪽에 있어 해당 없음 | 카메라 투영 (고정 규칙 3) |

**이미 지어진 것 가운데 기록해 둔 점 (이번 수정 범위 밖):**
- (해결, Revision 2) 화면 왼쪽 아래 잔교 위의 흰 형체는 `Fishmonger` 오브젝트였고, 사용자 지시로 씬의 3개를 모두 지웠습니다.
- 위쪽 왼쪽 횡단보도(약 360~430, 115~215 px): 보도 쪽 끝이 화분에 거의 막혀 있습니다.
- 광장 중간 높이의 좌우에 테마 프랍이 거의 보이지 않습니다(고정 규칙 6 경계).
- 씬의 `Festival bunting` 2개(광장 좌우 바깥): 전투 카메라 화면에는 보이지 않습니다.
- "문양을 지운다"는 가운데 벚꽃 문양으로 해석했습니다. 사용자가 고른 미리보기 A에 모서리 상감과 테두리선이 남아 있었기 때문입니다.

## Final scene prompt

맑은 아침의 운하 항구 광장, 사람 없음, 셀 셰이딩과 고른 진한 외곽선.
화면 가운데는 무늬 없는 차가운 회청색 돌 포장의 직사각형 전투 광장이고, 줄눈만 있고 가운데 문양은 없다. 청록 테두리선과 모래색 띠가 광장을 두른다.
화면 위쪽: 벤치, 꽃 화분, 청록 가로등, 볼라드가 있는 보도. 그 뒤 찻길에 횡단보도 2곳, 정류장에 선 주황·청록 노면전차, 정류장 표지, 건널목 신호기. 그 뒤로 줄무늬 차양을 단 상점들.
화면 아래쪽: 모래색 부두 가장자리, 밧줄로 이은 낮은 계선주, 운하로 내려가는 돌계단, 나무 잔교 2개, 흰 물결이 있는 청록 운하. 모두 1.1 m 이하.
화면 왼쪽/오른쪽: 둥근 나무와 건물 모서리가 화면 끝에 걸린다.
광장 위 공중에는 아무것도 없고, 따뜻한 햇빛과 푸른 그림자.

## Brief

- **Type:** environment theme (battle backdrop), hand-assembled scene
- **Target:** Unity 6 URP, PC; fixed battle camera
- **Style:** project style guide `.agents/skills/blender-director/references/style/style-core.md` (S1-S8); theme values in `## Look`

## Look

| Item | Value |
|---|---|
| Mood | 맑은 아침, 따뜻한 햇빛과 푸른 그림자 |
| Key light | `Morning Sun`, sun shadows Hard |
| Cel shader | `HarborCel` (프랍). 광장 바닥은 URP SimpleLit |
| Outline | `HarborInkCamera` on the main camera, enabled. 색 (.10, .13, .23), 굵기 2.65 px(1080p), 꺾임선 .57 |
| Post | 테마 Volume 없음 (프로젝트 기본 프로파일) |
| Fog | none |
| Deviations from S1-S8 | 없음으로 기록된 것은 없습니다. 이 씬은 S1~S8 점검을 받은 적이 없습니다 |

## Gate log

- **Brief created (2026-11-27):** this theme predates the gates. Current state, hard rules (standard wording, not confirmed by the user), zone map and look written on its first revision.
  - **Realistic-imagine (text):** 합의 - 1 round. imaginer wrote the zone map of the scene as built; realistic agreed and added three points, all taken: the medallion's place must continue the surrounding rectangular joints, the edge zone ends before the pavement furniture row, "문양을 지운다" is read as the centre medallion only. Recorded outside this revision's scope: a person-like white figure on the south-west jetty (scene objects named `Fishmonger`), the north-west crosswalk ending at a planter, few props at the left and right of the plaza, `Festival bunting` objects off screen.
- **Revision 1 (user): "항구에 바닥 색깔좀 바꿔봐" → "A로 적용해", motif: "문양을 지운다" - plaza floor to cool blue-grey stone without the blossom medallion.**
  - **Changes:** `Assets/Art/ApricotHarbor/Plaza/BlossomPaving.png` rebuilt by the new `Source/plaza_floor.py` from the kept original `Source/BlossomPaving_original.png`: the centre medallion is covered with paving copied from 640 px to its left (same rows, soft round mask); beige stone pixels turned to hue 215°, saturation x0.55 + 0.03, value x0.90. The teal border lines keep their colour; the outermost brown rim of the texture is recoloured with the stone. Material `Plaza/BlossomLimestone.mat`, the scene and all meshes are untouched. The file is byte-identical to preview A the user chose.
  - **Candidates shown to the user:** `Renders/floorab_current_ApricotHarborPlaza_20261127-151847.png`, `Renders/floorab_floor_plain_ApricotHarborPlaza_20261127-151847.png`, `Renders/floorab_floor_A_bluegrey_ApricotHarborPlaza_20261127-151847.png`, `Renders/floorab_floor_B_terracotta_ApricotHarborPlaza_20261127-151847.png`, `Renders/floorab_floor_C_darksand_ApricotHarborPlaza_20261127-151847.png` (in memory, nothing saved); sheet `docs/harbor-floor-ab-20261127/floorab_sheet_20261127-151847.png`.
  - **Before:** `Renders/revision_before_ApricotHarborPlaza_20261127-152111.png`
  - **After:** `Renders/revision_after_ApricotHarborPlaza_20261127-152513.png`
  - **Re-verified:** texture reimported in the open editor (same size 3248 x 1344, same import settings: the `.meta` is unchanged). No geometry, layout, light or material change.
  - **Capture note:** the working-tree `Assets/Scenes/ApricotHarborPlaza.unity` holds two Spine test characters on the plaza (uncommitted character test); they are not part of the theme and appear in both captures.
  - **Not checked:** `Assets/Scenes/ApricotHarbor.unity` (the harbour view scene) - it does not use the plaza floor material.
  - **Docs updated:** this brief (current state, zone map, final scene prompt).
  - **QA round 1 (independent):** NO-SHIP on `Renders/revision_after_ApricotHarborPlaza_20261127-152513.png` - major: the texture kept the four compass-point tips and a pale arc of the medallion's ring (not visible at capture size, but the battle floor allows joints only); minors: the outer rim, the cream line and the edge diamonds had changed colour with the stone, the corner inlays read olive, the teal line reads weaker against blue-grey. Realistic-imagine round 1: imaginer listed the same three points; realistic found no new issue and noted the weaker teal line.
  - **Round 2 changes:** `Source/plaza_floor.py` - medallion mask radius 250 → 300 (the points reach 262 px from the centre); the frame (outer 52 px: rim, teal band, cream line, edge diamonds) and the greenish inlays inside it (corner brackets and diamonds, side dots) keep the original colours; only the stone inside the frame is recoloured. So the frame is now as in the original, not as in preview A, where it had been recoloured with the stone.
  - **After (round 2):** `Renders/revision_after_ApricotHarborPlaza_20261127-152825.png`; texture centre at full size: `Renders/floor_texture_centre_20261127-r2.png`
  - **QA round 2 (independent):** SHIP WITH NOTES on `Renders/revision_after_ApricotHarborPlaza_20261127-152825.png` - round-1 major fixed; minors: a faint arc at the patch boundary and short joint stubs inside stones in the texture (not visible at capture size); corner brackets read olive. Realistic-imagine round 2: realistic no objection; imaginer: medallion and frame resolved, joint stubs at the patch boundary still against "joints continue", brackets to be measured.
  - **Measured after round 2:** the corner brackets and the teal band are the original pixels (brackets mean RGB 155/168/148 in both files, largest difference 1/255; teal band largest difference 2/255). They only look greener beside blue-grey stone than beside cream stone.
  - **Round 3 changes:** `Source/plaza_floor.py` - the round patch is replaced by row-by-row strips: each paving row is replaced between two vertical joints (of the copied paving or of the paving in place), so every seam lies on a joint line and there is no round boundary; the strips come from 700 px to the left, from columns 512-1328 only (clear of the medallion and of the three small diamonds); a seam that would leave a stone shorter than 40 px is skipped when another joint is available.
  - **After (round 3, final):** `Renders/revision_after_ApricotHarborPlaza_20261127-153217.png`; texture centre at full size: `Renders/floor_texture_centre_20261127-r3.png`
  - **QA (independent):** SHIP WITH NOTES - round 3 on `Renders/revision_after_ApricotHarborPlaza_20261127-153217.png` (round 1 NO-SHIP, round 2 SHIP WITH NOTES). The request is met: blue-grey floor, no petals, ring or compass points in the capture; nothing outside the floor changed; style questions 1-10 yes (10 conditional: no `_nopost` capture). Findings: round-boundary **fixed**; joint stubs **partial** - they became two new minors in the texture centre, not noticeable in the capture: four stones with a vertical tone step and no joint (texture-centre crop x≈97 y 235-285, x≈222 y 290-340, x≈755 y 180-230, x≈884 y 400-455) and three stones 12-18 px wide ((98-113, 400-455), (817-835, 290-340), (843-860, 458-510)); corner brackets reading olive **open** (the pixels are the original's; a neighbour-colour effect, a colour change is the user's call); teal line weaker **open** (the border still reads). Notes: three small diamond dots at the left and right middle of the floor are in the original too - whether "joints only" covers them is the user's call.
  - **Realistic-imagine (screen):** 위반 2건 - 3 rounds. Round 3: both agents agree the round trace is gone and both list the same two leftovers in the texture, against the battle-floor row ("no patch of another colour", "joints continue"): the narrow stones and the tone steps above (imaginer also counts a 28 px stone at crop (280-308, 122-175)). Both say they are barely visible on screen (about 8 px). Five standard checks: nothing. Not fixed: the three-round limit is reached; reported to the user.
  - **Open after this revision (reported):** the two texture leftovers above; brackets and teal line against the new floor colour; the three diamond dots; hard rules not confirmed by the user; the person-like figure on the south-west jetty (`Fishmonger`) against hard rule 1.
- **Revision 2 (user): "지워" (바닥 좌우의 작은 마름모 점), "지워" (잔교 위 사람 형체) - remove the small diamond dots from the floor and the Fishmonger figures from the scene.**
  - **Changes:** (1) `Source/plaza_floor.py`: the patch routine is now `cover(...)`, used for the medallion as before (the texture centre is pixel-identical to Revision 1) and for the two groups of three small diamonds on the middle joint line (texture x≈427-490 and x≈2757-2820, y≈672): the two paving rows beside them are replaced between joint lines with paving from 400 px towards the centre. `Assets/Art/ApricotHarbor/Plaza/BlossomPaving.png` rebuilt. (2) `Assets/Scenes/ApricotHarborPlaza.unity`: the three objects named `Fishmonger` (mesh + renderer, no children) deleted - under `Canal and landings` at (10.64, -0.04, 9.35), the one seen on the south-west jetty; under `Market lane` at (-17.13, 0, 2); under `Cafe lane` at (16.8, 0, 0.36) - by the new bridge command `harbor-removefishmongers`, scene saved. `Assets/Scenes/ApricotHarbor.unity` has no Fishmonger.
  - **Before:** `Renders/revision_before_ApricotHarborPlaza_20261127-163033.png`
  - **After:** `Renders/revision_after_ApricotHarborPlaza_20261127-163145.png`
  - **Texture evidence:** crops of the rebuilt texture at full size where the dots were, `Renders/floor_texture_left_dots_20261127-rev2.png` and `Renders/floor_texture_right_dots_20261127-rev2.png`. The texture was rebuilt on disk before the Before capture was taken; the editor imported it only afterwards (no `BlossomPaving` import in the editor log between the rebuild and the Before capture), so Before shows the old floor.
  - **Re-verified:** scripts compiled without errors; texture reimported; `grep -c "m_Name: Fishmonger"` on the plaza scene is 0; the scene had no unsaved changes before the edit.
  - **Capture note:** the two Spine test characters are still in the scene and in both captures. The saved scene file also carries the user's earlier, uncommitted tweaks to them (animation names, position, scale).
  - **Docs updated:** this brief (request, current state, zone map floor row and notes).
  - **QA (independent):** SHIP WITH NOTES - no blocker, major or minor for this revision. Diamond dots gone in the capture and the texture (continuous joints, ordinary stones, no tone step); jetty figure gone with nothing left behind; no person-like figure anywhere in the capture; no other change seen (by eye; 1-2 px differences not excluded). Carried from Revision 1, still open: narrow stones and tone steps at the medallion seams, corner brackets reading olive, weaker teal border line. Style question 10 not judged (no `_nopost` capture).
  - **Realistic-imagine (screen):** 위반 0건 - 1 round. imaginer: both requested removals done, no new violation, five checks clear (the tram-window dots are glass glints, the same before and after). realistic: paving where the dots were is ordinary stonework, the empty jetty reads naturally, five checks clear. Both note the Revision 1 leftovers as recorded.

## Log

- 2026-12-02 Revision (21 × 12 variant): "항구맵을 21x12 전투영역으로 항구 테마 그대로 전투영역만 21x12로 적용한 맵을 만들어 전투영역내에 올라가있는 프랍은 없진 공간을 분리하는것이 아니고 광장느낌에 자연스럽게 이어지는 공간으로 해봐"
  - Changes: new scene `Assets/Scenes/ApricotHarborPlaza21x12.unity`, written by `HarborSquare21.Build` (Editor) from the original scene, which is not touched.
    - The bordered court (teal frame, sand-coloured band) is replaced by one paved square from the north kerb (z -7.45) to the quay coping (z +7.35) and out to the side lanes (x ±16.2): mesh `Plaza/HarborSquare.asset` at 0.025 m, material `Plaza/HarborSquarePaving.mat`.
    - Paving `Plaza/HarborSquarePaving.png` (2048 × 1792, 112 px/m, repeats sideways with no seam) is cut and re-stacked from the Codex-painted court paving by `Source/square_paving.py`; no new drawing.
    - Battle area 21 × 12 m: floor collider and arena limits; root renamed `Battle Plaza 21 x 12`. Nothing stands on it (checked by the build). The battle camera is unchanged: `BattleCameraDefaults.ScaleFor(21, 12)` is 1.
    - Side furniture of the promenade (flower boxes, seats, lamps, trees, bunting) moved 3 m in, just outside the battle area (user choice B over A, which kept them at the frame edge).
    - Found and fixed: on paving, loose stone chips and an edging strip of the street mesh along the north promenade (0.020 m) read as litter; the paving sits at 0.025 m over them and stops before the coping.
  - Before: `Renders/revision_before_ApricotHarborPlaza21_20261202-230607.png`  After: `Renders/revision_after_ApricotHarborPlaza21_20261202-231737.png` (A: `..._20261202-231414.png`; top views `Renders/top_ApricotHarborPlaza21_*.png`)
  - User: "B"
- 2026-12-03 Dreamsquad theme: "sy/orca/projects/dreamsquad 가 유니티 클라이언트 타겟 프로젝트임 ... 지금 제작한 21x11 항구맵을 그대로 구현하여 해당 프로젝트의 테마로 반영될수 있도록 해보자" (the map is 21 x 12; theme key ApricotHarborPlaza, assigned by the dreamsquad coordinating session)
  - Export: `HarborSquare21.ExportDreamsquad` (Editor) builds the theme prefab from the 21 x 12 scene in the Dreamsquad frame (origin = board cell (0,0), screen up = +z, paving top at groundY -0.19), art only, with the unoptimized FBX (Dreamsquad's shaders have no shared-vertex mode) and a root `MapTheme` (21 x 12) written as YAML. Staging: `Assets/_DreamsquadExport/`.
  - Found and fixed: Harbor Cel paints window-glass stripes on the palette uv swatch u 0.25-0.375, v >= 0.75; the square's uv crossed it and two pale stripes showed on the paving. The paving texture is offset by one whole repeat.
  - In Dreamsquad (`Theme/ApricotHarborPlaza/`, `Themes/ApricotHarborPlaza/`): moved to the shared shader `BGMaster/Theme Cel 2D` / `Theme Unlit 2D` (user decision relayed by the SkyIsland session) with own materials (`Source/dreamsquad_shared_shader.cs.txt`), outline on the palette material (ink 0.10, 0.13, 0.23, width 2.15), none on paving and water. Still shared with the old harbor theme: HarborColors.png, SummerHorizon.png.
  - Checks in the Dreamsquad editor: no missing scripts, meshes or materials; registration tests 5/6 (the failing one is the old harbor's known failure); 9 renders (placement/battle/result x 4:3/16:9/21:9) with no empty pixels. Capture of the export in BGMaster: `Renders/dreamsquad_export_ApricotHarborPlaza_20261203-001614.png`.
  - User: "004에 적용해 / 외곽선 오케이 / 둘다커밋". map_004 linking waits for the dreamsquad coordinating session (shared editor).
- 2026-12-03 Revision: countdown entrance for ApricotHarborPlaza on the theme staging structure (docs/theme-staging.md). User: "추천대로 진행" (recommended: a small boat comes in to the dock stairs and stops; gulls, flags, water loop)
  - Changes: `Assets/Art/ApricotHarborPlaza/Editor/ApricotHarborPlazaGame.cs` builds the finished game theme in `Assets/Art/ApricotHarborPlaza/Game/` (prefab with the game's GUID, Timeline, shared-2D materials, meshes and textures with stable GUIDs, EXPORT.json), as SkyIslandGame does. It replaces the first export (`HarborSquare21.ExportDreamsquad`, staging `Assets/_DreamsquadExport/`, materials made inside Dreamsquad), which is removed.
    - Entrance (5 s, ThemeStage): the market skiff comes in from below the screen between the jetties, turns along the quay and stops alongside it right of the dock stairs, bow to the stairs, rocks once and settles. The saved pose is the berth; the skiff casts no static shadow.
    - Loops: the skiff bobs once docked (shader `_Bob`, `_LoopAfterEntrance`), the lateen-sail boat bobs from the start, the bunting flutters (shader flutter, weights baked into the bunting mesh's vertex colours: poles 0, string ~0, pennant tips 1), three gulls circle over the canal (ThemeMotion Spin rings, wing Wobble), the water glints (shader).
    - Gulls: the old thermal flew beyond the bottom of the map's shots; the new rings sit over the canal in front of the square at 0.7 size, so at 55 deg they stay over the water and the quay edge (first try at full size and 2.7-3.5 m looked too big: `Renders/game_plaza_entrance_battle_5.0s_20261203-093905.png`).
    - Textures: the plaza now carries its own copies of the harbor palette and horizon (each game theme is self-contained), instead of sharing the old harbor's.
  - Checks: ThemeContentRules and the end-pose check pass; 63 renderers, 277k triangles (the unoptimized harbor meshes; mobile optimisation not done); no magenta pixels in any capture. Export dry run: only refusal is that the game has no ThemeContent yet (platform sync is the dreamsquad coordinator's step); no GUID conflicts.
  - Before: `Renders/before_staging_ApricotHarborPlaza_map004_Battle_20261203-093819.png` (Dreamsquad map_004 render, no entrance)
  - After: `Renders/game_plaza_battle_16x9_20261203-094115.png`, entrance frames `Renders/game_plaza_entrance_{battle,placement}_*s_20261203-094115.png`, videos `Renders/game_plaza_entrance_battle_20261203-094115.mp4`, `Renders/game_plaza_entrance_placement_20261203-094115.mp4`
- 2026-12-03 Revision: "연출을 탑뷰 기준으로 잡지마 40~60범위내에서 잘보이는것으로"
  - Finding: the map cameras fit the board at any pitch, so at 40-60 deg the canal is only the bottom 13-15 % of the screen (water visible to about 1.8 m past the quay at 16:9). The flat market skiff read there only in its last seconds; its path had been laid out as a top-view plan.
  - Changes: the arriving boat is now the lateen-sail boat (hull 3.3 m, mast 2.8 m): its sail shows above the bottom edge while the hull is still out of view and turns broadside to the camera as it comes alongside. Same berth beside the dock stairs (x -3.4, z 8.08), path from below the screen between the right-hand jetty and the stairs, gentler ease (power 1.8). The market skiff stays moored at the left jetty as in the original scene and bobs from the start; the sailing boat bobs once docked and casts no static shadow.
  - Judged through 40 / 50 / 55 (map_004 battle) / 60 deg shots built from the map's battle framing; the top-view shots stay only as fill checks.
  - Before: `Renders/game_plaza_entrance_battle_5.0s_20261203-094115.png`, `Renders/game_plaza_entrance_battle_20261203-094115.mp4`
  - After: `Renders/game_plaza_entrance_{pitch40,pitch50,battle,pitch60}_*s_20261203-101833.png`, `Renders/game_plaza_entrance_40-50-55-60deg_20261203-101833.mp4`
  - Exported to Dreamsquad (`Theme/ApricotHarborPlaza/`, branch map-theme-staging) on the coordinator's go: 42 files written, 18 old files removed, prefab GUID kept; the user has not seen this version yet.
- 2026-12-03 Revision: "왜 트램이있는 위치엔 뭐가없는거냐" / "각도도 각도지만 카메라의 위치도있음. 연출은 원래 구현되어 있던버전을 최대한 살리는방향으로"
  - Finding: the tram stood still and the crossing lamps were gone: the first Dreamsquad export had stripped the original square's PlazaLife loop (Timeline, 32 s) and the staging pass had replaced only parts of it (new gull rings, shader bob on the boats).
  - Changes: the loop is the original PlazaLife again, its clips copied from HarborDay.playable into the theme's own Timeline (`Game/ApricotHarborPlazaLife.playable`, played by ThemeStage as the ambience): tram 07 waits at the station, runs to the market and back; the crossing lamps blink (restored, Signal colour on Theme Unlit 2D); the lateen-sail boat and the market skiff ride at their moorings; three gulls circle over the canal on their original thermal. My gull rings and boat bob materials are gone; the saved pose is the loop's first frame. Kept from the staging pass: bunting flutter and water glint (shader).
  - Entrance: the lateen-sail boat sails in from 6.4 m astern (below every 40-60 deg view) to its own original mooring beside the right-hand jetty, bow first, and its own loop keeps riding it meanwhile (an anchor above the boat carries the entrance). Moving parts (sailing boat, tram, gulls, lamps) cast no static shadow.
  - Trade-off seen in the captures: the original mooring is at the bottom-right corner of the map_004 frame, so at 55 deg only the sail and bow show at the end; at 40 deg the boat is at the right edge. The tram, at the top edge, shows whole at 40 deg and only its lower edge at 55-60 deg with map_004's camera position.
  - Before: `Renders/game_plaza_entrance_40-50-55-60deg_20261203-101833.mp4`
  - After: `Renders/game_plaza_entrance_40-50-55-60deg_20261203-102828.mp4`, frames `Renders/game_plaza_entrance_{pitch40,pitch50,battle,pitch60}_*s_20261203-102828.png`; no magenta pixels; content rules and end pose pass. Not exported yet (Dreamsquad still holds the 101833 version, uncommitted).
- 2026-12-03 Revision: "2048로줄여" (the horizon texture came into the game at 4096: the harbor metas' Android/iOS caps are not overridden, so the default 4096 shipped)
  - Changes: ApricotHarborPlazaGame caps every game texture at 2048 (TextureImporter default size); only the horizon changed. The horizon is hardly in the map cameras' frames: the captures differ only by water glint, bunting and gull timing (`Renders/game_plaza_*_20261203-103019.png`).
  - Exported to Dreamsquad again (the restored-PlazaLife version): 44 files written, 4 old files removed, prefab GUID kept, subfolder .meta files kept. Mooring choice for the arriving boat (original mooring vs beside the stairs) still open with the user; the export keeps the original mooring.
- 2026-12-03 User on the staging: "1 냅둬" (the arriving boat keeps its original mooring) / "2 ㄱㄱ" (commit BGMaster).
  - Deterministic build (dreamsquad coordinator's request): ApricotHarborPlazaGame now reuses Timeline tracks and clips by name and updates the existing prefab in place (ThemeStageKit, Sky Island session, 93134fa). Three builds in a row without changes wrote byte-identical Game/ files (47); the saved prefab passes the content rules again after the in-place update. The Game/ files are re-exported to Dreamsquad from this commit.
  - Captures kept in git: the four-angle videos (`Renders/game_plaza_entrance_40-50-55-60deg_20261203-101833.mp4`, `..._20261203-102828.mp4`), `Renders/game_plaza_entrance_{battle,placement}_20261203-094115.mp4`, and the stills `before_staging_*_20261203-093819.png`, `game_plaza_entrance_battle_5.0s_{20261203-093905,20261203-101833,20261203-102828}.png`, `game_plaza_entrance_pitch40_5.0s_20261203-102828.png`, `game_plaza_battle_16x9_{20261203-094115,20261203-103019}.png`, `game_plaza_pitch40_16x9_20261203-103019.png`. The other frames cited above stay on disk, not in git (about 300 MB).
- 2026-12-03 Check: the user changed map_004's battle camera in Dreamsquad (FOV 22 -> 23, position offset (0, -0.340, -0.482) -> (0, 0.0879, 0.2184)). Through it the tram, its stop and the crossing lamps show almost whole at the top, but the canal shrinks to about 4 % of the bottom: the lateen-sail boat's arrival at its mooring is out of a 16:9 / 21:9 frame (a sail tip in the 4:3 corner) and the gulls are not seen. Captures: `Renders/game_plaza_entrance_*_20261203-120533.png`, `Renders/game_plaza_entrance_40-50-55-60deg_20261203-120533.mp4` (the video is in git, the frames are not); Game/ unchanged.
  - User: "그대로 둠" (keep the boat at its mooring). Rule via the dreamsquad coordinator: map cameras are adjusted only in the game project; a camera change alone does not rebuild or re-export the theme.
  - The builder pins the shots the theme was built and approved with (map_004 before the change: battle 55 deg, FOV 22, offset (0, -0.340, -0.482)); `ThemeStageKit.MapShots["map_004"]` follows the game's camera and is only for checking it. Nothing in Game/ depends on the camera (captures only); a rebuild with the pinned shots writes the same Game/ bytes as 353c627.
- 2026-12-07 Cleanup: "21x12가 메인임 다른 항구는 지워도 무방" → "ㄱㄱ".
  - Removed: `Assets/Scenes/ApricotHarbor.unity`, `Assets/Scenes/ApricotHarborPlaza.unity` (29 x 12), `Assets/Art/ApricotHarbor/Editor/HarborSquare21.cs` (it built the 21 x 12 scene from the 29 x 12 one). The 21 x 12 scene is now the original and is edited directly.
  - Tools pointed at the 21 x 12 scene: `HarborMeshTools` (scene list, snapshot), `FrameStatsProbe`, `FestivalEditorBridge` (battle scene list, floor A/B, harbor snapshot, fishmonger removal).
  - Kept: every asset under `Assets/Art/ApricotHarbor/` the 21 x 12 scene and the game theme use. `ApricotHarbor.prefab` was used only by the removed harbour-view scene; removed too (user: "프리팹도 지우고").
- 2026-12-07 Revision (sun height): "해 65도로 바꿔" (the scene's Morning Sun stood 47 deg; the game used to draw with a fixed 51 deg sun, and with real-time shadows the bunting and buildings threw long shadows over the board).
  - Changes: `Assets/Scenes/ApricotHarborPlaza21x12.unity` Morning Sun rotation only: elevation 47.4 -> 65 deg, same compass direction (azimuth -129.8 deg). The game theme copies the scene's sun (`ApricotHarborPlazaGame`).
  - Captures: game shots `ArtSource/ApricotHarbor/Renders/game_plaza_*_20261207-203747.png` (before: `_195100`).
- 2026-12-07 Deploy (theme content 0.2.0): theme-owned sun (65 deg), shadows and post, no 2D-renderer workarounds.
  - Game theme: 6 changed, 1 new (ApricotHarborPlazaPost).
  - Captures: `game_plaza_*_20261207-203747.png`.
  - Method 1 (game repo on this computer; coordinator dreamsquad-48). BGMaster origin/uber-theme-cel b8f062c; THEME_MANIFEST bgmaster 465bac2, themeContent 0.2.0.
  - Dry run: no refusals; the pre-rewrite hashes in the game's records were mapped to their new hashes; .meta hashes recorded for the first time.
  - Game side: dreamsquad origin/master 23c01d4c (2026-12-08, fast-forward; rebased onto 730406a1 iOS CI, no shared files):
    - f97f825b: platform 0.2.0, both themes, heart base on Theme Cel, MapGroundShadowMap removed, ground-shadow test on the real sun
    - 4fe6f950: map camera post on while a theme is shown (MapVisualSession restores the old value)
    - d0ec7d47, 35951b62: Rooty, battle and deploy effects cast no shadow
    - 725cb402, 3161c582, 23c01d4c: map guides, ADR-0004 fields, follow-up 49 (mobile cost of real-time shadows, extra lights and post; no low-tier fallback yet)
    - After the rebase: governance passed, Unity compiled clean, editor tests 251 passed / 0 failed / 5 skipped (build-target only). BGMaster check: game copy equals 0.2.0, both THEME_MANIFEST bgmaster 465bac2.
  - User decisions on the way: post on everywhere ("ㄱㄱ"), Rooty's shadow off ("ㄱㄱ"), BGMaster push ("ㄱㄱ").
