---
name: theme-production
description: Use to build a new BGMaster battle-backdrop theme after scene-refine. Builds a 100 x 100 m world with the battle area inside it, painted 2k textures per asset, light, and a countdown entrance (5 s Timeline in the fixed battle view, held end state, looping props), in the map composition chosen at scene-refine (Standard, or Iso when the theme has Source/composition.json); shows the draft to the user and polishes it on the user's instructions. For changes to an existing theme use theme-revision.
metadata:
  domain: blender
  role: orchestrator
  related-skills: scene-refine, theme-revision, theme-deploy, blender-director, environment-artist, prop-artist, set-dressing, lighting, lookdev, uv-workflow, texture-workflow, camera-cinematography, animation, unity-export
---

# Theme Production

The user judges by looking. Build the draft, show it, then polish on the user's instructions.

**Composition:** if `ArtSource/<Theme>/Source/composition.json` exists, the theme is Iso: follow
references/composition-iso.md wherever it differs from the steps below. Without it the theme is Standard.

## Steps

1. **Blockout** in the live Blender (MCP), starting from the approved structure blockout of `scene-refine`
   (keep its structure): the 100 × 100 m world, the battle area as a hidden helper object
   (`HLP_BattleArea`, the user's size, centred on the origin), the battle camera `CAM_Battle`
   (`fest_kit.battle_camera_location()` after `fest_kit.set_arena(W, D)`; Iso: `composition.apply_blender`).
   Look through the battle camera; adjust
   until the world reads. No user stop here unless something in
   the approved plan cannot work.
2. **Assets.** Load `environment-artist`, `prop-artist` (and `vehicle-artist`, `vegetation-artist` where they fit),
   `uv-workflow`, `texture-workflow`.
   - Model every kind in the place inventory that the cameras see, with strong, chunky silhouettes.
   - Split the place inventory into Tripo and Blender with references/tripo-props.md ("나누는 순서"), and make each
     Tripo prop's shape there ("형태 만들기"). The calls in that file are yours to make; log them, don't ask.
   - 정밀도는 게임 샷 안에 씁니다(2026-12-04 사용자 동의).
     - 대상 맵의 배치·전투·결과 샷(`ThemeStageKit.MapShots`, 맵이 없으면 구도 파일의 샷, 구도 파일도 없으면 21×12 기본 샷)이 보는 곳은 정밀하게 만듭니다. 아이소는 `composition.seen()`으로 정합니다.
     - 그 밖은 실루엣과 색 덩어리로만 둡니다. 땅은 끊김 없이 이어집니다.
   - Meshes the entrance moves (doors, vehicles, gates) and the looping props are separate objects with their
     pivots where they move (hanging things at their hanging point).
   - UV-unwrap each asset and paint its own texture, up to 2048 px (one texture or a small atlas per asset or
     asset family). Have Codex paint them (prompt file, the style guide images attached); scripts only fit, tile
     and pack Codex's paintings. Avoid palette-cell texturing. Tripo props are the exception: Codex paints their
     reference image and Tripo paints the texture (references/tripo-props.md).
   - The ground is the world's own ground: big painted textures following the world plan, continuous through the
     battle area.
3. **Dressing, light, motion.** Load `set-dressing`, `lighting`, `lookdev`, `animation`.
   - Dress in clusters around a use; let props overlap the frame edges; keep the battle area clear of blockers.
   - Light with a focal point: the theme's own lights (lamps, windows, signs, fires) as light sockets
     (`LGT_<Kind>_...`).
   - Floor, props and the far layer read as one picture (the ground is the biggest thing on screen): around and
     under each prop cluster the ground shows what the props leave (wear, dirt, grime, grass, debris, water, contact
     shadow), and paths and patches lead into the clusters, so repaint the ground once the props are placed. Far
     walls, tunnels, trees and silhouettes continue the same colours, darker and hazier. No seams or borders
     between the three.
   - Compare your battle-camera capture with the concept image and the style guide images side by side and close
     the gaps you see.
   - Then give the floor the painter's last pass (references/painted-look.md, user 2026-12-11): measure the same spots
     against the concept, set the light values, and have Codex paint the pools, contact darkness, surface variation
     and far air onto the floor texture (Tools/FloorPaint). Long cast shadows stay with the real-time sun.
   - Shadow distance is the theme's (user 2026-12-12): Standard uses the shared 50 m; Iso puts the value computed from
     its composition on the scene camera (references/composition-iso.md, "빛과 그림자"), so the draft already shows the
     shadows the game will draw.
   - After placement, check each Tripo prop's position and shape in the battle camera against the concept, then
     finish it ("위치·모양 확인", "마무리" in references/tripo-props.md). The first theme that uses Tripo runs
     "첫 시험" there first.
4. **Unity.** Export (FBX per asset + layout JSON), build with the shared builder
   (`Assets/Art/Themes/Editor/ThemeSceneBuilder.cs` + a `<Theme>Builder.cs` config with `ArenaSize` and
   `HullInk = true`: the outline the game draws, user 2026-12-12; `NoInk` for floors and foliage), make the
   countdown entrance (a 5 s Timeline that plays on start in the battle view and holds its end state; no camera
   cuts) and the looping props, and capture: the battle view and frames of the entrance, time-stamped, plus a short
   video. Measure the mobile budget (CLAUDE.md §2) and look at the Tripo props' cel bands in the battle view.
   - The game gets this scene as it is (CLAUDE.md §2 "게임에는 장면 그대로", `theme-deploy`): nothing is kept aside
     for a game version. Every material is on a shader the game has: Theme Cel, Theme Unlit or a URP package shader
     (Unlit, Particles). The shared builder's `Festival Glow` and `Festival Particle` materials do not go to the game:
     switch them in the scene. A shader of the theme's own is allowed but has no way to the game yet (`theme-deploy`,
     셰이더): say so in the draft report before using one.
5. **Show the draft to the user**: the captures, what is still rough, the budget numbers next to the budget, Tripo
   credits used, and the list of calls you made (from the PRODUCTION.md Tripo table). The user decides what to
   polish.
6. **Polish** what the user asks, recapture, show again. Repeat until the user says it is done.
   - A look tried outside the scene (a value changed in memory, a test capture) is not the theme. When the user likes
     it, put it in the builder or the source scripts, rebuild the scene and show it again; nothing reaches the game
     that the scene does not have (user 2026-12-12, CityDream's shadows).
7. **Offer the deploy.** When the user says it is done, ask: "게임(dreamsquad)에 배포할까요? 대상 맵: <map or 미정>".
   - On yes, follow `theme-deploy`.

## Record (in `ArtSource/<Theme>/PRODUCTION.md`, `## Log`)

One short entry per step: what was made, the captures (`Renders/<file>`, never overwritten), the user's words at
steps 5-6. No PASS lines, no reviewer verdicts.

## Build facts

- Project conventions: `../blender-director/references/project-overrides.md`.
- Re-exec the scene script in every MCP call; the namespace does not persist. Never reset factory settings.
- Existing theme sources to learn from: `ArtSource/Steampunk/Source/` (own landmark textures), `ArtSource/StreetFestival/Source/fest_kit.py`
  (prop kit, export). They were built for the older palette method; do not copy their palette texturing.
