using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// ModernCity: a present-day waterfront square grown over the old canal harbor (ArtSource/ModernCity/PRODUCTION.md).
// Painted textures per asset family (Codex), all on the shared Theme Cel shader through ExtraMaterials; no palette cells.
// Blender side: ArtSource/ModernCity/Source (mc_build.py, mc_export.py). Battle area 20 x 15 m (user).
public static class ModernCityBuilder
{
    internal const string Root = "Assets/Art/ModernCity";
    internal const string ScenePath = "Assets/Scenes/ModernCity.unity";
    internal const string Renders = "ArtSource/ModernCity/Renders";
    internal const string Title = "Modern City";

    static ThemeSceneBuilder.ExtraMaterial X(string name, string tex = null, bool repeat = false) =>
        new() { mat = "MAT_MC_" + name, tex = "T_MC_" + (tex ?? name), wrap = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp };

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "ModernCity", Title = Title, Root = Root, ScenePath = ScenePath,
        LayoutFile = "ModernCityLayout.json", RendersDir = Renders,
        // the shared builder needs a palette pair; no mesh uses these two (every face has real UVs into a painted sheet)
        ColorsMat = "MAT_MC_Unused", GlowMat = "MAT_MC_UnusedGlow", ColorsTex = "T_MC_Street",
        PlazaMat = null, StreetMat = null, PlazaTex = null, StreetTex = null,
        ConfettiMat = "MAT_MC_Confetti", MotesMat = "MAT_MC_Motes", InkMat = "MAT_MC_Ink", VolumeAsset = "ModernCityVolume",
        ExtraMaterials = new[]
        {
            X("Ground"), X("PlazaTile", repeat: true), X("AsphaltTile", repeat: true),
            X("Street"), X("Water", "Street"), X("Facades"), X("Vehicles"), X("Clocktower"), X("Skyline"),
            // unlit HDR copies (made unlit after the build, see LitMaterials): lit shopfronts, kiosk window, walk light
            X("FacadesLit", "Facades"), X("StreetLit", "Street"),
        },
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Lamp"] = new() { color = new Color(1f, .82f, .58f), range = 3f, intensity = .6f },
            // warm light from the shopfronts and the kiosk window, pooling on the pavement in front (polish 2)
            ["Shop"] = new() { color = new Color(1f, .80f, .56f), range = 3.4f, intensity = 1.1f },
            ["Kiosk"] = new() { color = new Color(1f, .78f, .50f), range = 2.6f, intensity = 1.0f },
        },
        DefaultLight = "Lamp",
        ArenaSize = new Vector2(20f, 15f),          // user, 2026-11-28
        Ambient = new Color(.50f, .50f, .62f), Background = new Color(.82f, .80f, .80f),
        // late-afternoon sun from the west (screen left), shadows to the right: Blender travel (0.70, 0.14, -0.70)
        // -> Unity (-x, z, -y); ~44 deg up so the left corner building's shadow stays off the battle area
        KeyColor = new Color(1f, .95f, .87f), KeyIntensity = 1.0f, KeyDirection = new Vector3(-.70f, -.70f, -.14f),
        Rim = true, RimColor = new Color(.72f, .76f, 1f), RimIntensity = .25f, RimDirection = new Vector3(.3f, -.5f, .8f),
        // style guide 2026-11-28 (Lost Castle 2 + Windblown): soft gradient bands, violet shadows lifted by a coloured
        // floor, bright readable screen, gentle bloom, thick hand-inked outline, light vignette
        Shade = new Color(.50f, .50f, .74f), Mid = new Color(.80f, .80f, .93f), Sun = new Color(1f, .98f, .94f),
        StreetSun = new Color(1f, .98f, .94f), Saturation = .98f,
        ShadeFloor = new Color(.10f, .08f, .19f), Bands = new Vector4(.02f, .40f, .42f, .86f),
        Glow = 1.6f, Flicker = 0f, LightFlicker = 0f,
        BloomThreshold = 1.05f, BloomIntensity = .35f, BloomScatter = .6f, BloomTint = new Color(1f, .93f, .82f),
        VignetteIntensity = .14f, VignetteSmoothness = .5f, VignetteColor = new Color(.18f, .15f, .26f),
        Contrast = 6f, PostSaturation = -6f,
        ConfettiColors = new[] { Color.clear, Color.clear }, ConfettiRate = 0f,
        MotesName = "Modern City Motes", MoteA = Color.clear, MoteB = Color.clear, MoteBoost = 0f,
        InkColor = new Color(.10f, .09f, .18f, 1f), InkWidth = 3.2f, InkCrease = .60f,
        Sway = .08f, Flutter = .04f,
        NoShadow = new HashSet<string> { "SM_Ground", "SM_GroundOuter", "SM_Water", "SM_SkylineCard", "SM_CanalWall" },
        BoundsLog = new[] { "SM_Ground", "SM_Bus", "SM_CornerStore", "SM_WalkLight" },
        KeyLightName = "Late Afternoon Sun", PostName = "Modern City Post",
    };

    [MenuItem("BGMaster/ModernCity/Rebuild Scene and Entrance")]
    public static void BuildMenu()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        BuildAll(false);
    }

    [MenuItem("BGMaster/ModernCity/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    // Builds the scene, the countdown entrance and the looping props, and the captures. video: also frames for an mp4.
    public static string BuildAll(bool video)
    {
        ThemeSceneBuilder.Build(Theme);
        var scene = SceneManager.GetActiveScene();
        if (scene.path != ScenePath) throw new InvalidOperationException("The ModernCity layout did not build.");
        var ambience = GameObject.Find($"{Title}/Ambience");
        if (ambience) UnityEngine.Object.DestroyImmediate(ambience);
        RenderSettings.sun.shadows = LightShadows.Hard;

        var water = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/MAT_MC_Water.mat");
        water.SetFloat("_Water", 1f);
        water.EnableKeyword("_WATER_GLINT");
        water.SetColor("_WaterColor", new Color(.72f, .88f, .86f));
        EditorUtility.SetDirty(water);

        var volume = GameObject.Find(Theme.PostName).GetComponent<Volume>();
        if (!volume.sharedProfile.TryGet(out Tonemapping tonemapping))
        {
            tonemapping = volume.sharedProfile.Add<Tonemapping>(true);
            AssetDatabase.AddObjectToAsset(tonemapping, volume.sharedProfile);
        }
        tonemapping.mode.Override(TonemappingMode.None);
        EditorUtility.SetDirty(volume.sharedProfile);
        AssetDatabase.SaveAssets();

        LitMaterials();
        var director = ModernCityEntrance.Create();
        EditorSceneManager.SaveScene(scene);
        var stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        string battle = Path.Combine(Renders, $"modern_battle_{stamp}.png");
        BattleCameraDefaults.ApplyTo(Camera.main, Theme.ArenaSize);
        ThemeSceneBuilder.CaptureCamera(Camera.main, battle);
        var cameraData = Camera.main.GetUniversalAdditionalCameraData();
        cameraData.renderPostProcessing = false;
        ThemeSceneBuilder.CaptureCamera(Camera.main, Path.Combine(Renders, $"modern_battle_{stamp}_nopost.png"));
        cameraData.renderPostProcessing = true;
        string frames = ModernCityEntrance.Capture(director, stamp, video);
        BattleCameraDefaults.ApplyTo(Camera.main, Theme.ArenaSize);
        EditorSceneManager.SaveScene(scene);
        Stats();
        Debug.Log($"[ModernCity] build complete, stamp {stamp}" + (frames != null ? $", frames {frames}" : ""));
        return stamp;
    }

    // MAT_MC_FacadesLit / MAT_MC_StreetLit: the painted sheet unlit, a little over 1 so the bloom catches it (the shared
    // glow shader paints palette cells, which this theme's real UVs do not use). The shared builder made them as
    // Theme Cel materials and remapped the FBX to them; here they only change shader and brightness.
    static void LitMaterials()
    {
        var shader = Shader.Find("Universal Render Pipeline/Unlit");
        foreach (var (name, tex, level) in new[] { ("FacadesLit", "Facades", 1.3f), ("StreetLit", "Street", 1.5f) })
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/MAT_MC_{name}.mat");
            m.shader = shader;
            m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/T_MC_{tex}.png"));
            m.SetColor("_BaseColor", new Color(level, level * .97f, level * .9f, 1f));
            EditorUtility.SetDirty(m);
        }
        AssetDatabase.SaveAssets();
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
        Debug.Log($"[ModernCity] scene: {tris} triangles, {verts} GPU vertices (mesh filters, instances counted)");
    }
}
