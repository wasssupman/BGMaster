using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

// Tiny command channel so tooling outside the editor can drive the festival scene in a running editor.
// Drop an empty file named <command>.cmd into Library/FestivalBridge/ (not versioned; survives editor start,
// unlike Temp/, which Unity wipes on launch):
//   open | play | stop | status | stats | rebuild | capture   (capture = 8 Game-view frames into ArtSource/StreetFestival/Renders/play_NN.png)
//   rebuild leaves Play mode first, then runs StreetFestivalBuilder.Build (reimports the props, rebuilds the scene).
//   cityrebuild | cityopen : City Festival theme (CityFestivalBuilder)
//   frames : per-frame Game view stats of the three art scenes (FrameStatsProbe)
//   harborbefore | harborafter : leave Play mode, snapshot both harbor scenes (HarborMeshTools.Snapshot);
//   harborafter applies the shared-vertex import settings first. Ends with the harbor scene open.
// Only these fixed commands exist; nothing from the file contents is executed.
[InitializeOnLoad]
static class FestivalEditorBridge
{
    const string Dir = "Library/FestivalBridge";
    const string ScenePath = "Assets/Scenes/StreetFestival.unity";
    static double nextPoll, nextShot;
    static int shotsLeft, shotIndex;
    static bool pendingRebuild, pendingCity;
    static string pendingHarbor;

    static FestivalEditorBridge() => EditorApplication.update += Poll;

    // Vertex / triangle totals of every mesh in the open scene, as the GPU gets them (after import splits).
    static void LogStats()
    {
        long v = 0, t = 0; int n = 0;
        var perMesh = new System.Collections.Generic.Dictionary<string, (int verts, long tris, int count)>();
        foreach (var mf in Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
        {
            var m = mf.sharedMesh; if (!m) continue;
            long tris = 0; for (int i = 0; i < m.subMeshCount; i++) tris += m.GetIndexCount(i) / 3;
            v += m.vertexCount; t += tris; n++;
            perMesh.TryGetValue(m.name, out var e);
            perMesh[m.name] = (m.vertexCount, tris, e.count + 1);
        }
        var sb = new System.Text.StringBuilder($"[FestivalBridge] stats objects={n} verts={v} tris={t}");
        foreach (var kv in perMesh) sb.Append($"\n  {kv.Key} v={kv.Value.verts} t={kv.Value.tris} x{kv.Value.count}");
        Debug.Log(sb.ToString());
    }

    static void Poll()
    {
        double now = EditorApplication.timeSinceStartup;
        if (shotsLeft > 0 && now >= nextShot && EditorApplication.isPlaying)
        {
            string path = Path.Combine("ArtSource", "StreetFestival", "Renders", $"play_{shotIndex:00}.png");
            ScreenCapture.CaptureScreenshot(path);
            shotIndex++; shotsLeft--; nextShot = now + 0.25;
            if (shotsLeft == 0) Debug.Log("[FestivalBridge] capture done");
        }
        if (pendingRebuild && !EditorApplication.isPlayingOrWillChangePlaymode && !EditorApplication.isCompiling)
        {
            pendingRebuild = false;
            StreetFestivalBuilder.Build();
            Debug.Log("[FestivalBridge] rebuild done");
        }
        if (pendingCity && !EditorApplication.isPlayingOrWillChangePlaymode && !EditorApplication.isCompiling)
        {
            pendingCity = false;
            CityFestivalBuilder.Build();
            Debug.Log("[FestivalBridge] cityrebuild done");
        }
        if (pendingHarbor != null && !EditorApplication.isPlayingOrWillChangePlaymode && !EditorApplication.isCompiling)
        {
            string tag = pendingHarbor; pendingHarbor = null;
            if (tag == "after") HarborMeshTools.ApplySettings();
            HarborMeshTools.Snapshot(tag, () =>
            {
                UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Scenes/ApricotHarbor.unity");
                Debug.Log($"[FestivalBridge] harbor {tag} done");
            });
        }
        if (now < nextPoll) return;
        nextPoll = now + 0.5;
        if (!Directory.Exists(Dir) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
        foreach (var file in Directory.GetFiles(Dir, "*.cmd"))
        {
            string cmd = Path.GetFileNameWithoutExtension(file);
            File.Delete(file);
            switch (cmd)
            {
                case "open":
                    if (!EditorApplication.isPlaying) StreetFestivalBuilder.OpenInEditor();
                    break;
                case "play":
                    EditorApplication.isPaused = false;
                    if (EditorApplication.isPlaying) break;
                    // play whatever theme scene is open (cityopen + play plays the city); open the festival only if none is
                    if (string.IsNullOrEmpty(SceneManager.GetActiveScene().path)) StreetFestivalBuilder.OpenInEditor();
                    EditorApplication.EnterPlaymode();
                    break;
                case "status":
                    Debug.Log($"[FestivalBridge] status playing={EditorApplication.isPlaying} paused={EditorApplication.isPaused} " +
                              $"changing={EditorApplication.isPlayingOrWillChangePlaymode} focused={UnityEditorInternal.InternalEditorUtility.isApplicationActive} " +
                              $"scene={SceneManager.GetActiveScene().path} t={Time.time:F1}");
                    break;
                case "stop":
                    EditorApplication.isPlaying = false;
                    break;
                case "rebuild":
                    pendingRebuild = true;
                    if (EditorApplication.isPlaying) EditorApplication.isPlaying = false;
                    break;
                case "stats":
                    LogStats();
                    break;
                case "harborbefore":
                case "harborafter":
                    pendingHarbor = cmd.Substring(6);
                    if (EditorApplication.isPlaying) EditorApplication.isPlaying = false;
                    break;
                case "cityrebuild":             // CityFestivalBuilder.Build (leaves Play mode first)
                    pendingCity = true;
                    if (EditorApplication.isPlaying) EditorApplication.isPlaying = false;
                    break;
                case "cityopen":
                    if (!EditorApplication.isPlaying) CityFestivalBuilder.OpenInEditor();
                    break;
                case "framevariants":           // FrameVariantProbe: open scene, shadows / ink / particles toggled
                    FrameVariantProbe.Begin();
                    break;
                case "frames":                  // FrameStatsProbe: per-frame stats of the harbor, plaza and festival scenes
                    FrameStatsProbe.Begin();
                    break;
                case "capture":
                    shotsLeft = 8; shotIndex = 0; nextShot = now;
                    break;
                default:
                    Debug.LogWarning($"[FestivalBridge] unknown command '{cmd}'");
                    continue;
            }
            Debug.Log($"[FestivalBridge] {cmd}");
        }
    }
}
