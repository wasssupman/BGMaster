Use your image generation tool to create THREE separate images (three generations). Do not write code, do not draw or edit pixels with scripts, and do not change any file except saving the three images.

PURPOSE: painted textures for a real-time 3D cel-shaded game backdrop of a New York City subway platform. They are
wrapped onto 3D models; the game's lighting, shadows and outlines are added on top, so each image is ONLY painted
surface colour, straight-on, with even flat light.

REFERENCE IMAGES (open each first; match their painted finish, palette and level of detail, NOT their composition):
- /Users/sy/dev/BGMaster/ArtSource/TrainPlatform/Renders/concept_nyc_hq_20261208-005231.png  (the approved concept:
  take the floor slabs, the green riveted columns, the lanterns, the fire hose cabinet, the sawhorse barriers and the
  newspaper bundles from it)
- /Users/sy/dev/BGMaster/ArtSource/SkyIsland/Refs/windblown_A_stone_floor.png  (the level of finish and contrast)
- /Users/sy/dev/BGMaster/.agents/skills/blender-director/references/style/style_guide_sheet.png

RULES FOR ALL THREE: flat orthographic view, no perspective, no frame or border, even flat lighting (no light
direction, no cast shadows, no sunset cast), hand-painted game texture with big brush blotches, edges painted lighter
and grooves darker, crisp and fairly contrasty like the concept. No readable words, no logos, no numbers.

IMAGE 1, SLAB ATLAS (square): a 4 x 4 grid of sixteen EQUAL square cells, each cell filled edge to edge with ONE
concrete platform slab seen straight from above (the slab fills the whole cell; no joints, no gaps, no borders between
cells). Warm grey concrete like the concept's floor (light rose-grey to warm grey, never strongly pink). All sixteen
slightly different:
- row 1: four calm slabs in slightly different tones (light warm, mid warm grey, cooler grey, slightly darker).
- row 2: a slab with one long hairline crack; a slab with a broken chipped corner; a newer replacement slab (smoother,
  a little lighter and cooler); a patched slab with a rectangular repair in a different grey.
- row 3: a slab with a dark oil stain; a slab with a faint water ring stain; a slab with darker damp blotches along one
  side; a slab with scuffed lighter wear in a band.
- row 4: two more calm slabs with soft blotches; an iron drain grate set into the slab (dark iron bars across a
  rectangular frame in the middle of the slab); a slab with two small cracks meeting.
Save: /Users/sy/dev/BGMaster/ArtSource/TrainPlatform/Textures/src/slab_atlas.png

IMAGE 2, NYC PROP SHEET 2 (square): a 3 x 3 grid of nine EQUAL square cells, each filled edge to edge, meeting
directly with no gaps, borders or labels. Row by row from the top-left:
- row 1, left: dark teal-green painted cast iron with a row of round rivets along two edges and soft worn highlights
  (for the ornate columns).
- row 1, middle: the front of a red fire hose cabinet: red painted metal box face with a recessed door, a coiled
  canvas hose visible through a small window, a brass valve, no text.
- row 1, right: an orange-and-white diagonally striped barricade board, worn paint, wood grain showing.
- row 2, left: the top of a bundle of newspapers tied with string: stacked grey-white paper edges, blank grey columns
  of fake print (no letters), a cross of brown string.
- row 2, middle: the side of the same bundle: many stacked page edges in off-white with grey shading, the string.
- row 2, right: aged brass with soft highlights (lantern frames, valves).
- row 3, left: a lantern's glass glowing warm amber-orange, brighter in the middle, with a dark iron cage of thin
  bars over it.
- row 3, middle: rough unpainted weathered wood (sawhorse legs).
- row 3, right: dark grout and grime, almost black with soft brown (for the joints between floor slabs).
Save: /Users/sy/dev/BGMaster/ArtSource/TrainPlatform/Textures/src/nyc_sheet2.png

IMAGE 3, LIGHT SHAFT (square): one soft beam of warm late-afternoon sunlight seen from the side, running vertically
through the middle of the image from top to bottom: warm golden-peach light, brightest along its centre, fading softly
to pure black at the left and right edges and to black at the very top and bottom, with a few faint floating dust
specks inside the beam. Pure black background everywhere outside the beam (it is used as an additive glow).
Save: /Users/sy/dev/BGMaster/ArtSource/TrainPlatform/Textures/src/light_shaft.png

Never overwrite an existing file (add _b to the name instead). If a path cannot be written, leave the image where the
image tool saved it. Print the full paths of the three generated images at the end.
