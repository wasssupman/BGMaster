# Tripo 소품 갈래와 모바일 예산: 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 하나의 테마 절차(`scene-refine` → `theme-production`)에 Tripo 소품 전략과 모바일 예산을 넣습니다.

**Architecture:**
- **이번 작업은 문서만 고칩니다.**
- **지침:** 참고 문서 하나(`theme-production/references/tripo-props.md`)에 둡니다.
- **예산 숫자:** `CLAUDE.md` §2에만 둡니다.
- **`theme-production`과 `project-overrides`:** 그 둘을 가리키는 줄만 더합니다.
- **메모리:** 부딪히는 메모 네 개를 좁힙니다.

**Tech Stack:** Markdown 스킬 문서, 프로젝트 메모리

**Spec:** `docs/superpowers/specs/2026-12-07-tripo-props-mobile-design.md`

## Global Constraints

- **도구 호출:** Tripo MCP와 Blender MCP 도구는 하나도 부르지 않습니다.
- **예산 숫자:** `CLAUDE.md` §2에만 적습니다. 값은 삼각형 8만, GPU 정점 10만, 텍스처 2048 기준 10장(4096 = 4, 1024 = ¼), 재질은 공용 Theme Cel 셰이더 하나입니다.
- **규칙 값:** 스펙 §6–§7 그대로 옮기고, 규칙을 더하거나 빼지 않습니다.
  - 생성 갈래 두 개: 낮은 면 수 30, 높은 면 수 25
  - 마무리 두 개: Tripo 70(부위 정보가 있으면 30), Blender 0
  - 면 수 출발점
  - 상한 1,500
  - 정점색 (0, 0, 0, 1)
  - 이름: `SM_<T>_<Prop>`, `M_<T>_<Prop>`, `T_<T>_<Prop>.png`
- **문서 언어:** 고치는 파일의 기존 언어를 따릅니다.
  - 영어: `theme-production`, `project-overrides`, 메모리
  - 한국어: `CLAUDE.md`, 새 참고 문서
- **새로 묻는 단계:** 어떤 문서에도 사용자에게 새로 묻는 단계를 넣지 않습니다.
- **바꾸지 않는 파일:** `scene-refine`, `theme-revision`, `theme-deploy`, `generic-asset.md`
- **커밋:** 사용자가 요청할 때만 합니다. 요청이 있으면 새 브랜치 `tripo-props-mobile`에서, 각 작업이 이름을 댄 파일만 `git add`합니다. 작업 트리에 관련 없는 변경이 있습니다.

## Review Focus

다음 테마를 돌리는 에이전트를 기준으로 봅니다.

1. **옛 규칙이 남는 경우:** 메모의 "DREAM이 CLAUDE.md보다 우선", "예산으로 줄이지 말 것", "Codex 외 예외 없음"이나 overrides의 "no fixed budgets"가 남으면 에이전트가 옛 규칙을 따릅니다(Task 3·4 확인 단계, Task 5).
2. **예산 숫자가 두 곳에 있는 경우:** 한 곳만 고쳐져 어긋납니다(Task 3 확인 단계).
3. **막혔을 때 갈 곳이 없는 경우:** 기준에 갈 곳이 빠져 있으면 에이전트가 사용자에게 묻습니다(Task 1 확인 단계).
4. **절 이름과 링크가 어긋나는 경우:** 스킬 문서가 인용한 절 이름이 지침 문서에 없으면 에이전트가 길을 잃습니다(Task 2 확인 단계).
5. **목표 면 수의 근거가 없는 경우:** 면 수 출발점이 지침에 없으면 생성 갈래와 마무리의 `face_limit`을 정할 수 없습니다(Task 1 확인 단계).

---

### Task 1: 지침 문서 `tripo-props.md`

**Files:**
- Create: `.agents/skills/theme-production/references/tripo-props.md`

**Interfaces:**
- Produces: 다른 문서가 인용하는 절 이름
  - `## 나누는 순서`
  - `## 형태 만들기`
  - `## 위치·모양 확인`
  - `## 마무리`
  - `## 공통 규칙`
  - `## 첫 시험`
  - `## 참고 크레딧`
  - `## 기본 경로 (시험 뒤 기입)`

- [ ] **Step 1: 문서를 씁니다.** 스펙 §6–§7을 에이전트용 지침으로 옮기고, 규칙은 더하지도 빼지도 않습니다.

  맨 앞에는 두 줄을 둡니다.
  - 판단은 이 문서의 기준대로 에이전트가 하고, 사용자에게 새로 묻지 않습니다. 판단과 이유는 `PRODUCTION.md` 표에 남기고 초안 보고에 적습니다.
  - 크레딧은 결과를 바꾸는 곳에 씁니다. 마무리는 위치·모양이 확인된 소품에만 합니다.

  넣어야 할 사실:
  - **나누는 순서:** 스펙 §6의 판정 순서 표와 애매한 것 처리
  - **형태 만들기:** 스펙 6.1 전부
    - 면 수 출발점(15% 이상 3,000–6,000, 5–15% 800–2,000, 5% 미만 300–800)과 "합계가 예산 안"
    - Codex 요청문 조건(칠한 명암, 그림자 없음, 실패하면 Blender)
    - 생성 갈래 표(두 갈래의 매개변수, 참고 크레딧, 결과 형식)와 공통 매개변수, v3.5, `delight`, Smart Mesh의 자리
    - 받기(모델 ID와 `parts_known` 기록)
    - 임시 맞춤: 테마 `Source/<theme>_tripo_post.py`, 본보기 `ArtSource/SkyIsland/Source/sky_tripo_post.py`, 정점색 (0, 0, 0, 1)
  - **위치·모양 확인:** 스펙 6.2
  - **마무리:** 스펙 6.3
    - Tripo 마무리의 호출 순서(`parts_known`이면 분할 건너뜀)
    - Blender 마무리(collapse, 텍스처가 일그러지면 굽기)
    - 공통 후처리와 이름 규칙
    - 정점색을 쓰는 이유(`ThemeSceneBuilder.cs:216-219`, `ThemeSway.hlsl:8`)
    - 셀 띠는 4단계 Unity에서 보고, 깨지면 면 수를 올리거나 갈래를 바꿈
  - **공통 규칙:** 스펙 6.4
    - 작업 복구
    - 상한 1,500(초안·폴리싱·수정 합산, 사용자 지시가 우선)
    - 플랜이 꺼진 신호 두 가지와 할 일
    - 기록 표의 칸
  - **첫 시험:** 스펙 §7(같은 목표 면 수로 비교, 약 280)
  - **참고 크레딧:** HD v3.1 15, 쿼드 +5, 2K +10, HD v3.5 30, 부위 나누기 40, Smart Low Poly 30, P1 35, P2 100. 출처는 Tripo `credit-rules.md`(2026-12-02)와 가격 페이지(2026-12-07)이고, "참고값"이라고 적습니다.
  - **기본 경로 (시험 뒤 기입):** 빈 표. 칸은 소품 크기·종류, 생성 갈래, 마무리, 근거.

- [ ] **Step 2: 확인합니다**
  - 실행: `grep -n "1,500\|v3.1-20260211\|quad: true\|parts_known\|admission_unconfirmed\|concurrency_limit_reached\|3,000–6,000" .agents/skills/theme-production/references/tripo-props.md`
    - 기대: 일곱 개 모두 나옴
  - 실행: `grep -n "묻" .agents/skills/theme-production/references/tripo-props.md`
    - 기대: "새로 묻지 않습니다"뿐
  - 기준 하나하나에 막혔을 때 갈 곳이 적혀 있는지 눈으로 확인합니다.

- [ ] **Step 3: 커밋** (요청 시)

### Task 2: `theme-production` 스킬

**Files:**
- Modify: `.agents/skills/theme-production/SKILL.md`
  - 22–34행: 2단계
  - 35–45행: 3단계
  - 46–51행: 4–5단계

**Interfaces:**
- Consumes: Task 1의 경로와 절 이름

- [ ] **Step 1: 고칩니다** (영어, 기존 문체)
  - **2단계, 24행 뒤:** `- Split the place inventory into Tripo and Blender with references/tripo-props.md ("나누는 순서"), and make each Tripo prop's shape there ("형태 만들기"). The calls in that file are yours to make; log them, don't ask.`
  - **30–32행 끝:** `Tripo props are the exception: Codex paints their reference image and Tripo paints the texture (references/tripo-props.md).`
  - **3단계, 마지막 줄 뒤:** `- After placement, check each Tripo prop's position and shape in the battle camera against the concept, then finish it ("위치·모양 확인", "마무리"). The first theme that uses Tripo runs "첫 시험" there first.`
  - **4단계 끝:** `Measure the mobile budget (CLAUDE.md §2) and look at the Tripo props' cel bands in the battle view.`
  - **5단계를 이렇게 바꿉니다:** `**Show the draft to the user**: the captures, what is still rough, the budget numbers next to the budget, Tripo credits used, and the list of calls you made (from the PRODUCTION.md table). The user decides what to polish.`

- [ ] **Step 2: 확인합니다**
  - 실행: `grep -c "tripo-props.md" .agents/skills/theme-production/SKILL.md`
    - 기대: 3 이상
  - 절 이름 다섯 개(`나누는 순서`, `형태 만들기`, `위치·모양 확인`, `마무리`, `첫 시험`)를 하나씩 `grep -n "^## <이름>" .agents/skills/theme-production/references/tripo-props.md`로 찾습니다.
    - 기대: 다섯 개 모두 나옴
  - 실행: `grep -n -i "ask" .agents/skills/theme-production/SKILL.md`
    - 기대: 7단계의 배포 질문과 새 줄의 "don't ask"뿐

- [ ] **Step 3: 커밋** (요청 시)

### Task 3: `CLAUDE.md` §2와 `project-overrides.md`

**Files:**
- Modify: `CLAUDE.md` (§2, "텍스처는 에셋마다 최대 2k" 줄 뒤)
- Modify: `.agents/skills/blender-director/references/project-overrides.md`
  - 13행: Textures
  - 21행: Performance

- [ ] **Step 1: `CLAUDE.md` §2에 두 항목을 넣습니다**
  ```markdown
  - **모바일 예산 (2026-12-07 사용자 결정, 기기 측정 뒤 수정 전제).**
    - 테마 장면 합계(놓인 개수만큼, 패스는 한 번)로 삼각형 8만, GPU 정점 10만 이하입니다.
    - 텍스처는 2048 × 2048 기준 10장 이하입니다(4096 = 4장, 1024 = ¼장). 재질은 공용 Theme Cel 셰이더 하나입니다.
    - 초안 보고에 예산과 나란히 적습니다. 넘치면 에이전트가 맞추고, 못 맞추면 이유를 적어 보여 드립니다.
  - **독립 소품은 Tripo로 만듭니다 (2026-12-07 사용자 결정).**
    - 형태 만들기 → 위치·모양 확인 → 마무리 순서이고, 마무리 크레딧은 확인된 소품에만 씁니다.
    - 텍스처는 Tripo가 칠하고 색을 맞춰 씁니다(참조 그림은 Codex).
    - 지침은 `.agents/skills/theme-production/references/tripo-props.md`입니다. 판단은 에이전트가 지침대로 하고, 사용자에게 새로 묻지 않습니다.
  ```
- [ ] **Step 2: `project-overrides.md` 두 줄을 고칩니다**
  - **Performance(21행):** `| Performance | tri budgets per tier | the mobile budget in CLAUDE.md §2 (user, 2026-12-07); report it with the draft |`
  - **Textures(13행 끝):** `; Tripo props: Tripo's texture from a Codex reference image, colour-corrected and shrunk to screen size (theme-production/references/tripo-props.md)`
- [ ] **Step 3: 확인합니다**
  - 실행: `grep -rn "no fixed budgets" .agents CLAUDE.md`
    - 기대: 결과 없음
  - 실행: `grep -rn "8만\|80,000\|80k" CLAUDE.md .agents`
    - 기대: `CLAUDE.md`에만 있음
- [ ] **Step 4: 커밋** (요청 시)

### Task 4: 메모리

**Files:** 저장소 밖 `/Users/sy/.claude/projects/-Users-sy-dev-BGMaster/memory/`
- Modify: `dream-arena-pipeline.md`, `MEMORY.md`, `skyisland-quality-over-lowpoly.md`, `director-led-theme-pipeline.md`, `all-images-via-codex.md`

- [ ] **Step 1: 고칩니다**
  - **`dream-arena-pipeline.md`:**
    - description과 "How to apply"를 "SkyIsland (2026-12-02) only"로 좁힙니다.
    - 이 줄을 더합니다: "2026-12-07: the Tripo part was folded into the standard pipeline (`theme-production/references/tripo-props.md`); new themes follow CLAUDE.md."
    - `MEMORY.md`의 그 줄도 같은 뜻으로 바꿉니다.
  - **`skyisland-quality-over-lowpoly.md`:** "(and DREAM-docx maps unless the user says otherwise)"를 지웁니다.
  - **`director-led-theme-pipeline.md`:** "Keep numbers only for the battle area."를 다음으로 바꿉니다: "Numbers: the battle area, and the mobile budget in CLAUDE.md §2 (2026-12-07)."
  - **`all-images-via-codex.md`:** "There is no exception." 뒤에 더합니다: "Exception (user, 2026-12-07): Tripo props' textures are painted by Tripo from a Codex reference image; scripts only colour-correct and shrink them."
- [ ] **Step 2: 확인합니다**
  - 실행: `grep -n "docx wins\|DREAM-docx maps" /Users/sy/.claude/projects/-Users-sy-dev-BGMaster/memory/*.md`
  - 기대: 결과 없음. 남더라도 "SkyIsland only" 문맥 안에만 있어야 함

### Task 5: 전체 점검

- [ ] **Step 1: 남은 충돌을 찾습니다**
  - 실행: `grep -rn "no fixed budgets\|There is no exception\|docx wins over CLAUDE" CLAUDE.md .agents /Users/sy/.claude/projects/-Users-sy-dev-BGMaster/memory`
    - 기대: 남은 줄은 위의 예외나 SkyIsland 한정 문맥 안에만 있음
  - 실행: `grep -rln "tripo-props.md" CLAUDE.md .agents`
    - 기대: 세 파일이 나옴. `CLAUDE.md`, `theme-production/SKILL.md`, `project-overrides.md`
- [ ] **Step 2: 스펙 대조:** 스펙 §8 표의 행마다 해당 Task가 끝났는지 표시하고, 빠진 것이 있으면 고칩니다.
