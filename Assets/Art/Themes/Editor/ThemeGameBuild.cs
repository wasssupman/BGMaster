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

// The game build that carries the BGMaster scene over as it is (user 2026-12-12: "배경프로젝트에서 구현된 맵 그대로
// 게임쪽에서 임포트", "각 맵이 자체적인 쉐이더나 조명 ... 단, 게임 프로젝트에도 그게 그대로 적용되도록"; made shared from
// CityDreamGame the same day, user "ㄱㄱ 1,2 권장대로 진행해"). Nothing is dropped, converted or re-valued here: looks change
// in the scene. A theme's <Theme>Game.cs gives its paths and groups, then adds only what the game needs on top (MapTheme,
// the countdown entrance on anchors) and its captures. Example: CityDreamGame.
//  * meshes (from FBX), textures and materials copied into Game/ with stable GUIDs of their own;
//  * materials: every material as the scene has it, same shader, keywords, queue, passes and values; only its textures
//    move into Game/. A shader the game does not have (outside ThemeContent and the URP package) stops the export list;
//  * the scene's sun (its own shadow bias) and post (BGMaster's pipeline profile under the scene's Volume);
//  * kept components: transforms, mesh filters and renderers, ThemeMotion loops, the point and spot lights.
// One exception, until the screen outline goes to ThemeContent (reports/테마 내보내기 원칙 복원 개선안.md 4.3): a theme
// whose scene draws BGMaster's screen outline (HarborInkCamera, every theme made before 2026-12-12) sets HullInk, the
// Theme Cel outline the game draws instead. Themes made with ThemeSceneBuilder.Theme.HullInk draw that outline in the
// scene already and leave it null.
public sealed class ThemeGameBuild
{
    public readonly string Theme, Art, Game, Meshes, Textures, Mats, PrefabPath;
    public readonly SortedSet<string> Inputs;
    /// <summary>Optional: the game's Theme Cel outline for a scene drawn with the screen outline (see above).</summary>
    public Action<Material> HullInk;
    const string Shaders = "Assets/Art/Themes/ThemeContent/Shaders";
    readonly Dictionary<string, Dictionary<string, Mesh>> fbxMeshes = new();
    readonly Dictionary<Texture, Texture> textures = new();
    readonly Dictionary<Material, Material> materials = new();

    public ThemeGameBuild(string theme, string art, IEnumerable<string> inputs)
    {
        Theme = theme; Art = art; Game = art + "/Game";
        Meshes = Game + "/Meshes"; Textures = Game + "/Textures"; Mats = Game + "/Materials";
        PrefabPath = $"{Game}/{theme}.prefab";
        Inputs = new SortedSet<string>(inputs);
        foreach (var d in new[] { Meshes, Textures, Mats }) Directory.CreateDirectory(d);
    }

    // ------------------------------------------------------------------ files
    public static string StableGuid(string path)
    {
        using var md5 = MD5.Create();
        return string.Concat(md5.ComputeHash(Encoding.UTF8.GetBytes("BGMaster/" + path)).Select(b => b.ToString("x2")));
    }

    /// <summary>A source file copied into Game/ (only when its bytes differ) with the source's import settings and its own GUID.</summary>
    public string CopyIn(string src, string folder)
    {
        string dst = $"{folder}/{Path.GetFileName(src)}";
        Inputs.Add(src);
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

    public Mesh GameMesh(Mesh m)
    {
        string path = AssetDatabase.GetAssetPath(m);
        if (!path.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase)) return null;
        if (!fbxMeshes.TryGetValue(path, out var d))
        {
            string dst = CopyIn(path, Meshes);
            d = AssetDatabase.LoadAllAssetsAtPath(dst).OfType<Mesh>().ToDictionary(x => x.name);
            fbxMeshes[path] = d;
        }
        return d.TryGetValue(m.name, out var to) ? to : null;
    }

    public Texture GameTexture(Texture t)
    {
        if (!t) return null;
        if (textures.TryGetValue(t, out var to)) return to;
        string path = AssetDatabase.GetAssetPath(t);
        if (!path.StartsWith(Art + "/")) throw new InvalidOperationException("texture outside the theme: " + path);
        to = AssetDatabase.LoadAssetAtPath<Texture>(CopyIn(path, Textures));
        textures[t] = to;
        return to;
    }

    // ------------------------------------------------------------------ materials
    Material Mat(string name, Shader shader)
    {
        string path = $"{Mats}/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!m) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
        m.shader = shader;
        ThemeStageKit.OnlyShaderProperties(m);
        return m;
    }

    public Material GameMaterial(Material src)
    {
        if (materials.TryGetValue(src, out var m)) return m;
        var cel = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeCel.shader");
        if (!cel) throw new InvalidOperationException("ThemeContent shaders missing");
        Inputs.Add(AssetDatabase.GetAssetPath(src));
        if (src.shader == cel)
        {
            m = Mat(src.name, cel);
            m.CopyPropertiesFromMaterial(src);
            ThemeStageKit.OnlyShaderProperties(m);             // nothing the source kept from earlier shaders
            for (int i = 0; i < ShaderUtil.GetPropertyCount(cel); i++)
            {
                if (ShaderUtil.GetPropertyType(cel, i) != ShaderUtil.ShaderPropertyType.TexEnv) continue;
                string prop = ShaderUtil.GetPropertyName(cel, i);
                m.SetTexture(prop, GameTexture(src.GetTexture(prop)));
            }
            if (HullInk != null) HullInk(m);
            else m.SetShaderPassEnabled("SRPDefaultUnlit", src.GetShaderPassEnabled("SRPDefaultUnlit"));
        }
        else if (src.shader && src.shader.isSupported)
        {
            // everything else goes as the scene has it (CityDream: the URP Unlit glows, the additive cards): same shader,
            // keywords, queue, passes and values; only its textures move into Game/
            var shader = src.shader;
            m = Mat(src.name, shader);
            m.CopyPropertiesFromMaterial(src);
            ThemeStageKit.OnlyShaderProperties(m);
            m.shaderKeywords = src.shaderKeywords;
            m.renderQueue = src.renderQueue;
            for (int i = 0; i < shader.passCount; i++)
            {
                string tag = shader.FindPassTagValue(i, new ShaderTagId("LightMode")).name;
                if (!string.IsNullOrEmpty(tag)) m.SetShaderPassEnabled(tag, src.GetShaderPassEnabled(tag));
            }
            for (int i = 0; i < ShaderUtil.GetPropertyCount(shader); i++)
            {
                if (ShaderUtil.GetPropertyType(shader, i) != ShaderUtil.ShaderPropertyType.TexEnv) continue;
                string prop = ShaderUtil.GetPropertyName(shader, i);
                m.SetTexture(prop, GameTexture(src.GetTexture(prop)));
            }
            // the scene's override tags (RenderType) and switched-off passes (depth, shadow caster, motion vectors) as
            // they are: OnlyShaderProperties clears both and URP fills them only when a material is first created, so a
            // rebuild that relied on that dropped them (2026-12-12: the haze, steam and halo cards would have cast
            // shadows and written depth)
            var to = new SerializedObject(m);
            var from = new SerializedObject(src);
            to.CopyFromSerializedProperty(from.FindProperty("stringTagMap"));
            to.CopyFromSerializedProperty(from.FindProperty("disabledShaderPasses"));
            to.ApplyModifiedPropertiesWithoutUndo();
        }
        else throw new InvalidOperationException($"{src.name}: shader {src.shader?.name} is missing or unsupported");
        EditorUtility.SetDirty(m);
        AssetDatabase.SaveAssetIfDirty(m);
        materials[src] = m;
        return m;
    }

    // ------------------------------------------------------------------ the prefab root and the copied scene
    static string PathOf(Transform t) => t.parent ? PathOf(t.parent) + "/" + t.name : t.name;

    /// <summary>The prefab's root with MapTheme: the board (an iso theme: its pinned composition) and the floor height.</summary>
    public GameObject Root(UnityEngine.SceneManagement.Scene scene, int boardWidth, int boardHeight, float groundY)
    {
        fbxMeshes.Clear(); textures.Clear(); materials.Clear();
        var root = new GameObject(Theme);
        UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(root, scene);
        var theme = root.AddComponent<MapTheme>();
        var so = new SerializedObject(theme);
        so.FindProperty("themeKey").stringValue = Theme;
        so.FindProperty("boardWidth").intValue = boardWidth;
        so.FindProperty("boardHeight").intValue = boardHeight;
        so.FindProperty("compactBoardWidth").intValue = 0;
        so.FindProperty("groundY").floatValue = groundY;
        so.ApplyModifiedPropertiesWithoutUndo();
        return root;
    }

    /// <summary>
    /// The open scene's groups below `sourceRoot` copied under a new `contentName` child of `root`, placed at `offset`
    /// and `rotation`, with the scene's sun and post, the game's meshes and materials. Meshes, renderers, the point and
    /// spot lights and the ThemeMotion loops stay; every other component goes (an entrance binds its own anchors).
    /// </summary>
    public Transform CopyScene(GameObject root, string sourceRoot, IEnumerable<string> groups, string contentName,
                               Vector3 offset, Quaternion rotation)
    {
        var content = new GameObject(contentName).transform;
        content.SetParent(root.transform, false);
        content.localPosition = offset;
        content.localRotation = rotation;
        var srcRoot = GameObject.Find(sourceRoot) ?? throw new InvalidOperationException("missing " + sourceRoot);
        foreach (string name in groups)
        {
            var src = srcRoot.transform.Find(name) ?? throw new InvalidOperationException("missing group " + name);
            var copy = UnityEngine.Object.Instantiate(src.gameObject, content);
            copy.name = name;
        }
        for (int pass = 0; pass < 4; pass++)
            foreach (var c in content.GetComponentsInChildren<Component>(true))
                if (!(c is Transform || c is MeshFilter || c is MeshRenderer || c is ThemeMotion ||
                      c is Light l && l.type != LightType.Directional))
                    UnityEngine.Object.DestroyImmediate(c);

        // the scene's sun: the map has no light of its own (user 2026-12-07), with the scene's own shadow bias
        var sceneSun = RenderSettings.sun ? RenderSettings.sun
            : UnityEngine.Object.FindObjectsByType<Light>(FindObjectsSortMode.None).FirstOrDefault(x => x.type == LightType.Directional)
              ?? throw new InvalidOperationException("the source scene has no sun");
        var sun = ThemeStageKit.Sun(content, "Sun", sceneSun.transform.rotation, sceneSun.color, sceneSun.intensity, LightShadows.Soft);
        sun.shadowBias = sceneSun.shadowBias;
        sun.shadowNormalBias = sceneSun.shadowNormalBias;
        // the post the scene is drawn with: BGMaster's pipeline profile under the scene's Volume
        var sceneVolume = UnityEngine.Object.FindObjectsByType<Volume>(FindObjectsSortMode.None).FirstOrDefault(v => v.isGlobal)
                          ?? throw new InvalidOperationException("the source scene has no global Volume");
        Inputs.Add(AssetDatabase.GetAssetPath(sceneVolume.sharedProfile));
        ThemeStageKit.Post(content, "Post", $"{Game}/{Theme}Post.asset",
            p => ThemeStageKit.PostFrom(p, ThemeStageKit.AuthoringPipelinePost, sceneVolume.sharedProfile));

        var problems = new StringBuilder();
        foreach (var mf in content.GetComponentsInChildren<MeshFilter>(true))
        {
            var m = mf.sharedMesh;
            var to = m ? GameMesh(m) : null;
            if (to) mf.sharedMesh = to;
            else problems.AppendLine($"  no game mesh for {PathOf(mf.transform)} ({m?.name} from {AssetDatabase.GetAssetPath(m)})");
        }
        foreach (var mr in content.GetComponentsInChildren<MeshRenderer>(true))
        {
            var list = mr.sharedMaterials;
            for (int i = 0; i < list.Length; i++)
            {
                if (!list[i]) { problems.AppendLine($"  empty material slot on {PathOf(mr.transform)}"); continue; }
                list[i] = GameMaterial(list[i]);
            }
            mr.sharedMaterials = list;
            mr.receiveShadows = true;
            mr.sortingOrder = 0;
            mr.lightProbeUsage = LightProbeUsage.Off;
            mr.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
        if (problems.Length > 0) throw new InvalidOperationException("assembly problems:\n" + problems);
        return content;
    }

    // ------------------------------------------------------------------ saving and checks
    /// <summary>Validates, saves the prefab (a new theme gets its own prefab GUID) and checks the saved copy.</summary>
    public void Save(GameObject root, string gamePrefabGuid)
    {
        ThemeStageKit.FinishTimelines();
        foreach (var w in ThemeStageKit.Validate(root)) Debug.LogWarning($"[{Theme}Game] " + w);
        Stats(root);
        bool existed = File.Exists(PrefabPath);
        ThemeStageKit.SavePrefabStable(root, PrefabPath);
        if (!existed) KeepGamePrefabGuid(gamePrefabGuid);
        CheckSaved();
    }

    void CheckSaved()
    {
        var check = EditorSceneManager.NewPreviewScene();
        try
        {
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), check);
            foreach (var w in ThemeStageKit.Validate(inst)) Debug.LogWarning($"[{Theme}Game] saved: " + w);
            var stage = inst.GetComponent<ThemeStage>();
            if (!stage.Entrance) throw new InvalidOperationException("saved prefab lost its entrance");
            Debug.Log($"[{Theme}Game] saved prefab checked: entrance {stage.EntranceLength:0.00} s");
        }
        finally { EditorSceneManager.ClosePreviewScene(check); }
    }

    void KeepGamePrefabGuid(string guid)
    {
        string meta = PrefabPath + ".meta";
        string text = File.ReadAllText(meta);
        if (text.Contains("guid: " + guid)) return;
        File.WriteAllText(meta, Regex.Replace(text, @"^guid: \w+", "guid: " + guid, RegexOptions.Multiline));
        AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
    }

    void Stats(GameObject root)
    {
        int tris = 0, verts = 0, renderers = 0, lights = root.GetComponentsInChildren<Light>(true).Length;
        foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
        {
            if (!mf.sharedMesh) continue;
            renderers++;
            verts += mf.sharedMesh.vertexCount;
            for (int s = 0; s < mf.sharedMesh.subMeshCount; s++) tris += (int)mf.sharedMesh.GetIndexCount(s) / 3;
        }
        Debug.Log($"[{Theme}Game] {renderers} renderers, {tris} triangles, {verts} vertices, {lights} lights, " +
                  $"{materials.Count} materials, {textures.Count} textures, {fbxMeshes.Count} meshes files");
    }

    // ------------------------------------------------------------------ EXPORT.json
    [Serializable] class ExportFile { public string source, role, path; }
    [Serializable] class ExportList
    {
        public string theme; public List<ExportFile> files = new(); public List<string> platform = new();
        public List<string> inputs = new();
    }
    [Serializable] class IsoExportList
    {
        public string theme; public List<ExportFile> files = new(); public List<string> platform = new();
        public List<string> inputs = new();
        public ThemeStageKit.ExportComposition composition;
        public float shadowDistance;
    }

    /// <summary>
    /// Game/EXPORT.json: the prefab's files, the ThemeContent files it uses, the sources read, and for an iso theme its
    /// composition and its shadow distance (the scene camera's, ThemeStageKit.SceneShadowDistance()). export_game_theme.py
    /// copies both into THEME_MANIFEST.json, where the game's map tool takes them as the map's defaults (user 2026-12-12:
    /// the theme gives the approved defaults, the map tool may adjust them and shows where a map differs). A dependency
    /// outside Game/, ThemeContent and the URP package stops the build: the game would not have it.
    /// </summary>
    public void WriteExportList(string compositionPath = null, float shadowDistance = 0f)
    {
        if (compositionPath != null && !(shadowDistance > 0f))
            throw new InvalidOperationException($"{Theme}: an iso theme exports its scene camera's shadow distance (ThemeShadowDistance)");
        var files = new List<ExportFile>();
        var platform = new List<string>();
        foreach (var dep in AssetDatabase.GetDependencies(PrefabPath, true).OrderBy(p => p))
        {
            if (dep == PrefabPath) files.Add(new ExportFile { source = dep, role = "prefab", path = Theme + ".prefab" });
            else if (dep.StartsWith("Assets/Art/Themes/ThemeContent/")) platform.Add(dep);
            else if (dep.StartsWith(Game + "/")) files.Add(new ExportFile { source = dep, role = "art", path = dep.Substring(Game.Length + 1) });
            else if (dep.StartsWith("Packages/")) continue;
            else throw new InvalidOperationException("the game theme depends on a file outside its game set: " + dep);
        }
        string json = compositionPath == null
            ? JsonUtility.ToJson(new ExportList { theme = Theme, files = files, platform = platform, inputs = Inputs.ToList() }, true)
            : JsonUtility.ToJson(new IsoExportList { theme = Theme, files = files, platform = platform, inputs = Inputs.ToList(),
                                                     composition = ThemeStageKit.CompositionForExport(compositionPath),
                                                     shadowDistance = shadowDistance }, true);
        File.WriteAllText($"{Game}/EXPORT.json", json);
        AssetDatabase.ImportAsset($"{Game}/EXPORT.json");
    }
}
