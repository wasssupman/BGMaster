using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

// Command channel for the ModernCity theme in a running editor (theme-local; the shared FestivalBridge is untouched).
// Drop an empty file into Library/ModernCityBridge/:
//   build.cmd  : ModernCityBuilder.BuildAll (scene, timelines, captures), then reopen the scene that was open before
//   video.cmd  : the same plus 20 fps frames of the intro and outro (Library/ModernCityBridge/frames_<stamp>/)
//   status.cmd : log the open scene and whether it has unsaved changes
// Refuses (logs and does nothing) while playing or while any open scene has unsaved changes. Results go to the
// editor log and Library/ModernCityBridge/last.txt. Only these fixed commands exist; file contents are ignored.
[InitializeOnLoad]
static class ModernCityBridge
{
    const string Dir = "Library/ModernCityBridge";
    static double next;

    static ModernCityBridge() => EditorApplication.update += Poll;

    static void Report(string text)
    {
        Directory.CreateDirectory(Dir);
        File.WriteAllText(Path.Combine(Dir, "last.txt"), text + "\n");
        Debug.Log("[ModernCityBridge] " + text);
    }

    static void Poll()
    {
        if (EditorApplication.timeSinceStartup < next) return;
        next = EditorApplication.timeSinceStartup + 1.0;
        if (!Directory.Exists(Dir)) return;
        foreach (var cmd in new[] { "status", "build", "video" })
        {
            string file = Path.Combine(Dir, cmd + ".cmd");
            if (!File.Exists(file)) continue;
            File.Delete(file);
            Run(cmd);
        }
    }

    static void Run(string cmd)
    {
        var active = SceneManager.GetActiveScene();
        bool dirty = false;
        for (int i = 0; i < SceneManager.sceneCount; i++) dirty |= SceneManager.GetSceneAt(i).isDirty;
        if (cmd == "status")
        {
            Report($"status: open '{active.path}', dirty={dirty}, playing={EditorApplication.isPlaying}, compiling={EditorApplication.isCompiling}");
            return;
        }
        if (EditorApplication.isPlayingOrWillChangePlaymode || dirty)
        {
            Report($"{cmd} refused: playing={EditorApplication.isPlaying}, unsaved changes={dirty} in '{active.path}'");
            return;
        }
        string back = active.path;
        try
        {
            string stamp = ModernCityBuilder.BuildAll(cmd == "video");
            Report($"{cmd} done: stamp {stamp}");
        }
        catch (System.Exception e)
        {
            Debug.LogException(e);
            Report($"{cmd} failed: {e.GetType().Name}: {e.Message}");
        }
        finally
        {
            if (!string.IsNullOrEmpty(back) && back != ModernCityBuilder.ScenePath && File.Exists(back))
                EditorSceneManager.OpenScene(back, OpenSceneMode.Single);
        }
    }
}
