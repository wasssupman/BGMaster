# Production Brief: SkyIsland

## Request

> /Users/sy/Downloads/DREAM_Arena_Production_Pipeline.docx
> 확인해보고 이 파이프라인을 절대 준수하여 신규 맵 제작해보자
>
> 도구는 다 준비됬음

> (질문 묶음에 대한 답) 21 12 로

> (시안 페이지를 보고) 내면의 추상을 컨셉으로 2개정도 오브젝트 tripo제작요청하자.
> 승인하니 진행해

## Pipeline (DREAM_Arena_Production_Pipeline.docx, 사용자 지시로 절대 준수)

docx 7단계를 순서대로 따릅니다. CLAUDE.md와 부딪히는 곳은 docx가 이깁니다(사용자, 2026-12-02).

| docx 단계 | 이 테마에서 |
|---|---|
| 01 바이옴 및 컨셉 | 테마·팔레트·바닥·절벽·식생 정의 → 비정형 전투·장식 영역 블록아웃 → 게임 카메라 렌더 → Codex가 구도를 지킨 컨셉, 주요 조형물 레퍼런스 |
| 02 전투 지형 생성 | 외곽선 폴리곤 → 채우기(삼각분할) → 바닥 메시 → 외곽 Inset/Bevel → 하측 링과 절벽 연결 → 평면 UV·경계 마스크. 시각 지형과 전투영역(논리, 21 × 12 m)은 분리 |
| 03 바닥 및 공용 재질 | Ground / Cliff / Prop / Foliage 공용 재질: 기본색 → 저주파 색 변화 → 저해상도 반복 패턴(Codex) → 마스크(경계·풀·흙) → 필요하면 데칼. 고해상도·PBR 아님. Unity 공용 셀 셰이더가 정점색을 흔들림(RGB)·면 처리(A)에 쓰므로 마스크 결과는 Blender에서 텍스처로 구워 넘깁니다 |
| 04 개별 에셋 | 재사용 먼저 → 바위·수정·단순 식생은 Blender 절차적 + 공용 재질 → 복잡한 조형물은 Codex 단독 레퍼런스 → Tripo `tripo_image_to_model` |
| 05 에셋 후처리 | 단위·축·피벗·접지·메시 상태, 필요할 때만 단순화·UV 수정, 텍스처를 화면 크기에 맞게 축소, 공용 재질로 정리 |
| 06 씬 조립·장식 | 주요 조형물 먼저, 경계에 나무·바위·식생 군집. 접지·겹침·전투영역 침범·카메라 가림 검사 |
| 07 분위기·Unity | 광원·안개·원경·환경 효과, 전투 카메라에서 가독성 확인, FBX → Unity Prefab/Scene, 재질·충돌·렌더링 검사, 카운트다운 등장. 문제 난 곳만 수정 |

## Answers

사용자 원문: "21 12 로". 나머지 항목은 답이 없어 추천안으로 두었고, 컨셉 승인 때 확인받습니다.

- **Battle area:** 21 × 12 m (사용자)
- **World structure:** (추천안) 섬형. docx 02대로 비정형 외곽 + 절벽 링을 가진 하늘에 뜬 섬, 전투영역은 섬 바닥 안에 논리적으로만
- **World / biome:** (추천안) 하늘에 뜬 숲 섬. 레퍼런스 D(가을 절벽 섬) + A(돌판 바닥, 각진 바위)
- **Must-haves / exclusions:** (추천안) 없음. 장소에 자연스러운 것만
- **Time of day / mood:** (추천안) 맑은 낮, 밝은 모험 분위기, 하늘과 구름으로 밝게 물러나는 원경
- **Countdown entrance:** (추천안) 넣는다. 등장물은 세계 구상에서 제안
- **References:** docx의 Windblown 스크린샷 4장(`Refs/windblown_A..D.png`), 화풍 가이드 그림

## World plan

좌표는 Blender 기준입니다. 원점이 전투영역 가운데, +Y가 화면 위쪽(뒤), -Y가 화면 아래쪽(카메라 쪽), +Z가 위입니다.
전투영역 21 × 12 m는 기준 카메라 거리 그대로(배율 1.0)이고, 카메라는 바닥을 y -9.1 ~ +14.7 m,
가로 ±12.3 m(화면 아래) ~ ±19 m(화면 위)까지 봅니다.

- **The 100 × 100 m world:** 하늘. 가운데에 본섬(약 30 × 24 m)이 떠 있고, 둘레는 하늘·구름·떠 있는 바위 조각, 40 m 밖에는
  먼 섬들이 있습니다. 섬 아래 z -30 근처는 구름바다입니다.
- **팔레트·바닥·절벽·식생 (docx 01):**
  - 바닥: 따뜻한 연두~올리브 풀밭, 가운데는 따뜻한 베이지 회색의 옛 돌판 광장. 돌판 위로 풀이 번져 오르고 줄눈은 선으로 긋지 않습니다
  - 절벽: 차갑고 각진 청회색~보라 바위면, 위쪽 가장자리에 이끼와 풀이 걸치고 아래로 갈수록 어두워짐
  - 식생: 주황·빨강·노랑 가을 나무, 덤불과 풀은 뭉친 카드 덩어리
  - 하늘: 밝은 하늘색과 흰 구름, 그림자는 보라·남색 쪽
- **Ground under the battle area:** 섬 한가운데의 옛 돌판 광장(대략 x -12 ~ +9, y -7 ~ +7, 가장자리는 풀에 묻혀 흩어짐).
  전투영역은 이 광장 위에 논리적으로만 있고 테두리가 없습니다. 바닥은 세계의 바닥이 그대로 이어집니다.
- **Around it (each side, beyond):**
  - 화면 위쪽 가운데: 섬의 위 가장자리(y 약 +9.5) 너머로 하늘, 떠 있는 바위, 먼 섬들
  - 화면 위쪽 왼쪽: 착지점 돌기둥 한 쌍과, 화면 밖 이웃 섬으로 이어지는 떠 있는 돌판 다리(등장물)
  - 화면 위쪽 가운데: 섬 가장자리에 낮은 바위, 부서진 돌기둥 밑동, 덤불만. 그 너머 하늘
  - 화면 오른쪽: 1.5 m 높은 단과 바위 옹벽, 광장에서 올라가는 돌계단 4단, 계단 위의 고목(랜드마크). 단 위에 바위, 쓰러진 통나무, 덤불
  - 화면 왼쪽: 섬 왼쪽 가장자리와 절벽, 작은 가을 나무와 바위 무리, 그 너머 하늘과 떠 있는 바위
  - 화면 아래쪽(카메라 쪽): 낮은 풀, 들꽃, 작은 바위만. 섬 가장자리는 화면 아래 왼쪽 모서리에서만 살짝 보임
- **Landmark:** 오른쪽 높은 단, 계단 꼭대기 옆의 고목 (+13.4, +2.6). 굵고 비틀린 줄기(지름 약 1.7 m), 잎 덩어리 높이 z 약 +5 ~ +10,
  폭 약 8 m의 주황·빨강 가을 잎. 뿌리가 단의 바위 옹벽 위로 흘러내리고, 잎은 화면 위쪽 오른쪽 모서리에 걸쳐 잘립니다.
  (블록아웃에서 확인: 이 카메라는 전투영역 위쪽 너머로 높이 4 ~ 5 m까지만 담아서, 키 큰 것은 화면 위쪽이 아니라 옆에 둡니다.)
- **Place inventory (30+):**
  - 지형: 본섬 풀밭, 옛 돌판 광장, 섬 가장자리 둥근 테두리, 각진 절벽 바위면, 섬 아래 뾰족한 바위 뿌리, 높은 단 바위 옹벽, 돌계단, 작은 이웃 섬
  - 식생: 고목, 중간 가을 나무, 어린 나무, 덤불 뭉치, 키 큰 풀 뭉치, 고사리, 들꽃 무리, 버섯 무리, 절벽에 늘어진 뿌리, 늘어진 덩굴, 이끼 패치, 낙엽 더미
  - 돌·나무: 각진 큰 바위, 이끼 낀 중간 바위, 자갈, 깨진 돌판 조각, 부서진 돌기둥, 쓰러진 통나무, 그루터기, 떠 있는 돌판 다리, 다리 착지점 돌기둥 한 쌍, 바위 틈의 작은 수정 무리(레퍼런스 A·B)
  - 하늘: 떠 있는 바위 조각, 먼 섬들, 가까운 구름, 먼 구름, 구름바다
- **Countdown entrance plan (제안):**
  - 0 ~ 4.5 s: 떠 있는 돌판 6장(화면 안 약 4장)이 화면 왼쪽 밖에서 차례로 날아와, 착지점(-10.2, +7.6)에서 화면 위쪽 왼쪽 밖의
    이웃 섬 쪽으로 계단처럼 한 줄로 자리를 잡습니다. 각 돌판은 살짝 튕기며 멈춥니다.
  - 4.5 ~ 5 s: 마지막 돌판이 맞물리고 착지점 돌기둥 두 개가 함께 반짝임(빛 소켓 `LGT_BridgeStone_*`).
  - 유지 상태: 다리 완성. 돌판은 아주 작게 위아래로 흔들림을 계속합니다.
  - 반복 프랍: 고목·나무·덤불·풀 흔들림(정점색 sway), 떠 있는 바위 천천히 위아래, 구름 흐름, 낙엽 날림(선택).
  - 메시: 돌판 4장은 각각 따로, 피벗은 돌판 가운데. 떠 있는 바위도 각각 따로. 카메라 전환 없음.
- **Structure (평면·단면):**
  - 본섬 윗면 z 0. 외곽선(시계 방향, 화면 아래 왼쪽부터): (-11,-10.5) (-13,-6) (-13.5,0) (-13,4) (-11,8.5) (-4,9.5)
    (3,9) (5,13) (12,14) (16.5,10.5) (17,3) (15.5,-5) (12.5,-10.5).
  - 외곽 테두리: 0.4 m 안쪽으로 둥글게 깎은 턱(Inset/Bevel), 그 아래로 각진 절벽 링이 6 ~ 8 m 떨어지고, 밑면은 가운데로 좁아져
    z 약 -20의 뾰족한 바위 뿌리로 끝납니다. 뿌리와 덩굴이 절벽에 늘어집니다.
  - 본섬 외곽선은 블록아웃에서 오른쪽을 넓혔습니다: (-11,-10.5) (-13,-6) (-13.5,0) (-13,4) (-11,8.5) (-4,9.5) (3,9.2) (8,10.5)
    (13,13.5) (18.5,11) (19.5,3) (18.5,-5) (15.5,-10.5).
  - 높은 단: z +1.5, 오른쪽을 따라 y -9.6 ~ +13. 앞면(x 약 +12.2 ~ +12.6)은 높이 1.5 m의 바위 옹벽으로 광장을 향합니다.
  - 돌계단: 폭 2.6 m, 4단, x +10.9 ~ +12.5, y -1.4 ~ +1.2. 광장에서 높은 단으로 올라갑니다(전투영역 밖).
  - 고목: 높은 단 위 (+13.4, +2.6), 계단 꼭대기 옆.
  - 다리: 착지점(-10.2, +7.6)에서 (-0.6, +0.8) 방향으로 돌판 6장(1.2 × 2.0 × 0.5 m, 사이 0.6 m), 한 장마다 0.3 m씩 오름.
    착지점 양옆에 돌기둥 한 쌍.
  - 이웃 섬: 가운데 (-18.5, +19), 약 7 × 6 m, 윗면 z +1.8, 본섬과 같은 테두리·절벽·바위 뿌리. 화면 밖(위쪽 왼쪽).
  - 광장 → 다리 착지점, 광장 → 돌계단 → 고목으로 길이 이어집니다. 전투영역(x ±10.5, y ±6) 위에는 아무것도 서 있지 않습니다.
- **Asset routing (docx 04):**
  - 재사용: `Assets/Art/Steampunk/Props/SM_CloudSea.fbx`(구름바다) 검토
  - Blender 절차적 + 공용 재질: 섬 지형·절벽·바위 뿌리, 각진 바위, 떠 있는 바위, 돌판·돌계단·돌기둥, 쓰러진 통나무·그루터기,
    풀·덤불·고사리·꽃·버섯 카드 뭉치, 중간·어린 가을 나무, 수정, 구름 카드, 이웃 섬·먼 섬
  - Tripo(크레딧 사용, 사용자 2026-12-02 "내면의 추상을 컨셉으로 2개정도"): 조형물 2개. Codex 단독 레퍼런스 이미지 →
    `tripo_image_to_model`(Smart Mesh). 고목은 Tripo 몫이 조형물로 바뀌어 Blender 절차적으로 만듭니다.
- **내면의 추상 조형물 (Tripo 2개):** 섬의 옛 광장에 남은, 마음을 돌로 깎은 듯한 추상 조형물. 빛나는 속은 Blender의 별도 메시로
  붙여 반복 연출(빛 맥동, 위아래)에 씁니다.
  - A "생각의 고리": 낮은 받침 위에 선 두꺼운 돌 고리(약 3.2 m), 위쪽 오른쪽이 끊김. 가운데 빈 곳에 빛 구슬이 떠 있음.
    위치: 화면 위쪽 가운데 왼쪽, 섬 가장자리 (-4.0, +8.8). 부서진 돌기둥 밑동 자리(이 높이까지 화면에 담김: 약 4 m).
  - B "감싼 형상": 감싼 두 손이나 오므린 꽃봉오리 같은 돌 형상(약 2.6 m), 두 쪽 사이 빈 속에 빛이 고여 있음.
    위치: 화면 왼쪽, 섬 가장자리 (-11.8, -4.0)의 바위 무리 옆.
  - 빛 색: 옅은 청록. 고목의 주황과 보색.

## Concept

`Renders/concept_20261202-090608.png` (Codex, 1672 × 941). 구도: `Renders/structure_20261202-090514.png`.
첨부: 화풍 가이드 `style_guide_sheet.png`, `style_guide_harbor.png`, Windblown A·D(C는 도구 첨부 5장 한도로 빠짐).
프롬프트 `Source/codex_concept_prompt.md`. Codex 메모: 가장자리 세부가 조금 옮겨졌고 고목 잎이 블록아웃보다 커졌음.
사용자: "내면의 추상을 컨셉으로 2개정도 오브젝트 tripo제작요청하자. 승인하니 진행해" (2026-12-02, 승인).
높은 단의 벽은 따로 답이 없어 승인된 컨셉대로 쌓은 돌블록 옹벽으로 갑니다.

## Log

- 2026-12-02 01 바이옴·컨셉: 질문 묶음, 사용자 답 "21 12 로"(나머지 추천안), 세계 구상 작성.
- 2026-12-02 01 블록아웃: `Source/sky_terrain.py`(docx 02 방식: 외곽선 → 채우기 → 테두리 Inset/Bevel → 절벽 링 → 바위 뿌리),
  `Source/sky_blockout.py`, `SkyIsland.blend`. 캡처 `Renders/structure_20261202-090514.png`(전투영역 표시본 `_area`, 전체 `_overview`).
  카메라 배율 1.0이라 전투영역 위쪽 너머는 높이 4 ~ 5 m까지만 보여, 높은 단과 고목을 화면 위쪽 오른쪽에서 오른쪽 옆으로 옮기고
  다리 돌판 간격을 벌렸습니다. 검사(docx 06): 카메라에서 전투영역으로 쏜 광선을 가리는 것 없음, 전투영역 위로 들어온 것은
  고목 잎 덩어리 하나가 오른쪽 가장자리 위 6 m 높이에서 약 0.1 m.
- 2026-12-02 01 컨셉: Codex가 블록아웃 위에 칠한 `Renders/concept_20261202-090608.png`. 사용자에게 보여 드림.
- 2026-12-02 01 승인: 사용자 "승인하니 진행해". 추가 요청: 내면의 추상 조형물 2개를 Tripo로.
- 2026-12-02 01 조형물 레퍼런스: Codex `Renders/sculpture_ref_A_20261202-092226.png`(생각의 고리),
  `Renders/sculpture_ref_B_20261202-092226.png`(감싼 형상). 프롬프트 `Source/codex_sculpture_refs_prompt.md`.
- 2026-12-02 02 지형: `Source/sky_terrain.py` `island_terrain()`/`plateau_terrain()`(외곽선 → 제약 삼각분할 바닥 0.8 m →
  테두리 Inset/Bevel → 층진 절벽 링 → 바위 뿌리), `Source/sky_terrain_build.py`. `TER_Island_Main` 2865 tris,
  `TER_Terrace` 512, `TER_Island_Neighbour` 354. 바닥 평면 UV(34 m → 0..1), 절벽 원통 UV(4 m 반복), 'Mask' 색 속성
  (R 가장자리, G 돌판 광장, B 닳은 길). 높은 단 아래 가려진 바닥 면 327개는 지움.
- 2026-12-02 03 재질: Codex 반복 패턴 6장(`Source/codex_tiles_prompt.md`) → `Source/sky_tiles.py`로 이음매 없이 512 px
  (`Textures/T_SI_Grass/Stone/Path/Cliff/Bark.png`), 잎 카드 `T_SI_Foliage.png`(마젠타 키, 2 × 2). 바닥은
  기본색 → 저주파 색 변화 → 반복 패턴 → 마스크(노이즈로 깨진 경계, 광장 안 풀 패치, 올리브 풀 패치)로 쌓아
  `Textures/T_SI_Ground.png` 2048 px로 구움(`Source/sky_materials.py`). 공용 재질 M_SI_Ground / Cliff / GrassTile /
  Stone / Bark.
- 2026-12-02 04 Tripo: Smart Mesh는 플랜 미포함(feature_not_entitled) → 사용자 "HD 생성 후 Smart Low Poly로 줄이기"
  → 분할(part_segmentation)도 플랜 미포함이라 Smart Low Poly 불가, Remesh는 텍스처 모델 거부 → 사용자 "Blender에서
  줄이기". HD v3.1(2K, 조명 제거)로 A·B 생성. B 첫 제출은 동시 작업 한도로 거절되어 'admitting'에 멈춤 → 사용자
  "새로 제출"로 새 키 재제출. 원본 GLB `Tripo/raw/`.
- 2026-12-02 05 후처리(`Source/sky_tripo_post.py`): 축(−Y 정면), 높이(A 3.2 m, B 2.6 m), 피벗 바닥 가운데, 중복 정점
  병합, Blender 축소(A 56,810 → 5,000 tris, B 56,576 → 4,000), 텍스처 2048 → 512
  (`Textures/T_SI_SculptureA_Ring.png`, `T_SI_SculptureB_Cradle.png`).
- 2026-12-02 04 Blender 절차적 에셋(`Source/sky_assets.py`, 28종 9,723 tris, 공용 재질 Cliff/Stone/Bark/GrassTile/Foliage):
  각진 바위 4종 + 자갈, 떠 있는 바위 3종 + 먼 섬, 다리 돌판(피벗 가운데), 착지점 돌기둥, 부서진 돌기둥 2종, 돌계단,
  고목(굵은 줄기·짧은 뿌리 4개·잎 덩어리 4개, 3,437 tris), 작은 나무 2종, 덤불 4종, 풀 뭉치 2종, 쓰러진 통나무,
  구름 2종, 빛 구슬 2종, 높은 단 돌블록 옹벽(계단 자리 비움). 잎은 칠한 덩어리 외곽선대로 자른 카드(알파 없이),
  'Sway' 색(r 무게, g 위상, b 떨림).
- 2026-12-02 06 조립(`Source/sky_assemble.py`): 133개 배치, 화면 47,722 tris. 조형물 A 위쪽 가장자리 (-4.0, 8.8),
  B 왼쪽 (-12.1, -4.0), 빛 구슬은 각 조형물 구멍 가운데(광선으로 찾음). 검사: 떠 있음 0, 묻힘 0, 겹침 0, 카메라 가림 0,
  전투영역 침범은 고목 잎 하나가 6 m 위에서 오른쪽 가장자리 0.1 m. 첫 조립 뒤 고친 것: 뿌리가 계단과 전투영역에 닿음
  → 짧고 굵게, 풀 뭉치 70개 고르게 흩음(부스러기처럼 보임) → 40개를 프랍 발치에만, 구름이 가장자리 바로 아래 → 더 아래로,
  다리 돌판·착지점 기둥 윗면 이끼 → 뺌, B와 덤불·바위 몇 개 전투영역 0.1 ~ 0.5 m 침범 → 옮김.
  캡처 `Renders/draft_blender_20261202-104655.png`.
- 2026-12-02 07 내보내기(`Source/sky_export.py`, 백그라운드 Blender): FBX 34개(재가져오기로 경계·재질·UV 확인 34/34),
  배치 137개 `Assets/Art/SkyIsland/SkyIslandLayout.json`(배율 포함), 텍스처 9장. Unity: `Assets/Art/SkyIsland/Editor/
  SkyIslandBuilder.cs`(공용 빌더 + 배율·재질 조정·빛·반복 연출), `SkyIslandEntrance.cs`(5초 Timeline: 돌판 6장이 화면
  왼쪽 아래 밖에서 차례로 날아와 다리를 이루고 4.35 s에 착지점이 빛남, 끝 상태 유지), `SkyIslandMotion.cs`(떠 있는 바위
  위아래, 돌판 잠긴 뒤 위아래, 구름 흐름, 빛 구슬 맥동), `SkyIslandTextureImport.cs`. 사용자: Unity 6000.6.8f1로 열기
  (프로젝트는 6000.6.3f1, 설치된 것은 6000.6.8f1뿐).
- 2026-12-02 07 Unity 빌드(배치 모드, `SkyIslandBuilder.BuildFromCommandLine -skyIslandVideo`): 씬 `Assets/Scenes/SkyIsland.unity`,
  47,720 tris, GPU 정점 84,861. 빌드하며 고친 것: 잎 카드가 모두 카메라 반대쪽을 향해 Unity에서 컬링됨(Blender Eevee는
  뒷면을 그려 안 보였음) → 꼭짓점 순서 뒤집음, 오목한 카드 n-gon은 FBX 내보낼 때 삼각분할, 빛 구슬이 흰색으로 날아감
  → 밝기 2.4 → 1.25, 먼 섬이 가장자리 바로 뒤 땅처럼 보임 → 작게, 더 아래로. 캡처 `Renders/skyisland_battle_20261202-123614.png`,
  `Renders/skyisland_entrance_20261202-123614_{0s,1_2s,2_4s,3_6s,4_6s_glow,5s_hold,9s_loops}.png`(모음 `_sheet.png`),
  영상 `Renders/skyisland_entrance_20261202-123614.mp4`, `unity_view_20261202-123614.png`. 프로젝트가 6000.6.8f1로 열리며
  ProjectVersion과 패키지 3개(ai.navigation 2.0.16, ide.rider 3.1.0, inputsystem 1.20.1)가 올라감.
- 2026-12-02 초안을 사용자에게 보여 드림(시안 페이지). 거친 곳: 풀색이 밝고 단조로움, 작은 덤불 속 덩어리가 보임,
  옹벽이 담장처럼 읽힘, 왼쪽 아래 구름, 위쪽 왼쪽 이웃 섬 절벽, 고목 잎 0.1 m 걸침.
- 2026-12-02 사용자: "레퍼런스랑 퀄리티 비교하면 쓰레기 수준인데 왜그렇냐" → 같은 자리 비교를 시안 페이지에 붙여 원인 설명
  (바위 모양·크기, 덤불, 흐린 바닥, 납작한 명암, 빈 하늘, 기술 검사만 하고 컨셉과 나란히 비교 안 함).
- 2026-12-02 사용자: "개판이잖아 십새야 전면재개발해" → 재작업. 유지: 승인된 컨셉·구조, 전투영역 21 × 12 m, 조형물 2개,
  다리 카운트다운 동작. 첫 초안 스크립트·blend는 `Backups/*_draft1.*`.
  - Codex 새 그림(`Source/codex_redo_prompt.md`, `Textures/src/*_20261202-1631.png`): 돌 옆면(윗변 이끼 흘러내림),
    이끼 윗면, 절벽(따뜻한 회보라), 풀(올리브), 하늘 배경(구름 + 먼 떠 있는 섬). `sky_tiles.py redo`로 맞춤
    (`T_SI_PropSide` 1024 = 2 × 2 m, `T_SI_PropTop`, `T_SI_Cliff`, `T_SI_Grass`, `T_SI_SkyBackdrop` 2048 × 1152). 잎 카드
    투명 부분 색은 잎에서 번져 어둡게(검은 틈 없앰).
  - 에셋(`sky_assets.py` 새로 씀): 돌은 볼록 덩어리 + 모서리 깎음 + 모든 모서리 모따기(밝은 가장자리 선), 옆면 이끼 띠,
    블록 윗면 맨돌·기둥/바위 윗면 이끼. 블록 3종 + 낮은 블록, 보석형 바위 3종, 기둥 2종, 착지점 기둥, 다리 돌판, 계단, 옹벽
    (큰 블록 2단, 이끼는 윗단에만). 잎은 덤불 그림 카드를 카메라 쪽으로 겹쳐 쌓음(덤불 4종, 풀 2종, 나무 3종 잎, 떠 있는
    바위 위 덤불). 고목 뿌리 10개(벽 쪽 5개는 벽 위로 넘어 흘러내림). 구름·먼 섬 메시는 뺌.
  - 배치(`sky_assemble.py`): 컨셉 그림의 화면 좌표를 전투 카메라로 바닥에 투영해 자리 잡음. 위쪽 가장자리에 기둥 2개가
    조형물 A 양옆, 큰 블록 무더기, 바위, 뒤에 가을 덤불 10개. 고목 (13.6, 5.4)로(컨셉 자리), 왼쪽 아래 모서리를 비스듬히
    깎아 절벽이 카메라를 향하게(`MAIN_OUTLINE`), 거기 큰 블록. 풀 뭉치 64개는 돌·나무 발치 앞쪽에만. 카메라를 향한
    하늘 배경 판(`SM_SI_SkyBackdrop`, 150 m, Unity에서 무조명).
  - 바닥(`sky_materials.py`): 4096 굽기(1 m에 120 px, 첫 초안 60 px), 돌판 2.4 m 반복(컨셉 크기), 풀·돌 경계는 두 노이즈 +
    좁은 단계로 덩어리진 가장자리, 길은 돌바닥 연장으로, 풀색을 컨셉 올리브로 보정(Unity 캡처와 컨셉을 재서 맞춤), 꾸민
    섬의 AO를 구워 프랍 발치를 어둡게.
  - Unity: PropSide/PropTop 재질, 하늘 배경 무조명 재질, 조명 중립(따뜻한 키 조명이 풀을 카키로 만듦), 텍스처 크기
    (바닥 4096, 하늘 2048). 1차 캡처 `Renders/skyisland_battle_20261202-165107.png`.
  - 다듬기 2번(Unity 캡처를 컨셉과 재서 맞춤): 조명 중립, 풀 보정, 블록·바위·기둥 키움(블록 2.2 m, 기둥 2.4 m), 블록 윗면
    맨돌, 위쪽 가장자리 덤불 10개, 풀 뭉치 64개, 고목 뿌리 10개(뿌리마다 자기 UV), 옹벽 이끼는 윗단 일부만, 돌바닥 3.6 m
    반복(1 m 돌) + 두 번 샘플로 반복 숨김 + 대비 낮춤(컨셉 돌바닥 명도 편차 ~6). 수치: 풀 Unity (172,149,74) / 컨셉
    (168,148,75), 돌바닥 (197,151,123) / (198,154,120).
  - 재작업 초안 캡처 `Renders/skyisland_battle_20261202-165941.png`, 카운트다운 `Renders/skyisland_entrance_20261202-165941_*.png`
    (모음 `_sheet.png`), 영상 `Renders/skyisland_entrance_20261202-165941.mp4`. 33,201 tris, GPU 정점 47,069. 검사 0.
  - 사용자에게 보여 드림(시안 페이지 v4). 거친 곳: 빛의 마감(햇빛 얼룩·모서리 밝은 선), 고목 뿌리가 나무판 다발처럼,
    왼쪽 아래 절벽 띠가 얇음, 이웃 섬 절벽, 조형물 보라가 진함, 구름 흐름 연출 빠짐.
- 2026-12-02 폴리싱 1 지시 (사용자): "퀄업에 집중해. 현재의 과한 로폴리버려도된다".
  같은 자리 비교로 본 차이: 바위는 색상보다 명암이 문제(컨셉 밝은 면 193,146,137 / 어두운 면 91,80,114, 지금은 모든 면
  208,154,134 근처), 텍스처가 흐리고 분홍빛, 고목 뿌리가 판자, 덤불과 잎이 평평한 카드, 바위 발치 풀·들꽃·낙엽이 적음,
  섬 외곽선이 직선 토막. Codex 선명한 텍스처 8장 요청(`Source/codex_hq_prompt.md`, 참고용 컨셉 확대 `Refs/concept_crop_*.png`).
- 2026-12-02 폴리싱 1 작업 (저폴리 제약 해제, 사용자):
  - 텍스처: Codex 8장(`Textures/src/hq_*_20261202-1930.png`)을 `Source/sky_tiles.py hq`로 처리.
    - 이음매는 들쭉날쭉한 좁은 선으로 숨기고, 반복 패턴은 1024로.
    - 돌 3종은 캡처로 재서 따뜻하게 보정(×1.22, 1.03, 0.83). 광장 흙(`T_SI_Plaza`)은 평균 200,152,128로 맞춤.
    - `T_SI_Stone`은 돌 옆면 그림의 맨돌 부분으로 바꿈.
    - 잎·식물 카드(`T_SI_Foliage` 2048 × 1024, 4 × 2칸)는 그림에서 윤곽을 따라 다각형으로(`foliage_cards.json` polys).
  - 돌: 모서리 3단 둥근 깎기와 면 넓이 가중 노멀. 둥근 바위는 2단으로 면을 살림. 블록, 다리 돌판, 기둥 윗면은 이끼.
  - 나무(`Source/sky_trees.py`):
    - 홈이 꼬인 곡선 튜브(줄기, 가지, 갈라지는 뿌리)를 voxel remesh로 녹여 붙임 → 부드럽게 → 줄이기 → Smart UV.
    - 나무껍질과 이끼는 튜브에서 구워 AO를 곱함: `T_SI_OldTreeBark` 4096, 작은 나무 2종 1024.
    - 잎은 타원체 위 덩이 3~5개에 카드를 쌓고, 덩이마다 볼륨 노멀을 넣음.
    - 고목 뿌리는 옹벽을 넘어 벽면을 타고 내려감. 잎 덩이 하나를 0.35 m 옮겨 전투영역 침범 0.18 m를 없앰.
  - 덤불 4종도 같은 잎 덩이. 새 에셋: 고사리, 들꽃, 낙엽.
  - 발치 식물: 바위·나무·조형물 발치, 섬 가장자리, 옹벽 발치. 지형에 실제로 닿는지 광선으로 확인하고, 떠 있거나 침범하는 포기는 뺌.
  - 지형: 외곽선 모서리 깎기(3회), 0.6 m 간격, 가장자리 잔물결. 이웃 섬 밑면 깊이를 11 → 3.4 m로 줄여, 화면 위쪽 왼쪽 쐐기를 없앰.
  - 바닥 굽기:
    - 흙·풀 경계를 넓고 얼룩지게(0.30–0.70), 광장 안 풀 얼룩은 옅게.
    - 풀밭에 햇빛 얼룩과 그늘 올리브를 넣고, 풀 획을 30 % 가라앉힘. 풀 타일 3.2 m.
    - `GRASS_GAIN` (1.68, 1.47, 0.59).
  - 조형물(`sky_tripo_post.py`): 24,000 / 20,000 tris, 텍스처 1024. 채도 0.5, 따뜻하게(×1.16, 1.0, 0.84).
    다시 가져올 때 재질 이름이 `.002`로 밀리지 않게 함.
  - Unity(`SkyIslandBuilder.cs`, `SkyIslandTextureImport.cs`):
    - 해 Unity (-0.45, -0.86, -0.25), 명암 경계 (.08, .30, .40, .62), Mid (.68, .64, .74).
    - 나무 껍질 재질 3개 추가. 반복 패턴 1024, 나머지 2048. 고사리·들꽃·낙엽은 그림자 없음.
  - 빌드 4회(195145, 195755, 200156, 200413). 마지막 캡처는 `Renders/skyisland_battle_20261202-200413.png`.
    - 영상 `Renders/skyisland_entrance_20261202-200413.mp4`, 모음 `_sheet.png`.
    - 477,238 tris, GPU 정점 465,931. 검사 0(돌블록 무더기 겹침은 의도).
  - 같은 자리 수치(캡처 / 컨셉):
    - 풀 왼쪽 아래 170,153,63 / 171,156,59, 풀 아래 170,149,72 / 167,148,72.
    - 흙 199,153,122 / 202,156,126.
    - 블록 앞면 151,112,99 / 116,98,87.
  - 거친 곳:
    - 고목 그늘 쪽이 어둡고, 나무껍질 결이 흐리고, 뿌리 이끼가 덩어리.
    - 아래쪽 풀 획이 줄무늬.
    - 바위가 상자에 가까움.
    - 통나무 윗면이 초록 판.
    - 왼쪽 아래 절벽 띠가 얇음. 구름 흐름 없음.
    - 무게가 14배.
  - 시안 페이지: 이전 링크가 서버에서 사라져 새로 올림. https://claude.ai/artifact/HG5zEReVEoGzhdMmjC98QR
- 2026-12-02 전장영역 확인. 사용자: "21x12전장영역이 확보되었는지 확인해봐"
  - 설정: `HLP_BattleArea` ±10.5 × ±6 m, `SkyIslandLayout.json` arena 21 × 12, Unity `ArenaSize` (21, 12).
    카메라는 Blender, Unity 모두 (0, 26, 23.2), 48° 아래, 세로 27°.
  - 실제 지오메트리 검사(모디파이어 적용 후 46.9만 tris, 삼각형-상자 교차):
    - 영역 위 높이 40 m까지 침범 0.
    - 바닥은 0.25 m 간격 4,165점이 모두 TER_Island_Main, 높이 0.000(평평).
    - 카메라 가림은 바닥, 1 m, 2 m 높이에서 각 1,075점 모두 0.
    - 다리 돌판 등장 경로는 영역에서 3.5 m 이상 떨어짐.
  - 가장 가까운 것:
    - 고목 잎은 높이 5.7–7.4 m에서 0.08 m(바람 흔들림 최대 0.10 m).
    - 붉은 나무 잎은 3.4–4.3 m에서 0.28 m.
    - 키 3 m 아래로는 오른쪽 아래 돌 0.26 m, 풀 포기 0.28 m, 계단 0.37 m.
  - 화면: 1920 × 1080에서 네 모서리 모두 화면 안. 가까운 모서리는 좌우 194 px, 먼 모서리는 위에서 291 px.
  - 확인 그림: `Renders/battlearea_check_20261202-230334.png`(200413 캡처 위에 영역 외곽선).
- 2026-12-03 dreamsquad 테마 반영 착수. 사용자: "sy/orca/projects/dreamsquad 가 유니티 클라이언트 타겟 프로젝트임. 거기서 docs/map-editor/level-designer-guide.md 문서확인하고 지금 제작한 21x11 맵을 그대로 구현하여 해당 프로젝트의 테마로 반영될수 있도록 해보자"
  - 조사만 함. dreamsquad에는 아직 아무것도 바꾸지 않음.
  - 가이드 요점:
    - 그림은 `Theme/SkyIsland/`, 프리팹은 `Themes/SkyIsland/SkyIsland.prefab`, 루트에 `MapTheme`(21×12, groundY −0.19).
    - 원점은 칸 (0,0) 중심, X+ 오른쪽, Z+ 화면 위. 우리 월드는 (10, −0.19, 5.5)에 Y 180° 회전해 두면 됨.
    - 게임은 URP 2D Renderer(깊이 버퍼 켬, 렌더러 기능 없음). 셰이더에 `Universal2D` 패스가 필요하고, 고정 그림자는 `MapGroundShadowCaster` 패스와 `_MapShadowHeights` 속성으로 받음(`HarborCel.shader` 참고).
    - 테마에 스크립트와 콜라이더는 넣지 않음.
  - 21×12 맵: map_004, map_005(둘 다 ApricotHarbor). 카메라는 배치·결과 탑뷰 90°, 전투 55°에 FOV 22. 채움 검사는 4:3·21:9.
  - 수단: dreamsquad 에디터가 열려 있고 Unity MCP(127.0.0.1:8080)의 `execute_code`로 C#을 실행할 수 있음(CodeDom, C# 6).
    - 래퍼는 세션 스크래치패드의 `umcp.sh`, `uexec.py`.
  - 남은 일:
    1. SkyIsland 2D 셰이더(Theme Cel 이식, 흔들림·알파 컷·띠, Universal2D와 고정 그림자 패스, 외곽선은 뒤집은 껍질 패스).
    2. FBX·텍스처 복사(텍스처 .meta 유지, FBX 재질 리맵은 새 재질로).
    3. 지형 윗면과 절벽 분리(그림자 높이 범위).
    4. 레이아웃 JSON으로 월드를 배치하고 테마 프리팹 생성.
    5. 하늘 배경을 탑뷰에서도 채우게 하기.
    6. 게임 카메라 세 프리셋 × 4:3·21:9로 캡처해 확인.
  - 등장 연출(Timeline)은 게임에 테마 등장 훅이 없고 스크립트 금지라 다리는 끝 상태로 둘 예정. 반복 움직임은 셰이더로.
  - dreamsquad 작업 트리에 다른 세션의 커밋 안 된 변경(`Art` → `Theme` 이동, 가이드 수정, Unity MCP 패키지)이 있어 건드리지 않음.
- 2026-12-03 dreamsquad 공용 셰이더 결정. 사용자: "지금 옆 세션에서 항수 21x12맵도 같은 방식으로 이전 하고 있는데 쉐이더, 타임라인 인터페이스같은건 동일한 코드를 사용하는게 맞나" → "공용 셰이더로 묶어서 진행해 / 관리,옆 세션에도 이 변경사항을 전파해"
  - dreamsquad `Theme/Shared/`에 공용 셰이더를 둠.
    - `ThemeCel2D.hlsl`, `ThemeCel2D.shader`("BGMaster/Theme Cel 2D", 고정 그림자 참여).
    - `ThemeCel2DFar.shader`(고정 그림자에서 빠짐), `ThemeUnlit2D.shader`(하늘·발광).
  - BGMaster Theme Cel과 속성 이름이 같음. 2D용으로 해 방향(`_SunDir`), `_KeyLevel`/`_KeyColor`, `_Contrast`, `_Bob`, 뒤집은 껍질 외곽선(`_InkWidth`)을 더함.
  - 하늘섬 전용 셰이더는 지움. 하늘섬 재질은 공용 셰이더로 만듦.
  - 조율 세션(dreamsquad-48)과 항구 광장 세션 후보(bgmaster-e0)에 전파. 기존 ApricotHarbor(HarborCel)는 그대로 둠.
  - 등장 연출(Timeline)용 게임 인터페이스는 아직 결정 전.
- 2026-12-03 dreamsquad 테마 반영(조율 세션 "진행" 후).
  - 재질 55개(공용 Theme Cel 2D, SkyIsland 값), FBX 36개의 재질 연결 63개.
  - 섬 바닥 윗면·절벽 분리. 윗면 y −0.40..0, 절벽 −22..−0.40.
  - 하늘 배경: 게임 전투 카메라(55°, FOV 22, 4:3~21:9)에 맞춘 그림 판(157.8 × 69 m)과 아래 160 m의 하늘색 바닥.
  - `Themes/SkyIsland/SkyIsland.prefab`(MapTheme 21×12, groundY −0.19). 렌더러 167개, 477,240 tris.
  - Addressables 자동 등록 `features/map/themes/SkyIsland`.
  - 등록 검사 6개 중 5개 통과. 실패 1개는 원래 실패하던 항구 테스트.
  - 확인용 렌더 9장(배치·전투·결과 × 4:3·16:9·21:9) 모두 빈 픽셀 0. 파일은 `Renders/dreamsquad_*_20261203-002056.png`, 모음은 `dreamsquad_sheet_…`.
  - BGMaster 카메라 비교(`dreamsquad_vs_bgmaster_…`), 캡처 / dreamsquad:
    - 블록 174,133,112 / 178,134,112
    - 풀 142,123,72 / 145,124,71
    - 흙 200,153,125 / 206,155,125
    - 조형물 고리 130,149,154 / 141,129,139(점광원 청록빛과 블룸 없음)
  - 실수: `AssetDatabase.SaveAssets()`가 메모리에서 이미 바뀌어 있던 dreamsquad 글꼴 에셋 `BakbakOne-Regular SDF.asset`(동적 아틀라스)까지 저장함. 되돌리지 않고 조율 세션에 알림.
- 2026-12-03 dreamsquad 커밋 상태(조율 세션 알림).
  - 사용자 결정으로 항구 광장과 공용 셰이더 `Theme/Shared/`만 dreamsquad 브랜치 `map-theme-harbor-plaza`에 커밋됨.
  - 하늘섬 파일(`Theme/SkyIsland/`, `Themes/SkyIsland/`, Addressables 항목)은 커밋하지 않고 작업 폴더에 남음.
  - 모바일 최적화와 커밋은 사용자 결정 대기.
- 2026-12-03 모바일 최적화. 사용자: "모바일 최적화 진행해", "중요한건 현재의 퀄리티를 최대한 유지하는방향에서 탐색해"
  - BGMaster 원본 장면은 그대로 둠. `Source/sky_mobile.py`가 `Export/Mobile/`에 모바일 FBX를 내보냄.
    - 기준 화소 밀도: 게임 전투 카메라, 세로 1440줄 휴대폰에서 1 m = 112 px.
  - 잎·풀 카드: 외곽선을 아틀라스 5 px 이내로 단순화(Douglas-Peucker).
    - 원본 / 3 px / 5 px를 게임 화소 밀도로 비교. 외곽 픽셀 변화 0.15~0.6%, 3~5배 확대해도 구분 안 됨.
  - 단단한 부분: 처음에는 위치 오차(99%가 4 mm 이내)만 기준으로 조형물을 1/5로 줄임.
    - 게임 렌더에서 셀 음영 띠가 각지게 깨짐.
    - 법선 차이 기준(95%에서 6° 이하, 99%에서 12° 이하)을 더함. 조형물은 원본 유지, 고목 줄기 0.8, 나머지 나무 0.9.
  - dreamsquad 반영(조율 세션 "진행" 후):
    - FBX 15개 본문 교체(.meta 유지).
    - 풀·고사리·들꽃·낙엽 93개를 `SM_SI_Plants_Merged`로 합침.
    - 쓰지 않는 재질 30개 삭제.
  - 수치(전 → 후, 에디터 값, 실기기 측정 아님):
    - 삼각형 477,240 → 321,123, 렌더러 167 → 75.
    - 그리기 305 → 213(외곽선 88 포함), 재질 55 → 25.
    - FBX 10.5 → 7.5 MB, 땅 텍스처 4096 유지.
  - 렌더: `Renders/dreamsquad_*_20261203-012352.png`. 빈 픽셀 0.
    - 이전 렌더와 평균 차이 0.9~2.4/255(주로 잎 흔들림 시간차).
    - 확대 비교: `dreamsquad_mobile_before_after_20261203-012352.png`.
  - 등록 검사 6개 중 5개 통과(원래 실패하던 항구 테스트 1개). dreamsquad git status는 작업 전과 같음.
- 2026-12-03 dreamsquad 커밋. 사용자: "여기서는 전달만 하고 테마 연결은 조율세션에서 한다", "커밋해, 쓰지 않는 텍스처 두 장 제거해도 상관없으면 제거하자"
  - 쓰지 않는 `T_SI_Path.png`, `T_SI_Plaza.png`(땅 텍스처를 구울 때만 쓴 재료, 참조 0)를 지움.
  - dreamsquad 브랜치 map-theme-harbor-plaza에 `2e407b11` "Add the Sky Island theme" 커밋. push 안 함.
    - 168개 파일: `Theme/SkyIsland`, `Themes/SkyIsland`, Addressables 하늘섬 항목.
    - LFS 50개(FBX 36, PNG 14).
  - 맵 연결은 조율 세션 몫.
- 2026-12-03 조율 세션이 map_005에 하늘섬을 연결해 커밋(`b38d44ea`). 앞으로 dreamsquad 커밋은 조율 세션이 맡고, 이 세션은 dreamsquad git을 건드리지 않음.
- 2026-12-03 연출 공통 틀과 게임용 빌드. 사용자: "타임라인등 연출기능을 구조화하고 … 각 배경들이 자신들의 테마에 맞게 타임라인 기능을 통해 구현한다 … 메인프로젝트에 전달할때 이에대한 기반과 맵 타임라인 관련 내용을 모두 담아서 보내야한다", "구조 설계먼저 하자", "조율 세션 제안 설계를 격리 에이전트에게 검토시키고 문제없으면 확정해", "설계안 나오면 조율세션과 소통하면서 최종적으로 목표했던것이 되도록 만들어놔"
  - 설계: `docs/theme-staging.md`(2판). 격리 검토 판정은 "수정 후 승인"이었고 수정을 반영함.
    - Timeline은 사용자가 "게임 전체에서 승인"(dreamsquad `390438de`).
  - 플랫폼 원본: `Assets/Art/Themes/ThemeContent/`(asmdef `Somnia.Features.Map.ThemeContent`, 0.1.1).
    - 스크립트: MapTheme(dreamsquad GUID 유지), ThemeStage, ThemeMotion, ThemeContentRules.
    - 공용 2D 셰이더 4개(GUID 유지, `_LoopAfterEntrance`, `_ThemeStageSettledTime`).
    - `MANIFEST.json`과 동기화 스크립트 `Tools/ThemeContent/sync_theme_content.py`.
  - 제작 도구: `Assets/Art/Themes/Editor/ThemeStageKit.cs`.
    - 게임 카메라 계산을 옮김(출처 dreamsquad `15ec34af`, `28338f69`). 등장 Timeline과 앵커 도우미, 공통 검사, 캡처.
  - 게임용 빌드: `Assets/Art/SkyIsland/Editor/SkyIslandGame.cs` → `Assets/Art/SkyIsland/Game/`.
    - 모바일 메시, 공용 2D 셰이더 재질, 프리팹(dreamsquad 프리팹 GUID 유지), 등장 Timeline, `EXPORT.json`.
    - 렌더러 75개, 321,123 tris, 공통 검사(구조, 끝 자세) 통과.
  - 내보내기: `Tools/ThemeExport/export_game_theme.py`. 게임 쪽 경로는 `Tools/ThemeExport/game_layout.json` 한 곳에만 둠.
  - 캡처 `Renders/game_*_20261203-092037.png`: 9장 모두 빈 픽셀 0.
  - 발견: 게임 카메라에서는 다리 돌판 등장이 거의 보이지 않음. 다리의 대부분과 비행 경로가 화면 밖이다.
    - 전투 샷에서는 착지 기둥과 첫 돌판만 화면 위쪽 모서리에 보인다. 배치 샷에서는 돌판 1~2개만 보인다.
    - 연출을 다시 짤지는 사용자 결정 대기.
  - 실수 두 가지:
    - 처음 빌드에서 Unity의 가짜 null 때문에 `??`로 컴포넌트를 붙이는 코드가 실패함. `TryGetComponent`로 고침.
    - BGMaster 에디터는 사용자 허락("에디터를 닫고 배치로")을 받고 닫음.
- 2026-12-03 게임용 등장 연출을 다시 짬. 사용자: "알아서넣어"
  - 게임 샷은 보드에 꼭 맞아, 보드 밖으로 보이는 곳은 얇은 띠뿐이다(전투 샷의 위쪽 띠는 약 1 m). 다리 등장은 화면 밖이었다.
  - 주 연출: 보드 둘레의 돌 8개(16:9 배치·전투 샷 모두 화면 안, 자동 선택)가 하늘 7 m에서 차례로 떨어져 앉는다.
    - 왼쪽 아래 모서리에서 시계 방향으로 0.25~3.15초. 살짝 튀었다가 멈춘다.
    - 보드 위로는 지나가지 않는다. 고정 그림자는 착지 자리 표시로 남긴다.
  - 다리 돌판 비행은 그대로 두었다(착지만 화면 모서리에 보임). 빛 구슬은 등장이 끝난 뒤 맥동을 시작한다.
  - 공통 검사가 잡은 것: 위치만 움직이는 트랙이 돌의 회전을 0으로 되돌림(6~46°). 저장 회전을 함께 넣어 고침.
  - 결과: 렌더러 75, 321,123 tris, 검사 통과. 캡처는 `Renders/game_entrance_{placement,battle}_*_20261203-092908.png`.
- 2026-12-03 dreamsquad 반영(조율 세션 "진행" 두 번).
  - 게임 쪽 기반(브랜치 map-theme-staging):
    - 폴더 통합 ef190175
    - ThemeContent 들여오기와 MANIFEST 변조 검사 a4b614b3
    - 카운트다운 연결(`IMapThemeStaging`, 서버 배치 시계)과 그림자 자세 고정 dcfc8320
    - 모든 테마에 공통 검사, 채움 검사에 등장 t=0·중간 f076900b
  - ThemeContent 0.1.1 push: `Theme/ThemeContent/` 22개 파일, 원본과 차이 0.
  - 하늘섬 export: 75개 파일과 THEME_MANIFEST. 프리팹 GUID 044479b5… 유지.
    - 지운 것: 쓰지 않는 Bob 재질 2, FBX 7. 새로 생긴 것: Slab 재질 2, 등장 Timeline, THEME_MANIFEST.
  - 실수: 첫 export가 하위 폴더 .meta 3개를 지움. HEAD 내용으로 같은 GUID를 되살렸고, 도구를 고침.
  - 검사, 테스트, 렌더는 조율 세션이 dreamsquad에서 돌린다.
- 2026-12-03 dreamsquad 검증과 커밋(조율 세션): 85827adf(map-theme-staging).
  - 참조: 깨진 GUID 0, 중복 0. Missing Script 0. 렌더러 75. 등장 5.00초.
  - 테스트: 공통 규칙은 모든 테마 통과. 채움 검사 21개 통과(map_005 등장 t=0·중간 포함). 해시·Map 표시 테스트 통과. 원래 실패하던 항구 테스트 1개만 실패.
  - 호출 순서 확인: Rest → 무한대 Waiting → 2.5초 Entering → 0 Done → 끝난 뒤 다시 불러도 Done.
  - 남은 것: 실제 경기(서버 카운트다운)에서 보는 확인. 이 Mac에 .NET 10 SDK가 없어 다른 환경에서 확인해야 한다.
- 2026-12-03 조율 세션 요청(사용자 지시 "배경 프로젝트가 배경 원본의 모든 책임을 지고 export, dreamsquad는 정해진 규칙대로 import")에 따른 검토와 ThemeContent 0.1.2.
  - 0.1.2: 호스트가 있으면 끝은 호스트의 0 이하 값으로만 정한다(로컬은 끝 프레임에서 대기). Done 뒤의 호출은 전역 값의 주인을 되찾는다. 배치 컴파일 통과, MANIFEST 최신. push는 "진행"을 기다린다.
  - 검토 결과: 구조는 맞다. 다만 export가 결정적이지 않다(FBX 머리, 프리팹 fileID, Timeline 하위 에셋).
    - 방식 A 문구가 낡았다. 테마끼리 텍스처를 공유하는 방식은 통째 교체와 충돌한다.
    - 맵 카메라는 게임이 원본이다. 검사 일부(정렬 범위, 빈 슬롯, 보드 크기)를 ThemeContentRules로 옮길 것을 제안했다.
    - 버전 올리는 순서는 `docs/theme-staging.md`에 적었다.
- 2026-12-03 결정적 export와 원본 커밋. 사용자: "1 ㄱㄱ / 2 ㄱㄱ"(BGMaster 커밋, 결정적 export)
  - Blender FBX는 시각을 고정해도 오브젝트 ID(파이썬 `hash()`)가 매번 다르다(같은 메시인데 96바이트 차이). 그래서 내용 서명으로 복사한다.
    - `sky_mobile.py`가 `signatures.json`을 쓴다. 빌드는 `Game/.mesh_signatures.json`과 비교해 바뀐 FBX만 복사한다.
  - 프리팹은 `ThemeStageKit.SavePrefabStable`(기존 프리팹을 열어 fileID 유지)로 저장한다.
    - Timeline은 이름으로 다시 쓴다(`Entrance`, `Ambience`, `Track`, `TrackFrom`, `FinishTimelines`).
    - export 도구는 하위 폴더 .meta를 원본에서 보내고, 패치 버전 차이는 허용한다.
  - 확인: 내용을 바꾸지 않고 두 번 빌드하니 `Game/` 141개 파일 해시가 같았다.
    - dreamsquad에서도 두 번 export하니 `Theme/SkyIsland/` 155개가 바이트 그대로였다.
  - 실수: `Entrance` 인자를 줄여 항구 광장 빌더 컴파일을 깨뜨림. `[Obsolete]` 겹치기로 되살림.
  - BGMaster 커밋 `93134fa`(516개 파일, 렌더와 백업 제외).
  - 재export(bgmaster 93134fa, + uncommitted 없음): 지움 0, 추가 0. 바뀐 것은 THEME_MANIFEST와 하위 폴더 .meta 3개(원본 GUID)뿐이다.
- 2026-12-03 맵 카메라 변경 반영. 사용자가 dreamsquad map_004·005 전투 샷을 바꿈. map_005는 7 m 뒤, 2 m 아래로 물러나고 10° 더 눕힘.
  - `ThemeStageKit.MapShots["map_004"|"map_005"]`로 맵별로 나눔. 예전 `Map21x12Shots`는 map_004 값을 돌려주는 [Obsolete].
  - 새 전투 샷에서 하늘 띠가 그림의 빈 가운데만 보였다.
    - 그림을 16:9 전투 화면 너비에 맞추고 윗부분(구름, 먼 섬)을 화면 위 끝에 둠.
    - 넓은 화면은 좌우로 거울 반복(T_SI_SkyBackdrop wrap U Mirror, V Clamp).
  - 앞쪽 돌이 공중에서 화면상 보드 위에 겹쳤다.
    - 돌마다 4:3·16:9·21:9 두 샷에서 경로가 보드 밖인지 계산한다. 위에서 떨어지기가 안 되면 섬 아래에서 떠오르게 함.
    - 결과: 위에서 6개, 아래에서 5개.
  - 다리 돌판 비행은 새 전투 샷에서 화면 위쪽 왼쪽에 잘 보인다. 캡처 `Renders/game_*_20261203-120827.png`, 빈 픽셀 0.
- 2026-12-03 사용자 결정(조율 세션 전달): "맵 카메라는 게임 프로젝트에서만 조정", 카메라 변경으로 BGMaster 원본과 export를 바꾸지 않는다.
  - 결정 전에 커밋한 카메라 맞춤(`cf8d2d6`: 하늘 맞춤, 돌 경로)을 되돌림. `Assets/Art/SkyIsland`의 빌드 결과물과 빌드 코드는 93134fa 내용으로.
  - `SkyIslandGame.Shots`를 map_005의 원래 값으로 고정. 다시 빌드하니 `Game/`가 52925f9와 바이트가 같았다.
  - `ThemeStageKit.MapShots`(게임 카메라 사본)는 새 값으로 두고 확인용으로만 쓴다. export는 하지 않음.
- 2026-12-07 Revision (game post): "skyisland는 좀 조정해봐" after the game theme took BGMaster's pipeline post (neutral tonemapping, bloom, vignette) under the scene's Volume.
  - Cause: the neutral tonemapping curve took the plaza from saturation .41 to .30 and value .81 to .74 (battle shot) against the look approved in the game.
  - Changes: `SkyIslandGame` turns tonemapping off in the game theme's Volume (`Game/SkyIslandPost.asset`); bloom, vignette and the scene's contrast stay. Plaza now .38 / .85. The BGMaster scene is unchanged.
  - Captures: `ArtSource/SkyIsland/Renders/game_*_20261207-203735.png` (before: `_195045`).
- 2026-12-07 Deploy (theme content 0.2.0): theme-owned sun, shadows and post, no 2D-renderer workarounds ("더이상 urp2d에서 잘보이기 위한 내용이 없어야함").
  - Game theme: 16 changed, 5 new (SkyIslandPost, three Bob materials, TER_Island_Main.fbx), 9 removed (Far materials, the split island meshes).
  - Captures: `game_*_20261207-203735.png`.
  - Method 1 (game repo on this computer; coordinator dreamsquad-48). BGMaster origin/uber-theme-cel b8f062c; THEME_MANIFEST bgmaster 465bac2, themeContent 0.2.0.
  - Dry run: no refusals; the pre-rewrite hashes in the game's records were mapped to their new hashes; .meta hashes recorded for the first time.
  - Game side: dreamsquad origin/master 23c01d4c (2026-12-08, fast-forward; rebased onto 730406a1 iOS CI, no shared files):
    - f97f825b: platform 0.2.0, both themes, heart base on Theme Cel, MapGroundShadowMap removed, ground-shadow test on the real sun
    - 4fe6f950: map camera post on while a theme is shown (MapVisualSession restores the old value)
    - d0ec7d47, 35951b62: Rooty, battle and deploy effects cast no shadow
    - 725cb402, 3161c582, 23c01d4c: map guides, ADR-0004 fields, follow-up 49 (mobile cost of real-time shadows, extra lights and post; no low-tier fallback yet)
    - After the rebase: governance passed, Unity compiled clean, editor tests 251 passed / 0 failed / 5 skipped (build-target only). BGMaster check: game copy equals 0.2.0, both THEME_MANIFEST bgmaster 465bac2.
  - User decisions on the way: post on everywhere ("ㄱㄱ"), Rooty's shadow off ("ㄱㄱ"), BGMaster push ("ㄱㄱ").
