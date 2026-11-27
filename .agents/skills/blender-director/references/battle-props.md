# Battle props (N × M)

Theme props that stand **inside** the battle area, placed on a cell grid for a defense-type game. They come
from the same theme as the backdrop, and the same prefab may also be placed in the background zones.

## The question (ask before any modelling)

Ask in Korean, through AskUserQuestion, with the defaults as the recommended option:

> 전투영역에 놓을 테마 프랍(N × M 칸)을 어떻게 할까요?

- **기본 세트 (권장)**: every default below
- **크기·종류 지정**: the user gives the sizes, kinds or counts; the rest stays at the defaults
- **이번 테마는 없음**: write "none" with the user's words; the battle area then stays clear

If the request already names sizes or props, offer two options instead: **요청한 것만 (권장)**, every other
item at its default, and **기본 세트에 더하기**. Ask what is missing: count, height, background reuse.
A partial set uses its own slots in the standard table; a size that is not in the table gets cells the user
approves.

Then propose theme-fitting props for the chosen sizes. The user approves the list with the scene prompt
(new theme) or before modelling (existing theme, single asset). Record all of it under `## Battle props`.

| Where | When it is asked |
|---|---|
| New theme | `scene-refine` step 2, question 2 |
| Existing theme with no `## Battle props` section | `theme-revision` step 1, when the request concerns battle props |
| Single battle prop outside a theme | `blender-director` step 1, before the brief of `generic-asset.md` |

## Defaults (tunable; the user's answer replaces them)

| Item | Default |
|---|---|
| Cell | 1 m × 1 m; grid aligned to the battle area `W × D` of the brief (`W × D` cells; for example 29 × 12 m = 29 × 12 cells) |
| N × M | N = width, left-right on screen (Blender X); M = depth, up-down on screen (Blender Y) |
| Set | 6 kinds: 1×1 two, 2×1 two, 2×2 one, 3×2 one |
| Height | ≤ 1.5 m (it hides about 1.35 m of the floor behind it at screen centre); ≤ 1.1 m if the prop is also used in the south zone |
| Initial placement | each kind twice = 12 props, 32 cells, about 9 % of the area; never over 15 % |
| Clear route | at least one unbroken route 2 cells wide from the left edge to the right edge |
| Border | the outermost ring of cells stays empty |
| Turn | 0 / 90 / 180 / 270°; an N×M prop turned 90° takes M×N cells |
| Background reuse | allowed where it helps; the zone's own rules apply there (south ≤ 1.1 m, zone map) |

## Naming standard (same in every theme)

A **slot** is `<N>x<M>_<Letter>`, for example `2x1_A`. The same slot exists in every theme, so the game can
swap themes by slot. A new kind of the same size takes the next letter; a slot is never renumbered.

| Thing | Name | Example |
|---|---|---|
| Mesh, FBX, prefab | `SM_Battle_<N>x<M>_<Letter>_<Name>` | `SM_Battle_2x1_A_CrateRow` |
| Scene instance | `Battle_<N>x<M>_<Letter>_<nn>` | `Battle_2x1_A_01` |
| Blender collection | `COL_Geo_Battle` | |
| Layout JSON zone, Unity group under the theme root | `Battle` | |

- Pattern: `^SM_Battle_([1-9])x([1-9])_([A-Z])_([A-Za-z0-9]+)$`. `N` and `M` are the unturned size.
- `SM_Battle_` is reserved: no backdrop-only prop uses it. A battle prop reused in the background keeps its
  prefab name but its instance goes to that zone's group, never to `Battle`.

## Cell coordinates (same in every theme)

- Cell `(c, r)`: `c` counts from the left edge of the screen, `r` from the bottom edge (camera side), from 0.
- A placement is `slot, (c, r), turn`: `(c, r)` is the lower-left cell of the turned footprint `w × d`.
- Centre in Blender, battle area `W × D`: `x = -W/2 + c + w/2`, `y = -D/2 + r + d/2`. Unity: `(-x, 0, -y)`.
- Inside the border ring: `1 ≤ c`, `c + w ≤ W - 1`, `1 ≤ r`, `r + d ≤ D - 1`.

The battle-area size is set per theme, so the placement is too. Lay the set out for the theme's `W × D`
(two of each slot, a clear route through the middle rows, nothing in the border ring) and get the table
approved by the user. The table below is the approved placement for a 29 × 12 m area (turn 0, rows 5 and 6
are the clear route); use it as it is only when the theme has that size.

| Slot | `_01` | `_02` |
|---|---|---|
| `1x1_A` | (3, 8) | (25, 3) |
| `1x1_B` | (8, 2) | (20, 9) |
| `2x1_A` | (5, 9) | (22, 2) |
| `2x1_B` | (11, 8) | (16, 3) |
| `2x2_A` | (8, 7) | (19, 3) |
| `3x2_A` | (13, 1) | (13, 9) |

Example: `2x1_A_01` has its centre at Blender (-8.5, 3.5), Unity (8.5, 0, -3.5).

## How the game recognises them

The game must not guess from names or positions. Three marks, all written by the Unity builder:
1. **Component** `BattleProp` on the prefab root: slot, N, M, height, theme key. This is the authority.
2. **Group** `Battle` in the scene holds exactly the instances in the battle area.
3. **Manifest** `<Theme>BattleProps.json`: cell size, battle-area size, prefab per slot, placements.

Names must agree with the component and the manifest; a mismatch is an export error.
The builder does not write marks 1 and 3 yet, and it marks every prop `BatchingStatic`. Until the user
approves that shared change, a theme with battle props cannot pass G5.

## Build rules

- **Footprint:** every part stays inside N × M cells, 0.05 m in from each side. Nothing hangs over.
- **Pivot:** floor contact, centre of the footprint.
- **All four turns must look complete:** build with `prop.build(..., yaws=(0, 90, 180, 270), keep_back=True)`.
  `fest_kit` removes unseen faces otherwise, and `south_props()` does not cover props inside the battle area.
- **Budget:** S ≤ 150, M ≤ 600 tris: 1×1 and 2×1 are S or M, larger ones M.
- **Not static:** the game can read, move or remove them.
- **Blender zone:** add `Battle` to the scene script's zone list, or the instances fall into `Ground`.
- **Floor:** battle props do not change it; their own cast shadows are fine. Floor markings are still judged by the zone map.

## Checks by eye (G1, G3, G6, revision)

1. Only props listed in `## Battle props` stand in the battle area; backdrop pieces still stay out.
2. Names, slots and placement follow the standard above: on the grid, no overlap, border ring empty, clear route open.
3. Height within the limit; they stand on the floor, neither sunk nor floating.
4. They read apart from the floor and the background, with the look of the theme.
