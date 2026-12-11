# Codex floor-paint prompt: template

Copy to `ArtSource/<Theme>/Source/codex_floorpaint_prompt.md` and fill the <...> parts. The pixel positions come from
`<prefix>_floorlights_<stamp>.json` (ground_px) and from looking at the capture. Examples: CityDream (dusk street,
strong pools), TrainPlatform (daylight platform, contact darkness and slab variation). Procedure:
`.agents/skills/theme-production/references/painted-look.md`.

---

Use your image generation tool to EDIT ONE image. Do not write code, do not draw or edit pixels with scripts, and do not change any file except saving the image.

PURPOSE: the painted light of the GROUND of a real-time 3D game backdrop (<the place, one line>). The engine lights the
ground flat; a painter's last pass is missing. Your painting is measured against the input pixel by pixel and only
the ground's light and colour are taken from it, so the framing, every object and every marking must stay exactly
where they are.

IMAGES (open each first):
- INPUT, edit this one: <absolute path of <prefix>_floorbase_<stamp>.png> (1920 x 1080). The engine's battle view with
  the ground's lamp light and the cast shadows switched off.
- TARGET LOOK: <absolute path of the approved concept>: copy how ITS GROUND is painted (<what to take: pools, contact
  darkness, slab variation, wet edges, far air>). Do not copy its objects or their positions. <If the theme's tone was
  changed after the concept (time of day): "Do NOT copy its colour or time of day: keep the input's <tone>.">
- FINISH ONLY: /Users/sy/dev/BGMaster/.agents/skills/blender-director/references/style/style_guide_modern.png
  (or style_guide_harbor.png for a non-modern theme)

KEEP EXACTLY (same pixels, same places): the camera and framing, <every object class on screen>, every edge, joint,
line and marking on the ground. Do not add, move or remove anything. Same image size.

PAINT INTO THE GROUND ONLY (<the ground surfaces by name>):
1. Light pools: <each light: what it is, ground pixel, size in px, strength for the time of day>.
2. Soft <shadow colour> contact darkness where things meet the ground (narrow, 10-25 px): <list the props, posts,
   walls, edges, gutters>.
3. NO shadow under or beside <the hero object> (it moves in during the countdown): leave the ground round it as it is.
   NO long cast shadows (the engine adds those).
4. Surface like the target: <surface by surface: tone differences between slabs or lanes, worn paths, wet edges>,
   markings a touch worn and softer at their edges but in the same places. Keep each slab, lane or patch clean and
   even INSIDE: no cloudy mottling, no blotches, no grime, no streaks (TrainPlatform 2026-12-11: they read as dirt).
5. Air and value structure: <where the ground grows lighter / cooler / hazier, where it stays deeper; keep the battle
   area calm>. Away from the lights, keep the ground's overall value as in the input.

Save: <ArtSource/<Theme>/Textures/src/floorpaint_screen.png>, 1920 x 1080 if the tool allows, otherwise the largest
16:9 size (never overwrite; add _b instead). Print the full path and the pixel size at the end.
