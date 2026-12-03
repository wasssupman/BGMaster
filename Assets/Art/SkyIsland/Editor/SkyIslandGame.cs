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

// SkyIsland as the game's map theme (docs/theme-staging.md): BGMaster builds the finished dreamsquad theme prefab, and
// the game imports it as it is. Everything the game needs is built here:
//  * mobile meshes (ArtSource/SkyIsland/Export/Mobile, from Source/sky_mobile.py) copied to Game/Meshes with their own
//    stable GUIDs; the ground split from its cliff; the ground plants merged into one mesh; a sky backdrop fitted to
//    the map's battle shot and a cloud floor for the top-down shots;
//  * materials on the shared 2D shaders (ThemeContent/Shaders) with the SkyIsland look values;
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
    // the map that shows this theme (map_005): its camera shots fit the sky and pick the entrance's visible stones
    static ThemeStageKit.Shot[] Shots => ThemeStageKit.MapShots["map_005"];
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
    // variants: "" cel, Far (out of the ground shadows), FarBob (floating rocks), Slab (bridge slabs: bob once the entrance settled)
    static readonly Dictionary<string, string[]> Variants = new()
    {
        ["Cliff"] = new[] { "", "Far", "FarBob" }, ["GrassTile"] = new[] { "", "Far", "FarBob" }, ["Foliage"] = new[] { "", "Far", "FarBob" },
        ["Tree_SmallBark"] = new[] { "", "Far" }, ["PropSide"] = new[] { "", "Slab" }, ["PropTop"] = new[] { "", "Slab" },
    };

    static Material Mat(string name, Shader shader)
    {
        string path = $"{Mats}/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!m) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
        m.shader = shader;
        return m;
    }

    static Dictionary<string, Material> Materials()
    {
        var cel = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeCel2D.shader");
        var far = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeCel2DFar.shader");
        var unlit = AssetDatabase.LoadAssetAtPath<Shader>($"{Shaders}/ThemeUnlit2D.shader");
        if (!cel || !far || !unlit) throw new InvalidOperationException("ThemeContent shaders missing");
        var result = new Dictionary<string, Material>();
        foreach (var kv in Tex)
        {
            var variants = Variants.TryGetValue(kv.Key, out var v) ? v : new[] { "" };
            foreach (var variant in variants)
            {
                string name = "M_SI_" + kv.Key + (variant == "" ? "" : "_" + variant);
                var m = Mat(name, variant.StartsWith("Far") ? far : cel);
                m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>($"{Art}/Textures/T_SI_{kv.Value}.png"));
                // SkyIslandBuilder.Theme (polish 1), the sun turned into the board frame
                m.SetColor("_Shade", new Color(.52f, .50f, .78f));
                m.SetColor("_Mid", new Color(.68f, .64f, .74f));
                m.SetColor("_Sun", Color.white);
                m.SetColor("_ShadeFloor", new Color(.10f, .08f, .19f));
                m.SetColor("_Rim", new Color(.11f, .08f, .05f));
                m.SetVector("_Bands", new Vector4(.08f, .30f, .40f, .62f));
                m.SetVector("_SunDir", new Vector4(-.45f, .86f, -.25f, 0f));
                m.SetFloat("_KeyResponse", 1f);
                m.SetFloat("_KeyLevel", 1.05f);
                m.SetColor("_KeyColor", Color.white);
                m.SetFloat("_Contrast", 1.06f);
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
                m.SetVector("_Bob", variant == "FarBob" ? new Vector4(.3f, 6.5f, 0, 0) : variant == "Slab" ? new Vector4(.05f, 3.4f, 0, 0) : new Vector4(0, 6, 0, 0));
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
        var skyTex = $"{Art}/Textures/T_SI_SkyBackdrop.png";
        var ti = (TextureImporter)AssetImporter.GetAtPath(skyTex);
        if (ti.wrapModeU != TextureWrapMode.Mirror || ti.wrapModeV != TextureWrapMode.Clamp)
        {
            ti.wrapModeU = TextureWrapMode.Mirror;
            ti.wrapModeV = TextureWrapMode.Clamp;
            ti.SaveAndReimport();
        }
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

    static Mesh Extract(Mesh src, int[] subs, string name)
    {
        var v = new List<Vector3>(); src.GetVertices(v);
        var n = new List<Vector3>(); src.GetNormals(n);
        var uv = new List<Vector2>(); src.GetUVs(0, uv);
        var c = new List<Color>(); src.GetColors(c);
        var map = new Dictionary<int, int>();
        var ov = new List<Vector3>(); var on = new List<Vector3>(); var ouv = new List<Vector2>(); var oc = new List<Color>();
        var outSubs = new List<int[]>();
        foreach (int s in subs)
        {
            var idx = src.GetIndices(s);
            var o = new int[idx.Length];
            for (int k = 0; k < idx.Length; k++)
            {
                if (!map.TryGetValue(idx[k], out int nu))
                {
                    nu = ov.Count; map[idx[k]] = nu;
                    ov.Add(v[idx[k]]); if (n.Count > 0) on.Add(n[idx[k]]); if (uv.Count > 0) ouv.Add(uv[idx[k]]); if (c.Count > 0) oc.Add(c[idx[k]]);
                }
                o[k] = nu;
            }
            outSubs.Add(o);
        }
        var mesh = new Mesh { name = name, indexFormat = ov.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
        mesh.SetVertices(ov); if (on.Count > 0) mesh.SetNormals(on); if (ouv.Count > 0) mesh.SetUVs(0, ouv); if (oc.Count > 0) mesh.SetColors(oc);
        mesh.subMeshCount = outSubs.Count;
        for (int s = 0; s < outSubs.Count; s++) mesh.SetTriangles(outSubs[s], s);
        mesh.RecalculateBounds();
        return SaveMesh(mesh);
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
            if (e.name == "TER_Island_Main")
            {
                var holder = new GameObject(e.name).transform;
                holder.SetParent(Group(e.zone), false);
                holder.localPosition = pos; holder.localRotation = Quaternion.Euler(0, e.yaw, 0); holder.localScale = Vector3.one * e.scale;
                foreach (var mf in model.GetComponentsInChildren<MeshFilter>(true))
                {
                    var src = mf.GetComponent<MeshRenderer>().sharedMaterials;
                    var top = new List<int>(); var cliff = new List<int>();
                    for (int s = 0; s < mf.sharedMesh.subMeshCount; s++) (src[s] && src[s].name == "M_SI_Cliff" ? cliff : top).Add(s);
                    foreach (var (suffix, subs, far) in new[] { ("_Top", top, false), ("_Cliff", cliff, true) })
                    {
                        if (subs.Count == 0) continue;
                        var mesh = Extract(mf.sharedMesh, subs.ToArray(), e.name + suffix);
                        var go = new GameObject(e.name + suffix, typeof(MeshFilter), typeof(MeshRenderer));
                        go.transform.SetParent(holder, false);
                        go.transform.localPosition = model.transform.InverseTransformPoint(mf.transform.position);
                        go.transform.localRotation = Quaternion.Inverse(model.transform.rotation) * mf.transform.rotation;
                        go.transform.localScale = mf.transform.lossyScale;
                        go.GetComponent<MeshFilter>().sharedMesh = mesh;
                        go.GetComponent<MeshRenderer>().sharedMaterials = subs.Select(s => src[s]).ToArray();
                        Setup(go, mats, far ? "Far" : "", false);   // the ground receives; casting it would only widen the height range
                    }
                }
                continue;
            }
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(model, scene);
            inst.transform.SetParent(Group(e.zone), false);
            inst.name = e.name;
            inst.transform.localPosition = pos;
            inst.transform.localRotation = Quaternion.Euler(0, e.yaw, 0);
            inst.transform.localScale = Vector3.one * e.scale;
            bool islet = e.name == "TER_Island_Neighbour" || e.name.StartsWith("PRP_Islet");
            bool rock = e.name.StartsWith("SKY_FloatRock_");
            bool slab = e.name.StartsWith("HERO_BridgeSlab_");
            string variant = rock ? "FarBob" : islet ? "Far" : slab ? "Slab" : "";
            // moving parts (the entrance's slabs) and far parts cast nothing into the static ground shadows
            Setup(inst, mats, variant, !(rock || islet || slab || NoShadow.Contains(e.prefab)));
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
        // The visible sky is a thin band above the island: the painting keeps its aspect, spans the 16:9 battle frame's
        // width and has its top (clouds, far islets) just above that frame's top edge; wider screens see it mirrored
        // sideways (wrap U mirror), and below it the plain lower sky continues (wrap V clamp).
        var f16 = ThemeStageKit.FrameBoard(21, 12, 16f / 9f, battle);
        float u16min = 1e9f, u16max = -1e9f, v16max = -1e9f, v16min = 1e9f;
        {
            float ty = Mathf.Tan(f16.Fov * .5f * Mathf.Deg2Rad), tx = ty * 16f / 9f;
            for (int sx = -1; sx <= 1; sx += 2)
            for (int sy = -1; sy <= 1; sy += 2)
            {
                Vector3 d = f16.Rotation * new Vector3(sx * tx, sy * ty, 1f).normalized;
                float t = Vector3.Dot(center - f16.Position, fwd) / Vector3.Dot(d, fwd);
                Vector3 hit = f16.Position + d * t - center;
                float u = Vector3.Dot(hit, right), v = Vector3.Dot(hit, up);
                u16min = Mathf.Min(u16min, u); u16max = Mathf.Max(u16max, u); v16min = Mathf.Min(v16min, v); v16max = Mathf.Max(v16max, v);
            }
        }
        float paintW = (u16max - u16min) * 1.04f, paintH = paintW / (2048f / 1152f);
        float paintLeft = (u16min + u16max) * .5f - paintW * .5f, paintTop = v16max + (v16max - v16min) * .03f;
        Vector2 Uv(float u, float v) => new((u - paintLeft) / paintW, 1f - (paintTop - v) / paintH);
        var bd = new Mesh { name = "SM_SI_SkyBackdrop_Map" };
        bd.SetVertices(new List<Vector3> { center + right * umin + up * vmin, center + right * umax + up * vmin, center + right * umin + up * vmax, center + right * umax + up * vmax });
        bd.SetUVs(0, new List<Vector2> { Uv(umin, vmin), Uv(umax, vmin), Uv(umin, vmax), Uv(umax, vmax) });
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
    //    bounce and settle (their static ground shadow marks the landing spot first, as a drop shadow);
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
        // selection: the stones both countdown shots see at 16:9; the board check below covers 4:3 .. 21:9
        var viewFrames = new[] { 16f / 9f }.SelectMany(a => new[] { "placement", "battle" }
            .Select(n => (a, f: ThemeStageKit.FrameBoard(21, 12, a, Shots.First(s => s.Name == n))))).ToArray();
        var frames = new[] { 16f / 9f, 4f / 3f, 21f / 9f }.SelectMany(a => new[] { "placement", "battle" }
            .Select(n => (a, f: ThemeStageKit.FrameBoard(21, 12, a, Shots.First(s => s.Name == n))))).ToArray();
        var stones = all.Where(t => t.parent != null && t.parent.name != "" && PrefabUtility.IsAnyPrefabInstanceRoot(t.gameObject)
                                    && StoneKinds.Any(k => PrefabUtility.GetCorrespondingObjectFromSource(t.gameObject)?.name.StartsWith(k) == true))
                        .Where(t => viewFrames.All(x => ThemeStageKit.InView(x.f, x.a, root.transform.InverseTransformPoint(t.position), .03f)))
                        .OrderBy(t =>
                        {
                            var q = root.transform.InverseTransformPoint(t.position) - BoardCenter;
                            return Mathf.Repeat(Mathf.Atan2(-q.x, -q.z) * Mathf.Rad2Deg - 45f, 360f);   // clockwise from the near left
                        }).ToList();
        // the board as the countdown shots see it (its cells' outline at the board plane); a stone's path in the air
        // must stay outside it on screen (the players place on the board during the countdown)
        var corners = new[] { new Vector3(-.5f, 0f, -.5f), new Vector3(20.5f, 0f, -.5f), new Vector3(20.5f, 0f, 11.5f), new Vector3(-.5f, 0f, 11.5f) };
        bool OverBoard(Vector3 p) => frames.Any(x =>
        {
            var q = ThemeStageKit.Project(x.f, x.a, p);
            if (!q.HasValue) return false;
            var poly = corners.Select(c => ThemeStageKit.Project(x.f, x.a, c) ?? Vector2.zero).ToArray();
            bool inside = true;
            for (int i = 0; i < 4 && inside; i++)
            {
                var e0 = poly[i]; var e1 = poly[(i + 1) % 4];
                inside = (e1.x - e0.x) * (q.Value.y - e0.y) - (e1.y - e0.y) * (q.Value.x - e0.x) >= -1e-4f;
            }
            return inside;
        });
        int fromAbove = 0, fromBelow = 0;
        for (int k = 0; k < stones.Count; k++)
        {
            var stone = stones[k];
            var p = stone.localPosition;
            var world = root.transform.InverseTransformPoint(stone.position);
            // from above if the fall stays off the board on screen, else rise from below the rim, else a shorter fall
            float sign = 1f, height = DropHeight;
            bool Clear(float sg, float h) => Enumerable.Range(1, 8).All(i => !OverBoard(world + Vector3.up * (sg * h * i / 8f)));
            if (!Clear(1f, DropHeight))
            {
                if (Clear(-1f, DropHeight)) sign = -1f;
                else { height = DropHeight; while (height > 1.5f && !Clear(1f, height)) height -= .5f; }
            }
            if (sign > 0) fromAbove++; else fromBelow++;
            var up = stone.parent.InverseTransformDirection(Vector3.up) * height * sign;
            var lift = stone.parent.InverseTransformDirection(Vector3.up);
            float t0 = StonesFrom + StonesOver * k / Mathf.Max(1, stones.Count - 1), t1 = t0 + DropTime;
            var clip = ThemeStageKit.Track(director, stone, $"Stone {stone.name} lands", $"SkyIsland Entrance / Stone {stone.name}");
            foreach (var (axis, i) in new[] { ("x", 0), ("y", 1), ("z", 2) })
            {
                float rest = p[i], start = p[i] + up[i], over = p[i] + lift[i] * .18f;
                ThemeStageKit.Curve(clip, "m_LocalPosition." + axis,
                    new Keyframe(0f, start), new Keyframe(t0, start, 0f, 0f),                 // waits off the board
                    new Keyframe(t1, rest, (rest - start) / DropTime * 2f, 0f),               // falls (or rises), accelerating
                    new Keyframe(t1 + .14f, over, 0f, 0f), new Keyframe(t1 + .3f, rest, 0f, 0f), new Keyframe(Length, rest));
            }
            // the track writes the whole transform: keep the saved turn (a position-only clip would reset it)
            var e = stone.localEulerAngles;
            foreach (var (axis, i) in new[] { ("x", 0), ("y", 1), ("z", 2) })
                ThemeStageKit.Curve(clip, "localEulerAnglesRaw." + axis, new Keyframe(0f, e[i]), new Keyframe(Length, e[i]));
        }
        Debug.Log($"[SkyIslandGame] stones: {fromAbove} fall from above, {fromBelow} rise from below the rim");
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
