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
//   camdefaults : apply BattleCameraDefaults to the battle scenes (Street / City Festival, Apricot Harbor plaza):
//                 before/after captures into each theme's Renders/, Brain on, scene saved; refuses if a scene is dirty
//   camcapture : the same sequence without changing anything (captures only)
//   camdump : log the open scene's cameras (Camera, CinemachineBrain, CinemachineCamera lens, framing) and the Scene view camera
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

    static string V(Vector3 v) => $"({v.x:R}, {v.y:R}, {v.z:R})";
    static string Q(Quaternion q) => $"({q.x:R}, {q.y:R}, {q.z:R}, {q.w:R})";

    static readonly (string scene, string renders)[] BattleScenes =
    {
        ("Assets/Scenes/StreetFestival.unity", "ArtSource/StreetFestival/Renders"),
        ("Assets/Scenes/CityFestival.unity", "ArtSource/CityFestival/Renders"),
        ("Assets/Scenes/ApricotHarborPlaza.unity", "ArtSource/ApricotHarbor/Renders"),
    };

    // Runs over editor updates: a scene rendered in the same tick it was opened comes out black (volumes and
    // light jobs are not ready yet), so each scene gets a short settle time before every capture.
    static System.Collections.Generic.Queue<System.Action> camSteps;
    static double camNext;

    static void ApplyCameraDefaults(bool apply)
    {
        for (int i = 0; i < SceneManager.sceneCount; i++)
            if (SceneManager.GetSceneAt(i).isDirty)
            {
                Debug.LogWarning($"[FestivalBridge] camdefaults refused: '{SceneManager.GetSceneAt(i).path}' has unsaved changes - save it first");
                return;
            }
        string back = SceneManager.GetActiveScene().path;
        string stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        camSteps = new System.Collections.Generic.Queue<System.Action>();
        foreach (var (scenePath, renders) in BattleScenes)
        {
            string key = Path.GetFileNameWithoutExtension(scenePath);
            camSteps.Enqueue(() => UnityEditor.SceneManagement.EditorSceneManager.OpenScene(scenePath));
            if (apply)
            {
                camSteps.Enqueue(() => { if (Camera.main) ThemeSceneBuilder.CaptureCamera(Camera.main, Path.Combine(renders, $"camera_before_{key}_{stamp}.png")); });
                camSteps.Enqueue(() =>
                {
                    var cam = Camera.main;
                    if (!cam) { Debug.LogWarning($"[FestivalBridge] camdefaults: no Main Camera in {scenePath}"); return; }
                    BattleCameraDefaults.ApplyTo(cam);
                    var brain = cam.GetComponent<Unity.Cinemachine.CinemachineBrain>();
                    if (brain) brain.enabled = true;
                    foreach (var v in Object.FindObjectsByType<Unity.Cinemachine.CinemachineCamera>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                        BattleCameraDefaults.ApplyTo(v);
                    var scene = SceneManager.GetActiveScene();
                    UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(scene);
                    UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene);
                });
            }
            camSteps.Enqueue(() =>
            {
                if (Camera.main) ThemeSceneBuilder.CaptureCamera(Camera.main, Path.Combine(renders, $"camera_after_{key}_{stamp}.png"));
                Debug.Log($"[FestivalBridge] camdefaults {scenePath} done");
            });
        }
        camSteps.Enqueue(() =>
        {
            if (!string.IsNullOrEmpty(back)) UnityEditor.SceneManagement.EditorSceneManager.OpenScene(back);
            Debug.Log("[FestivalBridge] camdefaults finished");
        });
        camNext = EditorApplication.timeSinceStartup;
    }

    static void StepCameraDefaults(double now)
    {
        if (camSteps == null || camSteps.Count == 0 || now < camNext) return;
        camSteps.Dequeue()();
        camNext = now + 1.5;                       // settle time before the next step
        SceneView.RepaintAll();
        UnityEditorInternal.InternalEditorUtility.RepaintAllViews();
    }

    // Every camera the open scene defines, with the values a scene builder would need to reproduce it.
    static void LogCameras()
    {
        var sb = new System.Text.StringBuilder($"[FestivalBridge] camdump scene={SceneManager.GetActiveScene().path}");
        foreach (var c in Object.FindObjectsByType<Camera>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            var tr = c.transform;
            var brain = c.GetComponent<Unity.Cinemachine.CinemachineBrain>();
            sb.Append($"\n  Camera '{c.name}' active={c.isActiveAndEnabled} pos={V(tr.position)} rot={Q(tr.rotation)} euler={V(tr.eulerAngles)} " +
                      $"ortho={c.orthographic} size={c.orthographicSize:R} fov={c.fieldOfView:R} near={c.nearClipPlane:R} far={c.farClipPlane:R} " +
                      $"brain={(brain ? (brain.enabled ? "on" : "off") : "none")}");
        }
        foreach (var v in Object.FindObjectsByType<Unity.Cinemachine.CinemachineCamera>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            var tr = v.transform; var l = v.Lens;
            sb.Append($"\n  CinemachineCamera '{v.name}' active={v.isActiveAndEnabled} pos={V(tr.position)} rot={Q(tr.rotation)} euler={V(tr.eulerAngles)} " +
                      $"lensOrtho={l.OrthographicSize:R} fov={l.FieldOfView:R} near={l.NearClipPlane:R} far={l.FarClipPlane:R}");
            var f = v.GetComponent<PlazaCameraFraming>();
            if (f)
            {
                var so = new SerializedObject(f);
                sb.Append($"\n    PlazaCameraFraming enabled={f.enabled} minHalfHeight={so.FindProperty("minimumHalfHeight").floatValue:R} " +
                          $"minHalfWidth={so.FindProperty("minimumHalfWidth").floatValue:R}");
            }
        }
        var sv = SceneView.lastActiveSceneView;
        if (sv)
        {
            var sc = sv.camera.transform;
            sb.Append($"\n  SceneView pivot={V(sv.pivot)} rot={Q(sv.rotation)} euler={V(sv.rotation.eulerAngles)} size={sv.size:R} ortho={sv.orthographic} " +
                      $"camPos={V(sc.position)} camOrthoSize={sv.camera.orthographicSize:R}");
        }
        Debug.Log(sb.ToString());
    }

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
        StepCameraDefaults(now);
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
                case "camdefaults":
                    if (!EditorApplication.isPlaying) ApplyCameraDefaults(true);
                    break;
                case "camcapture":          // after-captures only (no change), same settle-time sequence
                    if (!EditorApplication.isPlaying) ApplyCameraDefaults(false);
                    break;
                case "camdump":
                    LogCameras();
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
