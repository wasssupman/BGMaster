using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// TrainPlatform: a wide island platform of an above-ground commuter station on a clear late afternoon; a train pulls
// in on the far track during the countdown and holds with its doors open (ArtSource/TrainPlatform/PRODUCTION.md).
// Painted textures per material (Codex tiles and two painted sheets), all on the shared Theme Cel shader through
// ExtraMaterials; no palette cells. Blender side: ArtSource/TrainPlatform/Source (tp_scene.py, tp_export.py).
// Battle area 21 x 12 m (user, 2026-12-07).
public static class TrainPlatformBuilder
{
    internal const string Root = "Assets/Art/TrainPlatform";
    internal const string ScenePath = "Assets/Scenes/TrainPlatform.unity";
    internal const string Renders = "ArtSource/TrainPlatform/Renders";
    internal const string Title = "Train Platform";

    static ThemeSceneBuilder.ExtraMaterial X(string name, string tex = null, bool repeat = false) =>
        new() { mat = "M_TP_" + name, tex = "T_TP_" + (tex ?? name), wrap = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp };

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "TrainPlatform", Title = Title, Root = Root, ScenePath = ScenePath,
        LayoutFile = "TrainPlatformLayout.json", RendersDir = Renders,
        // the shared builder needs a palette pair; no mesh uses these two (every face has real UVs)
        ColorsMat = "M_TP_Unused", GlowMat = "M_TP_UnusedGlow", ColorsTex = "T_TP_Concrete",
        PlazaMat = null, StreetMat = null, PlazaTex = null, StreetTex = null,
        ConfettiMat = "M_TP_Confetti", MotesMat = "M_TP_Motes", InkMat = "M_TP_Ink", VolumeAsset = "TrainPlatformVolume",
        ExtraMaterials = new[]
        {
            X("Platform", repeat: true), X("Concrete", repeat: true), X("Ballast", repeat: true), X("Metal", repeat: true),
            X("Ground", repeat: true), X("Town", repeat: true), X("Foliage", repeat: true), X("Wood", repeat: true),
            X("Tactile", repeat: true), X("CarBody", repeat: true), X("CarRoof", repeat: true),
            X("TrainSheet"), X("PropSheet"),
            // NYC restyle (user 2026-12-08, concept_nyc_20261208-001501)
            X("NYCSheet"), X("TrainGraffiti"), X("Brick", repeat: true), X("Ties", repeat: true),
            // unlit copy (made unlit after the build, see LitMaterials): the departure board's screen and the amber lamp
            X("PropSheetLit", "PropSheet"),
            // HQ pass (user 2026-12-08, concept_nyc_hq_20261208-005231): painted slabs, prop sheet 2, the lanterns' glass
            // (unlit, see LitMaterials) and the additive sunbeam
            X("Slabs"), X("Sheet2", "NYCSheet2"), X("Sheet2Lit", "NYCSheet2"), X("Shaft", "LightShaft"),
            // Tripo props (2026-12-08, ArtSource/TrainPlatform/Source/tp_tripo_post.py): one painted texture each
            X("FireCabinet"), X("Bench"), X("NewsboxY"), X("NewsboxB"), X("Payphone"),
            // polish 2026-12-08: Tripo column and lantern (its amber glass unlit, see LitMaterials), the hose window decal
            X("Column"), X("Lantern"), X("LanternLit", "Lantern"), X("HoseWindow"),
            // the lower part of the roof's rounded shoulders: the roof texture, darkened in TuneMaterials
            X("CarRoofShade", "CarRoof", repeat: true),
        }.Concat(FloorPaintMaterial()).ToArray(),
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Lamp"] = new() { color = new Color(1f, .70f, .35f), range = 2.2f, intensity = .7f },
        },
        DefaultLight = "Lamp",
        ArenaSize = new Vector2(21f, 12f),
        // DAYLIGHT (user 2026-12-08 "너무 석양톤인데 낮으로해"): the sunset grade of the NYC concepts is replaced by
        // day. The HQ concept (concept_nyc_hq_20261208-005231) still sets density and expression, no longer the tone.
        // (The sunset values: Ambient (.66,.52,.58), Background (.92,.74,.62), Key (1,.67,.52) x1.57 from 35 deg up,
        // Shade (.37,.30,.56), Mid (1,.77,.80), Sun (1,.854,.871), ShadeFloor (.05,.03,.08), Bloom tint (1,.82,.62).)
        // Sky-blue ambient, a near-white sun 55 deg up from the right and a little in front (the shadows still run to the
        // left, shorter), cool blue-violet shade, neutral lit tints.
        Ambient = new Color(.62f, .68f, .78f), Background = new Color(.70f, .82f, .95f),
        KeyColor = new Color(1f, .97f, .92f), KeyIntensity = 1.25f, KeyDirection = new Vector3(.209f, -.832f, -.514f),   // user turned the sun in the editor and saved it (2026-12-08 "저장하고해"); was (.55,-.82,-.16)
        // no rim light (user 2026-12-08 "rimlight는 왜 이있는거냐"): it came along from another theme's config, and with
        // it off the capture changed by 0.03/255 (112227 vs 111344); Theme Cel takes extra lights only as lantern pools
        // no rim glint override (user 2026-12-08 asked; tried (.50,.49,.46) with the shared THEME_RIM_EDGE at .85 and at .60:
        // 0.24 % / 1.35 % of pixels, +3/255 on the left column at most - the 48-degree camera sees no face that grazing)
        Rim = false, RimColor = new Color(1f, .96f, .88f), RimIntensity = .25f, RimDirection = new Vector3(.4f, -.4f, .8f),
        // cast shadows cut before the bands (ShadowStep); at 55 deg the floor's N.L (.82) sits in the lit band
        Shade = new Color(.46f, .50f, .70f), Mid = new Color(.90f, .91f, .96f), Sun = new Color(1f, .98f, .95f),
        StreetSun = new Color(1f, .98f, .95f), Saturation = 1.06f,
        ShadeFloor = new Color(.04f, .05f, .10f), Bands = new Vector4(.08f, .16f, .62f, .70f), ShadowStep = true,
        Glow = 1.6f, Flicker = 0f, LightFlicker = 0f,
        // post pass (user 2026-12-08 "post processing 적용됫나" → "ㄱㄱ"): the post did little more than the vignette
        // (bloom threshold 1.1 caught only the lantern glass). A lower threshold lets the sunlit stainless and the white
        // stripes glow softly; was 1.1 / .30 / .6
        BloomThreshold = .8f, BloomIntensity = .5f, BloomScatter = .65f, BloomTint = new Color(1f, .99f, .97f),
        // HQ pass: darker toward the edges, as the concept (daylight: a cool, neutral edge)
        VignetteIntensity = .28f, VignetteSmoothness = .42f, VignetteColor = new Color(.10f, .12f, .20f),
        // tone pass 3: the saturation boost pushed the orange-lit floor's blue down (measured 84 vs the concept's 110)
        // post pass: was 8 / 0; 24 / 12 (capture 111230) turned the beige floor peach and the yellow strips orange
        Contrast = 20f, PostSaturation = 4f,
        ConfettiColors = new[] { Color.clear, Color.clear }, ConfettiRate = 0f,
        // HQ pass: warm dust floating in the sun (the concept's motes)
        MotesName = "Train Platform Motes", MoteA = new Color(1f, .97f, .90f, .6f), MoteB = new Color(1f, .92f, .80f, .4f),
        MoteBoost = 1.4f,
        // HQ pass: the concept's bold outlines (screen-space ink, width at 1080p; the shader's range ends at 5)
        InkColor = new Color(.07f, .05f, .12f, 1f), InkWidth = 4.6f, InkCrease = .85f,
        Sway = .08f, Flutter = .04f,
        // the 2.4 cm wires cast dotted shadow-map lines across the platform: the overhead line casts none
        NoShadow = new HashSet<string> { "TER_TP_Ground", "SM_TP_Lamp", "SM_TP_GraffitiWalls", "SM_TP_LightShaft" },
        BoundsLog = new[] { "SM_TP_Platform", "SM_TP_CarA", "SM_TP_Stair" },
        KeyLightName = "Late Afternoon Sun", PostName = "Train Platform Post",
    };

    // 2026-12-11 the painted floor (theme-production/references/floor-paint.md, user "ㄱㄱㄱ"): one unique texture over
    // the floor the shots see (Tools/FloorPaint, ArtSource/TrainPlatform/Source/floorpaint.json); its material only
    // once the texture exists (the floor meshes use it only then)
    internal const string FloorPaintSpec = "ArtSource/TrainPlatform/Source/floorpaint.json";
    static IEnumerable<ThemeSceneBuilder.ExtraMaterial> FloorPaintMaterial()
    {
        if (File.Exists($"{Root}/Textures/T_TP_FloorPaint.png")) yield return X("FloorPaint");
    }

    [MenuItem("BGMaster/TrainPlatform/Rebuild Scene and Entrance")]
    public static void BuildMenu()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        BuildAll(false);
    }

    [MenuItem("BGMaster/TrainPlatform/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    public static void BuildFromCommandLine()
    {
        try
        {
            var args = Environment.GetCommandLineArgs();
            var stamp = BuildAll(args.Contains("-trainPlatformVideo"));
            // the game's map shots seen in this scene (a check that the floor holds from another camera), and the
            // floor-paint inputs through the theme's own battle camera
            if (args.Contains("-trainPlatformGameShots"))
                FloorPaintKit.CaptureGameShots(Camera.main, TrainPlatformGame.Shots, TrainPlatformGame.ContentOffset, 180f,
                                               Renders, "trainplatform", stamp);
            if (args.Contains("-trainPlatformFloorPaint"))
                FloorPaintKit.CaptureInputs(Camera.main, FloorPaintKit.Load(FloorPaintSpec), Renders, "trainplatform", stamp);
            EditorApplication.Exit(0);
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            EditorApplication.Exit(1);
        }
    }

    // Builds the scene, the countdown entrance and the looping props, and the captures. video: also frames for an mp4.
    public static string BuildAll(bool video)
    {
        AssetDatabase.Refresh();
        ThemeSceneBuilder.Build(Theme);
        // the shared builder imports extra textures at 1024: the painted floor keeps its 4096 x 2048 (79 px/m)
        var fpi = (TextureImporter)AssetImporter.GetAtPath($"{Root}/Textures/T_TP_FloorPaint.png");
        if (fpi && fpi.maxTextureSize != 4096) { fpi.maxTextureSize = 4096; fpi.SaveAndReimport(); }
        var scene = SceneManager.GetActiveScene();
        if (scene.path != ScenePath) throw new InvalidOperationException("The TrainPlatform layout did not build.");
        // HQ pass: the dust motes stay (the concept's sunbeams carry dust); the confetti goes
        var confetti = GameObject.Find("Falling Confetti");
        if (confetti) UnityEngine.Object.DestroyImmediate(confetti);
        LanternLights();
        // user 2026-12-08 ("자글자글"): hard shadow-map edges showed as sawtooth along every thin shadow (the eave, the
        // stripes, the window frames). Soft (filtered) shadows; Theme Cel's ShadowStep still cuts them into a crisp
        // edge, now a smooth one. (The mobile URP asset has no soft shadows and falls back to hard.)
        RenderSettings.sun.shadows = LightShadows.Soft;
        // user 2026-12-08 ("자글자글"): the PC pipeline's low shadow bias (depth .1, normal .5) peppered the car and
        // window frames with shadow acne. The sun is the theme's own light: its bias is set here, the shared URP assets
        // stay as they are (the mobile asset already uses 1 / 1).
        if (!RenderSettings.sun.TryGetComponent(out UniversalAdditionalLightData sunData))
            sunData = RenderSettings.sun.gameObject.AddComponent<UniversalAdditionalLightData>();
        sunData.usePipelineSettings = false;
        RenderSettings.sun.shadowBias = 1f;
        RenderSettings.sun.shadowNormalBias = 1f;

        var volume = GameObject.Find(Theme.PostName).GetComponent<Volume>();
        if (!volume.sharedProfile.TryGet(out Tonemapping tonemapping))
        {
            tonemapping = volume.sharedProfile.Add<Tonemapping>(true);
            AssetDatabase.AddObjectToAsset(tonemapping, volume.sharedProfile);
        }
        tonemapping.mode.Override(TonemappingMode.None);
        // post pass: warm lights and cool shadows, the Windblown / Hades II colour split, kept light for daylight
        if (!volume.sharedProfile.TryGet(out SplitToning split))
        {
            split = volume.sharedProfile.Add<SplitToning>(true);
            AssetDatabase.AddObjectToAsset(split, volume.sharedProfile);
        }
        split.shadows.Override(new Color(.36f, .44f, .68f));
        split.highlights.Override(new Color(.48f, .50f, .53f));   // a hair cool: daylight, not sunset (user)
        split.balance.Override(0f);
        // contrast lifted the warm-beige floor toward peach (capture 111315: R-B 36 -> 42): a faint cool filter keeps day
        // 2026-12-11 unity pass (user "스타일과 톤이 통일감있다고 보이나" -> "ㄱㄱㄱㄱ"): half as cool, so the floor, the train and
        // the props sit under one sunlight. Neutral (1,1,1) warmed the floor past the daylight look (R-B 29 -> 38, the old
        // "peach" mark is 42); the split's cool highlights stay (user's)
        if (volume.sharedProfile.TryGet(out ColorAdjustments cadj)) cadj.colorFilter.Override(new Color(.98f, .995f, 1.02f));

        EditorUtility.SetDirty(volume.sharedProfile);
        AssetDatabase.SaveAssets();

        TuneMaterials();
        LitMaterials();
        var director = TrainPlatformEntrance.Create();
        EditorSceneManager.SaveScene(scene);
        var stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        BattleCameraDefaults.ApplyTo(Camera.main, Theme.ArenaSize);
        string frames = TrainPlatformEntrance.Capture(director, stamp, video);
        BattleCameraDefaults.ApplyTo(Camera.main, Theme.ArenaSize);
        ThemeSceneBuilder.CaptureCamera(Camera.main, Path.Combine(Renders, $"trainplatform_battle_{stamp}.png"));
        EditorSceneManager.SaveScene(scene);
        Stats();
        Debug.Log($"[TrainPlatform] build complete, stamp {stamp}" + (frames != null ? $", frames {frames}" : ""));
        return stamp;
    }

    // Only the foliage sways: every other material has its sway and flutter at 0 (the Tripo-free props already carry
    // vertex colour 0, this is the belt and braces for meshes without it).
    static void TuneMaterials()
    {
        foreach (var x in Theme.ExtraMaterials)
        {
            if (x.mat == "M_TP_Foliage") continue;
            var m = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/{x.mat}.mat");
            if (!m) continue;
            if (x.mat == "M_TP_FloorPaint") m.SetFloat("_LanternGain", 0f);   // the painting carries the lantern pools
            // 2026-12-11 (user "스타일과 톤이 통일감있다고 보이나" -> "ㄱㄱㄱㄱ"): the painted prop sheets (barricades, boards,
            // signs) read as pure primaries on the painted floor: less saturated than the theme's 1.06
            if (x.mat is "M_TP_Sheet2" or "M_TP_PropSheet" or "M_TP_NYCSheet") m.SetFloat("_Saturation", .85f);
            m.SetFloat("_SwayAmount", 0f);
            m.SetFloat("_FlutterAmount", 0f);
            EditorUtility.SetDirty(m);
        }
        // user 2026-12-08 (the train "사각형 박스 느낌"): with the sun on the camera side, the roof's near shoulder took the
        // same band as the top and the arch read flat. Its lower faces keep the half-light colour even when lit: a
        // painted form shadow along the roof edge, as cel art draws a rounded edge
        var shade = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/M_TP_CarRoofShade.mat");
        if (shade)
        {
            shade.SetColor("_Sun", new Color(.66f, .68f, .80f));
            shade.SetColor("_Mid", new Color(.58f, .61f, .76f));
            EditorUtility.SetDirty(shade);
        }
        AssetDatabase.SaveAssets();
    }

    // HQ pass: a warm point light in each hanging lantern's glass (the export carries meshes only, so the socket is
    // added here). Theme Cel turns it into a light pool on the floor and the column.
    static void LanternLights()
    {
        var root = GameObject.Find(Title);
        foreach (var t in root.GetComponentsInChildren<Transform>(true).Where(x => x.name.StartsWith("PRP_Lantern")).ToList())
        {
            var go = new GameObject("LGT_Lantern");
            go.transform.SetParent(t, false);
            go.transform.localPosition = new Vector3(0f, -0.9f, 0f);       // the globe's centre (1.8 x 0.5 m under the hook)
            var l = go.AddComponent<Light>();
            l.type = LightType.Point;
            l.color = new Color(1f, .72f, .40f);
            l.range = 5f;
            l.intensity = 1.2f;                                            // daylight: a soft glow, no strong pool
            l.shadows = LightShadows.None;
            l.renderMode = LightRenderMode.ForcePixel;
        }
    }

    // M_TP_PropSheetLit: the prop sheet unlit, a little over 1 so the bloom catches the board screen and the lamp.
    static void LitMaterials()
    {
        // HQ pass: the lanterns' glowing glass, and the sunbeam as an additive unlit quad (black adds nothing)
        var glass = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/M_TP_Sheet2Lit.mat");
        glass.shader = Shader.Find("Universal Render Pipeline/Unlit");
        glass.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/T_TP_NYCSheet2.png"));
        glass.SetColor("_BaseColor", new Color(1.45f, 1.3f, 1.1f, 1f));
        EditorUtility.SetDirty(glass);
        // the Tripo lantern's glass faces (split off by colour in tp_tripo_post.py), unlit on the lantern's own texture
        var lglass = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/M_TP_LanternLit.mat");
        if (lglass)
        {
            lglass.shader = Shader.Find("Universal Render Pipeline/Unlit");
            lglass.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/T_TP_Lantern.png"));
            lglass.SetColor("_BaseColor", new Color(1.3f, 1.2f, 1.05f, 1f));
            EditorUtility.SetDirty(lglass);
        }
        var shaft = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/M_TP_Shaft.mat");
        shaft.shader = Shader.Find("Universal Render Pipeline/Unlit");
        shaft.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/T_TP_LightShaft.png"));
        shaft.SetColor("_BaseColor", new Color(.34f, .33f, .30f, 1f));    // daylight: a faint white beam
        shaft.SetFloat("_Surface", 1f);
        shaft.SetFloat("_Blend", 2f);                                       // additive
        shaft.SetFloat("_SrcBlend", (float)BlendMode.One);
        shaft.SetFloat("_DstBlend", (float)BlendMode.One);
        shaft.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
        shaft.SetFloat("_DstBlendAlpha", (float)BlendMode.One);
        shaft.SetFloat("_ZWrite", 0f);
        shaft.SetFloat("_Cull", 0f);
        shaft.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
        shaft.SetOverrideTag("RenderType", "Transparent");
        shaft.renderQueue = (int)RenderQueue.Transparent;
        EditorUtility.SetDirty(shaft);

        var m = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/M_TP_PropSheetLit.mat");
        m.shader = Shader.Find("Universal Render Pipeline/Unlit");
        m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/T_TP_PropSheet.png"));
        m.SetColor("_BaseColor", new Color(1.35f, 1.28f, 1.15f, 1f));
        EditorUtility.SetDirty(m);
        AssetDatabase.SaveAssets();
    }

    internal static Transform Find(string name)
    {
        var root = GameObject.Find(Title);
        var t = root ? root.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == name) : null;
        if (!t) throw new InvalidOperationException($"TrainPlatform layout is missing '{name}'.");
        return t;
    }

    static void Stats()
    {
        int tris = 0, verts = 0;
        foreach (var f in UnityEngine.Object.FindObjectsByType<MeshFilter>())
        {
            if (!f.sharedMesh) continue;
            for (int i = 0; i < f.sharedMesh.subMeshCount; i++) tris += (int)f.sharedMesh.GetIndexCount(i) / 3;
            verts += f.sharedMesh.vertexCount;
        }
        Debug.Log($"[TrainPlatform] scene: {tris} triangles, {verts} GPU vertices (mesh filters, instances counted)");
    }
}
