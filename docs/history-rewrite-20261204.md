# BGMaster 이력 재작성 (2026-12-04)

사용자 결정("렌더 이력 삭제 ㄱㄱ", 2026-12-04)으로 모든 커밋에서 `ArtSource/*/Renders/`를 지웠습니다(git filter-repo).

- 저장소: `.git` 1.1 GB → 362 MB. 렌더 blob 416개, 741 MB를 지웠습니다.
- 렌더 파일은 각 컴퓨터의 작업 폴더에만 둡니다(`.gitignore`). 기록(PRODUCTION.md)은 파일 이름으로 인용합니다.
- 렌더를 뺀 나머지 파일은 모든 브랜치에서 바이트 그대로입니다(검증함).
- 모든 커밋 해시가 바뀌었습니다. GitHub의 `main`과 `uber-theme-cel`은 강제로 갱신했습니다.
- 다른 컴퓨터의 옛 클론은 다시 받거나 `git fetch` 뒤 새 브랜치로 옮겨야 합니다. 옛 커밋 위에 쌓은 작업은 rebase가 필요합니다.
- 커밋 메시지 안의 해시는 filter-repo가 새 해시로 바꿨습니다.
- 문서 안의 해시는 같은 날 새 해시로 바꿨습니다.
- 게임(dreamsquad)의 `THEME_MANIFEST.json`과 게임 쪽 커밋 메시지에 남은 옛 해시는 아래 표로 찾습니다.

## 옛 해시 → 새 해시

| 옛 | 새 | 커밋 |
|---|---|---|
| `03efb6c` | `e0d696b` | Apricot Harbor Plaza: pin the camera shots the theme was approved with |
| `059eaf8` | `f9cdeb4` | Pipeline redesign: the floor is the world, the user judges the draft |
| `068085b` | `c58aa50` | Style guide: shading back to hard two-tone cel |
| `0e2601a` | `3e7e7d4` | Add Spine 4.3 runtime as embedded packages and character assets |
| `1380ffe` | `9739d0b` | Add theme-production gates G0-G7 and qa-reviewer agent |
| `17095c3` | `70f1e3d` | Style guide: shading back to hard two-tone cel |
| `1a1cd74` | `cf8d2d6` | Fit Sky Island's entrance and sky to the maps' new battle shots |
| `1ef39e2` | `04ec7d9` | Add the cel + outline style guide, wire it into the theme procedures, and bring  |
| `217a8a1` | `f1daf55` | Apricot Harbor: remove the small diamond dots from the plaza floor and the Fishm |
| `2910620` | `78dff98` | Unity 6000.6.8f1: editor version and the packages it updated |
| `29eba54` | `6b84ba1` | Stop check: wait for running reviewers, verify waivers against real user words,  |
| `2d4f29e` | `0f3230d` | Guidelines: floor, props and far layer read as one picture |
| `3086334` | `63f204c` | Battle-area size is a theme setting in the builder, camera and prop kit |
| `3172823` | `46b35d4` | Add the shared Theme Cel shader and move Steampunk to it with no change to the p |
| `381487d` | `6481932` | Apricot Harbor Plaza: add the two cited captures left out |
| `408e607` | `dbf0e27` | Guidelines: hand the look to the makers, not only the prohibitions |
| `4333ba9` | `087797b` | Style guide: add a modern city sheet |
| `49cc4c6` | `1824e3c` | Merge branch 'dryforge/scene-refine-workflow': scene refinement, realistic-imagi |
| `4cb48c2` | `bcad653` | Add UserPromptSubmit hook that points new theme requests to scene-refine |
| `52925f9` | `93134fa` | Theme staging framework and the Sky Island game theme |
| `542c9eb` | `9d63219` | Guidelines: countdown entrance instead of a film-style cinematic |
| `5992278` | `ad232fd` | Add theme-revision procedure |
| `5b069cd` | `53a2334` | Keep the gate log heading unique in the brief template |
| `6698f36` | `66b79fb` | Fix final review findings: template placeholder, G0 logging step, stale referenc |
| `6c040df` | `a6c7c12` | Make the prop kit's hidden-face cull hold for any battle camera pitch 30-90 |
| `6f13b7b` | `20e8621` | Initial commit |
| `7bde91f` | `b9b913e` | Shrink blender-director core; move routing and generic procedure to references |
| `7de4024` | `4ecb543` | Make the perspective battle camera the default for all battle scenes |
| `80b9e72` | `353c627` | Apricot Harbor Plaza as a game theme on the staging framework |
| `80e5e60` | `e7f506a` | Apricot Harbor: blue-grey plaza floor without the blossom medallion, first brief |
| `83b92e7` | `af2c701` | Apricot Harbor 21 x 12 square and its Dreamsquad theme export |
| `85df590` | `2dfb6e2` | Guidelines: drop the N x M battle-prop standard; the battle area stays clear |
| `86578b2` | `9fddb9c` | Add the Steampunk airship-dock battle theme (G0-G7) |
| `8dda314` | `ecde42d` | Editor bridge: drop the ForestSpring commands (the theme was deleted; a fresh ch |
| `9146513` | `094ecca` | Apricot Harbor brief: cite the texture crops with their Renders path |
| `9226b2d` | `0f5b0f3` | Initial project snapshot |
| `9adeb70` | `7d3a474` | Add operations and status docs |
| `9d28655` | `cd2b4e8` | Theme Cel: smooth point-light pools instead of three hard steps |
| `a9901cd` | `b1c7a1b` | Style guide: redraw the sheets after Wanderburg and Lost Castle 2 |
| `ae79c27` | `5d3a6d5` | Make Theme Cel general: theme values as properties, lighting options off by defa |
| `b48b3de` | `f0082d8` | Add project CLAUDE.md with procedure pick, decision rights and never-list |
| `b6f655a` | `ef5cc73` | ModernCity: present-day waterfront square built on the harbor assets |
| `b92453b` | `66fa9f2` | Style guide: drop Wanderburg, Lost Castle 2 is the reference |
| `bc5c569` | `f382308` | Apricot Harbor brief: keep the texture crops off the After line |
| `c03076e` | `b8d38ae` | Ignore dryforge working documents |
| `c4bdb8a` | `05c25f5` | Keep Sky Island as authored; the game owns the map cameras |
| `c914efa` | `f39e31b` | Add scene-refine skill and production brief template |
| `d006408` | `75d86c5` | Move City Festival and Street Festival to the shared Theme Cel shader with no ch |
| `d692fcd` | (빠짐: 렌더만 있던 커밋) |  |
| `e5d935c` | `4a43a23` | Style guide: add Windblown; redraw the sheets after Lost Castle 2 + Windblown |
| `e749473` | `045c371` | Add realistic-imagine skill and imaginer/realistic agents |
| `f1e448a` | `109607b` | Guidelines: the battle-area size is set per theme, no fixed 29 x 12 |
| `f51d386` | `d71f9e1` | scene-refine: build the structure in grey first, paint the concept over it |
| `f856aff` | `cb15511` | subway1: CartoonSubway theme, result of the one-line run |
