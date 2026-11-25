## Visual Match Report: Steampunk airship dock (G3 findings loop, round 2)

**Reference:** `ArtSource/ApricotHarbor/PlazaView.png` (closest view), `ArtSource/ApricotHarbor/UnityView.png`;
content `Renders/concept_20261125-140210.png` (zone map wins)
**File:** `ArtSource/Steampunk/Steampunk.blend`, capture `Renders/g3r2_final_20261125-150856.png`
**Iteration:** 2
**Overall:** PARTIAL - 8/10 Match or Close (threshold met; Lighting and Grading still Miss)

Greyscale (1152x648, L): PlazaView mean 131 / std 49.7 / p5 59 / p95 200.
r2 final mean 143 / std 30.8 / p5 88 / p95 193; arena 153 vs apron 95. Deck on screen ≈ RGB (194, 142, 98) (planned #C48A55 = 196, 138, 85; r1 was 211, 151, 94).

| Category | Rating | Notes |
|----------|--------|-------|
| Camera | Close | Fixed `CAM_Battle`; same high view of a light central field framed by props as PlazaView. |
| Silhouette | Close | Chunky faceted props; new oversized boiler-front cluster (big round gauge, amber column, whistles) reads at the left edge; crane load is a rounded net bag. |
| Depth / surface breakup | Close | Painted plank strokes along the boards, sparse bolts, riveted plates, lattice, truss; surround still thinner than Harbor's building ring. |
| Materials & colour | Close | Deck less saturated, broad brush strokes in the albedo (hand-painted-style), per-plank tone subtle; brass / verdigris / cream accents; boiler and tower slab tops lifted from near-black to blue-grey. |
| Lighting | Miss | Cool violet shade present; cast shadows small and soft; north props' shadows fall off-screen north, so the field has almost no cast-shadow shapes (Harbor has big crisp blue ones). Sky fill 0.22 -> 0.14 (r2 lookdev) barely changes the emission-based preview toon. |
| Grading / contrast | Miss | std 31 vs 50; darkest accents missing (p5 88 vs 59). Re-check in Unity (Festival Cel, hard shadows, Harbor Ink). |
| Hero: airship (gondola, propellers, gangway, pipe bridge, envelope band) | Close | Reads; envelope a thin band by zone map (user kept it). |
| Hero: boiler house | Close | SM_BoilerFront cluster turned 30 deg to the camera at (-16.03, 5.9); still at the very left edge (camera strip). |
| Hero: crane + netted load | Close | Rounded burlap sack, dark net strands, crate corner, hook line to the jib pulley. |
| South railing, lanterns, truss, clouds, buoys | Match | Shadows stop before the arena line; painted cumulus; buoys now tethered down into the cloud sea. |

### Top Gaps (next)
1. Value range / cast-shadow shapes (Lighting, Grading Miss) - judge in Unity G5 with the real shader and hard shadows; Blender preview toon is emission-driven.
2. West instruments sit on the screen edge; a larger on-screen read needs a layout change (user decision).
3. South top-rail shadow line along the edge band (n1, left as is: outside the arena).

### Screenshots
- Hero camera render captured: yes (`Renders/g3r2_final_20261125-150856.png`; base `g3r2_base_20261125-150824.png`, lookdev `g3r2_lookdev1_20261125-150838.png`)
- Compared to reference: yes (greyscale stats and colour)
