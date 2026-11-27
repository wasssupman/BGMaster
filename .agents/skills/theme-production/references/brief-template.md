# Production Brief: <Theme name>

Run under `theme-production`. Each gate is ticked only with its evidence, in the same edit that logs it,
and with the judge named. Independent reviewers read only what is above the gate log heading.

## Request (user, verbatim)

> <paste the user's words>

## Scene answers

- **Battle area:** <W> × <D> m (set per theme; no fixed size)
- **Required props (user ideas):** ...
- **Place inventory:** at least 30 kinds of things really found in such a place, each with its zone
  (north / south / west / east / overhead); built at G2-G3, or dropped with a reason
- **Exclusions:** ...
- **Time of day / mood:** ...
- **References:** <files or "none">
- **Battle props:** <default set / user's sizes / none>, details in `## Battle props`
- **Fixed conditions kept?** <user's answer>

## Hard rules

These are out of the realistic-imagine debate. Only the user changes them.

1. No people.
2. 1 Blender unit = 1 m = 1 Unity unit.
3. Fixed battle camera `BattleCameraDefaults` (Assets/Art/Themes): perspective, vertical FOV 27°, 48° down, at
   (0, 26, 23.2); ~64 px/m at the arena centre at 1080p. It sees ground only to about x ±15 m at the arena's
   middle, so the West / East strips are narrow on screen. A point at height h shows ~0.9·h m further north at
   screen centre, up to ~1.45·h at the top edge.
4. South (camera side) props ≤ 1.1 m.
5. The battle area holds only the props listed in `## Battle props`; everything else stays out.
6. Individually built theme props on all four sides.
7. <each user exclusion, one per line>

## Battle props

Defaults and build rules: `.agents/skills/blender-director/references/battle-props.md`.
If there are none: "none", with the user's words.

- **Cell:** 1 m; **height limit:** 1.5 m; **initial placement:** the standard table (12 props, 32 cells)
- **Deviations from the defaults:** <none, or the user's words>

| Slot | Prop | Height (m) | Placements `(c, r)` turn | Also in background |
|---|---|---|---|---|
| `1x1_A` | `SM_Battle_1x1_A_<Name>` | | (3, 8) 0°; (25, 3) 0° | |

## Zone map

The zone map replaces the old per-zone layout table, so height rules live here.

| 구역 | 범위 | 높이 규칙 | 상상 | 허용되는 것 | 근거 |
|---|---|---|---|---|---|
| 전투영역 바닥 | | 평평 | 금지(고정) | | |
| 전투영역 프랍 | `## Battle props` | ≤ 1.5 m | 금지(고정) | 목록의 프랍만 | |
| 전투영역 가장자리 | | | | | |
| 북 | | | | | |
| 남 | | ≤ 1.1 m | | | |
| 서 / 동 | | | | | |
| 머리 위 | | 화면에서 전투영역에 걸치면 안 됨 | | | |

`상상` is exactly one of `금지(고정)`, `금지(합의)`, `허용`.

## Final scene prompt

<agreed by realistic-imagine, approved by the user>

## Concept image

Renders/concept_<yyyyMMdd-HHmmss>.png (cite the real file in backticks once it exists). Or: no image, with the user's words.

Reference images attached to the concept request: <files>

Where the image disagrees with the zone map, the zone map wins.

## Brief

- **Type:** environment theme (battle backdrop) built from individual props
- **Target:** Unity 6 URP, PC; fixed battle camera
- **Style:** project style guide `.agents/skills/blender-director/references/style/style-core.md` (S1-S8); theme values in `## Look`
- **Pivot:** floor contact, base centre; prop front faces Blender -Y
- **Export:** one FBX per prop (-Z forward, Y up, baked space transform, unit scale), layout JSON, Unity prefabs
- **Budgets:** per prop S ≤ 150 / M ≤ 600 / L ≤ 1,500 tris; scene ≤ 30,000 tris and ≤ 35,000 GPU verts;
  per frame target ≤ 120,000 verts
- **Active skills:** ...

## Look

The style rules S1-S8 are fixed for every theme. This table holds only what the theme chooses.
Presets: `.agents/skills/blender-director/references/style/moods.md`. Mood is set at G0; the rest is filled
by G3 and kept current. Differences from ApricotHarborPlaza in brightness, colour or time of day are not
violations.

| Item | Value |
|---|---|
| Mood preset (`moods.md`) | |
| Key light (colour, elevation ≥ 40°) | |
| Shade / mid tint | |
| Ink hue (dark tinted, screen luma 25-45) | |
| Emissive / Bloom | |
| Fog | none until the Uber shader has fog |
| Deviations from S1-S8 | none, or the user's words |

## Gates

- [ ] G0 Scene refinement
- [ ] G1 Blockout
- [ ] G2 Props
- [ ] G3 Dressing and light
- [ ] G4 Export
- [ ] G5 Unity
- [ ] G6 QA
- [ ] G7 Hand-off

## Gate log

Entry shapes:

```markdown
- **G0 Scene refinement: PASS (user: "<prompt approval words>"; "<image approval words>")**
  - **Realistic-imagine (text):** 합의 - ...
- **G1 Blockout: PASS (user: "<words>")**
  - **Capture:** `Renders/<file>`
  - **Realistic-imagine (screen):** 위반 0건 - ...
- **G3 Dressing and light: PASS (reviewer: SHIP WITH NOTES)**
- **G4 Export: PASS (measured: FBX check 33/33, scene 9,833 tris)**
- **G6 QA: PASS (reviewer: SHIP)**
  - **Visual QA (independent):** SHIP - ...
  - **Realistic-imagine (screen):** 위반 0건 - ...
```
