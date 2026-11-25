## Optimization Report: Steampunk (G4, 2026-11-25)

Skills: asset-optimization, unity-export, `.agents/skills/references/validation-checklist.md`; project overrides win
(one FBX per prop, no LODs - fixed camera, no collision proxies). Audit run in the live Blender on `COL_PropLibrary`
before export. Backup before export: `Backups/20261125-152239/`.

**Total Triangles (placed):** 7950 (budget: 30,000)
**GPU vertices (estimate, placed):** 10663 (budget: 35,000) - unique (vertex, UV, split normal) per loop, the Unity
import split rule used for City Festival.
**Library props:** 50; **placements:** 76 (layout JSON 76 entries, SM_ArenaFloor skipped by design)
**Materials (draw-call groups):** 10 - MAT_Steam_BoilerHouse, MAT_Steam_Clouds, MAT_Steam_Colors, MAT_Steam_Crane, MAT_Steam_DeckFloor, MAT_Steam_Envelope, MAT_Steam_GasTankRack, MAT_Steam_Glow, MAT_Steam_Gondola, MAT_Steam_MooringTower
**Issues fixed:** none found by the audit (0 loose verts, 0 loose edges, 0 degenerate faces, 0 unused material slots,
all object scale (1,1,1) / rotation (0,0,0), all names SM_ / MAT_Steam_ / LGT_).

### Checks
- Tris vs tier: every prop within its tier (S 150 / M 600 / L 1500 / XL 2000); ground pieces (DeckFloor, Apron,
  MachineBase, TowerPlinth) are untiered slabs, 4-42 tris.
- Non-manifold edges: present on every prop - expected by design. fest_kit's hidden-face cull deletes faces no battle
  camera (pitch 30-90) or the sun can see, leaving open shells; not a fail.
- Flipped normals: not measurable as inside/outside on culled open shells; no dark/inverted faces seen in the G3
  captures; FBX re-import bounds match.
- Pivots: floor contact / base centre for standing props. By-design exceptions: ground slabs (top at z 0, zmin =
  -thickness), hanging pieces (CraneHookLine, GasBuoy tether to -24 m, Envelope/Gondola hulls below their pivot),
  SM_MooringLines (world-space mesh, pivot at the origin), steam puffs (offset from their emitter). BallastBags sit
  4.4 cm into the deck (soft sacks settled, well under the 15 cm past miss).
- UVs: present on all props; landmark materials (MAT_Steam_<Name>) use real planar UVs into their own sheets.
- Forward axis: props face -Y; export -Z forward / Y up / baked space transform.
- LODs: none (fixed camera; project override). Collision: none (backdrop).

### Per-Object Breakdown
| Object | Tier | Tris/budget | GPU verts | Placed | Materials | Non-manifold edges (cull) | Status |
|---|---|---|---|---|---|---|---|
| SM_Apron | - | 36/- | 64 | x1 | 1 (MAT_Steam_Colors) | 62 | PASS |
| SM_BallastBags | S | 54/150 | 65 | x2 | 1 (MAT_Steam_Colors) | 12 | PASS |
| SM_Barrels | M | 220/600 | 192 | x1 | 1 (MAT_Steam_Colors) | 56 | PASS |
| SM_BoilerFront | M | 202/600 | 366 | x1 | 2 (MAT_Steam_BoilerHouse, MAT_Steam_Glow) | 80 | PASS |
| SM_BoilerHouse | XL | 246/2000 | 333 | x1 | 1 (MAT_Steam_BoilerHouse) | 84 | PASS |
| SM_BoilerStack | M | 128/600 | 186 | x1 | 1 (MAT_Steam_BoilerHouse) | 50 | PASS |
| SM_Bollard | S | 80/150 | 86 | x4 | 1 (MAT_Steam_Colors) | 40 | PASS |
| SM_CagedLampLow | S | 90/150 | 124 | x4 | 2 (MAT_Steam_Colors, MAT_Steam_Glow) | 46 | PASS |
| SM_Capstan | S | 124/150 | 96 | x2 | 1 (MAT_Steam_Colors) | 30 | PASS |
| SM_CloudSea | S | 2/150 | 4 | x1 | 1 (MAT_Steam_Clouds) | 4 | PASS |
| SM_CraneBase | XL | 414/2000 | 730 | x1 | 2 (MAT_Steam_Crane, MAT_Steam_Glow) | 198 | PASS |
| SM_CraneHookLine | S | 40/150 | 72 | x1 | 1 (MAT_Steam_Colors) | 20 | PASS |
| SM_CraneJib | L | 250/1500 | 488 | x1 | 1 (MAT_Steam_Crane) | 144 | PASS |
| SM_CraneLoad | S | 115/150 | 191 | x1 | 1 (MAT_Steam_Colors) | 49 | PASS |
| SM_CraneWorkLamp | S | 40/150 | 56 | x1 | 2 (MAT_Steam_Colors, MAT_Steam_Glow) | 18 | PASS |
| SM_Crate | S | 30/150 | 24 | x1 | 1 (MAT_Steam_Colors) | 12 | PASS |
| SM_CrateStack | S | 84/150 | 72 | x1 | 1 (MAT_Steam_Colors) | 42 | PASS |
| SM_DeckEdgeTruss | L | 294/1500 | 216 | x1 | 1 (MAT_Steam_Colors) | 60 | PASS |
| SM_DeckFloor | - | 4/- | 8 | x1 | 1 (MAT_Steam_DeckFloor) | 8 | PASS |
| SM_DistantAirship | M | 100/600 | 78 | x1 | 1 (MAT_Steam_Colors) | 30 | PASS |
| SM_Envelope | XL | 410/2000 | 398 | x1 | 2 (MAT_Steam_Envelope, MAT_Steam_Colors) | 66 | PASS |
| SM_FillHose | S | 66/150 | 110 | x1 | 1 (MAT_Steam_Colors) | 16 | PASS |
| SM_Gangway | S | 92/150 | 152 | x1 | 1 (MAT_Steam_Colors) | 34 | PASS |
| SM_GasBuoy | S | 116/150 | 110 | x3 | 2 (MAT_Steam_Colors, MAT_Steam_Glow) | 32 | PASS |
| SM_GasPipe | M | 112/600 | 172 | x1 | 1 (MAT_Steam_Colors) | 54 | PASS |
| SM_GasPipeLink | S | 42/150 | 70 | x1 | 1 (MAT_Steam_Colors) | 14 | PASS |
| SM_GasTankRack | L | 440/1500 | 636 | x1 | 1 (MAT_Steam_GasTankRack) | 134 | PASS |
| SM_Gondola | XL | 380/2000 | 606 | x1 | 2 (MAT_Steam_Gondola, MAT_Steam_Glow) | 206 | PASS |
| SM_HandCart | S | 138/150 | 196 | x1 | 1 (MAT_Steam_Colors) | 20 | PASS |
| SM_HoseReel | S | 134/150 | 152 | x1 | 1 (MAT_Steam_Colors) | 28 | PASS |
| SM_LiftCage | M | 94/600 | 96 | x1 | 1 (MAT_Steam_Colors) | 62 | PASS |
| SM_MachineBase | - | 26/- | 44 | x2 | 1 (MAT_Steam_Colors) | 42 | PASS |
| SM_MooringLines | S | 40/150 | 72 | x1 | 1 (MAT_Steam_Colors) | 24 | PASS |
| SM_MooringTower | XL | 582/2000 | 1012 | x1 | 1 (MAT_Steam_MooringTower) | 258 | PASS |
| SM_NorthRailing | M | 100/600 | 200 | x2 | 1 (MAT_Steam_Colors) | 40 | PASS |
| SM_PipeBridgeBeam | S | 102/150 | 148 | x1 | 1 (MAT_Steam_Colors) | 44 | PASS |
| SM_PipeBridgeLeg | S | 56/150 | 98 | x2 | 1 (MAT_Steam_Colors) | 24 | PASS |
| SM_Propeller | S | 81/150 | 74 | x2 | 1 (MAT_Steam_Colors) | 27 | PASS |
| SM_RailLantern | S | 52/150 | 70 | x7 | 2 (MAT_Steam_Colors, MAT_Steam_Glow) | 20 | PASS |
| SM_RailPost | S | 38/150 | 40 | x6 | 1 (MAT_Steam_Colors) | 12 | PASS |
| SM_SouthRailing | S | 20/150 | 40 | x2 | 1 (MAT_Steam_Colors) | 8 | PASS |
| SM_SteamExhaust | M | 52/600 | 47 | x1 | 1 (MAT_Steam_Colors) | 14 | PASS |
| SM_SteamStack | M | 68/600 | 66 | x1 | 1 (MAT_Steam_Colors) | 20 | PASS |
| SM_SteamWhistles | S | 50/150 | 45 | x1 | 1 (MAT_Steam_Colors) | 16 | PASS |
| SM_StemExhaust | S | 56/150 | 98 | x1 | 1 (MAT_Steam_Colors) | 24 | PASS |
| SM_TallGasLamp | S | 74/150 | 128 | x1 | 2 (MAT_Steam_Colors, MAT_Steam_Glow) | 28 | PASS |
| SM_ToolChest | S | 40/150 | 32 | x1 | 1 (MAT_Steam_Colors) | 16 | PASS |
| SM_TowerPlinth | - | 42/- | 40 | x1 | 1 (MAT_Steam_Colors) | 26 | PASS |
| SM_Winch | S | 64/150 | 62 | x1 | 1 (MAT_Steam_Colors) | 22 | PASS |
| SM_WindMast | S | 125/150 | 111 | x1 | 1 (MAT_Steam_Colors) | 53 | PASS |

### Export
- `steam_scene.export()`: 50 FBX in `Assets/Art/Steampunk/Props/`, layout `Assets/Art/Steampunk/SteampunkLayout.json`
  (76 placements, arena 29 x 12, camera (0, 26, 23.2) pitch 48 FOV 27 perspective).
- Re-import check (headless Blender, `Source/steam_fbx_check.py`, reference `Library/steam_fbx_reference.json`):
  `FBX CHECK 50/50` - log `Source/g4_fbx_check_20261125.txt`.
