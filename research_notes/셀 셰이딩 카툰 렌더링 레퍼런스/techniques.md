# Real-time toon shading and ink outlines: technical methods compared for Unity 6 URP (17.x, Forward+)

Scope: static cel-shaded environment props, fixed high-angle perspective camera at about 35 m, 1080p, Forward+.
Project context checked locally: the editor is 6000.6.3f1 with URP 17.6.0 (`ProjectSettings/ProjectVersion.txt`, `Packages/manifest.json`). The installed URP source is in `Library/PackageCache/com.unity.render-pipelines.universal@327d93d1cbc8`. URP source claims below were confirmed against that installed copy and against the public GitHub mirror linked in each line.
Conventions: "Cited Findings" lists what a source says. "Inferences" is my own engineering reasoning. Items I could not confirm from an opened page are marked UNVERIFIED and appear only under "Gaps".

---

## 1. Outline methods: quality, width control, crease lines, artifacts, cost, distance/fog handling, line colour

### Takeaway
For many static props seen from a fixed camera, use a full-screen edge-detection pass as the base. It runs on depth plus normals, optionally plus an object/material ID channel. It is the only method here that gives silhouettes and interior creases on every prop at a fixed per-pixel cost. Its weaknesses are noise at grazing angles, threshold tuning against non-linear depth, and weak per-object control. Inverted hull (clip-space extrusion) is cheap and stylable per object, but it needs smooth or baked normals and cannot draw interior creases. JFA and blurred-buffer methods only make sense for wide or glowing selection outlines.

### Cited Findings

**Taxonomy (NPR literature)**
- Line extraction algorithms fall into image-space methods, which "render something (such as a depth map or cosine-shaded model), then extract lines by doing some sort of image processing", object-space methods that work on the mesh, and hybrid multi-pass methods. Image-space methods are "fast, easy to implement, and provides some notion of view-dependent level of detail" but make it "difficult to control the appearance and stylization of the resulting lines". Object-space methods "provide good control over stylization" but are harder to map to GPUs. — [SIGGRAPH 2008 "Line Drawings from 3D Models", Algorithms notes](https://gfx.cs.princeton.edu/proj/sg08lines/lines-8-algorithms.pdf)
- The hybrid method is described as a standard pass followed by "render just the backfaces slightly enlarged". It needs no extra data structures or image processing, "However, just as with image-space algorithms, there is no control over stylization." — [same notes](https://gfx.cs.princeton.edu/proj/sg08lines/lines-8-algorithms.pdf)
- Object-space contour extraction loops over every edge, testing for one front-facing and one back-facing neighbour. It must solve visibility separately, by ray tracing or z-buffering. — [same notes](https://gfx.cs.princeton.edu/proj/sg08lines/lines-8-algorithms.pdf)
- The course defines silhouettes, contours, creases, suggestive contours, ridges/valleys and material boundaries as distinct line types, and covers line-density and level-of-detail control. — [SIGGRAPH 2008 class page](https://gfx.cs.princeton.edu/proj/sg08lines/)

**Inverted hull / vertex extrusion**
- The extrusion direction changes the result. Raw position inflates the mesh unevenly. Normalized position gives more uniform width. The vertex normal looks good on smooth shapes but leaves gaps on sharp corners. Smoothed normals baked into vertex colour fix the gaps but need setup, which can be scripted. — [Ameye, "5 ways to draw an outline" (2021)](https://ameye.dev/notes/rendering-outlines/)
- Extrusion space also matters. Object space suffers from scale and foreshortening distortion and measures width in object units. Clip space gives "an equal-width outline measured in screen pixels", which requires multiplying by w and correcting for aspect ratio. Quote: "Vertex extrusion outlines are simple and look good when done in clip space." — [Ameye](https://ameye.dev/notes/rendering-outlines/)
- Masking can cull front faces with a less-than-or-equal depth test, or use a stencil mask. The stencil route draws no inner lines, and overlapping objects merge into one outline. — [Ameye](https://ameye.dev/notes/rendering-outlines/)
- Golus calls it "very cheap, relatively versatile, and can do a very wide range of outline widths". He also writes that "it requires some very intentional content setup. Without that you can easily get split edges, holes, and other artifacts", and that it is "basically impossible to get consistent, pixel perfect outlines". He names Jet Set Radio and Guilty Gear Xrd -SIGN- as inverted-hull examples. — [Ben Golus, "The Quest for Very Wide Outlines" (read via archive.org copy)](https://web.archive.org/web/20250105004136/https://bgolus.medium.com/the-quest-for-very-wide-outlines-ba82ed442cd9)
- Advantages listed: lines are always clean because they are polygons, and thickness is easy to adjust. Disadvantages listed: it generally draws no interior detail, it "prone to clipping" into neighbouring geometry such as the ground, it doubles polygon count, and "hard edges and concave areas will create holes". — [Kodeco / Tommy Tran, UE4 Toon Outlines (2018)](https://www.kodeco.com/92-unreal-engine-4-toon-outlines-tutorial)
- NiloCat's URP example extrudes along the world normal by `_OutlineWidth * GetOutlineCameraFovAndDistanceFixMultiplier(positionVS.z)`. In perspective that multiplier is `saturate(abs(viewZ)) * FOV * 0.00005`, so width grows with distance and keeps "similar width on screen across all camera distance". The `saturate` makes the outline fade out when closer than 1 unit. A `NiloGetNewClipPosWithZOffset` view-space Z push changes only `positionCS.z`, to hide unwanted outline parts and fix z-fighting. The outline colour is `surfaceColor * _OutlineColor`, which is tinted by the surface, not flat black. — [NiloOutlineUtil.hlsl](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/NiloOutlineUtil.hlsl), [NiloZOffset.hlsl](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/NiloZOffset.hlsl), [SimpleURPToonLitOutlineExample_Shared.hlsl](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample_Shared.hlsl)
- Unity Toon Shader offers two inverted-outline modes, Normal Direction and Position Scaling. It has a grayscale Outline Width Map, "Blend Base Color to Outline" (tinted lines), an Outline Color Map, and "Offset Outline with Camera Z-axis". "Farthest Distance to vanish" sets where the width reaches zero and "Nearest Distance to draw with Outline Width" sets where it is at its maximum, so width fades with distance. A "Baked Normal Map" can supply smoothed normals for the extrusion. — [UTS manual: Outline Settings](https://docs.unity3d.com/Packages/com.unity.toonshader@0.11/manual/Outline.html)

**Screen-space edge detection (depth / normals / colour / IDs)**
- Operators: Roberts cross uses 2x2 kernels and 4 samples. Sobel uses 3x3 kernels and 9 samples and "generally smoother results". — [Ameye](https://ameye.dev/notes/rendering-outlines/)
- Because depth is non-linear, the depth threshold should scale with distance. A fresnel-based grazing-angle mask suppresses false edges. Each source (depth, normals, colour) can have its own weight and threshold. Per-object control is limited unless you render your own discontinuity texture, for example from vertex colours. — [Ameye](https://ameye.dev/notes/rendering-outlines/)
- Roystan's implementation samples four depth and four view-space-normal taps in an X pattern (Roberts cross: `sqrt(d0^2 + d1^2)`) and combines them with `max(edgeDepth, edgeNormal)`. Width grows in whole-pixel steps through `floor/ceil(_Scale*0.5)`, because the depth and normal buffers are point-sampled. The depth threshold is multiplied by depth (`_DepthThreshold * depth0`) to account for non-linear depth. Surfaces at steep angles to the camera produce false depth edges, so the depth threshold is scaled by `1 - dot(normal, -viewDir)`. Depth alone misses steps and other coplanar-ish creases, which is why normals are added. The tutorial recommends developing with AA off and finishing with SMAA High. It is built on the Built-in Post Processing Stack v2. — [Roystan, Outline shader](https://roystan.net/articles/outline-shader/)
- Laplacian convolution is the post-process approach in the UE4 tutorial. Pros listed: "Can apply to the entire scene easily", "Fixed performance cost", "Line width stays the same at various distances", "Lines don't clip into geometry". Cons listed: "Usually requires multiple edge detectors to catch all edges" and "Prone to noise". — [Kodeco](https://www.kodeco.com/92-unreal-engine-4-toon-outlines-tutorial)
- Quote: "Edge detection outlines are good when you need a full-screen outlining effect." — [Ameye](https://ameye.dev/notes/rendering-outlines/)

**Blurred buffer, brute force dilation and jump flood (silhouette-mask methods)**
- Method: render silhouettes into a buffer, optionally downscale, apply a separable blur (O(2N) instead of O(N²)), then composite. Suited to soft or glowing lines, with a "bigger impact on performance". — [Ameye](https://ameye.dev/notes/rendering-outlines/)
- Measured on an RTX 2080 Super at 1080p. Brute force 10 px radius: about 2.7 ms. Brute force 20 px: nearly 10 ms. Optimized brute force 30 px: about 2.5 ms. Gaussian blur 30 px: about 1.1 ms. JFA 30 px: about 0.6 ms. JFA 100 px: about 0.7 ms. JFA full-screen at 1080p: under 1 ms. — [Golus](https://web.archive.org/web/20250105004136/https://bgolus.medium.com/the-quest-for-very-wide-outlines-ba82ed442cd9)
- An interior stencil mask lets the outline skip interior pixels "and has the added benefit of making it composite accurately when MSAA is being used". JFA "can only support hard edges", so soft alpha needs alpha test or alpha-to-coverage. He adds a sub-pixel edge estimate to the JFA init pass for anti-aliasing, using diagonal taps that "ended up recreating Sobel on accident". — [Golus](https://web.archive.org/web/20250105004136/https://bgolus.medium.com/the-quest-for-very-wide-outlines-ba82ed442cd9)
- Geometry-shader silhouette methods: the "very convincing academic articles … all require adjacency data". Quote: "No real time engine I'm aware of actually supports this. And even if it did it still requires the mesh to have no seams." The fallback of generating outline geometry on every triangle "end up being way worse for performance than something like the vertex push method". — [Golus](https://web.archive.org/web/20250105004136/https://bgolus.medium.com/the-quest-for-very-wide-outlines-ba82ed442cd9)
- Rim/fresnel "outlines" only ever draw inside the silhouette, look poor on cubes, and give uneven widths. Quote: "only work well on spherical objects." — [Ameye](https://ameye.dev/notes/rendering-outlines/)

**Pencil+ 4 Line for Unity (offline-quality line tool)**
- Edge types supported in the Unity version: Outline, Open Edge, Object, Intersection, Smoothing Boundary, Material ID Boundary, Normal Angle and Wireframe. Selected Edge is not supported in Unity. It also has Reduction Based on Distance, Line Size Map, Draw Hidden Lines, Brush Details, Z Depth, Ignore Object List, and Line Render Elements Output. The Unity version "has no Material functionality", but line functions are set through a Material Line Functions List. — [PSOFT Pencil+ 4 comparison chart](https://psoft.co.jp/en/support/faq/pencil4-comparison-chart/)

**AA interaction (URP docs)**
- TAA "uses frames from a color history buffer" and "often creates ghosting artifacts" when contrasting objects move quickly. TAA cannot be combined with MSAA, Camera Stacking or Dynamic Resolution. MSAA "is better at solving triangle-edge aliasing" but "does not fix shader aliasing issues such as specular or texture aliasing". FXAA is the cheapest option, and SMAA is "much sharper" than FXAA. — [URP manual: Anti-aliasing (6000.2)](https://docs.unity3d.com/6000.2/Documentation/Manual/urp/anti-aliasing.html)

### Inferences
- **Fit to this project.** With a fixed high-angle camera at about 35 m, the depth range across the battle backdrop is narrow. Constant-pixel lines from a full-screen pass will therefore read as roughly uniform in world terms as well. Distance scaling matters less than with a free camera. A fixed camera also has no camera motion, so TAA ghosting only comes from animated props or particles.
- **Edge sources by role.**
  - Depth catches silhouettes against the ground and background.
  - View-space normals catch creases, but only where the DepthNormals pass writes the shaded normal. A flat-shaded prop with split normals gives crisp creases. A smooth-shaded prop gives none.
  - An object or material ID channel catches coplanar boundaries that depth and normals both miss, for example a sign flush with a wall, or two props of different materials touching at the same depth and normal. This maps directly to Pencil+'s "Material ID Boundary" and "Object" edge types. In URP it needs either a custom renderer-list pass writing an ID target or reuse of a spare channel. The stock `_CameraNormalsTexture` has no free channel. Rendering-layer mask output (`_CameraRenderingLayersTexture`) is a possible source but I did not verify it.
- **Double lines.** If inverted hull and screen-space detection both run on the same prop, silhouettes get drawn twice at slightly different offsets. Pick one method per object class, or mask the hull objects out of the full-screen pass with stencil or ID.
- **Thin parts.** Image-space detection on 1-2 px thin geometry (cables, poles, festival bunting) flickers or breaks up, because the point-sampled 2x2 or 3x3 taps can miss the feature entirely. Inverted hull keeps thin parts continuous but makes them look heavier.
- **MSAA.** URP's depth and normals textures are resolved, single-sample copies, so a full-screen edge pass does not get MSAA quality on its own lines. FXAA or SMAA after the outline pass is the conventional pairing, as in Roystan's SMAA recommendation.
- **Dark surfaces.** A pure-black line disappears on surfaces that are already in a dark shadow band. A tinted line, such as NiloCat's `surfaceColor * _OutlineColor` or UTS's "Blend Base Color to Outline", keeps line-to-surface contrast proportional. In a post pass the same effect comes from multiplying the scene colour sampled at the pixel, or the min of the neighbourhood, by a darkening factor instead of writing a constant colour.
- **Distance and fog.** For a post pass, fade or recolour the line by linear eye depth, or by the same fog factor the surface shader uses, so lines sink into fog rather than staying black on top of it. Run the outline pass before any full-screen fog, or apply fog after the outline composite, so both share one fog curve.

### Gaps
- UNVERIFIED: Borderlands outlines come from a Sobel post-process. Only community forum claims surfaced; no Gearbox technical source was opened.
- UNVERIFIED: Borderlands' interior lines are painted into textures. No source was found.
- UNVERIFIED: the Guilty Gear Xrd details: vertex-colour line width, camera-distance scaling, and "Motomura lines" (texture/UV-aligned interior lines). The GDC 2015 handout PDF (ggxrd.com) refused connections, and the Polycount post was only seen as a search snippet. Inverted hull use in GGXrd is confirmed only via Golus.
- I found no source with measured costs for Sobel versus Roberts full-screen passes at 1080p in URP.
- Stencil-based outlines beyond Ameye's masking note and Golus's interior mask were not separately researched.

---

## 2. Toon shading: thresholds vs ramps, band AA, cast shadows, additional lights, ambient, specular/rim, shadow colour

### Takeaway
Every reference implementation thresholds a light term with a narrow `smoothstep`, and some scale it with derivatives. A ramp texture is the standard way to get more than two bands. Shadow colour is set by the artist (a lerp toward a shadow colour, or separate shade maps), not by multiplying the albedo toward black. Implementations differ on two points: whether shadow attenuation is folded into N·L before the threshold or applied after it, and how they combine additional lights. NiloCat thresholds N·L first and then multiplies the filtered shadow. Roystan multiplies shadow into N·L first.

### Cited Findings
- **Roystan (Built-in RP, Unity 2018.3).**
  - Bands: a hard `NdotL > 0` step aliases, so the final version uses `smoothstep(0, 0.01, NdotL * shadow)`. That is, `SHADOW_ATTENUATION` is multiplied into N·L before the threshold. For more than two bands it suggests a ramp texture sampled at `NdotL*0.5+0.5`.
  - Ambient: a constant HDR `_AmbientColor` (0.4 grey).
  - Specular: Blinn-Phong `pow(NdotH * lightIntensity, _Glossiness^2)`, thresholded with `smoothstep(0.005, 0.01, …)` and masked to lit areas.
  - Rim: `(1 - dot(view, normal)) * NdotL`, thresholded with `_RimAmount` and `_RimThreshold`.
  - — [Roystan, Toon shader](https://roystan.net/articles/toon-shader/)
- **Prideout.** A constant epsilon "is good only for a given distance from the camera. If you zoom in, it'll look blurry; if you zoom out, it'll look aliased". The fix is `E = fwidth(x)` with a linear ramp `clamp(0.5*(x - edge + E)/E, 0, 1)` inside ±E of each band edge, applied to every diffuse band transition and to the specular edge. — [Prideout, "Antialiased Cel Shading"](https://prideout.net/blog/old/blog/index.html@p=22.html)
- **NiloCat URP example.** The lighting function is shared by main and additional lights:
  - `litOrShadowArea = smoothstep(_CelShadeMidPoint - _CelShadeSoftness, _CelShadeMidPoint + _CelShadeSoftness, NoL)`
  - then `*= occlusion`
  - then `*= lerp(1, light.shadowAttenuation, _ReceiveShadowMappingAmount)`
  - then colour is `lerp(_ShadowMapColor, 1, litOrShadowArea)`.

  So the shadow map is applied after the N·L threshold and is not re-thresholded. The rest of the model:
  - The shadow-test position is offset along the light direction (`_ReceiveShadowMappingPosOffset`) to hide self-shadow acne.
  - GI uses only `SampleSH(0)`, the constant SH term ("hide 3D feeling by ignoring all detail SH"), clamped by `_IndirectLightMinColor`.
  - Additional lights use `saturate(light.color)`, clamp distance attenuation to at most 4, are scaled by 0.25, and are summed.
  - The composite is `albedo * max(indirect, main + additionalSum)`.

  — [_LightingEquation.hlsl](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample_LightingEquation.hlsl), [_Shared.hlsl](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample_Shared.hlsl)
- **Unity Toon Shader.**
  - Three colours (Base, 1st Shade, 2nd Shade) "play key roles". Light and shadow colours can be set "regardless of actual light colors in the scene", with control over whether the directional light colour affects materials. — [UTS manual index](https://docs.unity3d.com/Packages/com.unity.toonshader@0.11/manual/index.html)
  - 1st and 2nd Shading Maps are separate textures. 1st/2nd Shading Position Maps fix where shadows fall, in UV space. — [UTS: Three Color Map and Control Map](https://docs.unity3d.com/Packages/com.unity.toonshader@0.11/manual/Basic.html)
  - Controls: Base Color Step, Base Shading Feather, Shading Color Step, 1st/2nd Shading Feather, and a "System Shadow Level" that blends received shadows into the toon ramp. A point-light "Step Offset" fine-tunes steps for ForwardAdd lights. — [UTS: Shading Steps and Feather](https://docs.unity3d.com/Packages/com.unity.toonshader@0.11/manual/ShadingStepAndFeather.html)
- **delt06 urp-toon-shader** (unmaintained; URP 12, Forward only):
  - a 2- or 3-step ramp with thresholds and smoothness, or ramp textures
  - "Configurable shadow color (both in multiplicative and 'pure' modes)"
  - per-pixel or per-vertex additional lights with optional specular and shadows
  - rim and specular, fog, SSAO, SRP Batcher compatibility

  — [delt06/urp-toon-shader README](https://github.com/delt06/urp-toon-shader)

### Inferences
- **Shadow halo.** If `shadowAttenuation` (soft PCF, so 0 to 1 across the penumbra) is multiplied into N·L and the product then crosses several band thresholds, the penumbra turns into a thin ring of the middle band around every cast shadow. Roystan's single 0-0.01 threshold hides this. A three-band shader does not. The NiloCat order avoids rings by not re-thresholding the shadow map: threshold N·L alone, then multiply or lerp by shadow. The cleanest option for a banded look is to threshold the shadow separately with its own narrow `smoothstep`, or `fwidth`-AA it, take `min(bandedNdotL, shadowMask)`, and give the shadow its own band colour.
  - The local project shader `Assets/Art/StreetFestival/FestivalCel.shader` (lines 75 and 91-92) computes `lit = saturate(N·L) * shadowAttenuation` and then applies two thresholds (0.15-0.17 and 0.52-0.545). That is exactly the pattern that produces a mid-band halo along soft shadow edges. It is a candidate cause to check visually.
- **Hard-shadow stair-stepping.** Thresholding a filtered shadow sharply shows the shadow-map texel grid again. Mitigations: keep soft shadows on and threshold with a width of several texels, raise shadow resolution or tighten cascades (a fixed camera at about 35 m allows a tight max shadow distance), or apply the threshold in screen space with `fwidth`.
- **Additional lights.** Quantise-per-light then sum (FestivalCel's lantern bands, and NiloCat with an internal `smoothstep`) keeps each pool's rings crisp, but overlapping pools stack into extra bands. Sum-then-quantise gives one consistent band set where pools overlap, but needs the unclamped sum first, and coloured lights then share one threshold. With many lights per pixel under Forward+, sum-then-quantise also keeps the band count bounded.
- **Ambient.** NiloCat's `SampleSH(0)` constant-term approach, or a flat ambient, avoids soft gradients that fight the bands. Full SH reintroduces 3D shading on large surfaces.
- **Band AA.** Fixed `smoothstep` widths (FestivalCel: 0.02-0.06 in N·L units) are resolution- and curvature-dependent, as Prideout warns. On large flat props N·L hardly varies across a face, so this only matters on curved parts. Use `w = fwidth(x)` (or about 0.7-1.0 × that) around each edge.

### Gaps
- I found no primary source that explicitly documents the "halo band" artifact or prescribes separate thresholding of shadow attenuation. The reasoning above is mine.
- Stylised specular for environments (anisotropic, or highlight maps as in UTS Highlight) was not researched in depth.
- The GGXrd threshold-texture, vertex-colour and normal-editing techniques remain UNVERIFIED (see section 1 gaps).

---

## 3. Unity URP 17.x specifics

### Takeaway
In URP 17.1 and later (Unity 6.1+) the Forward+ keyword is `_CLUSTER_LIGHT_LOOP`, and `_FORWARD_PLUS` is a deprecated alias. In cluster mode `GetAdditionalLightsCount()` returns 0. Custom toon shaders must therefore iterate with `LIGHT_LOOP_BEGIN/END`, and must add a separate loop over `URP_FP_DIRECTIONAL_LIGHTS_COUNT` if extra directional lights should count. Full-screen outline passes should be render-graph `ScriptableRenderPass`es that request `ScriptableRenderPassInput.Normal`, with every opaque shader providing a `DepthNormals` pass.

### Cited Findings
- **Keyword and loop names.**
  - Core.hlsl: `#if defined(_CLUSTER_LIGHT_LOOP)` defines `USE_CLUSTER_LIGHT_LOOP 1`, and then forces `_ADDITIONAL_LIGHTS` on and `_ADDITIONAL_LIGHTS_VERTEX` off. — [URP Core.hlsl (master)](https://github.com/Unity-Technologies/Graphics/blob/master/Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl)
  - "_FORWARD_PLUS keyword deprecated in 6.1". It maps `_FORWARD_PLUS` to `_CLUSTER_LIGHT_LOOP`, `USE_FORWARD_PLUS` to `USE_CLUSTER_LIGHT_LOOP`, and the subtractive check likewise. It emits a warning that compile times "may be negatively affected". — [ForwardPlusKeyword.deprecated.hlsl](https://github.com/Unity-Technologies/Graphics/blob/master/Packages/com.unity.render-pipelines.universal/ShaderLibrary/ForwardPlusKeyword.deprecated.hlsl)
  - Both were confirmed in the locally installed URP 17.6.0.
- **Light loop.**
  - In cluster mode `LIGHT_LOOP_BEGIN` creates a `ClusterIterator` from `inputData.normalizedScreenSpaceUV` and `inputData.positionWS`, iterates `ClusterNext`, and adds `URP_FP_DIRECTIONAL_LIGHTS_COUNT` to the index. The macro therefore requires a local variable named `inputData` with those two fields filled in.
  - `GetAdditionalLightsCount()` returns 0 in cluster mode ("Counting the number of lights in clustered requires traversing the bit list").
  - These were read in the 6000.0 branch under the older `USE_FORWARD_PLUS` names and confirmed in installed 17.6 under the `USE_CLUSTER_LIGHT_LOOP` names. — [RealtimeLights.hlsl (6000.0/staging)](https://github.com/Unity-Technologies/Graphics/blob/6000.0/staging/Packages/com.unity.render-pipelines.universal/ShaderLibrary/RealtimeLights.hlsl)
  - URP's own PBR path runs `for (lightIndex = 0; lightIndex < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); ...)` over the extra directional lights first, then the cluster `LIGHT_LOOP_BEGIN` for punctual lights. — [Lighting.hlsl (6000.0/staging)](https://github.com/Unity-Technologies/Graphics/blob/6000.0/staging/Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl)
  - `MAX_VISIBLE_LIGHTS` uses `MAX_VISIBLE_LIGHT_COUNT_DESKTOP` on desktop. The UBO and SSBO limits are 32 and 256. — [Input.hlsl (6000.0/staging)](https://github.com/Unity-Technologies/Graphics/blob/6000.0/staging/Packages/com.unity.render-pipelines.universal/ShaderLibrary/Input.hlsl)
- **Forward+ behaviour.** Forward+ has "no limit to the number of lights that can affect each GameObject" but keeps a per-camera limit. It splits the screen into tiles and uses only the lights affecting each tile. It ignores the URP Asset's Main Light, Additional Lights and Per Object Limit settings. — [URP manual: Forward and Forward+ (6000.2)](https://docs.unity3d.com/6000.2/Documentation/Manual/urp/rendering/forward-rendering-paths.html)
- **SRP Batcher.** All material properties must be in one `UnityPerMaterial` CBUFFER, and engine built-ins in `UnityPerDraw`. Objects must not use MaterialPropertyBlocks, and particles do not qualify. Compatibility is shown in the shader Inspector. — [Unity manual: SRP Batcher materials (6000.2)](https://docs.unity3d.com/6000.2/Documentation/Manual/SRPBatcher-Materials.html)
  - NiloCat's comment: "put all uniforms of all passes inside this single UnityPerMaterial CBUFFER! else SRP batching is not possible!" That includes outline-pass uniforms. — [_Shared.hlsl](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample_Shared.hlsl)
- **Render graph blit.**
  - Use `renderGraph.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(mat, src, dst, pass), "name")` from `UnityEngine.Rendering.RenderGraphModule.Util`.
  - To avoid blitting back, set `frameData.cameraColor = destinationTexture`, or `resourceData.cameraColor` in practice.
  - `returnBuilder: true` returns the builder for customisation, for example declaring extra texture reads.
  - With a default material it may become `AddCopyPass`, which uses framebuffer fetch.
  - The shader template is Assets > Create > Shader > SRP Blit Shader.
  - — [URP manual: Blit using render graph (6000.2)](https://docs.unity3d.com/6000.2/Documentation/Manual/urp/render-graph-blit.html)
- **Compatibility Mode.** "Unity no longer develops or improves the rendering path that doesn't use the render graph API." Shaders used with the Blitter API must be hand-coded, not Shader Graph. — [URP manual: Compatibility-mode renderer feature example](https://docs.unity3d.com/6000.2/Documentation/Manual/urp/renderer-features/how-to-fullscreen-blit.html)
- **Renderer feature lifecycle.** Create resources in `Create`, not in `AddRenderPasses`, which runs per camera. Access camera targets in `SetupRenderPasses`. Release in `Dispose`. — [URP manual: Scriptable Renderer Feature API reference (6000.2)](https://docs.unity3d.com/6000.2/Documentation/Manual/urp/renderer-features/scriptable-renderer-features/scriptable-renderer-feature-reference.html)
- **ScriptableRenderPassInput.** "URP adds render passes to generate the inputs, or reuses inputs that are already available from earlier in the frame." `Normal` is sampled via `DeclareNormalsTexture.hlsl` and `SampleSceneNormals`, `Depth` via `DeclareDepthTexture.hlsl` and `SampleSceneDepth`. — [URP 17.6 API: ScriptableRenderPassInput](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.6/api/UnityEngine.Rendering.Universal.ScriptableRenderPassInput.html)
- **Lit.shader keywords.** Stock Lit's forward pass declares `#pragma multi_compile _ _CLUSTER_LIGHT_LOOP` (17.6 local copy) and ships `ShadowCaster`, `DepthOnly` and `DepthNormals` passes. — [Lit.shader (6000.0/staging, `_FORWARD_PLUS` name)](https://github.com/Unity-Technologies/Graphics/blob/6000.0/staging/Packages/com.unity.render-pipelines.universal/Shaders/Lit.shader)
- **NiloCat example.**
  - About 7.9k stars, MIT licence, intended for Unity 2022.3 LTS. — [repo](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample), [README](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/README.md)
  - Its forward pass declares `_FORWARD_PLUS`, yet loops additional lights with `for (i < GetAdditionalLightsCount())` and `GetPerObjectLightIndex` instead of `LIGHT_LOOP_BEGIN`. — [SimpleURPToonLitOutlineExample.shader](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample.shader), [_Shared.hlsl](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample_Shared.hlsl)
  - The closed-source NiloToonURP lists Unity 6 (URP 17.x) support. — [README](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/README.md)

### Inferences
- **NiloCat under Forward+.** Given the two source facts above (cluster mode returns 0 lights, and NiloCat uses a count-based `for` loop), NiloCat's tutorial shader would silently drop all point and spot lights under Forward+. Do not copy its light loop into a Forward+ project. Use `LIGHT_LOOP_BEGIN` with a filled `InputData`.
- **FestivalCel's loop.** The local FestivalCel already uses `LIGHT_LOOP_BEGIN` with `_CLUSTER_LIGHT_LOOP`, which is correct. It has no directional-light pre-loop, so a second directional light would be ignored under Forward+. That is harmless if each theme has one key light.
- **Normals for edge detection.** A full-screen edge pass that wants normals must call `ConfigureInput(ScriptableRenderPassInput.Depth | ScriptableRenderPassInput.Normal)`. In render-graph code the textures come from `UniversalResourceData.cameraDepthTexture` and `cameraNormalsTexture`, declared with `builder.UseTexture`. Every custom opaque shader needs a correct `DepthNormals` pass. A shader without one writes nothing, and its props lose normal-based crease lines. FestivalCel does have `DepthOnly` and `DepthNormals` passes.
- **Outline pass placement.** `RenderPassEvent.BeforeRenderingPostProcessing`, as in Unity's example, puts the outline before bloom, tonemapping and FXAA/SMAA. Lines then get anti-aliased and tonemapped along with the scene.
- **SRP Batcher and inverted hull.** An inverted-hull second pass in the same shader keeps SRP Batcher compatibility only if its uniforms are in the same `UnityPerMaterial` CBUFFER. Per-object width via MaterialPropertyBlock would break batching. Use vertex colour or per-material values instead.

### Gaps
- I did not open the URP 17.x "Write a render pass using render graph" page or the URP package-sample `BlitWithMaterial` source, so exact current signatures for `UniversalResourceData` normals access are from memory. Verify them against the installed 17.6 samples.
- The ConfigureInput ordering bug and the CopyDepth interaction appeared only in search snippets of Unity Discussions and the issue tracker. UNVERIFIED.

---

## 4. Stylised fog and atmosphere, and how outlines interact

### Takeaway
I found no authoritative technical source on banded or quantised fog for toon rendering. Only commercial asset listings describe gradient, height and post-process fog for stylised URP scenes. URP's built-in fog is a per-fragment factor (`ComputeFogFactor` / `MixFog`) that a toon shader must apply itself. A full-screen outline pass has to be made fog-aware explicitly.

### Cited Findings
- URP's fog helpers live in `ShaderVariablesFunctions.hlsl`. Linear fog computes `saturate(z * unity_FogParams.z + unity_FogParams.w)`, and `MixFogColor(fragColor, fogColor, fogFactor)` blends only when a fog keyword is enabled. — [ShaderVariablesFunctions.hlsl (master)](https://github.com/Unity-Technologies/Graphics/blob/master/Packages/com.unity.render-pipelines.universal/ShaderLibrary/ShaderVariablesFunctions.hlsl)
- NiloCat's forward pass declares `#pragma multi_compile_fog`. — [SimpleURPToonLitOutlineExample.shader](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample.shader)
- delt06's toon shader lists "Fog" among its features. — [delt06/urp-toon-shader](https://github.com/delt06/urp-toon-shader)
- UTS fades inverted-hull outline width to zero at a "Farthest Distance to vanish". This is a distance-based line fade that pairs with fog. — [UTS Outline Settings](https://docs.unity3d.com/Packages/com.unity.toonshader@0.11/manual/Outline.html)
- Roystan scales the edge depth threshold with depth, so distant objects still produce edges. Without fog-aware fading, distant lines therefore stay at full strength. — [Roystan, Outline shader](https://roystan.net/articles/outline-shader/)

### Inferences
- The local FestivalCel forward pass shows no `multi_compile_fog` or `MixFog` in the lines inspected. If URP fog is enabled in a theme, these props would not be fogged. Check this.
- **Banded fog.** Quantise the fog factor (`floor(f*N)/N` with an `fwidth`-smoothed step) or look it up in a 1D ramp. Height fog adds `exp(-max(0, y - h0) * k)` to the factor. Apply it in the surface shader, so it is SRP Batcher-friendly, or as one full-screen pass after the outline composite, so lines and surfaces share the same curve.
- **Outline-fog interaction.** In a post outline pass, compute the fog factor from linear eye depth (`LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams)`) at the edge pixel. Then either lerp the line colour toward the fog colour, or multiply line opacity by `(1 - fogFactor)`. Otherwise black lines float in front of fogged surfaces. With a fixed camera at about 35 m the depth span is small, so a gentle fade over the far background band is enough.

### Gaps
- I found no GDC, SIGGRAPH or blog source on banded or quantised fog, or on fog-aware outline compositing. The asset-store listings from search (Flat Kit, Vertical Fog URP, Corgi Fog Gradient) were not opened and are not cited here.
- I found no commercial-game post-mortem describing how fog and ink lines were combined.
