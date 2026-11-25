# Realistic-imagine input pack: Steampunk (screen mode, G1 blockout)

Captures to judge (open them) - ROUND 2 recapture after the agreed round-1 fix list:
- Battle camera capture (the one that matters): `ArtSource/Steampunk/Renders/g1_blockout_20261125-141729.png`
- Supporting overview from the south-west (not the game camera): `ArtSource/Steampunk/Renders/g1_blockout_overview_20261125-141730.png`
- Round-1 captures (before the fixes): `Renders/g1_blockout_20261125-140709.png`, `Renders/g1_blockout_overview_20261125-140710.png`
- Agreed round-1 fix list: imaginer's reply (all 12 items) - applied in `Source/steam_layout.py` (comments cite "G1 screen V1..N3").
  Background objects (buoys, distant airship) use the pale lavender-white colour; new: tower plinth (grey ground),
  gas tank rack (lavender, apron west end), gate-shaped pipe bridge, crane hook line + work lamp (yellow),
  plain railing posts every 2 m, arena floor now the same colour as the deck.
- Approved concept image: `ArtSource/Steampunk/Renders/concept_20261125-140210.png`
- Blockout layout source (box positions/sizes per prop): `ArtSource/Steampunk/Source/steam_layout.py`

Blockout legend: greybox boxes coloured by zone - North lavender-blue, South orange, West teal, East pink,
Overhead yellow (envelope, crane jib, crane load, fill hose), ground: plank deck brown, arena slightly lighter
brown with a thin red reference outline on the battle-area line (reference only, not exported), iron apron /
machine bases grey, south deck-edge truss dark grey (solid box for now; becomes an open truss), green 1.8 m
human scale box (reference only). Lighting: one sun from azimuth 200 deg (SSW), 35 deg high. Not built yet at
blockout: mooring lines, steam, clouds (cloud sea is a flat pink plane far below), props' real shapes.

The brief sections above the gate log follow verbatim (zone map already updated with the round-1 agreed changes).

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
| 서(왼쪽) | 실제 물체는 x-15.3~-20 너머, 화면에 보이는 곳은 x-15.3~약 -17.4, 중요한 것은 y+4~+9 | 높이 자유. 위 모서리에서 약 5 m 위는 잘림. 키 큰 것은 y≥+3.5, y+2~+3.5는 낮은 것만 | 허용 | 보일러 하우스 철 기단, 리벳 보일러, 잘리는 굴뚝과 증기, 빛나는 호박색 유리 수위관, 숫자 없는 압력계, 증기 휘슬 다발, 밸브(y+2~+3.5는 비우거나 낮은 것만; 가스탱크는 북 행 거치대로 옮김), 키 큰 가스등(북서 구석, x≈-15.4), 계류탑 격자 기단과 나선 계단(중심 (-17, 10.6), 서쪽 기단이 북쪽으로 나온 받침 x -24~-15.3, y 9.0~12.5 위, 위쪽 잘림, 세로 깃발), 보일러 옆 기름때 | 고정 규칙 6, 그림자는 y≥+3.5 |
| 동(오른쪽) | 실제 물체는 x+15.3~+20 너머, 화면에 보이는 곳은 x+15.3~약 +17.4, 중요한 것은 y+4~+9 | 서와 같음(그림자는 바깥으로 가서 제한 없음) | 허용 | 화물장 철 기단, 크레인 기단과 노출된 선회 톱니(지브는 화면 안으로 들어옴), 윈치, 상자 더미, 통, 손수레 길(기름때는 여기만), 화물 승강기 우리(화면 밖 허용), 풍향계와 풍속계 마스트((15.6, 6.5), 세로 깃발), 크레인 기단 가스 작업등(약 3.0~3.6 m). 모든 물체는 바닥판 위(y≤+9.0, 크레인 기단 0.1 m 예외) | 고정 규칙 6 |
| 머리 위 | 2.5 m 이상 공중 물체 | 반드시 y≥+6.8 또는 \|x\|≥15.3. 전투영역 위와 남쪽 위에는 없음. 화면을 가로지르는 줄 없음 | 허용(위치 제한) | 기낭 아랫배, 기낭에서 탑과 볼라드로 가는 계류줄, 주입 호스, 크레인 지브와 갈고리 줄, 세로 깃발 | 투영 규칙 |
| 배경(부두 너머) | 북쪽 y>+12, 남쪽 트러스 사이 | 모두 갑판보다 아래 | 허용 | 노을빛 구름바다, 구름 위 줄에 매인 놋쇠 가스 부표(오른쪽 하늘 틈 x +9~+11, y 14~17, z -2.5~-4), 내려다보이는 먼 두 번째 비행선(왼쪽 하늘 틈 (-20, 32, -14), 길이 8 m), 구름 위로 솟은 먼 탑 꼭대기 | 카메라가 내려다봄 |
| 조명 | 장면 전체 | 해 방위 남남서(약 200°), 고도 ≥35° | 금지(합의) | 따뜻한 황동빛, 북북동으로 길게 지는 그림자. 그림자가 전투영역에 줄무늬로 들어오지 않음 | 그림자 계산 |

- **Build note (realistic, minor):** the gondola stern is at x≈-11, so the propellers must sit at the gondola's real
  ends (west one near x≈-10); match gondola length and propeller positions when modelling.
- **Debate log:** `Source/realistic_imagine_log.md` (3 rounds, agreed, no hard-rule exclusions).
- **Zone map changes at G1 (realistic-imagine screen, round 1, agreed):** 북·남·서·동·배경 rows updated - gas tanks moved from the west strip to a rack on the north apron (they were off screen), mooring tower moved onto a plinth at (-17, 10.6), gondola x -11~+8 with the exhaust on its roof, envelope x -10~+8, east tall gas lamp replaced by a crane work lamp, wind mast at (15.6, 6.5), buoys / distant airship moved into the visible sky gaps, south shadow rule from the north face. Log: `Source/ri_screen_g1_r1_*.md`.

## Final scene prompt

2.5D 전투 배경. 구름바다 위 높이 솟은 철탑 꼭대기의 스팀펑크 비행선 부두. 늦은 오후, 화면 아래쪽 약간 왼편(남남서)에서 비추는 따뜻한 황동빛 햇살(해 높이 35° 이상, 그림자는 화면 위쪽으로 길게), 은은한 증기. 높은 앞쪽 카메라가 48° 내려다보는 구도.

- **가운데(전투영역):** 비어 있는 평평한 나무 갑판. 판재는 좌우로 깔리고, 볼트 머리 줄이 넓고 일정한 간격으로 드문드문 지나간다. 칠, 표시, 철판, 얼룩, 레일, 그림자 줄무늬 없음.
- **화면 위쪽:** 판재 갑판이 리벳 철판 계류장과 만난다. 볼라드, 캡스턴, 탑승교 자리만 비운 난간 위 철망 씌운 낮은 등. 가스관이 계류장을 따라가다 탑승교 위를 작은 파이프 다리로 넘고, 호스가 비행선 아랫배의 주입 밸브로 올라간다. 배 선체 모양의 긴 나무 곤돌라가 옆으로 붙어 계류되어 있고, 외팔보 끝에 황동 프로펠러가 달렸다. 곤돌라 뒤쪽 끝의 짧은 황동 배기관이 허공 쪽 옆으로 증기를 뿜는다. 기운 자국과 황동 늑골이 있는 기낭이 계류장 위로 낮게 드리워, 화면 위 끝에 잘린 곡선 띠로만 보인다. 화면 오른쪽 끝에서 황동 부두 크레인의 지브가 들어와 탑승교 옆 계류장에 그물 짐을 내린다. 그 너머, 갑판보다 낮은 곳에 노을빛 구름바다, 줄에 매인 작은 놋쇠 가스 부표, 위에서 내려다보이는 먼 비행선 한 척.
- **화면 왼쪽 위 모서리:** 큰 리벳 보일러 하우스. 빛나는 호박색 수위관, 숫자 없는 압력계, 증기 휘슬, 낮은 가스 탱크. 굴뚝과 세로 깃발을 단 격자 계류탑은 위 모서리에서 잘린다. 키 큰 가스등 하나.
- **화면 오른쪽 위 모서리:** 화물장. 상자, 통, 윈치, 손수레, 화물 승강기 우리, 선회 톱니가 드러난 크레인 기단, 세로 깃발을 단 풍향계·풍속계 마스트, 키 큰 가스등.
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

