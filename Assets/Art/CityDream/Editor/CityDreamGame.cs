using System;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Somnia.Features.Map.ThemeContent;

// CityDream (someone's dream of an empty New York avenue at dusk, ArtSource/CityDream/PRODUCTION.md; 29 x 12 since
// 2026-12-11, grown from 21 x 12 toward the upper right with the city left in place) as the
// game's map theme, the first theme in the iso composition (Tools/Composition/iso.json; the theme's pinned copy
// ArtSource/CityDream/Source/composition.json). The BGMaster scene (Assets/Scenes/CityDream.unity, built by
// CityDreamBuilder) goes over as it is through the shared ThemeGameBuild (user 2026-12-12: the game shows the scene as it
// is, reports/테마 내보내기 원칙 복원 개선안.md):
//  * meshes, textures and materials copied into Game/; every material as the scene has it (Theme Cel, the URP Unlit
//    glows, the additive cards: steam, haze, lamp halos);
//  * one exception: the scene draws BGMaster's screen outline (HarborInkCamera) and the game draws Theme Cel's
//    inverted-hull outline, so every Theme Cel material gets _InkWidth / _InkColor (BGMaster width 2.6 x 0.81, as the
//    other themes) until the screen outline goes to the game (pending the device measurement);
//  * the scene's sun (its own shadow bias 1 / 1) and post, the light sockets, the pedestrian signals' blink (ThemeMotion);
//  * left out: the battle area helper (BGMaster only);
//  * the prefab: MapTheme (the pinned composition's board, ground -0.19), the scene turned 180 deg onto the board,
//    ThemeStage with the countdown entrance (the empty bus pulls in, kneels and opens its doors, 5 s, as
//    CityDreamEntrance), saved in the end pose;
//  * EXPORT.json carries the composition (ThemeStageKit.CompositionForExport); export_game_theme.py copies it into
//    THEME_MANIFEST.json, where the game's map tool reads it and fits the map's three shots to it.
// User 2026-12-11 "ㄱㄱ 배포 진행해" (CityDream as it is, the first iso map).
// Batch: Unity -batchmode -projectPath . -executeMethod CityDreamGame.BuildFromCommandLine [-noCaptures]
public static class CityDreamGame
{
    const string Theme = "CityDream";
    const string Art = "Assets/Art/CityDream";
    const string Game = Art + "/Game";
    const string PrefabPath = Game + "/" + Theme + ".prefab";
    const string TimelinePath = Game + "/" + Theme + "Entrance.playable";
    const string SourceScene = CityDreamBuilder.ScenePath;
    const string Renders = CityDreamBuilder.Renders;
    const string GamePrefabGuid = "20780d0c0fd949248ea5ff8f24631148";     // new theme (uuidgen 2026-12-11)
    const float GroundY = -.19f;
    const float Lift = 0f;                                                  // the avenue is the scene's y 0
    // the board and where the city sits on it: the pinned composition (29 x 12, the city's origin on cell (10, 5.5))
    static ThemeStageKit.Composition Composition => ThemeStageKit.LoadComposition(CityDreamBuilder.CompositionPath);
    internal static Vector3 ContentOffset => Composition.OriginCell + Vector3.up * (GroundY - Lift);
    static readonly string[] Groups = { "World", "Dressing", "Hero", "Ambience", "Light Sockets" };   // below "City Dream"
    const float InkWidth = 2.1f;                                            // BGMaster Harbor Ink 2.6 x 0.81
    static readonly Color InkColor = new(.20f, .15f, .25f, 1f);
    // no outline: the ground layers and the painted floor over them (a hull would trace their far edges), the road
    // paint, the foliage
    static readonly System.Collections.Generic.HashSet<string> NoInk = new() { "M_CD_FloorPaint", "M_CD_Asphalt", "M_CD_Sidewalk",
        "M_CD_Lawn", "M_CD_Paint", "M_CD_PaintYellow", "M_CD_Foliage", "M_CD_TreeTripo" };
    static readonly string[] Inputs =
    {
        SourceScene, "ArtSource/CityDream/CityDream.blend", CityDreamBuilder.CompositionPath,
        "ArtSource/CityDream/Source/cd_blockout.py", "ArtSource/CityDream/Source/cd_scene.py",
        "ArtSource/CityDream/Source/cd_export.py", "ArtSource/CityDream/Source/cd_textures.py",
        "ArtSource/CityDream/Source/cd_tripo_post.py", "ArtSource/CityDream/Source/cd_floorpaint.py",
        Art + "/Editor/CityDreamBuilder.cs", Art + "/Editor/CityDreamEntrance.cs",
    };

    [MenuItem("BGMaster/CityDream/Build Game Theme")]
    public static void BuildMenu()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        Build(true);
    }

    public static void BuildFromCommandLine()
    {
        try { Build(!Environment.GetCommandLineArgs().Contains("-noCaptures")); EditorApplication.Exit(0); }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }

    public static void Build(bool captures)
    {
        var build = new ThemeGameBuild(Theme, Art, Inputs)
        {
            HullInk = m =>
            {
                bool ink = !NoInk.Contains(m.name);
                m.SetColor("_InkColor", InkColor);
                m.SetFloat("_InkWidth", ink ? InkWidth : 0f);
                m.SetShaderPassEnabled("SRPDefaultUnlit", ink);
            },
        };
        EditorSceneManager.OpenScene(SourceScene, OpenSceneMode.Single);
        // the shadow distance the scene is drawn with (its camera's ThemeShadowDistance): the captures use it, and
        // EXPORT.json carries it to the game's map tool as the map's default
        float shadowDistance = ThemeStageKit.SceneShadowDistance();
        if (!Mathf.Approximately(shadowDistance, CityDreamBuilder.ShadowDistance))
            Debug.LogWarning($"[CityDreamGame] the scene draws shadows to {shadowDistance} m, the composition asks " +
                             $"{CityDreamBuilder.ShadowDistance} m: rebuild the scene (CityDreamBuilder)");
        var scene = EditorSceneManager.NewPreviewScene();
        try
        {
            var comp = Composition;
            var root = build.Root(scene, comp.BoardWidth, comp.BoardHeight, GroundY);
            // BGMaster's frame (the city's origin, the iso camera at the board's lower left after the turn) turned 180 deg
            // onto the composition's OriginCell, the avenue at groundY
            var content = build.CopyScene(root, CityDreamBuilder.Title, Groups, "City dream (BGMaster CityDream)",
                                          ContentOffset, Quaternion.Euler(0, 180, 0));
            Entrance(root, content);
            build.Save(root, GamePrefabGuid);
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
        build.WriteExportList(CityDreamBuilder.CompositionPath, shadowDistance);
        if (captures) Capture(shadowDistance);
        Debug.Log($"[CityDreamGame] built {PrefabPath}; the map's shadow distance {shadowDistance} m");
    }

    // ------------------------------------------------------------------ the countdown entrance (CityDreamEntrance)
    const float Length = CityDreamEntrance.Length, ArriveAt = CityDreamEntrance.ArriveAt, KneelAt = CityDreamEntrance.KneelAt;
    const float DoorsFrom = CityDreamEntrance.DoorsFrom, DoorsOpen = CityDreamEntrance.DoorsOpen;
    const float Approach = 47.5f, Leaf = .5f, Kneel = .08f, GlowIntensity = 1.4f;

    // The empty bus comes in along the bus lane from the hazy far end (screen upper right), eases to a halt at its stop
    // by 3.6 s, kneels, and its curb-side doors slide open (4.1-4.8 s) with their warm light on the sidewalk, and holds.
    // An anchor around the bus carries it; the door leaves and the two door lights are its children. The saved pose is
    // the end: bus in, kneeling, doors open, lights on.
    static void Entrance(GameObject root, Transform content)
    {
        var bus = content.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == "Bus")
                  ?? throw new InvalidOperationException("no Bus in the copied scene");
        var anchor = ThemeStageKit.Anchor(bus, "Bus arrival");
        var rest = anchor.localPosition;
        var director = ThemeStageKit.Entrance(root, TimelinePath, Length);
        var clip = ThemeStageKit.Track(director, anchor, "Empty bus pulls in, doors open", Theme + " Entrance / Bus");
        float A = Approach, T = ArriveAt;
        // the far end is BGMaster's -x (the anchor sits in the scene's frame inside the turned content)
        ThemeStageKit.Curve(clip, "m_LocalPosition.x", new Keyframe(0f, rest.x - A, 0f, 2f * A / T),
            new Keyframe(T / 2f, rest.x - A / 4f, A / T, A / T), new Keyframe(T, rest.x, 0f, 0f), new Keyframe(Length, rest.x, 0f, 0f));
        ThemeStageKit.Curve(clip, "m_LocalPosition.y", new Keyframe(0f, rest.y), new Keyframe(T, rest.y, 0f, 0f),
            new Keyframe(KneelAt, rest.y - Kneel, 0f, 0f), new Keyframe(Length, rest.y - Kneel));
        ThemeStageKit.Curve(clip, "m_LocalPosition.z", new Keyframe(0f, rest.z), new Keyframe(Length, rest.z));
        foreach (var axis in new[] { "x", "y", "z" })
            ThemeStageKit.Curve(clip, "localEulerAnglesRaw." + axis, new Keyframe(0f, 0f), new Keyframe(Length, 0f));
        void Set(string path, Type type, string prop, AnimationCurve c) =>
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, type, prop), c);
        int leaves = 0, glows = 0;
        foreach (Transform part in bus)
        {
            string path = "Bus/" + part.name;
            if (part.name.StartsWith("BUS_Door"))
            {
                // exported open (the held state); closed is .5 m toward the door centre
                var lp = part.localPosition;
                float closed = lp.x + (part.name.EndsWith("_L") ? -Leaf : Leaf);
                Set(path, typeof(Transform), "m_LocalPosition.x", new AnimationCurve(new Keyframe(0f, closed),
                    new Keyframe(DoorsFrom, closed, 0f, 0f), new Keyframe(DoorsOpen, lp.x, 0f, 0f), new Keyframe(Length, lp.x)));
                Set(path, typeof(Transform), "m_LocalPosition.y", AnimationCurve.Constant(0, Length, lp.y));
                Set(path, typeof(Transform), "m_LocalPosition.z", AnimationCurve.Constant(0, Length, lp.z));
                leaves++;
            }
            else if (part.name.StartsWith("BusGlow") && part.TryGetComponent(out Light light))
            {
                light.intensity = GlowIntensity;               // the end pose
                Set(path, typeof(Light), "m_Intensity", new AnimationCurve(new Keyframe(0f, 0f), new Keyframe(DoorsFrom, 0f, 0f, 0f),
                    new Keyframe(DoorsOpen, GlowIntensity, 0f, 0f), new Keyframe(Length, GlowIntensity)));
                glows++;
            }
        }
        if (leaves == 0) throw new InvalidOperationException("the bus has no door leaves");
        // the end pose: kneeling (the BGMaster scene keeps the bus up; the anchor carries the dip)
        anchor.localPosition = rest + Vector3.down * Kneel;
        Debug.Log($"[CityDreamGame] entrance: bus from {A} m, {leaves} door leaves, {glows} door lights");
        EditorUtility.SetDirty(director.playableAsset);
        AssetDatabase.SaveAssetIfDirty(director.playableAsset);
    }

    // ------------------------------------------------------------------ captures
    // The iso composition's one shot: the game's map tool puts it into the map's placement, battle and result shots
    // (user 2026-12-11), so one set covers all three. Drawn with the game's render settings (GameMirror) at the map's
    // shadow distance (the mirror asset is changed in memory only).
    // 2026-12-12: the scene's own value (its camera's ThemeShadowDistance); the morning's 50 m (the shared pipeline's,
    // "ㄱㄱ 줄여서 진행해") had taken out the shadows the user liked (user "ㄱㄱ")
    public static void Capture(float mapShadowDistance)
    {
        string stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        var comp = Composition;
        var shot = comp["battle"];
        int W = comp.BoardWidth, D = comp.BoardHeight;
        using var gameRendering = ThemeStageKit.GameRendering();
        var urp = (UniversalRenderPipelineAsset)QualitySettings.renderPipeline;
        float shadowDistance = urp.shadowDistance;
        var scene = EditorSceneManager.NewPreviewScene();
        try
        {
            urp.shadowDistance = mapShadowDistance;
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), scene);
            var stage = inst.GetComponent<ThemeStage>();
            var cam = new GameObject("Capture camera").AddComponent<Camera>();
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(cam.gameObject, scene);
            cam.scene = scene;
            cam.enabled = false;
            var magenta = new Color(1, 0, 1, 1);
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, -1e4f);
            foreach (var (aspect, w) in new[] { ("4x3", 1440), ("16x9", 1920), ("21x9", 2520) })
            {
                ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(W, D, w / 1080f, shot));
                ThemeStageKit.Render(cam, $"{Renders}/game_citydream_iso_{aspect}_{stamp}.png", w, 1080, magenta);
            }
            // the game's fill test sizes without MSAA (2026-12-11: MSAA 4 hid one-pixel gaps the game test found):
            // count the magenta in these before showing anything
            foreach (var (aspect, w, h) in new[] { ("4x3", 1200, 900), ("16x9", 1600, 900), ("21x9", 2100, 900) })
            {
                ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(W, D, (float)w / h, shot));
                ThemeStageKit.Render(cam, $"{Renders}/game_citydream_fill_{aspect}_{stamp}.png", w, h, magenta, msaa: 1);
            }
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, ThemeStage.NotSettled);
            ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(W, D, 16f / 9f, shot));
            foreach (double t in new[] { 0.0, 1.0, 2.0, 3.0, 3.6, 4.5, 5.0 })
            {
                stage.PoseEntrance(t);
                ThemeStageKit.Render(cam, $"{Renders}/game_citydream_entrance_{t:0.0}s_{stamp}.png", 1920, 1080, magenta);
            }
            stage.Entrance.Stop();
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, -1e4f);
            Debug.Log($"[CityDreamGame] captures {stamp} (shadow distance {mapShadowDistance} m)");
        }
        finally
        {
            urp.shadowDistance = shadowDistance;
            EditorSceneManager.ClosePreviewScene(scene);
        }
    }
}
