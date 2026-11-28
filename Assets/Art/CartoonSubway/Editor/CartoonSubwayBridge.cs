using System.IO;
using UnityEditor;
using UnityEngine;

// Command channel for the CartoonSubway theme while the user has the project open: drop an empty file into
// Library/CartoonSubwayBridge/:  subrebuild (rebuild + stills) | subvideo (rebuild + stills + intro/outro frames) | subopen
// Only these fixed commands exist; nothing from the file contents is executed.
[InitializeOnLoad]
static class CartoonSubwayBridge
{
    const string Dir = "Library/CartoonSubwayBridge";
    static double nextPoll;
    static int pending;   // 0 none, 1 rebuild, 2 rebuild + video

    static CartoonSubwayBridge()
    {
        EditorApplication.update += Poll;
        Debug.Log("[CartoonSubwayBridge] ready");
    }

    static void Poll()
    {
        if (pending > 0 && !EditorApplication.isPlayingOrWillChangePlaymode && !EditorApplication.isCompiling)
        {
            bool video = pending == 2; pending = 0;
            try { CartoonSubwayBuilder.Rebuild(video); Debug.Log("[CartoonSubwayBridge] rebuild done"); }
            catch (System.Exception e) { Debug.LogException(e); Debug.Log("[CartoonSubwayBridge] rebuild failed"); }
        }
        double now = EditorApplication.timeSinceStartup;
        if (now < nextPoll) return;
        nextPoll = now + 0.5;
        if (!Directory.Exists(Dir) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
        foreach (var file in Directory.GetFiles(Dir, "*.cmd"))
        {
            string cmd = Path.GetFileNameWithoutExtension(file);
            File.Delete(file);
            switch (cmd)
            {
                case "subrebuild": pending = 1; if (EditorApplication.isPlaying) EditorApplication.isPlaying = false; break;
                case "subvideo": pending = 2; if (EditorApplication.isPlaying) EditorApplication.isPlaying = false; break;
                case "subopen": if (!EditorApplication.isPlaying) CartoonSubwayBuilder.OpenInEditor(); break;
                default: Debug.LogWarning($"[CartoonSubwayBridge] unknown command '{cmd}'"); continue;
            }
            Debug.Log($"[CartoonSubwayBridge] {cmd}");
        }
    }
}
