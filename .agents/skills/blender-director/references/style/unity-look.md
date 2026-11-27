# Unity 화면 값 (셀 셰이더, 잉크, 조명, 후처리)

## 실행 확인 결과 (2026-11-26, 2차 격리 리뷰, 실행 중인 에디터)

증거: `docs/style-review-20261126/` (비교 시트, 부품 크기 표, 검사 로그)

| 항목 | 결과 |
|---|---|
| SRP Batcher | Harbor Cel, Festival Cel, Glow, Particle, Ink 모두 호환. 배치 수는 재지 않음 |
| 주광 세기, 환경광 | 환경광은 셀 면에 효과 없음. 주광 세기는 FestivalCel 면에 적용(2026-11-26부터), Harbor Cel 면에는 효과 없음. Harbor SimpleLit 바닥은 둘 다 받음 |
| SSAO | 네 씬 모두 끄더라도 차이 없음 → 현재 화면에 기여하지 않음 |
| Rim Light (추가 방향광) | Forward+에서 셀 면에 적용되지 않음. Forward에서는 적용됨 |
| 주광 그림자 | Harbor는 Hard, 빌더(`ThemeSceneBuilder.cs:352`)는 Soft로 고정. Soft의 반음영이 Steampunk 난간 그림자 후광의 원인. Hard로 바꾸면 후광은 사라지고 섀도맵 계단이 드러남 |
| City 원형 얼룩 | 점광 42개를 끄면 사라짐 → 점광 웅덩이가 원인. 트럭 면의 작은 얼룩은 칠한 텍스처 |
| 잉크 | 네 씬 모두 메인 카메라의 `HarborInkCamera`. StreetFestival 씬은 꺼진 채 저장되어 있었으나 2026-11-27 Revision 1에서 공용 빌더로 다시 빌드해 켬(`ArtSource/StreetFestival/PRODUCTION.md`). 굵기는 전 테마 2.65 px(1080p). City 3.0·Street 3.1을 2026-11-27 A/B 후 사용자 결정으로 통일 |
| Tonemapping | 테마 Volume은 지정하지 않음. 스택의 값은 PC 품질 프로파일의 Neutral |
| 정적 배칭 | 에디터에서 재현했을 때 팔레트 얼룩 위상만 이동(픽셀 1.6~3.4 %). 플레이어 빌드는 미확인 |
| `SteampunkMotion` GlowPulse | MaterialPropertyBlock 사용 → 해당 렌더러는 SRP Batcher에서 빠질 것으로 추정(미측정) |

## 현재 구현 (코드 기준)

| 항목 | Harbor | FestivalCel 계열 (Street, City, Steampunk) |
|---|---|---|
| 셰이더 | `ApricotHarbor/HarborCel.shader` | `StreetFestival/FestivalCel.shader` + `Festival*.hlsl` |
| 공용 셰이더 이전 | 아직 `HarborCel` | Steampunk, City, Street 모두 2026-11-27부터 `Themes/Shaders/ThemeCel.shader`(화면은 `FestivalCel`과 같음. Steampunk Revision 3, City Revision 6, Street Revision 5). `FestivalCel.shader`는 Harbor 이전이 끝날 때까지 남겨 둠 |
| 셀 경계 | .16→.18, .54→.565 | .15→.17, .52→.545 |
| 주광 색 | 쓰지 않음 | 색상 + 세기. 세기(색×세기의 최대 성분)가 그림자 색 위로 올라오는 중간·양지 단계와 반짝임을 비례로 키움: 1 = 재질 색 그대로, 0 = 전부 그림자 색. 단계 경계는 세기와 무관 (`FestivalCel.shader:82-95`, 2026-11-26) |
| 그림자 바닥값 | 상수 `(.012, .014, .034)` (`HarborCel.shader:76`) | 상수 `(.010, .008, .030)` |
| 환경광, SH, 안개, SSAO | 받지 않음 | 받지 않음 (셀 면에는 SSAO도 적용되지 않음) |
| 점광 웅덩이 | 없음 | 광원마다 3단으로 끊은 뒤 더함 → 겹친 곳 얼룩 |
| 반짝임 색 | 상수(따뜻함) | `_Rim` 기본값(따뜻함). 빌더가 설정하지 않음 |
| 추가 방향광 (Forward+) | — | 루프 없음 → 빌더의 Rim Light가 적용되지 않음 |
| 바닥 | SimpleLit (`Plaza/BlossomLimestone.mat`) | 셀 |
| 잉크 | `HarborInk` + 카메라 컴포넌트 `HarborInkCamera`, 68 m 넘는 곳 차단, 외곽 불투명도 .88 상수 | 같은 셰이더, 테마별 값 |

**결과:** 빌더의 `Ambient`는 셀 면의 밝기에 영향을 주지 않습니다. `KeyIntensity`는 2026-11-26부터 FestivalCel 면의 중간·양지 단계 밝기를 바꿉니다(Harbor Cel 면은 여전히 영향 없음). 그 밖에 어둡기를 바꿀 수단은 팔레트, `_Shade`·`_Mid`·`_Sun`, 후처리입니다.

## 테마별 현재 값

| 테마 | 그림자 곱 | 잉크 색 / 굵기 / 꺾임선 | 테마 Volume |
|---|---|---|---|
| Harbor | (.43, .51, .78) | (.10, .13, .23) / 2.65 / .57 | 없음 |
| StreetFestival | (.34, .29, .56) | (.085, .045, .14) / 2.65 / .62 | 대비 +8, 채도 +15, Bloom .7, Vignette .36 |
| CityFestival | (.30, .34, .62) | (.05, .05, .13) / 2.65 / .60 | 대비 +10, 채도 +18, Bloom .85, Vignette .34 |
| Steampunk | (.40, .44, .74) | Harbor와 같음 | 대비 +14, 채도 −4, Bloom .6, Vignette .24 |

## 공통 설정 (모든 테마가 받음)

- **Volume:** `PC_RPAsset.asset` → `SampleSceneProfile`. Tonemapping Neutral, Bloom .25, Vignette .2
  - 테마 Volume은 Tonemapping을 지정하지 않아서 게임의 기본 프로파일에 의존합니다. S8대로 테마 Volume에 명시하는 것을 제안합니다.
- **렌더러:** `PC_Renderer.asset`에 SSAO .4가 켜져 있지만, 실측으로는 네 씬 모두 화면에 기여하지 않습니다.

## 목표값 (Uber 셰이더 이후)

- 셀 경계와 잉크 굵기·불투명도는 Harbor 값으로 하나로 맞춥니다.
- 그림자 틴트, 잉크 색상, 주광은 테마 값으로 남깁니다.
- 설계는 `docs/style-improvement-plan.md` 4절을 따릅니다.
