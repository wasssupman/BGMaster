# BGMaster: 테마 제작 규칙

Unity 6 URP 게임의 전투 배경 테마를 만듭니다. Blender 5.2는 MCP로 조작하고, Unity 조립은 공용 빌더로 합니다.
스킬 경로는 `.agents/skills/`이고, `.claude/skills`는 이 폴더를 가리키는 링크입니다.

## 1. 절차 고르기 (매번 먼저)

| 요청 | 절차 |
|---|---|
| 새 테마, 새 장면 | `scene-refine`(질문, 세계 구상, 컨셉 승인) → `theme-production`(초안 → 사용자 확인 → 폴리싱) |
| 기존 테마 변경 | `theme-revision` |
| 테마 밖 단일 에셋 | `blender-director`의 `references/generic-asset.md` |

- 프로젝트 관례는 `.agents/skills/blender-director/references/project-overrides.md`에 있고, 범용 팩보다 우선합니다.
- 화풍은 `.agents/skills/blender-director/references/style/style-guide.md`와 그 안의 시안 그림을 따릅니다.

## 2. 테마의 기본 구조 (2026-11-28 사용자 결정)

- **바닥이 곧 세계입니다.** 테마는 100 × 100 m 세계로 짓고, 전투영역은 그 안에 논리적으로만 존재합니다. 전투영역을 테두리나 다른 바닥으로 따로 떼어 놓지 않습니다.
- **전투영역 크기는 사용자가 정합니다.** 최대 30 × 20 m 정도이고, 프롬프트 단계에서 받습니다. 그 위에는 싸움을 막는 프랍을 두지 않습니다. 그 밖의 제한은 두지 않습니다.
- **텍스처는 에셋마다 최대 2k로 칠해서 씁니다.** 팔레트 칸 방식은 되도록 쓰지 않습니다.
- **모든 테마는 연출 장면을 함께 설계합니다.** Timeline과 Cinemachine으로 보여 줄 장면을 정하고, 그 장면에서 보일 메시를 만듭니다.
- **판정은 사용자가 화면을 보고 합니다.** 초안을 보여 드린 뒤, 사용자의 폴리싱 지시로 완성합니다. 중간 검증 에이전트는 두지 않습니다.

## 3. 누가 정하나

| 결정 | 결정자 |
|---|---|
| 컨셉 승인, 초안 확인, 완성 | 사용자 |
| 범위, 배치, 아트 디렉션 변경 | 사용자 |
| 요청 밖의 명백한 버그 | 고치고 "발견 후 수정"으로 보고 |
| 배치·디자인이 바뀌는 발견 사항 | 고치기 전에 사용자에게 질문 |
| 공유 자산(`fest_kit`, 공용 Unity 빌더, 셰이더) | 사용자 |

## 4. 하지 말 것

- 사용자가 보기 전에 "완성됐다"고 말하기
- 캡처 파일을 덮어쓰기 (시각을 붙인 새 파일로 남깁니다)
- 실행 중인 Blender를 공장 초기화하기

## 5. 기계 장치

- **요청 감지:** `.claude/hooks/scene_request.py`. 새 테마 요청으로 보이면 `scene-refine` 안내를 붙입니다.
- `realistic-imagine` 스킬, imaginer·realistic·qa-reviewer 에이전트, 종료 검사(`production_check.py`)는 2026-11-28 사용자 결정으로 쓰지 않습니다. 파일은 `.agents/skills-disabled/`, `.claude/agents-disabled/`, `.claude/hooks/`에 기록으로 남아 있습니다.
