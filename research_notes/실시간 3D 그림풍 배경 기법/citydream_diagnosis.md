# CityDream 진단: Unity 전투 화면이 승인 컨셉과 다른 이유 (셰이더·조명/그림자·후처리·텍스처·구도)

비교 대상은 승인 컨셉 [concept_20261210-143214.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/concept_20261210-143214.png)(1672×941, 측정 때 1920×1080으로 Lanczos 확대)과 최신 캡처 [citydream_battle_16x9_20261210-175157.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/citydream_battle_16x9_20261210-175157.png)(1920×1080, 폴리싱 6 결과)입니다. 근거는 모두 이 컴퓨터의 프로젝트 파일, URP 17.6.0 패키지 소스(Unity 6000.6.8f1), 그리고 두 그림을 Python(numpy·PIL)으로 잰 값입니다. 웹 출처는 쓰지 않았습니다. 프로젝트 파일은 하나도 바꾸지 않았습니다.

## 1. Theme Cel 셰이더는 어디 있고, 조명은 정확히 무엇을 하나 (있는 기능과 없는 기능)

### Takeaway
Theme Cel은 방향광의 N·L(또는 N·L×그림자)을 세 띠(그늘·중간·밝음)로 자르고, 띠마다 "알베도 × 테마 색조"를 칠하는 셰이더입니다. 점광은 감쇠 곡선을 거쳐 그 위에 더해지고(가산), 선택으로 가장자리 반짝임과 뒤집은 껍데기 외곽선이 붙습니다. 주변광(SH)·라이트맵·SSAO·안개·높이 그라데이션은 코드에 전혀 없습니다. 그래서 평평한 바닥은 방향광 아래에서 늘 한 가지 값으로만 칠해집니다.

### Cited Findings
- **위치:** `Shader "BGMaster/Theme Cel"`, [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader). 함께 쓰는 파일은 [ThemeStyle.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeStyle.hlsl)(공용 상수), [ThemePasses.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemePasses.hlsl)(그림자·깊이·외곽선 패스), [ThemeSurface.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeSurface.hlsl)(면 법선, 팔레트 칸), [ThemeSway.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeSway.hlsl)(흔들림·둥실)입니다. 게임 쪽 공통 틀(ThemeContent)과 같은 셰이더입니다. 공용 상수를 바꾸면 모든 테마가 바뀌므로 "사용자의 결정"이라고 파일에 적혀 있습니다 — [ThemeStyle.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeStyle.hlsl)
- **띠 조명 모델 (CelForward 패스):**
  - `lit = saturate(dot(normal, key.direction))`입니다. 기본 모드에서는 `lit *= shadowAttenuation`으로 그림자가 띠 판정에 섞입니다.
  - `_ShadowStep` 모드에서는 띠를 N·L만으로 자르고, 그림자는 `smoothstep(0.45, 0.55, shadowAttenuation)`로 따로 한 번 잘라 그늘색으로 바꿉니다.
  - 색 계산:
    - `shade = albedo*_Shade + _ShadeFloor`
    - 중간 = `albedo*_Mid`(`smoothstep(_Bands.x,_Bands.y,lit)`)
    - 밝음 = `albedo*_Sun*keyTint`(`smoothstep(_Bands.z,_Bands.w,lit)`)
    - 마지막에 `color = shade + (color-shade)*keyLevel`
  - 키 라이트 세기(keyLevel = 색×세기의 최대 채널)는 띠의 위치를 옮기지 않습니다. 그늘색 위로 얼마나 올라가는지만 늘리고 줄입니다. 키 라이트의 색조(keyTint)는 밝은 띠에만 곱해집니다 — [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader)
- **채도:** 알베도를 THEME_LUMA(0.213, 0.715, 0.072) 축으로 `_Saturation`만큼 늘립니다(범위 0.8–1.6) — [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader), [ThemeStyle.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeStyle.hlsl)
- **가장자리 반짝임(rim):** `smoothstep(0.85,0.91, 1-N·V) * smoothstep(0.18,0.53, lit) * _Rim * keyLevel`입니다. 스치는 각도에 있고 해 쪽으로 향한 모서리에만 생기며, 임계값은 공용 상수입니다. 조명용 역광(rim light)이 아니라 작은 반짝임입니다 — [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader)
- **점광(빛 웅덩이):**
  - 계산은 감싼 확산 `saturate(N·L*0.6+0.4)` × URP 거리 감쇠 → `ThemePoolFalloff(e) = 0.85*(1-exp(-3.35*e))` → `color += albedo * pools * _LanternGain`입니다(가산).
  - `_PoolMerge`를 켜면 세기를 먼저 합친 뒤 곡선을 한 번 씌웁니다.
  - 곡선 상수(감쌈 0.6/0.4, 이득 0.85, 비율 3.35)는 공용이고, 2026-11-28 사용자가 "단계 없음"으로 정했습니다 — [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader), [ThemeStyle.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeStyle.hlsl)
- **URP 거리 감쇠:** `1/d² × (1-(d²/range²)²)²`(역제곱 × 창 함수)입니다. 등을 바닥에서 얼마나 높이 달았는지가 웅덩이 크기와 세기를 크게 좌우합니다 — [RealtimeLights.hlsl L56–79](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/ShaderLibrary/RealtimeLights.hlsl)
- **Forward+에서도 점광은 동작합니다.** Forward+ 경로에서는 `_ADDITIONAL_LIGHTS` 키워드가 꺼지지만, Core.hlsl이 `USE_CLUSTER_LIGHT_LOOP`일 때 `#define _ADDITIONAL_LIGHTS 1`을 합니다. 그래서 셰이더의 `#if defined(_ADDITIONAL_LIGHTS)` 웅덩이 코드가 돌아갑니다 — [ForwardLights.cs L576–579](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/Runtime/ForwardLights.cs), [Core.hlsl L19–22](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/ShaderLibrary/Core.hlsl)
- **그림자:**
  - 주 방향광의 실시간 그림자만 받습니다(`_MAIN_LIGHT_SHADOWS*`, `_SHADOWS_SOFT*` 키워드).
  - `GetMainLight(shadowCoord)`를 쓰는데, 이 함수는 `MainLightRealtimeShadow`만 부르고 거리 페이드(`GetMainLightShadowFade`)는 하지 않습니다. 그림자 범위 밖은 그냥 그림자 없음(1)입니다 — [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader), [RealtimeLights.hlsl L121–126](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/ShaderLibrary/RealtimeLights.hlsl), [Shadows.hlsl L486–498](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/ShaderLibrary/Shadows.hlsl)
  - 점광 그림자는 없습니다(빌더가 `LightShadows.None`) — [CityDreamBuilder.cs](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
- **그림자색:** 재질 속성 `_Shade`/`_ShadeFloor`라서 재질마다 다르게 줄 수는 있습니다. 하지만 공용 빌더가 테마의 모든 Theme Cel 재질에 같은 `t.Shade`/`t.ShadeFloor`를 넣습니다 — [ThemeSceneBuilder.cs CreateMaterials](/Users/sy/dev/BGMaster/Assets/Art/Themes/Editor/ThemeSceneBuilder.cs)
- **외곽선(Theme Cel 안):** `ThemeInk` 패스는 뒤집은 껍데기 외곽선(`_InkWidth` px@1080, `_InkColor`)입니다. 기본값 0이라 BGMaster 장면에서는 그리지 않습니다(게임 맵용) — [ThemePasses.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemePasses.hlsl)
- **그 밖의 기능:** 유리 줄무늬(`_GLASS_STRIPES`), 운하 반짝임(`_WATER_GLINT`), 팔레트 칸 투영(`_PaletteCells`), 미분으로 만드는 면 법선(`_FacetMode`), 정점색 흔들림(r 무게, g 위상, b 속도, a 매끈한 부분), 둥실(`_Bob`)이 있습니다 — [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader), [ThemeSway.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeSway.hlsl), [ThemeSurface.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeSurface.hlsl)
- **코드에 없는 것** (ThemeCel.shader 전체와 include를 읽어 확인):
  - 주변광 SH(`SampleSH` 등). 그래서 `RenderSettings.ambientLight`가 Theme Cel 표면에 영향을 주지 않습니다.
  - 라이트맵·베이크 GI·라이트 프로브(`LIGHTMAP_ON` 없음)
  - SSAO 샘플(`_SCREEN_SPACE_OCCLUSION`·`SampleAmbientOcclusion` 없음)
  - 안개(`MixFog` 없음), 높이·화면·거리 그라데이션
  - 노멀맵, 발광 채널, 정반사
  - AO용 정점색 채널(정점색 RGBA는 흔들림과 매끈함 표시에 다 쓰임)
  - 빛별 그늘색, 점광 쿠키·모양 조절(반경과 세기 말고는 없음)
  - 출처: [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader)
- **Theme Unlit:** 텍스처 × `_BaseColor` × 맥동만 하는 무조명 셰이더입니다. CityDream의 발광 유리는 이것이 아니라 URP 기본 `Universal Render Pipeline/Unlit`을 씁니다 — [ThemeUnlit.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeUnlit.shader), [CityDreamBuilder.cs LitMaterials](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
- **스타일 가이드:** "딱 끊기는 두 톤 셀 명암"을 사용자가 2026-11-28 정했습니다. 부드러운 그라데이션은 셀 느낌을 지운다고 해서 쓰지 않습니다. 붓결 텍스처에는 "모서리는 밝게, 틈과 아래쪽은 어둡게 텍스처에 미리 칠합니다"라고 되어 있습니다. 즉, AO와 그라데이션은 원래 텍스처가 맡도록 정해져 있습니다 — [style-guide.md](/Users/sy/dev/BGMaster/.agents/skills/blender-director/references/style/style-guide.md)

### Inferences
- 방향광은 평면의 모든 점에서 N·L이 같습니다. 그래서 바닥(차도·보도·잔디) 전체가 셀 띠 하나에 들어가고, 셰이더 단계에서 바닥에 생길 수 있는 변화는 텍스처, 점광 웅덩이, 투사 그림자 셋뿐입니다. 컨셉 바닥의 큰 그라데이션(빛 번짐, 구석 어두움, 먼 쪽 밝아짐)은 이 셰이더의 띠 조명으로는 원리상 만들 수 없습니다.
- 점광이 "더하기"이므로 바탕이 밝을수록(중간 띠의 연보라) 같은 빛도 주황이 아니라 분홍빛 흰색으로 보입니다. 컨셉의 웅덩이는 바탕의 푸른 기를 빼고 주황으로 바꿔 칠한(곱하기·대체에 가까운) 모습입니다(3장 측정).

### Gaps
- 공용 셰이더를 게임 쪽 ThemeContent와 비교하지 않았습니다(이 저장소의 사본만 읽음).

## 2. 공용 빌더가 깔아 두는 것과 CityDreamBuilder가 바꾸는 값

### Takeaway
공용 빌더는 방향광 하나(부드러운 그림자), 화면 공간 외곽선, Bloom·Vignette·Color Adjustments 볼륨, 평면 주변광, 안개 끔을 깔아 둡니다. CityDream은 해 방향·색·세기, 띠, 그늘색, 점광 소켓 17개, Tonemapping None, Split Toning을 덧씌웁니다. 그 과정에서 세 가지 문제가 생깁니다.
- **Bloom 값이 주석에 묻힘:** Bloom의 `Scatter`와 `Tint`가 같은 줄 주석 안에 들어가 0과 검정으로 저장되어 있습니다(발견 후 수정 대상 버그).
- **그림자 범위 밖:** 카메라가 보는 바닥 전체가 파이프라인의 그림자 거리(50 m) 너머에 있습니다.
- **쓰이지 않는 값:** `Ambient`는 Theme Cel에 쓰이지 않습니다.

### Cited Findings
- **공용 빌더 (ThemeSceneBuilder):** [ThemeSceneBuilder.cs](/Users/sy/dev/BGMaster/Assets/Art/Themes/Editor/ThemeSceneBuilder.cs)
  - **텍스처:** 바탕 텍스처 2048, 추가 재질(ExtraMaterials)은 **1024 상한**, 쌍선형 필터, 이방성 4, CompressedHQ, mip 켬.
  - **장면:** 스카이박스 없음, `RenderSettings.ambientMode = Flat`, `ambientLight = t.Ambient`, `fog = false`.
  - **방향광:** 키 라이트(Soft 그림자, 세기 1). 역광 방향광은 선택(그림자 없음).
  - **카메라:** HDR, SMAA, 후처리 켬, `HarborInkCamera`(화면 공간 외곽선).
  - **볼륨:** Bloom(threshold, intensity, scatter, tint), Vignette(intensity, smoothness, color), ColorAdjustments(contrast, saturation)만 만듭니다.
  - **점광:** `LGT_` 자리마다 ForcePixel, 그림자 없음.
  - **그림자 끄기:** `NoShadow` 목록의 프랍은 그림자를 드리우지 않습니다.
- **화면 공간 외곽선 (Harbor Ink):**
  - 깊이 차와 법선 꺾임으로 선을 찾습니다. 굵기 `_Width`(px@1080), 색 `_Ink`, 안쪽 선 세기 `_Crease`입니다.
  - 알파는 `max(separation*0.88, crease)`로 섞입니다.
  - **눈 깊이 68 m 넘는 화소에는 선을 그리지 않습니다**(`if (z > 68) return 0;`, 항구 하늘판용).
  - 출처: [HarborInk.shader](/Users/sy/dev/BGMaster/Assets/Art/ApricotHarbor/HarborInk.shader), [HarborInkCamera.cs](/Users/sy/dev/BGMaster/Assets/Art/ApricotHarbor/HarborInkCamera.cs)
- **CityDream 값:** [CityDreamBuilder.cs](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
  - **해:** `KeyColor (1, .88, .76)`, `KeyIntensity 1.0`, `KeyDirection (.3, -.7, -.85)`. 역광 없음.
  - **그림자 처리:** `ShadowStep = true`. 해 그림자 Soft, `usePipelineSettings=false`, `shadowBias 1`, `shadowNormalBias 1`.
  - **주변광·배경:** `Ambient (.64,.55,.74)`, `Background (.40,.34,.54)`.
  - **띠 색:** `Shade (.50,.42,.70)`, `Mid (.88,.78,.90)`, `Sun (1,.94,.90)`, `ShadeFloor (.08,.06,.12)`.
  - **띠 경계:** `Bands (.08,.16,.62,.70)`.
  - **채도·점광:** `Saturation 1.05`, `LanternGain 1.3`. `PoolMerge` 끔(기본). `RimGlint` null(= 셰이더 기본 (0.11,0.08,0.05)). `KeyResponse 1`.
  - **Bloom:** `threshold .7`, `intensity .8`.
  - **Vignette:** `.22` / `.45` / `(.12,.08,.20)`.
  - **Color Adjustments:** `Contrast 4`, `PostSaturation 4`(ColorAdjustments 단위, 각각 +4 %).
  - **외곽선:** `InkColor (.18,.11,.26)`, `InkWidth 2.6`, `InkCrease .85`.
  - **흔들림:** `Sway .08`, `Flutter .04`(나뭇잎만).
  - **그림자 끔(NoShadow):** RoadPaint, Manholes, Steam, Haze, Halo, Ground, ParkFence, SubwayEntrance, TreeTripo, Trees, Basket.
- **볼륨 추가분:** `Tonemapping = None`, `SplitToning` 그림자 `(.38,.32,.64)`, 밝은 쪽 `(.56,.48,.42)`, balance 0 — [CityDreamBuilder.cs BuildAll](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
- **점광 소켓:** [CityDreamLights.json](/Users/sy/dev/BGMaster/Assets/Art/CityDream/CityDreamLights.json), [CityDreamBuilder.cs SocketSpec](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
  - Lamp ×5: 색 (1,.70,.40), 범위 8 m, 세기 2.6, 높이 5.0 m(보도 위 4.85 m).
  - Shop ×9: 색 (1,.74,.46), 범위 6.5 m, 세기 2.0, 높이 **1.15 m**, 건물선에서 1.4 m 앞.
  - Globe ×2: 색 (1,.74,.46), 범위 4 m, 세기 1.4, 높이 2.93 m.
  - Stair ×1: 색 (1,.62,.32), 범위 4.5 m, 세기 2.4, 높이 −2.2 m(계단 안).
- **발광 재질 (URP Unlit):** Bays 1.1, Shops 1.0, Bus 1.45, Props 1.35, LampTripo 1.4, BusTripo 0.95. 김·안개·번짐 판은 가산 Unlit입니다(Halo (.85,.55,.30), Haze (.40,.32,.55), Steam (.55,.52,.60)) — [CityDreamBuilder.cs LitMaterials](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
- **카메라:** 아이소 내려다보는 각 45°, 수평 회전 30°, 렌즈 화각 22°(맞춤 24°), near 0.3, far 400, SMAA High(이 테마 카메라만) — [CityDreamBuilder.cs ApplyIso](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
- **버그 (Bloom 값이 주석에 묻힘):**
  - 해당 줄: `BloomThreshold = .7f, BloomIntensity = .8f,   // polish 2: the concept's soft glows BloomScatter = .65f, BloomTint = new Color(1f, .86f, .72f),`
  - Scatter와 Tint가 주석 안에 있어 적용되지 않습니다. 저장된 볼륨에도 `scatter: 0`, `tint: {r: 0, g: 0, b: 0, a: 0}`으로 남아 있습니다 — [CityDreamBuilder.cs](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs), [CityDreamVolume.asset](/Users/sy/dev/BGMaster/Assets/Art/CityDream/CityDreamVolume.asset)
  - URP는 scatter를 `Mathf.Lerp(0.05, 0.95, scatter)`로 바꿉니다. 그래서 0은 가장 좁은 0.05가 됩니다(의도한 .65면 0.635) — [BloomPostProcessPass.cs L100](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/Runtime/Passes/PostProcess/BloomPostProcessPass.cs)
  - 밝기가 0인 tint는 흰색으로 바뀝니다(`luma > 0 ? tint/luma : white`). 의도한 따뜻한 번짐색이 흰 번짐이 됩니다 — [UberPostProcessPass.cs L412–415](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/Runtime/Passes/PostProcess/UberPostProcessPass.cs)
  - 같은 "줄 끝 주석이 값을 지운" 실수가 PRODUCTION.md에 이미 두 번 기록되어 있습니다(2–3차 KeyDirection, 폴리싱 2 cd_textures.py) — [PRODUCTION.md](/Users/sy/dev/BGMaster/ArtSource/CityDream/PRODUCTION.md)
- **파이프라인 설정 (캡처 기준):**
  - 배치 빌드는 Standalone 기본 품질인 **PC**(QualitySettings `Standalone: 1`)를 씁니다 — [QualitySettings.asset](/Users/sy/dev/BGMaster/ProjectSettings/QualitySettings.asset)
  - [PC_RPAsset.asset](/Users/sy/dev/BGMaster/Assets/Settings/PC_RPAsset.asset): 그림자 맵 2048, **그림자 거리 50 m**, 캐스케이드 4개(나눔 0.123/0.293/0.536 → 약 6.2/14.6/26.8/50 m), 부드러운 그림자 품질 3, 점광 오브젝트당 한도 4, HDR, Color Grading LDR.
  - [PC_Renderer.asset](/Users/sy/dev/BGMaster/Assets/Settings/PC_Renderer.asset): Forward+(RenderingMode 2), **SSAO 기능 켜짐**(Intensity 0.4, Radius 0.3, DirectLightingStrength 0.25, AfterOpaque 0).
  - 게임 대응 설정 [GameMirror/UniversalRP.asset](/Users/sy/dev/BGMaster/Assets/Settings/GameMirror/UniversalRP.asset): 그림자 거리 50 m, 캐스케이드 1, 2048, 부드러운 그림자 없음, 점광 오브젝트당 한도 4. 렌더러는 Forward(RenderingMode 0)입니다 — [GameMirror/UniversalRenderer.asset](/Users/sy/dev/BGMaster/Assets/Settings/GameMirror/UniversalRenderer.asset)
  - Mobile: 그림자 1024, 캐스케이드 1, Forward, 렌더러 기능 없음 — [Mobile_RPAsset.asset](/Users/sy/dev/BGMaster/Assets/Settings/Mobile_RPAsset.asset), [Mobile_Renderer.asset](/Users/sy/dev/BGMaster/Assets/Settings/Mobile_Renderer.asset)
- **카메라 기하** (IsoFrame 계산을 Python으로 재현. 소켓을 투영하면 Unity 화면 위치와 몇 px 안에서 맞음: Globe_0 (1494,605), Lamp_1 (65,291), 증기 굴뚝 (543,914)):
  - 카메라는 보드 중심에서 **60.8 m** 떨어져 있습니다(위치 (21.9, 42.3, 37.9)).
  - 화면에 보이는 바닥의 시야 깊이는 화면 아래 끝 **50.1 m**, 가운데 59.8 m, 위 끝 **74.2 m**입니다.
  - 지하철 입구 54–57 m, 북쪽 가로등 바닥 58–69 m, 가게 점광 약 70 m.
  - 지하철 바닥 근처 축척은 **43.5 px/m**입니다.
  - 출처: [CityDreamBuilder.cs IsoFrame](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
- **해 각도:** 고도 37.8°. 바닥 N·L = **0.613**인데 밝은 띠는 0.62에서 시작하므로, 바닥 전체가 중간 띠에 있습니다(0.007 차이). 남쪽을 향한 앞면(건물 앞면, 버스 옆면)은 0.745로 밝은 띠, −X를 향한 면은 0.263으로 중간 띠, +X를 향한 면은 그늘입니다(계산값) — [CityDreamBuilder.cs](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs), [ThemeCel.shader](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeCel.shader)
- **조명 이력 (PRODUCTION.md):**
  - 초안 4차에 해 세기를 1.45 → 1.0으로 낮췄습니다(바닥을 중간 띠로 보내고 웅덩이가 보이게).
  - 폴리싱 2에서 북쪽 보도가 "하얗게 날아가" 점광을 낮췄고(가로등 4.0 → 2.6 등), 대비 14 → 4, 외곽선 4.0 → 2.6, 울타리·난간·나무 그림자를 껐습니다.
  - 2026-12-11 예산 시험에서 정점 제한은 원인이 아니라고 결론 냈습니다("형태, 칠의 밀도, 빛의 대비, 접지 그림자에서 옴").
  - 예산(폴리싱 6): 삼각형 55,864 / 80,000, GPU 정점 80,535 / 100,000, 텍스처 2048 기준 약 5 / 10장.
  - 출처: [PRODUCTION.md](/Users/sy/dev/BGMaster/ArtSource/CityDream/PRODUCTION.md)
- **원본 텍스처가 거의 평평합니다** (L* 표준편차, 1024²): T_CD_Asphalt 0.9, T_CD_Sidewalk 1.7, T_CD_Lawn 1.8, T_CD_Curb 0.8, T_CD_Stone 1.1. 보도는 3 m마다 한 번 반복하는 상자 매핑입니다 — [Textures](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Textures), [cd_scene.py L67–70](/Users/sy/dev/BGMaster/ArtSource/CityDream/Source/cd_scene.py)

### Inferences
- **`Ambient`는 쓰이지 않습니다.** Theme Cel이 SH를 읽지 않고 나머지 재질은 Unlit이라 화면에 영향이 없습니다. 폴리싱 2의 "주변광 밝게"에서 실제로 화면을 바꾼 것은 `Shade`/`ShadeFloor`입니다.
- **SSAO는 비용만 냅니다.** PC 렌더러에서 켜져 있지만 Theme Cel이 결과를 읽지 않습니다.
- **띠 경계가 아슬아슬합니다.** 해 고도가 38.3°를 넘거나 `Bands.z`가 0.613 아래로 내려가면 바닥 전체가 한꺼번에 밝은 띠로 바뀝니다. 바닥은 N·L이 한 값이라 경계가 화면을 가로지르지 않고 바닥 전체가 동시에 바뀝니다.
- **초안 4차 주석의 설명이 셰이더 동작과 다릅니다.** "세기 1.0이 바닥을 중간 띠로 내린다"고 적혀 있지만, 코드상 세기는 띠를 옮기지 않습니다. 바닥은 N·L 0.613 때문에 처음부터 중간 띠였고, 세기는 그 밝기만 낮췄습니다(당시 `Bands`가 지금과 같았다는 전제).
- **게임에서 점광 한도 위험:** GameMirror 렌더러가 Forward이고 오브젝트당 점광 한도가 4입니다. 땅이 렌더러 하나(SM_CD_Ground ×1)라면, 게임에서는 17개 소켓 중 최대 4개만 땅을 밝힙니다. BGMaster 캡처는 Forward+라 이 한도가 적용되지 않습니다.
- **외곽선 깊이 한도 위험:** Harbor Ink의 68 m 한도는 화면 위쪽 약 20 %의 바닥(시야 깊이 68–74 m)에 걸립니다. 지금은 그곳에 선이 필요한 물체가 적고, 화면 띠별 측정에서도 위쪽 선 화소가 10 %로 남아 있어 눈에 띄는 손실은 확인하지 못했습니다.

### Gaps
- 게임(dreamsquad) 실제 파이프라인 에셋은 보지 않았습니다. GameMirror가 게임과 같다는 것은 파일 이름과 메모에서 짐작한 것입니다.
- SM_CD_Ground FBX 안의 렌더러 개수는 확인하지 않았습니다(프리팹이 FBX 변형이라 YAML에 나오지 않음).

## 3. 컨셉과 Unity 캡처의 측정 차이 (전체 화면·구역별, 눈으로 본 차이)

### Takeaway
화면 전체의 평균 밝기는 같습니다(L* 37.7 vs 38.1). 아스팔트 색도 거의 같습니다(L* 32.6/32.5, b* −18.3/−18.0).
차이는 빛이 어디에 어떤 색으로 놓이느냐입니다.
- **투사·접지 그림자가 없음:** 컨셉에서는 ΔL* −12…−16이고 그늘이 더 푸르지만, Unity에는 0입니다.
- **빛 웅덩이가 작고 주황이 아님:** 컨셉 웅덩이 반경은 약 3 m(따뜻한 화소 50 % 이상, 약 140 px)인데 Unity는 1 m 미만입니다.
- **밝은 곳이 흰색으로 탁해짐:** 상위 25 % 화소의 채도 C*가 38.8 vs 28.5입니다.
- **그늘이 더 진하고 마젠타 쪽:** C* 24.2 → 30.0, 색상각 313° → 326°입니다.
- **바닥 변화 거의 없음:** 남쪽 보도 L* 표준편차가 4.6 vs 1.3입니다.
- **먼 쪽 안개 없음:** 오른쪽 위 구석이 컨셉에서는 차도보다 L* +11.6 밝은데 Unity는 +1.3입니다.

### Cited Findings
측정 방법:
- **색공간:** sRGB → CIELAB(D65).
- **밝은 쪽·어두운 쪽:** 각 구역 안 L* 상위·하위 25 %.
- **따뜻함·차가움:** 따뜻함 = Lab 색상각 15–100° & C*>8, 차가움 = 240–345° & C*>8.
- **결 측정 해상도:** 세부 결과 경계는 컨셉 원본 해상도(1672×941)에서 쟀습니다(Unity를 축소). 확대한 컨셉이 불리하지 않게 하려는 것입니다.
- **구역:** 두 그림에서 같은 내용이 오도록 상자와 다각형을 손으로 놓았습니다. 잔디는 내용이 어긋나 상자 위치가 다릅니다.

이 절의 모든 수치는 두 그림을 직접 잰 값입니다 — [concept_20261210-143214.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/concept_20261210-143214.png), [citydream_battle_16x9_20261210-175157.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/citydream_battle_16x9_20261210-175157.png)

**전체 화면 (컨셉 / Unity)**
- **밝기 분포:**
  - L* 평균 37.7 / 38.1, 표준편차 13.8 / **16.3**.
  - p5 17.4 / 18.8, p50 34.5 / 32.5, p95 65.5 / **74.0**, p95−p5 48.0 / 55.2.
- **값 띠별 화면 비율 (L*):**
  - 0–15: 3.5 / 3.4 %
  - 15–30: 20.7 / **26.5 %**
  - 30–45: **52.8** / 44.2 %
  - 45–60: 13.3 / 12.7 %
  - 60–75: 8.5 / 9.0 %
  - 75–90: 1.1 / **3.8 %**
  - 90–100: 0.0 / 0.4 %
  - 즉 Unity는 가운데 값이 줄고, 어두운 쪽과 아주 밝은 쪽이 늘었습니다.
- **밝은 쪽 (상위 25 %):** L* 57.1 / 62.5, C* **38.8 / 28.5**, a* 28.6 / 22.7, b* 7.2 / 6.8, 색상각 14° / 17°.
- **어두운 쪽 (하위 25 %):** L* 23.2 / 23.6, b* **−16.7 / −10.5**, C* **24.2 / 30.0**, 색상각 **313.5° / 325.7°**.
- **따뜻함·차가움 차이** (밝은 쪽 b* − 어두운 쪽 b*): **23.9 / 17.3**.
- **색 비율:** 따뜻한 화소 13.2 / 16.0 %, 차가운 화소 73.8 / 72.0 %. 따뜻하게 밝은 화소(b*>15 & L*>45)는 7.8 / 6.6 %입니다.
- **경계 (1672 기준):**
  - 기울기 평균 1.87 / 1.75, p99 20.1 / 20.8.
  - 센 경계(>15 L*/px) 2.20 / **2.84 %**, 약한 경계 포함(>5) **11.3** / 9.85 %.
  - 라플라시안 분산 **101 / 58.7**: 컨셉의 잔결이 1.7배입니다.
- **크기별 변화 (L* 표준편차):**
  - 잔결(σ<1.5): **3.80** / 3.33
  - 중간(1.5–6): 4.34 / 5.19
  - 굵은 결(6–24): 4.93 / 5.85
  - 큰 덩어리(σ24 블러): 8.81 / **10.74**
  - Unity는 큰 덩어리의 명암 대비가 세고, 잔결은 적습니다.
- **외곽선으로 보이는 가는 어두운 화소** (7×7 평균보다 8 이상 어둡고 5×5 열림에서 사라지는 것):
  - 비율 5.37 / **6.69 %**.
  - 그 화소들은 L* **22.2 / 26.7**, C* **22.2 / 32.6**, 색상각 342° / 318°입니다.
  - 즉 Unity 선이 더 밝고 더 진한 보라이며, 화면을 조금 더 덮습니다.
- **화면 높이 띠별 L* 표준편차 (위에서 아래로 135 px씩):**
  - 컨셉 15.0, 16.0, 13.9, 10.3, 11.1, 13.8, 12.9, 10.8
  - Unity **21.5, 19.7, 19.4**, 14.5, 12.2, 11.6, 12.1, 12.1
  - 화면 위쪽(가게 줄, 버스, 북쪽 보도)의 대비가 Unity에서 훨씬 셉니다.
- **먼 쪽 공기 원근** (오른쪽 위 구석 (1500–1920, 0–220)과 가운데 차도 비교):
  - 컨셉: 구석 L* 44.8, b* −26.2, C* 40.3, 표준편차 9.2. 가운데 차도 33.2보다 **+11.6** 밝고 더 푸릅니다.
  - Unity: 구석 L* 35.4, b* −15.5, 표준편차 15.2. 차도 34.1보다 +1.3입니다.

**구역별 (컨셉 / Unity)**

| 구역 | L* 평균 | L* 표준편차 | b* 평균 | C* 평균 | 밝은 쪽 L* / b* / C* | 어두운 쪽 L* / b* / C* | 따뜻한 화소 % | 큰 덩어리 변화 σ24 |
|---|---|---|---|---|---|---|---|---|
| 차도(칠 포함) | 33.1 / 34.1 | 3.7 / 7.2 | −18.0 / −14.9 | 28.1 / 29.3 | 36.5/−15.2/28.0 vs 39.9/−4.8/32.8 | 30.7/−19.6 vs 31.0/−19.0 | 0.1 / 3.8 | 1.16 / 1.15 (아스팔트만) |
| 아스팔트만(칠 제외) | 32.6 / 32.5 | 1.6 / 0.9 | −18.3 / −18.0 | 28.1 / 27.9 | — | — | — | — |
| 북쪽 건물·가게 앞면 | 39.7 / 39.4 | 18.9 / 21.8 | 9.1 / −0.8 | 37.5 / 39.4 | 67.0/45.3/59.4 vs 73.3/26.8/39.1 | 17.8/−9.3/21.5 vs 18.7/−27.7/38.3 | 35.7 / 34.8 | 9.50 / 12.96 |
| 북쪽 보도 | 46.1 / 51.1 | 15.2 / 19.4 | 7.9 / 0.8 | 35.1 / 29.7 | 65.9/36.7/51.4 vs 75.3/19.2/31.5 | 26.7/−7.9/23.2 vs 27.9/−18.9/27.9 | 42.9 / 45.9 | 6.66 / 10.55 |
| 버스 | 46.6 / 52.9 (p50 45.5 / 64.7) | 19.9 / 21.1 | −7.1 / −3.0 | 32.6 / 33.3 | 69.5/0.1/34.5 vs 75.7/24.0/33.4 | 20.9/−11.6/19.8 vs 26.6/−27.5/37.8 | 20.6 / 39.8 | 9.59 / 11.48 |
| 남쪽 보도 | 49.7 / 51.5 | **4.6 / 1.3** | −9.7 / −7.0 | **31.6 / 22.1** | — | — | 0.9 / 0.0 | **2.41 / 0.74** |
| 지하철 등 옆 보도 | **60.8 / 51.1** | 7.7 / 3.9 | **+12.1 / −5.7** | **38.5 / 23.1** | 71.4/36.3/49.1 vs 55.1/0.4/24.8 | 52.5/−6.9 vs 47.9/−8.5 | **49.4 / 1.4** | 5.75 / 2.66 |
| 지하철 입구 | 42.2 / 38.2 | 17.9 / 17.6 | +8.1 / −6.9 | 28.5 / 27.5 | 66.6/32.6/46.5 vs 61.4/9.0/29.3 | 20.7/−5.3/13.8 vs 17.2/−19.1/28.3 | 39.1 / 12.7 | 8.56 / 7.76 |
| 공원 잔디 | **40.5 / 25.5** | 13.9 / 7.0 | 17.1 / 21.6 | 26.2 / 28.8 (HSV S .47 / .78) | 55.8/40.7 vs 33.1/17.6 | 21.9/−6.8 vs 20.6/+13.5 | 69.2 / 85.6 | 6.06 / 3.99 |

- **남쪽 보도의 크기별 변화** (1672 기준, 잔결/중간/굵은 결/큰 덩어리): 컨셉 2.33 / 1.90 / 1.73 / 2.41, Unity 0.58 / 0.75 / 0.93 / 0.74. 모든 크기에서 컨셉이 3–4배입니다.
- **잔디:** 잔결 4.76 / 1.94, 중간 5.46 / 3.30.
- **차도 칠 면적:** 칠 화소 5.0 / **12.9 %**입니다. Unity에는 노란 겹선과 BUS ONLY가 더해졌고 흰 선이 더 밝습니다(차도 p95 35.8 / 46.5).

**투사 그림자와 접지 그림자 (같은 자리의 수직 단면, 중앙값)**
- **북쪽 보도의 가로등 그림자** (컨셉 (40,350)→(160,400) 띠):
  - 컨셉: 그림자 안 L* 40.3–40.8, 양옆 53–57이라 **ΔL* ≈ −14…−16**입니다. b*는 +19–28에서 0 근처로 떨어집니다(그늘이 차갑게 바뀜).
  - Unity 같은 자리: 단면에 어두워지는 곳이 없고(L* 64–68), 바로 차도로 넘어갑니다.
- **차도의 기둥 그림자** (지하철 북서쪽, 컨셉 (1221,550)→(1327,625)):
  - 컨셉: 그림자 L* 25.2, 주변 37–39라 **ΔL* ≈ −12**입니다. b*는 −22.7 vs −5…−9로 그늘이 더 푸릅니다. 등 쪽 주변 차도는 빛이 번져 b* −5…−9로 따뜻해져 있습니다.
  - Unity: L* 32.5–33.2, b* −17.6…−18.4로 평평합니다. 그림자도, 빛 번짐도 없습니다.
- **버스 밑 차도** (버스 아래 치마 끝에서 아래로 2–50 px, 열마다 찾은 경계):
  - 컨셉: L* 2 px 6.9, 4–8 px 15–17, 10 px 19.6, 14–18 px 26–27, 30–50 px 30. 약 0.25–0.4 m 폭의 **접지 그림자가 ΔL* −10…−15**입니다.
  - Unity: 모든 거리에서 32.6–33.8로 평평합니다.
- **이전 캡처와 비교:** 초안(150852)과 폴리싱 1(161905)에서는 투사 그림자가 화면 **아래 약 25–30 % 띠에만** 있었습니다(남쪽 건물·나무 덩어리 그림자, 울타리 가시 그림자). 그보다 위의 물체(신호 기둥, 버스, 가로등, 가게)는 그림자가 없었습니다. 지금 캡처에는 그 띠 안의 그림자 물체가 NoShadow로 바뀌어 투사 그림자가 보이지 않습니다. 그림자를 끄지 않은 원뿔과 증기 굴뚝(시야 깊이 52.7 m, 프리팹에 CastShadows 끔 없음)도 그림자가 보이지 않습니다 — [citydream_battle_16x9_20261210-150852.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/citydream_battle_16x9_20261210-150852.png), [citydream_battle_16x9_20261210-161905.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/citydream_battle_16x9_20261210-161905.png), [Prefabs](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Prefabs)

**빛 웅덩이의 크기와 감쇠**
- **오른쪽 지하철 등 아래 바닥점** (컨셉 (1492,705), Unity (1500,700); 오른쪽과 오른쪽 위 부채꼴 −60…+20°, 43.5 px/m):

  | 거리 | 컨셉 따뜻한 화소 | 컨셉 b* | 컨셉 L* | Unity 따뜻한 화소 | Unity b* | Unity L* |
  |---|---|---|---|---|---|---|
  | 20 px | 100 % | +49 | 76 | 19.5 % | +3.7 | 61 |
  | 40 px | 100 % | +47 | 76 | 0 % | +0.4 | 57.5 |
  | 80 px (1.8 m) | 100 % | +34 | 70 | 0 % | −7.3 | 50 |
  | 100 px | 98 % | +25 | 63 | — | — | 45.6 |
  | 120 px (2.8 m) | 93 % | +17 | 58 | — | — | — |
  | 140 px | 68 % | +7 | 49 | — | — | — |
  | 160 px | 24 % | — | 52 | — | — | — |
  | 200 px | 3 % | — | 49 | — | — | — |

  - Unity에서 200–220 px의 따뜻한 화소 13–23 %는 모퉁이 노란 점자블록입니다(빛 아님).
- **등 둘레 부채꼴** (같은 등의 화면 위치 중심, ±40°):
  - 컨셉: 따뜻한 화소 100 %가 80 px까지 유지되고, 120 px 47 %, 160 px 16 %입니다.
  - Unity: 20 px 36 %, 40 px 4 %입니다.
- **발광체 둘레 번짐** (L*≥80 & b*≥20 화소에서 바깥으로):
  - 컨셉: b*가 1 px 54.5 → 16 px 9.0 → 32 px 0.1로 떨어집니다. 약 30 px까지 따뜻함이 번집니다.
  - Unity: b*가 1 px 23.8 → 8 px 0.4입니다. 약 8 px까지입니다.
  - 주의: 이 기준에 드는 발광체 면적이 0.25 % / 1.45 %로 달라 단순 비교에는 한계가 있습니다.
- **Theme Cel 공식으로 계산한 웅덩이** (더해지는 빛 ÷ 바탕(알베도×Mid) 비율 R/G/B; 소켓 값과 공용 곡선 그대로; [ThemeStyle.hlsl](/Users/sy/dev/BGMaster/Assets/Art/Themes/ThemeContent/Shaders/ThemeStyle.hlsl), [RealtimeLights.hlsl](/Users/sy/dev/BGMaster/Library/PackageCache/com.unity.render-pipelines.universal@66a8e36658da/ShaderLibrary/RealtimeLights.hlsl)):
  - **Globe (2.78 m 높이):** 바로 아래 0.46 / 0.31 / 0.08, 1.5 m 0.23 / 0.15 / 0.04, 2.5 m 0.02, 3 m 0. 가운데에서 빨강이 46 % 더해지는 정도이고, 1.5 m에서 절반이 됩니다. 측정된 Unity의 L* +12, b* +11(가운데)과 맞습니다.
  - **Lamp (4.85 m 높이):** 바로 아래 0.39 / 0.23 / 0.05, 3 m 0.19, 5 m 0.04. 넓지만 약합니다.
  - **Shop (1 m 높이, 1.4 m 앞):** 0 m **2.85 / 1.90 / 0.48**, 1 m 2.21 / 1.47 / 0.38, 2 m 1.04 / 0.69 / 0.18, 3 m 0.48. 앞면 가까이에서 바탕의 2–3배가 더해져 채널이 넘칩니다.

**눈으로 본 차이** (같은 자리 잘라 비교; [concept_20261210-143214.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/concept_20261210-143214.png), [citydream_battle_16x9_20261210-175157.png](/Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/citydream_battle_16x9_20261210-175157.png))
- **빛:** 컨셉은 가게 창과 등에서 주황빛이 보도로 크게 번집니다. 북쪽 보도 전체, 지하철 둘레, 등 쪽 차도 가장자리까지 부드럽게 옅어집니다. Unity는 북쪽 보도가 분홍빛 흰색으로 날아갔고, 지하철 둘레 보도는 차가운 회보라 그대로입니다. 등 위에는 분홍 번짐 판 얼룩만 있습니다.
- **그림자:** 컨셉에는 낮은 해의 긴 그림자가 왼쪽 위로 뻗습니다(가로등, 소화전, 신호 기둥, 지하철 난간, 말뚝). 그림자는 차가운 보라입니다. 버스 밑에는 짙은 접지 그림자가 있습니다. Unity에는 투사 그림자도 접지 그림자도 없습니다. 원뿔, 굴뚝, 가로등, 버스가 바닥에서 떠 보입니다.
- **면의 칠:** 컨셉 보도와 잔디에는 붓 얼룩, 판석마다 다른 색, 빛 쪽으로 밝아지는 그라데이션이 있습니다. Unity 보도는 한 색 위에 판석 격자선만 있고, 잔디는 균일한 진한 올리브입니다.
- **밝은 색:** 컨셉 버스는 연보라빛 흰색 몸체에 뜨거운 주황 차내입니다. Unity 버스는 해를 받은 크림색 몸체에 복숭아색 차내입니다. 컨셉의 흰색은 차갑고, 따뜻한 것은 발광체뿐입니다. Unity에서는 해가 남쪽 앞면을 따뜻하게 칠합니다.
- **외곽선:** 컨셉은 갈보라빛 가는 선이 그림처럼 굵기가 달라지고, 작은 디테일에는 얇습니다. Unity는 같은 굵기의 진한 보라 선이 모든 실루엣과 꺾임에 붙습니다(쇠 난간, 울타리 살, 버스 창틀).
- **먼 쪽:** 컨셉 오른쪽 위는 밝은 보라 안개로 대비가 낮아집니다. Unity는 끝까지 같은 대비의 횡단보도 줄무늬입니다.
- **구도:** Unity는 컨셉과 다른 요소가 있습니다(노란 중앙 겹선, BUS ONLY 두 곳, 왼쪽 아래 차도의 증기 굴뚝과 원뿔(컨셉에서는 교차로 위쪽), 보라 상자 같은 정류장 쉼터). 남쪽 보도가 더 넓고 울타리 위치도 다르며, 나무는 노란 연두입니다. 화면 맨 아래 띠의 b*가 +3.9 / 컨셉 −14.9로 따뜻함과 차가움이 뒤집혔는데, 주로 나무 색 때문입니다(사용자가 나무·작은 소품은 문제가 아니라고 함).

### Inferences
- 평균값과 아스팔트 색은 이미 맞았습니다(폴리싱 3에서 컨셉 측정값에 맞춤). 그래서 "전체를 더 밝게·어둡게, 더 보라·덜 보라" 같은 전역 조정으로는 차이가 줄지 않습니다. 차이는 값과 색이 화면 어디에 놓이느냐(빛 웅덩이, 그림자, 먼 쪽 안개, 면 안의 변화)에 있습니다.
- Unity의 값 분포가 양 끝으로 벌어진 것(p95 +8.6, 15–30 띠 +5.8 %p, 75–100 띠 +3.1 %p)은 네 가지가 겹친 결과입니다.
  - 앞면 가까운 가게 점광이 북쪽 보도를 흰색으로 날림
  - 해를 받은 흰 버스와 차양
  - 더 밝아진 노면 칠
  - 진한 그늘색과 진한 보라 외곽선
- 컨셉의 "빛 = 주황, 그늘 = 푸른 보라" 구분(밝은 쪽 C* 38.8, 따뜻함·차가움 차이 23.9)이 Unity에서 약해진 것은 두 방향에서 옵니다. 밝은 쪽은 더하기 빛이 넘쳐 흰색이 되고, 어두운 쪽은 마젠타 쪽으로 진해졌습니다.

### Gaps
- **위치 어긋남:** 컨셉은 그림이라 위치가 Unity와 몇십 px 어긋납니다. 특히 남쪽 보도의 폭과 나무 경계가 다르고, 잔디 상자는 위치가 다릅니다(컨셉 상자가 등 빛에 더 가까움). 그래서 잔디 수치는 참고용입니다.
- **확인하지 못한 것:** 후처리를 끈 Unity 캡처(`_nopost`)와 외곽선을 끈 캡처(`_noink`)가 CityDream에는 없습니다(공용 빌더의 `-festivalDiagnostics`에만 있음). 그래서 후처리와 외곽선이 각각 차이에 얼마나 기여하는지는 측정으로 떼어 보지 못했습니다.
- **분리 방법의 한계:** 밝은 쪽·어두운 쪽을 사분위로 나누면 재질 자체의 밝기와 빛이 섞입니다. 흰 버스나 칠은 "밝은 쪽"으로 들어갑니다.

## 4. 각 차이의 원인 배정, 그리고 지금 값으로 닫히는 것과 기능이 없어 못 닫는 것

### Takeaway
가장 큰 세 차이(그림자 없음, 바닥의 빛 웅덩이·그라데이션 없음, 먼 쪽 안개 없음)는 원인이 각각 다릅니다.
- **그림자 없음:** 파이프라인 그림자 거리(공용 설정)
- **빛 웅덩이·그라데이션 없음:** 셰이더 구조(더하기 점광, 평면엔 한 값인 띠 조명, AO·안개 없음)와 거의 평평한 텍스처
- **먼 쪽 안개 없음:** 셰이더와 장면에 안개 기능이 없음

테마 안의 값(빌더 숫자, 소켓, 볼륨)으로 고칠 수 있는 것은 Bloom 버그, 웅덩이 세기·색, 흰 날림, 그늘·외곽선 색, 톤매핑입니다. 그림자 범위, AO·안개·대체형 웅덩이·그라데이션은 공용 설정이나 공용 셰이더를 바꾸거나(사용자 결정), 아니면 텍스처에 미리 칠해야 합니다.

### Cited Findings
- **프로젝트 규칙** (진단에 제약으로 적어 둠):
  - 재질은 공용 Theme Cel 셰이더 하나입니다. 공유 자산(`fest_kit`, 공용 Unity 빌더, 셰이더)은 사용자가 정합니다 — [CLAUDE.md §2–3](/Users/sy/dev/BGMaster/CLAUDE.md)
  - 테마 안의 값(CityDreamBuilder 숫자, 볼륨, 빛)은 이 테마 안에서 바꿀 수 있습니다. CityDream은 "현재 파이프라인이나 지침은 건드리지 말고"로 시작한 테마입니다 — [PRODUCTION.md](/Users/sy/dev/BGMaster/ArtSource/CityDream/PRODUCTION.md), [CityDreamBuilder.cs 머리 주석](/Users/sy/dev/BGMaster/Assets/Art/CityDream/Editor/CityDreamBuilder.cs)
  - 모바일 예산은 삼각형 8만, GPU 정점 10만, 텍스처 2048² 기준 10장 이하입니다. 텍스처는 에셋마다 최대 2k입니다 — [CLAUDE.md §2](/Users/sy/dev/BGMaster/CLAUDE.md)
  - 지금 CityDream은 55,864 / 80,535 / 약 5장입니다 — [PRODUCTION.md](/Users/sy/dev/BGMaster/ArtSource/CityDream/PRODUCTION.md)
  - 스타일 가이드는 두 톤 셀(그라데이션 명암 금지)이고, AO와 모서리 명암은 텍스처에 칠합니다 — [style-guide.md](/Users/sy/dev/BGMaster/.agents/skills/blender-director/references/style/style-guide.md)
- **차이 → 원인 → 닫는 길** (측정은 3장, 설정 근거는 1·2장):

| # | 측정된 차이 | 갈래 | 지금 설정의 원인 | 지금 값(테마 안)으로 닫힘? | 없는 기능·공용 결정이 필요한 것 |
|---|---|---|---|---|---|
| 1 | 투사 그림자 0(컨셉 ΔL* −12…−16, 그늘 b* 더 푸름) | 그림자 | 보이는 바닥이 시야 깊이 50–74 m인데 그림자 거리 50 m(PC_RPAsset, GameMirror 모두). 캐스케이드 4개 중 앞 3개(0–26.8 m)는 빈 공중을 덮음. Theme Cel은 범위 밖을 "그림자 없음"으로 처리. 폴리싱 2에서 울타리·난간·나무 그림자를 끔 | 일부: NoShadow 목록을 되돌리는 것은 테마 안 일. 다만 50 m 너머라 효과가 거의 없음 | 그림자 거리 약 80–90 m 이상(공용 파이프라인 에셋, 게임 쪽 에셋은 게임 소유). 게임은 캐스케이드 1개·2048이라 넓히면 텍셀이 성겨짐 |
| 2 | 접지 그림자 0(버스 밑 ΔL* −10…−15, 0.25–0.4 m) | 그림자/AO | Theme Cel이 SSAO를 읽지 않음(PC 렌더러의 SSAO는 쓰이지 않음). 정점색에 AO 칸 없음. 텍스처에도 칠하지 않음 | 텍스처: 버스 밑·프랍 둘레의 어두움을 땅 텍스처나 바닥 판에 칠하면 가능(테마 안) | SSAO 샘플이나 AO 입력(공용 셰이더) |
| 3 | 빛 웅덩이 반경 약 3 m vs 1 m 미만, 웅덩이 b* +49 vs +4 | 빛/셰이더 | 더하기 웅덩이가 밝은 연보라 중간 띠 위에 얹힘. Globe 범위 4 m·세기 1.4 → 가운데 R +46 %에 1.5 m에서 절반. 공용 곡선(이득 .85, 비율 3.35). 폴리싱 2에서 점광을 낮춤 | 대부분: Globe·Lamp의 범위·세기, `LanternGain`, `PoolMerge`, 바탕을 어둡게(`KeyIntensity`<1이면 중간·밝은 띠가 그늘 쪽으로 내려감, 점광은 그대로) 또는 `Mid`를 더 푸르고 어둡게. 바닥에 놓는 가산 Unlit 빛 판(Halo와 같은 방식) | 웅덩이가 주변색을 "대체"하는 방식, 빛별 감쇠 모양(공용 셰이더) |
| 4 | 북쪽 보도 흰 날림(p95 81.7 vs 70.5, 밝은 쪽 C* 31.5 vs 51.4) | 빛/후처리 | Shop 점광이 1.15 m 높이·1.4 m 앞이라 앞면 가까이 2–3배가 더해짐 → 채널 넘침. `Tonemapping None` + LDR 색보정이라 1을 넘는 값이 잘림 | 예: Shop 세기를 따로 낮추거나 소켓을 높이고 멀리(소켓 JSON은 테마 안). Tonemapping Neutral/ACES로 밝은 쪽을 굴림 | — |
| 5 | 번짐이 좁고 흼(따뜻함 약 30 px vs 8 px) | 후처리 | Bloom Scatter 0(→0.05)·Tint 검정(→흰색): 줄 끝 주석에 묻힌 값 | 예: 의도한 `BloomScatter .65`, `BloomTint (1,.86,.72)`를 주석 밖으로(발견 후 수정 대상 버그) | — |
| 6 | 그늘이 마젠타로 진함(색상각 326° vs 313°, C* 30.0 vs 24.2). 따뜻함·차가움 차이 17.3 vs 23.9 | 셰이더 값/후처리 | `Shade (.50,.42,.70)`(선형 .214,.147,.448), `Saturation 1.05`, Split Toning 그림자 (.38,.32,.64), 외곽선 (.18,.11,.26) | 예: `Shade`·`ShadeFloor`를 덜 진하고 더 푸르게, Split Toning, 외곽선 색 | 빛별·높이별 그늘색 |
| 7 | 밝은 면이 크림색(버스 밝은 쪽 b* +24 vs 0) | 빛 | 남쪽 앞면 N·L .745 → 밝은 띠 × keyTint(키 색 선형 1, .749, .539). Split Toning 밝은 쪽 (.56,.48,.42) | 예: `KeyColor`를 덜 주황으로, `Sun` 색조, Split Toning. 또는 해를 낮춰 앞면도 중간 띠로 | — |
| 8 | 바닥 면의 변화가 거의 없음(남쪽 보도 표준편차 1.3 vs 4.6, 모든 크기에서 3–4배 차이) | 텍스처 + 셰이더 구조 | 원본 텍스처 L* 표준편차 0.9–1.8(1024, 3 m 반복). 평면 + 방향광 = 한 띠 값. 그라데이션·AO 기능 없음 | 텍스처: 테마 안에서 다시 칠하기. 예산 여유(약 5/10장)로 바닥 전체용 고유 UV 2048 한 장이면 화면 밀도(약 43 px/m)와 비슷한 텍셀 밀도 | 월드 공간 큰 얼룩·높이 그라데이션(공용 셰이더) |
| 9 | 먼 쪽 안개 없음(구석 +1.3 vs +11.6 L*, 푸름 −15.5 vs −26.2) | 셰이더/장면 | `fog = false`, Theme Cel에 안개 없음. 안개 판(Haze ×4)뿐 | 일부: Haze 판 위치·색·크기(테마 안) | 거리·높이 안개(공용 셰이더) |
| 10 | 외곽선이 밝고 진한 보라에 같은 굵기(선 L* 26.7 vs 22.2, C* 32.6 vs 22.2, 덮는 면적 6.7 vs 5.4 %) | 후처리(외곽선) | Harbor Ink `_Ink (.18,.11,.26)`, 굵기 2.6, 꺾임 .85, 알파 .88 섞임 | 예: 색을 더 어둡고 덜 진하게, 꺾임선 약하게 | 굵기 변화·손떨림(공용 외곽선 셰이더) |
| 11 | 잔결 부족(라플라시안 분산 59 vs 101) | 텍스처 | 1024 상한(공용 빌더의 추가 재질), 붓결이 약한 Codex 텍스처 | 텍스처(테마 안). 상한 2048은 CityDream이 Bays·Shops에 이미 하듯 테마에서 다시 설정 가능 | — |
| 12 | 차도 칠 면적 12.9 vs 5.0 %, 노란 겹선, BUS ONLY, 굴뚝·원뿔 위치, 남쪽 보도 폭, 나무 색 | 구도 | 폴리싱 4–6의 사실성 요청(양차선, BUS ONLY 등) | 사용자 결정(배치·디자인) | — |

### Inferences
- **확인용 다음 단계 1 — 그림자:** 그림자 거리 원인은 기하 계산(바닥 50–74 m)과 이전 캡처(아래 띠에만 그림자)로 강하게 뒷받침됩니다. 다만 Frame Debugger나 시험 빌드로는 확인하지 않았습니다. 그림자 거리를 약 90 m로 올린 시험 캡처 한 장이면 확정됩니다. 원뿔과 굴뚝(52.7 m)에 그림자가 없는 것은, 마지막 캐스케이드 구 경계 밖이거나, 먼 캐스케이드의 텍셀 크기 + 부드러운 필터 + `ShadowStep` 0.45–0.55 자르기로 작은 그림자가 지워졌을 가능성이 있습니다.
- **확인용 다음 단계 2 — 빛 웅덩이:** 측정상 가장 큰 색 차이는 "빛 웅덩이"입니다(따뜻한 화소 49 % vs 1 %, 지하철 등 옆). 지금 값만으로 가장 많이 좁힐 수 있는 순서는 다음과 같습니다(추정).
  1. Bloom 버그 수정
  2. Shop과 Globe·Lamp의 세기·범위를 따로 맞춤(앞면 가까운 Shop은 낮게, 바닥을 넓게 비춰야 하는 Globe·Lamp는 범위를 넓게)
  3. Tonemapping을 켜서 흰 날림을 억제
  4. 바탕(`Mid` 또는 `KeyIntensity`)을 어둡게 해 웅덩이가 주황으로 읽히게 함

  다만 더하기 방식이라 컨셉처럼 진한 주황(C* 49–59)까지는 셰이더를 바꾸지 않으면 어렵다고 봅니다.
- **빛 판으로 웅덩이 흉내:** 바닥에 놓는 가산 Unlit 빛 판(이미 Halo·Haze·Steam에 쓰는 방식)은 공용 셰이더를 건드리지 않고 컨셉식 웅덩이 모양과 감쇠를 그대로 흉내 낼 수 있습니다. 다만 CLAUDE.md의 "재질은 Theme Cel 하나" 규칙과 어떻게 맞출지는 판단이 필요합니다. 지금도 발광 유리와 번짐 판은 URP Unlit입니다.
- **고유 UV 바닥 텍스처:** 바닥이 한 띠 값인 구조라 컨셉의 바닥 그라데이션, 구석 어두움, 등 아래 따뜻함은 텍스처가 맡아야 스타일 가이드("틈과 아래쪽은 어둡게 텍스처에 미리 칠")와도 맞습니다. 반복 타일(3 m)로는 큰 그라데이션을 넣을 수 없으므로, 보이는 바닥 약 47 m를 덮는 고유 UV 2048 한 장이 예산 안의 길입니다(43–44 텍셀/m, 화면 축척 43.5 px/m와 비슷). 컨셉의 빛 웅덩이와 접지 그림자를 직접 칠할 수 있습니다. 대신 등장 연출에서 움직이는 버스 밑 그림자는 따로 처리해야 합니다.
- **놓쳐 온 원인:** 폴리싱마다 "점광을 낮춤"과 "점광을 올림"이 오간 것은 한 가지 원인 때문으로 보입니다. Shop만 1 m 높이라 역제곱 감쇠로 앞면에서 넘치고, 높은 Globe·Lamp는 약했습니다. 빛 종류별로 따로 맞추지 않으면 두 문제가 번갈아 나타납니다.

### Gaps
- 공용 셰이더 변경(대체형 웅덩이, AO 입력, 안개, 그라데이션)의 비용과 모바일 성능은 측정하지 않았습니다.
- 그림자 거리를 넓혔을 때 게임 설정(캐스케이드 1개·2048, 부드러운 그림자 없음)에서 기둥처럼 얇은 그림자가 남는지는 시험하지 않았습니다.
- Tonemapping 모드별(Neutral/ACES) 색 변화와 Split Toning의 실제 기여량은 후처리 없는 캡처가 없어 떼어 재지 못했습니다.
- 계산 스크립트는 세션 스크래치 폴더에만 있습니다(`/private/tmp/claude-501/s/213896544547/scratchpad/measure.py`, `camcalc.py`). 재부팅 등으로 지워질 수 있지만, 방법은 이 노트에 다 적었습니다.
