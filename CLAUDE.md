# BGMaster: 테마 제작 규칙

Unity 6 URP 게임의 전투 배경 테마를 만듭니다. Blender 5.2는 MCP로 조작하고, Unity 조립은 공용 빌더로 합니다.
스킬 경로는 `.agents/skills/`이고, `.claude/skills`는 이 폴더를 가리키는 링크입니다.

## 1. 절차 고르기 (매번 먼저)

| 요청 | 절차 |
|---|---|
| 새 테마, 새 장면 | `scene-refine`로 시작한 뒤 `theme-production`(관문 G0~G7) |
| 기존 테마 변경 (작은 변경, 텍스처만 바꾸는 것 포함) | `theme-revision` |
| 테마 밖 단일 에셋 | `blender-director`의 `references/generic-asset.md` |

- 프로젝트 관례는 `.agents/skills/blender-director/references/project-overrides.md`에 있고, 범용 팩보다 우선합니다.
- 전투영역에 놓을 N×M 칸 테마 프랍은 모델링 전에 반드시 묻습니다. 질문, 기본값, 이름·칸 좌표·식별 규격은 `.agents/skills/blender-director/references/battle-props.md`에 있고 모든 테마가 같은 규격을 씁니다.
- 새 테마는 G0(최종 프롬프트와 컨셉 이미지 승인) 전에 모델링하지 않습니다.
- 화풍(셀 셰이딩 카툰 + 진한 잉크 아웃라인)은 `.agents/skills/blender-director/references/style/style-core.md`의 규칙 S1~S8을 따릅니다. 모든 테마 작업에서 먼저 읽고, 역할별 문서는 그 안의 목록에서 고릅니다. 밝기·색·시간대는 테마가 정합니다. 규칙 변경은 사용자가 정합니다.

## 2. 누가 정하나

| 결정 | 결정자 |
|---|---|
| 관문 통과 | 관문별 판정자(사용자 / 독립 검수 / 측정 수치). 작성자는 기록만 합니다. |
| 범위, 배치, 아트 디렉션 변경 | 사용자 |
| 스킬 규칙이나 브리프에서 벗어나기 | 사용자 |
| 요청 밖의 명백한 버그 | 고치고 "발견 후 수정"으로 보고 |
| 배치·디자인이 바뀌는 발견 사항 | 고치기 전에 사용자에게 질문 |
| 공유 자산(`fest_kit`, 공용 Unity 빌더, 셰이더) | 사용자 |
| 검증 생략 | 사용자. 원문을 따옴표로 기록: `**Verification skipped (user instruction):** "<원문>"` |
| 일부만 고친 지적 | 최대 3회까지 계속 고치고, 남은 것은 보고 |
| realistic과 imaginer의 불일치 | imaginer 안, 기록 |

## 3. 현실·상상 검증 (`realistic-imagine`)

- 목적: 상상해도 되는 곳과 상상하면 안 되는 곳을 나눕니다. 전투영역 도로 위의 문양이나 의미 없는 횡단보도 같은 것을 막습니다.
- 에이전트: `imaginer`는 제안하고, `realistic`은 상식선에서 의견을 냅니다(차단자 아님). 둘 다 Opus입니다.
- 사용자의 고정 조건과 금지 항목은 토론 밖입니다. "imaginer 우선"은 그 바깥에서만 적용됩니다.
- 구역표가 컨셉 이미지보다 우선합니다.
- 실행 시점: 장면 구체화, G1 블록아웃, G6 최종, 화면에 보이는 변경이 있는 수정

## 4. 하지 말 것

- 자기 작업에 PASS나 QA 판정을 쓰기, 사용자가 말하지 않은 생략 줄을 쓰기
- 증거 파일을 덮어쓰거나 재사용하기, 변경 가능한 `unity_view.png`를 인용하기
- 브리프와 주석을 갱신하기 전에 독립 검수를 시작하기
- 검수 결과를 읽기 전에 "판정이 나왔다"거나 "끝났다"고 말하기
- 실행 중인 Blender를 공장 초기화하기

## 5. 기계 장치 (이것뿐)

- **종료 검사:** `.claude/hooks/production_check.py`. 브리프 기록이 빠졌는지 확인하고, 검수를 기다리는 동안은 보류합니다. 수동 실행은 `python3 .claude/hooks/production_check.py`입니다.
- **요청 감지:** `.claude/hooks/scene_request.py`. 새 테마 요청으로 보이면 `scene-refine` 안내를 붙입니다.
- 배치 수치(남쪽 높이 1.1 m, 전투영역 침범, 머리 위 투영)는 눈 검수로 봅니다. 측정 스크립트는 사용자가 빼기로 한 것이니 다시 넣지 않습니다.
