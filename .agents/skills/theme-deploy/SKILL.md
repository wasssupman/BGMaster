---
name: theme-deploy
description: Use when a BGMaster theme goes to the game project (dreamsquad), and when the shared ThemeContent platform (MapTheme, ThemeStage, ThemeMotion, ThemeContentRules, the shared Theme Cel and Theme Unlit shaders) changes. Triggers include 배포, 게임에 넣기/올리기/반영, a 내보내기/익스포트 or 들여오기/임포트 that targets the game or dreamsquad, "export_game_theme", "sync_theme_content", "find_game", and the user answering yes to "게임에 배포할까요?" after a theme is done. Not for Blender FBX export or Unity imports inside BGMaster.
metadata:
  domain: unity
  role: orchestrator
  related-skills: theme-production, theme-revision
---

# 테마 배포

테마의 모든 것은 BGMaster가 가진다. 게임은 테마 하나를 폴더 하나로 통째로 들여온다.

| 누가 | 하는 일 |
|---|---|
| 이 세션(BGMaster, 서브에이전트가 아니라 본 대화) | 게임용 빌드, 게임 카메라 캡처, BGMaster 커밋과 푸시, export, 게임 세션과의 연락 |
| 게임 세션(dreamsquad) | 들여온 뒤 검사, dreamsquad 커밋과 푸시, 맵 연결, 맵 카메라 |
| 사용자 | 테마와 맵 고르기, 캡처 보고 판정, BGMaster 커밋·푸시 승인 |

배경 자료: `docs/theme-staging.md`(설계), dreamsquad `docs/map-editor/theme-import-guide.md`(게임 쪽 절차).

## 0. 배포 방법 고르기 (매번 먼저)

`python3 Tools/ThemeExport/find_game.py`를 돌린다. 이 컴퓨터에 게임 저장소가 있는지 본다.

| 결과 | 방법 |
|---|---|
| 종료 0: "게임 프로젝트 있음" | **방법 1.** 이 컴퓨터에서 끝까지 배포한다. 처음이면 `--save`로 경로를 기억한다. 그러면 도구들이 `--game` 없이 그 경로를 쓴다. |
| 종료 1: "게임 프로젝트가 없습니다" | **방법 2.** 사용자에게 안내한다: "이 컴퓨터에는 게임 프로젝트가 없어 여기서 바로 배포할 수 없습니다. 배포는 게임 프로젝트 세션과 연결되어야 합니다. 여기서 게임용 빌드, 캡처, 커밋, 푸시까지 하고, 게임 프로젝트가 있는 개발자 컴퓨터에서 받아 배포합니다." |
| 종료 2: 여럿 | 어느 저장소를 쓸지 사용자에게 묻고 `--game <루트> --save`로 기억한다. |

### 방법 1: 이 컴퓨터에서 끝까지

1. **게임 세션을 정한다.**
   - `ListAgents`에 dreamsquad 세션이 있으면 그 세션과 일한다. 한 저장소에 git을 쓰는 세션이 둘이면 부딪친다.
   - 없으면 사용자에게 묻고 그 저장소에서 작업 세션을 새로 띄운다:
     ```sh
     cd <게임 루트> && claude --bg -n dreamsquad-deploy "<브리핑: 이 세션의 이름, 테마, 대상 맵, 할 일(들여온 뒤 검사·커밋·맵 연결), 결과를 SendMessage로 알려 달라>"
     ```
   - 띄운 세션은 dreamsquad 자체 규칙(CLAUDE.md, 스킬, 권한)으로 돈다. 이 세션의 메시지는 그 세션에서 사용자 승인이 되지 않는다.
   - 그 세션이 권한을 물으면 사용자가 `claude attach dreamsquad-deploy`로 들어가 승인한다. 권한 모드는 사용자가 정한다. 우회 모드로 띄우지 않는다.
2. 아래 "확인"과 "단계" 1–8을 모두 한다.

### 방법 2: 디자이너 컴퓨터에서 커밋, 개발자 컴퓨터에서 배포

같은 파이프라인을 푸시에서 둘로 나눈다. 게임용 빌드와 캡처는 BGMaster만 있으면 되고, export는 Python만 있으면 된다.

1. **디자이너 컴퓨터(이 컴퓨터).**
   - "확인" 1과 4를 하고, "단계" 1–3(게임용 빌드, 캡처와 사용자 판정, 커밋)을 한다.
   - 커밋은 푸시한다. 개발자가 받을 수 있어야 하고, THEME_MANIFEST가 기록할 커밋이 원격에 있어야 한다.
   - 넘길 내용을 커밋 메시지와 `PRODUCTION.md` 기록에 남기고 사용자에게도 보여 준다:
     - 테마
     - BGMaster 브랜치와 커밋
     - 대상 맵
     - 캡처 파일
   - 공통 틀은 여기서 바꾸지 않는다. 버전을 올리는 일은 게임 프로젝트가 있는 쪽에서 한다.
2. **개발자 컴퓨터.**
   - BGMaster에서 그 커밋을 받는다. 게임용 결과물(`Assets/Art/<테마>/Game/`)이 커밋에 있으므로 Blender나 다시 빌드할 필요가 없다.
   - BGMaster 세션을 열면 0번에서 방법 1이 나온다.
   - "확인" 2–3을 하고 "단계" 4–8을 한다.
   - 디자이너가 넘긴 커밋을 `--rev <커밋>`으로 지정해 미리보기를 돌린다. 기록할 커밋이 그 커밋(또는 그 커밋이 바꾼 게임용 결과물의 마지막 커밋)인지 본다.

## 게임 쪽 규칙 (조율 세션에서 받은 것)

- **dreamsquad의 git은 게임 세션만 바꾼다:** 스테이징, 커밋, 푸시, 체크아웃. 읽기(`status`, `log`, `diff`)는 괜찮다.
- **"진행" 먼저:** dreamsquad에 파일을 쓰거나 그 Unity 에디터를 쓰기 전에 게임 세션의 "진행"을 받는다.
- **에디터 하나에는 한 번에 한 작업자만.** 공통 틀을 보내면 열린 게임 에디터에서 C#이 다시 컴파일된다. 요청할 때 그렇게 말한다.
- **공유 파일 금지:** dreamsquad의 공유 파일(Addressables 그룹, 장면, 다른 테마)은 건드리지 않는다.
- **저장 방식:** 에디터 스크립트는 `AssetDatabase.SaveAssetIfDirty`와 `PrefabUtility.SaveAsPrefabAsset`으로 저장한다. `AssetDatabase.SaveAssets()`는 쓰지 않는다.
- **텍스처 플랫폼 설정은 게임 몫 (2026-12-04 사용자):** 텍스처의 플랫폼별 압축과 최대 크기는 게임이 자기 가져오기 규칙으로 정한다. BGMaster 빌더는 기본 플랫폼 최대 크기(원본 품질)만 정하고 Android·iOS 값은 두지 않는다.
- **게임 사본 수정 금지:** 게임의 사본(`Theme/ThemeContent/`, `THEME_MANIFEST.json`이 있는 `Theme/<키>/`)은 고치지 않는다. BGMaster 원본을 고치고 다시 배포한다.
- **강제 옵션 금지:** `sync_theme_content.py push`에 `--force`를 쓰지 않는다. export의 덮어쓰기 옵션은 게임 세션이 정했을 때만 쓴다: `--overwrite-uncommitted`(게임 쪽 미커밋 변경), `--overwrite-game-edits`(게임에서 고쳐 커밋한 것), `--allow-older`(옛 커밋으로 되돌리기).

## 확인 (빌드 전에)

1. **배포할 것이 있는가.**
   - **새 테마:**
     - 다음 세 가지가 있어야 한다: BGMaster 장면, `ArtSource/<폴더>/PRODUCTION.md`, 사용자의 "완성" 말.
     - 없으면 무엇이 있는지 알리고 `scene-refine`이나 `theme-production`을 권한다.
     - 장면이 없는 테마의 게임 빌더는 만들지 않는다.
   - **변경:** 바뀐 것이 파일에 있는지 본다(`git status`, `git diff`, 해시). 없으면 `theme-revision`으로 먼저 고친다.
   - **게임에는 장면 그대로 간다 (2026-12-12 사용자: "배경프로젝트에서 구현된 맵 그대로 게임쪽에서 임포트", "렌더러 세팅도 필요한것들은 동일한 세팅").**
     - 게임용 빌드는 물체를 빼거나, 셰이더를 바꾸거나, 값을 따로 두지 않는다. 모습은 BGMaster 장면에서만 바꾼다(`theme-revision`).
     - 공용 `ThemeGameBuild`(`Assets/Art/Themes/Editor/`)가 장면의 메시, 재질(셰이더·키워드·큐·패스·값 그대로), 해(장면의 그림자 바이어스), 후처리(BGMaster 파이프라인 후처리 위에 장면 Volume), 점광, 반복 연출을 옮긴다. 테마 빌더가 더하는 것은 `MapTheme`, 등장 연출(앵커), 캡처뿐이다.
     - 해와 후처리는 테마가 가진다. 맵에는 자기 라이트와 후처리가 없다.
     - 맵 분위기에 필요하면 테마가 자체 셰이더·조명을 가질 수 있다. 단 게임에도 그대로 가야 한다("모든 빌더가 지킬 것"의 셰이더).
     - **남은 예외, 외곽선:** 2026-12-12 전에 만든 테마의 장면은 화면 외곽선(`HarborInkCamera`)으로 그리고 게임은 모델 외곽선(Theme Cel 껍질)으로 그린다. 그 테마의 게임 빌더만 모델 외곽선 값을 준다(`ThemeGameBuild.HullInk`, 본보기 `CityDreamGame`). 새 테마는 장면부터 모델 외곽선(`ThemeSceneBuilder.Theme.HullInk`)이라 예외가 없다. 화면 외곽선을 공통 틀로 옮기는 일은 기기 측정 뒤다(`reports/테마 내보내기 원칙 복원 개선안.md` 4.3).
     - **이전 빌더:** 항구, 하늘섬, TrainPlatform의 게임 빌더는 아직 장면을 따로 조립한다(판 빼기, 셰이더 바꾸기, 메시 줄이기). 그 테마를 다시 배포할 때는 사용자에게 무엇이 장면과 다른지 알리고, `ThemeGameBuild`로 옮길지 사용자가 정한다(어느 화면이 승인본인지도).
2. **게임 루트:** 0번에서 찾았거나 기억해 둔 경로다. 도구에 `--game <루트>`를 주거나 빼면 기억해 둔 경로를 쓴다.
3. **공통 틀:** `python3 Tools/ThemeContent/sync_theme_content.py check`를 돌리고 버전 줄을 읽는다.
   - "원본과 같음": 계속한다.
   - "원본이 더 새것: push 필요"이고 원본이 커밋돼 있다: 보내기만 한다. "공통 틀 바꾸기" 5–7이고, 버전은 올리지 않는다.
   - 다음 중 하나면 "공통 틀 바꾸기"를 먼저 한다:
     - `Assets/Art/Themes/ThemeContent`에 커밋 안 된 수정이 있다.
     - "버전은 같은데 파일이 다름"이다.
     - "MANIFEST가 없거나 낡았습니다"이다.
   - "게임 사본이 이 원본보다 새것": 이 BGMaster가 뒤처져 있다. 보내지 않고 사용자에게 알린다.
   - "게임 사본을 손으로 고쳤습니다": 게임 세션과 사용자에게 알린다. 그 위에 보내지 않는다.
4. **맵과 보드:** 맵은 사용자가 고른다. 게임 세션은 맵 목록, 보드 크기, 쓰는 테마를 알려 줄 수 있다.
   - 게임 보드의 가로는 맵마다 정한다(1–128칸, 맵 정의의 가로 한 칸; 2026-12-11 게임 세션). 테마가 새 크기를 `MapTheme`에 먼저 선언한다.
   - 21×12가 아닌 테마는 그 크기의 맵이 필요하다. 기존 맵을 그 크기로 바꿀지, 새 맵을 만들지 사용자에게 묻는다.
   - 판을 한쪽으로만 늘린 아이소 테마(구도 파일의 `boardCenter`)는 `compactBoardWidth`를 쓰지 않는다. 가운데 맞춤이라 판이 어긋난다(예: CityDream 29 × 12).
   - 빈 맵이 없으면 사용자가 정한다: 어느 맵의 테마를 바꿀지, 게임에서 새 맵을 만들지.
   - **구도:** `ArtSource/<테마>/Source/composition.json`이 있는 테마(아이소)는 이렇게 간다(게임 master `7d41a3f20`부터).
     - 게임용 빌드의 `EXPORT.json`에 구도 객체를 넣고, `export_game_theme.py`가 THEME_MANIFEST로 옮겨 적는다. 모양: `"composition": {"id", "version", "shot": {pitch, yaw, fov, framingFov, margin, verticalMargin, screenY, screenX}, "pitchTolerance", "yawTolerance"}`(구도 파일의 `tolerance.pitch/yaw`; `board`와 `zoneMargin`은 넣지 않는다).
     - 빌더는 `ThemeStageKit.CompositionForExport(<구도 파일>)`을 자기 `EXPORT.json` 목록의 `composition`에 넣는다(본보기 `CityDreamGame.cs`). 미리보기 첫머리에 "구도: iso v1 …" 줄이 나와야 한다. 없으면 게임 맵툴이 그 테마를 스탠다드(수평 회전 ±5°)로 보고, 30° 맵의 배포를 막는다.
     - **그림자 거리는 테마 값이다 (2026-12-12 사용자).** 테마 빌더가 구도 파일에서 계산해(`ThemeStageKit.ShadowDistanceFor`: 화면 맨 위 바닥의 시야 깊이 ÷ 0.9, 10 m 단위 올림; 21 × 12 = 90 m, 29 × 12 = 100 m) 장면 카메라에 둔다(`ThemeShadowDistance`). 승인 화면이 그 거리로 그려진다. 게임용 빌드가 이 값을 `EXPORT.json`의 `shadowDistance`에 적고, `export_game_theme.py`가 `THEME_MANIFEST.json` 최상위로 옮긴다(미리보기에 "그림자 거리: … m" 줄).
     - 아이소 테마의 게임 캡처는 구도 샷 하나(배치·전투·결과 공통)를 장면 카메라의 그림자 거리로 찍는다(`ThemeStageKit.SceneShadowDistance()`, 본보기 `CityDreamGame`). 빌드 로그 끝줄에 "the map's shadow distance" 값이 나온다.
     - **테마 값은 게임 맵의 기본값이다 (2026-12-12 사용자, 게임 세션과 합의).** 게임 맵툴은 테마를 고르면 구도 샷(배치·전투·결과 세 샷)과 그림자 거리를 THEME_MANIFEST에서 채운다. 기획자는 허용 범위 안에서 고칠 수 있고, 맵툴이 테마 기본값과 다른 값을 표시한다("테마 값으로 되돌리기"). 게임이 쓰는 최종본은 맵 데이터다.
       - 샷 각도가 허용 범위를 벗어나면 게임이 맵 배포를 막는다. 그림자 거리가 기본값과 다르거나, 맵의 실제 샷에 필요한 거리(같은 식)보다 작으면 알리기만 한다.
       - BGMaster가 기본값을 바꿔 다시 배포해도 기존 맵은 자동으로 바뀌지 않는다. 맵툴이 "테마 기본값과 다른 맵"으로 알린다.
       - 허용 범위 끝 각도의 화면 채우기와 그림자는 BGMaster가 검사하지 않는다. 맵툴과 기획이 맡고, 사람 눈이 최종 확인한다(사용자 2026-12-12).
     - 새 아이소 맵은 게임 세션과 메시지로 정한다(사용자, 2026-12-11).

## 단계

1. **게임용 빌드:** `Assets/Art/<테마>/Editor/<테마>Game.cs`가 `Assets/Art/<테마>/Game/`을 만든다. 들어가는 것은 프리팹, Timeline, 재질, 메시, `EXPORT.json`이다.
   - **바뀐 것이 텍스처뿐이어도 다시 빌드한다.** 결정적이라 바뀌지 않은 파일은 바이트 그대로다.
   - **새 빌더는 본보기를 복사한다.**
     - 본보기: `CityDreamGame.cs`. 장면을 `ThemeGameBuild`로 그대로 옮기고, 등장 연출과 캡처만 자기 것이다.
       - 새 테마(장면이 모델 외곽선)는 `HullInk`와 `NoInk`, `InkWidth`, `InkColor`를 지운다.
       - 스탠다드 테마는 `WriteExportList()`를 구도 없이 부르고, 캡처는 맵 샷(`ThemeStageKit.MapShots`, 맵이 없으면 21×12 기본 샷)으로 찍는다.
       - `SkyIslandGame.cs`, `ApricotHarborPlazaGame.cs`, `TrainPlatformGame.cs`는 장면을 따로 조립하던 이전 방식이다. 복사하지 않는다.
     - 바꿀 상수:
       - 클래스 이름
       - 테마 키
       - `Renders`: 테마의 ArtSource 폴더다. 키와 다를 수 있다. 예: ApricotHarborPlaza → `ArtSource/ApricotHarbor`.
       - 옮길 장면 묶음(`Groups`)과 장면 뿌리 이름
       - 내용 위치(아이소: 구도의 `OriginCell`), `groundY`와 `Lift`
       - export 목록(`Inputs`)
     - `GamePrefabGuid`는 새로 만든다(`uuidgen | tr -d - | tr A-F a-f`). 본보기 것을 쓰면 GUID가 겹쳐 export가 거부한다.
   - **모든 빌더가 지킬 것:**
     - **게임 좌표:** 원점은 보드 칸 (0,0)의 중심이다. 1칸 = 1 m, X+ 오른쪽, Z+ 화면 위쪽.
     - **MapTheme:** 테마 키, 보드 크기, `groundY`(−0.19)를 넣는다.
     - **셰이더:** 장면 재질이 그대로 가므로, 장면 재질의 셰이더가 게임에 있어야 한다.
       - 게임에 있는 것: 공용 셰이더(`BGMaster/Theme Cel`, `BGMaster/Theme Unlit`, 둘 다 `ThemeContent/Shaders`)와 URP 패키지 셰이더(Unlit, Particles 등; CityDream의 발광 재질과 더하기 판).
       - 그 밖의 셰이더는 `EXPORT.json`을 쓸 때 빌드가 멈춘다("depends on a file outside its game set"). 공용 장면 빌더가 만드는 `Festival Glow`, `Festival Particle` 재질이 그렇다. 장면에서 Theme Unlit이나 URP Unlit으로 바꿔 승인받는다.
       - 테마 고유 셰이더(테마 폴더의 `.shader`)는 허용되지만(사용자 2026-12-12), 게임에 보내는 길이 아직 없다. 처음 쓰는 테마가 게임 세션과 그 길부터 만든다(보고서 4.4: 테마 Addressables 묶음, 셰이더 변형 비용).
     - **해:** 그림자를 드리우는 Directional Light 하나(`ThemeStageKit.Sun`)가 메인 라이트다. 보조광은 그림자 없이 둘 수 있다. 그림자 바이어스를 해가 직접 가진다. `Theme Cel`을 쓰는데 해가 없으면 검사가 막는다.
     - **외곽선:** 장면의 값 그대로다. 외곽선이 없는 재질은 외곽선 단계(`SRPDefaultUnlit`)가 꺼져 있어야 한다. 켜 두면 검사가 경고한다. 새 테마는 장면 빌드가 해 둔다(`ThemeSceneBuilder.ApplyHullInk`).
     - **그림자:** 실시간이다. BGMaster 장면에서처럼 드리운다. 움직이는 물체도 그림자가 따라간다. 거리는 테마 값이다(확인 4의 구도; 스탠다드는 공용 50 m).
     - **모바일 메시:** 게임용 빌드에서 메시를 줄이지 않는다(그대로 원칙). 예산은 장면에서 맞춘다(CLAUDE.md §2).
       - 하늘섬만 예전 방식으로 게임용 빌드에서 안 보이는 면을 줄인다(`ArtSource/SkyIsland/Source/sky_mobile.py`). 이것을 예외로 남길지는 사용자 결정 대기다(2026-12-12 점검).
     - **연출:** `ThemeStage`에 둔다.
       - 등장 Timeline은 5초이고 카운트다운 동안 돈다.
       - 반복 Timeline은 없어도 된다.
       - 등장은 반복되는 물체 위의 앵커를 움직인다(`ThemeStageKit.Anchor`).
     - **카메라 샷:** 테마를 만든 기준 샷을 빌더의 샷 배열에 고정한다. `ThemeStageKit.MapShots`는 게임 현재 카메라를 손으로 옮겨 둔 사본이고 확인용이다.
     - **검사:** `ThemeStageKit.Validate`를 돌린다. 공통 규칙과 끝 자세를 본다.
     - **저장:** `ThemeStageKit.SavePrefabStable`로 저장한다.
     - **EXPORT.json:**
       - `platform`에는 테마가 쓰는 공통 틀 파일을 적는다.
       - `inputs`에는 빌더가 읽는 원본을 적는다: ArtSource 스크립트, `.blend`, FBX, 장면. 그 파일들이 커밋되지 않았으면 export가 경고한다.
       - 기존 두 빌더는 아직 `inputs`를 적지 않는다. 그 테마는 미리보기 전에 테마의 ArtSource 폴더를 `git status`로 직접 본다.
   - **배치 모드로 돌린다.** `Temp/UnityLockfile`이 없을 때, 즉 BGMaster를 연 에디터가 없을 때만 한다. 경로는 절대 경로로 쓴다:
     ```sh
     /Applications/Unity/Hub/Editor/<ProjectSettings/ProjectVersion.txt의 버전>/Unity.app/Contents/MacOS/Unity \
       -batchmode -projectPath /절대/경로/BGMaster -executeMethod <테마>Game.BuildFromCommandLine -logFile - -quit
     ```
     - 캡처를 빼려면 `-noCaptures`를 더한다.
     - 열린 에디터에서는 메뉴 `BGMaster/<테마>/Build Game Theme`로 돌린다. 열린 장면을 먼저 저장한다. 빌더가 자기 장면을 Single로 열 수 있다(`ApricotHarborPlazaGame`이 그렇다).
2. **캡처:** 빌더의 `Capture`가 고정한 샷으로 `<Renders>/game_*_<시각>.png`를 찍는다.
   - 찍는 것: 배치·전투·결과 × 4:3·16:9·21:9, 그리고 빌더가 정한 등장 프레임.
   - 게임의 URP 설정 사본(`Assets/Settings/GameMirror`)으로, 후처리를 켜고 찍는다(`ThemeStageKit.GameRendering`). 게임이 그 설정을 바꿨으면 먼저 `python3 Tools/ThemeExport/mirror_game_render.py`를 돌린다.
   - **승인 화면과 아직 다른 것(렌더 설정, 기기 측정 뒤 맞춤; 보고서 4.7).** 장면 캡처와 나란히 보이고 이 차이를 말한다:
     - 렌더 경로: 장면 Forward+, 게임 Forward(물체마다 보조광 4개까지).
     - 그림자: 장면 4단 부드러운 그림자, 게임 1단 딱딱한 그림자.
     - AA: 장면 SMAA, 게임 없음.
     - 바닥 높이: 게임은 테마를 `groundY` −0.19 m에 놓아 화면이 약 5 px 내려간다.
     - 이전 테마는 외곽선 방식(확인 1의 예외).
   - 배경은 자홍색(1,0,1)이다. 자홍 화소가 곧 빈 곳이고, 0이어야 한다. 후처리(톤매핑, 비네트)로 자홍이 조금 바래므로, 빨강과 파랑이 높고 초록이 낮은 화소로 센다.
   - **보여 주기 전에 비교한다.**
     - 새 테마: BGMaster 초안, 컨셉과 비교한다.
     - 변경: 같은 샷으로 전후를 비교한다.
     - 게임 카메라(`ThemeStageKit.MapShots`)가 고정한 샷과 다르면 사용자에게 알린다. 빌더는 고정한 샷으로만 찍는다.
   - **사용자에게 보인다.** 다음으로 갈지, 무엇을 고칠지는 사용자가 정한다.
3. **BGMaster 원본 커밋:** 사용자가 좋다고 한 뒤에 한다.
   - 넣을 것:
     - 빌더와 `Assets/Art/<테마>/`
     - 테마의 ArtSource 스크립트, `.blend`, 텍스처, `PRODUCTION.md`
     - 그 테마에 필요한 공통 틀이나 도구 변경
   - 렌더는 사용자가 넣으라고 할 때만 넣는다.
   - 새 경로는 먼저 `git add`한다. `--only`는 추적되지 않은 파일에서 실패한다. 그다음 `git commit --only -- <경로>`를 한다.
   - 작업 브랜치에 커밋한다. 기본 브랜치(`main`)이면 브랜치를 먼저 만든다.
   - 사용자 승인으로 푸시한다. THEME_MANIFEST에 기록되는 커밋이 원격에 있어야 다른 사람도 같은 것을 받는다.
   - 남의 작업(다른 세션이 커밋하지 않은 파일)은 커밋하지 않고 사용자에게 알린다.
4. **미리보기와 게임 쪽 상태:** `python3 Tools/ThemeExport/export_game_theme.py <테마> --dry-run`.
   - export는 작업 폴더가 아니라 커밋(`--rev`, 기본 HEAD)에서 읽는다. 보내는 것은 언제나 커밋 하나와 같다.
   - 출력에서 볼 것:
     - **읽는 커밋과 기록할 커밋.** 기록할 커밋은 보내는 파일을 마지막으로 바꾼 커밋이다. 내용이 같으면 기록도 같다.
     - **경고:**
       - "작업 폴더의 커밋 안 된 변경은 보내지 않습니다": 보내려던 것이면 3번으로 돌아가 커밋한다.
       - "원격 브랜치에 없습니다": 푸시한다.
     - **파일 수:** 새로, 바뀜(".meta만" 포함), 그대로, 지워짐.
     - **THEME_MANIFEST.json:** "같음"이면 게임 쪽에 바뀌는 것이 없다.
   - 거부하는 경우(거부 이유가 함께 나온다):
     - 게임 폴더에 `THEME_MANIFEST.json`이 없다. 게임이 직접 만든 테마다. 다른 키를 쓰거나 게임 세션에 묻는다.
     - 게임 쪽 테마 폴더에 커밋 안 된 변경이 있다.
     - 게임 쪽 테마 폴더가 지난 THEME_MANIFEST와 다르다. 게임에서 파일이나 `.meta`를 고친 것이다.
     - 게임에 있는 테마의 커밋이 보내려는 커밋의 조상이 아니다. BGMaster가 뒤처졌거나 다른 갈래다.
     - 이런 거부는 게임 세션과 사용자에게 알린다. 덮어쓸지는 게임 세션이 정한다.
5. **게임 세션에 "진행"을 요청한다.** 보낼 것:
   - 테마
   - BGMaster 커밋
   - 대상 맵
   - 미리보기 요약
6. **"진행"을 받으면 export한다.** 같은 명령에서 `--dry-run`을 뺀다.
   - `Theme/<키>/`를 통째로 바꾸고, GUID를 유지하고, `THEME_MANIFEST.json`을 쓴다.
   - git은 돌리지 않는다.
7. **게임 세션에 넘긴다.**
   - **바뀐 것:** export 요약과 `THEME_MANIFEST.json`의 bgmaster 값.
   - **게임 쪽 검사:** EditMode `MapVisualRegistrationTests`, `MapThemeFillTests`, `ThemeContentManifestTests`. `ApricotHarborKeepsSceneryOutsideTheCenteredHeartBoard`는 원래부터 실패하는 검사라 새 문제가 아니다.
   - **맵 연결:** 그 맵이 아직 이 테마를 쓰지 않을 때만 한다.
     - 맵 에디터 꾸미기 탭에서 테마를 고른다. `Presentations/map_xxx.asset`의 `themeKey`가 바뀐다.
     - 그다음 `Dreamsquad ▸ Map ▸ 정식 맵 목록 다시 만들기`를 돌린다.
   - **커밋 순서:** 공통 틀, 테마, 맵 연결. Addressables 그룹에서는 이 테마 항목만 스테이징한다.
   - 게임 세션의 답과 커밋을 기다린다.
8. **기록:** 테마의 `PRODUCTION.md` `## Log`에 남긴다.
   - 사용자의 말
   - 방법(1 또는 2)
   - BGMaster 커밋
   - 캡처
   - 미리보기 요약
   - 게임 세션의 답과 커밋

## 공통 틀 바꾸기 (ThemeContent)

게임 프로젝트가 있는 컴퓨터(방법 1)에서만 한다.

1. **원본을 고친다:** `Assets/Art/Themes/ThemeContent/`.
   - 새 enum 값은 끝에 붙인다. enum은 숫자로 저장된다.
   - `Tools/ThemeContent/sync_theme_content.py`의 `VERSION`을 올린다.
     - **패치(0.1.x):** API, 직렬화 필드, enum 값, 셰이더 속성이 그대로다.
     - **마이너(0.x):** 그 밖의 모든 경우다. 추가도, 1.0 전의 깨지는 변경도 여기에 든다.
   - 마이너를 올리면 게임이 받을 때까지 모든 테마 export가 막힌다. 밀린 테마 export를 먼저 끝내거나 곧바로 보낸다.
2. `python3 Tools/ThemeContent/sync_theme_content.py manifest`를 돌린다.
3. **호출하는 쪽을 맞춘다.**
   - API가 바뀐 경우에만 `ThemeStageKit`과 각 `<테마>Game.cs`를 고친다.
   - BGMaster를 컴파일해 본다: 위의 Unity 배치 명령을 메서드 없이 `-quit`로 돌리고, 로그에 `error CS`가 없어야 한다.
4. **BGMaster에 커밋한다.** 사용자 승인으로 푸시한다.
5. **게임 세션에 "진행"을 요청한다.** 알릴 것:
   - 버전
   - 추가인지 깨지는 변경인지
   - 파일 목록
   - 보내면 게임 에디터가 다시 컴파일된다는 것
6. **보낸다:** `python3 Tools/ThemeContent/sync_theme_content.py push`.
   - 넘길 것: 게임 세션이 `ThemeContentManifestTests`를 돌리고, 공통 틀을 따로 커밋한다.
   - 깨지는 변경이면 게임 코드 수정을 그 커밋에 함께 넣는다.
7. **테마를 다시 export한다.** 그 테마의 프리팹이나 재질이 쓰는 것의 직렬화 필드나 셰이더 속성이 바뀌었을 때만 한다. 무엇을 쓰는지는 그 테마의 `EXPORT.json` `platform`에 있다.
8. **기록:** 버전과 변경을 `docs/theme-staging.md`(구현 상태)와 커밋 메시지에 남긴다.

## 게임 맵 카메라가 바뀌었을 때

- 카메라는 게임 것이다. BGMaster는 할 일이 없다. 다시 빌드하지도, 다시 export하지도 않는다.
- 새 화면을 확인하고 싶으면 `ThemeStageKit.MapShots`를 고쳐도 된다.
- 연출 위치는 사용자가 옮기라고 할 때만 옮기고, 그때 단계를 다시 한다.

## 자주 하는 실수

| 실수 | 대신 |
|---|---|
| 완성되지 않은 테마의 게임 빌더를 만든다 | "확인" 1 |
| 게임용 빌드에서 물체를 빼거나 셰이더·값을 바꾼다 | 장면에서 바꾸고 승인받는다. 게임용 빌드는 `ThemeGameBuild`로 그대로 옮긴다 |
| 시험으로만 본 모습(메모리에서 바꾼 그림자 거리 등)을 게임 규칙으로 넘긴다 | 사용자가 좋아한 값은 테마 빌더에 넣어 장면을 다시 빌드하고 승인받는다(CityDream 그림자, 2026-12-12) |
| 게임 쪽 값을 지우거나 장면에 맞춘다 | 먼저 사용자가 BGMaster 시험 캡처에서 그 모습을 봤는지 확인하고, 화면에서 무엇이 사라지는지 말한다 |
| 커밋 안 된 변경도 게임에 가리라 여긴다 | export는 커밋에서 읽는다. 먼저 커밋한다 |
| 게임 저장소가 없는데 배포를 시도한다 | 방법 2로 커밋·푸시까지 하고 넘긴다 |
| 게임 세션이 있는데 새로 또 띄운다 | 있는 세션과 일한다 |
| dreamsquad에 파일을 쓰거나 git을 돌린다 | "진행"을 먼저 받는다. git은 게임 세션이 한다 |
| 게임 사본에서 문제를 고친다 | BGMaster 원본을 고치고 다시 배포한다 |
| 본보기의 `GamePrefabGuid`를 그대로 쓴다 | 새 테마는 새 GUID |
| `MapShots` 기준으로 연출을 만든다 | 테마 자기 샷을 고정한다 |
| `AssetDatabase.SaveAssets()` | `SaveAssetIfDirty` |
| `push --force`, 혼자 정한 `--overwrite-uncommitted`·`--overwrite-game-edits`·`--allow-older` | 게임 세션에 묻는다 |
| 맵이 쓰는 테마 키를 바꾼다 | 키는 그대로 둔다. 사용자에게 묻는다 |
| Blender FBX 내보내기를 배포로 여긴다 | 그것은 `theme-production` 4단계다 |
