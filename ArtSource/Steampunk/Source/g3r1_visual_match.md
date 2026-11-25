## Visual Match Report: Steampunk airship dock (G3 restart, round 1)

**Reference:** `ArtSource/ApricotHarbor/PlazaView.png` (closest view: high battle-style camera over a plaza), also
`ArtSource/ApricotHarbor/UnityView.png`; content: `Renders/concept_20261125-140210.png` (zone map wins)
**File:** `ArtSource/Steampunk/Steampunk.blend`, capture `Renders/g3r1_final_20261125-150008.png`
**Iteration:** 1 (lookdev passes 1-3 used)
**Overall:** PARTIAL - 8/10 Match or Close (threshold met, two Miss on lighting and contrast)

Greyscale (1152x648, L channel): PlazaView mean 131 / std 49.7 / p5 59 / p95 200;
final mean 150 / std 33.3 / p5 89 / p95 194; arena 163 vs apron 95 (base before lookdev: arena ~117 = apron, std 27.4).

| Category | Rating | Notes |
|----------|--------|-------|
| Camera | Close | Fixed `CAM_Battle` (hard rule 3); PlazaView uses the same high view of a light central field framed by props. |
| Silhouette | Close | Chunky faceted props, exaggerated lamp heads / buoys / propellers; the surround is thinner than Harbor's building ring (narrow west/east strips by camera). |
| Depth / surface breakup | Close | Planks + sparse bolts, riveted plates, lattice tower, truss; Harbor has more mid-ground detail around the field. |
| Materials & colour | Close | Painted broad fields, brass / verdigris teal / cream canvas / iron blue-grey; deck now light honey like the Harbor plaza. |
| Lighting | Miss | Cool violet shade present but cast shadows are small and soft; Harbor has big crisp blue cast-shadow shapes. Sun angle 0.4 deg (pass 3) made no visible change in Eevee. |
| Grading / contrast | Miss | std 33 vs 50: dark accents (p5 89 vs 59) are missing; no deep values around the field. |
| Hero: airship (gondola, propellers, gangway, pipe bridge) | Close | Reads clearly; envelope only a thin band at the top (zone map, user kept it). |
| Hero: boiler house | Close | Amber sight glasses + gauge panel now on the visible east edge; still only a narrow strip at the left screen edge. |
| Hero: crane + netted load | Close | Netted bag hangs from the jib pulley by a short hook line; reads as hanging, line is short (jib 3.6 m by zone map). |
| South railing, lanterns, truss, clouds | Match | Low railing with caged lanterns, open truss with painted cumulus through it, shadows stop before the arena line. |

### Top Gaps (next)
1. Deeper accent values near the field (dark iron recesses, crisper cast shadows) - likely better in Unity (Festival Cel + hard shadows); re-check at G5.
2. Railing top-rail shadow draws a thin continuous line along the south edge band (y about -6.6, outside the arena) - reads a little like a border line.
3. Boiler house and east cargo yard are narrow slivers by camera; any further gain needs a layout change (user decision).

### Screenshots
- Hero camera render captured: yes (`Renders/g3r1_final_20261125-150008.png`, lookdev `g3r1_lookdev{1,2,3}_*`)
- Compared to reference: yes (greyscale side by side and colour)
