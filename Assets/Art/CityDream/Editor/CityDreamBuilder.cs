using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Unity.Cinemachine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// CityDream: someone's dream of an empty New York avenue at dusk, about loneliness in the city; an empty bus pulls in
// during the countdown and opens its doors, nobody gets off (ArtSource/CityDream/PRODUCTION.md). The iso-feel test map
// (user 2026-12-10): the battle camera is turned 30 degrees so the avenue runs diagonally across the screen. Since
// 2026-12-11 the camera is the iso composition (Tools/Composition): the theme's pinned copy
// ArtSource/CityDream/Source/composition.json, framed by ThemeStageKit.FrameBoard like the game frames a board.
// Blender side: ArtSource/CityDream/Source (cd_scene.py, cd_export.py). Battle area 21 x 12 m, grown to 29 x 12 toward
// the upper right on 2026-12-11 ("맞아 29칸으로 늘려 진행해"): the board's size and centre come from the composition.
public static class CityDreamBuilder
{
    internal const string Root = "Assets/Art/CityDream";
    internal const string ScenePath = "Assets/Scenes/CityDream.unity";
    internal const string Renders = "ArtSource/CityDream/Renders";
    internal const string Title = "City Dream";

    // the iso battle camera: the pinned composition (cd_blockout.iso_camera reads the same file in Blender)
    internal const string CompositionPath = "ArtSource/CityDream/Source/composition.json";
    static ThemeStageKit.Composition? composition;
    static ThemeStageKit.Composition Composition => composition ??= ThemeStageKit.LoadComposition(CompositionPath);
    public static float LensFov => Composition["battle"].Fov;
    static Vector2 Arena { get { var c = ThemeStageKit.LoadComposition(CompositionPath); return new Vector2(c.BoardWidth, c.BoardHeight); } }

    // the theme's shadow distance (user 2026-12-12 "ㄱㄱ"): the 12-11 shadow test's look (90 m from the 21 x 12 camera at
    // 60.8 m) at the 29 x 12 camera (72.5 m, floor 60-89 m deep). The scene's camera draws with it (CityDreamShadowDistance),
    // the game captures and map_007 use the same value; the shared PC_RPAsset keeps 50 m
    internal const float ShadowDistance = 100f;

    static ThemeSceneBuilder.ExtraMaterial X(string name, string tex = null, bool repeat = false) =>
        new() { mat = "M_CD_" + name, tex = "T_CD_" + (tex ?? name), wrap = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp };

    static ThemeSceneBuilder.ExtraMaterial[] Extras()
    {
        var all = new[]
        {
            X("Asphalt", repeat: true), X("Sidewalk", repeat: true), X("Curb", repeat: true), X("BrickRed", repeat: true),
            X("Stone", repeat: true), X("Lawn", repeat: true), X("IronGreen", repeat: true), X("IronBlack", repeat: true),
            X("Paint", repeat: true), X("PaintYellow", repeat: true), X("Foliage", repeat: true), X("TileWhite", repeat: true),
            X("FloorPaint"),   // 2026-12-11: the floor the camera sees, one painted 4096 x 2048 (cd_floorpaint.py)
            X("Bays"), X("BaysLit", "Bays"), X("GlassDark", "Bays"), X("ShopsLit", "Shops"), X("Bus"), X("BusLit", "Bus"), X("BusFrontLit", "Bus"),
            X("Props"), X("PropsLit", "Props"), X("Steam", "Props"), X("Haze", "Props"), X("Halo", "Props"),
            // Tripo props (cd_tripo_post.py): only those whose texture was made
            X("NewsboxY"), X("NewsboxB"), X("Bench"), X("Hydrant"),
            X("BusTripo"), X("BusTripoLit", "BusTripo"), X("TreeTripo"), X("LampTripo"), X("LampTripoLit", "LampTripo"),
        };
        return all.Where(x => File.Exists($"{Root}/Textures/{x.tex}.png")).ToArray();
    }

    internal static readonly string[] Unlit = { "M_CD_GlassDark", "M_CD_BaysLit", "M_CD_ShopsLit", "M_CD_BusLit", "M_CD_BusFrontLit", "M_CD_PropsLit", "M_CD_LampTripoLit", "M_CD_BusTripoLit" };

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "CityDream", Title = Title, Root = Root, ScenePath = ScenePath,
        LayoutFile = "CityDreamLayout.json", RendersDir = Renders,
        // the shared builder needs a palette pair; no mesh uses these two (every face has real UVs)
        ColorsMat = "M_CD_Unused", GlowMat = "M_CD_UnusedGlow", ColorsTex = "T_CD_Asphalt",
        PlazaMat = null, StreetMat = null, PlazaTex = null, StreetTex = null,
        ConfettiMat = "M_CD_Confetti", MotesMat = "M_CD_Motes", InkMat = "M_CD_Ink", VolumeAsset = "CityDreamVolume",
        ExtraMaterials = Extras(),
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Lamp"] = new() { color = new Color(1f, .72f, .42f), range = 6f, intensity = 1.5f },
        },
        DefaultLight = "Lamp",
        ArenaSize = Arena,
        // dusk (concept_20261210-143214): lilac ambient, a low warm sun from the south (Blender TO_SUN C_south, 38 deg up)
        // lighting the building fronts gold, blue-violet shade
        Ambient = new Color(.64f, .55f, .74f), Background = new Color(.40f, .34f, .54f),   // polish 2: lighter lilac dusk (concept)
        // draft 1: (1,.76,.55) burnt the white bus and the blue awnings orange. (Draft 2/3 lost KeyDirection to a comment
        // and the sun lay flat: every surface went to shade.)
        // draft 4: 1.0 (was 1.45) drops the 38-degree ground (N.L .62) to the half-light band so the lamps and shops make
        // warm pools on it, as in the concept's dusk; the fronts and the bus side face the sun and stay lit
        // 2026-12-11 (research, reports/실시간 3D 그림풍 배경 기법.md): (1,.88,.76) painted the lit fronts and the bus side
        // cream (bus lit side b* +24 vs the concept's 0); the sun is weak and cool, the warmth belongs to the emitters
        KeyColor = new Color(1f, .93f, .86f), KeyIntensity = 1.0f, KeyDirection = new Vector3(.3f, -.7f, -.85f),
        Rim = false, RimColor = Color.white, RimIntensity = 0f, RimDirection = Vector3.down,
        // 2026-12-11: the dark side had gone magenta (hue 326 vs the concept's 313, C* 30 vs 24): shade ~13 deg toward
        // blue, -20 % chroma; the half-light base a touch darker and bluer so the pools read orange on it
        Shade = new Color(.44f, .43f, .68f), Mid = new Color(.83f, .78f, .88f), Sun = new Color(1f, .94f, .90f),
        StreetSun = new Color(1f, .94f, .90f), Saturation = 1.05f, LanternGain = 1.3f,
        // 2026-12-11: the ground's N.L is .613, .007 under the lit band (.62): half a degree of sun flipped the whole
        // floor; .66 leaves room (the fronts at .745 stay lit). PoolMerge: overlapping pools sum, then fall off once
        ShadeFloor = new Color(.065f, .064f, .115f), Bands = new Vector4(.08f, .16f, .66f, .74f), ShadowStep = true,
        PoolMerge = true,
        Glow = 1.6f, Flicker = 0f, LightFlicker = .05f,
        // polish 2: the concept's soft glows. 2026-12-11 found: a trailing comment had swallowed BloomScatter and
        // BloomTint since polish 2 (saved as 0 and black: the narrowest, white bloom); restored on their own line
        BloomThreshold = .7f, BloomIntensity = .8f,
        BloomScatter = .65f, BloomTint = new Color(1f, .86f, .72f),
        VignetteIntensity = .22f, VignetteSmoothness = .45f, VignetteColor = new Color(.12f, .08f, .20f),
        Contrast = 4f, PostSaturation = 4f,   // polish 2: 14 read harsh next to the painted concept
        ConfettiColors = new[] { Color.clear, Color.clear }, ConfettiRate = 0f,
        MotesName = "City Dream Motes", MoteA = new Color(1f, .9f, 1f, .4f), MoteB = new Color(.9f, .85f, 1f, .3f), MoteBoost = 1.2f,
        // polish 2: 4.0 near-black on every thin part = "자글자글". 2026-12-11: lines L* 27 / C* 33 vs the concept's 22 / 22,
        // 6.7 % of the frame vs 5.4: a greyer brown-violet, fewer interior lines on railings, pickets and frames
        InkColor = new Color(.20f, .15f, .25f, 1f), InkWidth = 2.6f, InkCrease = .55f,
        Sway = .08f, Flutter = .04f,
        NoShadow = new HashSet<string> { "SM_CD_RoadPaint", "SM_CD_Manholes", "SM_CD_Steam", "SM_CD_Haze", "SM_CD_Halo", "SM_CD_Ground",
            // polish 2: picket and railing shadows printed spikes on the sidewalk; tree shadows blackened the lawn
            "SM_CD_ParkFence", "SM_CD_SubwayEntrance", "SM_CD_TreeTripo", "SM_CD_Trees", "SM_CD_Basket" },
        BoundsLog = new[] { "SM_CD_Bus", "SM_CD_BuildingsN" },
        KeyLightName = "Dusk Sun", PostName = "City Dream Post",
    };

    [MenuItem("BGMaster/CityDream/Rebuild Scene and Entrance")]
    public static void BuildMenu()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        BuildAll(false);
    }

    [MenuItem("BGMaster/CityDream/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    public static void BuildFromCommandLine()
    {
        try
        {
            var args = Environment.GetCommandLineArgs();
            var stamp = BuildAll(args.Contains("-cityDreamVideo"));
            if (args.Contains("-cityDreamShadowTest")) ShadowTest(stamp);
            if (args.Contains("-cityDreamFloorBase")) FloorBase(stamp);
            if (args.Contains("-cityDreamUnits")) UnitTest(stamp);
            EditorApplication.Exit(0);
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            EditorApplication.Exit(1);
        }
    }

    public static string BuildAll(bool video)
    {
        AssetDatabase.Refresh();
        composition = null;                                    // re-read the pinned composition on every build
        ThemeStageKit.LogProfileDifference(CompositionPath);
        Theme.ExtraMaterials = Extras();
        Theme.ArenaSize = Arena;
        ThemeSceneBuilder.Build(Theme);
        var scene = SceneManager.GetActiveScene();
        if (scene.path != ScenePath) throw new InvalidOperationException("The CityDream layout did not build.");
        // the shared builder centres the battle area helper; this board's centre lies BoardCenter from the origin
        // (Blender x -> Unity -x)
        var helper = GameObject.Find(Title).transform.Cast<Transform>().FirstOrDefault(t => t.name.StartsWith("Battle Area"));
        if (helper) helper.localPosition = new Vector3(-Composition.BoardCenter.x, helper.localPosition.y, -Composition.BoardCenter.y);
        foreach (var n in new[] { "Falling Confetti", Theme.MotesName })
        {
            var go = GameObject.Find(n);
            if (go) UnityEngine.Object.DestroyImmediate(go);
        }
        // the shared builder imports extra textures at 1024: the two facade atlases keep their 2048 cells (512 px a bay),
        // the painted floor its 4096 x 2048 (58.5 px/m, about the screen's 43 px/m at 1080p)
        foreach (var (n, size) in new[] { ("T_CD_Bays", 2048), ("T_CD_Shops", 2048), ("T_CD_FloorPaint", 4096) })
        {
            var ti = (TextureImporter)AssetImporter.GetAtPath($"{Root}/Textures/{n}.png");
            if (ti && ti.maxTextureSize != size) { ti.maxTextureSize = size; ti.SaveAndReimport(); }
        }
        Sockets();
        RenderSettings.sun.shadows = LightShadows.Soft;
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
        // 2026-12-11 tried Neutral (research: None clips the pink-white sidewalk): it also dulled every glow (bright-side
        // C* 28 -> 18, concept 39). The overflow came from the low shop sockets, now raised (cd_scene.py); None stays
        tonemapping.mode.Override(TonemappingMode.None);
        if (!volume.sharedProfile.TryGet(out SplitToning split))
        {
            split = volume.sharedProfile.Add<SplitToning>(true);
            AssetDatabase.AddObjectToAsset(split, volume.sharedProfile);
        }
        split.shadows.Override(new Color(.30f, .35f, .61f));       // dusk: blue-violet shadows (2026-12-11: was .38,.32,.64, magenta)
        split.highlights.Override(new Color(.52f, .49f, .47f));    // 2026-12-11: was .56,.48,.42 (cream lit fronts)
        split.balance.Override(0f);
        EditorUtility.SetDirty(volume.sharedProfile);
        AssetDatabase.SaveAssets();

        TuneMaterials();
        LitMaterials();
        var director = CityDreamEntrance.Create();
        ApplyIso(Camera.main, 16f / 9f);
        if (!Camera.main.TryGetComponent(out CityDreamShadowDistance shadows))
            shadows = Camera.main.gameObject.AddComponent<CityDreamShadowDistance>();
        shadows.distance = ShadowDistance;
        EditorSceneManager.SaveScene(scene);
        var stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        string frames = CityDreamEntrance.Capture(director, stamp, video);
        foreach (var (w, h, tag) in new[] { (1920, 1080, "16x9"), (2520, 1080, "21x9"), (1440, 1080, "4x3") })
        {
            ApplyIso(Camera.main, (float)w / h);
            Capture(Camera.main, Path.Combine(Renders, $"citydream_battle_{tag}_{stamp}.png"), w, h);
        }
        ApplyIso(Camera.main, 16f / 9f);
        EditorSceneManager.SaveScene(scene);
        Stats();
        Debug.Log($"[CityDream] build complete, stamp {stamp}" + (frames != null ? $", frames {frames}" : ""));
        return stamp;
    }

    // ------------------------------------------------------------------ the iso camera
    /// <summary>The composition's battle shot framed like the game (ThemeStageKit.FrameBoard, game coordinates, cell (0,0)
    /// at the origin), mapped into this scene: the scene's origin at the composition's OriginCell (the board centre
    /// until 2026-12-11; 4 m off it since the board grew to 29 x 12), the content turned 180 about y.</summary>
    public static (Vector3 pos, Quaternion rot) IsoFrame(float aspect)
    {
        var c = Composition;
        var f = ThemeStageKit.FrameBoard(c.BoardWidth, c.BoardHeight, aspect, c["battle"]);
        var back = Quaternion.Euler(0f, -180f, 0f);
        return (back * (f.Position - c.OriginCell), back * f.Rotation);
    }

    public static void ApplyIso(Camera cam, float aspect)
    {
        var (pos, rot) = IsoFrame(aspect);
        // polish 2 ("자글자글"): the shared pipeline runs without MSAA; the theme's camera uses SMAA at high quality
        if (cam.TryGetComponent(out UniversalAdditionalCameraData data))
        {
            data.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            data.antialiasingQuality = AntialiasingQuality.High;
        }
        cam.orthographic = false;
        cam.fieldOfView = LensFov;
        cam.nearClipPlane = .3f;
        cam.farClipPlane = 400f;
        cam.transform.SetPositionAndRotation(pos, rot);
        var vcam = UnityEngine.Object.FindAnyObjectByType<CinemachineCamera>();
        if (vcam)
        {
            vcam.transform.SetPositionAndRotation(pos, rot);
            var lens = vcam.Lens;
            lens.FieldOfView = LensFov;
            lens.NearClipPlane = .3f;
            lens.FarClipPlane = 400f;
            vcam.Lens = lens;
            var framing = vcam.GetComponent<PlazaCameraFraming>();
            if (framing) framing.enabled = false;              // it frames the straight shared camera
        }
    }

    // ------------------------------------------------------------------ lights, materials
    [Serializable] class Socket { public string name; public string kind; public float[] position; }
    [Serializable] class SocketList { public Socket[] lights; }

    static readonly Dictionary<string, (Color color, float range, float intensity)> SocketSpec = new()
    {
        // 2026-12-11 (research): the three kinds hang at different heights and had been tuned as one value, so each
        // polish raised or lowered them all. Now per kind: the 5 m street lamps reach wider (pool radius ~4-5 m), the
        // shop sockets moved up and out (cd_scene.py) at half the strength, the 2.8 m globes reach ~3 m (the concept:
        // warm at 1.8 m, gone by ~3.5 m). Oranger colours: the pool is added on a lilac base, so a pale colour went pink-white
        ["Lamp"] = (new Color(1f, .66f, .34f), 11f, 3.4f),    // polish 2: 4.0 at range 8 blew the sidewalk white (the shops did most of it)
        ["Shop"] = (new Color(1f, .68f, .38f), 6f, 1.1f),
        ["Globe"] = (new Color(1f, .66f, .34f), 6.5f, 3.0f),   // polish 1: pools round the globes (the pit has its own light)
        ["Stair"] = (new Color(1f, .60f, .30f), 4.5f, 2.4f),   // polish 1: the stair glows warm from below
    };

    static void Sockets()
    {
        var root = GameObject.Find(Title).transform;
        var holder = new GameObject("Light Sockets").transform;
        holder.SetParent(root, false);
        var list = JsonUtility.FromJson<SocketList>(File.ReadAllText($"{Root}/CityDreamLights.json"));
        foreach (var s in list.lights)
        {
            var spec = SocketSpec.TryGetValue(s.kind, out var v) ? v : SocketSpec["Lamp"];
            var go = new GameObject(s.name);
            go.transform.SetParent(holder, false);
            go.transform.localPosition = new Vector3(s.position[0], s.position[1], s.position[2]);
            var l = go.AddComponent<Light>();
            l.type = LightType.Point;
            l.color = spec.color;
            l.range = spec.range;
            l.intensity = spec.intensity;
            l.shadows = LightShadows.None;
            l.renderMode = LightRenderMode.ForcePixel;
        }
    }

    // Only the foliage sways.
    static void TuneMaterials()
    {
        foreach (var x in Theme.ExtraMaterials)
        {
            if (x.mat == "M_CD_Foliage" || x.mat == "M_CD_TreeTripo") continue;
            var m = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/{x.mat}.mat");
            if (!m) continue;
            m.SetFloat("_SwayAmount", 0f);
            m.SetFloat("_FlutterAmount", 0f);
            // 2026-12-11: the painted floor carries its pools; the engine's added pools would turn them pink-white again
            if (x.mat == "M_CD_FloorPaint") m.SetFloat("_LanternGain", 0f);
            EditorUtility.SetDirty(m);
        }
        AssetDatabase.SaveAssets();
    }

    // The glowing glass (windows, shopfronts, the bus, signals and globes) unlit a little over 1 so the bloom catches it;
    // steam white and haze lilac as additive unlit quads.
    static void LitMaterials()
    {
        Material Unlit(string mat, string tex, Color c)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/{mat}.mat");
            m.shader = Shader.Find("Universal Render Pipeline/Unlit");
            m.SetTexture("_BaseMap", tex == null ? null : AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/{tex}.png"));
            m.SetColor("_BaseColor", c);
            EditorUtility.SetDirty(m);
            return m;
        }
        // 2026-12-11 (user "창문에 이상한 텍스쳐도 없애자. 그냥 불투명하게"): the window and bus glass are one flat colour, no
        // painted interior (the bus's blue seats and the rooms read as odd marks). Lit: the concept's window orange
        // (sRGB ~ .95,.57,.22); dark: deep blue-violet glass. The shopfronts keep their painted interiors (the concept shows them)
        Unlit("M_CD_BaysLit", null, new Color(1.0f, .63f, .27f, 1f));
        Unlit("M_CD_GlassDark", null, new Color(.15f, .14f, .25f, 1f));
        Unlit("M_CD_ShopsLit", "T_CD_Shops", new Color(1.0f, .95f, .9f, 1f));      // draft 1: 1.15 read as flat orange
        Unlit("M_CD_BusLit", null, new Color(.93f, .52f, .22f, 1f));   // polish 3 had the lit empty seats (painted); (1,.62,.28) came out yellow
        Unlit("M_CD_BusFrontLit", "T_CD_Bus", new Color(1.45f, 1.3f, 1.1f, 1f));   // the windscreen keeps its destination sign
        Unlit("M_CD_PropsLit", "T_CD_Props", new Color(1.35f, 1.25f, 1.1f, 1f));
        if (File.Exists($"{Root}/Textures/T_CD_LampTripo.png")) Unlit("M_CD_LampTripoLit", "T_CD_LampTripo", new Color(1.4f, 1.3f, 1.15f, 1f));
        if (File.Exists($"{Root}/Textures/T_CD_BusTripo.png")) Unlit("M_CD_BusTripoLit", "T_CD_BusTripo", new Color(.95f, .92f, .9f, 1f));   // 1.1 blew out under the bloom
        foreach (var (mat, c) in new[] { ("M_CD_Steam", new Color(.55f, .52f, .60f, 1f)), ("M_CD_Haze", new Color(.17f, .17f, .27f, 1f)),   // 2026-12-11: the painted floor carries the far air now
                                         ("M_CD_Halo", new Color(.85f, .55f, .30f, 1f)) })
        {
            var m = Unlit(mat, "T_CD_Props", c);
            m.SetFloat("_Surface", 1f);
            m.SetFloat("_Blend", 2f);                                       // additive
            m.SetFloat("_SrcBlend", (float)BlendMode.One);
            m.SetFloat("_DstBlend", (float)BlendMode.One);
            m.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
            m.SetFloat("_DstBlendAlpha", (float)BlendMode.One);
            m.SetFloat("_ZWrite", 0f);
            m.SetFloat("_Cull", 0f);
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.SetOverrideTag("RenderType", "Transparent");
            m.renderQueue = (int)RenderQueue.Transparent;
        }
        AssetDatabase.SaveAssets();
    }

    internal static Transform Find(string name)
    {
        var root = GameObject.Find(Title);
        var t = root ? root.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == name) : null;
        if (!t) throw new InvalidOperationException($"CityDream layout is missing '{name}'.");
        return t;
    }

    // ------------------------------------------------------------------ capture (any size: the iso frame is per aspect)
    public static void Capture(Camera cam, string path, int W, int H)
    {
        for (int pass = 0; pass < 2; pass++)                   // first pass warms up depth/normal history
        {
            var camData = cam.GetComponent<UniversalAdditionalCameraData>();
            LayerMask mask = camData ? camData.volumeLayerMask : (LayerMask)~0;
            if (camData && camData.volumeStack != null) VolumeManager.instance.Update(camData.volumeStack, cam.transform, mask);
            else VolumeManager.instance.Update(cam.transform, mask);
            var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 1 };
            var prev = cam.targetTexture;
            cam.targetTexture = rt;
            var request = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
            if (RenderPipeline.SupportsRenderRequest(cam, request)) RenderPipeline.SubmitRenderRequest(cam, request);
            else cam.Render();
            var active = RenderTexture.active;
            RenderTexture.active = rt;
            var tex = new Texture2D(W, H, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, W, H), 0, 0);
            tex.Apply();
            RenderTexture.active = active;
            cam.targetTexture = prev;
            if (pass == 1 && path != null)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                File.WriteAllBytes(path, tex.EncodeToPNG());
                Debug.Log($"[CityDream] captured {path}");
            }
            UnityEngine.Object.DestroyImmediate(tex);
            rt.Release();
            UnityEngine.Object.DestroyImmediate(rt);
        }
    }

    // ------------------------------------------------------------------ shadow-distance test (2026-12-11, user "ㄱㄱ")
    // The iso camera stands ~60.8 m from the board, so the whole visible floor lies 50-74 m deep, past the shared 50 m
    // shadow distance (PC_RPAsset, GameMirror): no cast shadow reaches the frame. This captures the same frame at 90 m
    // without saving anything shared: the pipeline asset is changed in memory only (no SetDirty, no SaveAssets) and
    // restored in finally; the scene was saved before. Three files: the PC settings (4 cascades, soft), the game's
    // (GameMirror: 1 cascade, 2048, hard), and the PC settings with the polish 2 NoShadow props casting again.
    static void ShadowTest(string stamp)
    {
        var urp = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
        float distance = urp.shadowDistance;
        int cascades = urp.shadowCascadeCount;
        var sun = RenderSettings.sun;
        var sunShadows = sun.shadows;
        var renderers = UnityEngine.Object.FindObjectsByType<MeshRenderer>();
        var casting = renderers.ToDictionary(r => r, r => r.shadowCastingMode);
        string Shot(string tag) => Path.Combine(Renders, $"citydream_shadowtest90_{tag}_16x9_{stamp}.png");
        try
        {
            ApplyIso(Camera.main, 16f / 9f);
            urp.shadowDistance = 90f;
            Capture(Camera.main, Shot("pc"), 1920, 1080);
            urp.shadowCascadeCount = 1;
            sun.shadows = LightShadows.Hard;
            Capture(Camera.main, Shot("game"), 1920, 1080);
            urp.shadowCascadeCount = cascades;
            sun.shadows = sunShadows;
            var keepOff = new[] { "SM_CD_RoadPaint", "SM_CD_Manholes", "SM_CD_Steam", "SM_CD_Haze", "SM_CD_Halo", "SM_CD_Ground" };
            foreach (var r in renderers)
            {
                string prefab = Path.GetFileNameWithoutExtension(PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(r.gameObject) ?? "");
                if (string.IsNullOrEmpty(prefab) || r.shadowCastingMode == ShadowCastingMode.On) continue;
                if (!keepOff.Contains(prefab)) r.shadowCastingMode = ShadowCastingMode.On;
            }
            Capture(Camera.main, Shot("pc_allcast"), 1920, 1080);
        }
        finally
        {
            urp.shadowDistance = distance;
            urp.shadowCascadeCount = cascades;
            sun.shadows = sunShadows;
            foreach (var kv in casting) if (kv.Key) kv.Key.shadowCastingMode = kv.Value;
        }
        Debug.Log($"[CityDream] shadow test done; pipeline restored to {urp.shadowDistance} m, {urp.shadowCascadeCount} cascades");
    }

    // ------------------------------------------------------------------ the painted floor's base (2026-12-11, research option 1)
    // Two 16:9 captures for Codex's floor painting (cd_floorpaint.py): the battle view with the floor's point-light pools
    // and the haze cards off (the painting carries the pools and the far air), and a mask of where the floor shows
    // (floor meshes hidden over a green clear, no post). Nothing is saved: materials and objects are restored.
    static readonly string[] FloorMeshes = { "SM_CD_Ground", "SM_CD_RoadPaint", "SM_CD_Manholes" };
    static readonly string[] FloorMats = { "M_CD_FloorPaint", "M_CD_Asphalt", "M_CD_Sidewalk", "M_CD_Curb", "M_CD_Stone", "M_CD_Lawn", "M_CD_Paint", "M_CD_PaintYellow", "M_CD_TileWhite" };

    static void FloorBase(string stamp)
    {
        var cam = Camera.main;
        ApplyIso(cam, 16f / 9f);
        string Prefab(Renderer r) => Path.GetFileNameWithoutExtension(PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(r.gameObject) ?? "");
        var renderers = UnityEngine.Object.FindObjectsByType<MeshRenderer>();
        var floor = renderers.Where(r => FloorMeshes.Contains(Prefab(r))).ToArray();
        var haze = renderers.Where(r => Prefab(r) == "SM_CD_Haze").ToArray();
        var gains = FloorMats.Select(n => AssetDatabase.LoadAssetAtPath<Material>($"{Root}/{n}.mat")).Where(m => m).ToDictionary(m => m, m => m.GetFloat("_LanternGain"));
        var camData = cam.GetComponent<UniversalAdditionalCameraData>();
        bool post = camData.renderPostProcessing;
        var clear = cam.clearFlags;
        var bg = cam.backgroundColor;
        try
        {
            foreach (var m in gains.Keys) m.SetFloat("_LanternGain", 0f);
            foreach (var r in haze) r.enabled = false;
            Capture(cam, Path.Combine(Renders, $"citydream_floorbase_16x9_{stamp}.png"), 1920, 1080);
            foreach (var r in floor) r.enabled = false;
            camData.renderPostProcessing = false;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.green;
            Capture(cam, Path.Combine(Renders, $"citydream_floormask_16x9_{stamp}.png"), 1920, 1080);
        }
        finally
        {
            foreach (var kv in gains) kv.Key.SetFloat("_LanternGain", kv.Value);
            foreach (var r in haze) r.enabled = true;
            foreach (var r in floor) r.enabled = true;
            camData.renderPostProcessing = post;
            cam.clearFlags = clear;
            cam.backgroundColor = bg;
        }
        Debug.Log($"[CityDream] floor base captured ({floor.Length} floor renderers, {haze.Length} haze cards, {gains.Count} floor materials)");
    }

    // ------------------------------------------------------------------ unit size test (2026-12-11, user "citydream맵에 캐릭터 함 올려봐 느낌좀보게",
    // then "공격모션하게 해봐 그리고 지금 너무 작다 더 키워")
    // The game's units on the board: BGMaster's Spine characters (Assets/Characters) at the rig scales of dreamsquad
    // Configs/Units/Rigs (character_james = the Greatsword skeleton .0593, GreenElf .25: about 1.6 / 1.95 m), times a
    // viewing boost of x1.4, the screen size the standard game battle shot gives (66 / 46 px per m); user 2026-12-11:
    // "캐릭터 배율은 1.4배로해 테스트로 그냥 보는것뿐임" (a BGMaster viewing value, not a game unit scale).
    // Standing on board cells, turned to the camera as the game turns its units (the camera's own rotation), the two
    // sides facing each other, looping their attack. Saved into the scene under its own root (Play mode loops the
    // attack); the next rebuild removes them. Not part of the theme.
    // (BGMaster's Fan skeleton does not load: its JSON names atlas regions its atlas lacks, e.g. B-bot-wear1.)
    static void UnitTest(string stamp)
    {
        const float Boost = 1.4f;
        var cam = Camera.main;
        ApplyIso(cam, 16f / 9f);
        var root = new GameObject("Unit size test (not part of the theme)");
        var units = new (string skel, float scale, string attack, float x, float z, float start)[]
        {
            ("Greatsword", .0593f, "attack_01", -6f, 1.5f, .55f), ("GreenElf", .25f, "attack1", -4.5f, -2f, .35f), ("Greatsword", .0593f, "attack_01", -3f, 4f, 1.1f),
            ("Greatsword", .0593f, "attack_01", 6f, -1.5f, .8f), ("GreenElf", .25f, "attack1", 4.5f, 2f, .7f), ("GreenElf", .25f, "attack1", 3f, -4f, .5f),
        };
        var made = new List<(Spine.Unity.SkeletonAnimation anim, Spine.Unity.SkeletonRenderer rend, float scale)>();
        foreach (var (skel, scale, attack, x, z, start) in units)
        {
            var data = AssetDatabase.LoadAssetAtPath<Spine.Unity.SkeletonDataAsset>($"Assets/Characters/{skel}/{skel}_SkeletonData.asset")
                       ?? throw new InvalidOperationException("no skeleton " + skel);
            var c = Spine.Unity.SkeletonAnimation.NewSkeletonAnimationGameObject(data);
            var go = c.skeletonRenderer.gameObject;
            go.name = $"Unit {skel}";
            go.transform.SetParent(root.transform, false);
            go.transform.position = new Vector3(x, 0f, z);
            go.transform.rotation = cam.transform.rotation;
            // every rig faces right; the side on the screen's left looks right, the other side left
            bool onLeft = Vector3.Dot(go.transform.position, cam.transform.right) < 0f;
            c.skeletonRenderer.Skeleton.ScaleX = onLeft ? 1f : -1f;
            c.skeletonAnimation.loop = true;
            c.skeletonAnimation.AnimationName = attack;
            c.skeletonAnimation.Update(start);   // staggered, mid-swing for the stills
            c.skeletonRenderer.LateUpdate();
            made.Add((c.skeletonAnimation, c.skeletonRenderer, scale));
        }
        void Size(float boost) { foreach (var m in made) m.rend.transform.localScale = Vector3.one * m.scale * boost; }
        void Advance(float dt) { foreach (var m in made) { m.anim.Update(dt); m.rend.LateUpdate(); } }

        Size(Boost);
        foreach (var (w, h, tag) in new[] { (1920, 1080, "16x9"), (2520, 1080, "21x9"), (1440, 1080, "4x3") })
        {
            ApplyIso(cam, (float)w / h);
            Capture(cam, Path.Combine(Renders, $"citydream_units_attack_x{Boost:0.0}_{tag}_{stamp}.png"), w, h);
        }

        // a short clip at the chosen boost: 3.4 s at 20 fps, frames for ffmpeg
        Size(Boost);
        ApplyIso(cam, 16f / 9f);
        var frames = Path.Combine(Renders, $"citydream_units_attack_frames_{stamp}");
        Directory.CreateDirectory(frames);
        for (int i = 0; i < 68; i++)
        {
            Capture(cam, Path.Combine(frames, $"f_{i:000}.png"), 1280, 720);
            Advance(1f / 20f);
        }
        EditorSceneManager.SaveScene(SceneManager.GetActiveScene());
        Debug.Log($"[CityDream] unit test: {units.Length} units attacking, x{Boost} saved, captures citydream_units_attack_*_{stamp}");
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
        Debug.Log($"[CityDream] scene: {tris} triangles, {verts} GPU vertices (mesh filters, instances counted)");
    }
}
