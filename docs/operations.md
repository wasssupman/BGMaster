# 운영: 테마 제작 파이프라인 실행 방법

예시는 City Festival입니다. 새 테마는 파일 이름의 `city_`를 자기 테마 접두사로 바꿔 씁니다.

## 전제 조건

1. Unity 6000.6.3f1 에디터에서 이 프로젝트가 열려 있어야 합니다. 에디터 브리지는 열린 에디터에서만 동작합니다.
2. Blender 5.2가 실행 중이고 MCP 애드온이 연결돼 있어야 합니다(`.mcp.json`의 `blender` 서버, 127.0.0.1:9876).
   - Blender에서 공장 초기화(read_factory_settings)를 하지 않습니다. 하면 애드온이 내려가고 연결이 끊깁니다.
3. 시스템 python3에 numpy와 PIL이 있어야 합니다. 텍스처 스크립트가 씁니다.

## 장면 만들기 (실행 중인 Blender, MCP)

MCP 호출 사이에는 네임스페이스가 유지되지 않습니다. 그래서 호출할 때마다 스크립트를 다시 실행합니다.

```python
exec(open("/Users/sy/dev/BGMaster/ArtSource/CityFestival/Source/city_scene.py").read()); build()
```

순서는 `build()` → `materials()` → `place()` → `world()` → `render("<file>.png")` 또는 `export()`입니다.

- **`place()`:** `COL_Lights`를 비우므로 키·림 조명까지 지워집니다. 그래서 반드시 뒤에 `world()`를 다시 실행합니다. 빠뜨리면 렌더가 어두운 남색으로 나옵니다.
- **`render(name)`:** `ArtSource/CityFestival/Renders/<name>`에 저장합니다. 증거로 쓰는 렌더는 항상 새 이름으로 저장합니다.
- **`export()`:** 프랍마다 FBX 하나(`Assets/Art/CityFestival/Props/`)와 `Assets/Art/CityFestival/CityLayout.json`을 씁니다.

텍스처는 Blender 밖에서 다시 만듭니다.

```sh
python3 ArtSource/CityFestival/Source/city_textures.py
```

## FBX 재임포트 검사

1. 실행 중인 Blender에서 기준값을 기록합니다.

   ```python
   exec(open(".../city_fbx_check.py").read()); reference()
   ```

   결과는 `Library/city_fbx_reference.json`에 저장됩니다.
2. 터미널에서 검사합니다. 크기는 2 mm 이내, 소켓 위치, `MAT_City_*` 머티리얼만 쓰는지를 봅니다.

   ```sh
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
     --python ArtSource/CityFestival/Source/city_fbx_check.py -- Library/city_fbx_reference.json
   ```

3. 마지막 줄이 `FBX CHECK n/n`이어야 통과입니다.

## Unity 빌드와 측정 (에디터 브리지)

1. `Library/FestivalBridge/<명령>.cmd` 빈 파일을 만듭니다.
2. 에디터가 다시 포커스를 받으면 명령을 처리합니다. 다른 앱으로 갔다가 Unity로 돌아오면 됩니다.
3. 결과는 에디터 로그에 `[FestivalBridge]`로 시작하는 줄로 나옵니다. `frames` 결과만은 `[FrameStats]`로 시작합니다. 로그 파일 위치는 실행 중인 Unity 프로세스의 `-logFile` 인자를 보면 됩니다.

| 명령 | 하는 일 |
|---|---|
| `cityrebuild` | City Festival 장면을 다시 빌드합니다(Play 모드는 먼저 종료). 캡처는 `Renders/unity_view_<yyyyMMdd-HHmmss>.png`, `unity_floor_debug_<stamp>.png`로 남습니다. |
| `cityopen` | 장면을 엽니다. |
| `stats` | 장면의 오브젝트, 버텍스, tris를 메시별로 셉니다. |
| `frames` / `framevariants` | 플레이 중 프레임당 수치를 잽니다. `framevariants`는 그림자·잉크·파티클을 켜고 끈 경우도 잽니다. |
| `play` / `stop` / `status` | Play 모드를 시작, 종료하거나 상태를 확인합니다. |
| `capture` | 플레이 화면을 캡처합니다. 고정 이름이라 덮어씁니다. |

- `unity_view.png`와 `unity_floor_debug.png`는 매 빌드마다 덮어쓰는 "최신본"입니다. 증거로는 타임스탬프가 붙은 파일만 인용합니다.
- `capture`는 고정 이름(`play_NN.png`)으로 StreetFestival 폴더에 덮어씁니다. 증거로 쓰려면 새 이름으로 복사해 둡니다.

## 기록 검사 (종료 훅)

```sh
python3 .claude/hooks/production_check.py     # 모든 ArtSource/*/PRODUCTION.md
```

- 테마마다 `<Theme>: PASS` 또는 문제 목록을 출력합니다. 문제가 있으면 종료 코드가 1입니다.
- 같은 스크립트가 Claude Code의 종료 훅으로도 돕니다(`.claude/settings.json`).
  - 이번 대화에서 바뀐 테마만 검사합니다.
  - 기록이 빠졌으면 응답 종료를 최대 3번 막습니다.
  - 백그라운드 검수 에이전트가 도는 동안에는 막지 않습니다.

## git

- 원격은 `wasssupman/BGMaster`(비공개)입니다.
- 커밋에서 빠지는 것: Unity 캐시(`Library/`, `Temp/`, `Logs/`, `UserSettings/`), `*.blend1`, `.claude/settings.local.json`, 훅 상태 폴더.
