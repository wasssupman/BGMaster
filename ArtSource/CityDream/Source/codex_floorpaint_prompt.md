Use your image generation tool to EDIT ONE image. Do not write code, do not draw or edit pixels with scripts, and do not change any file except saving the image.

PURPOSE: the painted light of the GROUND of a real-time 3D game backdrop (an empty New York avenue at dusk, someone's
lonely dream of the city). The engine lights the ground flat; a painter's last pass is missing. Your painting is
measured against the input pixel by pixel and only the ground's light and colour are taken from it, so the framing,
every object and every road marking must stay exactly where they are.

IMAGES (open each first):
- INPUT, edit this one: /Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/citydream_floorbase_16x9_20261211-122043.png
  (1920 x 1080). The engine's battle view with the ground's lamp light switched off.
- TARGET LOOK: /Users/sy/dev/BGMaster/ArtSource/CityDream/Renders/concept_20261210-143214.png : the approved concept,
  the same camera. Copy how ITS GROUND is painted: the warm pools, the soft darkness where things stand, the slab and
  asphalt variation, the far corner's light haze. Do not copy its objects or their positions.
- FINISH ONLY: /Users/sy/dev/BGMaster/.agents/skills/blender-director/references/style/style_guide_modern.png

KEEP EXACTLY (same pixels, same places): the camera and framing, the buildings, the bus, the shelter, every prop,
the subway entrance, the fence, the trees, the lawn's outline, every curb edge, every lane line, crosswalk stripe,
stop bar, the words BUS ONLY, the manholes and drains. Do not add, move or remove anything. Same image size.

PAINT INTO THE GROUND ONLY (road, sidewalks, curbs, crosswalks, lawn):
1. Warm lamplight pools, orange-amber like the concept (not pink, not white), brightest under the lamp and fading
   softly outward, the warm light also tinting the crosswalk stripes, curbs and lawn it reaches:
   - the two green subway globe lamps: ground under them near pixels (1476, 700) and (1422, 644). One strong pool
     about 300 px across around both, as warm as the concept's.
   - the subway stair opening near (1308, 807): warm glow on the top steps and the rim.
   - the street lamp at the left edge, ground under it near (115, 461): a pool about 300 px across on the sidewalk,
     spilling over the curb onto the bus lane.
   - the street lamp at the top, ground under it near (976, 157): a pool about 250 px across.
   - the lit shopfronts along the top: a warm band of light on the far sidewalk in front of them, centred near
     (238, 340), (536, 238), (830, 138) and (968, 90), reaching the curb.
2. Soft violet contact darkness where things meet the ground (narrow, 10-25 px): around the foot of the hydrants,
   news boxes, litter baskets, the bench, the striped steam stack and the cones, the lamp posts, the signal poles,
   along the base of the subway railing and the park fence, along the foot of the building fronts, and a thin dark
   gutter line on the road side of every curb.
3. NO shadow under or beside the bus (it drives in during the countdown): leave the road round the bus as it is.
   NO long cast shadows of poles, lamps or the signal (the engine adds those).
4. Painterly surface like the concept: sidewalk slabs a little different from each other with soft brush dabs and
   a few faint stains; asphalt gently mottled, slightly darker worn streaks along the middle of each lane; markings
   a touch worn and softer at their edges but in the same places.
5. Air: the ground grows gradually lighter, hazier and bluer toward the TOP-RIGHT corner (the avenue's far end), as
   in the concept; the bottom-left stays deeper. Away from the lights, keep the road's overall value as in the input.

Save: /Users/sy/dev/BGMaster/ArtSource/CityDream/Textures/src/floorpaint_screen.png, 1920 x 1080 if the tool allows,
otherwise the largest 16:9 size (never overwrite; add _b instead). Print the full path and the pixel size at the end.
