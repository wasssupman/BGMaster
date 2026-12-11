using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Parity measurement (2026-12-12, user "ㄱㄱ 측정부터 시작해"; reports/테마 내보내기 원칙 복원 개선안.md §4.7): where the
// difference between the approved BGMaster scene and the game's CityDream comes from. Opens the scene, changes one factor
// at a time toward what the game does, and captures the same iso 16:9 frame; then all of them together. Pipeline factors
// go on temporary copies of PC_RPAsset / PC_Renderer (Assets/_ParityTemp, deleted at the end); material and object
// changes are in memory and put back. Nothing is saved: not the scene, not a shared asset.
// Batch: Unity -batchmode -projectPath . -executeMethod CityDreamParity.MeasureFromCommandLine
public static class CityDreamParity
{
    const string Temp = "Assets/_ParityTemp";
    static readonly string[] Cards = { "M_CD_Steam", "M_CD_Haze", "M_CD_Halo" };
    // the game build's hull outline (CityDreamGame): width 2.1, colour, the materials it leaves without
    static readonly HashSet<string> NoInk = new() { "M_CD_FloorPaint", "M_CD_Asphalt", "M_CD_Sidewalk", "M_CD_Lawn",
                                                    "M_CD_Paint", "M_CD_PaintYellow", "M_CD_Foliage", "M_CD_TreeTripo" };

    [Flags]
    enum F { None = 0, Forward = 1, HardShadows = 2, Shadow100 = 4, NoAA = 8, NoSSAO = 16, HullInk = 32, NoCards = 64, ThemeUnlit = 128,
             Game = Forward | HardShadows | Shadow100 | NoAA | NoSSAO | HullInk | NoCards | ThemeUnlit }

    public static void MeasureFromCommandLine()
    {
        try { Measure(); EditorApplication.Exit(0); }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }

    public static void Measure()
    {
        EditorSceneManager.OpenScene(CityDreamBuilder.ScenePath, OpenSceneMode.Single);
        string stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
        string dir = Path.Combine(CityDreamBuilder.Renders, $"parity_{stamp}");
        Directory.CreateDirectory(dir);
        var cam = Camera.main;
        CityDreamBuilder.ApplyIso(cam, 16f / 9f);
        var camData = cam.GetUniversalAdditionalCameraData();
        var aa = camData.antialiasing;
        var ink = cam.GetComponent<HarborInkCamera>();

        // temporary copies of the pipeline: the copy renders, the originals stay untouched
        var originalRp = QualitySettings.renderPipeline;
        string rpPath = AssetDatabase.GetAssetPath(originalRp);
        var originalRenderer = (UniversalRendererData)new SerializedObject(originalRp).FindProperty("m_RendererDataList").GetArrayElementAtIndex(0).objectReferenceValue;
        Directory.CreateDirectory(Temp);
        AssetDatabase.Refresh();
        string rpCopy = $"{Temp}/RP.asset", rdCopy = $"{Temp}/Renderer.asset";
        if (!AssetDatabase.CopyAsset(rpPath, rpCopy) || !AssetDatabase.CopyAsset(AssetDatabase.GetAssetPath(originalRenderer), rdCopy))
            throw new InvalidOperationException("could not copy the pipeline assets");
        var rp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(rpCopy);
        var rd = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(rdCopy);
        var rpSo = new SerializedObject(rp);
        rpSo.FindProperty("m_RendererDataList").GetArrayElementAtIndex(0).objectReferenceValue = rd;
        rpSo.ApplyModifiedPropertiesWithoutUndo();
        int cascades = rp.shadowCascadeCount; float distance = rp.shadowDistance;
        bool soft = new SerializedObject(rp).FindProperty("m_SoftShadowsSupported").boolValue;
        int mode = new SerializedObject(rd).FindProperty("m_RenderingMode").intValue;
        var ssao = rd.rendererFeatures.FirstOrDefault(f => f && f.GetType().Name.Contains("AmbientOcclusion"));

        // materials and objects the factors touch, with what to put back
        var renderers = UnityEngine.Object.FindObjectsByType<MeshRenderer>();
        var shared = renderers.ToDictionary(r => r, r => r.sharedMaterials);
        var enabled = renderers.ToDictionary(r => r, r => r.enabled);
        var cel = Shader.Find("BGMaster/Theme Cel");
        var themeUnlit = Shader.Find("BGMaster/Theme Unlit");
        var celMats = renderers.SelectMany(r => r.sharedMaterials).Where(m => m && m.shader == cel).Distinct().ToList();
        var celState = celMats.ToDictionary(m => m, m => (w: m.GetFloat("_InkWidth"), c: m.GetColor("_InkColor"), p: m.GetShaderPassEnabled("SRPDefaultUnlit")));
        var unlitSwap = new Dictionary<Material, Material>();
        foreach (var m in renderers.SelectMany(r => r.sharedMaterials).Where(m => m && m.shader && m.shader.name == "Universal Render Pipeline/Unlit" && !Cards.Contains(m.name)).Distinct())
        {
            var t = new Material(themeUnlit) { name = m.name + " (Theme Unlit)" };
            t.SetTexture("_BaseMap", m.GetTexture("_BaseMap"));
            t.SetTextureScale("_BaseMap", m.GetTextureScale("_BaseMap"));
            t.SetTextureOffset("_BaseMap", m.GetTextureOffset("_BaseMap"));
            var c = m.GetColor("_BaseColor");
            t.SetColor("_BaseColor", new Color(Mathf.GammaToLinearSpace(c.r), Mathf.GammaToLinearSpace(c.g), Mathf.GammaToLinearSpace(c.b), c.a));
            unlitSwap[m] = t;
        }

        void Apply(F f)
        {
            var so = new SerializedObject(rd);
            so.FindProperty("m_RenderingMode").intValue = f.HasFlag(F.Forward) ? 0 : mode;
            so.ApplyModifiedPropertiesWithoutUndo();
            if (ssao) ssao.SetActive(!f.HasFlag(F.NoSSAO));
            var ps = new SerializedObject(rp);
            ps.FindProperty("m_ShadowCascadeCount").intValue = f.HasFlag(F.HardShadows) ? 1 : cascades;
            ps.FindProperty("m_SoftShadowsSupported").boolValue = !f.HasFlag(F.HardShadows) && soft;
            ps.FindProperty("m_ShadowDistance").floatValue = f.HasFlag(F.Shadow100) ? 100f : distance;
            ps.ApplyModifiedPropertiesWithoutUndo();
            QualitySettings.renderPipeline = rp;
            camData.antialiasing = f.HasFlag(F.NoAA) ? AntialiasingMode.None : aa;
            if (ink) ink.enabled = !f.HasFlag(F.HullInk);
            foreach (var m in celMats)
            {
                bool on = f.HasFlag(F.HullInk) && !NoInk.Contains(m.name);
                m.SetFloat("_InkWidth", on ? 2.1f : celState[m].w);
                m.SetColor("_InkColor", on ? new Color(.20f, .15f, .25f, 1f) : celState[m].c);
                m.SetShaderPassEnabled("SRPDefaultUnlit", f.HasFlag(F.HullInk) ? on : celState[m].p);
            }
            foreach (var r in renderers)
            {
                r.enabled = enabled[r] && !(f.HasFlag(F.NoCards) && r.sharedMaterials.Any(m => m && Cards.Contains(m.name)));
                r.sharedMaterials = f.HasFlag(F.ThemeUnlit)
                    ? shared[r].Select(m => m && unlitSwap.TryGetValue(m, out var t) ? t : m).ToArray()
                    : shared[r];
            }
        }

        var shots = new (string name, F f)[]
        {
            ("A0_approved", F.None), ("A1_approved_again", F.None),
            ("1_forward", F.Forward), ("2_hard_shadows_1_cascade", F.HardShadows), ("3_shadow_distance_100", F.Shadow100),
            ("4_no_aa", F.NoAA), ("5_no_ssao", F.NoSSAO), ("6_hull_outline", F.HullInk), ("7_no_cards", F.NoCards),
            ("8_theme_unlit_glows", F.ThemeUnlit), ("9_all_game", F.Game),
        };
        try
        {
            foreach (var (name, f) in shots)
            {
                Apply(f);
                CityDreamBuilder.Capture(cam, Path.Combine(dir, name + ".png"), 1920, 1080);
                Debug.Log($"[CityDreamParity] {name}: {f}");
            }
        }
        finally
        {
            Apply(F.None);
            QualitySettings.renderPipeline = originalRp;
            camData.antialiasing = aa;
            if (ink) ink.enabled = true;
            foreach (var r in renderers) { r.sharedMaterials = shared[r]; r.enabled = enabled[r]; }
            foreach (var t in unlitSwap.Values) UnityEngine.Object.DestroyImmediate(t);
            AssetDatabase.DeleteAsset(Temp);
        }
        Debug.Log($"[CityDreamParity] captures in {dir} (pipeline {rpPath}: Forward+ {mode == 2}, {cascades} cascades, soft {soft}, {distance} m; SSAO {(ssao ? "found" : "none")}; {celMats.Count} Theme Cel materials, {unlitSwap.Count} URP Unlit glows)");
    }
}
