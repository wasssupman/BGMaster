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

// SkyIsland: a forest island floating in the sky with an old stone plaza (ArtSource/SkyIsland/PRODUCTION.md), built by
// the DREAM arena pipeline (docx, user 2026-12-02): shared Ground / Cliff / Prop / Foliage materials on low-res
// repeating patterns, the floor baked to one 4096 texture, two Tripo sculptures with their own texture.
// Redone 2026-12-02 after the user's verdict on the first draft: stone props on PropSide / PropTop, painted-card
// foliage, a camera-facing matte painting (T_SI_SkyBackdrop, unlit) instead of mesh clouds and far islands.
// Blender side: ArtSource/SkyIsland/Source (sky_*.py, sky_export.py). Battle area 21 x 12 m (user).
public static class SkyIslandBuilder
{
    internal const string Root = "Assets/Art/SkyIsland";
    internal const string ScenePath = "Assets/Scenes/SkyIsland.unity";
    internal const string Renders = "ArtSource/SkyIsland/Renders";
    internal const string Title = "Sky Island";

    static ThemeSceneBuilder.ExtraMaterial X(string name, string tex, bool repeat = false) =>
        new() { mat = "M_SI_" + name, tex = "T_SI_" + tex, wrap = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp };

    // materials outside the cel set: made here and remapped on the FBX before the shared build
    const string BackdropMat = "M_SI_SkyBackdrop", GlowMat = "M_SI_Glow";
    public static readonly Color GlowColor = new(.45f, 1f, .92f);
    // the glow cores' point lights: object, range, intensity (also in the game theme, SkyIslandGame)
    public static readonly (string orb, float range, float intensity)[] GlowLightSpecs = { ("FX_GlowOrb_A", 3.6f, 1.4f), ("FX_GlowSeed_B", 2.8f, 1.0f) };

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "SkyIsland", Title = Title, Root = Root, ScenePath = ScenePath,
        LayoutFile = "SkyIslandLayout.json", RendersDir = Renders,
        // the shared builder needs a palette pair; no mesh uses these two (every face has real UVs)
        ColorsMat = "M_SI_Unused", GlowMat = "M_SI_UnusedGlow", ColorsTex = "T_SI_Ground",
        PlazaMat = null, StreetMat = null, PlazaTex = null, StreetTex = null,
        ConfettiMat = "M_SI_Leaves", MotesMat = "M_SI_Motes", InkMat = "M_SI_Ink", VolumeAsset = "SkyIslandVolume",
        ExtraMaterials = new[]
        {
            X("Ground", "Ground"), X("Cliff", "Cliff", true), X("GrassTile", "Grass", true), X("Stone", "Stone", true),
            X("Bark", "Bark", true), X("Foliage", "Foliage"), X("PropSide", "PropSide", true), X("PropTop", "PropTop", true),
            X("SculptureA_Ring", "SculptureA_Ring"), X("SculptureB_Cradle", "SculptureB_Cradle"),
            // polish 1: each tree's own baked bark (fused wood, Smart UV)
            X("OldTreeBark", "OldTreeBark"), X("Tree_SmallBark", "Tree_SmallBark"), X("Tree_RedBark", "Tree_RedBark"),
        },
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Glow"] = new() { color = GlowColor, range = 3.5f, intensity = 1.2f },
        },
        DefaultLight = "Glow",
        ArenaSize = new Vector2(21f, 12f),          // user, 2026-12-02 ("21 12 로")
        Ambient = new Color(.60f, .62f, .74f), Background = new Color(.66f, .82f, .97f),
        // clear day. polish 1: a higher sun from the left (Blender travel (0.45, 0.25, -0.86) -> Unity (-x, z, -y)), so
        // tops are brightest, left faces light, camera-facing faces half-lit and right faces in shade, as the concept
        // paints its blocks (before, the camera-facing faces were lit like the tops and the stone read flat)
        KeyColor = Color.white, KeyIntensity = 1.05f, KeyDirection = new Vector3(-.45f, -.86f, -.25f),
        Rim = true, RimColor = new Color(.72f, .80f, 1f), RimIntensity = .25f, RimDirection = new Vector3(.3f, -.5f, .8f),
        // style guide: hard two-tone cel (shader default bands), violet shadows lifted by a coloured floor, bright screen
        // redo: neutral lit tint (the warm key turned the concept's olive grass khaki); violet shade as in the concept
        // polish 1: soft painted bands (the leaf masses' volume normals and the stones' rounded chamfers turn through
        // them), half-light a little deeper (concept: camera-facing block faces about 0.7 of the lit tops)
        Bands = new Vector4(.08f, .30f, .40f, .62f),
        Shade = new Color(.52f, .50f, .78f), Mid = new Color(.68f, .64f, .74f), Sun = Color.white,
        StreetSun = Color.white, Saturation = 1f,
        ShadeFloor = new Color(.10f, .08f, .19f),
        Glow = 1.6f, Flicker = 0f, LightFlicker = 0f,
        BloomThreshold = 1.0f, BloomIntensity = .45f, BloomScatter = .6f, BloomTint = new Color(.86f, 1f, .97f),
        VignetteIntensity = .12f, VignetteSmoothness = .5f, VignetteColor = new Color(.18f, .20f, .32f),
        Contrast = 6f, PostSaturation = 0f,
        // falling leaves (the shared confetti system, sparse) in the old tree's colours
        ConfettiColors = new[] { new Color(1f, .55f, .15f), new Color(.86f, .24f, .18f), new Color(1f, .80f, .26f) },
        ConfettiRate = 3f,
        MotesName = "Sky Island Motes", MoteA = Color.clear, MoteB = Color.clear, MoteBoost = 0f,
        InkColor = new Color(.12f, .10f, .22f, 1f), InkWidth = 3.2f, InkCrease = .60f,
        Sway = .10f, Flutter = .05f,
        NoShadow = new HashSet<string> { "SM_SI_SkyBackdrop", "SM_SI_GlowOrb", "SM_SI_GlowSeed", "SM_SI_GrassTuft",
                                         "SM_SI_GrassTuft_Tall", "SM_SI_Fern", "SM_SI_Flowers", "SM_SI_FallenLeaves" },
        BoundsLog = new[] { "TER_Island_Main", "SM_SI_SculptureA_Ring", "SM_SI_OldTree" },
        KeyLightName = "Midday Sun", PostName = "Sky Island Post",
    };

    [MenuItem("BGMaster/SkyIsland/Rebuild Scene and Entrance")]
    public static void BuildMenu()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        BuildAll(false);
    }

    [MenuItem("BGMaster/SkyIsland/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    // batch: Unity -batchmode -projectPath . -executeMethod SkyIslandBuilder.BuildFromCommandLine [-skyIslandVideo]
    public static void BuildFromCommandLine()
    {
        try
        {
            BuildAll(Environment.GetCommandLineArgs().Contains("-skyIslandVideo"));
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
        PrepareOwnMaterials();
        ThemeSceneBuilder.Build(Theme);
        var scene = SceneManager.GetActiveScene();
        if (scene.path != ScenePath) throw new InvalidOperationException("The SkyIsland layout did not build.");
        RenderSettings.sun.shadows = LightShadows.Hard;
        var motes = GameObject.Find(Theme.MotesName);
        if (motes) UnityEngine.Object.DestroyImmediate(motes);

        ApplyScales();
        TuneMaterials();
        GlowLights();
        Loops();
        var director = SkyIslandEntrance.Create();
        EditorSceneManager.SaveScene(scene);

        var stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        BattleCameraDefaults.ApplyTo(Camera.main, Theme.ArenaSize);
        string frames = SkyIslandEntrance.Capture(director, stamp, video);
        BattleCameraDefaults.ApplyTo(Camera.main, Theme.ArenaSize);
        ThemeSceneBuilder.CaptureCamera(Camera.main, Path.Combine(Renders, $"skyisland_battle_{stamp}.png"));
        EditorSceneManager.SaveScene(scene);
        Stats();
        Debug.Log($"[SkyIsland] build complete, stamp {stamp}" + (frames != null ? $", frames {frames}" : ""));
        return stamp;
    }

    // ------------------------------------------------------------------ materials
    static Material Asset(string name, Shader shader)
    {
        string path = $"{Root}/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!m) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
        m.shader = shader;
        return m;
    }

    // M_SI_SkyBackdrop (unlit matte painting: the sky reads as painted, no light, no bloom) and M_SI_Glow (unlit HDR
    // cyan for the bloom), remapped by name on every FBX
    static void PrepareOwnMaterials()
    {
        var unlit = Shader.Find("Universal Render Pipeline/Unlit");
        var sky = Asset(BackdropMat, unlit);
        sky.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/T_SI_SkyBackdrop.png"));
        sky.SetColor("_BaseColor", new Color(.94f, .94f, .94f));   // just under the bloom threshold
        var glow = Asset(GlowMat, unlit);
        glow.SetColor("_BaseColor", GlowColor * 1.25f);     // just over 1: the bloom catches it, the cyan still reads
        EditorUtility.SetDirty(sky);
        EditorUtility.SetDirty(glow);
        AssetDatabase.SaveAssets();
        foreach (var path in Directory.GetFiles($"{Root}/Props", "*.fbx"))
        {
            var mi = (ModelImporter)AssetImporter.GetAtPath(path.Replace('\\', '/'));
            mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), BackdropMat), sky);
            mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), GlowMat), glow);
            mi.SaveAndReimport();
        }
    }

    static void TuneMaterials()
    {
        Material M(string n) => AssetDatabase.LoadAssetAtPath<Material>($"{Root}/{n}.mat");
        // only the foliage sways: every other mesh has no vertex colour, which the shader reads as full sway weight
        foreach (var x in Theme.ExtraMaterials)
        {
            var m = M(x.mat);
            if (x.mat == "M_SI_Foliage") continue;
            m.SetFloat("_SwayAmount", 0f);
            m.SetFloat("_FlutterAmount", 0f);
            EditorUtility.SetDirty(m);
        }
        // mossy tops a little quieter than the painting (the concept's block crowns are stone with some moss)
        var top = M("M_SI_PropTop");
        top.SetFloat("_Saturation", .85f);
        EditorUtility.SetDirty(top);
        AssetDatabase.SaveAssets();
    }

    // ------------------------------------------------------------------ scene additions
    [Serializable] class Placement { public string name; public float scale = 1f; }
    [Serializable] class Layout { public Placement[] props; }

    static Transform RootT => GameObject.Find(Title).transform;

    internal static Transform Find(string name)
    {
        var t = RootT.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == name);
        if (!t) throw new InvalidOperationException($"SkyIsland layout is missing '{name}'.");
        return t;
    }

    // the shared layout has no scale: the Blender export adds one per placement
    static void ApplyScales()
    {
        var layout = JsonUtility.FromJson<Layout>(File.ReadAllText($"{Root}/{Theme.LayoutFile}"));
        var all = RootT.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
        foreach (var p in layout.props)
            if (Mathf.Abs(p.scale - 1f) > 1e-4f && all.TryGetValue(p.name, out var t))
                t.localScale = Vector3.one * p.scale;
    }

    static void GlowLights()
    {
        foreach (var (name, range, intensity) in GlowLightSpecs)
        {
            var orb = Find(name);
            SkyIslandEntrance.ClearBatchingFlags(orb.gameObject);
            var old = orb.Find("Glow light");
            if (old) UnityEngine.Object.DestroyImmediate(old.gameObject);
            var go = new GameObject("Glow light");
            go.transform.SetParent(orb, false);
            var light = go.AddComponent<Light>();
            light.type = LightType.Point;
            light.color = GlowColor;
            light.range = range;
            light.intensity = intensity;
            light.shadows = LightShadows.None;
            light.renderMode = LightRenderMode.ForcePixel;
            var m = orb.gameObject.AddComponent<SkyIslandMotion>();
            m.mode = SkyIslandMotion.Mode.Pulse;
            m.period = name.EndsWith("A") ? 2.6f : 3.1f;
            m.amplitude = .08f;
            m.phase = name.EndsWith("A") ? 0f : .4f;
            m.glowLight = light;
            m.lightBase = light.intensity;
        }
    }

    static void Loops()
    {
        var rnd = new System.Random(2026);
        foreach (var t in RootT.GetComponentsInChildren<Transform>(true))
        {
            bool rock = t.name.StartsWith("SKY_FloatRock_"), cloud = t.name.StartsWith("SKY_Cloud_");
            if (!rock && !cloud) continue;
            SkyIslandEntrance.ClearBatchingFlags(t.gameObject);
            var m = t.gameObject.GetComponent<SkyIslandMotion>() ?? t.gameObject.AddComponent<SkyIslandMotion>();
            if (rock)
            {
                m.mode = SkyIslandMotion.Mode.Bob;
                m.period = 5.5f + (float)rnd.NextDouble() * 2f;
                m.amplitude = .25f + (float)rnd.NextDouble() * .15f;
                m.phase = (float)rnd.NextDouble();
            }
            else
            {
                m.mode = SkyIslandMotion.Mode.Drift;
                m.speed = .2f + (float)rnd.NextDouble() * .15f;
                m.from = -80f;
                m.to = 80f;
            }
        }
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
        Debug.Log($"[SkyIsland] scene: {tris} triangles, {verts} GPU vertices (mesh filters, instances counted)");
    }
}
