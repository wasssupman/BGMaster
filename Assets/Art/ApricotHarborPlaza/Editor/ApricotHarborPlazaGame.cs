using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using Somnia.Features.Map;
using Somnia.Features.Map.ThemeContent;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Timeline;

// ApricotHarborPlaza (the 21 x 12 harbor square, ArtSource/ApricotHarbor/PRODUCTION.md; dreamsquad map_004) as the
// game's map theme on the theme staging structure (docs/theme-staging.md), like SkyIslandGame. Everything the game
// needs is built here from Assets/Scenes/ApricotHarborPlaza21x12.unity, the harbor theme's own scene (user 2026-12-07):
//  * meshes and textures copied into Game/ with their own stable GUIDs: the unoptimized harbor FBX (the theme shaders have
//    no shared-vertex mode), the square, the horizon, and a bunting mesh with flutter weights in its vertex colours;
//  * the scene's sun and BGMaster's pipeline post (a Volume) in the prefab: the map has no light or post of its own
//    (user 2026-12-07);
//  * materials on the shared shaders (ThemeContent/Shaders: Theme Cel, Theme Unlit) with the harbor values that Dreamsquad showed on map_004
//    (ArtSource/ApricotHarbor/Source/dreamsquad_shared_shader.cs.txt), outline 2.15 ("외곽선 오케이");
//  * the prefab: MapTheme (21 x 12, ground -0.19), the square turned onto the board, ThemeStage with the countdown
//    entrance, saved in the end pose;
//  * ThemeContentRules on the instance, captures through the map's camera shots, Game/EXPORT.json.
// Staging (user 2026-12-03: "추천대로 진행", "연출을 탑뷰 기준으로 잡지마 40~60범위내에서 잘보이는것으로", then "각도도
// 각도지만 카메라의 위치도있음. 연출은 원래 구현되어 있던버전을 최대한 살리는방향으로"):
//  * loop = the original harbor square's PlazaLife Timeline (32 s), restored as it was: tram 07 runs from the station
//    to the market and back, the crossing lamps blink, the lateen-sail boat and the market skiff ride at their moorings,
//    three gulls circle over the canal. Its clips are copied from HarborDay.playable into the theme's own Timeline;
//    ThemeStage plays it from the moment the theme appears. The saved pose is its first frame.
//  * countdown entrance (5 s) = the lateen-sail boat sails in from below the screen to its own mooring beside the
//    right-hand jetty (the original layout), bow first; its loop keeps riding it meanwhile (the entrance moves an anchor
//    above the boat, the loop moves the boat's Motion inside it).
//  * added to the original: the bunting flutters and the water glints (shader).
// Judged through perspective shots 40 / 50 / 55 (map_004 battle) / 60 deg; the top view only for the fill check.
// Deterministic (dreamsquad coordinator, 2026-12-03): Timelines reuse their tracks and clips by name and the prefab is
// updated in place (ThemeStageKit.Ambience/Entrance/TrackFrom/FinishTimelines/SavePrefabStable), the FBX and PNG are
// copied only when their bytes differ, so an unchanged rebuild writes the same bytes in Game/.
// Batch: Unity -batchmode -projectPath . -executeMethod ApricotHarborPlazaGame.BuildFromCommandLine [-noCaptures] [-frames <folder>]
public static class ApricotHarborPlazaGame
{
    const string Theme = "ApricotHarborPlaza";
    const string Art = "Assets/Art/ApricotHarborPlaza";
    const string Game = Art + "/Game";
    const string Meshes = Game + "/Meshes";
    const string Textures = Game + "/Textures";
    const string Mats = Game + "/Materials";
    const string PrefabPath = Game + "/" + Theme + ".prefab";
    const string TimelinePath = Game + "/" + Theme + "Entrance.playable";
    const string AmbiencePath = Game + "/" + Theme + "Life.playable";       // the restored PlazaLife loop
    const string Shaders = "Assets/Art/Themes/ThemeContent/Shaders";
    const string SourceScene = "Assets/Scenes/ApricotHarborPlaza21x12.unity";
    const string Renders = "ArtSource/ApricotHarbor/Renders";
    // the game's existing prefab GUID (dreamsquad Themes/ApricotHarborPlaza/ApricotHarborPlaza.prefab): kept, so its
    // Addressables entry and map_004 hold
    const string GamePrefabGuid = "f0cb9ca51351b417d95b4a2d4a5e858c";
    const float GroundY = -.19f;
    const float Lift = .025f;                                   // the paving top above the scene's y 0
    static readonly Vector3 BoardCenter = new(10f, 0f, 5.5f);
    static readonly string[] Roots = { "SummerHorizon", "Harbor life", "Station street and clocktower",
        "Canal and landings", "Cafe lane", "Market lane", "Promenade", "Battle Plaza 21 x 12" };
    static readonly string[] Dropped = { "Arena limits" };

    static readonly (string src, string dst)[] Copies =
    {
        ("ArtSource/ApricotHarbor/Unoptimized/ApricotHarbor.fbx", Meshes + "/" + Theme + "Town.fbx"),
        ("ArtSource/ApricotHarbor/Unoptimized/Plaza/PlazaQuays.fbx", Meshes + "/" + Theme + "Quays.fbx"),
        ("Assets/Art/ApricotHarbor/SummerHorizon.fbx", Meshes + "/" + Theme + "Horizon.fbx"),
        ("Assets/Art/ApricotHarbor/HarborColors.png", Textures + "/" + Theme + "Colors.png"),
        ("Assets/Art/ApricotHarbor/SummerHorizon.png", Textures + "/" + Theme + "Horizon.png"),
        ("Assets/Art/ApricotHarbor/Plaza/HarborSquarePaving.png", Textures + "/" + Theme + "Paving.png"),
    };

    [MenuItem("BGMaster/ApricotHarborPlaza/Build Game Theme")]
    public static void BuildMenu() => Build(true, null);

    public static void BuildFromCommandLine()
    {
        var args = Environment.GetCommandLineArgs();
        int f = Array.IndexOf(args, "-frames");
        string frames = f >= 0 && f + 1 < args.Length ? args[f + 1] : null;   // outside Temp/ (Unity clears it on exit)
        try { Build(!args.Contains("-noCaptures"), frames); EditorApplication.Exit(0); }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }

    public static void Build(bool captures, string frames)
    {
        foreach (var d in new[] { Meshes, Textures, Mats }) Directory.CreateDirectory(d);
        CopySources();
        var mats = Materials();
        EditorSceneManager.OpenScene(SourceScene, OpenSceneMode.Single);
        var scene = EditorSceneManager.NewPreviewScene();
        try
        {
            var root = Assemble(scene, mats, out var content);
            Ambience(root, content);
            Entrance(root, content);
            ThemeStageKit.FinishTimelines();                           // drop tracks this build did not write, save
            foreach (var w in ThemeStageKit.Validate(root)) Debug.LogWarning("[ApricotHarborPlazaGame] " + w);
            Stats(root);
            // the existing prefab is updated in place (same file IDs for what did not change), so an unchanged rebuild
            // writes the same bytes; `root` is consumed
            bool existed = File.Exists(PrefabPath);
            ThemeStageKit.SavePrefabStable(root, PrefabPath);
            if (!existed) KeepGamePrefabGuid();
            CheckSaved();
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
        WriteExportList();
        if (captures) Capture(frames);
        Debug.Log("[ApricotHarborPlazaGame] built " + PrefabPath);
    }

    // ------------------------------------------------------------------ files
    // a GUID that stays the same for the same game file across rebuilds
    static string StableGuid(string path)
    {
        using var md5 = MD5.Create();
        return string.Concat(md5.ComputeHash(Encoding.UTF8.GetBytes("BGMaster/" + path)).Select(b => b.ToString("x2")));
    }

    static void CopySources()
    {
        foreach (var (src, dst) in Copies)
        {
            if (!File.Exists(src)) throw new FileNotFoundException(src);
            if (!File.Exists(dst) || !File.ReadAllBytes(dst).SequenceEqual(File.ReadAllBytes(src))) File.Copy(src, dst, true);
            if (File.Exists(dst + ".meta")) continue;
            // the BGMaster import settings, own GUID, no material remaps (the prefab assigns the game materials)
            string meta = File.ReadAllText(src + ".meta");
            meta = Regex.Replace(meta, @"^guid: \w+", "guid: " + StableGuid(dst), RegexOptions.Multiline);
            meta = Regex.Replace(meta, @"  externalObjects:\n(  - .*\n|      .*\n|    .*\n)+", "  externalObjects: {}\n");
            meta = Regex.Replace(meta, @"materialImportMode: \d", "materialImportMode: 0");
            File.WriteAllText(dst + ".meta", meta);
        }
        AssetDatabase.Refresh();
        // every game texture at most 2048 on every platform (2k per asset; user 2026-12-03 "2048로줄여": the horizon
        // came in at 4096, and the harbor metas' platform caps are not overridden, so the default size is what ships)
        foreach (var (_, dst) in Copies.Where(c => c.dst.EndsWith(".png")))
        {
            var importer = (TextureImporter)AssetImporter.GetAtPath(dst);
            if (importer.maxTextureSize <= 2048) continue;
            importer.maxTextureSize = 2048;
            importer.SaveAndReimport();
        }
    }

    static Mesh SaveMesh(Mesh mesh)
    {
        string path = $"{Meshes}/{mesh.name}.asset";
        var old = AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if (old) { EditorUtility.CopySerialized(mesh, old); AssetDatabase.SaveAssetIfDirty(old); return old; }
        AssetDatabase.CreateAsset(mesh, path);
        AssetDatabase.SaveAssetIfDirty(mesh);
        return mesh;
    }

    static Dictionary<string, Mesh> MeshesIn(string fbx)
    {
        var d = new Dictionary<string, Mesh>();
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(fbx).OfType<Mesh>()) d[m.name] = m;
        if (d.Count == 0) throw new InvalidOperationException("no meshes in " + fbx);
        return d;
    }

    // ------------------------------------------------------------------ materials
    static Material Mat(string name, Shader shader)
    {
        string path = $"{Mats}/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!m) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
        m.shader = shader;
        ThemeStageKit.OnlyShaderProperties(m);   // no values left from earlier shaders
        return m;
    }

    static Dictionary<string, Material> Materials()
    {
        var cel = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeCel.shader");
        var unlit = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeUnlit.shader");
        if (!cel || !unlit) throw new InvalidOperationException("ThemeContent shaders missing");
        var oldColors = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/ApricotHarbor/HarborColors.mat");
        var oldHorizon = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/ApricotHarbor/SummerHorizon.mat");
        var colors = AssetDatabase.LoadAssetAtPath<Texture2D>($"{Textures}/{Theme}Colors.png");
        var paving = AssetDatabase.LoadAssetAtPath<Texture2D>($"{Textures}/{Theme}Paving.png");
        var horizon = AssetDatabase.LoadAssetAtPath<Texture2D>($"{Textures}/{Theme}Horizon.png");
        if (!oldColors || !oldHorizon || !colors || !paving || !horizon) throw new InvalidOperationException("harbor sources missing");

        // FestivalEditorBridge.HarborThemeCelValues: Theme Cel drawing what Harbor Cel draws, on the unoptimized per-face
        // meshes (no palette cells, per-face normals), exactly as Dreamsquad showed it on map_004
        Material Harbor(string name, bool water)
        {
            var m = Mat(name, cel);
            m.SetTexture("_BaseMap", colors);
            m.SetTextureScale("_BaseMap", Vector2.one);
            m.SetTextureOffset("_BaseMap", Vector2.zero);
            m.SetColor("_Shade", oldColors.GetColor("_Shade"));
            m.SetColor("_Mid", oldColors.GetColor("_Mid"));
            m.SetColor("_Sun", oldColors.GetColor("_Sun"));
            m.SetColor("_ShadeFloor", new Color(.012f, .014f, .034f, 1f).gamma);
            m.SetColor("_Rim", new Color(.105f, .083f, .048f, 1f).gamma);
            m.SetColor("_GlassColor", new Color(.25f, .56f, .69f, 1f).gamma);
            m.SetColor("_WaterColor", new Color(.57f, .90f, .85f, 1f).gamma);
            m.SetFloat("_Saturation", 1.15f);
            m.SetFloat("_KeyResponse", 0f);
            m.SetFloat("_LanternGain", 0f);   // no point-light pools, as Harbor Cel (FestivalEditorBridge.HarborThemeCelValues)
            m.SetVector("_Bands", new Vector4(.16f, .18f, .54f, .565f));
            m.SetFloat("_PaletteCells", 0f);
            m.SetFloat("_FacetMode", 2f);
            m.SetVector("_PaletteTile", new Vector4(3.87f, .06f, .05f, 1f));
            m.SetVector("_PaletteGrid", new Vector4(8f, 4f, 0f, 0f));
            m.SetFloat("_SwayAmount", 0f);
            m.SetFloat("_FlutterAmount", 0f);
            m.SetVector("_Bob", new Vector4(0f, 6f, 0f, 0f));
            m.SetFloat("_LoopAfterEntrance", 0f);
            m.SetFloat("_Glass", 1f); m.EnableKeyword("_GLASS_STRIPES");
            m.SetVector("_GlassRect", new Vector4(.25f, .375f, .75f, 2f));
            m.SetFloat("_Water", water ? 1f : 0f);
            if (water) m.EnableKeyword("_WATER_GLINT"); else m.DisableKeyword("_WATER_GLINT");
            // outline: BGMaster harbor ink colour, width 2.65 (screen-space Harbor Ink) x 0.81 for the inverted shell
            m.SetColor("_InkColor", new Color(.10f, .13f, .23f, 1f));
            m.SetFloat("_InkWidth", water ? 0f : 2.15f);
            m.SetShaderPassEnabled("SRPDefaultUnlit", !water);
            return m;
        }

        var result = new Dictionary<string, Material>
        {
            ["Colors"] = Harbor(Theme + "Colors", false),
            ["Water"] = Harbor(Theme + "Water", true),
        };
        // pennants flutter across the string (the board's x); weights in the bunting mesh's vertex colours
        var bunting = Harbor(Theme + "ColorsBunting", false);
        bunting.SetFloat("_FlutterAmount", .07f);
        bunting.SetVector("_Wind", new Vector4(1f, 0f, 0f, 0f));
        result["Bunting"] = bunting;
        var pave = Harbor(Theme + "Paving", false);
        pave.SetTexture("_BaseMap", paving);
        pave.SetFloat("_Glass", 0f); pave.DisableKeyword("_GLASS_STRIPES");          // a floor: no window stripes
        pave.SetFloat("_InkWidth", 0f); pave.SetShaderPassEnabled("SRPDefaultUnlit", false);
        result["Paving"] = pave;
        // the crossing lamps (HarborDay/Signal.mat): plain signal orange, switched on and off by the loop
        var signal = Mat(Theme + "Signal", unlit);
        var oldSignal = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/ApricotHarbor/HarborDay/Signal.mat");
        signal.SetTexture("_BaseMap", null);
        signal.SetColor("_BaseColor", oldSignal ? oldSignal.GetColor("_BaseColor") : new Color(1f, .22f, .045f));
        result["Signal"] = signal;
        var sky = Mat(Theme + "Horizon", unlit);
        sky.SetTexture("_BaseMap", horizon);
        sky.SetColor("_BaseColor", oldHorizon.HasProperty("_BaseColor") ? oldHorizon.GetColor("_BaseColor") : Color.white);
        result["Horizon"] = sky;
        foreach (var m in result.Values) { EditorUtility.SetDirty(m); AssetDatabase.SaveAssetIfDirty(m); }
        return result;
    }

    // ------------------------------------------------------------------ assembly
    static string PathOf(Transform t) => t.parent ? PathOf(t.parent) + "/" + t.name : t.name;

    static GameObject Assemble(UnityEngine.SceneManagement.Scene scene, Dictionary<string, Material> mats, out Transform content)
    {
        var town = MeshesIn($"{Meshes}/{Theme}Town.fbx");
        var quays = MeshesIn($"{Meshes}/{Theme}Quays.fbx");
        var horizonMeshes = MeshesIn($"{Meshes}/{Theme}Horizon.fbx");

        var root = new GameObject(Theme);
        UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(root, scene);
        var theme = root.AddComponent<MapTheme>();
        var so = new SerializedObject(theme);
        so.FindProperty("themeKey").stringValue = Theme;
        so.FindProperty("boardWidth").intValue = 21;
        so.FindProperty("boardHeight").intValue = 12;
        so.FindProperty("compactBoardWidth").intValue = 0;
        so.FindProperty("groundY").floatValue = GroundY;
        so.ApplyModifiedPropertiesWithoutUndo();

        // BGMaster's frame (square centred on the origin, camera on +z) turned 180 deg onto the board centre, the paving
        // top at groundY
        content = new GameObject("Harbor plaza (BGMaster ApricotHarborPlaza21x12)").transform;
        content.SetParent(root.transform, false);
        content.localPosition = BoardCenter + Vector3.up * (GroundY - Lift);
        content.localRotation = Quaternion.Euler(0, 180, 0);
        foreach (string name in Roots)
        {
            var src = GameObject.Find(name) ?? throw new InvalidOperationException("missing root " + name);
            var copy = UnityEngine.Object.Instantiate(src, content);
            copy.name = name;
        }
        foreach (var t in content.GetComponentsInChildren<Transform>(true).Where(t => Dropped.Contains(t.name)).ToList())
            UnityEngine.Object.DestroyImmediate(t.gameObject);
        for (int pass = 0; pass < 4; pass++)
            foreach (var c in content.GetComponentsInChildren<Component>(true))
                if (!(c is Transform || c is MeshFilter || c is MeshRenderer)) UnityEngine.Object.DestroyImmediate(c);
        // the scene's sun: the map has no light of its own (user 2026-12-07). The harbor materials ignore its colour and
        // intensity (_KeyResponse 0, as Harbor Cel); its direction and shadows count
        var sceneSun = RenderSettings.sun ? RenderSettings.sun
            : UnityEngine.Object.FindObjectsByType<Light>(FindObjectsSortMode.None).FirstOrDefault(l => l.type == LightType.Directional)
              ?? throw new InvalidOperationException("the source scene has no sun");
        ThemeStageKit.Sun(content, sceneSun.name, sceneSun.transform.rotation, sceneSun.color, sceneSun.intensity, sceneSun.shadows);
        // the post the scene is drawn with: BGMaster's pipeline profile (the scene has no Volume of its own)
        ThemeStageKit.Post(content, "Post", $"{Game}/{Theme}Post.asset", p => ThemeStageKit.PostFrom(p, ThemeStageKit.AuthoringPipelinePost));

        Mesh buntingMesh = null;
        var problems = new StringBuilder();
        foreach (var mf in content.GetComponentsInChildren<MeshFilter>(true))
        {
            var m = mf.sharedMesh;
            string path = m ? AssetDatabase.GetAssetPath(m) : "";
            Mesh to = null;
            if (path == "Assets/Art/ApricotHarbor/ApricotHarbor.fbx") town.TryGetValue(m.name, out to);
            else if (path == "Assets/Art/ApricotHarbor/Plaza/PlazaQuays.fbx") quays.TryGetValue(m.name, out to);
            else if (path == "Assets/Art/ApricotHarbor/SummerHorizon.fbx") horizonMeshes.TryGetValue(m.name, out to);
            else if (m && !path.EndsWith(".fbx"))
            {
                // mesh assets (the square), meshes kept inside other assets (the gulls live in HarborDay.playable) and
                // Unity's built-in sphere (the crossing lamps): copied into the theme
                var copy = UnityEngine.Object.Instantiate(m);
                copy.name = Theme + Regex.Replace(m.name, @"[^A-Za-z0-9]", "");
                to = SaveMesh(copy);
            }
            if (to && mf.name == "Festival bunting") to = buntingMesh ??= BuntingMesh(to, mf.transform, content);
            if (to) mf.sharedMesh = to;
            else problems.AppendLine($"  no game mesh for {PathOf(mf.transform)} ({m?.name} from {path})");
        }
        foreach (var mr in content.GetComponentsInChildren<MeshRenderer>(true))
        {
            var list = mr.sharedMaterials;
            for (int i = 0; i < list.Length; i++)
            {
                string n = list[i] ? list[i].name : "";
                string key = n == "HarborColorsShared" || n == "HarborColors" ? "Colors" : n == "HarborWater" ? "Water" :
                             n == "SummerHorizon" ? "Horizon" : n == "HarborSquarePaving" ? "Paving" : null;
                if (n == "Signal") key = "Signal";
                else if (key == "Colors" && mr.name == "Festival bunting") key = "Bunting";
                if (key == null) problems.AppendLine($"  no game material for {PathOf(mr.transform)} ({n})");
                else list[i] = mats[key];
            }
            mr.sharedMaterials = list;
            // shadows as the scene casts them: real-time, so what travels (the boat, the tram, the gulls) casts too
            mr.receiveShadows = true;
            mr.sortingOrder = 0;                                                         // theme floor and backdrop: 0-999
            mr.lightProbeUsage = LightProbeUsage.Off;
            mr.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
        if (problems.Length > 0) throw new InvalidOperationException("assembly problems:\n" + problems);
        return root;
    }

    // Flutter weights for the shared shader's sway (vertex colour: r weight, g phase, b slow..fast): the two poles stay,
    // the string barely moves, the pennants' tips the most.
    static Mesh BuntingMesh(Mesh src, Transform at, Transform frame)
    {
        var mesh = UnityEngine.Object.Instantiate(src);
        mesh.name = Theme + "Bunting";
        var v = mesh.vertices;
        var p = v.Select(x => frame.InverseTransformPoint(at.TransformPoint(x))).ToArray();
        bool alongZ = p.Max(q => q.z) - p.Min(q => q.z) > p.Max(q => q.x) - p.Min(q => q.x);
        float A(Vector3 q) => alongZ ? q.z : q.x;
        float ground = p.Min(q => q.y);
        var low = p.Where(q => q.y < ground + 1.2f).Select(A).ToArray();       // only the poles come down to the ground
        float poleA = low.Min(), poleB = low.Max();
        bool Pole(Vector3 q) => Mathf.Abs(A(q) - poleA) < .14f || Mathf.Abs(A(q) - poleB) < .14f;
        var free = p.Where(q => !Pole(q)).ToArray();
        var colours = new Color[v.Length];
        for (int i = 0; i < v.Length; i++)
        {
            if (Pole(p[i])) { colours[i] = new Color(0f, 0f, 1f, 1f); continue; }
            float a = A(p[i]);
            float rope = free.Where(q => Mathf.Abs(A(q) - a) < .2f).Max(q => q.y);
            float w = Mathf.Clamp01((rope - p[i].y) / .45f);
            colours[i] = new Color(w, Mathf.Repeat(a * .29f, 1f), 1f, 1f);
        }
        mesh.colors = colours;
        return SaveMesh(mesh);
    }

    // ------------------------------------------------------------------ the loop (the original PlazaLife)
    static string RelativePath(Transform t, Transform root) => t == root ? "" : (t.parent == root ? t.name : RelativePath(t.parent, root) + "/" + t.name);

    static void Ambience(GameObject root, Transform content)
    {
        // the source scene's own director (Harbor life, PlazaLife) gives the tracks, clips and bindings
        var src = UnityEngine.SceneManagement.SceneManager.GetActiveScene().GetRootGameObjects()
            .First(g => g.name == "Harbor life").GetComponent<PlayableDirector>();
        var original = (TimelineAsset)src.playableAsset;
        // "Theme Staging/Ambience", looped by ThemeStage from the moment the theme appears; tracks and clips are reused
        // by name, so an unchanged rebuild writes the same Timeline
        var director = ThemeStageKit.Ambience(root, AmbiencePath, original.duration);
        foreach (var track in original.GetOutputTracks().OfType<AnimationTrack>())
        {
            var bound = src.GetGenericBinding(track) as Component;
            if (!bound) continue;
            string rel = RelativePath(bound.transform, src.transform);
            var target = content.Find("Harbor life/" + rel) ?? throw new InvalidOperationException("loop target missing: " + rel);
            var clips = track.GetClips().ToArray();
            if (clips.Length != 1 || clips[0].start > 0 || Math.Abs(clips[0].duration - original.duration) > 1e-3 || clips[0].clipIn > 0)
                throw new InvalidOperationException($"PlazaLife track '{track.name}' is not one clip over the whole loop");
            var clip = ThemeStageKit.TrackFrom(director, target, track.name, ((AnimationPlayableAsset)clips[0].asset).clip);
            // saved pose = the loop's first frame (what shows where nothing plays it)
            clip.SampleAnimation(target.gameObject, 0f);
        }
    }

    // ------------------------------------------------------------------ the countdown entrance
    public const float Length = 5f;
    const string Hero = "Lateen sail";                          // Harbor life/Lateen sail (25_Harbor_boats, 3.3 m, mast 2.8 m)

    static Vector2 Bezier(Vector2 a, Vector2 b, Vector2 c, float s) => (1 - s) * (1 - s) * a + 2 * (1 - s) * s * b + s * s * c;
    static Vector2 Tangent(Vector2 a, Vector2 b, Vector2 c, float s) => (2 * (1 - s) * (b - a) + 2 * s * (c - b)).normalized;

    // The lateen-sail boat sails in from below the screen to its own mooring beside the right-hand jetty, bow first,
    // easing in; at the end the bow dips once and settles. An anchor above the boat carries the entrance; the boat's
    // own Motion keeps its loop (riding, drifting) all the while. The saved pose is the mooring.
    static void Entrance(GameObject root, Transform content)
    {
        var boat = content.Find("Harbor life/" + Hero) ?? throw new InvalidOperationException("no " + Hero);
        var motion = boat.Find("Motion");
        var model = motion.Find("Model").GetComponent<MeshFilter>();

        // the bow: the hull end that narrows (hull only, below the sail), as a direction in BGMaster's frame
        var all = model.sharedMesh.vertices.Select(v => motion.InverseTransformPoint(model.transform.TransformPoint(v))).ToArray();
        float keel = all.Min(q => q.y);
        var pts = all.Where(q => q.y < keel + .5f).ToArray();
        bool longX = pts.Max(q => q.x) - pts.Min(q => q.x) > pts.Max(q => q.z) - pts.Min(q => q.z);
        float L(Vector3 q) => longX ? q.x : q.z;
        float C(Vector3 q) => longX ? q.z : q.x;
        float lo = pts.Min(L), hi = pts.Max(L), len = hi - lo;
        float Width(IEnumerable<Vector3> s) { var a = s.ToArray(); return a.Max(C) - a.Min(C); }
        float wLo = Width(pts.Where(q => L(q) < lo + len * .1f)), wHi = Width(pts.Where(q => L(q) > hi - len * .1f));
        var bowLocal = (longX ? Vector3.right : Vector3.forward) * (wHi < wLo ? 1f : -1f);
        var bow3 = content.InverseTransformDirection(motion.TransformDirection(bowLocal));
        var bow = new Vector2(bow3.x, bow3.z).normalized;
        var side = new Vector2(-bow.y, bow.x);

        var anchor = ThemeStageKit.Anchor(boat, Hero + " arrival");
        var rest = anchor.localPosition;                               // the mooring, in BGMaster's frame (Harbor life)
        var end = new Vector2(rest.x, rest.z);
        // from 6.4 m astern (out of every 40-60 deg view), slightly off the jetty's side, straightening onto the bow line
        var start = end - bow * 6.4f + side * (Vector2.Dot(side, new Vector2(1f, 0f)) >= 0 ? .8f : -.8f);
        var bend = end - bow * 2.6f;
        float restYaw = Mathf.Atan2(bow.x, bow.y) * Mathf.Rad2Deg;
        Debug.Log($"[ApricotHarborPlazaGame] {Hero}: hull {len:0.00} m, bow {bow}, mooring {rest}, start {start}");

        var director = ThemeStageKit.Entrance(root, TimelinePath, Length);
        var clip = ThemeStageKit.Track(director, anchor, "Sailing boat comes in", Theme + " Entrance / Sailing boat");
        const float dt = .1f;
        int n = Mathf.RoundToInt(Length / dt) + 1;
        var px = new float[n]; var py = new float[n]; var pz = new float[n];
        var rx = new float[n]; var ry = new float[n]; var rz = new float[n];
        for (int k = 0; k < n; k++)
        {
            float t = k * dt;
            float u = Mathf.Clamp01((t - .2f) / 4.3f);
            float s = 1f - Mathf.Pow(1f - u, 1.8f);
            var b = Bezier(start, bend, end, s);
            var h = Tangent(start, bend, end, s);
            px[k] = b.x; py[k] = rest.y; pz[k] = b.y;
            ry[k] = Mathf.DeltaAngle(restYaw, Mathf.Atan2(h.x, h.y) * Mathf.Rad2Deg);
            float r = Mathf.Clamp01((t - 4.1f) / .9f);
            rx[k] = t < 4.1f ? 0f : 1.8f * Mathf.Sin(2f * Mathf.PI * r) * (1f - r) * (1f - r);   // the bow dips as it stops
            rz[k] = 0f;
            if (k == n - 1) { px[k] = rest.x; py[k] = rest.y; pz[k] = rest.z; rx[k] = ry[k] = rz[k] = 0f; }
        }
        ThemeStageKit.Curve(clip, "m_LocalPosition.x", Keys(px, dt));
        ThemeStageKit.Curve(clip, "m_LocalPosition.y", Keys(py, dt));
        ThemeStageKit.Curve(clip, "m_LocalPosition.z", Keys(pz, dt));
        ThemeStageKit.Curve(clip, "localEulerAnglesRaw.x", Keys(rx, dt));
        ThemeStageKit.Curve(clip, "localEulerAnglesRaw.y", Keys(ry, dt));
        ThemeStageKit.Curve(clip, "localEulerAnglesRaw.z", Keys(rz, dt));
        EditorUtility.SetDirty(director.playableAsset);
        AssetDatabase.SaveAssetIfDirty(director.playableAsset);
    }

    static Keyframe[] Keys(float[] v, float dt)
    {
        var keys = new Keyframe[v.Length];
        for (int k = 0; k < v.Length; k++)
        {
            float slope = k == 0 || k == v.Length - 1 ? 0f : (v[k + 1] - v[k - 1]) / (2f * dt);
            keys[k] = new Keyframe(k * dt, v[k], slope, slope);
        }
        return keys;
    }

    // the saved prefab itself (after the in-place update re-bound the directors) passes the same rules
    static void CheckSaved()
    {
        var check = EditorSceneManager.NewPreviewScene();
        try
        {
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), check);
            foreach (var w in ThemeStageKit.Validate(inst)) Debug.LogWarning("[ApricotHarborPlazaGame] saved: " + w);
            var stage = inst.GetComponent<ThemeStage>();
            if (!stage.Entrance || !stage.Ambience) throw new InvalidOperationException("saved prefab lost its directors");
            Debug.Log($"[ApricotHarborPlazaGame] saved prefab checked: entrance {stage.EntranceLength:0.00} s, ambience {stage.Ambience.duration:0.00} s");
        }
        finally { EditorSceneManager.ClosePreviewScene(check); }
    }

    // ------------------------------------------------------------------ prefab GUID, export list
    static void KeepGamePrefabGuid()
    {
        string meta = PrefabPath + ".meta";
        string text = File.ReadAllText(meta);
        if (text.Contains("guid: " + GamePrefabGuid)) return;
        File.WriteAllText(meta, Regex.Replace(text, @"^guid: \w+", "guid: " + GamePrefabGuid, RegexOptions.Multiline));
        AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
    }

    [Serializable] class ExportFile { public string source, role, path; }
    [Serializable] class ExportList { public string theme; public List<ExportFile> files = new(); public List<string> platform = new(); }

    // what the game takes: "art" keeps its path below Game/, "prefab" is the theme prefab; where they go in the game is
    // Tools/ThemeExport/game_layout.json (export_game_theme.py)
    static void WriteExportList()
    {
        var list = new ExportList { theme = Theme };
        foreach (var dep in AssetDatabase.GetDependencies(PrefabPath, true).OrderBy(p => p))
        {
            if (dep == PrefabPath) list.files.Add(new ExportFile { source = dep, role = "prefab", path = Theme + ".prefab" });
            else if (dep.StartsWith("Assets/Art/Themes/ThemeContent/")) list.platform.Add(dep);
            else if (dep.StartsWith(Game + "/")) list.files.Add(new ExportFile { source = dep, role = "art", path = dep.Substring(Game.Length + 1) });
            else if (dep.StartsWith("Packages/")) continue;
            else throw new InvalidOperationException("the game theme depends on a file outside its game set: " + dep);
        }
        File.WriteAllText($"{Game}/EXPORT.json", JsonUtility.ToJson(list, true));
        AssetDatabase.ImportAsset($"{Game}/EXPORT.json");
    }

    static void Stats(GameObject root)
    {
        int tris = 0, renderers = 0;
        foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
        {
            if (!mf.sharedMesh) continue;
            renderers++;
            for (int s = 0; s < mf.sharedMesh.subMeshCount; s++) tris += (int)mf.sharedMesh.GetIndexCount(s) / 3;
        }
        Debug.Log($"[ApricotHarborPlazaGame] {renderers} renderers, {tris} triangles");
    }

    // ------------------------------------------------------------------ captures through the map's shots
    // the loop at time t (seconds into PlazaLife)
    static void PoseLoops(ThemeStage stage, double t)
    {
        stage.Ambience.time = t % stage.Ambience.duration;
        stage.Ambience.Evaluate();
    }
    const double LoopAtCountdown = 6.0;                           // where the loop stands when the countdown starts (captures)

    // The shots this theme was built and approved with: map_004 as it was on 2026-12-03 before the user's camera change
    // (dreamsquad Presentations/map_004.asset then; same as map_005). Pinned here: map cameras are adjusted only in the
    // game (user, via the dreamsquad coordinator), and a camera change must not change a rebuild. Nothing in Game/
    // depends on them anyway; they frame the captures. ThemeStageKit.MapShots["map_004"] follows the game's current
    // camera and is only for checking how the theme looks there.
    static readonly ThemeStageKit.Shot[] Map004Shots =
    {
        new ThemeStageKit.Shot("placement", 90f, 25f, 0f, .94f, .62f, .54f),
        new ThemeStageKit.Shot("battle", 55f, 22f, 24f, .96f, .64f, .54f, new Vector3(0f, -.34004748f, -.48199198f), new Vector3(-.00000012460447f, 0f, 0f)),
        new ThemeStageKit.Shot("result", 90f, 24f, 0f, .96f, .64f, .54f),
    };

    // the entrance is judged in perspective views 40-60 deg (user), built like the map's battle shot with another pitch;
    // "battle" is map_004's own 55 deg shot
    static IEnumerable<ThemeStageKit.Shot> Views()
    {
        var b = Map004Shots.First(s => s.Name == "battle");
        foreach (float pitch in new[] { 40f, 50f })
            yield return new ThemeStageKit.Shot($"pitch{pitch:0}", pitch, b.Fov, b.FramingFov, b.Margin, b.VerticalMargin, b.ScreenY, b.PositionOffset, b.RotationOffset);
        yield return b;
        yield return new ThemeStageKit.Shot("pitch60", 60f, b.Fov, b.FramingFov, b.Margin, b.VerticalMargin, b.ScreenY, b.PositionOffset, b.RotationOffset);
    }

    public static void Capture(string frames = null)
    {
        string stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        using var gameRendering = ThemeStageKit.GameRendering();   // the game's URP settings, the theme's sun and post
        var scene = EditorSceneManager.NewPreviewScene();
        try
        {
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), scene);
            var stage = inst.GetComponent<ThemeStage>();
            var cam = new GameObject("Capture camera").AddComponent<Camera>();
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(cam.gameObject, scene);
            cam.scene = scene;
            cam.enabled = false;
            var magenta = new Color(1, 0, 1, 1);
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, -1e4f);
            PoseLoops(stage, 10.0);
            foreach (var shot in Map004Shots)
                foreach (var (aspect, w) in new[] { ("4x3", 1440), ("16x9", 1920), ("21x9", 2520) })
                {
                    ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(21, 12, w / 1080f, shot));
                    ThemeStageKit.Render(cam, $"{Renders}/game_plaza_{shot.Name}_{aspect}_{stamp}.png", w, 1080, magenta);
                }
            foreach (var shot in Views().Where(v => v.Name != "battle"))
            {
                ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(21, 12, 16f / 9f, shot));
                ThemeStageKit.Render(cam, $"{Renders}/game_plaza_{shot.Name}_16x9_{stamp}.png", 1920, 1080, magenta);
            }
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, ThemeStage.NotSettled);
            foreach (var shot in Views())
            {
                string shotName = shot.Name;
                ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(21, 12, 16f / 9f, shot));
                foreach (double t in new[] { 0.0, 1.0, 2.0, 3.0, 4.0, 5.0 })
                {
                    stage.PoseEntrance(t);
                    PoseLoops(stage, LoopAtCountdown + t);
                    ThemeStageKit.Render(cam, $"{Renders}/game_plaza_entrance_{shotName}_{t:0.0}s_{stamp}.png", 1920, 1080, magenta);
                }
                if (frames != null)
                {
                    string dir = $"{frames}/{shotName}_{stamp}";
                    for (int f = 0; f <= 90; f++)
                    {
                        double t = f / 15.0;
                        stage.PoseEntrance(t);
                        PoseLoops(stage, LoopAtCountdown + t);
                        ThemeStageKit.Render(cam, $"{dir}/f{f:000}.png", 960, 540, magenta);
                    }
                }
                stage.Entrance.Stop();
            }
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, -1e4f);
            Debug.Log("[ApricotHarborPlazaGame] captures " + stamp);
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
    }
}
