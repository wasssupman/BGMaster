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
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// CityDream (someone's dream of an empty New York avenue at dusk, ArtSource/CityDream/PRODUCTION.md; 29 x 12 since
// 2026-12-11, grown from 21 x 12 toward the upper right with the city left in place) as the
// game's map theme, the first theme in the iso composition (Tools/Composition/iso.json; the theme's pinned copy
// ArtSource/CityDream/Source/composition.json). After TrainPlatformGame: the BGMaster scene (Assets/Scenes/CityDream.unity,
// built by CityDreamBuilder) is carried over whole.
//  * meshes, textures and materials copied into Game/ with their own stable GUIDs;
//  * materials on the shared shaders: Theme Cel with the scene's values; the URP Unlit glows (lit windows, shopfronts,
//    the bus glass, lamp heads) on Theme Unlit. The game draws Theme Cel's inverted-hull outline, so every Theme Cel
//    material gets _InkWidth / _InkColor (BGMaster width 2.6 x 0.81, as the other themes);
//  * the scene's sun (its own shadow bias 1 / 1) and post (BGMaster's pipeline profile under the scene's Volume), the
//    light sockets, the pedestrian signals' blink (ThemeMotion);
//  * left out: the additive cards (steam, haze, lamp halos: ThemeContent has no additive shader), the dust motes
//    (particles), the battle area helper;
//  * the prefab: MapTheme (21 x 12, ground -0.19), the scene turned 180 deg onto the board centre, ThemeStage with the
//    countdown entrance (the empty bus pulls in, kneels and opens its doors, 5 s, as CityDreamEntrance), saved in the
//    end pose;
//  * EXPORT.json carries the composition (ThemeStageKit.CompositionForExport); export_game_theme.py copies it into
//    THEME_MANIFEST.json, where the game's map tool reads it and fits the map's three shots to it.
// User 2026-12-11 "ㄱㄱ 배포 진행해" (CityDream as it is, the first iso map).
// Batch: Unity -batchmode -projectPath . -executeMethod CityDreamGame.BuildFromCommandLine [-noCaptures]
public static class CityDreamGame
{
    const string Theme = "CityDream";
    const string Art = "Assets/Art/CityDream";
    const string Game = Art + "/Game";
    const string Meshes = Game + "/Meshes";
    const string Textures = Game + "/Textures";
    const string Mats = Game + "/Materials";
    const string PrefabPath = Game + "/" + Theme + ".prefab";
    const string TimelinePath = Game + "/" + Theme + "Entrance.playable";
    const string Shaders = "Assets/Art/Themes/ThemeContent/Shaders";
    const string SourceScene = CityDreamBuilder.ScenePath;
    const string SourceRoot = CityDreamBuilder.Title;
    const string Renders = CityDreamBuilder.Renders;
    const string GamePrefabGuid = "20780d0c0fd949248ea5ff8f24631148";     // new theme (uuidgen 2026-12-11)
    const float GroundY = -.19f;
    const float Lift = 0f;                                                  // the avenue is the scene's y 0
    // the board and where the city sits on it: the pinned composition (29 x 12, the city's origin on cell (10, 5.5))
    static ThemeStageKit.Composition Composition => ThemeStageKit.LoadComposition(CityDreamBuilder.CompositionPath);
    internal static Vector3 ContentOffset => Composition.OriginCell + Vector3.up * (GroundY - Lift);
    static readonly string[] Groups = { "World", "Dressing", "Hero", "Ambience", "Light Sockets" };   // below "City Dream"
    // additive unlit cards (CityDreamBuilder.LitMaterials): no additive shader in ThemeContent
    static readonly HashSet<string> DroppedMats = new() { "M_CD_Steam", "M_CD_Haze", "M_CD_Halo" };
    const float InkWidth = 2.1f;                                            // BGMaster Harbor Ink 2.6 x 0.81
    static readonly Color InkColor = new(.20f, .15f, .25f, 1f);
    // no outline: the ground layers and the painted floor over them (a hull would trace their far edges), the road
    // paint, the foliage
    static readonly HashSet<string> NoInk = new() { "M_CD_FloorPaint", "M_CD_Asphalt", "M_CD_Sidewalk", "M_CD_Lawn",
                                                    "M_CD_Paint", "M_CD_PaintYellow", "M_CD_Foliage", "M_CD_TreeTripo" };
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
        foreach (var d in new[] { Meshes, Textures, Mats }) Directory.CreateDirectory(d);
        EditorSceneManager.OpenScene(SourceScene, OpenSceneMode.Single);
        var scene = EditorSceneManager.NewPreviewScene();
        var inputs = new SortedSet<string>(Inputs);
        try
        {
            var root = Assemble(scene, inputs, out var content);
            Entrance(root, content);
            ThemeStageKit.FinishTimelines();
            foreach (var w in ThemeStageKit.Validate(root)) Debug.LogWarning("[CityDreamGame] " + w);
            Stats(root);
            bool existed = File.Exists(PrefabPath);
            ThemeStageKit.SavePrefabStable(root, PrefabPath);
            if (!existed) KeepGamePrefabGuid();
            CheckSaved();
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
        WriteExportList(inputs);
        if (captures) Capture();
        Debug.Log("[CityDreamGame] built " + PrefabPath);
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
            // the glows (lit windows, shopfronts, the bus glass, lamp heads): the same colour, unlit, over 1 for the bloom;
            // the flat ones (no painting) take Theme Unlit's white
            m = Mat(src.name, unlit);
            m.SetTexture("_BaseMap", GameTexture(src.GetTexture("_BaseMap"), inputs));
            m.SetTextureScale("_BaseMap", src.GetTextureScale("_BaseMap"));
            m.SetTextureOffset("_BaseMap", src.GetTextureOffset("_BaseMap"));
            // URP Unlit's colour is an sRGB colour (Unity linearises it for the GPU); Theme Unlit's is [HDR], passed as
            // it is: carry the linear value, or the orange glass draws pale yellow (first game capture, 2026-12-11)
            var c = src.GetColor("_BaseColor");
            m.SetColor("_BaseColor", new Color(Mathf.GammaToLinearSpace(c.r), Mathf.GammaToLinearSpace(c.g), Mathf.GammaToLinearSpace(c.b), c.a));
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
        var comp = Composition;
        so.FindProperty("boardWidth").intValue = comp.BoardWidth;
        so.FindProperty("boardHeight").intValue = comp.BoardHeight;
        so.FindProperty("compactBoardWidth").intValue = 0;
        so.FindProperty("groundY").floatValue = GroundY;
        so.ApplyModifiedPropertiesWithoutUndo();

        // BGMaster's frame (the city's origin, the iso camera at the board's lower left after the turn) turned 180 deg onto
        // the composition's OriginCell, the avenue at groundY
        content = new GameObject("City dream (BGMaster CityDream)").transform;
        content.SetParent(root.transform, false);
        content.localPosition = ContentOffset;
        content.localRotation = Quaternion.Euler(0, 180, 0);
        var srcRoot = GameObject.Find(SourceRoot) ?? throw new InvalidOperationException("missing " + SourceRoot);
        foreach (string name in Groups)
        {
            var src = srcRoot.transform.Find(name) ?? throw new InvalidOperationException("missing group " + name);
            var copy = UnityEngine.Object.Instantiate(src.gameObject, content);
            copy.name = name;
        }
        // the additive cards go with their objects (and a loop left with nothing to move)
        int dropped = 0;
        foreach (var mr in content.GetComponentsInChildren<MeshRenderer>(true).ToList())
        {
            var names = mr.sharedMaterials.Where(x => x).Select(x => x.name).ToArray();
            if (!names.Any(DroppedMats.Contains)) continue;
            if (!names.All(DroppedMats.Contains)) throw new InvalidOperationException($"{PathOf(mr.transform)} mixes an additive card with other materials");
            UnityEngine.Object.DestroyImmediate(mr.gameObject);
            dropped++;
        }
        foreach (var motion in content.GetComponentsInChildren<ThemeMotion>(true).ToList())
            if (motion.GetComponentsInChildren<Renderer>(true).Length == 0 && motion.GetComponentsInChildren<Light>(true).Length == 0)
                UnityEngine.Object.DestroyImmediate(motion.gameObject);
        Debug.Log($"[CityDreamGame] dropped {dropped} additive cards");
        // meshes, renderers, the point lights and the loops stay; nothing else (the bus's Animator goes: the entrance
        // below binds its own anchor)
        for (int pass = 0; pass < 4; pass++)
            foreach (var c in content.GetComponentsInChildren<Component>(true))
                if (!(c is Transform || c is MeshFilter || c is MeshRenderer || c is ThemeMotion ||
                      c is Light l && l.type != LightType.Directional))
                    UnityEngine.Object.DestroyImmediate(c);

        // the scene's sun: the map has no light of its own (user 2026-12-07), with the theme's own shadow bias (1 / 1)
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

    static void CheckSaved()
    {
        var check = EditorSceneManager.NewPreviewScene();
        try
        {
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), check);
            foreach (var w in ThemeStageKit.Validate(inst)) Debug.LogWarning("[CityDreamGame] saved: " + w);
            var stage = inst.GetComponent<ThemeStage>();
            if (!stage.Entrance) throw new InvalidOperationException("saved prefab lost its entrance");
            Debug.Log($"[CityDreamGame] saved prefab checked: entrance {stage.EntranceLength:0.00} s");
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
        public ThemeStageKit.ExportComposition composition;
    }

    static void WriteExportList(SortedSet<string> inputs)
    {
        var list = new ExportList { theme = Theme, inputs = inputs.ToList(),
                                    composition = ThemeStageKit.CompositionForExport(CityDreamBuilder.CompositionPath) };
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
        int tris = 0, verts = 0, renderers = 0, lights = root.GetComponentsInChildren<Light>(true).Length;
        foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
        {
            if (!mf.sharedMesh) continue;
            renderers++;
            verts += mf.sharedMesh.vertexCount;
            for (int s = 0; s < mf.sharedMesh.subMeshCount; s++) tris += (int)mf.sharedMesh.GetIndexCount(s) / 3;
        }
        Debug.Log($"[CityDreamGame] {renderers} renderers, {tris} triangles, {verts} vertices, {lights} lights, " +
                  $"{materials.Count} materials, {textures.Count} textures, {fbxMeshes.Count} meshes files");
    }

    // ------------------------------------------------------------------ captures
    // The iso composition's one shot: the game's map tool puts it into the map's placement, battle and result shots
    // (user 2026-12-11), so one set covers all three. Drawn with the game's render settings (GameMirror) at the shadow
    // distance the iso map gets (MapCameraSettings.shadowDistance: about 80 m for 21 x 12, 100 m for 29 x 12; the mirror's
    // 50 m would leave the whole visible floor without cast shadows). The mirror asset is changed in memory only.
    const float MapShadowDistance = 100f;

    public static void Capture()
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
            urp.shadowDistance = MapShadowDistance;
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
            Debug.Log($"[CityDreamGame] captures {stamp} (shadow distance {MapShadowDistance} m)");
        }
        finally
        {
            urp.shadowDistance = shadowDistance;
            EditorSceneManager.ClosePreviewScene(scene);
        }
    }
}
