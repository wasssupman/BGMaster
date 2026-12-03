# 테마 연출 구조 (2판, 2026-12-03)

BGMaster에서 만든 맵(테마)의 모든 콘텐츠를 게임(dreamsquad)으로 내보내고, 게임은 그대로 임포트한다.
연출은 공통 틀 하나와 맵별 데이터로 나눈다. 맵마다 코드를 만들지 않는다.

## 사용자 결정

- "배경 제작에 구현된 타임라인등 연출기능을 구조화하고 구조화된 틀안에서 각 배경들이 자신들의 테마에 맞게
  타임라인 기능을 통해 구현한다. 이때 메인프로젝트에 전달할때 이에대한 기반과 맵 타임라인 관련 내용을 모두
  담아서 보내야한다" (2026-12-03)
- "조율 세션 제안 설계를 격리 에이전트에게 검토시키고 문제없으면 확정해" (2026-12-03)
  - 검토 판정은 "수정 후 승인"이었다. 아래가 수정을 반영한 판이다.

## 세 층

| 층 | 내용 | 소유 |
|---|---|---|
| 게임 계약 | 카운트다운 시각을 테마에 넘기는 연결, 고정 그림자 | dreamsquad |
| 테마 플랫폼 | 공통 런타임과 공용 2D 셰이더 | 원본은 BGMaster 하나. dreamsquad는 해시 고정 사본 |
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
- **공용 2D 셰이더:** `Theme Cel 2D`, `Theme Cel 2D Far`, `Theme Unlit 2D`. 원본은 하나다.
  - 반복 움직임(흔들림, 떠다님, 맥동)은 셰이더가 우선 맡는다.
  - 떠다님의 위상은 정점 데이터에서 얻는다. 지금은 위치에서 얻어서, 움직이는 물체가 떨린다.
  - "등장이 끝난 뒤 시작"은 전역 값 `_ThemeStageSettledTime`으로 맞춘다.
- **`ThemeContentRules`:** 런타임에서도 쓸 수 있는 검사 하나. BGMaster 내보내기와 dreamsquad 등록 검사가 같은 코드를 쓴다.
  - 디렉터는 테마 루트 아래에 있고, 모든 바인딩이 프리팹 안에서 풀린다.
  - `playOnAwake`는 꺼져 있다.
  - 테마 루트에는 Animator를 두지 않는다. 루트 Transform은 게임 소유다.
  - 빌보드 루트와 그 조상은 회전시키지 않는다.
  - 3D `Light`는 두지 않는다. 2D 렌더러에서는 아무 일도 하지 않는다.
  - Cinemachine·Audio·Signal 트랙과 UnityEvent는 두지 않는다. 카메라는 게임이, 소리는 Core.Audio가 맡는다.
  - 파티클 Control 트랙은 시점 이동 비용을 계산해 둔다.
  - Timeline의 마지막 프레임이 저장 상태와 같아야 한다.
  - 날아오는 물체처럼 크게 움직이는 것은 Cast Shadows를 끈다. 재질은 `Theme Cel 2D`를 그대로 써서 그림자는 받는다.

### 게임 계약 (dreamsquad, 조율 세션이 만든다)

- **연결 위치:**
  - 연출 상태는 `MapVisualSession`이 가진다. `Candidate.Activate()` 뒤에 적용하고, 맵을 다시 게시하거나 되돌릴 때마다 다시 적용한다.
  - 호출하는 쪽은 `ServerGameplayMapCoordinator`(App/Orchestration, ITickable)다. 서버 시계로 남은 시간을 넘긴다.
- **고정 그림자:** `MapGroundShadowMap`은 생성할 때(저장 자세) 그림자 드리우는 물체들의 행렬과 범위를 기억한다.
  - GPU 컨텍스트를 잃어 다시 그릴 때 연출 중간 자세가 구워지지 않게 하기 위해서다.
- **Timeline 사용 승인:** `docs/dependencies.md`에 "맵 테마 연출에 한해 승인"으로 기록한다. 이 승인이 나야 Timeline 에셋을 들여온다.
- **검사:**
  - EditMode: 시간 계산, 같은 값을 여러 번 부를 때의 동작.
  - PlayMode: Addressables로 띄워도 바인딩이 유지되는지.
  - 채움 검사: t=0과 연출 중간에서.
  - 실기기 성능 측정.

### 맵 콘텐츠 (BGMaster)

- **재질:** 게임에 가는 재질은 공용 2D 셰이더로 만든다. 3D용 `Theme Cel`은 컨셉 그림에만 쓴다.
- **연출을 만들 카메라:** 카운트다운 동안 실제로 켜져 있는 샷 기준으로 만든다.
  - 일반전의 카운트다운은 배치 샷이다(map_005는 위에서 보는 90°). 전투 샷(55°)으로는 시작할 때 넘어간다.
  - 두 샷 모두에서 읽히게 만들고, 미리보기도 맵의 실제 샷으로 본다.
- **BGMaster 미리보기:** 2D 렌더러, 고정 그림자, 맵 카메라 샷으로 게임 화면과 같게 본다.
- **저장과 내보내기:**
  - 프리팹은 등장이 끝난 상태로 저장한다.
  - 프리팹, .playable, 에셋은 항상 함께 내보낸다. 트랙을 지우고 다시 만들면 fileID가 바뀌어 바인딩이 끊기기 때문이다.
  - 내보낼 때 `ThemeContentRules`와 GUID 검사를 통과해야 한다.
  - 필요한 플랫폼 버전을 맵마다 적는다.

## 순서

1. dreamsquad: Timeline 승인 기록(사용자). `MapTheme`를 플랫폼 asmdef로 옮김. 게임 계약과 그림자 수정(조율 세션).
2. BGMaster: 플랫폼 원본(`ThemeStage`, `ThemeMotion`, `ThemeContentRules`, 셰이더 통합), 제작·캡처·내보내기 도구, 2D 미리보기.
3. 하늘섬 하나로 끝까지 통과시킨다. BGMaster에서 만들고 내보내면 게임이 그대로 임포트하고, 카운트다운 때 다리 돌판이 날아와야 한다.
4. 나머지 테마의 연출을 같은 틀로 옮긴다. 대상은 ModernCity, Subway, Steampunk, 축제, 항구다.

## 구현 상태 (2026-12-03)

- **플랫폼 원본 0.1.1:** `Assets/Art/Themes/ThemeContent/`. 조율 세션의 0.1.0 검토를 반영했다.
  - 전역 값은 주인 하나만 쓴다.
  - Done 다음의 호출은 아무것도 하지 않는다.
  - 미리보기 자동 재생은 검사에서 오류로 잡는다.
- **동기화:** `Tools/ThemeContent/sync_theme_content.py manifest | check | push --game <게임 루트>`
- **제작 도구:** `Assets/Art/Themes/Editor/ThemeStageKit.cs`(게임 카메라 계산을 옮김, 출처는 파일 머리에)
- **테마별 게임용 빌드:** `Assets/Art/<테마>/Editor/<테마>Game.cs` → `Assets/Art/<테마>/Game/`(프리팹, Timeline, 재질, 메시, `EXPORT.json`)
- **내보내기:** `Tools/ThemeExport/export_game_theme.py <테마> --game <게임 루트>`
  - 게임 쪽 경로는 `Tools/ThemeExport/game_layout.json` 한 곳에만 둔다.
  - 게임의 ThemeContent가 같은 버전일 때만 내보낸다. git은 돌리지 않는다.
- **하늘섬:** `SkyIslandGame`이 끝까지 통과했다(검사 통과, 빈 화면 0).
  - 게임 카메라에서 다리 등장이 거의 보이지 않는 문제가 있어, 사용자 결정을 기다린다.
- **게임 쪽(조율 세션):** MapTheme 이동, 카운트다운 연결, 고정 그림자 행렬 기억. audio 세션이 끝난 뒤에 한다.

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

## 결정적 export (2026-12-03 검토, 할 일)

통째 교체(`Theme/<키>/`)가 git diff에서 바뀐 파일만 보이려면 같은 입력에서 같은 바이트가 나와야 한다. 지금 같지 않은 것은 셋이다.

- **FBX:** Blender 내보내기의 `CreationTimeStamp`, `CreationTime`, `FileId`(같은 메시인데 99바이트 차이). 고정값으로 내보낸다.
- **프리팹:** 빌드마다 새로 조립해 오브젝트 fileID가 무작위로 바뀐다. 기존 프리팹을 열어 경로가 같은 오브젝트는 그대로 두고 바뀐 것만 고친다.
- **Timeline(.playable):** 트랙을 지우고 다시 만들어 하위 에셋 ID가 바뀐다. 트랙을 이름으로 다시 쓴다.

THEME_MANIFEST의 BGMaster 커밋 기록은 해시 목록과 따로 본다. 게임이 THEME_MANIFEST 해시를 검사하려면 테마 폴더도 LF로 고정해야 한다.

## 맵 카메라 (2026-12-03 사용자 결정)

- 맵 카메라는 게임 프로젝트에서만 조정한다. 카메라가 바뀌어도 BGMaster 원본과 export는 그대로 둔다.
  - 연출 위치를 바꾸라는 요청이 따로 오면 그때 고친다.
- 각 테마 빌더는 그 테마를 만들 때 기준으로 삼은 샷을 자기 코드에 고정한다. 하늘 맞춤, 연출 경로 선택, 캡처에 이 값을 쓴다.
  - 하늘섬: `SkyIslandGame.Shots`(map_005의 원래 값)
- `ThemeStageKit.MapShots["map_00x"]`는 게임 카메라 값을 따라가는 사본이다. 지금 게임 카메라에서 어떻게 보이는지 확인하는 데만 쓴다.
  - 이 사본이 바뀌었다고 테마를 다시 빌드하거나 export하지 않는다.
