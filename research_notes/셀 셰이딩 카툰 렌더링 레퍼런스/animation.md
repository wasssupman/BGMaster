# Animation references for a cel-shaded / cartoon / painterly NPR look, and what they mean for a real-time (Unity 6 URP) backdrop style guide

Scope: 3D animated series and films (plus Klaus as a 2D film with 3D-like lighting). Every bullet under "Cited Findings" was confirmed on a page I opened. Most quotes come through the fetch tool's extraction, so short quoted phrases are reliable but may be trimmed. Items I could not open are in "Gaps" and marked UNVERIFIED.

Project context for the inferences: fixed high-angle battle camera, cel-shaded cartoon backdrops, dark navy ink outlines, Unity 6 URP, low-poly look budgeted by screen size.

---

## Q1. The Dragon Prince (Wonderstorm, animated by Bardel): how was the 3D cel look produced?

### Takeaway
The only primary sources I could open (Bardel's republished interview and the Animation Scoop and Toon Boom pieces) confirm a hybrid: 3D CG characters with cel shading, a 2D-style shadow treatment that needed extra render-pipeline work, a separate and complex ink-line ("toonline") technology, a paint department that cleaned up shots by hand, hand-painted 2D backgrounds behind mostly 3D moving elements, 2D FX in Toon Boom Harmony, and a deliberately reduced frame rate (Season 1 keys with frames removed; Season 2 mostly on twos, some FX on ones). No source I could open documents the band count, shadow colour rules or the outline algorithm.

### Cited Findings
- **Who said it / source:** "Retooling Animation on The Dragon Prince – 'Nothing But Respect for Bardel'" (Bardel Communications, 25 Mar 2019). It quotes co-creators Aaron Ehasz and Justin Richmond and says the interview first ran in *The Verge*. The pages at `bardel.ca/?p=2197` and `bardel.ca/retooling-animation-the-dragon-prince/` hold the same article. — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/); [Bardel ?p=2197](https://bardel.ca/?p=2197)
- **Pipeline:** a CG/3D pipeline with cel shading, plus hand-done touches so it does not feel machine-made. Ehasz says the aim was to avoid "the Uncanny Valley you sometimes get from cel-shaded animation". He links the approach to Bardel's earlier film *The Prophet*. — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/)
- **Shadows:** Richmond says they picked a shadow treatment that replicates 2D well, and that it "requires a bunch of heavy lifting on the rendering pipeline" which straight CG shadows don't need. — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/)
- **Ink lines:** Richmond calls the ink lines "a whole separate piece of technology that's very complicated". Season 1 was spent learning its limits; Season 2 went faster and left more time for polish. — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/)
- **Paint-department cleanup:** a paint department "cleans up" finished shots. Richmond's goal was shots that need no cleanup: "When you can do shots that don't have to be cleaned up, it means you're getting better results faster." — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/)
- **Frame rate:**
  - Season 1 was keyframed with frames removed, which Ehasz says gave "weight and impact and punch and edge". Some viewers found it off-putting.
  - Season 2: "A lot more of the shots are on twos, but some effects may be on ones for extra fluidity."
  - — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/)
- **Reduced frame rate was not a budget choice:** Richmond calls it "a stylistic choice … animated in a way that is probably to mimic what it feels like to animate in 2D", and says the article frames it as "not for economic reasons". — [Animation Scoop, 25 Feb 2019](https://animationscoop.com/interview-aaron-ehasz-and-justin-richmond-choose-their-destiny-on-the-dragon-prince/)
- **Hand-painted 2D backgrounds behind 3D:**
  - Richmond: some backgrounds are "hand-painted paintings, so they straight-up are two-dimensional", while "Most of the stuff that moves—not all of it—is actually 3D models".
  - Models are designed "so that they will look as close to 2D as possible".
  - Ehasz: "trying to push the boundaries to make cel-shading feel hand-done and artful".
  - "There is no MoCap. It's all hand-keyed."
  - — [Animation Scoop](https://animationscoop.com/interview-aaron-ehasz-and-justin-richmond-choose-their-destiny-on-the-dragon-prince/)
- **Camera rules:** "There's a very specific set of rules around our cameras that are designed to make it feel real." Dragon attacks get more freedom. — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/)
- **2D FX in Harmony:**
  - Toon Boom Harmony was used "for hand-drawn effects throughout The Dragon Prince seasons one and two".
  - Johnny Tesoro (2D supervising animation director, Bardel): "We could actually go in and match what was happening on the CG side to the 2D side", and Harmony's "ability to export to a 3D environment" was "invaluable".
  - The article mentions an anime-inspired timing, "sometimes on threes, other times it's on fours". It is unclear whether that means the 2D FX or the CG.
  - Carlyle Wilson (animation director): Season 2 was about "polish and adding in more information where it may have been lacking in season one".
  - — [Toon Boom, 28 May 2019](https://www.toonboom.com/?p=12624)
- **Environments page has no technique:** the official "Behind the Scenes of The Dragon Prince's Environments" page (19 Dec 2018) only introduces a video interview with CG Supervisor Chris Browne about how Bardel builds the environments. The text itself has no technique detail. — [thedragonprince.com](https://thedragonprince.com/behind-the-scenes-of-the-dragon-princes-environments)
- **Conflicting 12 fps claim:** a Cornell Daily Sun opinion column (Olivia Bono, 23 Sep 2018) says Wonderstorm "drops frames intentionally" so the 3D shows at "something close to 12 fps". It cites no source and is opinion, so treat it as weaker than Bardel's account. — [Cornell Sun](https://cornellsun.com/2018/09/23/guest-room-cel-shading-framerates-and-the-dragon-prince/)

### Inferences
- The Dragon Prince look stacks three separable layers that the project can copy:
  - painted 2D backgrounds and flat-ish cel-shaded 3D foreground objects;
  - a 2D-like shadow shape that is designed, not physically computed;
  - an ink-line layer treated as its own system.
- For a fixed high-angle camera, the "painted background" idea maps directly onto baked or painted albedo on static backdrops. Real-time cel shading is then needed mainly where light must change (time-of-day variants) or where props sit near the battle area.
- Frame-stepping is an animation-timing choice for characters and FX. It matters little for static backdrops, but it is relevant to animated backdrop elements (flags, water, smoke). Those could be stepped on 2s/3s to match a hand-drawn feel, as the show's 2D FX were.
- "Paint-department cleanup" is offline-only. The real-time equivalent is authoring time: hand-fix shadow shapes with vertex normals, painted shadow masks or texture paint, instead of per-frame paint-over.

### Gaps
- **UNVERIFIED:** AWN's "'The Dragon Prince' Director Villads Spangsberg Talks Toonlines and Tough Challenges" returned HTTP 403 (it is listed at https://www.awn.com/tag/toonlines). It probably holds the outline/shadow detail. AWN's 2018 launch article (https://awn.com/animationworld/humans-elves-and-dark-magic-collide-new-netflix-original-dragon-prince) and its Season 5 article were not opened (AWN blocks fetches).
- **UNVERIFIED (search snippet only):** the Dragon Prince fandom wiki says the 2D effects team perfected "toonlines" and added shapes to shadows on faces and bodies. Not a primary source.
- No source I opened gives the number of shading bands, the shadow colour method (multiply vs. hue-shifted), outline colour/width rules or the renderer used.

---

## Q2. NPR techniques documented by other productions

### Takeaway
The best-documented productions (Spider-Verse, Mitchells, Puss in Boots, Klaus, TMNT: Mutant Mayhem) converge on the same moves:
- replace smooth gradients with designed graphic shapes (steps, dots, hatches, strokes);
- treat lines as an art-directed, often hand-adjusted layer, not a pure edge detector;
- texture with brush strokes that live in object/reference space so they don't swim;
- give lighting per-light stylization and readability rules;
- simplify detail by distance;
- use 2D-drawn FX.

Arcane's look is documented mainly as painted textures projected onto 3D and freehand lines. Japanese 3DCG anime studios (Orange, Sanzigen, Polygon Pictures) describe cel look as toon shading plus contour lines plus reduced frame count, and they handle lines in compositing.

### Cited Findings

#### Spider-Man: Into the Spider-Verse (Sony Pictures Imageworks, 2018)
- **On 1s vs 2s:** VFX supervisor Danny Dimian: "What we didn't like visually was the smoothness of being on 1s." The film was mostly on 2s, with some 1s and 3s. — [Cartoon Brew, Ian Failes, 13 Dec 2018](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html)
- **No motion blur, no standard defocus:**
  - They avoided conventional motion blur and used streaked backgrounds and graphic treatments instead.
  - Depth of field became colour offset: "it was almost as if there's a color off-set process that is shifting the scenes out of focus."
  - — [Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html)
- **Gradients, hatching, dots:**
  - Lighting rule: "avoiding smooth gradations". Shadows carry line hatching from thin to thick.
  - Transitions use "a dot pattern effect".
  - "Kirby dots" appear in the climax.
  - Explosions and sparks were drawn by hand in 2D.
  - Face lines "had to exist as 3d geometry that could be moved around".
  - — [Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html)
- **Comp tools (SPI lead compositors Geeta Basantani, Marco Recuay):**
  - Halftone and hatching came from the Nuke "Hatcher and Thresher" tools, with controllable dot size, angle and spacing. Hatch density followed the lighting's shading.
  - Rim-light halftones were tied to character motion so they would not slide like a texture.
  - Flare dots scaled with light intensity.
  - "ChromaShifter" did the colour-offset DOF and was reused for motion trails.
  - Tools were prototyped in BlinkScript.
  - — [Foundry](https://www.foundry.com/insights/film-tv/graphic-look-in-comp-spiderman)
- **Ink lines and machine learning (Pav Grochola, FX supervisor, SPI):**
  - Toon shaders and simple texture-mapped lines were rejected as "ineffective in achieving the natural look that was wanted". Disney's Paperman velocity-field approach was also rejected.
  - Manual mode: curves projected on geometry and nudged in 2D screen space ("Having artists work in 2D screen-space was critical"), with keyed, interpolated nudges.
  - ML mode: a scikit-learn GradientBoostingRegressor in Houdini, trained on roughly 600 frames per character, with inputs such as camera angle and expression. A second training generation used the artist-nudged predictions.
  - — [fxguide, 20 May 2019](https://www.fxguide.com/?p=246246)

#### Spider-Man: Across the Spider-Verse (SPI, 2023)
- **Dedicated "inking" team:** a dedicated "inking" team ran the Houdini line tool "Kismet", which could be sketchy or clean and could draw shadow lines or lines attached to lights (Pav Grochola). VFX supervisor Michael Lasker: the film needed "line work everywhere, different styles of lines". — [befores & afters, 28 Jun 2023](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/)
- **Brush and paint tools:**
  - Nuke "Stroke System": brushes live "in 3D space", with tens of thousands of strokes.
  - "Curve System": deliberate hand-drawn strokes.
  - "Dual Rest": projected paper textures that dissolve so they don't look locked on.
  - "PatchyBomby": brush-projection blending.
  - "MaskToInk": wet-ink masks.
  - "PigmentMerge": subtractive "as if they were mixed pigments" compositing.
  - Rebelle adapted into Houdini for watercolour, oil and acrylic.
  - — [befores & afters](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/)
- **Readability and timing rules:**
  - "always play the characters dark over light or light over dark".
  - Mumbattan lighting was split into "far canyon and the close canyon".
  - Lighting "rule sets" per world.
  - Timing "on 1s, sometimes 2s or 3s, right up to 6s", managed with a "StepSets" tool.
  - — [befores & afters](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/)
- **SIGGRAPH 2023 talks:**
  - "Repainting the Spider-Verse" (Maccari, Grochola, Nicol, Blaškovič, Fapšo): paint-simulation data is generated in the FX stage before lighting, using a modified Rebelle with Houdini and OpenCue, rather than a late shader or post filter. — [SIGGRAPH History](https://history.siggraph.org/?p=129567)
  - "Linework in Spider-Man Across the Spider-Verse" (Grochola, Maccari, Lee, Boulet-Gilly): artist linework that can be explicitly animated and redrawn and stays consistent with the underlying animation. — [SIGGRAPH History](https://history.siggraph.org/?p=129572)

#### The Mitchells vs. the Machines (SPI / Sony Pictures Animation, 2021)
- **Brush strokes that follow light:**
  - A brushstroke tool "would layer on different strokes as shadows became more dense".
  - Strokes respond to moving light, to avoid a texture-mapped look.
  - Depth of field was also broken up with brushstrokes.
  - — [befores & afters, 29 Apr 2021](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/)
- **Watercolour outlines:** outlines have a light side and a shadow side, "inherit … the color of the surface underneath", and are kept slightly darker than the surface. — [befores & afters](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/)
- **Detail simplification:**
  - Detailed trees and grass geometry were merged into painted colour by a simplification tool: "you need to be detailed in order to simplify it".
  - Models were deliberately irregular so outlines read as artistic.
  - The palette stayed in "magentas and blues and pinks".
  - Tree "hands" were camera-facing flat planes.
  - — [befores & afters](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/)
- **SIGGRAPH Blog (VFX supervisor Mike Lasker):**
  - Distant characters got larger brush strokes for clarity.
  - Strokes "acted dynamically with the lighting".
  - Key lighters set up a sequence and shot lighters tuned the strokes.
  - Outlines that sat off the surface got dials to pull them in.
  - The Spider-Verse ML line tool was not used, because face lines were watercolour-style.
  - The handmade Mitchell world contrasts with the clean, glossy PAL campus.
  - Tools: Maya, Katana, Nuke, Mari, Substance Painter, in-house OSL shaders.
  - — [SIGGRAPH Blog, 17 Dec 2021](https://blog.siggraph.org/?p=13404)

#### Puss in Boots: The Last Wish (DreamWorks Animation, 2022)
- **Who:** VFX supervisor Mark Edwards; production designer Nate Wragg; effects supervisor Michael Losure; head of look Baptiste Van Opstal. — [befores & afters, 11 Jan 2023](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)
- **Stamp maps and painted volumetrics:**
  - A point cloud around an object receives projected brush-stroke images that can drive any shader input. "It's temporally coherent, because it's in reference space."
  - Volumetrics got a "3D version of paint strokes" rendered as a separate pass, because "we didn't want procedural noise".
  - — [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)
- **Lines and rim light:**
  - Guard hairs became "accent lines".
  - Outlines were given deliberate gaps ("breaks in the lines").
  - The Bad Guys-style line work was tested and rejected for soft fur.
  - Rim light was used film-wide for a graphic edge ("We both loved the graphic feeling you can get from that rim light").
  - — [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)
- **Distance detail and stepped animation:**
  - Stylized detail was dialled by distance (stamp-map normals pushed on a guitar for wides, then reduced for close-ups).
  - Mostly on ones, with action switching to twos, fours and other steps ("stepped animation").
  - About 10 shots used 2D-style multi-limb in-betweens.
  - — [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)
- **FX:**
  - Dust and explosions combine volumetrics with "scalloping" surface passes for hard graphic edges.
  - A Houdini tool let artists draw lines to use as 3D FX elements.
  - Some fire and impacts were augmented by hand-drawn elements.
  - — [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)

#### Teenage Mutant Ninja Turtles: Mutant Mayhem (Mikros Animation, 2023), useful contrast with Arcane
- **Light-by-light stylization:**
  - VFX supervisor Matthieu Rouxel: lighting is tonemapped and stylized per light or light group, "as if they were painted one after another with different strokes". There were seven light channels ("barely enough").
  - A shader by Marcel Reinhard isolated lights for scribbles, cross-hatching, stepping and colour transitions.
  - Surfacing set stylization presets; lighting adjusted colours and step position.
  - — [Mikros / befores & afters, 7 Sep 2023](https://www.mikrosanimation.com/en/news/before-and-afters-we-wanted-to-imply-teenage-imperfection-everywhere/)
- **Surfacing, lines and lighting restraint:**
  - No tileable or bump maps; materials were painted the way an illustrator would.
  - Pencil strokes were 3D ribbons with constant width and texture at any distance.
  - Toonshader edges were rendered separately.
  - "No unjustified rim lights or overexposure."
  - The look "had to be different from the baked lighting look we can have sometimes, for example, with Arcane". This is an outside description of Arcane as a baked-lighting look.
  - — [Mikros](https://www.mikrosanimation.com/en/news/before-and-afters-we-wanted-to-imply-teenage-imperfection-everywhere/)

#### Arcane (Fortiche, 2021/2024)
- **Season 2 backgrounds (from Fortiche's own video):**
  - "the team first creates a 3D set and then adds textures to it via matte painting, projecting paint onto 3D assets", with brushes close to traditional painting.
  - "The artists try to freehand the lines and make them a little shaky to get this hand-drawn feel."
  - Some areas are softened, while areas characters interact with get more detail to match the 3D characters.
  - — [80.lv, 21 Nov 2025](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds)
- **Colour and mood (Season 2):**
  - Viktor's commune draws on Mucha's *The Slav Epic* for a "positive, bright and solar mood".
  - Vi's storyline uses an "unpleasant yellow".
  - The Black Rose needed "a new color palette and shape language to make it feel uncanny and dangerous".
  - The fighting pit uses "super-aggressive and cold white light".
  - A spiral/fractal motif is repeated "at every scale".
  - Who: art director Julien Georgel; production designer Arnaud-Loris Baudry.
  - — [Netflix Tudum](https://www.netflix.com/tudum/features/arcane-season-two-behind-the-scenes)
- **Texturing credits only:** 80.lv showcases credit Fortiche's Texturing Supervisor Candice Theuillon and other texture artists, but contain no written technique. — [80.lv Part 1](https://80.lv/articles/a-closer-look-at-texturing-in-arcane); [80.lv Part 2](https://80.lv/articles/a-closer-look-at-texturing-in-arcane-part-2)

#### Klaus (SPA Studios + Les Films du Poisson Rouge, 2019): 2D with 3D-like lighting
- **KLaS (Klaus Light and Shadow):**
  - Production designer Marcin Jakubowski's recipe, built on LFPR's tracking system, which tracks drawn (even bitmap) lines in real time.
  - Up to eight lighting layers (e.g. AO, SSS, rim, eye specular, bounce), each with its own shapes, tracked over frames and merged into a "baked" lighting look.
  - — [befores & afters, 14 Nov 2019](https://beforesandafters.com/2019/11/14/heres-what-made-the-2d-animation-in-klaus-look-3d/)
- **Line reduction and texture:**
  - Ink and paint removed most outlines; lines stayed only where needed (internal lines on hands and faces), and value carried the rest.
  - LFPR's M.O.E. tool gives painterly stroke styles, used subtly as grain that "travels with the character".
  - A colour bible plus a colour script were used.
  - Backgrounds and character lighting used the same lighting references.
  - — [befores & afters](https://beforesandafters.com/2019/11/14/heres-what-made-the-2d-animation-in-klaus-look-3d/)
- **Stylized, not simulated light:**
  - Jakubowski: "I wanted to paint directly with light". They "didn't try to simulate the realistic light with all its nuances" and used passes for key, bounce, ambient, occlusion and rim. An automatic warm light-to-shadow transition on skin "makes it feel like flesh".
  - Szymon Biernacki (production designer): they kept "asking our lighting artists to simplify the shading", because "too 3d" lighting broke "the simple graphic statement". Lighting artists were judged on "volume understanding, shadow shape stylization".
  - — [Cartoon Brew, Alex Dudok de Wit, 14 Nov 2019](https://cartoonbrew.com/feature-film/how-klaus-draws-on-centuries-old-artistic-principles-to-push-2d-animation-forward-182325.html)

#### Land of the Lustrous / 宝石の国 (Orange, 2017)
- **Look target:**
  - VFX art director 山本健介: 「リアルとセルの間をねらっています」.
  - Gem hair is a refraction/reflection model coloured by self-illumination: 「屈折・反射用モデルで質感をつくり、自己照明で色をつくっているだけです」. Self-illumination is near 100% so the environment barely affects it.
  - Caustics are procedural noise, masked to neck and shoulders, and 「コンポジットで階調化」 (posterised in comp) instead of physically simulated V-Ray caustics, so they stay emotionally controllable.
  - Director 京極尚彦: 「CGは浮いているくらいで良いのです」.
  - — [CGWORLD, 2017-10-06](https://cgworld.jp/feature/201710-cgw231T2-houseki.html)
- **Lines, colour and backgrounds:**
  - Lines use Pencil+; normal-map-based edges were composited early on.
  - The target was hitting the colour-designation colours (色指定) rather than physical transparency.
  - Refraction and reflection were limited "as far as allowed", partly for render time.
  - CG grass was made to match the art boards (美術ボード).
  - — [CGWORLD, 2017-10-20](https://cgworld.jp/feature/201710-cgw231T2-houseki03.html)
- **Shot construction:**
  - One episode-7 cut uses 3D for the character camera work, a wide 2D-painted background, and a camera-mapped iceberg.
  - CG director 清宮 credits Phos's face-shadow placement for the mood. CG director 安田: shading is 「CGが一番苦手なところ」.
  - — [CGWORLD PR interview, 2018-05-25](https://cgworld.jp/interview/201805-orange.html)

#### Sanzigen and Polygon Pictures (Japanese 3DCG anime)
- **Sanzigen:**
  - Uetaka (3DCG animator/supervisor): shadowing is "the biggest thing … we have to make it look 2D".
  - Cel shading uses "less shading color instead of a shade gradient".
  - Models are broken or deformed for anime poses ("sometimes we need to disintegrate a character"), because a pose reads differently from another angle.
  - Camera tests are used.
  - Hair, eyes and face parts are reused.
  - — [pixivision, 2017-12-21](https://www.pixivision.net/en/a/3122)
- **Polygon Pictures:** Tohru Yamamori (Polygon Pictures, Kobe Studio Seminar 2016) defines cel look as "us[ing] 3DCG to imitate the look of 2D animation … normally achieved by using contour line rendering and toon shading", plus "reducing the number of frames animated per second". — [Kobe Univ. KSS](https://main.h.kobe-u.ac.jp/kobe_studio_seminar/articles/published/20161007_yamamori)
- **Lines finished in compositing:** for the KAIJU No. 8 Season 2 ED (Production I.G), Pencil+ 4 Line for After Effects was used, so lines were adjusted in compositing rather than fixed in 3D. This is a PSOFT vendor page. — [PSOFT](https://psoft.co.jp/en/product/gallery/20260127-kaiju-no-08/)

### Inferences
- **Common technical pattern:** stylization is controlled per element and per light, not by one global post filter. Examples: TMNT per-light channels, Klaus per-layer shapes, the Mitchells shadow-density stroke layers, Spider-Verse dots tied to light intensity.
- **What this means in URP:** keep the toon ramp and shadow tint as material/shader parameters (per material, or per zone via a global), not as a full-screen posterize. A single post-process "toon filter" is exactly the "Photoshop filter feeling" Mikros avoided.
- **Strokes and textures must be anchored:** Puss uses reference space, Spider-Verse rim dots follow character motion, Klaus grain "travels with the character", and Spider-Verse paper textures dissolve. For static backdrops under a fixed camera, swimming is less of a risk, but screen-space hatching would still crawl on animated props. Prefer UV/object-space brush textures baked into albedo.
- **Lines are art-directed:** across studios, lines are art-directed (hand-nudged, broken, colour-inherited, thickened in comp) rather than pure edge detection. The project's dark navy ink outline should therefore have authorable controls: per-object width, per-object on/off, crease/silhouette selection, and possibly colour inheriting the surface (Mitchells) instead of one uniform screen-space line.
- **Detail by screen size:** Puss and Mitchells both dial or simplify detail by distance or screen size, which matches the project's existing "budget by camera screen size" memory.

### Gaps
- **UNVERIFIED (search snippets only):** that Fortiche painted shadows and highlights directly into albedo and avoided procedural shading and automated lighting. This came from RedShark News and an Autodesk forum post, which are secondary or generic. The Mikros quote above independently calls Arcane a "baked lighting look". No Fortiche artist statement on this was opened.
- **UNVERIFIED:**
  - The FMX 2025 talk on Mari at Fortiche (speakers reportedly CTO Philippe Llerena and matte painting supervisor Martin Bailly); the page returned 404.
  - AWN's Charrue/Wanneroy Arcane interview (403).
  - The SyncSketch Wanneroy interview (redirected).
- **UNVERIFIED:** Sanzigen's BUBUKI BURANKI article on CGWORLD (Pencil+ lines thickened about 2 px with an After Effects "Choke" after rendering). The page timed out twice: https://cgworld.jp/feature/201604-cgw212t2-bbk01-3.html
- **UNVERIFIED:** AWN "Rewriting the Visual Rule Book on Spider-Verse" (403).
- **Not found:** a primary shading-band/shadow-colour spec for Land of the Lustrous backgrounds ("手描きの美術を再現したCG背景" is named in CGWORLD's intro, but I found no method).
- **Not found:** Polygon Pictures-specific shading rules; the Kobe slides' images were not text-readable.

---

## Q3. Recurring art-direction principles a backdrop style guide should adopt

### Takeaway
The productions agree on six things: simplify shading into graphic shapes; keep figure/ground value contrast as an explicit rule; use a colour bible and colour script with per-location or per-mood palettes; let shape language and palette both carry mood; spend detail where the action touches; and use a shared lighting reference so backgrounds and foreground objects match.

### Cited Findings
- **Simplify shading, judge shadow shapes:** Klaus production designers kept "asking our lighting artists to simplify the shading", because "too 3d" lighting broke "the simple graphic statement". Lighting artists were judged on "shadow shape stylization". — [Cartoon Brew](https://cartoonbrew.com/feature-film/how-klaus-draws-on-centuries-old-artistic-principles-to-push-2d-animation-forward-182325.html)
- **No smooth gradients:** Spider-Verse lighting rule: "avoiding smooth gradations", using dots and hatching instead. — [Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html)
- **Figure/ground value rule:** "always play the characters dark over light or light over dark", and lighting was split into near and far depth layers (Across the Spider-Verse). — [befores & afters](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/)
- **Colour bible and shared lighting references:** Klaus had a colour bible plus a colour script. Backgrounds and character lighting drew on the same lighting references so they matched. — [befores & afters](https://beforesandafters.com/2019/11/14/heres-what-made-the-2d-animation-in-klaus-look-3d/)
- **Palette and shape language per location or mood:**
  - Arcane Season 2: palette and "shape language" shift per faction or magic system (Black Rose "uncanny and dangerous").
  - A sunny Mucha-inspired palette for the commune.
  - A sickly yellow tied to a character's state.
  - Harsh cold white light for violence.
  - A neutral, quiet environment used as "a canvas" for a story layer (graffiti).
  - — [Netflix Tudum](https://www.netflix.com/tudum/features/arcane-season-two-behind-the-scenes)
- **Contrasting worlds by finish:** Mitchells contrasts worlds by finish: the rough handmade world vs. PAL's glossy, sharp, clean world. A limited palette (magentas, blues, pinks) was protected from FX colours. — [SIGGRAPH Blog](https://blog.siggraph.org/?p=13404); [befores & afters](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/)
- **Detail where characters interact:** Arcane backgrounds soften some areas and add detail where characters interact. — [80.lv](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds)
- **Detail by distance:** Puss in Boots dials stylized detail by distance. — [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)
- **Lighting restraint:** TMNT allowed "No unjustified rim lights". Puss, by contrast, used rim light deliberately as a graphic device. Both are explicit, shared rules. — [Mikros](https://www.mikrosanimation.com/en/news/before-and-afters-we-wanted-to-imply-teenage-imperfection-everywhere/); [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish)
- **Colour designation over physical accuracy:** Land of the Lustrous prioritised hitting the 色指定 colours over physical transparency, and limited reflection and refraction. — [CGWORLD](https://cgworld.jp/feature/201710-cgw231T2-houseki03.html)
- **Hand-made over precise:** The Dragon Prince aimed to make cel shading "feel hand-done and artful". — [Animation Scoop](https://animationscoop.com/interview-aaron-ehasz-and-justin-richmond-choose-their-destiny-on-the-dragon-prince/)

### Inferences (style-guide rules proposed for BGMaster backdrops)
- **Battle-area value separation:** state an explicit rule that characters read dark-on-light or light-on-dark. Because the backdrop surrounds a centre battle area, the battle floor should sit in a value band that guarantees character contrast. Surrounding theme props can then hold more contrast and saturation.
- **Shading simplification:** use 2 tones (lit/shadow) as the default, plus an optional third band only where form needs it. Avoid smooth ramps, and judge shadow shapes by silhouette (Klaus, Spider-Verse).
- **Per-theme colour bible and time-of-day colour script:** for each theme, set key light colour, shadow tint, ambient and outline colour per mood (e.g. day/dusk/night variants). The same reference drives backdrop and props (Klaus).
- **Detail budget by gameplay relevance and screen size:** put detail where the battle touches (edges of the battle area); simplify the far rows (Arcane, Puss, Mitchells).
- **Shape and palette language per theme or faction:** Arcane shows this works at series scale; it maps to the theme system.
- **Lighting-rule list per theme:** e.g. whether rim light is allowed, the shadow direction convention and the maximum saturation of lights. Write it down as rules the way Spider-Verse and TMNT did.

### Gaps
- No primary source opened here documents a numeric value-grouping rule (e.g. a 3-value or 5-value plan) or a full colour script for any of these shows. Klaus mentions a colour script, but its content wasn't published in what I opened.
- Dragon Prince colour and lighting principles are undocumented in the sources I could reach.

---

## Q4. Which techniques are offline-only, and which have real-time equivalents (Unity 6 URP, fixed high-angle camera)?

### Takeaway
Most of these productions' looks rest on offline-only machinery: ML line prediction, per-shot nudged ink, paint simulation, subtractive pigment compositing, per-shot paint-over, and eight-layer tracked lighting. The underlying ideas, though, have direct real-time equivalents: stepped toon ramps, tinted shadows, outline passes with per-object control, object/UV-space brush and halftone textures, painted or baked light in albedo, per-light stylization, distance-based detail, stepped animation, hand-drawn flipbook FX, and colour-offset instead of blur. A fixed high camera makes the "painted/baked" route especially viable, because view-dependent problems (line swimming, stroke sliding, line placement per angle) are largely removed.

### Cited Findings (what the sources say is costly or offline)
- **Dragon Prince:** the 2D-like shadow needs "heavy lifting on the rendering pipeline". Ink lines are "a whole separate piece of technology that's very complicated". A paint department cleans up shots by hand. — [Bardel](https://bardel.ca/retooling-animation-the-dragon-prince/)
- **Spider-Verse:** toon-shader lines were "ineffective" for the natural look wanted. Lines were hand-nudged in screen space with an ML first pass trained per character. — [fxguide](https://www.fxguide.com/?p=246246)
- **Across the Spider-Verse paint and comp:** the paint look is a Rebelle paint simulation run in the FX stage before lighting. — [SIGGRAPH History](https://history.siggraph.org/?p=129567) The Stroke System uses tens of thousands of strokes in 3D, and PigmentMerge does subtractive compositing. — [befores & afters](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/)
- **Klaus:** up to 8 tracked lighting layers merged into a "baked" look. — [befores & afters](https://beforesandafters.com/2019/11/14/heres-what-made-the-2d-animation-in-klaus-look-3d/)
- **Land of the Lustrous:** refraction and reflection were limited partly for render time. Caustics were faked as noise and posterised in comp. Hair self-illuminates so lighting barely affects it. — [CGWORLD](https://cgworld.jp/feature/201710-cgw231T2-houseki.html); [CGWORLD](https://cgworld.jp/feature/201710-cgw231T2-houseki03.html)
- **Japanese 3DCG anime:** lines are adjusted in compositing (Pencil+ 4 Line for AE). — [PSOFT](https://psoft.co.jp/en/product/gallery/20260127-kaiju-no-08/)

### Inferences: technique-by-technique transfer table (my judgement, not sourced claims)

| Technique (source) | Offline/real-time | Real-time equivalent in URP for BGMaster backdrops | Priority for this project |
|---|---|---|---|
| 2D-like stepped shadow, hand-chosen shadow shape (Dragon Prince, Sanzigen, Klaus "simplify the shading") | Ideas transfer | Lit-band ramp (1–2 steps) in the uber shader; shadow shape fixed by custom vertex normals or painted shadow masks; for static props, bake the shadow shape into albedo or vertex colour | High |
| Hand-painted 2D backgrounds behind 3D (Dragon Prince, Lustrous ep.7, Arcane projection) | Real-time viable | Painted or baked albedo on static backdrop meshes; camera-projected matte painting on far rows works because the camera is fixed | High for far rows |
| Ink lines as a separate system (Dragon Prince toonlines, Spider-Verse, Kismet) | ML and hand-nudged per shot is offline | Inverted-hull or screen-space depth/normal edge pass with per-object width, colour and on/off; authored crease edges in mesh; fixed camera removes per-angle line nudging | High (navy outline exists) |
| Outline colour inherits surface, slightly darker (Mitchells) | Real-time viable | Outline colour = surface albedo × darken factor, blended toward navy, instead of a single flat navy | Medium |
| Broken or gappy lines (Puss lantern, Arcane shaky freehand) | Real-time viable | Line-width noise texture in object/UV space; authored line breaks (exclude edges) | Medium |
| Lines finalised in compositing, thickening (Pencil+ AE, KAIJU) | Real-time viable | Outline as a URP renderer feature with a global width/threshold, so lines are tunable after assets are built | Medium |
| Avoid smooth gradients, use dots/hatching (Spider-Verse Hatcher/Thresher) | Real-time viable | Halftone or hatch texture in object/UV space driven by N·L; dot size tied to light intensity | Low–Medium (stylistic choice per theme) |
| Brush strokes anchored in reference space (Puss stamp maps), strokes thicken with shadow density (Mitchells) | Ideas transfer | Tri-planar or UV brush mask that modulates the band threshold (stroke-edged terminator); bigger strokes for far objects | Medium |
| Paint simulation, subtractive pigment comp, per-shot paint-over (Across SV, Dragon Prince paint dept.) | Offline only | Bake painterly detail into textures at authoring time | n/a |
| Per-light stylization channels (TMNT, Klaus layers) | Partly real-time | Separate key light (stepped), ambient (flat tint) and rim/bounce (optional, stepped) in the uber shader; per-theme toggles | Medium |
| Self-illuminated or unlit hero material (Lustrous hair) | Real-time viable | Unlit/emissive-tinted materials for signage, lanterns and crystals so they hold their colour-key value under any lighting | Medium |
| Detail simplified by distance (Puss, Mitchells, Arcane) | Real-time viable | Screen-size budget, LOD, texture detail and outline width scaled by distance | High (matches existing budget rule) |
| Stepped animation on 2s/3s, FX on 1s (Dragon Prince, Spider-Verse, Puss) | Real-time viable | Quantise animated-prop time (flags, water UV scroll, smoke flipbooks) to 12 or 8 fps steps | Medium (animated backdrop bits) |
| No motion blur; colour-offset instead of DOF (Spider-Verse) | Real-time viable | Disable motion blur/DOF in URP volume; optional chromatic offset only for special themes | Low |
| Hand-drawn 2D FX integrated with CG (Dragon Prince Harmony, Puss drawn lines, Spider-Verse hand-drawn sparks) | Real-time viable | Hand-drawn flipbook sprites or meshes for fire, smoke and magic with hard-edged "scalloped" shapes, rather than soft particles | Medium |
| Colour bible + colour script, shared lighting reference (Klaus), per-location palette/shape language (Arcane) | Process (engine-agnostic) | Per-theme colour key sheet (key colour, shadow tint, ambient, outline colour, sky) per time-of-day variant, stored with the theme package | High |
| Value rule "dark over light / light over dark" (Across SV) | Process | Battle-floor value band chosen to contrast with character sprites; check by greyscale capture | High |

### Gaps
- No source opened here measures real-time cost or describes a game-engine port of these specific film techniques. The transfer table is my engineering judgement. Game-specific real-time references (e.g. GDC talks) are outside this note's scope.
- I could not confirm whether The Dragon Prince's outlines were inverted-hull, edge-detect or geometry curves. That is the single most relevant missing fact for matching that show's line look.
