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
using UnityEngine.Rendering.Universal;

// TrainPlatform (the New York elevated subway platform, ArtSource/TrainPlatform/PRODUCTION.md; 21 x 12) as the game's
// map theme on the theme staging structure (docs/theme-staging.md), after ApricotHarborPlazaGame: the BGMaster scene
// (Assets/Scenes/TrainPlatform.unity, built by TrainPlatformBuilder) is carried over whole.
//  * meshes, textures and materials copied into Game/ with their own stable GUIDs (the props' FBX, T_TP_* paintings);
//  * materials on the shared shaders: Theme Cel with the scene's values; the URP Unlit glows (lantern glass, lit sheets)
//    on Theme Unlit. BGMaster draws the outline in screen space (Harbor Ink); the game draws Theme Cel's inverted-hull
//    outline, so every Theme Cel material gets _InkWidth / _InkColor (BGMaster width 4.6 x 0.81, as the harbor's
//    2.65 -> 2.15);
//  * the scene's sun (its own shadow bias 1 / 1, TrainPlatformBuilder) and post (BGMaster's pipeline profile under the
//    scene's Volume), the lanterns' point lights, the approach lamp's blink (ThemeMotion);
//  * left out: the two additive sunbeams (no additive shader in ThemeContent), the dust motes (particles), the battle
//    area helper;
//  * the prefab: MapTheme (21 x 12, ground -0.19), the scene turned 180 deg onto the board centre, ThemeStage with the
//    countdown entrance (the train pulls in and opens its doors, 5 s, as TrainPlatformEntrance), saved in the end pose.
// User 2026-12-08 "배포해", then "테마만 넣기": the theme goes into the game without a map.
// Batch: Unity -batchmode -projectPath . -executeMethod TrainPlatformGame.BuildFromCommandLine [-noCaptures]
public static class TrainPlatformGame
{
    const string Theme = "TrainPlatform";
    const string Art = "Assets/Art/TrainPlatform";
    const string Game = Art + "/Game";
    const string Meshes = Game + "/Meshes";
    const string Textures = Game + "/Textures";
    const string Mats = Game + "/Materials";
    const string PrefabPath = Game + "/" + Theme + ".prefab";
    const string TimelinePath = Game + "/" + Theme + "Entrance.playable";
    const string Shaders = "Assets/Art/Themes/ThemeContent/Shaders";
    const string SourceScene = "Assets/Scenes/TrainPlatform.unity";
    const string SourceRoot = "Train Platform";
    const string Renders = "ArtSource/TrainPlatform/Renders";
    const string GamePrefabGuid = "ab177344b48b43c8b85358715cfaa73c";     // new theme (uuidgen 2026-12-08)
    const float GroundY = -.19f;
    const float Lift = 0f;                                                  // the platform top is the scene's y 0
    static readonly Vector3 BoardCenter = new(10f, 0f, 5.5f);
    // where Assemble puts the BGMaster content (turned 180 deg about y): FloorPaintKit.ApplyGameShot maps the shots back
    internal static Vector3 ContentOffset => BoardCenter + Vector3.up * (GroundY - Lift);
    static readonly string[] Groups = { "Main", "Dressing", "Hero" };      // below "Train Platform"
    static readonly string[] Dropped = { "PRP_ShaftA", "PRP_ShaftB" };      // additive sunbeams
    const float InkWidth = 3.7f;                                           // BGMaster Harbor Ink 4.6 x 0.81
    static readonly Color InkColor = new(.07f, .05f, .12f, 1f);
    // no outline: the ground, the platform body, the slabs (their joints are painted and modelled), the foliage
    // (2026-12-11: and the painted floor, which replaced the slabs, ballast and ground tops inside its rect)
    static readonly HashSet<string> NoInk = new() { "M_TP_Ground", "M_TP_Platform", "M_TP_Slabs", "M_TP_Foliage",
                                                    "M_TP_Ballast", "M_TP_Town", "M_TP_FloorPaint" };
    static readonly string[] Inputs =
    {
        SourceScene, "ArtSource/TrainPlatform/TrainPlatform.blend",
        "ArtSource/TrainPlatform/Source/tp_scene.py", "ArtSource/TrainPlatform/Source/tp_tripo_post.py",
        "ArtSource/TrainPlatform/Source/tp_textures.py", "ArtSource/TrainPlatform/Source/tp_export.py",
        Art + "/Editor/TrainPlatformBuilder.cs", Art + "/Editor/TrainPlatformEntrance.cs",
    };

    [MenuItem("BGMaster/TrainPlatform/Build Game Theme")]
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
        foreach (var d in new[] { Meshes, Textures, Mats }) Directory.CreateDirectory(d);
        EditorSceneManager.OpenScene(SourceScene, OpenSceneMode.Single);
        var scene = EditorSceneManager.NewPreviewScene();
        var inputs = new SortedSet<string>(Inputs);
        try
        {
            var root = Assemble(scene, inputs, out var content);
            Entrance(root, content);
            ThemeStageKit.FinishTimelines();
            foreach (var w in ThemeStageKit.Validate(root)) Debug.LogWarning("[TrainPlatformGame] " + w);
            Stats(root);
            bool existed = File.Exists(PrefabPath);
            ThemeStageKit.SavePrefabStable(root, PrefabPath);
            if (!existed) KeepGamePrefabGuid();
            CheckSaved();
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
        WriteExportList(inputs);
        if (captures) Capture();
        Debug.Log("[TrainPlatformGame] built " + PrefabPath);
    }

    // ------------------------------------------------------------------ files
    static string StableGuid(string path)
    {
        using var md5 = MD5.Create();
        return string.Concat(md5.ComputeHash(Encoding.UTF8.GetBytes("BGMaster/" + path)).Select(b => b.ToString("x2")));
    }

    // a source file copied into Game/ (only when its bytes differ) with the source's import settings and its own GUID
    static string CopyIn(string src, string folder, SortedSet<string> inputs)
    {
        string dst = $"{folder}/{Path.GetFileName(src)}";
        inputs.Add(src);
        if (!File.Exists(dst) || !File.ReadAllBytes(dst).SequenceEqual(File.ReadAllBytes(src))) File.Copy(src, dst, true);
        if (!File.Exists(dst + ".meta"))
        {
            string meta = File.ReadAllText(src + ".meta");
            meta = Regex.Replace(meta, @"^guid: \w+", "guid: " + StableGuid(dst), RegexOptions.Multiline);
            meta = Regex.Replace(meta, @"  externalObjects:\n(  - .*\n|      .*\n|    .*\n)+", "  externalObjects: {}\n");
            meta = Regex.Replace(meta, @"materialImportMode: \d", "materialImportMode: 0");
            File.WriteAllText(dst + ".meta", meta);
        }
        AssetDatabase.ImportAsset(dst);
        return dst;
    }

    static readonly Dictionary<string, Dictionary<string, Mesh>> fbxMeshes = new();

    static Mesh GameMesh(Mesh m, SortedSet<string> inputs)
    {
        string path = AssetDatabase.GetAssetPath(m);
        if (!path.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase)) return null;
        if (!fbxMeshes.TryGetValue(path, out var d))
        {
            string dst = CopyIn(path, Meshes, inputs);
            d = AssetDatabase.LoadAllAssetsAtPath(dst).OfType<Mesh>().ToDictionary(x => x.name);
            fbxMeshes[path] = d;
        }
        return d.TryGetValue(m.name, out var to) ? to : null;
    }

    static readonly Dictionary<Texture, Texture> textures = new();

    static Texture GameTexture(Texture t, SortedSet<string> inputs)
    {
        if (!t) return null;
        if (textures.TryGetValue(t, out var to)) return to;
        string path = AssetDatabase.GetAssetPath(t);
        if (!path.StartsWith(Art + "/")) throw new InvalidOperationException("texture outside the theme: " + path);
        to = AssetDatabase.LoadAssetAtPath<Texture>(CopyIn(path, Textures, inputs));
        textures[t] = to;
        return to;
    }

    // ------------------------------------------------------------------ materials
    static readonly Dictionary<Material, Material> materials = new();

    static Material Mat(string name, Shader shader)
    {
        string path = $"{Mats}/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!m) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
        m.shader = shader;
        ThemeStageKit.OnlyShaderProperties(m);
        return m;
    }

    static Material GameMaterial(Material src, SortedSet<string> inputs)
    {
        if (materials.TryGetValue(src, out var m)) return m;
        var cel = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeCel.shader");
        var unlit = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeUnlit.shader");
        if (!cel || !unlit) throw new InvalidOperationException("ThemeContent shaders missing");
        inputs.Add(AssetDatabase.GetAssetPath(src));
        if (src.shader == cel)
        {
            m = Mat(src.name, cel);
            m.CopyPropertiesFromMaterial(src);
            ThemeStageKit.OnlyShaderProperties(m);             // nothing the source kept from earlier shaders
            for (int i = 0; i < ShaderUtil.GetPropertyCount(cel); i++)
            {
                if (ShaderUtil.GetPropertyType(cel, i) != ShaderUtil.ShaderPropertyType.TexEnv) continue;
                string prop = ShaderUtil.GetPropertyName(cel, i);
                m.SetTexture(prop, GameTexture(src.GetTexture(prop), inputs));
            }
            bool ink = !NoInk.Contains(src.name);
            m.SetColor("_InkColor", InkColor);
            m.SetFloat("_InkWidth", ink ? InkWidth : 0f);
            m.SetShaderPassEnabled("SRPDefaultUnlit", ink);
        }
        else if (src.shader && src.shader.name == "Universal Render Pipeline/Unlit")
        {
            // the glows (lantern glass, lit sheets): the same painting, unlit, its colour over 1 for the bloom
            m = Mat(src.name, unlit);
            m.SetTexture("_BaseMap", GameTexture(src.GetTexture("_BaseMap"), inputs));
            m.SetTextureScale("_BaseMap", src.GetTextureScale("_BaseMap"));
            m.SetTextureOffset("_BaseMap", src.GetTextureOffset("_BaseMap"));
            m.SetColor("_BaseColor", src.GetColor("_BaseColor"));
        }
        else throw new InvalidOperationException($"no game shader for {src.name} ({src.shader?.name})");
        EditorUtility.SetDirty(m);
        AssetDatabase.SaveAssetIfDirty(m);
        materials[src] = m;
        return m;
    }

    // ------------------------------------------------------------------ assembly
    static string PathOf(Transform t) => t.parent ? PathOf(t.parent) + "/" + t.name : t.name;

    static GameObject Assemble(UnityEngine.SceneManagement.Scene scene, SortedSet<string> inputs, out Transform content)
    {
        fbxMeshes.Clear(); textures.Clear(); materials.Clear();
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

        // BGMaster's frame (battle area centred on the origin, camera on +z) turned 180 deg onto the board centre, the
        // platform top at groundY
        content = new GameObject("Train platform (BGMaster TrainPlatform)").transform;
        content.SetParent(root.transform, false);
        content.localPosition = BoardCenter + Vector3.up * (GroundY - Lift);
        content.localRotation = Quaternion.Euler(0, 180, 0);
        var srcRoot = GameObject.Find(SourceRoot) ?? throw new InvalidOperationException("missing " + SourceRoot);
        foreach (string name in Groups)
        {
            var src = srcRoot.transform.Find(name) ?? throw new InvalidOperationException("missing group " + name);
            var copy = UnityEngine.Object.Instantiate(src.gameObject, content);
            copy.name = name;
        }
        foreach (var t in content.GetComponentsInChildren<Transform>(true).Where(t => Dropped.Contains(t.name)).ToList())
            UnityEngine.Object.DestroyImmediate(t.gameObject);
        // meshes, renderers, the lanterns' point lights and the lamp's blink stay; nothing else (the train's Animator
        // goes: the entrance below binds its own anchor)
        for (int pass = 0; pass < 4; pass++)
            foreach (var c in content.GetComponentsInChildren<Component>(true))
                if (!(c is Transform || c is MeshFilter || c is MeshRenderer || c is ThemeMotion ||
                      c is Light l && l.type != LightType.Directional))
                    UnityEngine.Object.DestroyImmediate(c);

        // the scene's sun: the map has no light of its own (user 2026-12-07); the theme's own shadow bias (1 / 1,
        // TrainPlatformBuilder: the pipeline's .1 / .5 peppered the train with acne)
        var sceneSun = RenderSettings.sun ? RenderSettings.sun
            : UnityEngine.Object.FindObjectsByType<Light>(FindObjectsSortMode.None).FirstOrDefault(x => x.type == LightType.Directional)
              ?? throw new InvalidOperationException("the source scene has no sun");
        var sun = ThemeStageKit.Sun(content, "Sun", sceneSun.transform.rotation, sceneSun.color, sceneSun.intensity, LightShadows.Soft);
        sun.shadowBias = sceneSun.shadowBias;
        sun.shadowNormalBias = sceneSun.shadowNormalBias;
        // the post the scene is drawn with: BGMaster's pipeline profile under the scene's Volume
        var sceneVolume = UnityEngine.Object.FindObjectsByType<Volume>(FindObjectsSortMode.None).FirstOrDefault(v => v.isGlobal)
                          ?? throw new InvalidOperationException("the source scene has no global Volume");
        inputs.Add(AssetDatabase.GetAssetPath(sceneVolume.sharedProfile));
        ThemeStageKit.Post(content, "Post", $"{Game}/{Theme}Post.asset",
            p => ThemeStageKit.PostFrom(p, ThemeStageKit.AuthoringPipelinePost, sceneVolume.sharedProfile));

        var problems = new StringBuilder();
        foreach (var mf in content.GetComponentsInChildren<MeshFilter>(true))
        {
            var m = mf.sharedMesh;
            var to = m ? GameMesh(m, inputs) : null;
            if (to) mf.sharedMesh = to;
            else problems.AppendLine($"  no game mesh for {PathOf(mf.transform)} ({m?.name} from {AssetDatabase.GetAssetPath(m)})");
        }
        foreach (var mr in content.GetComponentsInChildren<MeshRenderer>(true))
        {
            var list = mr.sharedMaterials;
            for (int i = 0; i < list.Length; i++)
            {
                if (!list[i]) { problems.AppendLine($"  empty material slot on {PathOf(mr.transform)}"); continue; }
                list[i] = GameMaterial(list[i], inputs);
            }
            mr.sharedMaterials = list;
            mr.receiveShadows = true;
            mr.sortingOrder = 0;
            mr.lightProbeUsage = LightProbeUsage.Off;
            mr.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
        if (problems.Length > 0) throw new InvalidOperationException("assembly problems:\n" + problems);
        return root;
    }

    // ------------------------------------------------------------------ the countdown entrance (TrainPlatformEntrance)
    const float Length = TrainPlatformEntrance.Length, ArriveAt = TrainPlatformEntrance.ArriveAt;
    const float DoorsFrom = TrainPlatformEntrance.DoorsFrom, DoorsOpen = TrainPlatformEntrance.DoorsOpen;
    const float Approach = 50f, Leaf = .65f;

    // The train glides in on the far track from the right (BGMaster's -x, the board's +x after the turn), eases to a halt
    // by 4.0 s, and its platform-side doors slide open (4.2-4.9 s) and stay open. An anchor around the train carries it;
    // the door leaves are its children. The saved pose is the end: train in, doors open.
    static void Entrance(GameObject root, Transform content)
    {
        var train = content.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == "Train")
                    ?? throw new InvalidOperationException("no Train in the copied scene");
        var anchor = ThemeStageKit.Anchor(train, "Train arrival");
        var rest = anchor.localPosition;
        var director = ThemeStageKit.Entrance(root, TimelinePath, Length);
        var clip = ThemeStageKit.Track(director, anchor, "Train pulls in, doors open", Theme + " Entrance / Train");
        float A = Approach, T = ArriveAt;
        ThemeStageKit.Curve(clip, "m_LocalPosition.x", new Keyframe(0f, rest.x - A, 0f, 2f * A / T),
            new Keyframe(T / 2f, rest.x - A / 4f, A / T, A / T), new Keyframe(T, rest.x, 0f, 0f), new Keyframe(Length, rest.x, 0f, 0f));
        ThemeStageKit.Curve(clip, "m_LocalPosition.y", new Keyframe(0f, rest.y), new Keyframe(Length, rest.y));
        ThemeStageKit.Curve(clip, "m_LocalPosition.z", new Keyframe(0f, rest.z), new Keyframe(Length, rest.z));
        foreach (var axis in new[] { "x", "y", "z" })
            ThemeStageKit.Curve(clip, "localEulerAnglesRaw." + axis, new Keyframe(0f, 0f), new Keyframe(Length, 0f));
        int leaves = 0;
        foreach (Transform leaf in train)
        {
            if (!leaf.name.Contains("_Door")) continue;
            var lp = leaf.localPosition;
            float closed = lp.x + (leaf.name.EndsWith("_L") ? -Leaf : Leaf);
            string path = "Train/" + leaf.name;
            void Leafc(string prop, AnimationCurve c) =>
                AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, typeof(Transform), prop), c);
            Leafc("m_LocalPosition.x", new AnimationCurve(new Keyframe(0f, closed), new Keyframe(DoorsFrom, closed, 0f, 0f),
                new Keyframe(DoorsOpen, lp.x, 0f, 0f), new Keyframe(Length, lp.x)));
            Leafc("m_LocalPosition.y", AnimationCurve.Constant(0, Length, lp.y));
            Leafc("m_LocalPosition.z", AnimationCurve.Constant(0, Length, lp.z));
            leaves++;
        }
        Debug.Log($"[TrainPlatformGame] entrance: train from {A} m, {leaves} door leaves");
        EditorUtility.SetDirty(director.playableAsset);
        AssetDatabase.SaveAssetIfDirty(director.playableAsset);
    }

    static void CheckSaved()
    {
        var check = EditorSceneManager.NewPreviewScene();
        try
        {
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), check);
            foreach (var w in ThemeStageKit.Validate(inst)) Debug.LogWarning("[TrainPlatformGame] saved: " + w);
            var stage = inst.GetComponent<ThemeStage>();
            if (!stage.Entrance) throw new InvalidOperationException("saved prefab lost its entrance");
            Debug.Log($"[TrainPlatformGame] saved prefab checked: entrance {stage.EntranceLength:0.00} s");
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
    [Serializable] class ExportList
    {
        public string theme; public List<ExportFile> files = new(); public List<string> platform = new();
        public List<string> inputs = new();
    }

    static void WriteExportList(SortedSet<string> inputs)
    {
        var list = new ExportList { theme = Theme, inputs = inputs.ToList() };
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
        Debug.Log($"[TrainPlatformGame] {renderers} renderers, {tris} triangles, {materials.Count} materials, " +
                  $"{textures.Count} textures, {fbxMeshes.Count} meshes files");
    }

    // ------------------------------------------------------------------ captures
    // No map yet (user 2026-12-08 "테마만 넣기"): the 21 x 12 maps' shots as the other 0.2.0 themes were approved with
    // (SkyIslandGame.Shots, map_005 on 2026-12-03). ThemeStageKit.MapShots holds the maps' current cameras.
    internal static readonly ThemeStageKit.Shot[] Shots =
    {
        new("placement", 90f, 25f, 0f, .94f, .62f, .54f),
        new("battle", 55f, 22f, 24f, .96f, .64f, .54f, new Vector3(0f, -.34004748f, -.48199198f), new Vector3(-.00000012460447f, 0f, 0f)),
        new("result", 90f, 24f, 0f, .96f, .64f, .54f),
    };

    public static void Capture()
    {
        string stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        using var gameRendering = ThemeStageKit.GameRendering();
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
            foreach (var shot in Shots)
                foreach (var (aspect, w) in new[] { ("4x3", 1440), ("16x9", 1920), ("21x9", 2520) })
                {
                    ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(21, 12, w / 1080f, shot));
                    ThemeStageKit.Render(cam, $"{Renders}/game_train_{shot.Name}_{aspect}_{stamp}.png", w, 1080, magenta);
                }
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, ThemeStage.NotSettled);
            var battle = Shots.First(s => s.Name == "battle");
            ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(21, 12, 16f / 9f, battle));
            foreach (double t in new[] { 0.0, 1.0, 2.0, 3.0, 4.0, 4.5, 5.0 })
            {
                stage.PoseEntrance(t);
                ThemeStageKit.Render(cam, $"{Renders}/game_train_entrance_battle_{t:0.0}s_{stamp}.png", 1920, 1080, magenta);
            }
            stage.Entrance.Stop();
            Shader.SetGlobalFloat(ThemeStage.SettledTimeId, -1e4f);
            Debug.Log("[TrainPlatformGame] captures " + stamp);
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
    }
}
