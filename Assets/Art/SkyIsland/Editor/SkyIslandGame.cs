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

// SkyIsland as the game's map theme (docs/theme-staging.md): BGMaster builds the finished dreamsquad theme prefab, and
// the game imports it as it is. Everything the game needs is built here:
//  * mobile meshes (ArtSource/SkyIsland/Export/Mobile, from Source/sky_mobile.py) copied to Game/Meshes with their own
//    stable GUIDs; the ground plants merged into one mesh; a sky backdrop fitted to
//    the map's battle shot and a cloud floor for the top-down shots;
//  * materials on the shared shaders (ThemeContent/Shaders: Theme Cel, Theme Unlit) with the SkyIsland look values;
//  * the scene's light and post in the prefab, as the BGMaster scene has them: the key (hard shadows), the rim, the
//    glow cores' point lights, and a Volume with BGMaster's pipeline post under the scene's (the map has no light or
//    post of its own; user 2026-12-07);
//  * the prefab: MapTheme (21 x 12, ground -0.19), the island turned onto the board (cell (0,0) at the origin, X+ right,
//    Z+ up the screen), ThemeStage with the countdown entrance (the stone bridge flies in), saved in the end pose;
//  * ThemeContentRules on the instance, captures through the map's camera shots, and Game/EXPORT.json (what goes where
//    in the game).
// Batch: Unity -batchmode -projectPath . -executeMethod SkyIslandGame.BuildFromCommandLine
public static class SkyIslandGame
{
    const string Art = "Assets/Art/SkyIsland";
    const string Game = Art + "/Game";
    const string Meshes = Game + "/Meshes";
    const string Mats = Game + "/Materials";
    const string PrefabPath = Game + "/SkyIsland.prefab";
    const string TimelinePath = Game + "/SkyIslandEntrance.playable";
    const string Shaders = "Assets/Art/Themes/ThemeContent/Shaders";
    const string MobileDir = "ArtSource/SkyIsland/Export/Mobile";
    const string Renders = "ArtSource/SkyIsland/Renders";
    // the game's existing prefab GUID (dreamsquad Themes/SkyIsland/SkyIsland.prefab): kept, so its Addressables entry holds
    const string GamePrefabGuid = "044479b5e79484da087ccbce8b704495";
    const float GroundY = -.19f;
    // The shots this theme's staging and sky were authored against: map_005's camera when the theme was approved
    // (2026-12-03, base 85827adf). The game owns the live map camera (user decision 2026-12-03: cameras are adjusted
    // in the game only), so rebuilding this theme for any other reason does not follow later camera changes.
    static readonly ThemeStageKit.Shot[] Shots =
    {
        new("placement", 90f, 25f, 0f, .94f, .62f, .54f),
        new("battle", 55f, 22f, 24f, .96f, .64f, .54f, new Vector3(0f, -.34004748f, -.48199198f), new Vector3(-.00000012460447f, 0f, 0f)),
        new("result", 90f, 24f, 0f, .96f, .64f, .54f),
    };
    static readonly Vector3 BoardCenter = new(10f, 0f, 5.5f);
    static readonly string[] Originals = { "SM_SI_SculptureA_Ring", "SM_SI_SculptureB_Cradle" };   // not trimmed (cel bands)
    static readonly HashSet<string> Plants = new() { "SM_SI_GrassTuft", "SM_SI_GrassTuft_Tall", "SM_SI_Fern", "SM_SI_Flowers", "SM_SI_FallenLeaves" };
    static readonly HashSet<string> NoShadow = new() { "SM_SI_GlowOrb", "SM_SI_GlowSeed", "SM_SI_GrassTuft", "SM_SI_GrassTuft_Tall",
                                                      "SM_SI_Fern", "SM_SI_Flowers", "SM_SI_FallenLeaves" };

    [MenuItem("BGMaster/SkyIsland/Build Game Theme")]
    public static void BuildMenu() => Build(true);

    public static void BuildFromCommandLine()
    {
        try { Build(!Environment.GetCommandLineArgs().Contains("-noCaptures")); EditorApplication.Exit(0); }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }

    public static void Build(bool captures)
    {
        Directory.CreateDirectory(Meshes);
        Directory.CreateDirectory(Mats);
        ImportMeshes();
        var mats = Materials();
        // materials this build no longer makes (the Far variants of the 2D-renderer ground shadows)
        var made = new HashSet<string>(mats.Values.Select(AssetDatabase.GetAssetPath));
        foreach (var guid in AssetDatabase.FindAssets("t:Material", new[] { Mats }))
        {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            if (!made.Contains(path)) AssetDatabase.DeleteAsset(path);
        }
        var scene = EditorSceneManager.NewPreviewScene();
        try
        {
            var root = Assemble(scene, mats);
            Entrance(root);
            ThemeStageKit.FinishTimelines();
            foreach (var w in ThemeStageKit.Validate(root)) Debug.LogWarning("[SkyIslandGame] " + w);
            Stats(root);
            ThemeStageKit.SavePrefabStable(root, PrefabPath);   // same objects keep their IDs: an unchanged build saves the same bytes
            KeepGamePrefabGuid();
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
        WriteExportList();
        if (captures) Capture();
        Debug.Log("[SkyIslandGame] built " + PrefabPath);
    }

    // ------------------------------------------------------------------ meshes
    // a GUID that stays the same for the same game file across rebuilds
    static string StableGuid(string path)
    {
        using var md5 = MD5.Create();
        return string.Concat(md5.ComputeHash(Encoding.UTF8.GetBytes("BGMaster/" + path)).Select(b => b.ToString("x2")));
    }

    // Blender's FBX bytes differ on every export (object IDs from Python hashes), so a mesh is copied into Game/ only
    // when its content changed: sky_mobile.py writes a content signature per mesh (names, materials, vertices,
    // normals, uvs, colours, faces); Game/.mesh_signatures.json keeps the signature of each copy made.
    const string Ledger = Game + "/.mesh_signatures.json";
    [Serializable] class Signature { public string name, signature; }
    [Serializable] class Signatures { public List<Signature> meshes = new(); }

    static void ImportMeshes()
    {
        if (!Directory.Exists(MobileDir)) throw new DirectoryNotFoundException(MobileDir + " (run Source/sky_mobile.py first)");
        var fresh = JsonUtility.FromJson<Signatures>(File.ReadAllText($"{MobileDir}/signatures.json")).meshes.ToDictionary(m => m.name, m => m.signature);
        var kept = File.Exists(Ledger) ? JsonUtility.FromJson<Signatures>(File.ReadAllText(Ledger)).meshes.ToDictionary(m => m.name, m => m.signature)
                                       : new Dictionary<string, string>();
        foreach (var src in Directory.GetFiles(MobileDir, "*.fbx").OrderBy(p => p, StringComparer.Ordinal))
        {
            string name = Path.GetFileNameWithoutExtension(src);
            string from = Originals.Contains(name) ? $"{Art}/Props/{name}.fbx" : src;
            string dst = $"{Meshes}/{name}.fbx";
            string sig = Originals.Contains(name) ? Sha(from) : fresh.TryGetValue(name, out var s) ? s : Sha(from);
            if (!File.Exists(dst)) File.Copy(from, dst, true);
            else if (!kept.ContainsKey(name)) { }                       // first run with a ledger: the copy in place is current
            else if (kept[name] != sig) File.Copy(from, dst, true);     // the mesh changed
            kept[name] = sig;
            if (!File.Exists(dst + ".meta"))
            {
                // the BGMaster import settings (normals imported, file scale, no axis bake), own GUID, no material remaps
                string meta = File.ReadAllText($"{Art}/Props/{name}.fbx.meta");
                meta = Regex.Replace(meta, @"^guid: \w+", "guid: " + StableGuid(dst), RegexOptions.Multiline);
                meta = Regex.Replace(meta, @"  externalObjects:\n(  - .*\n|      .*\n|    .*\n)+", "  externalObjects: {}\n");
                File.WriteAllText(dst + ".meta", meta);
            }
        }
        var ledger = new Signatures { meshes = kept.OrderBy(k => k.Key, StringComparer.Ordinal).Select(k => new Signature { name = k.Key, signature = k.Value }).ToList() };
        File.WriteAllText(Ledger, JsonUtility.ToJson(ledger, true));
        AssetDatabase.Refresh();
    }

    static string Sha(string path)
    {
        using var sha = SHA256.Create();
        return string.Concat(sha.ComputeHash(File.ReadAllBytes(path)).Select(b => b.ToString("x2")));
    }

    // ------------------------------------------------------------------ materials
    static readonly Dictionary<string, string> Tex = new()
    {
        ["Ground"] = "Ground", ["Cliff"] = "Cliff", ["GrassTile"] = "Grass", ["Stone"] = "Stone", ["Bark"] = "Bark", ["Foliage"] = "Foliage",
        ["PropSide"] = "PropSide", ["PropTop"] = "PropTop", ["SculptureA_Ring"] = "SculptureA_Ring", ["SculptureB_Cradle"] = "SculptureB_Cradle",
        ["OldTreeBark"] = "OldTreeBark", ["Tree_SmallBark"] = "Tree_SmallBark", ["Tree_RedBark"] = "Tree_RedBark",
    };
    // variants: "" cel, Bob (floating rocks), Slab (bridge slabs: bob once the entrance settled)
    static readonly Dictionary<string, string[]> Variants = new()
    {
        ["Cliff"] = new[] { "", "Bob" }, ["GrassTile"] = new[] { "", "Bob" }, ["Foliage"] = new[] { "", "Bob" },
        ["PropSide"] = new[] { "", "Slab" }, ["PropTop"] = new[] { "", "Slab" },
    };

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
        var result = new Dictionary<string, Material>();
        foreach (var kv in Tex)
        {
            var variants = Variants.TryGetValue(kv.Key, out var v) ? v : new[] { "" };
            foreach (var variant in variants)
            {
                string name = "M_SI_" + kv.Key + (variant == "" ? "" : "_" + variant);
                var m = Mat(name, cel);
                m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Art}/Textures/T_SI_{kv.Value}.png"));
                // SkyIslandBuilder.Theme (polish 1); the light and the contrast come from the prefab's sun and Volume
                m.SetColor("_Shade", new Color(.52f, .50f, .78f));
                m.SetColor("_Mid", new Color(.68f, .64f, .74f));
                m.SetColor("_Sun", Color.white);
                m.SetColor("_ShadeFloor", new Color(.10f, .08f, .19f));
                m.SetColor("_Rim", new Color(.11f, .08f, .05f));
                m.SetVector("_Bands", new Vector4(.08f, .30f, .40f, .62f));
                m.SetFloat("_KeyResponse", 1f);
                m.SetVector("_Wind", new Vector4(-.94f, -.34f, 0f, 0f));
                m.SetFloat("_PaletteCells", 0f);
                m.SetFloat("_FacetMode", 0f);
                m.SetFloat("_Water", 0f); m.DisableKeyword("_WATER_GLINT");
                m.SetFloat("_Glass", 0f); m.DisableKeyword("_GLASS_STRIPES");
                m.SetColor("_InkColor", new Color(.12f, .10f, .22f));
                m.SetFloat("_Saturation", kv.Key == "PropTop" ? .85f : 1f);
                bool leaves = kv.Key == "Foliage";
                m.SetFloat("_SwayAmount", leaves ? .10f : 0f);
                m.SetFloat("_FlutterAmount", leaves ? .05f : 0f);
                m.SetFloat("_InkWidth", leaves ? 0f : 2.6f);
                m.SetShaderPassEnabled("SRPDefaultUnlit", !leaves);
                m.SetVector("_Bob", variant == "Bob" ? new Vector4(.3f, 6.5f, 0, 0) : variant == "Slab" ? new Vector4(.05f, 3.4f, 0, 0) : new Vector4(0, 6, 0, 0));
                m.SetFloat("_LoopAfterEntrance", variant == "Slab" ? 1f : 0f);
                EditorUtility.SetDirty(m);
                AssetDatabase.SaveAssetIfDirty(m);
                result[name] = m;
            }
        }
        var glow = Mat("M_SI_Glow", unlit);
        glow.SetColor("_BaseColor", new Color(.45f, 1f, .92f) * 1.25f);
        glow.SetVector("_Pulse", new Vector4(.08f, 2.8f, .15f, 0));
        glow.SetFloat("_LoopAfterEntrance", 1f);   // the glow cores wake once the entrance has settled
        var sky = Mat("M_SI_SkyBackdrop", unlit);
        sky.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Art}/Textures/T_SI_SkyBackdrop.png"));
        sky.SetColor("_BaseColor", new Color(.94f, .94f, .94f));
        var floor = Mat("M_SI_CloudFloor", unlit);
        floor.SetTexture("_BaseMap", null);
        floor.SetColor("_BaseColor", new Color(.5273f, .713f, .9309f));   // the painting's lower sky, as the backdrop shows it
        foreach (var m in new[] { glow, sky, floor }) { EditorUtility.SetDirty(m); AssetDatabase.SaveAssetIfDirty(m); result[m.name] = m; }
        return result;
    }

    // ------------------------------------------------------------------ assembly
    [Serializable] class Placement { public string name, prefab, zone; public float[] position; public float yaw, scale = 1f; }
    [Serializable] class Layout { public Placement[] props; }

    static Mesh SaveMesh(Mesh mesh)
    {
        string path = $"{Meshes}/{mesh.name}.asset";
        var old = AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if (old) { EditorUtility.CopySerialized(mesh, old); AssetDatabase.SaveAssetIfDirty(old); return old; }
        AssetDatabase.CreateAsset(mesh, path);
        AssetDatabase.SaveAssetIfDirty(mesh);
        return mesh;
    }

    static void Setup(GameObject go, Dictionary<string, Material> mats, string variant, bool cast)
    {
        foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
        {
            var list = r.sharedMaterials;
            for (int k = 0; k < list.Length; k++)
            {
                if (list[k] == null) continue;
                string baseName = list[k].name;
                string want = variant == "" ? baseName : baseName + "_" + variant;
                if (mats.TryGetValue(want, out var m)) list[k] = m;
                else if (mats.TryGetValue(baseName, out var b)) list[k] = b;
                else throw new InvalidOperationException($"no game material for '{baseName}' on {go.name}");
            }
            r.sharedMaterials = list;
            r.shadowCastingMode = cast ? ShadowCastingMode.On : ShadowCastingMode.Off;
            r.receiveShadows = true;
            r.sortingOrder = 0;
            r.lightProbeUsage = LightProbeUsage.Off;
            r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
    }

    static GameObject Assemble(UnityEngine.SceneManagement.Scene scene, Dictionary<string, Material> mats)
    {
        var root = new GameObject("SkyIsland");
        UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(root, scene);
        var theme = root.AddComponent<MapTheme>();
        var so = new SerializedObject(theme);
        so.FindProperty("themeKey").stringValue = "SkyIsland";
        so.FindProperty("boardWidth").intValue = 21;
        so.FindProperty("boardHeight").intValue = 12;
        so.FindProperty("compactBoardWidth").intValue = 0;
        so.FindProperty("groundY").floatValue = GroundY;
        so.ApplyModifiedPropertiesWithoutUndo();

        // BGMaster's frame (arena centred on the origin, camera on +z looking to -z) turned 180 deg onto the board centre
        var world = new GameObject("Sky Island (BGMaster SkyIsland)").transform;
        world.SetParent(root.transform, false);
        world.localPosition = BoardCenter + Vector3.up * GroundY;
        world.localRotation = Quaternion.Euler(0, 180, 0);
        // the scene's lights and post (ThemeSceneBuilder: key, rim, Volume; SkyIslandBuilder sets the key's shadows hard)
        var t = SkyIslandBuilder.Theme;
        ThemeStageKit.Sun(world, t.KeyLightName, Quaternion.LookRotation(t.KeyDirection.normalized, Vector3.up), t.KeyColor, t.KeyIntensity, LightShadows.Hard);
        if (t.Rim)
            ThemeStageKit.Sun(world, "Rim Light", Quaternion.LookRotation(t.RimDirection.normalized, Vector3.up), t.RimColor, t.RimIntensity, LightShadows.None);
        var sceneVolume = AssetDatabase.LoadAssetAtPath<VolumeProfile>($"{Art}/{t.VolumeAsset}.asset")
                          ?? throw new InvalidOperationException("missing the scene's volume profile " + t.VolumeAsset);
        ThemeStageKit.Post(world, t.PostName, $"{Game}/SkyIslandPost.asset", p =>
        {
            ThemeStageKit.PostFrom(p, ThemeStageKit.AuthoringPipelinePost, sceneVolume);
            // no tonemapping in the game (user 2026-12-07 "skyisland는 좀 조정해봐"): BGMaster's neutral curve took the
            // plaza from saturation .41 to .30 and value .81 to .74 against the look approved in the game
            (p.TryGet(out Tonemapping tm) ? tm : p.Add<Tonemapping>()).mode.Override(TonemappingMode.None);
        });
        var groups = new Dictionary<string, Transform>();
        Transform Group(string z)
        {
            if (!groups.TryGetValue(z, out var g)) { g = new GameObject(z).transform; g.SetParent(world, false); groups[z] = g; }
            return g;
        }

        var layout = JsonUtility.FromJson<Layout>(File.ReadAllText($"{Art}/SkyIslandLayout.json"));
        var plantParts = new List<CombineInstance>();
        foreach (var e in layout.props)
        {
            if (e.prefab == "SM_SI_SkyBackdrop") continue;   // replaced by a backdrop fitted to the map's shots
            var model = AssetDatabase.LoadAssetAtPath<GameObject>($"{Meshes}/{e.prefab}.fbx")
                        ?? throw new InvalidOperationException("missing game mesh " + e.prefab);
            var pos = new Vector3(e.position[0], e.position[1], e.position[2]);
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(model, scene);
            inst.transform.SetParent(Group(e.zone), false);
            inst.name = e.name;
            inst.transform.localPosition = pos;
            inst.transform.localRotation = Quaternion.Euler(0, e.yaw, 0);
            inst.transform.localScale = Vector3.one * e.scale;
            bool rock = e.name.StartsWith("SKY_FloatRock_");
            bool slab = e.name.StartsWith("HERO_BridgeSlab_");
            string variant = rock ? "Bob" : slab ? "Slab" : "";
            Setup(inst, mats, variant, !NoShadow.Contains(e.prefab));   // cast as in the BGMaster scene (SkyIslandBuilder.Theme.NoShadow)
            if (Plants.Contains(e.prefab))
            {
                foreach (var mf in inst.GetComponentsInChildren<MeshFilter>(true))
                    plantParts.Add(new CombineInstance { mesh = mf.sharedMesh, subMeshIndex = 0, transform = world.worldToLocalMatrix * mf.transform.localToWorldMatrix });
                UnityEngine.Object.DestroyImmediate(inst);
            }
        }
        var merged = new Mesh { name = "SM_SI_Plants_Merged", indexFormat = IndexFormat.UInt32 };
        merged.CombineMeshes(plantParts.ToArray(), true, true);
        merged.RecalculateBounds();
        var plants = new GameObject("Plants (merged: grass tufts, ferns, flowers, fallen leaves)", typeof(MeshFilter), typeof(MeshRenderer));
        plants.transform.SetParent(Group("Dressing"), false);
        plants.GetComponent<MeshFilter>().sharedMesh = SaveMesh(merged);
        plants.GetComponent<MeshRenderer>().sharedMaterial = mats["M_SI_Foliage"];
        Setup(plants, mats, "", false);
        Sky(root, mats);
        // the glow cores' point lights, as in the scene (SkyIslandBuilder.GlowLights; the pulse is the material's)
        foreach (var (orb, range, intensity) in SkyIslandBuilder.GlowLightSpecs)
        {
            var at = world.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == orb)
                     ?? throw new InvalidOperationException("missing glow core " + orb);
            var go = new GameObject("Glow light");
            go.transform.SetParent(at, false);
            var light = go.AddComponent<Light>();
            light.type = LightType.Point;
            light.color = SkyIslandBuilder.GlowColor;
            light.range = range;
            light.intensity = intensity;
            light.shadows = LightShadows.None;
        }
        return root;
    }

    // a painted backdrop square to the battle shot (4:3 .. 21:9) and a cloud floor far below for the top-down shots
    static void Sky(GameObject root, Dictionary<string, Material> mats)
    {
        var battle = Shots.First(s => s.Name == "battle");
        var refFrame = ThemeStageKit.FrameBoard(21, 12, 16f / 9f, battle);
        Vector3 fwd = refFrame.Rotation * Vector3.forward, right = refFrame.Rotation * Vector3.right, up = refFrame.Rotation * Vector3.up;
        Vector3 center = refFrame.Position + fwd * 150f;
        float umin = 1e9f, umax = -1e9f, vmin = 1e9f, vmax = -1e9f;
        foreach (float a in new[] { 4f / 3f, 16f / 10f, 16f / 9f, 2f, 21f / 9f })
        {
            var f = ThemeStageKit.FrameBoard(21, 12, a, battle);
            float ty = Mathf.Tan(f.Fov * .5f * Mathf.Deg2Rad), tx = ty * a;
            for (int sx = -1; sx <= 1; sx += 2)
            for (int sy = -1; sy <= 1; sy += 2)
            {
                Vector3 d = f.Rotation * new Vector3(sx * tx, sy * ty, 1f).normalized;
                float t = Vector3.Dot(center - f.Position, fwd) / Vector3.Dot(d, fwd);
                Vector3 hit = f.Position + d * t - center;
                float u = Vector3.Dot(hit, right), v = Vector3.Dot(hit, up);
                umin = Mathf.Min(umin, u); umax = Mathf.Max(umax, u); vmin = Mathf.Min(vmin, v); vmax = Mathf.Max(vmax, v);
            }
        }
        float pu = (umax - umin) * .08f, pv = (vmax - vmin) * .08f;
        umin -= pu; umax += pu; vmin -= pv; vmax += pv;
        float vBottom = 1f - (vmax - vmin) / ((umax - umin) / (2048f / 1152f));
        var bd = new Mesh { name = "SM_SI_SkyBackdrop_Map" };
        bd.SetVertices(new List<Vector3> { center + right * umin + up * vmin, center + right * umax + up * vmin, center + right * umin + up * vmax, center + right * umax + up * vmax });
        bd.SetUVs(0, new List<Vector2> { new(0, vBottom), new(1, vBottom), new(0, 1), new(1, 1) });
        bd.SetTriangles(new[] { 0, 2, 1, 1, 2, 3 }, 0);
        bd.RecalculateNormals(); bd.RecalculateBounds();
        var floor = new Mesh { name = "SM_SI_CloudFloor_Map" };
        float h = -160f, s2 = 900f;
        floor.SetVertices(new List<Vector3> { new(10 - s2, h, 5.5f - s2), new(10 + s2, h, 5.5f - s2), new(10 - s2, h, 5.5f + s2), new(10 + s2, h, 5.5f + s2) });
        floor.SetUVs(0, new List<Vector2> { Vector2.zero, Vector2.right, Vector2.up, Vector2.one });
        floor.SetTriangles(new[] { 0, 2, 1, 1, 2, 3 }, 0);
        floor.RecalculateNormals(); floor.RecalculateBounds();
        var group = new GameObject("Sky backdrop (map cameras)").transform;
        group.SetParent(root.transform, false);
        foreach (var (mesh, mat) in new[] { (bd, "M_SI_SkyBackdrop"), (floor, "M_SI_CloudFloor") })
        {
            var go = new GameObject(mesh.name.Replace("_Map", ""), typeof(MeshFilter), typeof(MeshRenderer));
            go.transform.SetParent(group, false);
            go.GetComponent<MeshFilter>().sharedMesh = SaveMesh(mesh);
            go.GetComponent<MeshRenderer>().sharedMaterial = mats[mat];
            Setup(go, mats, "", false);
        }
    }

    // ------------------------------------------------------------------ the countdown entrance
    // The game's shots frame the board tightly, so the island's countdown happens where both countdown shots (placement
    // 90 deg, battle 55 deg) see it and never over the board the players place on (user 2026-12-03: "알아서넣어"):
    //  * the old stones around the plaza come down from the sky one after another around the board, land with a small
    //    bounce and settle (their shadow on the ground marks the landing spot as they come down);
    //  * the stone bridge assembles as before (SkyIslandEntrance): six slabs fly in from off screen and settle; only the
    //    landing is in frame now. Their bob (shader, _LoopAfterEntrance) starts once the entrance has settled;
    //  * the sculptures' glow cores start pulsing once it has settled.
    // The end pose is the saved theme.
    public const float Length = 5f;
    const float DropHeight = 7f, DropTime = .55f, StonesFrom = .25f, StonesOver = 2.9f;
    static readonly string[] StoneKinds = { "SM_SI_Block_", "SM_SI_Boulder_", "SM_SI_Post_" };
    const int Slabs = 6;
    static float T0(int i) => .2f + .55f * i;
    static float Ta(int i) => T0(i) + 1.1f;
    static float Ts(int i) => Ta(i) + .3f;

    static void Entrance(GameObject root)
    {
        var director = ThemeStageKit.Entrance(root, TimelinePath, Length);
        var all = root.GetComponentsInChildren<Transform>(true);
        for (int i = 0; i < Slabs; i++)
        {
            var slab = all.First(t => t.name == $"HERO_BridgeSlab_{i}");
            ThemeStageKit.Anchor(slab, $"Bridge slab {i} rest");
            var e = slab.localEulerAngles;
            float t0 = T0(i), ta = Ta(i), ts = Ts(i);
            var from = new Vector3(13f + 1.2f * i, -5.5f, 1.5f);   // the world's frame: +x is off screen left, below the rim
            var clip = ThemeStageKit.Track(director, slab, $"Slab {i} flies in", $"SkyIsland Entrance / Slab {i}");
            ThemeStageKit.Curve(clip, "m_LocalPosition.x", new Keyframe(0f, from.x), new Keyframe(t0, from.x, 0f, -14f), new Keyframe(ta, 0f, 0f, 0f), new Keyframe(Length, 0f));
            ThemeStageKit.Curve(clip, "m_LocalPosition.y", new Keyframe(0f, from.y), new Keyframe(t0, from.y, 0f, 9f), new Keyframe(ta - .3f, .35f, 0f, 0f),
                new Keyframe(ta, -.12f, 0f, 0f), new Keyframe(ts, 0f, 0f, 0f), new Keyframe(Length, 0f));
            ThemeStageKit.Curve(clip, "m_LocalPosition.z", new Keyframe(0f, from.z), new Keyframe(t0, from.z), new Keyframe(ta, 0f, 0f, 0f), new Keyframe(Length, 0f));
            ThemeStageKit.Curve(clip, "localEulerAnglesRaw.x", new Keyframe(0f, e.x + 35f), new Keyframe(t0, e.x + 35f), new Keyframe(ta - .15f, e.x, 0f, 0f), new Keyframe(Length, e.x));
            ThemeStageKit.Curve(clip, "localEulerAnglesRaw.y", new Keyframe(0f, e.y + 90f), new Keyframe(t0, e.y + 90f), new Keyframe(ta - .15f, e.y, 0f, 0f), new Keyframe(Length, e.y));
            ThemeStageKit.Curve(clip, "localEulerAnglesRaw.z", new Keyframe(0f, e.z - 28f), new Keyframe(t0, e.z - 28f), new Keyframe(ta - .15f, e.z, 0f, 0f), new Keyframe(Length, e.z));
        }
        // the stones both countdown shots see at 16:9, in a wave around the board from the near left corner
        var frames = new[] { 16f / 9f }.SelectMany(a => new[] { "placement", "battle" }
            .Select(n => (a, f: ThemeStageKit.FrameBoard(21, 12, a, Shots.First(s => s.Name == n))))).ToArray();
        var stones = all.Where(t => t.parent != null && t.parent.name != "" && PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)
                                    && StoneKinds.Any(k => PrefabUtility.GetCorrespondingObjectFromSource(t.gameObject)?.name.StartsWith(k) == true))
                        .Where(t => frames.All(x => ThemeStageKit.InView(x.f, x.a, root.transform.InverseTransformPoint(t.position), .03f)))
                        .OrderBy(t =>
                        {
                            var q = root.transform.InverseTransformPoint(t.position) - BoardCenter;
                            return Mathf.Repeat(Mathf.Atan2(-q.x, -q.z) * Mathf.Rad2Deg - 45f, 360f);   // clockwise from the near left
                        }).ToList();
        for (int k = 0; k < stones.Count; k++)
        {
            var stone = stones[k];
            var p = stone.localPosition;
            var up = stone.parent.InverseTransformDirection(Vector3.up) * DropHeight;
            float t0 = StonesFrom + StonesOver * k / Mathf.Max(1, stones.Count - 1), t1 = t0 + DropTime;
            var clip = ThemeStageKit.Track(director, stone, $"Stone {stone.name} lands", $"SkyIsland Entrance / Stone {stone.name}");
            foreach (var (axis, i) in new[] { ("x", 0), ("y", 1), ("z", 2) })
            {
                float rest = p[i], high = p[i] + up[i], bounce = p[i] + up[i] / DropHeight * .18f;
                ThemeStageKit.Curve(clip, "m_LocalPosition." + axis,
                    new Keyframe(0f, high), new Keyframe(t0, high, 0f, 0f),                 // waits above the frame
                    new Keyframe(t1, rest, (rest - high) / DropTime * 2f, 0f),               // falls, accelerating
                    new Keyframe(t1 + .14f, bounce, 0f, 0f), new Keyframe(t1 + .3f, rest, 0f, 0f), new Keyframe(Length, rest));
            }
            // the track writes the whole transform: keep the saved turn (a position-only clip would reset it)
            var e = stone.localEulerAngles;
            foreach (var (axis, i) in new[] { ("x", 0), ("y", 1), ("z", 2) })
                ThemeStageKit.Curve(clip, "localEulerAnglesRaw." + axis, new Keyframe(0f, e[i]), new Keyframe(Length, e[i]));
        }
        Debug.Log($"[SkyIslandGame] entrance: {stones.Count} stones land, {Slabs} bridge slabs");
        EditorUtility.SetDirty(director.playableAsset);
        AssetDatabase.SaveAssetIfDirty(director.playableAsset);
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

    // what the game takes, by role: "art" files keep their path below the theme's art folder, "prefab" is the theme
    // prefab. Where those live in the game is set once in Tools/ThemeExport/game_layout.json (export_game_theme.py),
    // not here, so a change of the game's folder layout touches one file.
    static void WriteExportList()
    {
        var list = new ExportList { theme = "SkyIsland" };
        foreach (var dep in AssetDatabase.GetDependencies(PrefabPath, true).OrderBy(p => p))
        {
            if (dep == PrefabPath) list.files.Add(new ExportFile { source = dep, role = "prefab", path = "SkyIsland.prefab" });
            else if (dep.StartsWith("Assets/Art/Themes/ThemeContent/")) list.platform.Add(dep);
            else if (dep.StartsWith(Game + "/")) list.files.Add(new ExportFile { source = dep, role = "art", path = dep.Substring(Game.Length + 1) });
            else if (dep.StartsWith(Art + "/Textures/")) list.files.Add(new ExportFile { source = dep, role = "art", path = "Textures/" + Path.GetFileName(dep) });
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
        Debug.Log($"[SkyIslandGame] {renderers} renderers, {tris} triangles");
    }

    // ------------------------------------------------------------------ captures through the map's shots
    public static void Capture()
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
            foreach (var shot in Shots)
                foreach (var (aspect, w) in new[] { ("4x3", 1440), ("16x9", 1920), ("21x9", 2520) })
                {
                    ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(21, 12, w / 1080f, shot));
                    ThemeStageKit.Render(cam, $"{Renders}/game_{shot.Name}_{aspect}_{stamp}.png", w, 1080, magenta);
                }
            foreach (var shotName in new[] { "placement", "battle" })
            {
                var shot = Shots.First(s => s.Name == shotName);
                ThemeStageKit.Apply(cam, ThemeStageKit.FrameBoard(21, 12, 16f / 9f, shot));
                foreach (double t in new[] { 0.0, 1.2, 2.4, 3.6, 5.0 })
                {
                    stage.PoseEntrance(t);
                    ThemeStageKit.Render(cam, $"{Renders}/game_entrance_{shotName}_{t:0.0}s_{stamp}.png", 1920, 1080, magenta);
                }
                stage.Entrance.Stop();
            }
            Debug.Log("[SkyIslandGame] captures " + stamp);
        }
        finally { EditorSceneManager.ClosePreviewScene(scene); }
    }
}
