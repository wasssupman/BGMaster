# Reference Analysis: Steampunk airship dock (G3 restart, 2026-11-25)

Written per `blender-director` → `references/reference-image-match.md` before further Blender work.
Skills loaded for this restart: blender-director, sci-fi-punk-worlds (lane: Steampunk only — no chrome/cyber),
cartoon-style, hand-painted-style, lookdev, lighting, prop-artist, texture-workflow.

**References:**
- Style (main, user): `ArtSource/ApricotHarbor/UnityView.png`, `ArtSource/ApricotHarbor/PlazaView.png` (our own game frames)
- Mood (user): The Dragon Prince — cel-shaded 3D, soft rim light, painterly fantasy backgrounds
- Content: approved concept `Renders/concept_20261125-140210.png`
- Zone map in `PRODUCTION.md` wins over the concept for content and placement.
**Existing file:** `ArtSource/Steampunk/Steampunk.blend` (upgrade in place, no rebuild)
**Target:** game battle backdrop, fixed battle camera (`CAM_Battle`)
**Match goal:** style close match to Apricot Harbor; content per zone map

## 1. Subject
- Type: environment theme (battle backdrop) of individual props around a flat 29 × 12 m deck
- Style: stylized cartoon, chunky low-poly, cel-shaded with ink outlines (Apricot Harbor)
- Forward: props face -Y (camera)

## 2. Silhouette & shape language (cartoon-style)
- Apricot Harbor: big simple masses, slightly exaggerated proportions (fat lamp heads, chunky posts, rounded tree
  blobs), clean faceted silhouettes, no noisy subdivision.
- Steampunk mapping: circles = friendly brass (gauges, buoys, envelope, barrels); squares = stable iron/wood (deck,
  boiler house, crates); triangles = danger only where meaningful (crane jib truss). Detail in shapes and paint, not micro geometry.
- Gaps now: crane load reads as a floating box stack; 3D cloud puffs read as faceted rocks; boiler house shows only a dark wall.

## 3. Camera
- Fixed `CAM_Battle` (FOV 27°, 48° down, (0,-23.2,26)). Not changed (hard rule 3). Reference frames differ
  (UnityView is a low street view; PlazaView is close to our top-down battle view) — compare with PlazaView first.

## 4. Lighting (lighting skill)
- Apricot Harbor: clear daylight, warm-white key, strong readable cast shadows that turn cool blue/violet, light
  cream highlights, no black anywhere.
- Steampunk plan: `LGT_Key_Sun` warm brass (≈ 3200–3800 K feel, (1.0, 0.84, 0.62)) from azimuth 200°, elevation ≥35°;
  fill from the sky, cool lavender, low (keeps shadows cool, not black); optional `LGT_Rim_Back` soft warm rim from
  the north-west for Dragon Prince edge separation; lamp sockets warm amber, emissive controlled.
- Every light motivated: sun, sky, gas lamps/lanterns, boiler sight glasses.

## 5. Colour palette (hex, target)
| Role | Hex | Notes |
|---|---|---|
| Deck wood light | #C48A55 | broad plank field, warm |
| Deck wood dark / seam | #8A5A36 | soft seams only |
| Iron / apron | #5A6478 | blue-grey, not black |
| Shadow tint | #5C5F9E | cool violet-blue (Harbor shade) |
| Brass | #D9A441 | trims, gauges, propellers |
| Verdigris teal | #3E8C83 | gondola roof, posts (Harbor teal) |
| Canvas cream / red patch | #EFE2C0 / #C4553F | envelope |
| Emissive amber | #FFC861 | lamps, windows, sight glasses |
| Sky / clouds | #F4C7A8 / #B9A3D6 | peach + lavender, brushed |
| Ink | #1A2140 | navy outline |

## 6. Materials (hand-painted-style, texture-workflow)
- Values painted in albedo; broad brush fields; soft value steps; NO photo noise, NO big blotches/stains (rule: brief).
- Metal reads by colour + painted highlight, not roughness. Emissive separate from structural materials.
- Wear hierarchy (prop-artist): contact edges a little darker; protected faces clean. Arena floor: plank grain and
  per-plank tone only.

## 7. Hero features (must read on the battle camera)
- [ ] Gondola with brass propellers on end shafts, windows lit, gangway + gate-shaped pipe bridge
- [ ] Envelope band at the top edge (thin, per zone map — user kept it)
- [ ] Gas tank rack + gas line to the fill hose
- [ ] Crane jib with a visible hook line and a netted load
- [ ] Boiler house face with amber sight glasses / gauges (tick marks only) / whistles, steam
- [ ] Mooring tower base, mooring lines (never across the arena)
- [ ] South railing with small caged lanterns, all ≤ 1.1 m
- [ ] Brushed cumulus cloud sea below deck level, buoys, distant airship separated by aerial perspective

## 8. Gap list (from the G3 independent QA, NO-SHIP, all open; deck fix already applied before the stop)
1. Arena floor blotches (Major) — deck texture fixed before the stop; verify.
2. West boiler house unreadable (Major) — instruments to the visible +x face; lift that face's value.
3. Crane load floating (Minor) — visible hook line, netted shape, lower within 2.0–3.5 m.
4. Black octagon south of the hand cart (Minor) — identify and fix.
5. Clouds read as faceted slabs (Minor) — soft brushed cumulus.
6. Weak cel/value contrast vs PlazaView (Minor) — one lookdev variable per pass.
7. Distant airship touching the stern on screen (Minor) — separate + aerial perspective.

## 9. Validation
- After each pass: battle-camera capture (time-stamped), greyscale value check, `visual-match-checklist.md`
  categories rated Match/Close/Miss vs PlazaView; pass threshold ≥ 8/10 Match/Close; max 3 passes.
