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

// Shared scene builder for the battle-backdrop themes (street festival, city festival, ...).
// Every theme is the same contract: a battle area in the centre (Theme.ArenaSize, set per theme), theme props built individually in Blender
// and placed on all four sides. Blender exports Props/*.fbx (one prop each, LGT_* light sockets as children) and a
// layout JSON (placements already in Unity space); this builder turns them into prefabs and a scene.
// What differs per theme lives in a Theme: paths, material/texture names, light specs, key/rim light, grading.
public static class ThemeSceneBuilder
{
    public struct LightSpec { public Color color; public float range, intensity; }
    public struct ExtraMaterial { public string mat, tex; public TextureWrapMode wrap; public bool glow; }
    static bool Has(string s) => !string.IsNullOrEmpty(s);

    public sealed class Theme
    {
        public string Key, Title, Root, ScenePath, LayoutFile, RendersDir;
        public string ColorsMat, GlowMat, PlazaMat, StreetMat, ConfettiMat, MotesMat, InkMat, VolumeAsset;
        // optional: glow for emitters too small to survive the ink outline (bulbs ~6 px): no depth / depth-normals
        // passes, so HarborInk never draws a silhouette around them (needs depth priming off, as in PC_Renderer)
        public string GlowSoftMat;
        public string ColorsTex, PlazaTex, StreetTex;
        public Dictionary<string, LightSpec> Lights;
        public string DefaultLight;
        public Color Ambient, Background;
        public Color KeyColor; public float KeyIntensity; public Vector3 KeyDirection;
        public bool Rim; public Color RimColor; public float RimIntensity; public Vector3 RimDirection;
        public Color Shade, Mid, Sun, StreetSun; public float LanternGain = 1.05f, Saturation = 1.15f;
        public float Glow = 2.4f, Flicker = .14f, LightFlicker = .14f;
        public float BloomThreshold, BloomIntensity, BloomScatter; public Color BloomTint;
        public float VignetteIntensity, VignetteSmoothness; public Color VignetteColor;
        public float Contrast, PostSaturation;
        public Color[] ConfettiColors; public float ConfettiRate = 16f;
        public string MotesName; public Color MoteA, MoteB; public float MoteBoost = 3.2f;
        public Color InkColor; public float InkWidth, InkCrease;
        // the outline (user 2026-12-12, "(가)": new themes are made and approved with the outline the game draws).
        // HullInk true: the scene draws Theme Cel's inverted-hull outline (_InkColor = InkColor, _InkWidth = HullInkWidth
        // px at 1080 lines, off on the NoInk materials) and the camera has no screen outline (HarborInkCamera; InkMat,
        // InkWidth and InkCrease are not used). Every theme made from 2026-12-12 sets it, so the approved scene and the
        // game draw the same outline; the themes made before keep the screen outline until it goes to ThemeContent
        // (reports/테마 내보내기 원칙 복원 개선안.md 4.3), and their game builders give the game the hull outline.
        // A theme builder that makes or retunes Theme Cel materials after Build calls ApplyHullInk again.
        public bool HullInk; public float HullInkWidth = 2.1f; public HashSet<string> NoInk = new();
        // cel shader of the theme's painted materials. "BGMaster/Theme Cel" is the shared shader every theme is moving
        // to (docs/style-improvement-plan.md section 4); a theme switches by setting this, one theme-revision each.
        public string CelShader = "BGMaster/Theme Cel";
        // Theme Cel look values (null = the shader default, which is the Festival kit look). Colours are sRGB, as the
        // material inspector shows them.
        public Color? ShadeFloor;                    // added to every shadow: lifts the shadows of dark surfaces
        public Color? RimGlint;                      // glint on lit silhouette corners
        public float KeyResponse = 1f;               // 0 = surfaces ignore the key light's colour and intensity
        public Vector4? Bands;                       // band thresholds: half-light from, to; lit from, to
        public bool ShadowStep, PoolMerge;           // lighting options: cut cast shadows first / sum point lights then step
        public float Sway = .10f, Flutter = .06f;    // metres
        public Vector2 Wind = new(.94f, .34f);       // x, z
        public Vector4? PaletteTile;                 // metres per tile, phase margin, paint margin, mirror
        public Vector2 PaletteGrid = new(8f, 4f);    // palette cells across, down
        public HashSet<string> NoShadow = new();
        public string[] BoundsLog = Array.Empty<string>();
        // battle area in metres, width (screen left-right, Unity X) x depth (Unity Z), centred on the origin.
        // Set per theme; the bounds, the camera distance and the framing follow it. 29 x 12 is what the first themes use.
        public Vector2 ArenaSize = new(29f, 12f);
        public string ArenaName, KeyLightName = "Key Light", PostName = "Post";   // ArenaName null = "Battle Area <W> x <D>"
        // optional: materials with their own texture (props with real UVs instead of palette cells, e.g. the
        // steampunk landmarks). Each gets Festival Cel with _PaletteCells = 0 (or Festival Glow), the theme's cel
        // tints, and is remapped by name on FBX import. Null / empty = none (the older themes build exactly as before).
        // PlazaMat/PlazaTex and StreetMat/StreetTex may also be left null when the theme has no such floor.
        public ExtraMaterial[] ExtraMaterials;
        string PropsDir => Root + "/Props";
        string PrefabDir => Root + "/Prefabs";
        string TexDir => Root + "/Textures";
        internal string Props => PropsDir; internal string Prefabs => PrefabDir; internal string Textures => TexDir;
    }

    [Serializable] class Placement { public string name; public string prefab; public string zone; public float[] position; public float yaw; }
    [Serializable] class Layout { public Placement[] props; }

    public static void Build(Theme t)
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode) { Debug.LogWarning($"Exit Play mode before rebuilding {t.Title}."); return; }
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        BuildInternal(t);
    }

    public static void BuildFromCommandLine(Theme t)
    {
        try { BuildInternal(t); EditorApplication.Exit(0); }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }

    public static void OpenInEditor(Theme t)
    {
        EditorSceneManager.OpenScene(t.ScenePath, OpenSceneMode.Single);
        var cam = GameObject.Find("Main Camera");
        var scene = SceneView.lastActiveSceneView;
        if (scene && cam)
        {
            scene.orthographic = true;
            scene.LookAtDirect(new Vector3(0, 0, -2f), cam.transform.rotation, 20f);
            scene.Repaint();
        }
        var gameViewType = typeof(EditorWindow).Assembly.GetType("UnityEditor.GameView");
        if (gameViewType != null)
        {
            var game = EditorWindow.GetWindow(gameViewType);
            game.Show(); game.Focus(); game.Repaint();
        }
        Debug.Log($"[{t.Key}] opened {t.ScenePath}");
    }

    static void BuildInternal(Theme t)
    {
        AssetDatabase.Refresh();
        ConfigureTextures(t);
        var mats = CreateMaterials(t);
        ConfigureModels(t, mats);
        var prefabs = CreatePrefabs(t);
        BuildScene(t, prefabs, mats);
        // Evidence is never overwritten: every build writes time-stamped captures (cite these in PRODUCTION.md);
        // unity_view.png / unity_floor_debug.png are only "latest" copies and the production check rejects them.
        var stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        string view = Path.Combine(t.RendersDir, $"unity_view_{stamp}.png");
        string floor = Path.Combine(t.RendersDir, $"unity_floor_debug_{stamp}.png");
        Capture(t, view);
        CaptureTopDown(t, floor);
        if (File.Exists(view)) File.Copy(view, Path.Combine(t.RendersDir, "unity_view.png"), true);
        if (File.Exists(floor)) File.Copy(floor, Path.Combine(t.RendersDir, "unity_floor_debug.png"), true);
        EditorSceneManager.SaveScene(SceneManager.GetActiveScene(), t.ScenePath); // captures touch the camera
        Debug.Log($"[{t.Key}] build complete");
    }

    // ------------------------------------------------------------------ textures
    static void ConfigureTextures(Theme t)
    {
        Tex(t, t.ColorsTex, TextureWrapMode.Clamp, 2048, 1);
        if (Has(t.PlazaTex)) Tex(t, t.PlazaTex, TextureWrapMode.Clamp, 4096, 4);
        if (Has(t.StreetTex)) Tex(t, t.StreetTex, TextureWrapMode.Repeat, 1024, 4);
        foreach (var x in t.ExtraMaterials ?? Array.Empty<ExtraMaterial>())
            Tex(t, x.tex, x.wrap, 1024, 4);
    }

    static void Tex(Theme t, string name, TextureWrapMode wrap, int max, int aniso)
    {
        var ti = (TextureImporter)AssetImporter.GetAtPath($"{t.Textures}/{name}.png");
        ti.textureType = TextureImporterType.Default;
        ti.sRGBTexture = true;
        ti.mipmapEnabled = true;
        ti.filterMode = FilterMode.Bilinear;
        ti.anisoLevel = aniso;
        ti.wrapMode = wrap;
        ti.maxTextureSize = max;
        ti.textureCompression = TextureImporterCompression.CompressedHQ;
        ti.SaveAndReimport();
    }

    // ------------------------------------------------------------------ materials
    static Dictionary<string, Material> CreateMaterials(Theme t)
    {
        var cel = Shader.Find(t.CelShader);
        var glow = Shader.Find("BGMaster/Festival Glow");
        if (!cel || !glow) throw new Exception($"{t.CelShader} or Festival Glow failed to compile");
        Texture2D Load(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>($"{t.Textures}/{n}.png");
        var colors = Load(t.ColorsTex);
        var result = new Dictionary<string, Material>
        {
            [t.ColorsMat] = Mat(t, t.ColorsMat, cel, colors),
            [t.GlowMat] = Mat(t, t.GlowMat, glow, colors),
        };
        if (Has(t.PlazaMat)) result[t.PlazaMat] = Mat(t, t.PlazaMat, cel, Load(t.PlazaTex));
        if (Has(t.StreetMat)) result[t.StreetMat] = Mat(t, t.StreetMat, cel, Load(t.StreetTex));
        var extras = t.ExtraMaterials ?? Array.Empty<ExtraMaterial>();
        foreach (var x in extras) result[x.mat] = Mat(t, x.mat, x.glow ? glow : cel, Load(x.tex));
        foreach (var n in new[] { t.ColorsMat, t.PlazaMat, t.StreetMat }.Concat(extras.Where(x => !x.glow).Select(x => x.mat)).Where(Has))
        {
            var m = result[n];
            m.SetColor("_Shade", t.Shade);
            m.SetColor("_Mid", t.Mid);
            m.SetColor("_Sun", n == t.StreetMat ? t.StreetSun : t.Sun);
            m.SetFloat("_LanternGain", t.LanternGain);
            m.SetFloat("_Saturation", t.Saturation);
            m.SetFloat("_PaletteCells", n == t.ColorsMat ? 1f : 0f); // props: uv = swatch cell (FestivalSurface.hlsl)
            // Theme Cel look values: from the theme, or the shader default when the theme leaves one null (so a
            // material that was on another shader carries nothing stale over). Skipped on a shader without them.
            void Col(string prop, Color? v) { int pi = cel.FindPropertyIndex(prop); if (pi >= 0) m.SetColor(prop, v ?? (Color)cel.GetPropertyDefaultVectorValue(pi)); }
            void Vec(string prop, Vector4? v) { int pi = cel.FindPropertyIndex(prop); if (pi >= 0) m.SetVector(prop, v ?? cel.GetPropertyDefaultVectorValue(pi)); }
            void Num(string prop, float v) { if (cel.FindPropertyIndex(prop) >= 0) m.SetFloat(prop, v); }
            Col("_ShadeFloor", t.ShadeFloor);
            Col("_Rim", t.RimGlint);
            Vec("_Bands", t.Bands);
            Vec("_PaletteTile", t.PaletteTile);
            Vec("_PaletteGrid", new Vector4(t.PaletteGrid.x, t.PaletteGrid.y, 0f, 0f));
            Vec("_Wind", new Vector4(t.Wind.x, t.Wind.y, 0f, 0f));
            Vec("_GlassRect", null); Col("_GlassColor", null); Col("_WaterColor", null);
            Num("_KeyResponse", t.KeyResponse);
            Num("_ShadowStep", t.ShadowStep ? 1f : 0f);
            Num("_PoolMerge", t.PoolMerge ? 1f : 0f);
            Num("_FacetMode", 0f);   // the kit marks smooth parts in vertex colour alpha
        }
        foreach (var n in new[] { t.GlowMat }.Concat(extras.Where(x => x.glow).Select(x => x.mat)))
        {
            result[n].SetFloat("_Glow", t.Glow);
            result[n].SetFloat("_Flicker", t.Flicker);
        }
        if (!string.IsNullOrEmpty(t.GlowSoftMat))
        {
            var soft = Mat(t, t.GlowSoftMat, glow, colors);
            soft.SetFloat("_Glow", t.Glow);
            soft.SetFloat("_Flicker", t.Flicker);
            soft.SetFloat("_SwayAmount", t.Sway);
            soft.SetFloat("_FlutterAmount", t.Flutter);
            soft.SetShaderPassEnabled("DepthOnly", false);
            soft.SetShaderPassEnabled("DepthNormals", false);
            result[t.GlowSoftMat] = soft;
        }
        foreach (var n in new[] { t.ColorsMat, t.GlowMat, t.PlazaMat, t.StreetMat }.Concat(extras.Select(x => x.mat)).Where(Has))
        {
            result[n].SetFloat("_SwayAmount", t.Sway);
            result[n].SetFloat("_FlutterAmount", t.Flutter);
        }
        var particle = Shader.Find("BGMaster/Festival Particle");
        if (!particle) throw new Exception("Festival particle shader failed to compile");
        var confetti = Mat(t, t.ConfettiMat, particle, null);
        confetti.SetFloat("_Soft", 0f); confetti.SetFloat("_Boost", 1f); confetti.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
        confetti.renderQueue = (int)RenderQueue.Transparent;
        var motes = Mat(t, t.MotesMat, particle, null);
        motes.SetFloat("_Soft", 1f); motes.SetFloat("_Boost", t.MoteBoost); motes.SetFloat("_DstBlend", (float)BlendMode.One);
        motes.renderQueue = (int)RenderQueue.Transparent;
        result[t.ConfettiMat] = confetti;
        result[t.MotesMat] = motes;
        if (!t.HullInk)
        {
            var inkShader = Shader.Find("BGMaster/Harbor Ink");
            if (!inkShader) throw new Exception("BGMaster/Harbor Ink shader not found (Apricot Harbor art missing?)");
            var ink = Mat(t, t.InkMat, inkShader, null);
            ink.SetColor("_Ink", t.InkColor);
            ink.SetFloat("_Width", t.InkWidth);
            ink.SetFloat("_Crease", t.InkCrease);
            result[t.InkMat] = ink;
        }
        AssetDatabase.SaveAssets();
        if (t.HullInk) ApplyHullInk(t);
        return result;
    }

    /// <summary>
    /// HullInk themes: every Theme Cel material of the theme (its .mat files, not its Game/ copies) gets the outline the
    /// game draws, or none on the NoInk materials (with the outline pass off, as ThemeContentRules asks).
    /// </summary>
    public static void ApplyHullInk(Theme t)
    {
        if (!t.HullInk) return;
        var cel = Shader.Find("BGMaster/Theme Cel") ?? throw new Exception("BGMaster/Theme Cel not found");
        if (t.CelShader != "BGMaster/Theme Cel") throw new Exception($"[{t.Key}] HullInk needs CelShader BGMaster/Theme Cel, not {t.CelShader}");
        int on = 0, off = 0;
        foreach (var guid in AssetDatabase.FindAssets("t:Material", new[] { t.Root }))
        {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            if (!path.EndsWith(".mat") || path.StartsWith(t.Root + "/Game/")) continue;
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m || m.shader != cel) continue;
            bool ink = !t.NoInk.Contains(m.name);
            m.SetColor("_InkColor", t.InkColor);
            m.SetFloat("_InkWidth", ink ? t.HullInkWidth : 0f);
            m.SetShaderPassEnabled("SRPDefaultUnlit", ink);
            EditorUtility.SetDirty(m);
            AssetDatabase.SaveAssetIfDirty(m);
            if (ink) on++; else off++;
        }
        Debug.Log($"[{t.Key}] hull outline {t.HullInkWidth} px on {on} Theme Cel materials, off on {off}");
    }

    // Re-applies the theme's material settings (shader, tints, outline values) to its material assets without
    // touching the scene: for a shader switch, where a full Build would rebuild and overwrite the scene file.
    public static void RefreshMaterials(Theme t)
    {
        CreateMaterials(t);
        Debug.Log($"[{t.Key}] materials refreshed (cel shader: {t.CelShader})");
    }

    static Material Mat(Theme t, string name, Shader shader, Texture tex)
    {
        string path = $"{t.Root}/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!m) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
        m.shader = shader;
        if (tex) m.SetTexture("_BaseMap", tex);
        EditorUtility.SetDirty(m);
        return m;
    }

    // ------------------------------------------------------------------ models
    static void ConfigureModels(Theme t, Dictionary<string, Material> mats)
    {
        var remapped = new[] { t.ColorsMat, t.GlowMat, t.PlazaMat, t.StreetMat, t.GlowSoftMat }
            .Concat((t.ExtraMaterials ?? Array.Empty<ExtraMaterial>()).Select(x => x.mat)).Where(Has);
        foreach (var path in Directory.GetFiles(t.Props, "*.fbx"))
        {
            var mi = (ModelImporter)AssetImporter.GetAtPath(path.Replace('\\', '/'));
            mi.globalScale = 1f;
            mi.useFileScale = true;
            mi.bakeAxisConversion = false;
            mi.importCameras = false;
            mi.importLights = false;
            mi.importAnimation = false;
            mi.animationType = ModelImporterAnimationType.None;
            mi.importBlendShapes = false;
            mi.addCollider = false;
            mi.importNormals = ModelImporterNormals.Import;
            mi.importTangents = ModelImporterTangents.None;
            mi.isReadable = false;
            mi.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            mi.materialLocation = ModelImporterMaterialLocation.InPrefab;
            mi.RemoveRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), t.InkMat));
            foreach (var n in remapped)
                mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), n), mats[n]);
            mi.SaveAndReimport();
        }
    }

    // ------------------------------------------------------------------ prefabs
    static Dictionary<string, GameObject> CreatePrefabs(Theme t)
    {
        Directory.CreateDirectory(t.Prefabs);
        var result = new Dictionary<string, GameObject>();
        foreach (var path in Directory.GetFiles(t.Props, "*.fbx"))
        {
            var p = path.Replace('\\', '/');
            string name = Path.GetFileNameWithoutExtension(p);
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(p);
            var go = (GameObject)PrefabUtility.InstantiatePrefab(model);
            foreach (var tr in go.GetComponentsInChildren<Transform>(true))
            {
                if (tr.name.StartsWith("LGT_"))
                {
                    string kind = tr.name.Split('_')[1];
                    var spec = t.Lights.TryGetValue(kind, out var s) ? s : t.Lights[t.DefaultLight];
                    if (!tr.TryGetComponent(out Light light)) light = tr.gameObject.AddComponent<Light>();
                    light.type = LightType.Point;
                    light.color = spec.color;
                    light.range = spec.range;
                    light.intensity = spec.intensity;
                    light.shadows = LightShadows.None;
                    light.renderMode = LightRenderMode.ForcePixel;
                }
                else
                {
                    GameObjectUtility.SetStaticEditorFlags(tr.gameObject, StaticEditorFlags.BatchingStatic);
                }
            }
            foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
                r.shadowCastingMode = t.NoShadow.Contains(name) ? ShadowCastingMode.Off : ShadowCastingMode.On;
            var prefab = PrefabUtility.SaveAsPrefabAsset(go, $"{t.Prefabs}/{name}.prefab");
            UnityEngine.Object.DestroyImmediate(go);
            result[name] = prefab;
        }
        return result;
    }

    // ------------------------------------------------------------------ scene
    static void BuildScene(Theme t, Dictionary<string, GameObject> prefabs, Dictionary<string, Material> mats)
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        RenderSettings.skybox = null;
        RenderSettings.ambientMode = AmbientMode.Flat;
        RenderSettings.ambientLight = t.Ambient;
        RenderSettings.fog = false;

        var root = new GameObject(t.Title);
        var groups = new Dictionary<string, Transform>();
        Transform Group(string n)
        {
            if (!groups.TryGetValue(n, out var g))
            {
                g = new GameObject(n).transform;
                g.SetParent(root.transform, false);
                groups[n] = g;
            }
            return g;
        }

        var layout = JsonUtility.FromJson<Layout>(File.ReadAllText($"{t.Root}/{t.LayoutFile}"));
        foreach (var e in layout.props)
        {
            if (!prefabs.TryGetValue(e.prefab, out var prefab)) { Debug.LogWarning($"[{t.Key}] missing prefab {e.prefab}"); continue; }
            var pos = new Vector3(e.position[0], e.position[1], e.position[2]);
            // themes that tag zones in Blender group by them; otherwise infer from the position (screen terms)
            string zone = !string.IsNullOrEmpty(e.zone) ? e.zone
                : e.prefab is "SM_StreetGround" or "SM_ArenaFloor" ? "Ground"
                : e.prefab.Contains("String") ? "Overhead Strings"
                : e.prefab.StartsWith("SM_Facade") ? "Backdrop Facades"
                : pos.z < -6.3f ? "Back Edge"
                : pos.z > 6.3f ? "Front Edge"
                : pos.x > 0 ? "Screen-Left Side" : "Screen-Right Side";
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, Group(zone));
            go.name = e.name;
            go.transform.SetPositionAndRotation(pos, Quaternion.Euler(0, e.yaw, 0));
        }

        // battle bounds: the floor of the theme's battle area plus invisible walls
        float aw = t.ArenaSize.x, ad = t.ArenaSize.y, camScale = BattleCameraDefaults.ScaleFor(t.ArenaSize);
        var arena = new GameObject(Has(t.ArenaName) ? t.ArenaName : $"Battle Area {aw:0.##} x {ad:0.##}");
        arena.transform.SetParent(root.transform, false);
        void Wall(string n, Vector3 c, Vector3 s)
        {
            var w = new GameObject(n);
            w.transform.SetParent(arena.transform, false);
            w.transform.localPosition = c;
            w.AddComponent<BoxCollider>().size = s;
        }
        Wall("Floor", new Vector3(0, -.05f, 0), new Vector3(aw, .1f, ad));
        Wall("North", new Vector3(0, 1.5f, -(ad / 2f + .5f)), new Vector3(aw + 2f, 3f, 1f));
        Wall("South", new Vector3(0, 1.5f, ad / 2f + .5f), new Vector3(aw + 2f, 3f, 1f));
        Wall("East", new Vector3(-(aw / 2f + .5f), 1.5f, 0), new Vector3(1f, 3f, ad));
        Wall("West", new Vector3(aw / 2f + .5f, 1.5f, 0), new Vector3(1f, 3f, ad));

        // key light (matches the Blender preview sun; fest_kit culls hidden faces for this direction)
        var sunGo = new GameObject(t.KeyLightName);
        var sun = sunGo.AddComponent<Light>();
        sun.type = LightType.Directional;
        sun.color = t.KeyColor;
        sun.intensity = t.KeyIntensity;
        sun.shadows = LightShadows.Soft;
        sun.shadowStrength = 1f;
        sunGo.transform.rotation = Quaternion.LookRotation(t.KeyDirection.normalized, Vector3.up);
        RenderSettings.sun = sun;
        if (t.Rim)
        {
            var rimGo = new GameObject("Rim Light");
            var rim = rimGo.AddComponent<Light>();
            rim.type = LightType.Directional;
            rim.color = t.RimColor;
            rim.intensity = t.RimIntensity;
            rim.shadows = LightShadows.None;
            rimGo.transform.rotation = Quaternion.LookRotation(t.RimDirection.normalized, Vector3.up);
        }

        // camera: the shared perspective battle camera (BattleCameraDefaults); the Cinemachine camera below matches it
        var camGo = new GameObject("Main Camera");
        camGo.tag = "MainCamera";
        var cam = camGo.AddComponent<Camera>();
        BattleCameraDefaults.ApplyTo(cam, t.ArenaSize);
        cam.orthographicSize = 10.6f * camScale;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = t.Background;
        cam.allowHDR = true;
        var camData = camGo.AddComponent<UniversalAdditionalCameraData>();
        camData.renderPostProcessing = true;
        camData.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
        camGo.AddComponent<AudioListener>();
        camGo.AddComponent<CinemachineBrain>();
        if (!t.HullInk)
        {
            var ink = camGo.AddComponent<HarborInkCamera>();
            var so = new SerializedObject(ink);
            so.FindProperty("ink").objectReferenceValue = mats[t.InkMat];
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        var vcamGo = new GameObject("Battle overview");
        var vcam = vcamGo.AddComponent<CinemachineCamera>();
        BattleCameraDefaults.ApplyTo(vcam, t.ArenaSize);
        var framing = vcamGo.AddComponent<PlazaCameraFraming>();
        var fso = new SerializedObject(framing);
        fso.FindProperty("output").objectReferenceValue = cam;
        fso.FindProperty("minimumHalfHeight").floatValue = 10.6f * camScale;
        fso.FindProperty("minimumHalfWidth").floatValue = 17.8f * camScale;
        fso.ApplyModifiedPropertiesWithoutUndo();

        // post: bloom for the emissives, a tinted vignette, a little extra punch
        string profilePath = $"{t.Root}/{t.VolumeAsset}.asset";
        var profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(profilePath);   // keep the asset (and its GUID)
        if (!profile)
        {
            profile = ScriptableObject.CreateInstance<VolumeProfile>();
            AssetDatabase.CreateAsset(profile, profilePath);
        }
        foreach (var old in profile.components.ToArray()) UnityEngine.Object.DestroyImmediate(old, true);
        profile.components.Clear();
        var bloom = profile.Add<Bloom>(true);
        bloom.threshold.Override(t.BloomThreshold); bloom.intensity.Override(t.BloomIntensity); bloom.scatter.Override(t.BloomScatter);
        bloom.tint.Override(t.BloomTint);
        var vig = profile.Add<Vignette>(true);
        vig.intensity.Override(t.VignetteIntensity); vig.smoothness.Override(t.VignetteSmoothness); vig.color.Override(t.VignetteColor);
        var ca = profile.Add<ColorAdjustments>(true);
        ca.contrast.Override(t.Contrast); ca.saturation.Override(t.PostSaturation);
        foreach (var c in profile.components) AssetDatabase.AddObjectToAsset(c, profile);
        EditorUtility.SetDirty(profile);
        AssetDatabase.SaveAssets();

        // ambience: point-light flicker, falling confetti, rising motes
        var amb = root.AddComponent<FestivalAmbience>();
        var aso = new SerializedObject(amb);
        aso.FindProperty("flicker").floatValue = t.LightFlicker;
        aso.ApplyModifiedPropertiesWithoutUndo();
        var ambience = Group("Ambience");
        Confetti(t, ambience, mats[t.ConfettiMat]);
        Motes(t, ambience, mats[t.MotesMat]);

        var volGo = new GameObject(t.PostName);
        var vol = volGo.AddComponent<Volume>();
        vol.isGlobal = true;
        vol.sharedProfile = profile;

        EditorSceneManager.SaveScene(scene, t.ScenePath);
        LogBounds(t, prefabs);
    }

    static ParticleSystem NewSystem(Transform parent, string name, Material mat)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        var ps = go.AddComponent<ParticleSystem>();
        ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var r = go.GetComponent<ParticleSystemRenderer>();
        r.sharedMaterial = mat;
        r.shadowCastingMode = ShadowCastingMode.Off;
        r.receiveShadows = false;
        return ps;
    }

    static void Confetti(Theme t, Transform parent, Material mat)
    {
        var ps = NewSystem(parent, "Falling Confetti", mat);
        ps.transform.localPosition = new Vector3(0, 9.5f, -1f);
        var main = ps.main;
        main.duration = 10f; main.loop = true; main.prewarm = true;
        main.startLifetime = new ParticleSystem.MinMaxCurve(10f, 14f);
        main.startSpeed = new ParticleSystem.MinMaxCurve(.1f, .3f);
        main.startSize = new ParticleSystem.MinMaxCurve(.07f, .12f);
        main.startRotation3D = true;
        main.startRotationX = new ParticleSystem.MinMaxCurve(0, Mathf.PI * 2);
        main.startRotationY = new ParticleSystem.MinMaxCurve(0, Mathf.PI * 2);
        main.startRotationZ = new ParticleSystem.MinMaxCurve(0, Mathf.PI * 2);
        var g = new Gradient { mode = GradientMode.Fixed };
        g.SetKeys(t.ConfettiColors.Select((c, i) => new GradientColorKey(c, (i + 1f) / t.ConfettiColors.Length)).ToArray(),
                  new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, 1) });
        main.startColor = new ParticleSystem.MinMaxGradient(g) { mode = ParticleSystemGradientMode.RandomColor };
        main.gravityModifier = .025f;
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.maxParticles = 600;
        var em = ps.emission; em.rateOverTime = t.ConfettiRate;
        var shape = ps.shape; shape.shapeType = ParticleSystemShapeType.Box; shape.scale = new Vector3(42f, .5f, 30f);
        var vel = ps.velocityOverLifetime; vel.enabled = true; vel.space = ParticleSystemSimulationSpace.World;
        vel.x = new ParticleSystem.MinMaxCurve(.15f, .35f); vel.y = new ParticleSystem.MinMaxCurve(-.35f, -.2f); vel.z = new ParticleSystem.MinMaxCurve(-.05f, .05f);
        var noise = ps.noise; noise.enabled = true; noise.strength = .35f; noise.frequency = .3f; noise.scrollSpeed = .2f;
        var rot = ps.rotationOverLifetime; rot.enabled = true; rot.separateAxes = true;
        rot.x = new ParticleSystem.MinMaxCurve(-6f, 6f); rot.y = new ParticleSystem.MinMaxCurve(-5f, 5f); rot.z = new ParticleSystem.MinMaxCurve(-4f, 4f);
        var r = ps.GetComponent<ParticleSystemRenderer>();
        r.renderMode = ParticleSystemRenderMode.Mesh;
        r.mesh = Resources.GetBuiltinResource<Mesh>("Quad.fbx");
        r.alignment = ParticleSystemRenderSpace.Local;
        ps.Play();
    }

    static void Motes(Theme t, Transform parent, Material mat)
    {
        var ps = NewSystem(parent, t.MotesName, mat);
        ps.transform.localPosition = new Vector3(0, .6f, -1f);
        var main = ps.main;
        main.duration = 8f; main.loop = true; main.prewarm = true;
        main.startLifetime = new ParticleSystem.MinMaxCurve(5f, 8f);
        main.startSpeed = 0f;
        main.startSize = new ParticleSystem.MinMaxCurve(.07f, .15f);
        main.startColor = new ParticleSystem.MinMaxGradient(t.MoteA, t.MoteB);
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.maxParticles = 200;
        var em = ps.emission; em.rateOverTime = 12f;
        var shape = ps.shape; shape.shapeType = ParticleSystemShapeType.Box; shape.scale = new Vector3(40f, 1.2f, 30f);
        var vel = ps.velocityOverLifetime; vel.enabled = true; vel.space = ParticleSystemSimulationSpace.World;
        vel.x = new ParticleSystem.MinMaxCurve(.05f, .2f); vel.y = new ParticleSystem.MinMaxCurve(.15f, .4f); vel.z = new ParticleSystem.MinMaxCurve(-.05f, .05f);
        var noise = ps.noise; noise.enabled = true; noise.strength = .25f; noise.frequency = .5f;
        var col = ps.colorOverLifetime; col.enabled = true;
        var fade = new Gradient();
        fade.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) },
                     new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .2f), new GradientAlphaKey(.8f, .7f), new GradientAlphaKey(0, 1) });
        col.color = fade;
        ps.Play();
    }

    static void LogBounds(Theme t, Dictionary<string, GameObject> prefabs)
    {
        foreach (var n in t.BoundsLog)
        {
            if (!prefabs.TryGetValue(n, out var p)) continue;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(p);
            var b = new Bounds(go.transform.position, Vector3.zero);
            foreach (var r in go.GetComponentsInChildren<Renderer>()) b.Encapsulate(r.bounds);
            var lights = string.Join(",", go.GetComponentsInChildren<Light>().Select(l => l.transform.position.ToString("F2")));
            var child = go.transform.childCount > 0 ? go.transform.GetChild(0) : go.transform;
            Debug.Log($"[{t.Key}] bounds {n}: center {b.center:F2} size {b.size:F2} childRot {child.localEulerAngles:F1} childScale {child.localScale:F2} lights {lights}");
            UnityEngine.Object.DestroyImmediate(go);
        }
    }

    // ------------------------------------------------------------------ capture
    static void CaptureTopDown(Theme t, string path)
    {
        var go = new GameObject("debug top-down");
        var cam = go.AddComponent<Camera>();
        cam.orthographic = true; cam.orthographicSize = 7.5f * Mathf.Max(t.ArenaSize.x / 29f, t.ArenaSize.y / 12f);
        cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.black;
        go.transform.SetPositionAndRotation(new Vector3(0, 40, 0), Quaternion.Euler(90, 180, 0));
        go.AddComponent<UniversalAdditionalCameraData>();
        Render(t, cam, path, 1600, 800);
        UnityEngine.Object.DestroyImmediate(go);
    }

    static void Capture(Theme t, string path)
    {
        var cam = Camera.main;
        if (!cam) { Debug.LogWarning($"[{t.Key}] no camera to capture"); return; }
        float camScale = BattleCameraDefaults.ScaleFor(t.ArenaSize);
        cam.orthographicSize = Mathf.Max(10.6f, 17.8f / (1920 / 1080f)) * camScale;
        // The first frame after building the scene reads unfinished depth/normal history; warm up once.
        Render(t, cam, null, 1920, 1080);
        Render(t, cam, path, 1920, 1080);
        if (Environment.GetCommandLineArgs().Contains("-festivalDiagnostics"))
        {
            var ink = cam.GetComponent<HarborInkCamera>();
            var data = cam.GetComponent<UniversalAdditionalCameraData>();
            if (ink)
            {
                ink.enabled = false;
                Render(t, cam, path.Replace(".png", "_noink.png"), 960, 540);
                ink.enabled = true;
            }
            data.renderPostProcessing = false;
            Render(t, cam, path.Replace(".png", "_nopost.png"), 960, 540);
            data.renderPostProcessing = true;
        }
    }

    // 1920x1080 still of a camera as the game shows it (used by the editor bridge for before/after evidence)
    public static void CaptureCamera(Camera cam, string path)
    {
        var t = new Theme { Key = "camera" };
        Render(t, cam, null, 1920, 1080);     // warm-up frame (depth/normal history)
        Render(t, cam, path, 1920, 1080);
    }

    static void Render(Theme t, Camera cam, string path, int W, int H)
    {
        // Captures run in the same editor frame in which Build re-made the volume profile's components, and the
        // camera's volume stack still held the previous values: refresh it first (TrainPlatform 2026-12-08, captures
        // 111011-111153 showed the old post although the profile had new values)
        var camData = cam.GetComponent<UniversalAdditionalCameraData>();
        LayerMask volumeMask = camData ? camData.volumeLayerMask : (LayerMask)~0;
        if (camData && camData.volumeStack != null) VolumeManager.instance.Update(camData.volumeStack, cam.transform, volumeMask);
        else VolumeManager.instance.Update(cam.transform, volumeMask);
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
        if (path != null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            File.WriteAllBytes(path, tex.EncodeToPNG());
        }
        UnityEngine.Object.DestroyImmediate(tex);
        rt.Release();
        UnityEngine.Object.DestroyImmediate(rt);
        if (path != null) Debug.Log($"[{t.Key}] captured {path}");
    }
}
