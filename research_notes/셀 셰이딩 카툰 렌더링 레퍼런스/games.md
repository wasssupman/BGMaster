# Shipped cel-shaded / ink-outline games: developer-documented techniques

Scope note: every bullet below was confirmed on the page linked next to it, which I opened during this research (2026-11-26). Primary sources are the developers' own handout, paper or slides. Secondary sources are marked **[secondary]** and name the talk they report. Candidates I could not source are listed under Gaps, not in the findings.

Source quality, best first:
1. Guilty Gear Xrd: the speaker's full GDC 2015 handout (34 pages, archived copy of ggxrd.com).
2. Team Fortress 2: the full Valve paper.
3. BLUE PROTOCOL: detailed CGWORLD and GameBusiness write-ups of CEDEC 2020 and 2021.
4. Genshin Impact: miHoYo's own Unite slides.
5. Hi-Fi Rush, Sable and Borderlands: articles that report talks or postmortems at a high level.
6. Wind Waker HD: Iwata Asks.

## Q1. What did each developer document (stepped shading, shadow colour, lighting control, outlines, texture rules, art direction)?

### Takeaway
The best-documented cases agree on three things:
- **Light/dark split.** It is a hard step whose threshold artists control directly, through vertex colour, edited normals, or a hand-painted ramp.
- **Shadow colour.** It is an authored colour per material (a tint, a hue shift, or cool rather than black), never just a darkened ambient multiply.
- **Lines.** They are deliberately controlled: inverted hull with per-vertex width (GGXrd), multi-source post-process edges with width packed into a buffer (BLUE PROTOCOL), or inked into textures by hand (Borderlands). Sable adds distance-faded outlines.
- **Noisy self-shadowing.** It is actively suppressed. GGXrd uses edited normals and threshold offsets. BLUE PROTOCOL keeps toon objects out of shadow-map self-shadows.

### Cited Findings

#### Guilty Gear Xrd (Arc System Works, UE3): GDC 2015 "GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D", Junya Christopher Motomura
Primary source: the speaker's handout. The original is ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf, which was offline today, so I read the Wayback copy: [Handout (archived)](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf).
- **Core principle:** "Kill everything 3D. If you find something that looks 3D, you just have to find a way to avoid it." The handout also says "while the math within the shader is always 'correct', 'correct' is just not good enough… every thing on screen has to be an intentional choice." — [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Stepped shading:**
  - The shader is "pretty simple": a generic `step` function decides lit or unlit. The default threshold is 90° from the light, but "it could be any other value".
  - Only three inputs matter: the Threshold, the Light Vector and the Normal Vector. The approach is to "Take full Control over those three."
  - In cel-shading "every little noise on the surface will become extremely distracting. The slightest difference in the surface normal may end up as a huge blotch."
  - Source: [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Threshold control:**
  - One vertex-colour channel offsets the threshold. Artists paint "areas more likely to be shaded", which acts as authored occlusion. A value of 0 makes an area "always shaded no matter what".
  - Textures were used the same way in places, but vertex colours were preferred. They are resolution-independent, interpolate cleanly without pixelation, and give instant preview feedback.
  - Source: [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Lighting control:** There is "no global lighting system affecting the characters". Each character has a dedicated light vector chosen to light its idle pose best. That light is fixed during battle and animated per frame in cut scenes. — [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Normals:** Normals were edited on "every major feature of the model", and faces especially were hand-crafted, "to get rid of unintentional shading". — [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Shadow colour:**
  - The handout says it is "not as simple as just multiplying the shaded area with an ambient color." Their study of anime found that the shade colour "expresses how solid that material is". Less solid materials pass more light, so their shades are lighter and tinted by what the material is made of (skin gets a red tint).
  - The implementation uses two textures. A Base texture gives the lit colour, and a Tint texture gives "how dark it gets when shaded". Shaded colour = Base × Tint.
  - Both textures are flat single-colour squares used "as color lookups", with no painted detail.
  - Source: [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Outlines:**
  - The method is a traditional "Inverted Hull": a darker second set of polygons, generated in the shader and expanded along the normals.
  - They chose it over a post-effect for three reasons: it previews in the modelling viewport, the vertex shader gives precise control, and widths can vary "in places we saw fit, even erasing it completely at times". Vertex colour controls the line properties.
  - Source: [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Interior lines:**
  - Lines are drawn as axis-aligned beams on the texture, with the UVs laid alongside them. How much the UV overlaps a beam sets the line thickness, and the result has no jaggies even in close-ups.
  - The cost is heavily distorted UVs, which was acceptable because no other detail is painted into the textures.
  - Source: [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Asset rules:**
  - Characters average about 40,000 triangles, with detail modelled in geometry.
  - There are no normal maps. Data is stored in vertex normals, vertex colours and UVs.
  - The animation uses "limited animation" (no interpolation between keys, about 500 bones, no simulation, heavy scale animation, per-key imperfection).
  - The handout explicitly says it covers mostly 3D character art and animation, not stages.
  - Source: [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **"X factor":** Motomura says "the Artist's Intention" is what made the difference: "All the techniques we used are actually nothing new." — [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)

#### Team Fortress 2 (Valve, Source): "Illustrative Rendering in Team Fortress 2", Mitchell, Francke, Eng (NPAR 2007 / SIGGRAPH 2007 course)
Primary source: the full paper — [Paper PDF](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf).
TF2 is soft illustrative shading, not hard cel, and it has no ink outlines. It is included because it is the best-documented environment and colour methodology for a stylised 3D shooter.
- **Illustration rules the team codified:**
  - "Shading obeys a warm-to-cool hue shift. Shadows go to cool, not black."
  - "Saturation increases at the terminator… The terminator is often reddened."
  - Source: [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Ramp shading:**
  - Lighting uses "Half Lambert": N·L scaled by 0.5, biased by 0.5, then squared.
  - The result is passed through an artist-painted 1D "diffuse light warping" texture.
  - The texture has "three regions: a grayscale gradient on the right, a cool gradient on the left and a small reddish terminator region in the middle."
  - Its rightmost value is only slightly above mid-grey because the shader multiplies by 2, which lets artists paint up to 2× "overbright".
  - Source: [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Ambient:** A directional "ambient cube" (six cosine-squared lobes, precomputed by the offline radiosity solver) supplies bounce light that grounds characters and models in the world. — [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Silhouettes:**
  - "Silhouettes are emphasized with rim highlights rather than dark outlines."
  - "High frequency detail is omitted where possible".
  - The nine classes are designed to read in pure silhouette.
  - Source: [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **World modelling:**
  - The team "deliberately avoided modeling the world in an overly complex or geometrically off-kilter manner as this would add an unnecessary level of visual noise".
  - Repetitive structures (bridge trusses, telephone poles, railroad ties) are kept to a minimum because "conveying the impression of repetition… is more important than representing every detail".
  - The approach is "almost impressionistic".
  - Source: [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Texture painting:**
  - Colours "border on realism, but with increased saturation and value contrast". The team palettes are analogous, "with muted colors dominating and small areas of saturation". Complementary accents go on small props (fire extinguishers, telephones).
  - World textures are "impressionistic… painterly and maintain a minimum level of visual noise", like Miyazaki background plates.
  - The textures have loose, visible brush strokes and were originally watercolours painted on canvas and scanned.
  - Abstract textures "hold up under magnification better than textures created from photo reference".
  - Source: [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Team contrast in architecture:** The red base uses warm colours, natural materials and angular geometry. The blue base uses cool colours, industrial materials and orthogonal forms. — [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Distance abstraction:**
  - Abstraction at distance relies on depth fog, normal-map minification and SpecVar maps.
  - The 3D skybox is "more painterly and is specifically modeled with less detail… prevents the skybox from generating high-frequency noise that would distract players."
  - Source: [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)

#### BLUE PROTOCOL (Bandai Namco Online / Bandai Namco Studios, UE4)
- **[secondary] CEDEC 2021 talk "BLUE PROTOCOLにおけるアニメ表現技法について ～実装編～"** (speaker 大井隆義, Executive Technical Director). All points below come from the [GameBusiness.jp report](https://www.gamebusiness.jp/article/2021/09/13/19051.html).
  - **Pipeline:** UE4 deferred + PBR, with small engine modifications rather than disabling UE4 lighting features.
  - **Lit and shaded colour:** The lit side of N·L uses BaseColor and the dark side uses ShadowColor.
  - **Lights that ignore normals:** Point lights and skylight/indirect light ignore normals so they do not add unwanted volume.
  - **Rim light:** It comes from a Sobel filter, so its edge thickness is uniform.
  - **ShadowColor:** It is a slightly different hue rather than a darkened value, so shadows keep their brightness. It is derived from BaseColor to save artist work instead of using separate shadow textures, with separate tables for clothing and skin.
  - **No self-shadowing on toon objects:** Toon-shaded areas do not receive shadow-map self-shadows. The article says these "need high resolution and would create fully dark areas", which is what the shadow colour is meant to avoid. Toon and non-toon objects get different shadow handling, including an offset shadow.
  - **Outline sources:** Outlines are a post-process-like pass from four sources: depth, object ID, normals, and painted G-buffer info.
  - **Outline data:** It is packed into RGBA in an extra G-buffer. R holds width, adjusted for camera distance and aspect ratio. G holds the inner-outline ID, B the texture-painted lines, and A a depth shift.
  - **Outline anti-aliasing:** TemporalAA blurred outlines by about 1 px, so outlines were written to stencil and given ResponsiveAA.
  - **Final post-process:** An anime-style diffusion effect.
  - **City scale:** Placed actors were the main CPU/GPU/memory cost. A custom ISM/HISM instancing tool halved the actor count to reach 60 fps.
- **[secondary] CEDEC 2020 art session.** The report lists speakers 奥村大悟 (AD), 角広昭 (character lead), 長尾弘子 (background lead) and others. All points below come from the [CGWORLD report](https://cgworld.jp/feature/202011-cedec2020-bluep.html).
  - **Background modelling:** Backgrounds are modelled realistically in ZBrush. The anime look comes from **reducing texture information**, not from simpler models.
  - **Rocks:** Photoreal information is omitted, edges are emphasised, and hand-painted colour unevenness is added.
  - **Texturing consistency:** Substance Painter with shared materials, filters and generators keeps quality consistent across artists and enables mass production.
  - **Grass:** Texture colour information decreases with camera distance, with distant grass shifting to a lighter yellow-green. Field-wide colour unevenness comes from a mask, and wind shimmer comes from a scrolling additive highlight texture.
  - **SNN filter:** A Symmetric Nearest Neighbor post filter flattens detail on distant rocks for a hand-drawn look.
  - **Shadow colour by distance:** It can be set by camera distance, with near/far thresholds parameterised. The main shadow and the shadow edge are controlled separately.
  - **Exaggerated shadows:** Shadows are sometimes exaggerated on purpose (for example, extended leaf shadows) even though this is unphysical.
  - **パラ:** A screen gradient that softens flat fills, with sunshafts tied to the sun position, built from UE4 post-process materials.
  - **Time of day:** Morning, noon, evening and night post effects are blended by time of day.
  - **Shade detection:** The system detects when the camera is in shade and switches effects over several seconds.

#### Hi-Fi RUSH (Tango Gameworks, customised UE4): GDC 2024 "3D Toon Rendering in Hi-Fi RUSH", Kosuke Tanaka and Takashi Komada
- **[secondary] What the 80.lv report gives:**
  - Toon shading was "used for the entire game, both characters and environment", at "60 FPS at native resolution".
  - The renderer is a deferred toon renderer. Customised UE4 passes plus the team's own passes are "stylized and combined inside deferred rendered post-process volumes".
  - Topics named: comic shader, toon light, shadows, static shadow map, GI, toon face shadow.
  - No band counts, outline method or shadow colour are given.
  - Source: [80.lv](https://80.lv/articles/the-making-of-hi-fi-rush-s-3d-toon-rendering-style)
- **[secondary] Epic Games Japan's Unreal Fest Gold Coast 2023 deck** (Nori Shinoyama): Hi-Fi RUSH "Added hatching effect into Ambient Occlusion pass". — [Docswell deck](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936)

#### Sable (Shedworks, Unity): GDC 2022 talk by creative director Gregorios Kythreotis
All points below come from the [Game Developer report](https://gamedeveloper.com/gdc2022/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability) **[secondary]**.
- **Constraints:** The team needed a style that was quick to produce and iterate, visually consistent and distinctive. Flat shading met those needs.
- **Influences:** Moebius, Studio Ghibli and Carlo Scarpa.
- **Main problem:** Depth is hard to read when 3D is flattened to 2D, and flat shading removes the usual cues.
- **Fix:** A layered build of flat shading, then lighting, then fog, then outlines.
- **Outlines:**
  - They are "a really useful tool" for depth, and they convey perspective and scale as vistas recede.
  - Some environments use gridded lines that overlap and underlap, with texturing and placement designed around them.
  - Outlines fade in opacity with distance. Without that, "objects would just pop in", which was "ugly and a real problem".
- **Distant fog:** It was "really, really key" for mid- and long-range readability. It is customised per biome and is the framework for the day-night cycle.
- **Lighting:** Lighting tells players where they and objects sit on a surface. Moonlight was given a shadow so characters cast shadows as often as possible.

#### Borderlands (Gearbox, UE3): Game Developer magazine postmortem (Feb 2010), Aaron Thibault
All points below come from the [Game Developer postmortem excerpt](https://www.gamedeveloper.com/game-platforms/postmortem-highlights-behind-the-scenes-of-i-borderlands-i-).
- **Workflow:** "color up" is better than "ink down" for the style, which the excerpt calls "a very different way of approaching art than game artists are used to". In a typical workflow, artists colour textures over baked normal and AO maps.
- **Inked detail:** "In our new style, most assets don't need a normal map because we ink in the details", compared to graphic-novel illustration.
- **Benchmark:** A team member with a comic-book background set the quality benchmark.
- **Not in this source:** It does not describe the outline or edge-detection method.

#### Genshin Impact (miHoYo, Unity): Unite Seoul 2020 "From Mobile to Console: Genshin Impact's rendering technology on Console", Zhenzhong Yi
Primary source: the slides, as republished by Unity Japan — [Docswell slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi).
- **Overall approach:** "PBR based stylized rendering", in which "lighting models of different materials are altered based on art requirements".
- **Look targets:**
  - The target is "Fresh, bright, clean, anime-like", not "Dirty, noisy, dark".
  - "Cool-looking technologies do not necessarily match the style of our game."
- **Shadows:** They must "provide enough details up close". Soft shadows are computed only in penumbra areas.
- **AO:** Static scenery uses AO volumes. Characters use capsule AO.
- **Time of day:** "Time of day + dynamic weather means we cannot use baked cubemap", so reflection probes are updated at runtime.
- **Tone mapping:** ACES was rejected because it "does not fit our game's style". Hue shift is simulated in the shader so assets need no modification.
- **[secondary] Further details from a blog summary of the same talk video:**
  - 8-cascade CSM with shadow caching.
  - Ambient light in 3-band SH.
  - Baked shadow and local-light SH data interpolated by time of day.
  - Indoor and outdoor probes split by an interior mesh.
  - Tone-mapping curve folded into the colour-grading LUT to keep artist-intended hue shift under HDR.
  - Source: [nugglet blog](https://nugglet.github.io/posts/2022/12/console_graphics_rendering_pipeline_genshin_impact)

#### The Legend of Zelda: The Wind Waker HD (Nintendo): Iwata Asks
All points below come from [Iwata Asks: The Wind Waker HD, "Archaeology"](https://www.nintendo.com/en-gb/Iwata-Asks/Iwata-Asks-The-Legend-of-Zelda-The-Wind-Waker-HD/The-Legend-of-Zelda-The-Wind-Waker-HD/4-Archaeology/4-Archaeology-807275.html).
- **Shared shader:** Takizawa says "practically the same shader" was used on Link across Zelda HD Experience, Skyward Sword and The Wind Waker HD, and the shading matched.
- **Remake data:** The HD team hardly touched the 3D modelling data and adjusted the images. Dohta notes that some data "might clearly look weird in the data but look great in the original art".
- **Bugs kept:** Iwata says "When working on the shading, you even recreated the bugs!"
- **Not in this source:** It gives no shading or outline specifics.

#### Other UE4 Japanese toon titles: Epic Games Japan deck
All points below come from [Epic Games Japan, "Stylized Rendering Insights from Japan" (Unreal Fest Gold Coast 2023)](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936) **[secondary]**.
- **Valkyrie Elysium:** Character outlines come from normal boundaries against the background, depth and material ID. **Background outlines use depth and shading model.** Custom post-processing adds "various colors to shadow areas".
- **No More Heroes 3:** A Fresnel node gives pseudo-rim lighting and edge enhancement.
- **Shin Megami Tensei V:** Shadow mask, normal transfer, and anisotropic hair ("angel's ring").
- **NARUTO TO BORUTO Shinobi Striker:** Hatching in the shadows at characters' feet.

### Inferences
- The method that applies most directly to a Unity URP backdrop shader is GGXrd's three controls (threshold, light vector, normal) combined with BLUE PROTOCOL's ShadowColor-per-material approach:
  - Step N·L with a per-vertex threshold offset that acts as painted occlusion.
  - Take the shade colour from a per-material tint, hue-shifted rather than darkened.
- For **dark navy ink lines**, the closest documented precedent for environments is BLUE PROTOCOL (and Valkyrie Elysium) post-process edges from depth, normals and IDs. Width is stored per pixel and scaled by camera distance, so line weight can be authored per object.
- GGXrd's inverted hull gives finer per-vertex width control and an in-DCC preview. It is less robust for large environment meshes, though this is my inference: GGXrd used it only on characters.
- TF2's "shadows go to cool, not black", BLUE PROTOCOL's hue-shifted ShadowColor, and GGXrd's "not… multiplying… with an ambient color" make a three-source consensus against black or grey shadows. This supports navy-leaning shadow tints that match navy outlines.

### Gaps
- No primary or confirmed source found for:
  - Breath of the Wild art or toon rendering (CEDEC 2017 Nintendo sessions found were field level design, UI, sound and engineering).
  - The original Wind Waker shading method.
  - Okami, Jet Set Radio, Tunic, Cult of the Lamb, Hades II, Ni no Kuni, Dragon Quest XI, Honkai: Star Rail, Fortnite and Overwatch toon shading.
  - All of these are **UNVERIFIED** and excluded.
- **Hi-Fi RUSH:** The GDC Vault page returned 504 and needs login. Band counts, outline method and shadow colour remain unknown.
- **Sable:** Outline width and the line-drawing method are not in the report.
- **Borderlands:** Outline and edge-detection method unconfirmed. A Fandom interview quote ("all that ink is hand done") appeared only in a search snippet and was not opened, so it is **UNVERIFIED**.
- **GGXrd stages:** The handout covers characters. Stage/background techniques are not described in it.

## Q2. Which techniques transfer to ENVIRONMENTS, and which are character-only?

### Takeaway
Documented environment-applicable techniques:
- Hue-shifted shadow colour.
- Lights that ignore normals for fill and indirect light.
- No shadow-map self-shadowing on toon surfaces.
- Post-process edges with distance-scaled width.
- Distance-faded outlines and fog.
- Distance-based texture information reduction.
- Painterly low-noise textures.
- Reduced repetition and geometric noise.

Explicitly character-only in the sources:
- Hand-edited face normals, per-character light vectors, limited animation, capsule AO.
- GGXrd's ~40k-triangle, no-texture-detail asset rules.

### Cited Findings
- **Environment, shading (Hi-Fi RUSH):** Toon shading is applied to "both characters and environment". — [80.lv](https://80.lv/articles/the-making-of-hi-fi-rush-s-3d-toon-rendering-style)
- **Environment, shading (Genshin):** Environment shading is PBR-based stylised with per-material lighting-model changes, not a pure cel step. Static scenery uses AO volumes. — [Unite Seoul 2020 slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- **Environment, textures and distance (BLUE PROTOCOL):**
  - Realistic geometry with reduced texture information.
  - Grass colour detail decreasing with distance.
  - SNN filter on distant rocks.
  - Shadow colour by camera distance with separate main-shadow and edge control.
  - Deliberately exaggerated foliage shadows.
  - Source: [CGWORLD CEDEC 2020](https://cgworld.jp/feature/202011-cedec2020-bluep.html)
- **Applies to all toon-shaded objects (BLUE PROTOCOL):**
  - Normal-ignoring point, sky and indirect light.
  - No shadow-map self-shadowing on toon areas.
  - Post-process outlines from depth, ID and normals with distance-adjusted width.
  - The article lists these generally. The eyebrow ToonHairPass and the cheek-triangle normals are character-only.
  - Source: [GameBusiness CEDEC 2021](https://www.gamebusiness.jp/article/2021/09/13/19051.html)
- **Environment, outlines (Valkyrie Elysium):** Background outlines are generated differently from character outlines (depth + shading model, versus normal/depth/material ID). **[secondary]** — [Epic Games Japan deck](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936)
- **Environment, outlines and fog (Sable):** Outlines and fog are used mainly to read environment depth. Outline opacity fades with distance, and fog is set per biome. — [Game Developer](https://gamedeveloper.com/gdc2022/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability)
- **Environment, modelling and textures (TF2):**
  - World geometry avoids visual noise and minimises repetitive structures.
  - Textures are impressionistic with minimal noise.
  - Saturated accents are limited to small props.
  - The skybox is simplified and painterly.
  - Source: [TF2 paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Character-only (TF2):** Silhouette-first class design and clothing folds that echo silhouettes. — [TF2 paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Character-only (GGXrd):**
  - Per-character dedicated light vectors with "no global lighting system affecting the characters".
  - Hand-crafted face normals.
  - Limited animation.
  - The handout states its scope is "mostly… the 3D Character Art and the Animation".
  - Source: [GGXrd handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- **Character-only (Genshin):** Capsule AO is for characters only. — [Unite Seoul 2020 slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- **Assets, both (Borderlands):** "most assets don't need a normal map because we ink in the details". The rule was stated for assets generally, not only characters. — [Game Developer postmortem](https://www.gamedeveloper.com/game-platforms/postmortem-highlights-behind-the-scenes-of-i-borderlands-i-)

### Inferences
- **What transfers from GGXrd's character tools:** The vertex-colour threshold offset is a mesh-level tool, not a face-specific one. It should transfer to low-poly environment props as painted "always shaded" or "likely shaded" zones, for example under eaves and inside awnings. The hand-edited normals principle also transfers as a softer form: weighted or averaged normals on props so cel bands follow intended planes. Neither use is documented in these sources for environments, so both are inferences.
- **The fixed high-angle battle camera** makes GGXrd's "fixed light per subject in battle" idea attractive: one authored key-light direction per theme, chosen for the camera, rather than a physically motivated sun. This is an analogy, not a documented environment practice.
- **Outline width at distance:**
  - Sable fades opacity with distance; BLUE PROTOCOL scales width by distance.
  - A fixed battle camera has a limited depth range, so both techniques apply mainly to far-background ring props.

### Gaps
- None of the opened sources gives numeric outline widths (px or world units) for environments.
- None of the opened sources gives band counts (2 vs 3 tones) for environment shading.
- No opened source documents a cel-shaded game shown from a fixed high-angle camera. TF2, Sable, BLUE PROTOCOL and Genshin all use free third- or first-person cameras.

## Q3. How did they keep the style consistent across many areas, times of day and moods?

### Takeaway
Consistency was kept by:
- **Centralising look parameters:** master materials, shared Substance materials, filters and generators, and derived ShadowColor tables.
- **Treating fog and post effects as the per-area or per-time mood dials,** rather than repainting assets.
- **Codifying a small set of written rules:** cool shadows, a saturated terminator, muted base with small saturated accents, minimal noise.

### Cited Findings
- **BLUE PROTOCOL, time and shade:**
  - A master material holds many features. Morning, noon, evening and night post effects blend by time of day.
  - Camera-in-shade detection switches effects over several seconds.
  - Source: [CGWORLD CEDEC 2020](https://cgworld.jp/feature/202011-cedec2020-bluep.html)
- **BLUE PROTOCOL, cross-artist consistency:** Substance Painter with shared materials, filters and generators avoids skill-based variation. — [CGWORLD CEDEC 2020](https://cgworld.jp/feature/202011-cedec2020-bluep.html)
- **BLUE PROTOCOL, shadow colour:** ShadowColor is derived from BaseColor through tables (separate for clothing and skin) instead of per-asset shadow textures, which reduces artist workload. — [GameBusiness CEDEC 2021](https://www.gamebusiness.jp/article/2021/09/13/19051.html)
- **Sable, fog:** Fog is customised per biome and environment to vary tone, and it provides the framework for the day-night cycle. Moonlight was given shadows to keep night readable. — [Game Developer](https://gamedeveloper.com/gdc2022/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability)
- **Genshin, time and weather:**
  - Time of day plus dynamic weather rule out baked cubemaps, so probes update at runtime.
  - Hue shift lives in the shader, and the tone curve is folded into the grading LUT, so assets need no changes.
  - Sources: [Unite Seoul 2020 slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi); [nugglet summary](https://nugglet.github.io/posts/2022/12/console_graphics_rendering_pipeline_genshin_impact) **[secondary]**
- **TF2, written rules and team palettes:**
  - Codified illustration rules: cool shadows and a reddened, more saturated terminator.
  - A reference colour swatch for the red and blue bases, with analogous palettes and muted colours dominating.
  - Shared warm/angular versus cool/orthogonal architecture rules across all maps.
  - Source: [TF2 paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf)
- **Wind Waker HD, shared shader:** Re-using "practically the same shader" across titles kept the shading identical. — [Iwata Asks](https://www.nintendo.com/en-gb/Iwata-Asks/Iwata-Asks-The-Legend-of-Zelda-The-Wind-Waker-HD/The-Legend-of-Zelda-The-Wind-Waker-HD/4-Archaeology/4-Archaeology-807275.html)
- **Borderlands, quality bar:** With the new style "there was no doubt" about when an asset was finished, and a comic-artist team member set the quality benchmark. — [Game Developer postmortem](https://www.gamedeveloper.com/game-platforms/postmortem-highlights-behind-the-scenes-of-i-borderlands-i-)

### Inferences
- **For a multi-theme Unity project with one uber shader:** BLUE PROTOCOL and Genshin both moved per-mood variation into global or post layers and derived shadow colours from tables. Per-theme mood (night, dungeon, festival dusk) would then be a small preset: key-light direction and colour, shadow-tint table or hue shift, fog colour and density, outline colour, and a post gradient (パラ). Asset textures would stay unchanged.
- **Night and dark themes:** Sable's choice to give moonlight shadows, and Genshin's "fresh, bright, clean… not dirty, noisy, dark" target, suggest keeping night themes readable. Shift hue (toward navy or blue) rather than dropping value. This is an inference from the stated goals.

### Gaps
- No opened source gives concrete numbers for time-of-day palettes (colour values, light angles).
- No opened source describes dungeon or interior mood presets for a cel-shaded game. Genshin mentions an indoor/outdoor probe split only.
- No opened source states how weather (rain, snow) changes toon shading or outlines.
