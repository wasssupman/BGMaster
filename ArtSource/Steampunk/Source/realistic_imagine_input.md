# Realistic-imagine input pack: Steampunk (text mode)

## Request (user, verbatim)
> 스팀 펑크 테마 만들어보자

## Scene answers (user)
- Battle area: 29 × 12 m ("29 × 12 m (권장)")
- Place: "비행선 부두" (airship dock)
- Required props: "계류 중인 비행선 (권장), 화물 크레인과 상자 (권장), 보일러와 가스 탱크 (권장), 가스등과 난간"
  (moored airship + mooring tower; brass cargo crane + wooden cargo crates / netted loads; steam boiler + riveted gas tanks + pipes with pressure gauges; iron railings + gas lamps at the dock edge)
- Textures: "주요 프랍들은 고유 텍스쳐 제작하여 맵핑해서 제작해라" (major props get their own unique, UV-mapped textures)
- Exclusions: basic only — no text, no logos, no painted motifs or road markings on the battle-area floor
- Time / mood: late afternoon, warm brass light ("늦은 오후, 따뜻한 황동빛 (권장)")
- References: none
- Fixed conditions kept: yes

## Hard rules (금지(고정), not debatable)
1. No people.
2. 1 Blender unit = 1 m = 1 Unity unit.
3. Fixed battle camera: perspective, vertical FOV 27°, 48° down, at (0, 26, 23.2); ~64 px/m at the arena centre at 1080p. Ground visible only to about x ±15 m at the arena middle, so the West / East strips are narrow on screen. A point at height h shows ~0.9·h m further north at screen centre, up to ~1.45·h at the top edge.
4. South (camera side, bottom of screen) props ≤ 1.1 m.
5. The battle area (29 × 12 m, centred on origin; x ±14.5, y ±6; north = +y = top of screen) stays clear for fighters.
6. Individually built theme props on all four sides.
7. No text or logos anywhere.
8. No painted motifs, patterns or road markings on the battle-area floor.
9. Major props get their own unique textures, made for them and UV-mapped.

## Scene-concretization prompt (draft, by the builder)
A stylized 2.5D battle backdrop (chunky NPR look like the project's other themes: readable silhouettes, painted
textures, cel bands, ink outline) of a steampunk airship dock in late afternoon, warm brass sunlight and soft steam.

- **Battle area floor (centre, 29 × 12 m):** the dock's main cargo deck — heavy timber planks laid on iron
  girders, riveted iron plates where wheels and crates are dragged, a few bolt heads and wear. Flat. No paint.
- **Battle area edge:** a riveted iron curb / plate seam where the deck meets the surrounding structures.
- **North (top of screen, behind the arena):** the moored airship — a brass-and-canvas envelope with a wooden
  gondola, tied to a lattice mooring tower with ropes; a gangway from the gondola down to the deck edge.
  Beside it the brass cargo crane with a hanging netted load, and stacks of crates. Tall allowed.
- **South (bottom of screen, camera side):** the deck's open edge over the sky: a low iron railing with gas
  lamps cut short? (must stay ≤ 1.1 m), mooring bollards with coiled rope, low crates, a hose reel. Everything ≤ 1.1 m.
- **West (left):** the steam boiler house — a boiler with a stack venting steam, riveted gas tanks, pipes with
  pressure gauges and valves running along the deck edge.
- **East (right):** cargo handling — a smaller crane or winch, crate stacks, barrels, a hand cart, a gas lamp.
- **Overhead:** ropes from the airship to the tower, a few hanging lanterns, maybe signal pennants (no text);
  must never land on the arena on screen.
- **Background beyond the dock:** sky with clouds; maybe a distant second airship or tower silhouettes.

Open questions for the debate: what does the dock stand on (a tower top in the sky vs. a ground-level airfield),
how imaginative the airship and machinery may be, what is allowed on the deck floor and edge, what lives on the
south edge within 1.1 m (gas lamps are taller than 1.1 m — where do they go?).
