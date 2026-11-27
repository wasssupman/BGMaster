# Production Brief: Steampunk

Run under `theme-production`. Each gate is ticked only with its evidence, in the same edit that logs it,
and with the judge named. Independent reviewers read only what is above the gate log heading.

## Request (user, verbatim)

> 스팀 펑크 테마 만들어보자

## Scene answers

- **Battle area:** 29 × 12 m (user: "29 × 12 m (권장)")
- **Place:** 비행선 부두 (user: "비행선 부두")
- **Required props (user ideas):** 계류 중인 비행선, 화물 크레인과 상자, 보일러와 가스 탱크, 가스등과 난간
  (user picked all four: "계류 중인 비행선 (권장), 화물 크레인과 상자 (권장), 보일러와 가스 탱크 (권장), 가스등과 난간")
- **Textures (user):** "주요 프랍들은 고유 텍스쳐 제작하여 맵핑해서 제작해라"
- **Exclusions:** 기본만 - 글자, 로고, 전투영역 바닥의 문양이나 도로 표시 없음 (user: "기본만 (권장)")
- **Time of day / mood:** 늦은 오후, 따뜻한 황동빛 (user: "늦은 오후, 따뜻한 황동빛 (권장)")
- **References:** none at first (user: "없음 (권장)"). Changed after the first concept image (see Style).
- **Style (user):** "현재 만들어둔 항구신을 주요 참고 씬으로. 드래곤 프린스, sword x staff등의 카툰 화풍을 적용하자"
  - Main reference scene: Apricot Harbor captures `ArtSource/ApricotHarbor/UnityView.png`, `ArtSource/ApricotHarbor/PlazaView.png`
  - Also: The Dragon Prince. Sword x Staff dropped (could not be confirmed; user: "ㄱㄱ 항구씬이랑 드래곤프린스 기준으로 다시 만들어")
- **Fixed conditions kept?** yes (user: "그대로 유지 (권장)")

## Hard rules

These are out of the realistic-imagine debate. Only the user changes them.

1. No people.
2. 1 Blender unit = 1 m = 1 Unity unit.
3. Fixed battle camera `BattleCameraDefaults` (Assets/Art/Themes): perspective, vertical FOV 27°, 48° down, at
   (0, 26, 23.2); ~64 px/m at the arena centre at 1080p. It sees ground only to about x ±15 m at the arena's
   middle, so the West / East strips are narrow on screen. A point at height h shows ~0.9·h m further north at
   screen centre, up to ~1.45·h at the top edge.
4. South (camera side) props ≤ 1.1 m.
5. The battle area stays clear for fighters.
6. Individually built theme props on all four sides.
7. No text or logos anywhere.
8. No painted motifs, patterns or road markings on the battle-area floor.
9. Major props get their own unique textures, made for them and UV-mapped (user: "주요 프랍들은 고유 텍스쳐 제작하여 맵핑해서 제작해라").

## Zone map

The zone map replaces the old per-zone layout table, so height rules live here. Coordinates: arena x ±14.5, y ±6,
north = +y = top of screen. Agreed by realistic-imagine (text mode, 3 rounds).

| 구역 | 범위 | 높이 규칙 | 상상 | 허용되는 것 | 근거 |
|---|---|---|---|---|---|
| 전투영역 바닥 | x±14.5, y±6 | 평평(0) | 금지(고정) | 동서 방향 목재 판재, 남북 방향 볼트 줄(넓고 일정한 간격, 바둑판 아님), 판재 결 수준의 약한 마모. 마모판, 기름때, 레일, 해치, 배관, 톱니 장식, 그림자 줄무늬 없음 | 고정 규칙 5·8 |
| 전투영역 가장자리 | 경계선 바깥 0~0.8 m | 바닥과 같은 높이(≤5 cm), 서 있는 물체 없음 | 금지(합의) | 재질 바뀌는 자리만: 북쪽은 판재와 철판 에이프런 이음(y+6.8), 서·동은 철 기단 이음(\|x\|≈15.3), 남쪽은 이음 없이 판재가 이어짐. 네 변 같은 테두리 금지 | 그린 경계선 방지, 남쪽 투영 여유 |
| 북(화면 위) | x±17, 에이프런 y+6.8~+9, 곤돌라 y+9.3~+12, 그 너머 공중 | 높이 자유, 위쪽은 잘림(보이는 한계: y+7은 5.25 m, y+8은 4.56 m, y+9는 3.88 m) | 허용 | 리벳 철판 계류 에이프런, 볼라드와 캡스턴(탑승교 입구 피함), 탑승교와 난간 출입 틈, 철망 씌운 낮은 등(약 1.2 m), 가스탱크 2단 거치대(에이프런 서쪽 끝 x -15.2~-12.6, y 7.0~8.2, 약 2.5 m), 가스관·문 형태 파이프 브리지(통로 2.4×2.1 m)·기낭 주입 호스를 한 줄(y≈8.55)로, 배 선체 모양의 목재 곤돌라(x -11~+8)와 양 끝 축의 황동 프로펠러(x≈-11.6, +8.6), 선미 지붕 남쪽 배기관(x≈-10.6, y≈9.6, 2.5~3.1 m, 기낭 밖에서 서쪽으로 증기, 굴뚝 없음), 에이프런 위로 내민 기낭 아랫배(높이 3.5~5 m, x -10~+8, 양 끝 좁힘, 화면 위 끝 곡선 띠), 크레인 지브 끝(x≈+12, y≈+8, 약 4.0 m)과 갈고리 줄, 그물 짐(높이 2~3.5 m) | 무대 뒤, 투영은 북쪽으로만 감 |
| 남(화면 아래) | x±13, 갑판 y-6.8~-8.0, 그 너머 공중 | ≤1.1 m(고정). 모든 소품의 북쪽 면은 y≤-6.8. 그림자는 북쪽 면 기준: 북쪽 면 y + 1.34·h ≤ -6.05 | 허용(1.1 m 안에서 모양·재질만) | 열린 철 난간(y-7.8, 0.9 m, 기둥 2 m 간격, 윗·중간 난간만), 기둥 위 철망 랜턴(합계 ≤1.1 m), 모래 밸러스트 자루와 공구함(앞줄, ≤0.6 m), 소방 호스 릴(0.9 m, 중심 y-7.5). 갑판 끝은 얇은 판(≤0.4 m)과 구멍 뚫린 리벳 트러스, 그 사이로 구름 | 고정 규칙 4, 그림자 계산 |
| 서(왼쪽) | 실제 물체는 x-15.3~-20 너머, 화면에 보이는 곳은 x-15.3~약 -17.4, 중요한 것은 y+4~+9 | 높이 자유. 위 모서리에서 약 5 m 위는 잘림. 키 큰 것은 y≥+3.5, y+2~+3.5는 낮은 것만 | 허용 | 보일러 하우스 철 기단, 리벳 보일러, 잘리는 굴뚝과 증기, 빛나는 호박색 유리 수위관, 숫자 없는 압력계, 증기 휘슬 다발, 밸브(y+2~+3.5는 비우거나 낮은 것만; 가스탱크는 북 행 거치대로 옮김), 키 큰 가스등(북서 구석, 거치대 앞 (-15.5, 6.6)), 계류탑 격자 기단과 나선 계단(중심 (-17, 10.6), 서쪽 기단이 북쪽으로 나온 받침 x -24~-15.3, y 9.0~12.5 위, 위쪽 잘림, 세로 깃발), 보일러 옆 기름때 | 고정 규칙 6, 그림자는 y≥+3.5 |
| 동(오른쪽) | 실제 물체는 x+15.3~+20 너머, 화면에 보이는 곳은 x+15.3~약 +17.4, 중요한 것은 y+4~+9 | 서와 같음(그림자는 바깥으로 가서 제한 없음) | 허용 | 화물장 철 기단, 크레인 기단과 노출된 선회 톱니(지브는 화면 안으로 들어옴), 윈치, 상자 더미, 통, 손수레 길(기름때는 여기만), 화물 승강기 우리(화면 밖 허용), 풍향계와 풍속계 마스트((15.6, 6.5), 세로 깃발), 크레인 기단 가스 작업등(약 3.0~3.6 m). 모든 물체는 바닥판 위(y≤+9.0, 크레인 기단 0.1 m 예외) | 고정 규칙 6 |
| 머리 위 | 2.5 m 이상 공중 물체 | 반드시 y≥+6.8 또는 \|x\|≥15.3. 전투영역 위와 남쪽 위에는 없음. 화면을 가로지르는 줄 없음 | 허용(위치 제한) | 기낭 아랫배, 기낭에서 탑과 볼라드로 가는 계류줄, 주입 호스, 크레인 지브와 갈고리 줄, 세로 깃발 | 투영 규칙 |
| 배경(부두 너머) | 북쪽 y>+12, 남쪽 트러스 사이 | 모두 갑판보다 아래 | 허용 | 노을빛 구름바다, 구름 위 줄에 매인 놋쇠 가스 부표(오른쪽 하늘 틈 x +11~+14, y 14~17, z -2.5~-4), 내려다보이는 먼 두 번째 비행선(왼쪽 하늘 틈 (-22, 30, -14), 길이 8 m), 구름 위로 솟은 먼 탑 꼭대기 | 카메라가 내려다봄 |
| 조명 | 장면 전체 | 해 방위 남남서(약 200°), 고도 ≥35° | 금지(합의) | 따뜻한 황동빛, 북북동으로 길게 지는 그림자. 그림자가 전투영역에 줄무늬로 들어오지 않음 | 그림자 계산 |

- **Build note (realistic, minor):** propellers sit on end shafts of the gondola (x -11~+8): x≈-11.6 and +8.6 (updated at G1).
- **Debate log:** `Source/realistic_imagine_log.md` (3 rounds, agreed, no hard-rule exclusions).
- **Revision 1 zone-map additions (imagination boost; user: "니가 어울리는방향으로 추가해서진행해"):** all 허용 rows; decorative gears, filigree and rivet crowns are allowed outside the arena and edge band.
  - 북: glowing-gas supply line (glass tanks with swirling amber/teal gas on the rack, fly-ball governor (-13.9, 7.6) z 2.5~3.3, glass segments on the pipe / bridge / hose with light pulses up to the envelope, emissive ≤ 0.6, pulse 3~4 s); clock-style pressure dial on the pipe bridge (0, 8.55) d 0.9 z 2.5~3.4 (ticks only) + glass flow meter with a paddle wheel (1.6, 8.55); gondola drive train (shaft z ~1.9, gear boxes x -8, -4, +4.5, broken at the gangway door x -1.1~+1.1; 4-blade brass propellers with gear hubs, slow spin); capstan flywheels (-8.5, 7.6), (3.6, 7.6) z 0.9~1.2.
  - 머리 위: armillary navigation sphere hung from the envelope belly at x ≈ -4.0, y 8.3, z 2.4~3.6 (clear of the mooring line and the lamps); 4 cold gas lanterns on chains under the envelope x -8.5, -2.5, +3.0, +6.5, y 7.8, bottom z ≥ 2.7, sway 3°.
  - 서: mooring-tower signal lamp (-15.2, 9.6) top ≤ 3.4 m with a slow fade (≥ 3 s, no blinking, no code) + semaphore arms (-15.3, 9.2) z 1.8~3.3; steam calliope (7 brass pipes 0.8~2.2 m) on the boiler front at y ≥ +4.0. West shadow rule tightened: pieces over 2 m with |x| < 15.6 stand at y ≥ +4.0.
  - 동: crane-base gear wheel d 1.4, centre (16.1, 6.8), z 0.6~2.0 (x 15.4~16.8, clear of the mast); wind mast ~3 m with a copper airship vane, arm at 3.7~4.0 m (clear of the work lamp).
  - 남: pneumatic tube as the railing's middle rail (x -13~+13, y -7.8, z 0.40~0.58) with brass capsules ≤ 1 m/s, receivers (±11.0, -7.5) 0.85 m; engine telegraph (-1.0, -7.59) 1.0 m (dial ticks only); railing post gear crowns within 1.1 m; wrench lying on the tool chest (≤ 0.57 m); brass hose reel with a side-mounted gauge (≤ 0.91 m). Steam in the south only below 1.1 m and only drifting south, rare. All shadow ends south of -6.05.
  - 배경: buoys with brass fins and small vanes; distant airship with a paddle wheel, slow 0.5 m drift.
  - Motion: slow everywhere; at the bottom row and the two side strips at most 2~3 things moving at once; nothing moves over the arena.
  - Not added: south safety valves (bottom row crowding); the under-deck lift rotor (little on screen, a setting change).
  - As built (moved to avoid overlaps): gondola gear boxes x -8.0, -5.85, +4.5, drive shaft z 2.05; envelope lanterns (-6.5, 8.3), (-2.2, 7.9), (2.8, 7.9), (4.4, 8.1) (belly narrows at the ends; two first spots sat on mooring lines); flow meter x 1.35 (on the bridge leg), the fill hose leaves its top; armillary 1.46 m clear of the mooring line; crane gear tier M; wind mast 3.75 m; calliope puffs replace the whistle steam; the telegraph dial is tilted with ticks on the upper arc only (a camera-facing round dial with two dark ticks and a red knob read as a face - hard rule 1).
  - As built after the Revision 1 findings round 1: pneumatic tube z 0.66~0.84 just under the top rail (one merged shadow band); receivers brass funnel + bell, top 0.88 m; lantern (4.4, 8.1) moved to (3.6, 8.1); gondola gear boxes replaced by meshing gear pairs (gear d ~0.6 + pinion d ~0.36, spokes, 8~10 teeth); wind mast 2.7 m with the copper airship vane at 2.75 m; calliope south of the gauge (y 4.95~5.35, tops 1.35~1.85 m, x -15.53), sight glass at the north end; distant airship with a solid ribbed hull, dark gondola with amber windows, paddle discs; semaphore arms brass with black end plates; signal lamp with a halo, 4.5 s fade; glass tanks with painted swirl and window bands; buoy fins 0.5 m teal.
  - As built after round 3: gondola gear pairs side by side (east-west mesh, solid brass web gear 10 teeth + copper pinion 8 teeth, no caps; pinions x -8.58, -5.27, 3.92) - the stacked version read as little top-hatted figures (hard rule 1); envelope lanterns (-7.0, 8.3), (-2.4, 7.9), (2.2, 7.9), (6.6, 8.3); distant airship (-24, 38, -18) in clear sky, blunt nose east, cruciform tail west, steel-blue paddle discs; wind vane nose west, swing ±20°; pneumatic tube is its own prop `SM_PneumaticTube` with no shadow (rail shadow back to a thin band); semaphore moves about every 10 s, governor 30°/s, calliope puffs once per 20 s, signal lamp 6 s fade; dial needle gentle 5° tremble.
  - Motion: `Assets/Art/Steampunk/SteampunkMotion.cs` (Spin, Swing, Wobble, GlowPulse ≤ 0.6x glow period ≥ 3.5 s, Slide, Puff, Drift) attached by SteampunkBuilder; capsules 0.8 m/s with a 5 s pause at each end; side strips and the south row ≤ 2~3 moving at once.
- **G3 West addition (QA finding, no layout move):** the boiler house's sight glass / gauge (tick marks only) / whistles are now one chunky boiler-front prop `SM_BoilerFront` at (-16.03, 5.9), yaw 30° toward the camera, inside the visible West strip (x -15.35..-17.4, y ≥ 3.5), with the whistle steam above it; the house itself did not move.
- **Zone map changes at G1 (realistic-imagine screen, round 1, agreed):** 북·남·서·동·배경 rows updated - gas tanks moved from the west strip to a rack on the north apron (they were off screen), mooring tower moved onto a plinth at (-17, 10.6), gondola x -11~+8 with the exhaust on its roof, envelope x -10~+8, east tall gas lamp replaced by a crane work lamp, wind mast at (15.6, 6.5), buoys / distant airship moved into the visible sky gaps, south shadow rule from the north face. Log: `Source/ri_screen_g1_r1_*.md`.

## Final scene prompt

2.5D 전투 배경. 구름바다 위 높이 솟은 철탑 꼭대기의 스팀펑크 비행선 부두. 늦은 오후, 화면 아래쪽 약간 왼편(남남서)에서 비추는 따뜻한 황동빛 햇살(해 높이 35° 이상, 그림자는 화면 위쪽으로 길게), 은은한 증기. 높은 앞쪽 카메라가 48° 내려다보는 구도.

- **가운데(전투영역):** 비어 있는 평평한 나무 갑판. 판재는 좌우로 깔리고, 볼트 머리 줄이 넓고 일정한 간격으로 드문드문 지나간다. 칠, 표시, 철판, 얼룩, 레일, 그림자 줄무늬 없음.
- **화면 위쪽:** 판재 갑판이 리벳 철판 계류장과 만난다. 볼라드, 캡스턴, 탑승교 자리만 비운 난간 위 철망 씌운 낮은 등. 계류장 왼쪽 끝에 누운 가스 탱크 2단 거치대가 있고, 가스관이 거기서 나와 계류장을 따라가다 탑승교 위를 작은 파이프 다리로 넘고, 호스가 비행선 아랫배의 주입 밸브로 올라간다. 배 선체 모양의 긴 나무 곤돌라가 옆으로 붙어 계류되어 있고, 양 끝 축에 황동 프로펠러가 달렸다. 곤돌라 뒤쪽 끝 지붕의 짧은 황동 배기관이 기낭 밖 허공 쪽 옆으로 증기를 뿜는다. 기운 자국과 황동 늑골이 있는 기낭이 계류장 위로 낮게 드리워, 화면 위 끝에 잘린 곡선 띠로만 보인다. 화면 오른쪽 끝에서 황동 부두 크레인의 지브가 들어와 탑승교 옆 계류장에 그물 짐을 내린다. 그 너머, 갑판보다 낮은 곳에 노을빛 구름바다, 줄에 매인 작은 놋쇠 가스 부표, 위에서 내려다보이는 먼 비행선 한 척.
- **화면 왼쪽 위 모서리:** 큰 리벳 보일러 하우스. 빛나는 호박색 수위관, 숫자 없는 압력계, 증기 휘슬. 굴뚝과 세로 깃발을 단 격자 계류탑은 위 모서리에서 잘린다. 키 큰 가스등 하나.
- **화면 오른쪽 위 모서리:** 화물장. 상자, 통, 윈치, 손수레, 화물 승강기 우리, 선회 톱니가 드러난 크레인 기단, 세로 깃발을 단 풍향계·풍속계 마스트, 크레인 기단에 단 가스 작업등.
- **화면 아래쪽:** 1.1 m 이하만. 기둥 간격이 넓은 열린 철 난간과 기둥 위 작은 철망 랜턴, 앞줄의 모래 밸러스트 자루와 공구함, 난간 옆 소방 호스 릴. 그 너머 얇은 갑판 끝과 구멍 뚫린 리벳 트러스, 그 사이로 구름이 비친다.
- 사람 없음, 글자 없음, 로고 없음, 가운데 갑판 위에는 아무것도 없음, 하늘을 가로지르는 줄 없음.
- **화풍 (사용자 지정, 기준 씬: Apricot Harbor):** 실시간 3D 게임 화면처럼 보이는 카툰 화풍. 손그림 일러스트처럼 보이면 안 됨.
  - 형태: 큼직하고 단순한 저폴리 덩어리, 면이 보이는 각진 형태, 과장된 비례. 작은 디테일은 형태가 아니라 텍스처에 그린다.
  - 외곽선: 짙은 남색 잉크선, 굵기가 고르지 않은 손맛 있는 선.
  - 음영: 2~3단 셀 음영. 그림자는 검정이 아니라 차가운 파랑·보라 기운. 면마다 평평한 색.
  - 텍스처: 붓 자국이 보이는 손그림 텍스처, 넓은 색면, 잔 노이즈 없음.
  - 색: 채도는 높되 부드럽게. 황동·구리·호박색 불빛과 녹청·청록을 대비하고, 크림색 하이라이트와 하늘색 반사광을 쓴다.
  - 하늘과 구름: 항구 씬처럼 붓으로 그린 뭉게구름. 늦은 오후의 복숭아·라벤더 색.
  - 분위기 참고: 드래곤 프린스(셀 셰이딩 3D, 부드러운 림라이트, 그림 같은 판타지 배경).

**First concept superseded:** `Renders/concept_20261125-133606.png` was made before the style was chosen; its style line was the builder's own, not the user's. Kept as a record only.

**Edited at G1 (user: "프롬프트 문장도 고침 (권장)"):** gas tanks moved to the apron rack (top of screen), the top-right tall gas lamp became a crane work lamp, propellers on end shafts, exhaust on the stern roof - to match the zone map after the G1 screen check.

**User approval:** "ㄱㄱㄱ" (2026-11-25, before the style section was added); style section: "ㄱㄱ 항구씬이랑 드래곤프린스 기준으로 다시 만들어" (2026-11-25)

## Concept image

`Renders/concept_20261125-140210.png` (Codex, prompt `Source/codex_concept_prompt.md`, built from the zone map, style
reference `ArtSource/ApricotHarbor/UnityView.png` given to the image tool).
Superseded, kept as a record: `Renders/concept_20261125-133606.png` (made before the user chose the style).

Where the image disagrees with the zone map, the zone map wins:
- 카메라: 이미지는 실제 전투 카메라(48°)보다 낮고 정면에 가까운 시점입니다. 기낭 전체와 곤돌라가 다 보이지만, 실제 화면에서는 기낭이 화면 위 끝의 곡선 띠로 잘립니다(구역표 북 행).
- 곤돌라: 이미지에서는 갑판보다 높이 떠 있습니다. 구역표대로 계류장 옆에 붙여 계류하고(y+9.3~+12) 탑승교로 잇습니다.
- 배기 증기: 이미지에서는 곤돌라 위쪽 굴뚝에서 뿜습니다. 구역표대로 굴뚝 없이 선미(x≈-11)에서 허공 쪽 옆으로 뿜게 합니다.
- 가스 부표: 이미지에서는 갑판보다 높이 떠 있습니다. 구역표대로 갑판보다 낮게, 구름 위에 둡니다.
- 해: 이미지에서는 해가 화면 위 왼쪽(뒤)에 보입니다. 조명은 구역표대로 남남서(앞쪽 왼편), 고도 35° 이상입니다.
- 계류줄: 이미지에는 없습니다. 구역표대로 기낭에서 탑과 볼라드로 가는 계류줄을 넣습니다(전투영역 위로는 지나지 않음).
- 화면 아래쪽 소품: 호스 릴은 구역표대로 y-7.4 남쪽, 앞줄은 0.6 m 이하만 둡니다.
- 전투영역 왼쪽 가장자리에 작은 그림자가 걸쳐 있습니다. 구역표대로 그림자는 전투영역에 들어오지 않게 합니다.
- 화풍: 기준 씬보다 아직 붓터치가 많습니다. 실제 제작은 화풍 항목(저폴리 면, 남색 잉크선, 셀 음영)과 기준 씬을 따릅니다.
- 바닥은 이미지와 구역표가 같습니다: 판재와 볼트 줄만 있습니다.

**User approval:** "ㄱㄱㄱ" (2026-11-25)

## Brief

- **Type:** environment theme (battle backdrop) built from individual props
- **Target:** Unity 6 URP, PC; fixed battle camera
- **Style:** cartoon, matched to Apricot Harbor (see the 화풍 line in Final scene prompt)
- **Pivot:** floor contact, base centre; prop front faces Blender -Y
- **Export:** one FBX per prop (-Z forward, Y up, baked space transform, unit scale), layout JSON, Unity prefabs
- **Budgets:** per prop S ≤ 150 / M ≤ 600 / L ≤ 1,500 tris; scene ≤ 30,000 tris and ≤ 35,000 GPU verts;
  per frame target ≤ 120,000 verts
- **Texture plan (user decisions 2026-11-25):**
  - Unique textures (rule 9) for the 7 landmarks: gondola, envelope, boiler house, crane, mooring tower, gas tank rack,
    deck floor (planks + bolt rows). User: "랜드마크 7개 (권장)". Each gets real UVs and its own painted texture (1024 px).
  - All other props share one painterly palette atlas, Apricot Harbor style.
  - Shader: Festival Cel + Harbor Ink, tints matched to Apricot Harbor. User: "Festival Cel + Harbor Ink (권장)".
    - Since Revision 3 (2026-11-27) the painted materials use the shared `BGMaster/Theme Cel` shader (`Assets/Art/Themes/Shaders/`), which draws the same picture as Festival Cel. Glow, particles and the outline are unchanged.
  - Unity: add an optional per-prop material/texture list to the shared `ThemeSceneBuilder.cs` (empty = old behaviour;
    rebuild one existing theme to check). User: "공용 빌더에 선택 항목 추가 (권장)".
  - `fest_kit` (shared) is not edited: the Steampunk sun direction is set at runtime from the steampunk scripts.
- **Active skills:** blender-director, stylized-style / cartoon-style (Apricot Harbor + The Dragon Prince), genre-action-combat,
  environment-artist, prop-artist, vehicle-artist (airship), uv-workflow, texture-workflow, materials, set-dressing,
  lighting, lookdev, asset-optimization, unity-export, qa-review

## Gates

- [x] G0 Scene refinement
- [x] G1 Blockout
- [x] G2 Props
- [x] G3 Dressing and light
- [x] G4 Export
- [x] G5 Unity
- [x] G6 QA
- [x] G7 Hand-off

## Gate log

Entry shapes:

```markdown
- **G0 Scene refinement: PASS (user: "<prompt approval words>"; "<image approval words>")**
  - **Realistic-imagine (text):** 합의 - ...
- **G1 Blockout: PASS (user: "<words>")**
  - **Capture:** `Renders/<file>`
  - **Realistic-imagine (screen):** 위반 0건 - ...
- **G3 Dressing and light: PASS (reviewer: SHIP WITH NOTES)**
- **G4 Export: PASS (measured: FBX check 33/33, scene 9,833 tris)**
- **G6 QA: PASS (reviewer: SHIP)**
  - **Visual QA (independent):** SHIP - ...
  - **Realistic-imagine (screen):** 위반 0건 - ...
```

### Steampunk log

- **G0 Scene refinement: PASS (user: "ㄱㄱㄱ"; "ㄱㄱ 항구씬이랑 드래곤프린스 기준으로 다시 만들어"; "ㄱㄱㄱ")**
  - **Final scene prompt + zone map:** approved "ㄱㄱㄱ"; style section added afterwards and approved "ㄱㄱ 항구씬이랑 드래곤프린스 기준으로 다시 만들어".
  - **Concept image:** `Renders/concept_20261125-140210.png`, approved "ㄱㄱㄱ". Superseded record: `Renders/concept_20261125-133606.png`.
  - **Realistic-imagine (text):** 합의 - 3 rounds, imaginer/realistic called by name; floor 판재+볼트 줄만, north strip made an iron apron, envelope shown as a cropped band, shadow-safe placement (south front row ≤0.6 m, west tall pieces y≥+3.5, sun SSW ≥35°); no hard-rule exclusions; log `Source/realistic_imagine_log.md`.
- **G1 Blockout: PASS (user: "승인, G2 진행")**
  - **Capture:** `Renders/g1_blockout_20261125-142111.png` (battle camera); overview `Renders/g1_blockout_overview_20261125-142113.png`.
    Earlier rounds: `Renders/g1_blockout_20261125-140709.png`, `Renders/g1_blockout_20261125-141729.png`.
  - **Realistic-imagine (screen):** 위반 0건 - 3 rounds; round 1 found 8 + 3 issues (floating tower and mast, pipe bridge blocking the gangway, envelope too long over the exhaust, overlaps, gas tanks and buoys off screen, hose-reel shadow 4 cm into the arena), round 2 found 3 must-fix (exhaust height, buoys behind the propeller, open railing ends) + minor; all fixed, both agents 위반 0건 in round 3. Zone-map 허용 rows changed (see Zone map note). Log `Source/realistic_imagine_log.md`.
  - **Layout source:** `Source/steam_layout.py`, `Source/steam_blockout.py`; Blender file `Steampunk.blend` (new file, saved from the live session; CityFestival.blend untouched).
- **G2 Props: PASS (measured: budget gate 0 FAIL, 46 props, scene 8,153 tris placed)**
  - **Budget gate:** `FAILS [] | scene tris (placed) 8153 | layout props without a mesh []`; largest XL MooringTower 582/2000, BoilerHouse 534, CraneBase 414, Envelope 410, Gondola 380; 72 instances, 14 socket lights.
  - **Prop sheet:** `Renders/g2_propsheet_20261125-144052.png` (supersedes the badly framed `Renders/g2_propsheet_20261125-144032.png`).
  - **Battle camera:** `Renders/g2_battlecam_20261125-144159.png` (after the deck fix below); before: `Renders/g2_battlecam_20261125-144022.png`.
  - **Textures:** `Assets/Art/Steampunk/Textures/` - T_SteamColors_BC 2048x1024 palette atlas; 7 landmark sheets 1024x1024 (Gondola, Envelope, BoilerHouse, Crane, MooringTower, GasTankRack, DeckFloor), real planar UVs, materials MAT_Steam_<Name>.
  - **Found and fixed:** the deck floor read busy (bolt rows every 2 m, two bolts per plank, 0.32 m planks, hard seams) against "볼트 줄 드문드문"; now 0.5 m planks, one bolt per plank every 4 m, softer seams.
  - **Deviations from footprints (no zone-map rule broken):** arena is part of SM_DeckFloor (no separate rectangle); SM_MachineBase 17.0 m deep (closes the gaps to the south edge and the apron), apron x ±15.3; gondola hull hangs to about -1.25 m in open air; gangway hand-lines 0.98 m; fill hose ends at the valve ~3.6 m.
  - **Open for G3:** steam not built; real-shadow check of the G1 shadow rules; cloud sea is a plain plane; boiler house only a sliver at the left edge; envelope shows only as a ~15 px band at the top edge - user kept the zone map: "지금 구역표 그대로"; Unity builder per-prop materials at G5.
  - Sources: `Source/steam_palette.py`, `steam_landmarks.py`, `steam_textures.py`, `steam_props.py`, `steam_scene.py`.
- **Procedure gaps (found and fixed, 2026-11-25, after the user asked whether blender-director was followed):**
  - blender-director and the specialist skills (sci-fi-punk-worlds, cartoon-style, hand-painted-style, prop-artist,
    texture-workflow, lighting, lookdev) were listed in Active skills but never loaded for G1-G3; the G2/G3 builder was
    not told to load them. User: "멈추고 스킬부터 로드한 뒤 다시 시작해" - G3 work stopped; skills loaded; restart.
  - No written Reference Analysis before matching the concept / Apricot Harbor: now `Source/reference_analysis.md`.
  - G3 lookdev pass 2 changed two things (ink weight + exhaust steam shape); the restart keeps one variable per pass.
  - G2 numbers were taken from the builder's report: re-run by team-lead now - `FAILS [] | scene tris (placed) 9533`,
    49 props (includes the G3 steam props and cloud sea added after G2).
  - 210 orphan meshes were purged without a backup (blockout leftovers). Backup now taken before further changes:
    `Backups/20261125-145541/` (Source, Steampunk.blend, Textures).
  - G3 fix round 1 was stopped mid-way; only the deck texture change (blotch layer removed) was applied before the stop.
- **G3 Dressing and light: PASS (reviewer: SHIP WITH NOTES)**
  - **Visual QA (independent, interim):** SHIP WITH NOTES - round 3 on `Renders/g3r3_final_20261125-151545.png`, `Renders/g3r3_shadowcheck_20261125-151547.png`, `Renders/g3r3_overview_20261125-151548.png` + crops `Renders/g3r3_crop_boiler_20261125-151553.png`, `Renders/g3r3_crop_craneload_20261125-151553.png`, `Renders/g3r3_crop_airship_20261125-151553.png`, `Renders/g3r3_crop_bollard_20261125-151553.png`. No blocker, no major.
  - **Review history:** first review NO-SHIP on `Renders/g3_final_20261125-144754.png` (2 major, 5 minor); round 1 NO-SHIP on `Renders/g3r1_final_20261125-150008.png`; round 2 NO-SHIP on `Renders/g3r2_final_20261125-150856.png`; round 3 SHIP WITH NOTES. Work restarted with the skills loaded (see Procedure gaps).
  - **Findings tracked:** floor blotches fixed; boiler house partial → minor m5 (whistle bundle not legible, sight glass cut at the screen edge; the west strip is ~60 px wide on this camera); crane load partial (net reads as a bundled sack); black octagon fixed (hand-cart wheel); flat cloud slabs fixed; distant airship separation fixed (n5: reads as a flat lavender disc); buoy tethers fixed; bollard tops fixed; boiler front vs edge band closed (measured x -15.370, 7 cm outside the band line, 0.87 m from the arena line - recheck in Unity).
  - **Open, Unity-only (G5/G6):** m2 cel bands / cool shadow contrast; m4 deck brushwork; the 3-5 px orange strokes on the boiler front that QA asked to check against rule 7 - team-lead checked: the hit object is SM_BoilerFront (MAT_Steam_BoilerHouse) and `T_SteamBoilerHouse_BC.png` holds no letters or numbers (copper plates, gauge with ticks and a needle); recheck in the Unity capture.
  - **Lookdev passes (one variable each):** round 1 deck albedo / shade tint / sun angle (`Renders/g3r1_lookdev1_20261125-145852.png`, `Renders/g3r1_lookdev2_20261125-145907.png`, `Renders/g3r1_lookdev3_20261125-145927.png`); round 2 sky fill (`Renders/g3r2_lookdev1_20261125-150838.png`). Lights: LGT_Key_Sun (az 200°, el 35°), LGT_Rim_Back, world sky fill, 14 socket lights.
  - **Visual match:** `Source/g3r2_visual_match.md` 8/10 Match or Close (Lighting and contrast Miss, preview limit).
  - **Measured:** budget gate `FAILS []`, scene 7,950 tris; nothing inside |x|<15.3, |y|<6.8; south max 1.1 m.
  - **Backups:** `Backups/20261125-145541/`, `Backups/20261125-150344/`, `Backups/20261125-151222/`.
- **G4 Export: PASS (measured: FBX check 50/50, scene 7,950 tris, ~10,663 GPU verts)**
  - **Validation (asset-optimization, validation-checklist):** `Source/g4_validation_report.md` - 50 library props all within tier; 0 loose verts/edges, 0 degenerate faces, 0 unused slots; scale 1 / rotation 0; SM_/MAT_Steam_/LGT_ names; 10 material groups (Colors, Glow, Clouds + 7 landmarks). Non-manifold edges are the fest_kit hidden-face cull (open shells, by design). No LODs / no collision (project overrides: fixed camera, static backdrop).
  - **Budgets:** scene 7,950 / 30,000 tris; GPU verts estimate 10,663 / 35,000 (unique vertex+UV+split normal per loop).
  - **Export:** 50 FBX in `Assets/Art/Steampunk/Props/` (-Z forward, Y up, baked space transform, FBX_SCALE_UNITS, smoothing off, path_mode STRIP, no embedded textures, LGT_ socket empties); layout `Assets/Art/Steampunk/SteampunkLayout.json` 76 entries (arena 29x12, camera (0,26,23.2) pitch 48 FOV 27 perspective; SM_ArenaFloor skipped, the arena is part of SM_DeckFloor).
  - **Re-import check:** `Source/steam_fbx_check.py`, headless Blender, `FBX CHECK 50/50`, 0 FAIL lines (log `Source/g4_fbx_check_20261125.txt`, team-lead re-read the log and counted the files and layout entries).
  - **Note:** BallastBags sit 4.4 cm into the deck (sacks settling; below the 15 cm "sunk" miss) - recheck by eye at G6.
  - **Backup:** `Backups/20261125-152239/`.
- **G5 Unity: PASS (measured: objects 76, verts 10,660, tris 7,950; frame 67,924 verts / 50,454 tris / 343 draw calls)**
  - **Capture:** `Renders/unity_view_20261125-152904.png` (battle camera); top-down `Renders/unity_floor_debug_20261125-152904.png`. Superseded: `Renders/unity_view_20261125-152817.png` (too orange), `Renders/unity_view_20261125-152850.png` (built before the new values compiled).
  - **Measured:** `[SteampunkBridge] stats objects=76 verts=10660 tris=7950`; `[SteampunkBridge] frames scene=Steampunk vertices=67924 triangles=50454 drawCalls=343 setPassCalls=71 shadowCasters=194` (target ≤ 120,000 verts per frame).
  - **Shared builder change (user: "공용 빌더에 선택 항목 추가 (권장)"):** `Assets/Art/Themes/Editor/ThemeSceneBuilder.cs` +24/-9 - optional `ExtraMaterial[] ExtraMaterials` (own texture, Festival Cel `_PaletteCells=0` or Festival Glow, theme tints, sway, FBX remap) and optional Plaza/Street; null/empty = old path.
  - **Regression (City Festival, same builder):** before `ArtSource/CityFestival/Renders/unity_view_20261125-152732.png`, after `ArtSource/CityFestival/Renders/unity_view_20261125-152757.png`; objects 74 / verts 10,900 / tris 9,833 both; pixel mean abs diff 0.004/255, 162 px > 24 (animated particles).
  - **New:** `Assets/Art/Steampunk/Editor/SteampunkBuilder.cs` (theme config + `SteampunkBridge` commands steamrebuild/steamopen/steamstats/steamframes via `Library/SteampunkBridge/*.cmd`), `Assets/Scenes/Steampunk.unity`, materials/prefabs/volume under `Assets/Art/Steampunk/`. Key light az 200° el 35° (1, .90, .76) x1.05; cel Shade (.40,.44,.74) Mid (.70,.74,.98) Sun (1,.97,.88); Harbor ink 2.65/.57; soot/ash flakes + warm steam motes instead of confetti; shadows off on steam, cloud sea, distant airship, mooring lines.
  - **Open for G6:** cel contrast (deck all in the sun band, south shadows translucent violet), deck brushwork weak at 1080p, boiler-front orange strokes (builder: copper whistle bells, no letters), ballast bags, boiler front 7 cm from the band, lantern pools outside the arena.
- **Revision 1 (user): imagination boost - "A로 상상 보강 라운드 돌려"; elements chosen by team-lead per "니가 어울리는방향으로 추가해서진행해".**
  - **Changes:** imaginer's boost proposals (`Source/revision1/boost_imaginer.md`) with realistic's camera fixes, built per the Revision 1 note in the Zone map: glowing-gas line (glass swirl tanks, governor, glass pipe segments with a travelling pulse), clock-style bridge dial + flow meter, armillary sphere, gondola drive shaft with side-by-side gear pairs and 4-blade propellers, capstan flywheels, 4 cold gas lanterns, mooring-tower signal lamp + semaphore, calliope, crane-base gear wheel, copper airship wind vane, pneumatic tube with capsules + receivers, engine telegraph, decorations (gear crowns, bollard bands, brass hose reel, wrench, buoy fins, distant airship rebuilt). Runtime motion `Assets/Art/Steampunk/SteampunkMotion.cs` attached by `SteampunkBuilder.cs`. Not built: south safety valves, under-deck lift rotor.
  - **Before:** `Renders/unity_view_20261125-154451.png`
  - **After:** `Renders/unity_view_20261125-163016_motion.png` (game view, motion posed t=0); build still `Renders/unity_view_20261125-163015.png`; crops `Renders/rev1r3_crop_topstrip_20261125-163016.png`, `Renders/rev1r3_crop_airship_20261125-163016.png`; motion frames `Renders/rev1r3_motion_20261125-163047_0.0s.png` .. `Renders/rev1r3_motion_20261125-163047_12.0s.png`. Earlier rounds: `Renders/unity_view_20261125-160250_motion.png`, `Renders/unity_view_20261125-161703_motion.png`.
  - **Re-verified gates:** G2 `FAILS [] | scene tris (placed) 15641` (78 props, 122 instances); G3 0 vertices inside |x|<15.3, |y|<6.8, south max 1.1 m, worst south shadow end -6.151; G4 `FBX CHECK 78/78` (`Source/rev1r3_fbx_check_20261125-2.txt`); G5 `objects=122 verts=19486 tris=15641`, frames `vertices=59763 triangles=48115 drawCalls=310` (team-lead re-measured the round-0 frames: 55,853 verts).
  - **Docs updated:** Zone map Revision 1 note (additions, As built for rounds 0-3, Motion), source comments.
  - **QA (independent):** SHIP WITH NOTES - round 3 (round 1 SHIP WITH NOTES, round 2 SHIP WITH NOTES). Open minors: south rail shadow still a full-width thin line (within -6.05); capsule positions across frames don't match 0.8 m/s (two capsules or a speed error - to verify in Play); distant airship small and reads like a canister; dial the brightest spot; tank swirl reads as stripes; calliope cut at the screen edge (no room under the rules); flow-meter paddle not visible; wind vane reads as a flat orange plate; G3 carry-overs cel contrast + deck brushwork unchanged.
  - **Realistic-imagine (screen):** 위반 0건 - 3 rounds; round 1 imaginer 2 violations (south dotted shadow, distant airship ring) + realistic 4 issues; round 2 both found the gondola gear pairs reading as top-hatted figures (hard rule 1 risk) + left-corner motion over 2-3; round 3 imaginer 위반 0건, realistic 0 issues (taste notes: vane shape, small airship).
  - **Found and fixed:** first telegraph dial read as a face (rule 1) - redesigned; gear pairs read as figures (rule 1) - re-laid side by side; wind vane tail 2 cm into the edge band - shortened; 7 props over budget - remodelled.
  - **Evidence note:** the builder deleted one superseded, uncited FBX-check log (`Source/rev1_fbx_check_20261125.txt`, pre-telegraph 76/76) instead of keeping them; the cited logs are kept. Backups: `Backups/20261125-154459/`, `Backups/20261125-161008/`, `Backups/20261125-162318/`.
  - **Play-mode check still needed (stills cannot show it):** capsule speed, lantern sway, overall motion feel.
- **G6 QA: PASS (reviewer: SHIP WITH NOTES)**
  - **Capture:** `Renders/unity_view_20261125-165737_motion.png` (final Unity build, game view); still `Renders/unity_view_20261125-165737.png`; top-down `Renders/unity_floor_debug_20261125-165737.png`.
  - **Visual QA (independent):** SHIP WITH NOTES - no blocker, no major. Minors: sky / cloud sea weak (flat pink with diagonal strokes, the "above a sea of clouds" read is weak); gas buoys read as tangerines (white top + green fins); ballast bags read as rocks; west boiler front cut at the screen edge, sight-glass glow not visible (a move is a layout change - user). Notes: deck 4 m repeat and fine grain; south top-rail shadow is a full-width straight line (outside the arena, -6.151); distant airship reads as a grey capsule; gas-tank rack top the darkest mass; mooring lines read as straight rods; rule 9 - mooring tower only ~60x60 px on screen, the other 6 landmarks show their painted textures. Passed: arena clear and readable, no overhead projection, south ≤ 1.1 m, nothing sunk or floating, no people / text, glows controlled, lavender-blue 2-step cel shadows, motion limits, steampunk identity, Apricot Harbor style.
  - **Realistic-imagine (screen):** 위반 0건 - imaginer 위반 0건 (notes: rail-shadow fragments are ordinary rail shadow, airship window like a fish eye); realistic 0 issues (taste: vane reads as a rhombus, small grey airship, grease by the boiler barely visible).
- **G7 Hand-off: PASS (user: "지금 상태로 인계")**
  - **Gates:** G0-G6 PASS; Revision 1 (imagination boost) logged.
  - **Deliverables:** Unity scene `Assets/Scenes/Steampunk.unity`; 78 prop FBX `Assets/Art/Steampunk/Props/`; layout `Assets/Art/Steampunk/SteampunkLayout.json`; textures `Assets/Art/Steampunk/Textures/` (palette atlas + 7 landmark sheets + clouds); `Assets/Art/Steampunk/Editor/SteampunkBuilder.cs` (+ SteampunkBridge commands), `Assets/Art/Steampunk/SteampunkMotion.cs`; Blender source `ArtSource/Steampunk/Steampunk.blend` + `Source/steam_*.py`; shared `ThemeSceneBuilder.cs` gained optional `ExtraMaterials` (City Festival regression identical).
  - **Open notes (handed over as is):** sky / cloud sea weak; gas buoys read as tangerines; ballast bags read as rocks; boiler front cut at the screen edge (sight glass glow not visible); south top-rail shadow is a full-width line outside the arena; distant airship small (capsule / fish-eye window); wind vane reads as a rhombus; tank swirl reads as stripes; calliope at the screen edge; flow-meter paddle not visible; deck 4 m repeat, cel contrast and deck brushwork softer than Apricot Harbor; mooring lines straight; motion not checked in Play mode (editor unfocused) - capsule speed and lantern sway to confirm by eye.
  - **Housekeeping:** the City Festival regression rebuild left `Assets/Scenes/CityFestival.unity` and `Assets/Art/CityFestival/CityVolume.asset` modified in git (file-ID churn, same content). Reverted with `git checkout` on the user's instruction ("City Festival 되돌리고 커밋해"), together with the two mutable "latest" City Festival capture copies; the time-stamped regression captures are kept as evidence. Committed; `Backups/` and `__pycache__/` left out of git.
- **Revision 2 (user): "세기 반영되게 바꿔" - the key light's intensity now affects the Festival Cel surfaces.**
  - **Changes:** shared shader `Assets/Art/StreetFestival/FestivalCel.shader` (user decision on a shared asset). The main light's intensity used to be divided out (only its hue was kept), so the builder's `KeyIntensity` did nothing. Now key level = largest channel of colour x intensity; the half-light and lit bands and the rim glint rise above the shadow tint in proportion (1 = the painted tints as before, 0 = all shadow tint). Band thresholds unchanged. No scene, material or builder value changed. Capture-only bridge commands `celbefore` / `celafter` added to `FestivalEditorBridge.cs`.
  - **Effect on this theme:** key intensity 1.05 (colour (1,.90,.76)) now applies: lit and half-lit surfaces are about 5% brighter above the shadow tint. Mean RGB 149.7/105.5/64.3 → 152.0/107.3/63.5 (8-bit).
  - **Capture note:** the working-tree `Assets/Scenes/Steampunk.unity` holds two Spine characters (GreenElf, Greatsword) placed on the deck for a separate, uncommitted character test; they are not part of the theme and appear in both captures.
  - **Before:** `Renders/keylight_before_Steampunk_20261126-172228.png`
  - **After:** `Renders/keylight_after_Steampunk_20261126-172309.png`
  - **Re-verified:** no geometry, layout or material change, so G2-G5 numbers are untouched; shader compiled without errors in the open editor.
  - **Docs updated:** `.agents/skills/blender-director/references/style/unity-look.md` (key light rows), `docs/style-improvement-plan.md` (problem row), shader comments; this brief's G5 line "x1.05" now takes effect.
  - **Region means (8-bit RGB, before → after):** deck lit floor (100,600)-(1800,850) 173.9/116.9/58.9 → 176.6/118.9/57.9; north props 114.2/90.0/72.7 → 115.9/91.4/72.1; south strip 141.0/102.1/70.7 → 143.2/103.9/70.0. Difference ×8: `Renders/keylight_diff_x8_Steampunk_20261126-172309.png`.
  - **QA (independent):** SHIP - no finding for this theme (shared doc finding fixed, see City Festival Revision 4). Carry-over: south rail shadow band and blue half-shadow halo at y 885-940, whether it stays south of -6.05 to check separately.
  - **Realistic-imagine (screen):** 위반 0건 - round 1 agreed: late-afternoon brass light reads well, no blow-out; both noted the pre-existing south shadow band (y ~880-940; realistic estimates the arena's south edge at y≈876, ~0.15 m margin) gaining a touch of contrast - recorded as a watch item, not a violation.
- **Revision 3 (user): "커밋하고 진행해" - move this theme to the shared cel shader (Uber plan, `docs/style-improvement-plan.md` section 4), with no change to the picture.**
  - **Changes:** new shared shader `Assets/Art/Themes/Shaders/ThemeCel.shader` + `ThemeStyle.hlsl` (fixed band thresholds, not properties), `ThemeSurface.hlsl`, `ThemeSway.hlsl`, `ThemePasses.hlsl`. With default properties it computes exactly what Festival Cel computes; Harbor's differences are options for later (`_FacetMode`, `_PaletteTile`, `_ShadeFloor`, canal glints, glass stripes). Shared builder `ThemeSceneBuilder.cs`: `Theme.CelShader` (default Festival Cel, so Street and City build as before) and `RefreshMaterials` (material assets only, scene file untouched). `SteampunkBuilder.cs`: `CelShader = "BGMaster/Theme Cel"`. The 9 painted materials (`MAT_Steam_Colors` + 8 landmark sheets) now point at Theme Cel. No lighting fix yet (shadow cut, pool sum): those are separate revisions with their own A/B.
  - **Before:** `Renders/celparity_a2_Steampunk_20261127-144127.png` (second of two captures of the unchanged scene; first: `Renders/celparity_a1_Steampunk_20261127-144127.png`)
  - **After:** `Renders/revision_after_Steampunk_20261127-144255.png`
  - **Re-verified:** shader and scripts compiled without errors in the open editor. Pixel comparison, 1920x1080: two captures of the unchanged scene differ in 0.245 % of pixels (>2/255; sway and flicker between frames); Before vs After differ in 0.225 % (mean 0.06/255), all of it in the top 93 rows where the hanging lines and flags sway. In-memory switch before applying (`Renders/celparity_b_Steampunk_20261127-144127.png`): 0.203 %. Difference x8: `Renders/themecel_diff_x8_Steampunk_20261127-144255.png`. No geometry, layout or material value change, so G2-G5 numbers are untouched.
  - **Found and fixed:** the first parity run differed in every shadow (3.5 % of pixels): the shadow floor was a linear constant in Festival Cel and became an sRGB colour property; its default is now the sRGB equivalent. Captures of that run: `Renders/celparity_b_Steampunk_20261127-143728.png`.
  - **Capture note:** the working-tree `Assets/Scenes/Steampunk.unity` still holds the two Spine test characters (see Revision 2); the scene file was not rebuilt or saved.
  - **Not tested:** Mobile renderer (Forward), player build, static batching, SRP Batcher state of the new shader.
  - **Docs updated:** Brief shader line; `.agents/skills/blender-director/references/style/unity-look.md` (shader row); source comments.
  - **QA (independent):** SHIP WITH NOTES - no blocker, major or minor. The only differences are the four swaying lanterns under the envelope and their lines (y 0-93), below the frame-to-frame noise; cast shadows, cel bands, texture placement, outlines, light pools and glows match. Limits: no difference image of the two unchanged captures was given, and 1-2 px line shifts rest on the numbers. Carry-overs present in Before too: a pale violet fringe around the south shadow band (y 885-945) and the bollard shadows (style S1 half-shadow halo), and whether the band's north end stays south of -6.05. Style question 10 not judged (no `_nopost` capture; post-processing not changed).
  - **Realistic-imagine (screen):** skipped - the change has no visible effect (Before vs After within frame-to-frame noise).
- **Revision 4 (user): "그냥 다 진행하고 맞춰. 중요한건 uber쉐이더전환이 현재의 비주얼을 깨면안되고 uber이니 범용적기능의 쉐이더여야함" - Theme Cel made general after an isolated design review, with no change to the picture.**
  - **Changes (shared shader and builder, all Theme Cel themes):** `Assets/Art/Themes/Shaders/ThemeCel.shader` and includes: theme-bound constants became properties with the old values as defaults - `_KeyResponse` (1), `_Bands` (.15,.17,.52,.545), `_Wind` (.94,.34), `_PaletteGrid` (8,4), `_GlassColor`, `_WaterColor`; lighting options `_ShadowStep` and `_PoolMerge` added, both off; point-light step values and the shadow cut moved to `ThemeStyle.hlsl`. `ThemeSceneBuilder.cs`: `Theme` fields `ShadeFloor`, `RimGlint`, `KeyResponse`, `Bands`, `ShadowStep`, `PoolMerge`, `Sway`, `Flutter`, `Wind`, `PaletteTile`, `PaletteGrid` are passed to the materials (null = shader default) instead of being reset to defaults; `CelShader` now defaults to Theme Cel. This theme sets none of the new fields, so its materials hold the same values as before.
  - **Before:** `Renders/revision_before_Steampunk_20261127-150515.png` (and `Renders/revision_before_Steampunk_20261127-150521.png`, the same unchanged scene 6 s later, for the frame-to-frame noise)
  - **After:** `Renders/revision_after_Steampunk_20261127-150859.png`
  - **Re-verified:** shader and scripts compiled without errors in the open editor; materials re-applied with `ThemeSceneBuilder.RefreshMaterials`. Pixel comparison, 1920x1080, pixels differing by more than 2/255: the two Before captures 0.151 %; Before vs After 0.159 %. Difference x8: `Renders/themecel2_diff_x8_Steampunk_20261127-150859.png`. Scene file not rebuilt or saved.
  - **Not tested:** Mobile renderer (Forward), player build, static batching, SRP Batcher state; `_ShadowStep` and `_PoolMerge` switched on (no theme uses them yet).
  - **Docs updated:** this entry; `.agents/skills/blender-director/references/style/unity-look.md`; `docs/style-improvement-plan.md` section 4.
  - **QA (independent):** SHIP WITH NOTES - no blocker, major or minor. Differences only in the top band: the four chain lanterns under the envelope, the colour patches beside them, and the pulsing gas line; shadows, cel bands, rim glints, texture placement, outlines, pools and glows match; sway not reversed. Reviewer's limits: no Before-vs-Before difference image (added after the review: `Renders/themecel2_noise_x8_Steampunk_20261127-150521.png`), and a uniform 1-2/255 change would not show at x8 (the measured mean difference is 0.03-0.05/255). Carry-over, also in Before: a paler fringe around the south prop shadows and the character shadows (style S1 half-shadow). Style question 10 not judged (no `_nopost` capture).
  - **Realistic-imagine (screen):** skipped - the change has no visible effect (Before vs After within frame-to-frame noise).
