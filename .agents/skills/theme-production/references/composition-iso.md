# 아이소 구도

맵 구도는 테마를 시작할 때 사용자가 고릅니다(2026-12-11 사용자 결정). **스탠다드**는 지금까지의 곧은 전투 카메라이고, **아이소**는 카메라를 수평으로 돌려 싸움 길이 화면을 비스듬히 가로지르는 구도입니다(CityDream이 첫 예). 절차는 같고, 이 문서는 아이소에서 달라지는 것만 적습니다.

- **표시:** 테마 폴더에 `ArtSource/<Theme>/Source/composition.json`이 있으면 아이소입니다. 없으면 스탠다드이고 이 문서를 읽지 않습니다.
- **값:** `Tools/Composition/iso.json`. 내려다보는 각 45°, 수평 회전 30°, 렌즈 22°, 보드 21 × 12(사용자 확정, 2026-12-11).
- **근거와 계산:** `reports/맵 구도 타입별 파이프라인 재구성.md`.

## 1. 시작

- `scene-refine` 2단계에서 아이소를 고르면 `Tools/Composition/iso.json`을 `ArtSource/<Theme>/Source/composition.json`으로 복사합니다. 그 뒤 모든 단계가 이 사본을 읽습니다.
- 사본은 고정입니다. 나중에 프로필이 바뀌어도 사본을 고치지 않습니다. Unity 빌더는 버전 차이를 로그에만 남깁니다(`ThemeStageKit.LogProfileDifference`).
- 전투영역은 21 × 12를 권합니다. 30 × 20이면 카메라가 약 94 m 떨어지고 화면 축척이 30 px/m로 떨어집니다.
- **판을 한쪽으로 늘릴 때**(테마는 제자리): 사본의 `board`를 새 크기로, `boardCenter`에 판 중심이 세계 원점에서 떨어진 거리(Blender x, y = 게임 x, z, m)를 적습니다. 카메라, 정밀도 구역, 게임 빌더의 내용 위치(`OriginCell`)가 이 값을 따릅니다. 게임 `MapTheme`은 새 가로 하나만 선언합니다(`compactBoardWidth`는 가운데 맞춤이라 쓰지 않음). 예: CityDream 29 × 12, `boardCenter` [4, 0].
- 카메라는 사본의 `board`에 맞춥니다. 전투영역이 21 × 12가 아니면 복사할 때 한 번 `board`를 전투영역으로 고칩니다. 게임은 맵마다 가로를 정하므로(1–128칸), 배포 때 그 크기의 맵이 필요합니다(`theme-deploy` 확인 4).
- **게임 배포:** 게임은 맵 샷의 수평 회전(`MapCameraShot.yawDegrees`)과 맵별 그림자 거리(`MapCameraSettings.shadowDistance`)를 지원합니다(dreamsquad master `7d41a3f20`, 2026-12-11). 게임 맵툴은 샷의 최종 각도가 허용 범위를 벗어나면 맵 배포를 막고, `shot.screenX`는 .5만 받습니다. 게임 맵툴은 테마의 구도 샷과 그림자 거리를 맵의 기본값으로 채우고, 허용 범위 안에서 조정할 수 있으며, 다르면 표시합니다(2026-12-12; 6절).
- **게임에 넘기는 구도:** 게임용 빌드의 `EXPORT.json`에 `"composition": {"id", "version", "shot": {pitch, yaw, fov, framingFov, margin, verticalMargin, screenY, screenX}, "pitchTolerance", "yawTolerance"}`를 넣고, `export_game_theme.py`가 THEME_MANIFEST로 옮겨 적습니다(`ThemeStageKit.CompositionForExport`, `theme-deploy` 확인 4; 본보기 `CityDreamGame.cs`). 없으면 게임은 그 테마를 스탠다드로 봅니다. 게임 맵툴은 이 `shot`을 배치·전투·결과 세 샷의 기본값으로 넣고, 허용 범위도 이 값으로 검사합니다. 그림자 거리는 구도 밖, 최상위 `shadowDistance`로 같이 갑니다(장면 카메라의 값).

## 2. 카메라 (테마 안에 식을 쓰지 않음)

- **Blender:** `composition.py`를 불러 `CAM_Battle`을 놓습니다.
  ```python
  import importlib.util, sys
  from pathlib import Path
  sys.dont_write_bytecode = True                      # fest_kit's __pycache__ is tracked in git: do not rewrite it
  ROOT = Path(__file__).resolve().parents[3]           # the script lives in ArtSource/<Theme>/Source/

  def _load(name, path):
      spec = importlib.util.spec_from_file_location(name, path)
      mod = importlib.util.module_from_spec(spec)
      spec.loader.exec_module(mod)
      return mod

  fest_kit = _load("fest_kit", ROOT / "ArtSource/StreetFestival/Source/fest_kit.py")
  composition = _load("composition", ROOT / "Tools/Composition/composition.py")
  COMP = composition.load(theme="<Theme>")             # or composition.load(path=...) for a copy elsewhere
  fest_kit.set_arena(W, D)                             # fest_kit's arena values for its prop helpers; places no camera
  composition.apply_blender(cam_obj, COMP, 1920 / 1080)  # location, rotation, vertical lens
  ```
  - 카메라는 `fest_kit.battle_camera_location()`이 아니라 `apply_blender`로 놓습니다.
  - `HLP_BattleArea`(전투영역 크기의 숨은 평면, 원점 중심)는 테마 스크립트가 직접 만듭니다.
- **Unity:** 구도 파일의 샷을 게임처럼 맞춘 뒤, 테마 장면 좌표로 옮깁니다(보드 중심이 원점, 내용이 y축으로 180° 돈 장면).
  ```csharp
  var c = ThemeStageKit.LoadComposition("ArtSource/<Theme>/Source/composition.json");
  FloorPaintKit.ApplyGameShot(cam, c["battle"], aspect, new Vector3((c.BoardWidth - 1) * .5f, 0f, (c.BoardHeight - 1) * .5f), 180f,
                              c.BoardWidth, c.BoardHeight);
  ```
  - 렌즈, 클리핑, 안티에일리어싱, Cinemachine 처리는 테마 빌더가 합니다. `PlazaCameraFraming`은 곧은 카메라용이라 끕니다.
  - 그림자 거리도 테마 빌더가 장면 카메라에 둡니다: `ThemeStageKit.SceneShadowDistance(cam, ThemeStageKit.ShadowDistanceFor(c))`.
  - 예: `CityDreamBuilder.IsoFrame`, `ApplyIso`, `BuildAll`.
- **캡처:** 4:3, 16:9, 21:9 세 장을 찍습니다(`FloorPaintKit.Aspects`). 21 × 12에서는 세 화면비의 카메라 위치가 같습니다.

## 3. 크기 감각

- 아이소는 스탠다드 게임 샷보다 땅을 약 2배 넓게, 모든 것을 약 70 % 크기로 봅니다.
  - 보이는 땅: 16:9 51 × 34 m, 21:9 67 × 34 m.
  - 화면 축척: 1080p 보드 중심에서 약 46 px/m(스탠다드 게임 전투 샷은 66).
- 가는 부재는 화면에서 2 px 이상이어야 합니다. 46 px/m에서 약 5 cm입니다.
- 유닛도 작게 보입니다. BGMaster에서 캐릭터를 올려 볼 때는 게임 리그 배율의 1.4배로 봅니다(사용자, 2026-12-11: "테스트로 그냥 보는것뿐임"). 게임의 유닛 배율 요구가 아닙니다. 예: `CityDreamBuilder -cityDreamUnits`.

## 4. 단계별로 달라지는 것

| 단계 | 아이소에서 |
|---|---|
| 세계 구상 | 화면 구역과 방위의 대응: 화면 위·왼쪽은 보드 뒤(북), 오른쪽 위는 보드 동쪽 끝, 아래·오른쪽은 앞(남), 왼쪽 아래는 서쪽 가까운 쪽. 사용자에게는 화면 말로 적습니다. |
| 구조 블록아웃 | 둘 다 렌더를 보고 판단합니다(도구 없음). ① **가림:** 카메라는 보드의 남서쪽 바깥에 섭니다. 화면에서 보드보다 아래에 그려지는 것(보드의 남쪽, 서쪽 끝 가까이)이 보드를 가릴 수 있고, 45°로 내려다보므로 높이 h인 것은 그 뒤 바닥을 약 h만큼 가립니다. 숨은 `HLP_BattleArea`를 잠깐 보이게 해서 렌더하고, 그 위를 덮는 것이 없는지 봅니다. 화면 위쪽(보드의 북쪽, 북서쪽)은 보드 뒤라 높아도 됩니다. ② **해 시험:** 카메라가 보는 세 면(윗면, 남쪽 면, 서쪽 면)의 밝기가 서로 달라지는 해 방향을 고릅니다. 시작점은 CityDream의 남쪽 해(장면에서 해로 향하는 방향 (0.3, −0.85, 0.7), 약 38° 위)로, 윗면과 남쪽 면이 밝고 서쪽 면이 그늘입니다. 아이소 테마는 그림자를 화면 끝까지 드리우므로("빛과 그림자") 키 큰 것의 그림자가 보드를 덮지 않게 합니다. |
| 컨셉(Codex) | 요청문에 두 줄을 넣습니다. 카메라가 보는 면은 윗면과 두 옆면입니다. 방향이 있는 물체(버스 문, 가게 앞)는 카메라 쪽을 향합니다. 화풍 시트는 정면 하이앵글 그림이므로 "구도는 구조 렌더를 따른다"고 적습니다. |
| 소품 | 카메라가 보는 두 옆면을 앞면만큼 만들고 칠합니다. 목표 면 수 표는 "화면 높이 %" 기준이라 그대로 쓰되, 같은 물체가 한 칸 낮아집니다. |
| Tripo 참조 그림 | 카메라가 보는 두 옆면이 그림의 앞쪽에 오게, 놓일 방향을 기준으로 앞을 정합니다. |
| 안 보이는 면 | 지울 수 있는 것은 뒤 두 면과 밑면입니다. 21:9 화면 왼쪽 끝은 시선이 보드 축에서 5.6°밖에 벗어나지 않으므로, 옆으로 돌려 놓은 소품의 뒷면은 남깁니다. `fest_kit.Prop`의 면 지우기는 카메라가 남쪽이라고 가정하므로 `FEST_KEEP_HIDDEN=1`로 끕니다. |
| 정밀도 구역 | `composition.seen(points, COMP)`로 정합니다. 땅에서 4 m 여유를 둡니다(게임이 허용 범위 안에서 카메라를 조정해도 되게). 구역은 돌아간 사다리꼴이고 넓이가 약 2배입니다. 주는 점만 시험하므로, 큰 것(바닥, 벽, 물)은 모서리만 주지 말고 면 위에 몇 m 간격으로 점을 뿌려 줍니다. 모서리가 모두 화면 밖이어도 면은 화면을 지날 수 있습니다. |
| 카메라를 향한 판 | 빛 번짐, 안개, 김 같은 판의 회전은 `composition.card_yaw(COMP)`, 기울기는 `card_tilt(COMP)`로 정합니다. |
| 빌보드 | 두지 않습니다. 게임 빌보드는 돌린 카메라를 보고 서지만(`7d41a3f20`), 테마 빌보드의 그리는 순서가 아직 게임의 남은 일입니다(dreamsquad `docs/follow-ups.md` 53번; 게임 세션 요청으로 유지). |
| 바닥 칠 | `Tools/FloorPaint` 명세 값만 다릅니다: 범위 약 70 × 35 m, `yaw −30`, 4096 × 2048. 접지 어둠은 칠이 맡습니다(투사 그림자는 게임의 그림자 거리에 달림). |
| 빛과 그림자 | 보이는 바닥이 카메라에서 멀어(21 × 12: 50–74 m, 29 × 12: 60–89 m) 공용 그림자 거리 50 m로는 화면에 투사 그림자가 없습니다. **그림자 거리는 테마가 정합니다(사용자 2026-12-12).** 테마 빌더가 구도 파일에서 계산한 값(`ThemeStageKit.ShadowDistanceFor`: 화면 맨 위 바닥의 시야 깊이 ÷ 0.9, 10 m 단위 올림; 21 × 12 = 90 m, 29 × 12 = 100 m)을 장면 카메라에 둡니다(`ThemeStageKit.SceneShadowDistance`, `ThemeShadowDistance`). 장면, 초안 캡처, 게임 캡처가 이 값으로 그려지고, 게임 맵툴은 이 값을 맵의 기본값으로 받습니다(`EXPORT.json` → THEME_MANIFEST `shadowDistance`). 넓은 화면의 위쪽 모서리는 이 값으로도 흐려집니다. URP가 그림자를 카메라에서의 직선거리로 흐리기 때문이고(CityDream 100 m: 위쪽 모서리 4:3 약 32 %, 16:9 약 53 %, 21:9 약 89 %, 위쪽 가운데 약 4 %), 승인 화면도 같습니다. 기준은 그대로 둡니다(사용자 2026-12-12). 공용 파이프라인 설정(50 m)은 바꾸지 않습니다. 다른 거리를 시험해 보고 싶으면 그 값을 테마 빌더에 넣어 장면을 다시 빌드하고 보여 드립니다. 메모리에서만 바꿔 찍은 모습을 게임 규칙으로 넘기지 않습니다(CityDream: 12-11 시험 90 m가 장면에 없이 게임으로만 갔다가, 장면에 맞추면서 그림자가 사라졌음). 긴 그림자를 칠로 그리지 않습니다(2026-12-07). 한 화면에 점광이 많아지니 바닥 웅덩이는 칠로 그립니다. 이전 테마의 화면 외곽선은 시야 깊이 68 m 너머(화면 위쪽 약 20 %)에서 사라지고(`HarborInk.shader`), 새 테마의 모델 외곽선(`HullInk`)은 거리와 상관없이 같은 굵기입니다. |
| 카운트다운 등장 | 먼 쪽(화면 오른쪽 위)에서 대각선으로 오는 길이 잘 읽힙니다. 움직임(문 열림 등)은 카메라가 보는 두 면에 둡니다. 아이소 맵은 배치·결과 샷도 전투 샷과 같은 값이라(사용자, 2026-12-11), 일반전 카운트다운(배치 샷)과 랭크전(전투 샷) 모두 이 한 샷으로 보입니다. |
| 예산 | 숫자는 CLAUDE.md §2 그대로입니다. 초안 보고에 보이는 땅 넓이와 화면 축척을 함께 적습니다. 참고(규칙 아님): CityDream은 삼각형 54.7k, 정점 78.9k, Tripo 나무 6그루가 정점의 27 %, 건물 줄 16.4k, 가로등 7.4k, 버스 1.6k, 텍스처 7.6장(바닥 칠 2장). |

## 5. 추천 기준 (구도 질문의 추천값)

- 아이소를 추천하는 경우:
  - 새 맵이거나, 대상 맵의 카메라를 이 구도로 바꿔도 됩니다(새 아이소 맵은 게임 세션과 메시지로 정합니다, 사용자 2026-12-11).
  - 장소가 길게 뻗어 있고(거리, 부두, 다리), 옆면이 보여야 하는 건물이 한두 쪽에 서고, 주인공이 그 길을 따라 멀리서 옵니다.
- 스탠다드를 추천하는 경우: 광장처럼 둘레가 고른 곳, 21 × 12보다 큰 전투영역, 긴 투사 그림자가 그림의 중심인 곳.

## 6. 게임이 카메라를 조정해도 되는 범위

"카메라는 게임 것이고, 카메라가 바뀌어도 테마를 다시 빌드하지 않는다"(2026-12-03)와 아이소가 각도를 굽는 것 사이의 선입니다. `iso.json`의 `tolerance`에 있습니다.

- **수평 회전 ±5°, 내려다보는 각 ±5°:** 됩니다. 정밀도 구역의 4 m 여유가 이를 덮습니다.
- **당기기:** 자유입니다. **밀기:** 4 m 여유까지입니다.
- **넘는 경우:** 구도 변경입니다. `theme-revision`으로 구도 파일을 바꿔 다시 빌드합니다.
- 아이소 맵의 배치·결과 샷은 전투 샷과 같은 값입니다(사용자, 2026-12-11). 게임 맵툴이 테마 구도의 샷을 세 샷에 복사합니다.
- **테마 값은 기본값입니다(2026-12-12 사용자, 게임 세션과 합의).** 게임 맵툴은 테마를 고르면 구도 샷과 그림자 거리를 채우고, 기획자가 이 범위 안에서 조정할 수 있습니다. 테마 기본값과 다른 값은 맵툴이 표시합니다. 범위 끝 각도의 화면 채우기와 그림자는 BGMaster가 검사하지 않고 맵툴과 기획이 맡습니다(사용자: "결국 사람 눈이 최종적으로 확인한다").

## 7. 구도에 묶이는 자산

- **다른 구도에서 다시 써도 되는 것:** 닫힌 메시. Tripo 원본(후처리는 면을 줄이기만 함)과 뒷면까지 만든 Blender 메시입니다.
- **구도에 묶이는 것:** 보이는 면만 만든 메시(예: CityDream 버스), 카메라를 향한 판, 바닥 칠 범위.
- `PRODUCTION.md` 자산 표에 어느 쪽인지 적습니다.
- 소품 크기 과장(CityDream의 1.35배)은 그 테마의 화풍 선택이지 구도 규칙이 아닙니다.

## 하지 말 것

- 테마 스크립트에 카메라 식, 여백 상수, 각도 상수를 새로 쓰기. 구도 파일과 `composition.py`, `ThemeStageKit`을 씁니다.
- 범용 `isometric-style` 스킬의 정사영 카메라(54.736° / 30° 등)를 쓰기. BGMaster 아이소는 원근이고 구도 파일의 값입니다.
- 테마의 `composition.json`을 프로필에 맞춰 고치기.
