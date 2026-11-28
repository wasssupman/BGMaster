# 화풍 개선안 (2026-11-26)

> **2026-11-28 대체됨:** 수치 규칙(S1~S8)과 검증 절차는 쓰지 않습니다. 화풍 기준은 `.agents/skills/blender-director/references/style/style-guide.md`와 그 시안 그림입니다. 아래는 기록입니다.

- **입력:** 격리 Fable 5.2 리뷰, 원본 대조 확인
- **대상 가이드:** `.agents/skills/blender-director/references/style/`
- **이 문서가 담는 것:** 사용자 결정이 필요한 변경과 실행 순서. 아직 아무것도 적용하지 않았습니다.

## 1. 실제 제작에서 준수와 일관성

**문제 (확인됨)**
- 가이드를 참조하는 절차·에이전트 파일이 없었습니다.
  - `brief-template.md`의 Style은 빈칸이고, `qa-reviewer`에는 화풍 항목이 없으며, Codex 프롬프트에도 화풍 블록이 없습니다.
- 잉크와 칠한 텍스처는 Unity에서만 보입니다. 그래서 화풍 실패가 G5~G6에서야 드러나고, G2까지 되돌아가야 합니다.
- 같은 값이 가이드, 빌더, 재질에 세 번 적혀 있어 서로 어긋납니다.

**개선안**

| 시점 | 할 일 | 판정 |
|---|---|---|
| scene-refine 질문 5 | 분위기 프리셋을 고르고(`moods.md`) 브리프 `## Look`에 기록 | 사용자 |
| G0 | Codex 프롬프트에 `concept-prompt.md` 블록을 붙임. 팔레트 32칸 시트 승인 | 사용자 |
| G1 | 3명도 블록아웃(바닥, 둘레, 가장 어두운 면)으로 S7 명도 분리 확인 | 사용자, realistic-imagine |
| G2 | 0.1 m 미만 부품 목록(S5), 넓은 짙은 면 점검(S4) | 수치 |
| **신설: 화풍 시험판** (G2~G3 사이) | 바닥, 랜드마크 1개, 프랍 3개만 Unity로 보내 잉크 포함 캡처 | qa-reviewer |
| G5 | `_noink`, `_nopost` 캡처를 표준 증거로(이미 구현됨) | 수치 |
| G6 | `qa.md` 10문항. 기준 크롭과 비교, 시험 캐릭터 2명 캡처 | qa-reviewer |

**일관성의 기준점:**
- 고정 기준 크롭 5장: `style/ref_*.png`
- G5마다 전 테마의 같은 크롭을 한 장에 붙인 비교 시트
- 값의 단일 출처: Look 프리셋(4절)

## 2. AI에게 효율적으로 전달

**적용함 (문서 구조)**
- **상시 코어:** `style-core.md` 40줄. 규칙 S1~S8을 ID, 해라, 하지 마라, 확인 시점으로 적었습니다.
- **역할별 조각(필요할 때만 읽음):**
  - `concept-prompt.md`: Codex에 그대로 붙이는 블록
  - `blender.md`
  - `unity-look.md`
  - `moods.md`
  - `qa.md`: 10문항, 측정법
- 날짜가 박힌 점검표는 규칙 문서에서 빼고 이 문서(5절)로 옮겼습니다.
- 검수자 오판을 막는 문장 "Harbor와 밝기·색·시간대가 다른 것은 위반이 아님"을 코어와 `qa.md` 양쪽에 넣었습니다.

**연결할 곳 (사용자 결정, 각 한두 줄)**

| 파일 | 넣을 내용 |
|---|---|
| `CLAUDE.md` 1절 | "화풍은 `style/style-core.md`" |
| `scene-refine` | 질문 5에 분위기 프리셋, Codex 절에 화풍 블록 |
| `brief-template.md` | `## Look` 표: 분위기, 그림자 틴트, 잉크 색상, 주광, 발광, 스와치 하한 |
| `theme-production` | G0, G2, G5, G6에 해당 S 규칙 |
| `theme-revision` | 7번 검수에 `qa.md` |
| `qa-reviewer.md` | `qa.md`를 읽고 10문항에 답함 |
| `imaginer.md`, `realistic.md` | 화풍은 토론 대상이 아님(코어 한 줄) |
| `project-overrides.md` | 한 줄 |

## 3. 다양한 분위기를 셀 카툰으로 녹이는 전략

**불변:** 3단과 경계, 잉크 굵기·명도, 광택 없음, 형태 최소 크기, 텍스처 대역, 전투영역 가독성

**테마가 정함:** 주광 방향(고도 40° 이상)과 색, 그림자 틴트, 잉크 색상, 그림자 바닥값, 웅덩이 세기, 발광, 안개, Vignette

**어둡게 만드는 순서:** 팔레트 명도 → 틴트 → 안개·Vignette. 잉크와 후처리 대비로 어둡게 하지 않습니다.

**분위기 7종 프리셋:** 낮, 노을, 밤 축제, 실내·던전, 눈, 수중, 네온 SF는 `moods.md`에 있습니다.
- 안개를 쓰는 분위기(던전, 눈, 수중)는 Uber 셰이더의 안개 기능이 생긴 뒤에 만듭니다.

**재작업을 줄이는 제작 순서:**
1. 분위기 프리셋
2. 팔레트 시트
3. 3명도 블록아웃
4. 화풍 시험판(Unity, 잉크 포함)
5. 프랍 양산
6. 배치와 조명
7. 최종

## 4. Uber 셰이더 개선

**현재 문제 (확인됨, 표시한 것은 추정)**

| 문제 | 근거 |
|---|---|
| 경계값, 채도, 반짝임, 팔레트 투영(Harbor 3.87 m 거울 타일 / Festival 2.2 m), 면 법선 스위치가 두 셰이더에서 따로 감 | `HarborCel.shader`, `FestivalCel.shader`, 두 `*Surface.hlsl` |
| 그림자 바닥값이 상수라 짙은 색 면의 그림자가 잉크와 같은 밝기가 됨 | `HarborCel.shader:76`, 안 보이는 잉크 실측 |
| ~~주광 세기를 버려서 빌더 `KeyIntensity`가 셀 면에 효과 없음~~ 2026-11-26 고침(사용자: "세기 반영되게 바꿔"): 세기가 중간·양지 단계와 반짝임에 적용됨. `Ambient`는 여전히 효과 없음 | `FestivalCel.shader:82-95` |
| 점광 웅덩이를 광원마다 끊은 뒤 더해서 겹친 곳 얼룩 (City에서 확인) | `FestivalCel.shader:97-106` |
| `N·L × 그림자 감쇠`를 한꺼번에 끊어서 Soft 그림자 가장자리에 중간 단계 후광 (Steampunk 난간에서 확인) | 두 셰이더, `ThemeSceneBuilder.cs:352` |
| Forward+ 추가 방향광 루프가 없어 Rim Light가 빠짐 | URP `Lighting.hlsl:360`, `FestivalCel.shader:97` |
| `_Rim`을 빌더가 설정하지 않음 | `ThemeSceneBuilder.cs` |
| 유리창 줄무늬가 uv 범위 하드코딩 | `HarborCel.shader:86-92` |
| 안개 없음. SSAO는 켜져 있지만 기여 0 | 키워드 없음, 실측 |
| 잉크가 카메라 컴포넌트에 붙어 게임이 카메라를 바꾸면 사라질 수 있음 (추정) | `HarborInkCamera.cs` |
| 정적 배칭 시 팔레트 얼룩 위상이 이동(에디터 재현 픽셀 1.6~3.4 %, 플레이어 빌드 미확인) | `ThemeSceneBuilder.cs:278` |
| 주광 방향이 메시 컬링에 구워져 분위기별 주광 각도 변경에 재내보내기 필요 | `fest_kit.py:45` |

**진행 상황 (2026-11-27)**

- `ThemeCel`을 만들었고 Steampunk, City, Street가 옮겨졌습니다. 세 테마 모두 화면 차이는 프레임 간 잡음 범위 안입니다(각 브리프의 Revision 기록).
- 격리 리뷰(기준: 현재 화면 유지, 범용 기능, 테마별 커스텀 구조)를 받아 아래를 반영했습니다.
  - 테마에 묶인 상수를 속성으로 바꿨습니다(주광 반응, 경계값, 바람, 팔레트 격자, 유리와 물 색).
  - 조명 개선(그림자 끊기, 웅덩이 합산)은 테마별 선택 기능으로 넣었고 기본은 꺼짐입니다.
  - 빌더가 `Theme` 필드를 재질로 그대로 전달합니다.
- 아래 설계안에서 바뀐 것:
  - 속성 이름은 바꾸지 않았습니다(`_Shade`, `_Mid`, `_Sun` 유지). Harbor의 손으로 만든 재질 값이 끊기지 않게 하기 위해서입니다.
  - 새 GUID의 새 셰이더입니다. 빌더가 이름으로 다시 지정하므로 GUID를 물려받지 않습니다.
  - 안개와 `ThemeLook`은 뒤로 미뤘습니다.
- Harbor: 광장 씬에서 재질을 메모리로만 바꿔 본 화면은 같았습니다(다른 곳은 흐르는 물 반짝임뿐). 실제 이전은 아직입니다.
- 남은 것: Harbor 이전, 경계값 통일 여부, 선택 기능 A/B, 발광 셰이더를 `Theme*.hlsl`로 옮기기, Rim Light, 정적 배칭, 모바일 확인, 외곽선(씬으로 옮기기, 이름 변경, 낮은 프랍 기준값).

**설계안**

- **파일:** `Assets/Art/Themes/Shaders/`
  - `ThemeCel.shader`
  - `ThemeStyle.hlsl`: 불변 상수인 경계값과 잉크 불투명도
  - `ThemeCelLighting.hlsl`, `ThemeSurface.hlsl`, `ThemeSway.hlsl`, `ThemePasses.hlsl`
  - 발광, 파티클, 잉크는 별도 셰이더로 두고(사용자 결정) 폴더만 옮깁니다.
- **불변값은 프로퍼티로 노출하지 않습니다.** 노출하면 다시 테마마다 갈라집니다.
- **재질 프로퍼티:**

  | 프로퍼티 | 용도 |
  |---|---|
  | `_BaseMap` | 칠한 텍스처 |
  | `_ShadeTint`, `_MidTint`, `_LitTint` | 3단 색 |
  | `_ShadeFloor` | 그림자 바닥값 |
  | `_Saturation` | 채도 |
  | `_GlintColor` | 반짝임. 빌더가 주광 색에서 계산 |
  | `_PoolGain` | 점광 웅덩이 세기 |
  | `_PaletteTile`(미터, 여백, 거울 여부) | 팔레트 투영 |
  | `_FacetMode` | 면 법선 |
  | `_SwayAmount`, `_FlutterAmount` | 흔들림 |
  | `_GroundMode` | 넓은 바닥용 |

- **기능 키워드** (`shader_feature_local`): `_WATER_GLINT`, `_GLASS_STRIPES`(uv 하드코딩 대신 마스크), `_THEME_FOG`
- **조명 수정:**
  - 그림자 감쇠를 먼저 끊은 뒤 단계에 곱해 후광을 없앱니다.
  - 웅덩이는 에너지를 합친 뒤 한 번만 끊습니다.
  - 주광 세기를 반영합니다.
  - Forward+ 방향광 루프를 넣거나 Rim Light를 없앱니다(사용자 결정).
  - 안개는 단계로 끊습니다.
- **Look 프리셋** (`ThemeLook` ScriptableObject):
  - 틴트, 잉크 색상, 주광, 점광, Bloom / Vignette / Tonemapping, 안개, 목표값 "안 보이는 잉크 비율"을 담습니다.
  - 빌더의 흩어진 필드를 대체하고, 빌더가 재질과 Volume에 구워 넣습니다. 런타임 의존이 없어 패키지 방침에 맞습니다.
- **잉크 값의 위치 (사용자 결정):** 커스텀 VolumeComponent로 옮기면 게임이 카메라를 바꿔도 Volume을 따라갑니다.
- **이전 순서:**
  1. Steampunk: 이미 Harbor 잉크 값이고 패키지 대상입니다.
  2. City
  3. Street
  4. Harbor: 거울 타일, 물, 유리, SimpleLit 바닥 때문에 가장 위험합니다.
  - 셰이더 `.meta`의 GUID는 유지합니다.
- **검증:**
  - 테마마다 전후 같은 카메라 캡처(`_noink`, `_nopost` 포함)를 비교합니다. 의도한 차이(경계값, 후광 제거)는 목록으로 적고, 나머지는 평균 차이 1/255 이하를 목표로 합니다.
  - SRP Batcher 호환은 2차 리뷰에서 확인했습니다(전 셰이더 호환). 이전 후에도 같은 검사를 반복합니다.
  - Forward와 Forward+ 양쪽에서 캡처합니다.
  - 플레이어 빌드에서 정적 배칭 위상을 확인합니다.

## 5. 현재 테마 점검 (S1~S8 기준, 2차 실행 리뷰 반영)

- 2차 리뷰가 실행 중인 에디터에서 확인했습니다. 증거는 `docs/style-review-20261126/`에 있습니다.
- 1차 점검 가운데 **StreetFestival 수치는 잉크가 꺼진 화면에서 잰 것**이라 버립니다.

**안 보이는 잉크 비율** (밑면 ÷ 잉크 < 1.3, 마젠타 마스크, 후처리 포함)

| 테마 | 안 보이는 잉크 | 0.1 m 미만 부품 | 주광 그림자 | 테마 후처리 |
|---|---|---|---|---|
| Harbor (기준) | 5 % | 9개 | Hard | 없음 |
| StreetFestival | 22 % (잉크를 켜고 측정) | 155개 | Soft | 대비 +8, 채도 +15, Vignette .36 |
| CityFestival | 15 % | (부품 표 참고) | Soft | 대비 +10, 채도 +18, Vignette .34 |
| Steampunk | 24 % | 128개 | Soft | 대비 +14, 채도 −4, Vignette .24 |

- 후처리가 둘레 휘도를 Street 92→68, City 88→62로 낮춥니다. 어두운 맵의 잉크 묻힘을 후처리가 키웁니다.

**테마별**

| 테마 | 벗어난 규칙 |
|---|---|
| StreetFestival | **S3: 잉크가 꺼진 채 저장됨 → 2026-11-27 켬(Revision 1).** 굵기 3.1 px는 S3의 2.65와 다름(미결). **S4:** 켜도 22 %가 안 보임. **S5:** 0.1 m 미만 155개. **S6, S7:** 돌 줄눈이 진하고 바닥이 둘레보다 바쁨 |
| CityFestival | **S1:** 보도·트럭의 원형 얼룩은 점광 42개의 웅덩이 겹침(확인). **S3:** 잉크가 거의 검정. **S7:** 명도 분리 없음(현재 화면 바닥 70 / 둘레 63), 노란 중앙 점선 |
| Steampunk | **S1, S2:** 난간 그림자 후광은 Soft 그림자 반음영(확인). **S4:** 잉크 값이 Harbor와 같은데도 24 %(짙은 남색 탑·트러스로 추정). **S5:** 0.1 m 미만 128개. **S7:** 바닥 채도가 둘레보다 높음 |

**별도 확인 필요 (화풍 밖)**
- Steampunk 씬 작업 파일(커밋 안 됨)에 Spine 캐릭터 2개가 들어 있습니다. 패키지 내보내기 도구는 `Assets/Characters` 참조를 거부합니다.
- Harbor 외의 캡처에는 캐릭터가 없어서 S7의 캐릭터 가독성은 아직 판정하지 못했습니다.

## 6. 사용자 결정 목록

**결정됨 (2026-11-27):**
- 1번 StreetFestival 잉크: 켠다(`theme-revision`). **완료 2026-11-27** (`ArtSource/StreetFestival/PRODUCTION.md` Revision 1).
- 2번 선과 붓 자국: 가이드를 따른다. Steampunk도 화면 기준 고정 굵기 잉크, 큰 얼룩과 약한 붓결로 맞추고, 그 수정(`theme-revision`) 때 브리프에 변경을 기록합니다.
- 7번 연결 범위: 전부 연결. CLAUDE.md, `scene-refine`, `brief-template.md`(`## Look`), `theme-production`(관문별 화풍 표), `theme-revision`, `qa-reviewer`, `imaginer`, `realistic`, `project-overrides.md`, `blender-director`.
- 11번 밴드 수: 3단 고정 유지.
- (2026-11-27) 잉크 굵기: A/B(`docs/ink-width-ab-20261127/`)에서 1.5~3.1 px 차이가 거의 안 보임 → 전 테마 2.65 px로 통일(City Revision 5, Street Revision 3). 선 가독성은 굵기보다 S4 대비 문제.
- (2026-11-27) StreetFestival 바닥 원 문양 제거와 바닥 정리(Revision 2), 무대 0.4 m 북쪽(Revision 3).
- (2026-11-26) S5 형태: 각진 저폴리와 매끈하게 둥근 덩어리 둘 다 허용. Wanderburg를 레퍼런스에 추가, The Dragon Prince 제외.

아래는 원래 목록입니다. 위에 없는 항목은 아직 결정 전입니다.

1. **StreetFestival 잉크 켜기:** `theme-revision`으로 처리할지 정해야 합니다. 화면이 크게 바뀌므로 질문합니다.
2. **선과 붓 자국:** Steampunk 승인 프롬프트는 "굵기가 고르지 않은 손맛 있는 선", "붓 자국이 보이는 손그림 텍스처"(`ArtSource/Steampunk/PRODUCTION.md:89-91`)입니다.
   - 가이드는 Harbor 구현대로 화면 기준 고정 굵기이고, 텍스처는 큰 얼룩과 약한 붓결입니다.
   - 가이드 쪽으로 정할지 결정이 필요합니다.
3. **그림자:** 지금은 빌더가 Soft로 고정합니다.
   - Hard로 바꾸면 섀도맵 계단이 드러납니다.
   - 권장은 Uber 셰이더에서 필터된 감쇠를 한 번 끊는 방식입니다.
4. **SSAO:** 현재 기여가 0이므로, 쓸지 정하고 안 쓰면 렌더러에서 뺍니다(프로젝트 설정).
5. **Rim Light:** Forward+에서 적용되지 않으므로 제거하거나 방향광 루프를 추가합니다.
6. **화풍 수치 검사와 시험판 관문:** G2·G5 수치 검사를 쓸지, 화풍 시험판 관문을 신설할지
   - CLAUDE.md의 "측정 스크립트 다시 넣지 않음"은 배치 수치에 대한 규칙입니다.
7. **연결 범위:** 2절의 절차·에이전트 파일 연결
8. **텍스처 생성기:** 잔 노이즈(City 아스팔트 1.6 px 포함)를 0으로 할지, 공용 칠 함수를 쓸지
9. **Uber 셰이더:** 착수 여부, 설계(4절), 잉크 값을 VolumeComponent로 옮길지
10. **수치 범위 확정:** S4 5 %, S5 0.1 m, S8 ±10

11. **외부 레퍼런스 조사에서 나온 선택지** (`style/methods.md`, `reports/셀 셰이딩 카툰 렌더링 레퍼런스.md`)
    - 밴드 수: 3단 고정(현재 S1)으로 갈지, 2톤 기본 + 필요한 곳만 3단(보고서 권고)으로 갈지
    - 잉크 색에 표면 색 섞기(NiloCat, UTS, Mitchells): "안 보이는 잉크" 대책
    - 잉크에 물체·재질 ID 경계 추가(BLUE PROTOCOL)
    - 셀 셰이더에 `MixFog` 적용, 잉크도 같은 안개 따르기
    - 브리프에 "이 테마의 꽃" 한 줄(Riot), 검수에 그레이스케일·캐릭터 실루엣 캡처 추가

## 7. 실행 순서 (결정 후)

1. StreetFestival 잉크 켜기(`theme-revision`): 한 줄 수정이고 효과가 가장 큽니다.
2. 절차·에이전트 연결(2절), G5 기록 항목 추가: 잉크 켜짐, 그림자 종류, Tonemapping, 안 보이는 잉크 비율
3. 빌더 소수정: 테마 Volume에 Tonemapping 명시, `_Rim` 설정, Rim Light와 SSAO 정리
4. Uber 셰이더: 그림자 감쇠 끊기, 웅덩이 합산 후 끊기, `_ShadeFloor` → Steampunk부터 이전
5. 테마별 수정(`theme-revision`): Steampunk S4·S5·S7 → City S1·S7 → Street S5·S6
6. 안개 기능 → 던전·눈·수중 분위기
