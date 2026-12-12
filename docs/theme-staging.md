# 테마 연출 구조 (2판, 2026-12-03)

BGMaster에서 만든 맵(테마)의 모든 콘텐츠를 게임(dreamsquad)으로 내보내고, 게임은 그대로 임포트한다.
연출은 공통 틀 하나와 맵별 데이터로 나눈다. 맵마다 코드를 만들지 않는다.

## 사용자 결정

- "배경 제작에 구현된 타임라인등 연출기능을 구조화하고 구조화된 틀안에서 각 배경들이 자신들의 테마에 맞게
  타임라인 기능을 통해 구현한다. 이때 메인프로젝트에 전달할때 이에대한 기반과 맵 타임라인 관련 내용을 모두
  담아서 보내야한다" (2026-12-03)
- "조율 세션 제안 설계를 격리 에이전트에게 검토시키고 문제없으면 확정해" (2026-12-03)
  - 검토 판정은 "수정 후 승인"이었다. 아래가 수정을 반영한 판이다.
- 게임은 URP Universal(3D) 렌더러로 바뀌었다(dreamsquad `92912610`, 2026-12-07). 사용자 결정(2026-12-07):
  - "더이상 urp2d에서 잘보이기 위한 내용이 없어야함". 2D 렌더러를 위해 넣은 것(가짜 해, 높이맵 바닥 그림자, `Far` 셰이더, 재질 속 대비, `Universal2D` 패스, 이름의 "2D")을 모두 걷어낸다.
  - 해, 그림자, 후처리는 테마가 가진다. 테마 프리팹에 Directional Light와 Volume을 넣고, 셰이더는 URP의 해와 실시간 그림자를 쓴다.
  - BGMaster만 먼저 바꾸고, 게임이 맞출 때까지 보내지 않는다("2로하고"). 외곽선 껍질은 남긴다("외곽선 남겨").

## 세 층

| 층 | 내용 | 소유 |
|---|---|---|
| 게임 계약 | 카운트다운 시각을 테마에 넘기는 연결 | dreamsquad |
| 테마 플랫폼 | 공통 런타임과 공용 셰이더 | 원본은 BGMaster 하나. dreamsquad는 해시 고정 사본 |
| 맵 콘텐츠 | 메시, 텍스처, 재질, 프리팹, Timeline(.playable), 설정값. 코드는 없다 | BGMaster |

### 테마 플랫폼 (`Somnia.Features.Map.ThemeContent`)

- **asmdef 하나:** Unity와 `Unity.Timeline`만 참조한다. 게임 코드를 참조하지 않으므로 BGMaster에서도 컴파일된다.
- **위치(2026-12-03 사용자 결정):** dreamsquad `Assets/_Project/Runtime/Features/Map/Theme/ThemeContent/`(Runtime + 셰이더).
  - 테마는 `Theme/<키>/`(그림, 재질, Timeline, `<키>.prefab`, THEME_MANIFEST)에 둔다. `Themes/` 폴더는 없다.
  - BGMaster 도구가 아는 게임 경로는 `Tools/ThemeExport/game_layout.json` 하나다.
  - BGMaster에서는 같은 파일, 같은 `.meta` GUID로 둔다.
  - 원본은 BGMaster에 둔다. dreamsquad는 해시를 고정한 사본을 동기화 스크립트로만 바꾼다(ProjectileMotion 방식).
  - 패키지로 옮기는 일은 나중에 승인을 받아 한다.
- **`MapTheme`(테마 루트):** 같은 파일·GUID·네임스페이스로 이 asmdef에 옮긴다.
  - 그래야 BGMaster가 게임용 프리팹을 직접 완성하고 검사할 수 있다. GUID를 YAML에 직접 적어 넣는 방식은 쓰지 않는다.
  - `SetBoardWideSpawnSceneryVisible`은 public으로 바꾼다.
  - 7개 테마 프리팹을 다시 저장한다.
  - `MapBillboard`도 같은 방식으로 옮길 예정이다.
- **`ThemeStage`:** 테마 루트의 형제 컴포넌트이고, 없어도 된다. 등장 Timeline 하나와 반복 Timeline(없어도 됨)을 가진다.
  - `SetCountdownRemaining(double seconds)`: 전투 시작까지 남은 시간을 받는다. t = 길이 − 남은 시간.
    - 남은 시간이 길이보다 길면 첫 프레임에서 기다린다. 0 이하이면 끝 상태가 된다.
    - 같은 값을 여러 번 불러도 되고, 0.15초 넘게 어긋날 때만 시점을 다시 맞춘다. 시간 배속(timeScale)의 영향을 받지 않는다.
  - `CompleteEntrance()`: 디렉터를 멈춘다. 저장 상태가 끝 상태라 매 프레임 비용이 없다. 끝난 뒤 Hold로 붙잡아 두지 않는다.
  - 길이는 Timeline 길이를 따른다. 기본 5초.
- **`ThemeMotion`:** 셰이더로 못 하는 반복 움직임만 맡는다(회전, 흔들기, 미끄러지기, 깜빡임, 지나가기 등).
  - 동작 종류는 정해 둔다. 새 종류는 플랫폼 버전이 올라갈 때만 늘어난다.
  - 등장 Timeline이 움직이는 오브젝트와 같은 Transform에 붙이지 않는다. 위의 앵커에 붙인다.
- **공용 셰이더:** `Theme Cel`과 `Theme Unlit`. BGMaster 장면과 게임이 같은 `Theme Cel`을 쓴다. 원본은 하나다.
  - 해는 테마 프리팹의 Directional Light다. 가장 밝은 것이 메인 라이트가 되어 띠와 실시간 그림자를 만든다. 맵에는 자기 라이트가 없다.
  - 그림자 바이어스는 테마의 해가 직접 가진다(`ThemeStageKit.Sun`). 게임 파이프라인 값을 따르지 않는다.
  - 후처리는 테마 프리팹의 전역 Volume이다. 프로필은 테마의 `Game/` 안에 있다. BGMaster 장면이 그려지는 그대로, BGMaster 파이프라인 후처리(톤매핑, 블룸, 비네트) 위에 장면 Volume을 얹어 만든다(`ThemeStageKit.PostFrom`).
  - 보조광과 점광도 장면에 있는 그대로 테마 프리팹에 넣는다(사용자 2026-12-07 "ㄱㄱ"). BGMaster 장면의 등장 연출에만 쓰는 라이트(하늘섬의 다리 착지 빛)는 넣지 않는다. 게임용 등장은 따로 만든다.
  - 외곽선 껍질은 깊이 프라이밍이 꺼져 있어야 보인다(켜면 불투명 단계가 깊이 같음 검사로 바뀌어 껍질이 사라진다). 게임 렌더러는 지금 꺼져 있다.
  - 게임용으로 더한 것은 기본값이 꺼짐이다. 떠다님(`_Bob`, `_LoopAfterEntrance`)과 외곽선 껍질(`_InkWidth`, `_InkColor`)이다. 그래서 BGMaster 장면은 전과 같다.
  - 반복 움직임(흔들림, 떠다님, 맥동)은 셰이더가 우선 맡는다.
  - 떠다님의 위상은 정점 데이터에서 얻는다. 지금은 위치에서 얻어서, 움직이는 물체가 떨린다.
  - "등장이 끝난 뒤 시작"은 전역 값 `_ThemeStageSettledTime`으로 맞춘다.
- **`ThemeContentRules`:** 런타임에서도 쓸 수 있는 검사 하나. BGMaster 내보내기와 dreamsquad 등록 검사가 같은 코드를 쓴다.
  - 디렉터는 테마 루트 아래에 있고, 모든 바인딩이 프리팹 안에서 풀린다.
  - `playOnAwake`는 꺼져 있다.
  - 테마 루트에는 Animator를 두지 않는다. 루트 Transform은 게임 소유다.
  - 빌보드 루트와 그 조상은 회전시키지 않는다.
  - `Theme Cel`을 쓰는 테마는 Directional Light(해)를 가져야 한다. 그림자를 드리우는 Directional Light가 둘 이상이면 경고한다(메인 라이트 것만 그려진다). 보조광은 그림자 없이 둔다.
  - 외곽선이 없는데(`_InkWidth` 0) 외곽선 단계(`SRPDefaultUnlit`)가 켜진 재질은 경고한다. 렌더러마다 빈 그리기가 하나 더 생긴다.
  - Cinemachine·Audio·Signal 트랙과 UnityEvent는 두지 않는다. 카메라는 게임이, 소리는 Core.Audio가 맡는다.
  - 파티클 Control 트랙은 시점 이동 비용을 계산해 둔다.
  - Timeline의 마지막 프레임이 저장 상태와 같아야 한다.

### 게임 계약 (dreamsquad, 조율 세션이 만든다)

- **연결 위치:**
  - 연출 상태는 `MapVisualSession`이 가진다. `Candidate.Activate()` 뒤에 적용하고, 맵을 다시 게시하거나 되돌릴 때마다 다시 적용한다.
  - 호출하는 쪽은 `ServerGameplayMapCoordinator`(App/Orchestration, ITickable)다. 서버 시계로 남은 시간을 넘긴다.
- **고정 그림자(2D 렌더러 시절, 걷어낼 것):** `MapGroundShadowMap`은 생성할 때(저장 자세) 그림자 드리우는 물체들의 행렬과 범위를 기억한다. 테마가 실시간 그림자를 가지면 필요 없다.
  - GPU 컨텍스트를 잃어 다시 그릴 때 연출 중간 자세가 구워지지 않게 하기 위해서다.
- **Timeline 사용 승인:** `docs/dependencies.md`에 "맵 테마 연출에 한해 승인"으로 기록한다. 이 승인이 나야 Timeline 에셋을 들여온다.
- **검사:**
  - EditMode: 시간 계산, 같은 값을 여러 번 부를 때의 동작.
  - PlayMode: Addressables로 띄워도 바인딩이 유지되는지.
  - 채움 검사: t=0과 연출 중간에서.
  - 실기기 성능 측정.

### 맵 콘텐츠 (BGMaster)

- **재질 (2026-12-12 사용자: 게임은 장면 그대로):** 게임에 가는 재질은 장면 재질 그대로다(셰이더·키워드·큐·패스·값). 기본은 공용 `Theme Cel`이고, 테마는 맵 분위기에 맞는 자체 셰이더·조명을 가질 수 있다. 셰이더는 게임에 있어야 한다: 공용 셰이더(`Theme Cel`, `Theme Unlit`)와 URP 패키지 셰이더는 지금 가고, 테마 고유 셰이더는 보내는 길이 아직 없다(`reports/테마 내보내기 원칙 복원 개선안.md` 4.4). 게임용 빌드는 공용 `ThemeGameBuild`(`Assets/Art/Themes/Editor/`)로 장면을 옮긴다. 남은 예외는 이전 테마의 외곽선 하나다(`theme-deploy` 확인 1).
- **연출을 만들 카메라:** 카운트다운 동안 실제로 켜져 있는 샷 기준으로 만든다.
  - 일반전의 카운트다운은 배치 샷이다(map_005는 위에서 보는 90°). 전투 샷(55°)으로는 시작할 때 넘어간다.
  - 두 샷 모두에서 읽히게 만들고, 미리보기도 맵의 실제 샷으로 본다.
- **BGMaster 미리보기:** 게임의 URP 설정 사본(`Assets/Settings/GameMirror`, `Tools/ThemeExport/mirror_game_render.py`)으로, 후처리를 켜고 맵 카메라 샷으로 찍는다(`ThemeStageKit.GameRendering`).
  - BGMaster 장면의 설정(Forward+, SSAO, 그림자 4단, 파이프라인 후처리)은 게임에 없다. 필요한 것은 게임과 같게 맞추는 것이 원칙이고(사용자 2026-12-12), 기기 측정 뒤 맞춘다. 그때까지 남은 차이는 `theme-deploy` 단계 2에 있다.
  - 그림자 거리는 테마 값이다. 아이소 테마는 구도 파일에서 계산한 값을 장면 카메라에 두고(`ThemeShadowDistance`), 게임 캡처가 같은 값을 쓴다. 게임 맵툴은 이 값(THEME_MANIFEST `shadowDistance`)과 구도 샷을 맵의 기본값으로 받고, 허용 범위 안에서 조정할 수 있으며, 다르면 표시한다(2026-12-12).
- **저장과 내보내기:**
  - 프리팹은 등장이 끝난 상태로 저장한다.
  - 프리팹, .playable, 에셋은 항상 함께 내보낸다. 트랙을 지우고 다시 만들면 fileID가 바뀌어 바인딩이 끊기기 때문이다.
  - 내보낼 때 `ThemeContentRules`와 GUID 검사를 통과해야 한다.
  - 필요한 플랫폼 버전을 맵마다 적는다.

## 순서

1. dreamsquad: Timeline 승인 기록(사용자). `MapTheme`를 플랫폼 asmdef로 옮김. 게임 계약과 그림자 수정(조율 세션).
2. BGMaster: 플랫폼 원본(`ThemeStage`, `ThemeMotion`, `ThemeContentRules`, 셰이더 통합), 제작·캡처·내보내기 도구, 맵 미리보기.
3. 하늘섬 하나로 끝까지 통과시킨다. BGMaster에서 만들고 내보내면 게임이 그대로 임포트하고, 카운트다운 때 다리 돌판이 날아와야 한다.
4. 나머지 테마의 연출을 같은 틀로 옮긴다. 대상은 ModernCity, Subway, Steampunk, 축제, 항구다.

## 구현 상태 (2026-12-03)

- **배포 절차:** `theme-deploy` 스킬(2026-12-04). 테마를 게임에 넣는 일과 공통 틀을 바꾸는 일 모두 이 스킬을 따른다.
- **플랫폼 원본 0.1.2:** `Assets/Art/Themes/ThemeContent/`. 조율 세션의 0.1.0 검토를 반영했다.
  - 전역 값은 주인 하나만 쓴다.
  - Done 다음의 호출은 아무것도 하지 않는다.
  - 미리보기 자동 재생은 검사에서 오류로 잡는다.
- **동기화:** `Tools/ThemeContent/sync_theme_content.py manifest | check | push --game <게임 루트>`
  - `check`는 게임 사본이 낡기만 했을 때도 0으로 끝난다. 버전 줄의 "push needed"를 본다.
- **제작 도구:** `Assets/Art/Themes/Editor/ThemeStageKit.cs`(게임 카메라 계산을 옮김, 출처는 파일 머리에)
- **테마별 게임용 빌드:** `Assets/Art/<테마>/Editor/<테마>Game.cs` → `Assets/Art/<테마>/Game/`(프리팹, Timeline, 재질, 메시, `EXPORT.json`)
- **내보내기:** `Tools/ThemeExport/export_game_theme.py <테마> [--game <게임 루트>] [--rev <커밋>] [--dry-run]`
  - 게임 쪽 경로는 `Tools/ThemeExport/game_layout.json` 한 곳에만 둔다.
  - 게임의 ThemeContent가 같은 버전일 때만 내보낸다. git은 바꾸지 않는다.
  - **커밋에서 읽는다(2026-12-04).** 보내는 파일은 작업 폴더가 아니라 커밋(`--rev`, 기본 HEAD)에서 읽는다. 커밋 안 된 변경은 보내지 않고 경고만 한다. 그래서 "+ uncommitted changes" 표시는 더 생기지 않는다.
  - **THEME_MANIFEST의 내용(2026-12-04):**
    - `bgmaster`와 `bgmasterCommit`: 보내는 파일을 마지막으로 바꾼 커밋. 같은 내용이면 같은 기록이 나와서, 게임 쪽에 빈 커밋이 생기지 않는다.
    - `files`: 파일 해시. `metaFiles`: `.meta` 해시(하위 폴더 `.meta` 포함).
  - 다음 경우에는 거부한다. 덮어쓸지는 조율 세션이 정한다:
    - 게임 폴더에 `THEME_MANIFEST.json`이 없다. 게임이 직접 만든 테마이기 때문이다.
    - 게임 쪽 테마 폴더에 커밋 안 된 변경이 있다(`--overwrite-uncommitted`).
    - 게임 쪽 테마 폴더가 지난 THEME_MANIFEST와 다르다. 게임에서 파일이나 `.meta`를 고친 것이다(`--overwrite-game-edits`).
    - 게임에 있는 테마의 커밋이 보내려는 커밋의 조상이 아니다. 옛 커밋으로 새 것을 덮는 경우다(`--allow-older`). 이력 재작성 전 해시는 `docs/history-rewrite-*.md`로 찾는다.
  - 기록할 커밋이 원격 브랜치에 없으면 경고한다.
  - `--dry-run`은 다음을 보여 준다: 새로 생길·바뀔(`.meta`만 바뀐 것 포함)·그대로인·지워질 파일, THEME_MANIFEST 변화.
- **들어간 테마(2026-12-03):** 하늘섬(map_005, BGMaster 93134fa), 항구 광장(map_004, 353c627). 둘 다 플랫폼 0.1.2이고 dreamsquad origin/master에 있다.
  - 하늘섬의 다리 등장은 게임 카메라에서 잘 보이지 않았다. 그래서 보드 둘레에 내려앉는 돌 8개를 더했다.
- **게임 쪽(조율 세션):** MapTheme 이동, 카운트다운 연결(`IMapThemeStaging`), 고정 그림자 행렬 기억을 마쳤다.
- **플랫폼 0.2.0(2026-12-07):** 2D 렌더러 잔재를 걷어냈다. 게임 master에 들어갔다(dreamsquad 23c01d4c, 2026-12-08: f97f825b 들여오기, 4fe6f950 카메라 후처리, 루티와 전투 효과 그림자 끔, 안내서. 편집기 테스트 251 통과). 모바일 비용은 게임 follow-up 49, 저사양 대안은 아직 없다.
  - 공용 셰이더는 `Theme Cel`(BGMaster 장면 셰이더를 옮김)과 `Theme Unlit`이다. `Theme Cel 2D`, `Theme Cel 2D Far`, `Theme Unlit 2D`는 없다.
  - 하늘섬: 장면의 해, 보조광, 수정 점광 2개, 후처리(파이프라인 + 장면 Volume)를 프리팹에 넣었다. 게임에서는 톤매핑을 끈다(BGMaster의 Neutral 곡선이 광장을 흐리게 만들었다. 사용자 "skyisland는 좀 조정해봐").
  - 항구 광장: 장면의 해와 BGMaster 파이프라인 후처리를 넣었다. 장면에 자기 Volume은 없다. 해는 장면에서 65°로 올렸다(사용자 "해 65도로 바꿔"). 보드 위 그림자가 약 절반이 된다.
  - **게임이 맞출 것**(조명 작업과 함께):
    - 0.2.0을 받으면서 두 테마를 다시 받는다. 재질이 가리키는 셰이더가 바뀐다.
    - `MapGroundShadowMap`과 그 검사를 걷어낸다(`MapThemeFillTests`의 바닥 그림자 검사). `MapThemeFillTests`가 `Shader.Find("BGMaster/Theme Cel 2D")`로 찾는 두 곳은 `BGMaster/Theme Cel`로 바꾼다(지금 그대로면 null로 재질을 만들다 실패한다).
    - 게임이 직접 만든 `Map/Objects/Art/HeartBase/HeartBase.mat`가 `Theme Cel 2D`를 쓴다. 0.2.0을 받기 전에 `Theme Cel`(또는 게임 셰이더)로 옮긴다. 그대로 받으면 셰이더 파일이 지워져 자홍색으로 나온다.
    - 테마 교체 때 해와 Volume은 겹치지 않는다(dreamsquad-48 확인). `ServerGameplayMapCoordinator`가 새 테마 켜기, 게시, 옛 테마 Dispose를 한 프레임에 하고, `MapVisualDisplay.Dispose`가 먼저 루트를 끈다.
    - Volume 레이어 마스크는 필요 없다. 다른 카메라는 아무것도 그리지 않고 후처리도 꺼져 있다. 메인 UI는 Screen Space - Overlay라 후처리가 걸리지 않는다.
    - 맵 카메라(Game.unity의 Main Camera, 개발용 범위는 코드로 만든 카메라)의 후처리를 켠다. 테마의 Volume이 그래야 보인다. 켜면 머리 위 체력 표시(월드 공간 캔버스), 유닛, 대쉬 이펙트에도 블룸과 비네트가 걸린다(항구는 톤매핑도). 사용자 결정(2026-12-07 "ㄱㄱ"): 그대로 건다.
    - 테마의 해를 받는 게임 재질은 하트 받침 하나다. 유닛과 루티는 빛을 받지 않는다. 루티는 그림자를 드리워 발밑 원 그림자와 겹치므로 루티의 그림자 드리우기를 끈다(사용자 2026-12-07 "ㄱㄱ", 게임 세션 권장).
    - 실시간 그림자의 모바일 비용을 잰다(게임 후속 49).
    - 레벨 디자이너 안내서와 테마 들여오기 안내서의 셰이더 설명을 고친다.

## 버전 올리기 (공통 틀)

1. **BGMaster:** `Assets/Art/Themes/ThemeContent/` 원본을 고치고 `sync_theme_content.py`의 VERSION을 올린 뒤 `manifest`를 돌린다.
   - 패치(0.1.x): API와 직렬화 필드, 셰이더 속성이 같다.
   - 마이너(0.x): 추가만 있다. 0.x에서는 깨지는 변경도 마이너로 올린다.
   - 같은 변경 안에서 `ThemeStageKit`과 테마별 게임 빌드를 맞춘다.
2. **게임:** 조율 세션의 "진행"을 받고 `push --game <게임 루트>`를 한다.
   - 깨지는 변경이면 게임 코드 수정을 같은 게임 커밋에 넣어, 커밋마다 컴파일되게 한다.
   - 게임은 `ThemeContentManifestTests`로 사본 해시를 검사한다.
3. **테마:** 플랫폼을 바꾼 뒤 필요한 테마를 다시 export한다.
   - export는 게임의 ThemeContent가 BGMaster와 다르면 거부한다. 셰이더 속성이나 직렬화 필드가 바뀌었을 때만 재export가 필요하다.

## 결정적 export (2026-12-03, 52925f9에서 마침)

통째 교체(`Theme/<키>/`)가 git diff에서 바뀐 파일만 보이려면 같은 입력에서 같은 바이트가 나와야 한다. 같지 않던 것은 셋이었고, 모두 고쳤다.

- **FBX:** Blender 내보내기의 `CreationTimeStamp`, `CreationTime`, `FileId`가 매번 달랐다(같은 메시인데 99바이트 차이). 고정값으로도 같아지지 않아서, 메시 내용 서명이 바뀐 것만 복사한다.
- **프리팹:** 빌드마다 새로 조립해 오브젝트 fileID가 무작위로 바뀌었다. 지금은 기존 프리팹을 열어 경로가 같은 오브젝트는 그대로 두고 바뀐 것만 고친다(`SavePrefabStable`).
- **Timeline(.playable):** 트랙을 지우고 다시 만들어 하위 에셋 ID가 바뀌었다. 지금은 트랙을 이름으로 다시 쓴다.

THEME_MANIFEST의 BGMaster 커밋 기록은 해시 목록과 따로 본다. 게임이 THEME_MANIFEST 해시를 검사하려면 테마 폴더도 LF로 고정해야 한다.

## 텍스처 플랫폼 설정 (2026-12-04 사용자 결정)

- 텍스처의 플랫폼별 압축과 최대 크기는 게임이 정한다.
  - 게임은 테마 폴더(`Theme/<키>/`) 기준의 가져오기 규칙(AssetPostprocessor나 Preset)으로 기기별 값을 정한다.
  - 테마 폴더의 파일과 `.meta`는 고치지 않는다.
- BGMaster는 원본 품질만 정한다. 기본 플랫폼의 최대 크기가 그것이다. 예: 하늘섬 바닥 4096.
  - Android·iOS 설정은 두지 않는다.
- 게임 쪽 규칙을 어떻게 만들지는 조율 세션이 정한다. 단, 그 규칙이 `.meta`를 다시 쓰면 다음 export가 덮어쓰므로, `.meta`를 바꾸지 않는 방식이어야 한다.

## 정밀도는 게임 샷 안에 (2026-12-04 사용자 동의)

- 게임 샷(배치·전투·결과)이 보는 땅은 세계의 일부다. 예: map_005 전투 샷 16:9는 약 30×24 m를 본다.
- 샷이 보는 곳은 정밀하게 만든다. 그 밖은 실루엣과 색 덩어리만 둔다.
- 세계는 그대로 100 × 100 m로 끊김 없이 짓는다.

## 맵 카메라 (2026-12-03 사용자 결정)

- 맵 카메라는 게임 프로젝트에서만 조정한다. 카메라가 바뀌어도 BGMaster 원본과 export는 그대로 둔다.
  - 연출 위치를 바꾸라는 요청이 따로 오면 그때 고친다.
- 각 테마 빌더는 그 테마를 만들 때 기준으로 삼은 샷을 자기 코드에 고정한다. 하늘 맞춤, 연출 경로 선택, 캡처에 이 값을 쓴다.
  - 하늘섬: `SkyIslandGame.Shots`(map_005의 원래 값)
- 아이소 테마(`Source/composition.json`이 있는 테마)의 기준 샷은 그 구도 파일의 샷이다(수평 회전 포함). 게임 맵툴은 THEME_MANIFEST의 `composition`을 읽어 배치·전투·결과 세 샷에 넣고, 샷 각도가 허용 범위를 벗어나면 맵 배포를 막는다(게임 master `7d41a3f20`, 2026-12-11). 규칙: `theme-production/references/composition-iso.md`.
- `ThemeStageKit.MapShots["map_00x"]`는 게임 카메라 값을 손으로 옮겨 둔 사본이다. 지금 게임 카메라에서 어떻게 보이는지 확인하는 데만 쓴다.
  - 이 사본이 바뀌었다고 테마를 다시 빌드하거나 export하지 않는다.
