using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Where do the per-frame vertices come from? Plays one scene and measures the Game view stats (UnityStats) while
// switching render features off one at a time: main-light shadows, the ink outline (HarborInkCamera, which asks
// URP for the depth/normals prepass) and the ambience particles. Changes are made in Play mode only, so leaving
// Play restores everything. Start with the bridge command "framevariants" (measures the open scene).
[InitializeOnLoad]
public static class FrameVariantProbe
{
    static readonly (string name, bool shadows, bool ink, bool particles)[] Variants =
    {
        ("all on", true, true, true),
        ("no shadows", false, true, true),
        ("no ink outline", true, false, true),
        ("no shadows + no ink", false, false, true),
        ("no shadows + no ink + no particles", false, false, false),
    };
    static readonly string[] Fields = { "vertices", "triangles", "drawCalls", "setPassCalls", "shadowCasters" };
    static int phase = -1, variant;
    static double t0;
    static readonly List<long[]> samples = new();
    static string scenePath;
    static readonly Dictionary<Light, LightShadows> shadowState = new();

    static FrameVariantProbe() => EditorApplication.update += Tick;

    public static void Begin()
    {
        if (phase >= 0) return;
        scenePath = UnityEngine.SceneManagement.SceneManager.GetActiveScene().path;
        variant = 0;
        phase = 0;
    }

    static long Read(string name)
    {
        var p = typeof(UnityStats).GetProperty(name, System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public);
        return p == null ? -1 : System.Convert.ToInt64(p.GetValue(null));
    }

    static void Apply((string name, bool shadows, bool ink, bool particles) v)
    {
        foreach (var l in Object.FindObjectsByType<Light>(FindObjectsSortMode.None))
        {
            if (l.type != LightType.Directional) continue;
            if (!shadowState.ContainsKey(l)) shadowState[l] = l.shadows;
            l.shadows = v.shadows ? shadowState[l] : LightShadows.None;
        }
        foreach (var ink in Object.FindObjectsByType<HarborInkCamera>(FindObjectsSortMode.None)) ink.enabled = v.ink;
        foreach (var r in Object.FindObjectsByType<ParticleSystemRenderer>(FindObjectsSortMode.None)) r.enabled = v.particles;
    }

    static void Tick()
    {
        if (phase < 0) return;
        switch (phase)
        {
            case 0:
                if (EditorApplication.isPlayingOrWillChangePlaymode) { EditorApplication.isPlaying = false; return; }
                var type = typeof(EditorWindow).Assembly.GetType("UnityEditor.GameView");
                var game = EditorWindow.GetWindow(type);
                game.maximized = true;
                game.Focus();
                shadowState.Clear();
                EditorApplication.isPlaying = true;
                t0 = -1; phase = 1;
                break;
            case 1:   // apply the variant, let a few frames settle
                if (!EditorApplication.isPlaying) return;
                if (t0 < 0) { Apply(Variants[variant]); t0 = EditorApplication.timeSinceStartup; }
                if (EditorApplication.timeSinceStartup - t0 < (variant == 0 ? 1.5 : 0.6)) return;
                samples.Clear(); phase = 2;
                break;
            case 2:
                samples.Add(Fields.Select(Read).ToArray());
                if (samples.Count < 90) return;
                var cols = Fields.Select((f, i) => $"{f}={(long)samples.Average(s => s[i])}");
                Debug.Log($"[FrameVariants] {System.IO.Path.GetFileNameWithoutExtension(scenePath)} | {Variants[variant].name} | " + string.Join(" ", cols));
                if (++variant < Variants.Length) { t0 = -1; phase = 1; return; }
                EditorApplication.isPlaying = false;
                phase = 3;
                break;
            case 3:
                if (EditorApplication.isPlayingOrWillChangePlaymode) return;
                var gt = typeof(EditorWindow).Assembly.GetType("UnityEditor.GameView");
                EditorWindow.GetWindow(gt).maximized = false;
                phase = -1;
                Debug.Log("[FrameVariants] done");
                break;
        }
    }
}
