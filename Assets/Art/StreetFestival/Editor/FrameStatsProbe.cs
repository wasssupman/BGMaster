using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Per-frame rendering cost of the art scenes, as the Game view Stats overlay reports it (UnityStats: every pass of
// the frame - depth/normals prepass, shadows, forward). Each scene is played with only the Game view maximised, then
// 120 editor ticks are sampled after a 1.5 s warm-up. Start with the bridge command "frames".
[InitializeOnLoad]
public static class FrameStatsProbe
{
    static readonly string[] Scenes =
    {
        "Assets/Scenes/ApricotHarbor.unity",
        "Assets/Scenes/ApricotHarborPlaza.unity",
        "Assets/Scenes/StreetFestival.unity",
        "Assets/Scenes/CityFestival.unity",
    };
    static int scene = -1, phase, run;
    static double started;
    static readonly List<long[]> samples = new();
    static EditorWindow game;

    // UnityStats members differ between editor versions: read them by name, -1 when absent.
    static readonly string[] Fields = { "vertices", "triangles", "drawCalls", "batches", "setPassCalls", "shadowCasters" };
    static long Read(string name)
    {
        var p = typeof(UnityStats).GetProperty(name, System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public);
        return p == null ? -1 : System.Convert.ToInt64(p.GetValue(null));
    }

    static FrameStatsProbe()
    {
        EditorApplication.update += Tick;
        if (!SessionState.GetBool("FrameStatsProbe.listed", false))
        {
            SessionState.SetBool("FrameStatsProbe.listed", true);
            Debug.Log("[FrameStats] UnityStats members: " + string.Join(", ", typeof(UnityStats)
                .GetProperties(System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public).Select(p => p.Name)));
        }
    }

    public static void Begin()
    {
        if (scene >= 0) return;
        run++;
        scene = 0;
        phase = 0;
    }

    static void Tick()
    {
        if (scene < 0) return;
        switch (phase)
        {
            case 0:
                if (EditorApplication.isPlayingOrWillChangePlaymode) { EditorApplication.isPlaying = false; return; }
                EditorSceneManager.OpenScene(Scenes[scene], OpenSceneMode.Single);
                var type = typeof(EditorWindow).Assembly.GetType("UnityEditor.GameView");
                game = EditorWindow.GetWindow(type);
                game.maximized = true;                  // nothing else renders while sampling
                game.Focus();
                started = -1;
                EditorApplication.isPlaying = true;
                phase = 1;
                break;
            case 1:
                if (!EditorApplication.isPlaying) return;
                if (started < 0) started = EditorApplication.timeSinceStartup;
                if (EditorApplication.timeSinceStartup - started < 1.5) return;
                samples.Clear();
                phase = 2;
                break;
            case 2:
                samples.Add(Fields.Select(Read).ToArray());
                if (samples.Count < 120) return;
                var cols = Fields.Select((f, i) => $"{f}={(long)samples.Average(s => s[i])} (max {samples.Max(s => s[i])})");
                Debug.Log($"[FrameStats] run={run} scene={System.IO.Path.GetFileNameWithoutExtension(Scenes[scene])} " + string.Join(" ", cols));
                EditorApplication.isPlaying = false;
                phase = 3;
                break;
            case 3:
                if (EditorApplication.isPlayingOrWillChangePlaymode) return;
                if (++scene < Scenes.Length) { phase = 0; return; }
                scene = -1;
                if (game) game.maximized = false;
                Debug.Log($"[FrameStats] run={run} done");
                break;
        }
    }
}
