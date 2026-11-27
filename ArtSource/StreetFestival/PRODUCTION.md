# Production Brief: StreetFestival

이 테마는 관문 절차(`theme-production`) 이전에 만들어졌습니다. 그래서 관문 체크박스가 없고, 변경은 `theme-revision`으로만 합니다.
독립 검수자는 `## Gate log` 위만 읽습니다.

## Request (user, verbatim)

> 원문이 남아 있지 않습니다(2026-11-23 제작, 이 절차 이전). 제작 당시 사용자는 Codex 컨셉 이미지 없이 시작하기로 했고, 프랍과 배치는 Claude가 설계했습니다.

## Current state (2026-11-27)

- **장면:** 해 질 녘 마을 거리 축제. 등불이 막 켜진 시간. 사람 없음.
- **전투영역:** 29 × 12 m 직사각형 자갈 광장. 테두리는 밝은 판석 띠(연석)입니다. 바닥에는 문양이 없습니다(Revision 2에서 원 문양 제거). 자갈 줄눈과 판석 이음매는 중간 명도로 약하게 칠했습니다. 작고 채도 낮은 색종이가 가장자리와 무대 앞(북서)에 몰려 있고 가운데는 듬성합니다. 꽃잎은 남쪽 화단(x ±5.4, ±11.2 m)과 북쪽 화분(x ±3.3 m) 옆 가장자리에만 있습니다. 바닥 텍스처는 `Source/fest_textures.py`의 `build_plaza`가 그립니다.
- **화면 위쪽(뒤):** 작은 북 무대(계단이 북쪽 연석 띠에서 떨어지도록 y 8.6 m), 줄무늬 차양 음식 노점 3개, 붉은 나무 문(출구), 큰 북, 깃대 4개, 등불 줄과 깃발 줄, 그 뒤 건물 정면들과 문 뒤 골목.
- **화면 왼쪽:** 점술 천막, 등불 기둥, 통 더미, 상자 더미, 화분, 나무 화분, 안내판.
- **화면 오른쪽:** 게임 부스, 등불 기둥, 과일 수레, 통, 상자, 화분, 나무 화분.
- **화면 아래쪽(카메라 쪽):** 가운데가 트인 낮은 나무 울타리, 등불 볼라드(높이 1.02 m, Revision 4에서 1.43 m를 낮춤), 화단, 벤치, 음식 탁자, 등불 무더기, 나무 화분, 깃대 1개와 등불 줄(화면 밖으로 잘림).
- **조립:** `ArtSource/StreetFestival/Source/fest_scene.py`(Blender) → `Assets/Art/StreetFestival/Editor/StreetFestivalBuilder.cs`(공용 `ThemeSceneBuilder`).
- **제작 당시 컨셉 지시문:** `ArtSource/StreetFestival/Source/codex_concept_prompt.md`(이미지는 만들어지지 않음).

## Hard rules

이 절차의 표준 고정 조건입니다. realistic-imagine 토론 밖이며, 사용자만 바꿉니다.

1. No people.
2. 1 Blender unit = 1 m = 1 Unity unit.
3. Fixed battle camera `BattleCameraDefaults`: perspective, vertical FOV 27°, 48° down, at (0, 26, 23.2); ~64 px/m at the arena centre at 1080p. A point at height h shows ~0.9·h m further north at screen centre, up to ~1.45·h at the top edge.
4. South (camera side) props ≤ 1.1 m.
5. The battle area holds only the props listed in `## Battle props`; everything else stays out.
6. Individually built theme props on all four sides.

## Battle props

none. 이 테마는 전투영역 프랍 규격(`battle-props.md`) 이전에 만들어졌고, 전투영역 안에 프랍이 없습니다.

## Zone map

realistic-imagine 텍스트 모드 2라운드 합의(2026-11-27). 화면 검수 결과는 Gate log에 있습니다.

| 구역 | 범위 | 높이 규칙 | 상상 | 허용되는 것 | 근거 |
|---|---|---|---|---|---|
| 전투영역 바닥 | 29 × 12 m 자갈 광장, 연석 안쪽 | 납작한 것만, 바닥에 붙음 | 금지(합의) | 자갈, 작고 채도 낮은 색종이(가장자리·무대 쪽은 진하고 가운데는 듬성, 바람 방향과 맞춤, 모양이 생기지 않게). 꽃잎은 화분·화단 근처 가장자리에만. 원 문양, 표시선, 웅덩이 없음 | 바닥 표시는 현실 이유가 있어야 합니다. 원 문양을 지울지는 사용자에게 묻습니다 |
| 전투영역 프랍 | 전투영역 안 | 해당 없음 | 금지(고정) | 없음 (`## Battle props`: none) | 고정 규칙 5 |
| 전투영역 가장자리 | 판석 띠(연석)와 그 바깥 약 0.5 m | 연석 높이 그대로 | 금지(합의) | 연석, 판석. 연석 틈의 색종이. 화단·화분 바로 옆의 꽃잎 덩어리(Revision 2 화면 검수에서 추가). 선에 닿거나 걸친 구조물 없음 | 방의 경계가 읽혀야 합니다 |
| 화면 위쪽(북) | 북쪽 연석 바깥 약 8.5 m 띠와 그 뒤 건물 | 제한 없음 | 허용 | 광장을 보는 무대와 색종이 바구니, 1.5배 큰 북, 노점, 붉은 문(골목과 일직선, 앞이 트임), 깃대, 건물 정면, 물고기 바람자루(한 방향) | 테마의 얼굴. 높은 것은 북쪽으로 투영되어 안전합니다 |
| 화면 아래쪽(남) | 남쪽 연석 바깥부터 화면 아래 끝까지 (약 3 m 띠) | 1.1 m 이하 (고정). 그보다 높은 것은 화면 밖에 완전히 두거나 뺌 | 허용 (높이 안에서) | 가운데가 트인 낮은 울타리(트인 곳 앞은 화면 끝까지 길), 화단, 광장을 보는 벤치, 낮은 탁자와 받침대 위 등불, 낮은 볼라드 | 고정 규칙 4. 상상은 색, 재질, 비례로만 넣습니다 |
| 화면 왼쪽/오른쪽(서/동) | 가로 ±14.5 m 연석 바깥 | 제한 없음 | 허용 | 광장을 보는 점술 천막(발광 별자리, 보랏빛 수정구), 게임 부스(과장된 인형이 선반·지붕에 얹힘), 바퀴가 닿은 과일 수레(1.3배 과일), 통·상자, 화분, 등불 기둥, 그림 안내판(앞면이 광장, 가리키는 대상 근처) | 화면 위쪽 절반에서 주로 보이므로 랜드마크는 북쪽 모서리 가까이에 둡니다 |
| 머리 위 | 등불 줄, 깃발 줄, 하늘 등불 | 투영 위치가 전투영역 선에서 0.5 m 이상 떨어짐. 남쪽 줄은 화면 밖에 완전히 두거나 뺌. 하늘 등불은 북쪽 건물 정면 뒤, 6 m 이상 | 허용 (조건 아래) | 북쪽·좌우의 실제 기둥이나 건물 사이에 묶인 줄. 광장 위를 건너지 않음. 바람 방향을 하나로 맞춤 | 투영 거리는 h·d/(26−h). 고정 규칙 3, 4 |

- `허용되는 것`은 허용 목록입니다. 새 요소(하늘 등불, 바람자루, 색종이 바구니 등)는 만들어야 할 목록이 아니며, 넣으려면 별도 수정으로 합니다.

## Brief

- **Type:** environment theme (battle backdrop) built from individual props
- **Target:** Unity 6 URP, PC; fixed battle camera
- **Style:** project style guide `.agents/skills/blender-director/references/style/style-core.md` (S1-S8); theme values in `## Look`

## Look

| Item | Value |
|---|---|
| Mood preset (`moods.md`) | 밤 축제에 가까운 해 질 녘(dusk) |
| Key light | `Dusk Light`, sun shadows Soft (공용 빌더 기본값) |
| Shade / mid tint | `StreetFestivalBuilder.cs`의 값 |
| Ink | `HarborInkCamera` on the main camera, enabled. 색 (.085, .045, .14), 굵기 2.65 px(1080p, 전 테마 공통, Revision 3), 꺾임선 .62 (`StreetFestivalBuilder.cs`) |
| Emissive / Bloom | 등불·창문 발광, 테마 Volume `FestivalVolume` |
| Fog | none |
| Deviations from S1-S8 | 사용자 승인 없이 남아 있는 것(미결): S1 Soft 그림자와 점광 웅덩이 겹침(공용 빌더·셰이더, 개선안 결정 3·Uber) |

## Gate log

- **Revision 1 (user): StreetFestival 잉크 켜기 — 사용자 결정 "켠다 (Recommended)" (2026-11-27, 화풍 가이드 S3).**
  - **Changes:** 공용 빌더로 씬을 다시 빌드했습니다(`StreetFestivalBuilder.Build` → `ThemeSceneBuilder`, 브리지 `rebuild`). 빌더는 메인 카메라에 `HarborInkCamera`를 켠 채로 붙입니다. 저장된 씬은 커밋 `7de4024`(브리지 `camdefaults` 저장)부터 꺼져 있었고, 그때 왜 꺼져 있었는지는 확인하지 못했습니다. 증거 캡처용 브리지 명령 `revbefore` / `revafter`를 추가했습니다(캡처만, 씬 변경 없음).
  - **Before:** `Renders/revision_before_StreetFestival_20261127-103012.png` (ink=off, sun shadows=Soft)
  - **After:** `Renders/revision_after_StreetFestival_20261127-103035.png` (ink=on, sun shadows=Soft). 빌더 캡처: `Renders/unity_view_20261127-103023.png`
  - **Re-verify (Unity):** objects 80, GPU verts 32,394, tris 27,742. 프레임당 verts 81,759, tris 71,479, draw calls 193, set-pass 35, shadow casters 103(목표 ≤ 120,000 verts). Tonemapping Neutral(기본 프로필 상속). Before/After 픽셀 차이는 5.3 %이고 차이 마스크는 외곽선 자리에만 있습니다.
  - **Docs updated:** 이 브리프 신설(현재 상태, 고정 규칙, 구역표, `## Look`), `style/unity-look.md` 잉크 행, `docs/style-improvement-plan.md` 결정 1·5절.
  - **QA (independent):** SHIP WITH NOTES - 이번 수정 범위의 Blocker는 없습니다. 실루엣에 보라 외곽선이 생겼고, 구도·노출·발광·그림자는 같습니다. 수정 전부터 있던 Major는 바닥 원 문양(구역표 금지, S7), Soft 반음영 띠(S1), 잉크와 경쟁하는 자갈 줄눈(S6)입니다. Minor는 점광 웅덩이 겹침, 테마 Volume의 Tonemapping 미지정, 잉크 굵기·휘도 미측정, 노점 상품 줄의 선 뭉침입니다. 화풍 10문항 중 예는 3·4번이고, 9·10번은 캡처가 없어 판정 불가입니다.
  - **Realistic-imagine (text):** 합의 - 2라운드, 구역표 작성. 거부 없음, 등불 무더기는 받침대·탁자 위로 수정해 받음.
  - **Realistic-imagine (screen):** 위반 8건 - 모두 Before에도 있고 이번 수정으로 생긴 것은 없음. 바닥 원 문양, 꽃잎·색종이 분포와 채도, 무대 계단이 북쪽 연석에 닿음, 깃대 받침과 연석 간격이 좁음(경계선상), 좌우 랜드마크가 화면 밖, 남쪽 연석 위 원형 자국 2개, 아래 끝의 큰 그림자(화면 밖 남쪽 나무 화분의 그림자로 추정). 아래 끝 노랑·빨강 조각은 화면 밖 남쪽 줄이 아니고 바닥 색종이 패치 (5.5, -9.6)로 추정(남쪽 줄은 높이 4.2 m, y = -12.9라 7 m 이상이어야 화면에 들어옴).
  - **Findings:**
    - 잉크 켜기: fixed.
    - 브리프 `## Look`의 "Deviations none"과 Soft 그림자 불일치: fixed(미결 편차로 기록).
    - 잉크 굵기 3.1 px vs S3 2.65 px: open - 화면이 바뀌는 화풍 변경이라 사용자에게 질문.
    - 원 문양, 자갈 줄눈, 색종이·꽃잎, 무대 계단, 좌우 랜드마크: open - 배치·디자인 변경이라 사용자에게 질문.
    - Soft 반음영, 점광 웅덩이, Tonemapping 명시: open - 공용 빌더·셰이더 결정(개선안 결정 3·Uber).

- **Revision 2 (user): 바닥 원 문양 지우고 바닥 정리 — 사용자 결정 "지우고 바닥 정리 (Recommended)" (2026-11-27).**
  - **Changes:** `Source/fest_textures.py`의 `build_plaza`만 바꿨습니다.
    - 원 문양을 지웠습니다.
    - 자갈 줄눈을 (0.36, 0.29, 0.38)에서 (0.56, 0.50, 0.54)로 밝히고, 돌 가장자리 어둡기를 0.13에서 0.06으로 줄였습니다.
    - 판석 이음매를 중간 명도로 바꿨습니다.
    - 색종이는 크기를 줄이고 채도를 낮췄으며(돌 색과 45 % 섞음), 가장자리에 몰리고 가운데는 듬성하게 했습니다. 무대 앞(북서)에는 점점 옅어지는 더미를 두었습니다.
    - 꽃잎은 화단(x ±5.4, ±11.2 m)과 화분(x ±3.3 m) 바로 옆에만 작게 모았습니다.
    - 텍스처를 다시 가져왔고, 첫 회차에는 빌더로 재빌드했습니다.
  - **Before:** `Renders/revision_before_StreetFestival_20261127-104136.png`
  - **After:** 1회차 `Renders/revision_after_StreetFestival_20261127-104226.png`, 2회차 `Renders/revision_after_StreetFestival_20261127-105259.png`, 3회차(최종) `Renders/revision_after_StreetFestival_20261127-105602.png`. 빌더 캡처는 `Renders/unity_view_20261127-104224.png`입니다.
  - **Re-verify:**
    - 씬: objects 80, GPU verts 32,394, tris 27,742(변화 없음).
    - S7 측정(`qa.md` 방법): 바닥 휘도 103.9 → 117.4, 무늬 대비(휘도 표준편차) 25.5 → 11.6, 채도 0.360 → 0.225. 둘레는 휘도 79.2, 표준편차 36.6, 채도 0.435입니다.
  - **Docs updated:** 이 브리프의 현재 상태(바닥), `## Look` 편차(S6·S7 항목 삭제), 구역표 가장자리 행(화단·화분 옆 꽃잎 덩어리 허용, 화면 검수에서 추가).
  - **QA (independent):** SHIP WITH NOTES - 3회차는 Blocker 0, Major 0입니다.
    - 원 문양: fixed. 바닥이 둘레보다 바쁜 문제: fixed. 남쪽 연석 꽃잎 띠: fixed. 전투영역 안 줄눈: fixed.
    - 무대 앞 색종이 쏠림: partial(보이지만 1080p에서 흐린 띠로 읽힘).
    - 이월 open: Soft 반음영, 점광 웅덩이 호, 전투영역 밖 진한 줄눈(범위 밖), 무대 계단이 북쪽 연석 띠에 닿음, 노점 상품 선 뭉침, Tonemapping 미지정, 잉크 굵기 3.1 px 미결.
  - **Realistic-imagine (screen):** 위반 2건 남음(사용자 질문), 불일치 1건(imaginer 채택).
    - 남음 1, 연석 위 둥근 어두운 자국 2개(약 855, 862 / 1187, 862 px): 텍스처에는 없음(확인). 볼라드 등불 머리의 그림자로 추정. realistic은 "원인 없는 표시처럼 읽힘", imaginer는 "위반 아님". 프랍 변경이라 사용자에게 질문.
    - 남음 2, 무대 계단(약 245-340, 250-290 px)이 북쪽 연석 바깥 띠에 걸침: 배치 변경이라 사용자에게 질문.
    - 불일치(imaginer 채택): 색종이 크기. realistic은 "전투영역 안 조각이 밖보다 너무 작아 먼지처럼 보임, 무대 앞만이라도 키우기"를 권함. imaginer는 "구역표를 넘어 올릴 이유 없음".
  - **Note:** 잉크 굵기 A/B(사용자 결정 "굵기는 A/B 후 결정")의 캡처는 `Renders/inkab_w1.50_StreetFestival_20261127-105303.png`부터 `Renders/inkab_w3.10_StreetFestival_20261127-105303.png`까지 6장이고, 비교 시트는 `docs/ink-width-ab-20261127/`에 있습니다. 브리지 `inkab` 명령으로 찍었고, 굵기는 메모리에서만 바꾼 뒤 3.1로 복원했으며 저장하지 않았습니다.

- **Revision 3 (user): 잉크 굵기 2.65로 통일 + 무대 0.4 m 북쪽으로 — 사용자 결정 "2.65로 통일 (Recommended)", "무대를 0.4 m 북쪽으로 (Recommended)", 볼라드 그림자는 "그대로 둔다 (Recommended)" (2026-11-27).**
  - **Changes:**
    - `Assets/Art/StreetFestival/Editor/StreetFestivalBuilder.cs`의 `InkWidth`를 3.1에서 2.65로 바꿨습니다.
    - `Source/fest_scene.py`에서 `SM_Stage`의 y를 8.2에서 8.6으로 옮겼습니다.
    - 배치만 바꾸는 경우를 위해 `layout` 인자를 추가했습니다(`FestivalLayout.json`만 쓰고 FBX는 쓰지 않음). 헤드리스 Blender로 실행했고, 레이아웃 차이는 무대 한 줄뿐입니다.
    - 공용 빌더로 다시 빌드했습니다.
  - **Before:** `Renders/revision_before_StreetFestival_20261127-105946.png`
  - **After:** `Renders/revision_after_StreetFestival_20261127-110030.png`. 빌더 캡처는 `Renders/unity_view_20261127-110028.png`입니다.
  - **Re-verify:** objects 80, GPU verts 32,394, tris 27,742(변화 없음). `FestivalInk.mat` `_Width`는 2.65입니다. A/B 근거는 Revision 2 Note에 있습니다.
  - **Docs updated:** 이 브리프의 현재 상태(무대 위치), `## Look`(잉크 굵기, S3 편차 삭제), `style/unity-look.md` 잉크 행과 테마 표.
  - **QA (independent):** SHIP WITH NOTES - Blocker, Major, Minor 모두 없습니다. 계단 아랫면이 연석 띠에서 약 6 px 떨어졌습니다. 잉크 굵기 변화는 눈으로 구분되지 않아 A/B와 일치합니다. 미결 S1(점광 그라데이션, Soft)과 선 뭉침은 기존 항목입니다.
  - **Realistic-imagine (screen):** 위반 0건(신규).
    - 무대: 연석에서 떨어졌고 자연스럽습니다(둘 다).
    - imaginer 의견: 계단이 연석에서 약 0.2 m라 0.5 m 띠 안의 경계선상입니다. 노점 바닥과 깃대 받침도 같은 수준이라 위반으로 보지 않았습니다.
    - **발견(기존, 고정 규칙 4):** imaginer가 남쪽 등불 볼라드가 1.1 m를 넘어 보인다고 짚었습니다. `fest_props.py`의 `lantern_bollard`를 확인하니 전체 높이가 1.43 m입니다(받침 0.22 + 기둥 0.62 + 판 0.06 + 등불 0.37 + 갓 0.16). 볼라드는 남쪽 (±2.3, -7.05)와 모서리 (±15.2, -6.75)에 있고, 처음 제작부터 그랬습니다. 프랍 모양이 바뀌는 수정이라 사용자에게 질문합니다.
    - realistic은 볼라드를 낮다고 봤습니다(눈 검수 불일치, 소스 수치가 우선).

- **Revision 4 (user): "1.1m 아래로 낮춰" — 남쪽 등불 볼라드를 고정 규칙 4에 맞춤 (2026-11-27).**
  - **Changes:**
    - `Source/fest_props.py`의 `lantern_bollard`: 받침 0.22→0.18, 기둥 0.62→0.36, 판 0.06→0.05로 줄이고, 등불과 갓은 0.8배로 줄였습니다. 전체 높이는 1.43 m에서 1.02 m가 됐고, 등불 소켓은 1.1 m에서 0.74 m로 내려갔습니다.
    - `Source/fest_scene.py`에 `only=<SM_Name>` 인자를 추가했습니다. 그 프랍 FBX만 다시 내보내고, 다른 FBX 38개는 그대로 둡니다.
    - 헤드리스 Blender `-- export only=SM_LanternBollard`로 내보낸 뒤 공용 빌더로 다시 빌드했습니다.
    - Before를 찍는 동안에는 디스크의 FBX를 이전 판으로 잠시 되돌려 두었습니다.
  - **Before:** `Renders/revision_before_StreetFestival_20261127-111006.png`
  - **After:** `Renders/revision_after_StreetFestival_20261127-111112.png`. 빌더 캡처는 `Renders/unity_view_20261127-111110.png`입니다.
  - **Re-verify:**
    - FBX를 다시 불러와 잰 높이는 1.430 → 1.022 m입니다. 이 프랍의 tris는 120 → 154로 늘었습니다. 현재 `fest_kit`의 숨은 면 제거 규칙(30-90° 카메라 대응)으로 내보냈기 때문입니다.
    - 씬은 objects 80, GPU verts 32,394 → 32,446, tris 27,742 → 27,878입니다(예산 ≤ 30,000 tris, ≤ 35,000 verts).
  - **Docs updated:** 이 브리프의 현재 상태(볼라드 높이), `fest_props.py` 주석.
  - **QA (independent):** SHIP WITH NOTES - Blocker와 Major는 없습니다.
    - 화면 밖 모서리 볼라드 2개는 화면으로 확인하지 못했습니다. FBX를 같이 쓰므로 측정값이 적용됩니다.
    - 점광 웅덩이 호는 거의 그대로입니다(미결 S1).
    - 볼라드 기둥의 짙은 갈색이 잉크와 가까워 선이 약합니다(S4).
  - **Realistic-imagine (screen):** 위반 0건(신규·기존).
    - 볼라드는 낮아진 뒤에도 입구 등불로 읽힙니다(둘 다).
    - imaginer 의견(선택, 별도 수정): 발광부를 키우고 가로 살을 넣으면 "등불"이 더 먼저 보입니다.
    - 연석의 둥근 자국: realistic은 "같은 자리에 남음", imaginer는 "사라짐"으로 엇갈렸습니다. 확대해 확인해 보니, 수정 전 안쪽 연석에 있던 원은 사라지고 볼라드 바로 옆에 옅은 그림자가 생겼습니다. 볼라드 머리 그림자임이 확인됐습니다(Revision 2의 추정이 맞음).
  - **Findings:** 고정 규칙 4(볼라드 1.43 m): fixed.
- **Revision 5 (user): "ㄱㄱ" - move this theme to the shared cel shader (Uber plan, `docs/style-improvement-plan.md` section 4), with no change to the picture.**
  - **Changes:** `StreetFestivalBuilder.cs`: `CelShader = "BGMaster/Theme Cel"`; the painted materials (`FestivalColors`, `FestivalPlaza`, `FestivalStreet`) now point at `Assets/Art/Themes/Shaders/ThemeCel.shader` (added in Steampunk Revision 3; with default properties it computes what Festival Cel computes, including the point-light pools). Applied with `ThemeSceneBuilder.RefreshMaterials` (material assets only); the scene file was not rebuilt or saved. No lighting fix yet (shadow cut, pool sum).
  - **Before:** `Renders/celparity_a2_StreetFestival_20261127-144648.png` (second of two captures of the unchanged scene; first: `Renders/celparity_a1_StreetFestival_20261127-144648.png`)
  - **After:** `Renders/revision_after_StreetFestival_20261127-144801.png`
  - **Re-verified:** scripts and shader compiled without errors in the open editor. Pixel comparison, 1920x1080, pixels differing by more than 2/255: two captures of the unchanged scene 1.506 % (sway and flicker between frames); Before vs After 1.504 %. In-memory switch before applying: `Renders/celparity_b_StreetFestival_20261127-144648.png`. Difference x8: `Renders/themecel_diff_x8_StreetFestival_20261127-144801.png`. No geometry, layout or material value change. The noise is higher here because this scene has many swaying lanterns, flags and garlands.
  - **Not tested:** Mobile renderer (Forward), player build, static batching, SRP Batcher state of the new shader.
  - **Docs updated:** this entry; `.agents/skills/blender-director/references/style/unity-look.md` (shader rows).
  - **QA (independent):** SHIP WITH NOTES - no blocker, major or minor. Differences only on hanging or plant objects (lantern strings, stall garlands, flags, pots, the four south planters); lantern pools on the plaza, cast shadows, cel bands, texture placement, outlines and glows match. Reviewer could not place three few-pixel spots at (170,398), (620,1020), (750,1075) and had no difference image of the two unchanged captures - checked after the review: the same spots differ by as much between the two unchanged captures (max 27 / 33 / 5 vs 26 / 33 / 6 of 255), so they are frame noise (falling confetti); noise image `Renders/themecel_noise_x8_StreetFestival_20261127-144648.png`. Out of scope, also in Before: the open S1 deviations in `## Look`. Style question 10 not judged (no `_nopost` capture).
  - **Realistic-imagine (screen):** skipped - the change has no visible effect (Before vs After within frame-to-frame noise).
- **Revision 6 (user): "그냥 다 진행하고 맞춰. 중요한건 uber쉐이더전환이 현재의 비주얼을 깨면안되고 uber이니 범용적기능의 쉐이더여야함" - Theme Cel made general after an isolated design review, with no change to the picture.**
  - **Changes (shared shader and builder, all Theme Cel themes):** `Assets/Art/Themes/Shaders/ThemeCel.shader` and includes: theme-bound constants became properties with the old values as defaults - `_KeyResponse` (1), `_Bands` (.15,.17,.52,.545), `_Wind` (.94,.34), `_PaletteGrid` (8,4), `_GlassColor`, `_WaterColor`; lighting options `_ShadowStep` and `_PoolMerge` added, both off; point-light step values and the shadow cut moved to `ThemeStyle.hlsl`. `ThemeSceneBuilder.cs`: `Theme` fields `ShadeFloor`, `RimGlint`, `KeyResponse`, `Bands`, `ShadowStep`, `PoolMerge`, `Sway`, `Flutter`, `Wind`, `PaletteTile`, `PaletteGrid` are passed to the materials (null = shader default) instead of being reset to defaults; `CelShader` now defaults to Theme Cel. This theme sets none of the new fields, so its materials hold the same values as before.
  - **Before:** `Renders/revision_before_StreetFestival_20261127-150456.png` (and `Renders/revision_before_StreetFestival_20261127-150502.png`, the same unchanged scene 6 s later, for the frame-to-frame noise)
  - **After:** `Renders/revision_after_StreetFestival_20261127-150844.png`
  - **Re-verified:** shader and scripts compiled without errors in the open editor; materials re-applied with `ThemeSceneBuilder.RefreshMaterials`. Pixel comparison, 1920x1080, pixels differing by more than 2/255: the two Before captures 1.310 %; Before vs After 1.742 %. The After capture is 4 minutes later than Before, so the swaying parts are in another phase: of the differing pixels, all but 0.077 % of the frame lie where unchanged captures of this scene also differ (lanterns, flags, garlands, planters, 9.3 % of the frame); the plaza floor region (x 100-1820, y 290-860) differs by 0.001/255 on average, below its noise of 0.002. Difference x8: `Renders/themecel2_diff_x8_StreetFestival_20261127-150844.png`. Scene file not rebuilt or saved.
  - **Not tested:** Mobile renderer (Forward), player build, static batching, SRP Batcher state; `_ShadowStep` and `_PoolMerge` switched on (no theme uses them yet).
  - **Docs updated:** this entry; `.agents/skills/blender-director/references/style/unity-look.md`; `docs/style-improvement-plan.md` section 4.
  - **QA (independent):** SHIP WITH NOTES - no blocker, major or minor. Differences only on the edges of swaying parts (four flags, lantern strings, scalloped trims, pots and planters) and their cast shadows; every static surface is black in the difference image (stalls, stage, building fronts, plaza floor, kerb, fences, benches, bollards). Reviewer could not confirm from the images that the sway amount and wind direction are unchanged and could not place the 0.077 % outside the noise area - answered after the review: the material holds `_Wind` (0.94, 0.34), `_SwayAmount` 0.1, `_FlutterAmount` 0.06, the old constants; two captures minutes apart under the old shader state differ in 1.52 % of pixels against 1.74 % for Before vs After; noise image `Renders/themecel2_noise_x8_StreetFestival_20261127-150502.png`; mask of the 0.077 % (red, scattered next to the moving areas in blue) `Renders/themecel2_outside_mask_StreetFestival_20261127-150844.png`. Style question 10 not judged (no `_nopost` capture).
  - **Realistic-imagine (screen):** skipped - the change has no visible effect (Before vs After within frame-to-frame noise).
