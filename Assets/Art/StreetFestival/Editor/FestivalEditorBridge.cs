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
//   forestrebuild | open-ForestSpring : Forest Spring theme (ForestSpringBuilder.Build; refused while a scene has unsaved changes)
//   frames : per-frame Game view stats of the three art scenes (FrameStatsProbe)
//   camdefaults : apply BattleCameraDefaults to the battle scenes (Street / City Festival, Apricot Harbor plaza):
//                 before/after captures into each theme's Renders/, Brain on, scene saved; refuses if a scene is dirty
//   camcapture : the same sequence without changing anything (captures only)
//   celbefore | celafter : captures only (nothing changed or saved) of the scenes that use the Festival Cel shader
//                 (Street / City Festival, Steampunk) into each theme's Renders/keylight_<before|after>_<scene>_<stamp>.png
//   revbefore | revafter : capture only (nothing changed or saved) of the open theme scene into its Renders/revision_<before|after>_<scene>_<stamp>.png,
//                 logging the ink (HarborInkCamera) and sun shadow state; for theme-revision evidence
//   inkab : ink width A/B of the open theme scene (1.5 / 2 / 2.5 / 2.65 / 3 / 3.1 px at 1080p) into Renders/inkab_w<width>_<scene>_<stamp>.png;
//           the width is changed in memory and restored, nothing saved
//   celparity : Theme Cel parity check of the open theme scene: two captures as it is (their difference is the
//           frame-to-frame noise), then one with every Festival Cel material switched to Theme Cel in memory, into
//           Renders/celparity_<a1|a2|b>_<scene>_<stamp>.png; the shaders are restored, nothing saved
//   steamcelapply | citycelapply | streetcelapply : ThemeSceneBuilder.RefreshMaterials(<theme>) - writes the theme's
//           shader choice and material values to its material assets; the scene file is not touched
//   harborcelparity : the same check for the open harbor scene (Harbor Cel -> Theme Cel with HarborThemeCelValues)
//   open-Steampunk | open-ApricotHarborPlaza | open-ApricotHarbor : open that scene (refused with unsaved changes)
//   floorab : harbor plaza floor A/B - each PNG in Library/FestivalBridge/floor/ on the plaza floor in memory, one capture
//           each into ArtSource/ApricotHarbor/Renders/floorab_<name>_<scene>_<stamp>.png; nothing saved
//   harbor-removefishmongers : delete every object named Fishmonger from the open harbor plaza scene and save it
//   scenedirty : log whether the open scenes have unsaved changes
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
    static bool pendingRebuild, pendingCity, pendingForest;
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

    static readonly (string scene, string renders)[] CelScenes =
    {
        ("Assets/Scenes/StreetFestival.unity", "ArtSource/StreetFestival/Renders"),
        ("Assets/Scenes/CityFestival.unity", "ArtSource/CityFestival/Renders"),
        ("Assets/Scenes/Steampunk.unity", "ArtSource/Steampunk/Renders"),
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

    static void CaptureCelScenes(string label)
    {
        for (int i = 0; i < SceneManager.sceneCount; i++)
            if (SceneManager.GetSceneAt(i).isDirty)
            {
                Debug.LogWarning($"[FestivalBridge] cel{label} refused: '{SceneManager.GetSceneAt(i).path}' has unsaved changes - save it first");
                return;
            }
        string back = SceneManager.GetActiveScene().path;
        string stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        camSteps = new System.Collections.Generic.Queue<System.Action>();
        foreach (var (scenePath, renders) in CelScenes)
        {
            string key = Path.GetFileNameWithoutExtension(scenePath);
            camSteps.Enqueue(() => UnityEditor.SceneManagement.EditorSceneManager.OpenScene(scenePath));
            camSteps.Enqueue(() =>
            {
                string file = Path.Combine(renders, $"keylight_{label}_{key}_{stamp}.png");
                if (Camera.main) ThemeSceneBuilder.CaptureCamera(Camera.main, file);
                Debug.Log($"[FestivalBridge] cel{label} {file}");
            });
        }
        camSteps.Enqueue(() =>
        {
            if (!string.IsNullOrEmpty(back)) UnityEditor.SceneManagement.EditorSceneManager.OpenScene(back);
            Debug.Log($"[FestivalBridge] cel{label} finished");
        });
        camNext = EditorApplication.timeSinceStartup;
    }

    // theme-revision evidence: one capture of the open scene (if it is a known theme scene) through its main camera into
    // that theme's Renders/revision_<before|after>_<scene>_<stamp>.png. Nothing is changed or saved. Logs the ink and sun
    // shadow state with it (style guide S3 / S1 records).
    static void CaptureRevision(string label)
    {
        string scenePath = SceneManager.GetActiveScene().path;
        string renders = null;
        foreach (var (s, r) in BattleScenes) if (s == scenePath) renders = r;
        foreach (var (s, r) in CelScenes) if (s == scenePath) renders = r;
        if (renders == null) { Debug.LogWarning($"[FestivalBridge] rev{label} refused: '{scenePath}' is not a known theme scene"); return; }
        string key = Path.GetFileNameWithoutExtension(scenePath);
        string file = Path.Combine(renders, $"revision_{label}_{key}_{System.DateTime.Now:yyyyMMdd-HHmmss}.png");
        camSteps = new System.Collections.Generic.Queue<System.Action>();
        camSteps.Enqueue(() =>
        {
            var cam = Camera.main;
            if (!cam) { Debug.LogWarning($"[FestivalBridge] rev{label}: no Main Camera in {scenePath}"); return; }
            var ink = cam.GetComponent<HarborInkCamera>();
            var sb = new System.Text.StringBuilder($"[FestivalBridge] rev{label} {file} ink={(ink ? (ink.enabled ? "on" : "off") : "none")}");
            foreach (var l in Object.FindObjectsByType<Light>(FindObjectsSortMode.None))
                if (l.type == LightType.Directional) sb.Append($" sun '{l.name}' shadows={l.shadows}");
            ThemeSceneBuilder.CaptureCamera(cam, file);
            Debug.Log(sb.ToString());
        });
        camNext = EditorApplication.timeSinceStartup + 1.5;
    }

    // Ink width A/B (style guide S3, methods.md): captures of the open theme scene with the ink material's silhouette width
    // set to each test value in memory, into Renders/inkab_w<width>_<scene>_<stamp>.png. The original width is restored
    // after the last capture; nothing is saved.
    static readonly float[] InkAbWidths = { 1.5f, 2f, 2.5f, 2.65f, 3f, 3.1f };
    static void CaptureInkAB()
    {
        string scenePath = SceneManager.GetActiveScene().path;
        string renders = null;
        foreach (var (s, r) in BattleScenes) if (s == scenePath) renders = r;
        foreach (var (s, r) in CelScenes) if (s == scenePath) renders = r;
        var cam = Camera.main;
        var inkCam = cam ? cam.GetComponent<HarborInkCamera>() : null;
        var mat = inkCam ? new SerializedObject(inkCam).FindProperty("ink").objectReferenceValue as Material : null;
        if (renders == null || mat == null) { Debug.LogWarning($"[FestivalBridge] inkab refused: '{scenePath}' is not a theme scene with ink"); return; }
        string key = Path.GetFileNameWithoutExtension(scenePath);
        string stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        float original = mat.GetFloat("_Width");
        camSteps = new System.Collections.Generic.Queue<System.Action>();
        foreach (float w in InkAbWidths)
        {
            float width = w;
            camSteps.Enqueue(() => mat.SetFloat("_Width", width));
            camSteps.Enqueue(() =>
            {
                string file = Path.Combine(renders, $"inkab_w{width:0.00}_{key}_{stamp}.png");
                ThemeSceneBuilder.CaptureCamera(Camera.main, file);
                Debug.Log($"[FestivalBridge] inkab {file}");
            });
        }
        camSteps.Enqueue(() => { mat.SetFloat("_Width", original); Debug.Log($"[FestivalBridge] inkab finished, width restored to {original}"); });
        camNext = EditorApplication.timeSinceStartup + 1.0;
    }

    // Theme Cel parity (docs/style-improvement-plan.md section 4, step A): the shared shader must draw a Festival Cel
    // theme exactly as before. Captures a1 and a2 are the scene as it is (sway and flicker make two frames differ; that
    // difference is the noise floor); b has the Festival Cel materials on Theme Cel, in memory only.
    static void CaptureCelParity(string fromName = "BGMaster/Festival Cel", System.Action<Material> afterSwitch = null)
    {
        string scenePath = SceneManager.GetActiveScene().path;
        string renders = null;
        foreach (var (s, r) in BattleScenes) if (s == scenePath) renders = r;
        foreach (var (s, r) in CelScenes) if (s == scenePath) renders = r;
        var from = Shader.Find(fromName);
        var to = Shader.Find("BGMaster/Theme Cel");
        if (renders == null || !from || !to || !Camera.main)
        { Debug.LogWarning($"[FestivalBridge] celparity refused: scene '{scenePath}', {fromName} {(bool)from}, Theme Cel {(bool)to}"); return; }
        var mats = new System.Collections.Generic.HashSet<Material>();
        foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None))
            foreach (var m in r.sharedMaterials)
                if (m && m.shader == from) mats.Add(m);
        string key = Path.GetFileNameWithoutExtension(scenePath);
        string stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        void Shot(string tag)
        {
            string file = Path.Combine(renders, $"celparity_{tag}_{key}_{stamp}.png");
            ThemeSceneBuilder.CaptureCamera(Camera.main, file);
            Debug.Log($"[FestivalBridge] celparity {file}");
        }
        camSteps = new System.Collections.Generic.Queue<System.Action>();
        camSteps.Enqueue(() => Shot("a1"));
        camSteps.Enqueue(() => Shot("a2"));
        camSteps.Enqueue(() =>
        {
            foreach (var m in mats)
            {
                m.shader = to;
                ThemeCelDefaults(m, to, from);
                afterSwitch?.Invoke(m);
            }
        });
        camSteps.Enqueue(() => Shot("b"));
        camSteps.Enqueue(() =>
        {
            foreach (var m in mats) { m.shader = from; m.DisableKeyword("_WATER_GLINT"); m.DisableKeyword("_GLASS_STRIPES"); }
            Debug.Log($"[FestivalBridge] celparity finished: {mats.Count} materials switched from {fromName} and restored");
        });
        camNext = EditorApplication.timeSinceStartup + 1.0;
    }

    // properties the old shader does not have: the new shader's defaults (a material keeps stale values in memory)
    static void ThemeCelDefaults(Material m, Shader to, Shader from)
    {
        for (int i = 0; i < to.GetPropertyCount(); i++)
        {
            string n = to.GetPropertyName(i);
            if (from && from.FindPropertyIndex(n) >= 0) continue;
            switch (to.GetPropertyType(i))
            {
                case UnityEngine.Rendering.ShaderPropertyType.Color: m.SetColor(n, to.GetPropertyDefaultVectorValue(i)); break;
                case UnityEngine.Rendering.ShaderPropertyType.Vector: m.SetVector(n, to.GetPropertyDefaultVectorValue(i)); break;
                case UnityEngine.Rendering.ShaderPropertyType.Float:
                case UnityEngine.Rendering.ShaderPropertyType.Range: m.SetFloat(n, to.GetPropertyDefaultFloatValue(i)); break;
            }
        }
    }

    // Harbor Cel -> Theme Cel: the values that make Theme Cel draw what Harbor Cel draws. Harbor Cel's constants are
    // linear; colour properties are sRGB, hence .gamma. The material must already be on Theme Cel.
    // Reads _Water and _PaletteCells, which both shaders have.
    static void HarborThemeCelValues(Material m)
    {
        bool cells = m.GetFloat("_PaletteCells") > .5f, water = m.GetFloat("_Water") > .5f;
        m.SetColor("_ShadeFloor", new Color(.012f, .014f, .034f, 1f).gamma);
        m.SetColor("_Rim", new Color(.105f, .083f, .048f, 1f).gamma);
        m.SetColor("_GlassColor", new Color(.25f, .56f, .69f, 1f).gamma);
        m.SetColor("_WaterColor", new Color(.57f, .90f, .85f, 1f).gamma);
        m.SetFloat("_Saturation", 1.15f);
        m.SetFloat("_KeyResponse", 0f);                               // Harbor Cel ignores the light's colour and intensity
        m.SetVector("_Bands", new Vector4(.16f, .18f, .54f, .565f));
        m.SetFloat("_FacetMode", cells ? 1f : 2f);
        m.SetVector("_PaletteTile", new Vector4(3.87f, .06f, .05f, 1f));
        m.SetVector("_PaletteGrid", new Vector4(8f, 4f, 0f, 0f));
        m.SetFloat("_SwayAmount", 0f); m.SetFloat("_FlutterAmount", 0f);   // no vertex colour on the harbor meshes
        m.SetFloat("_LanternGain", 0f);                               // Harbor Cel has no point-light pools
        m.SetFloat("_Glass", 1f); m.EnableKeyword("_GLASS_STRIPES");
        m.SetVector("_GlassRect", new Vector4(.25f, .375f, .75f, 2f));  // Harbor Cel has no upper v limit
        if (water) m.EnableKeyword("_WATER_GLINT"); else m.DisableKeyword("_WATER_GLINT");
    }

    // Floor texture A/B of the harbor plaza: every PNG in Library/FestivalBridge/floor/ is loaded into memory, put on
    // Plaza/BlossomLimestone.mat for one capture (Renders/floorab_<name>_<scene>_<stamp>.png), then the original texture
    // is put back. Nothing is saved.
    static void CaptureFloorAB()
    {
        const string plaza = "Assets/Scenes/ApricotHarborPlaza.unity";
        var mat = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/ApricotHarbor/Plaza/BlossomLimestone.mat");
        string dir = Path.Combine(Dir, "floor");
        if (SceneManager.GetActiveScene().path != plaza || !mat || !Directory.Exists(dir) || !Camera.main)
        { Debug.LogWarning("[FestivalBridge] floorab refused: open the harbor plaza scene and put PNGs in Library/FestivalBridge/floor"); return; }
        var original = mat.GetTexture("_BaseMap");
        string renders = "ArtSource/ApricotHarbor/Renders";
        string stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        camSteps = new System.Collections.Generic.Queue<System.Action>();
        camSteps.Enqueue(() =>
        {
            string file = Path.Combine(renders, $"floorab_current_ApricotHarborPlaza_{stamp}.png");
            ThemeSceneBuilder.CaptureCamera(Camera.main, file);
            Debug.Log($"[FestivalBridge] floorab {file}");
        });
        foreach (var png in Directory.GetFiles(dir, "*.png"))
        {
            string path = png, name = Path.GetFileNameWithoutExtension(png);
            camSteps.Enqueue(() =>
            {
                var tex = new Texture2D(2, 2, TextureFormat.RGBA32, true, false);
                tex.LoadImage(File.ReadAllBytes(path));
                if (original) { tex.wrapMode = original.wrapMode; tex.filterMode = original.filterMode; tex.anisoLevel = original.anisoLevel; }
                tex.Apply(true);
                mat.SetTexture("_BaseMap", tex); mat.SetTexture("_MainTex", tex);
            });
            camSteps.Enqueue(() =>
            {
                string file = Path.Combine(renders, $"floorab_{name}_ApricotHarborPlaza_{stamp}.png");
                ThemeSceneBuilder.CaptureCamera(Camera.main, file);
                Debug.Log($"[FestivalBridge] floorab {file}");
            });
        }
        camSteps.Enqueue(() =>
        {
            mat.SetTexture("_BaseMap", original); mat.SetTexture("_MainTex", original);
            Debug.Log("[FestivalBridge] floorab finished, original floor texture restored");
        });
        camNext = EditorApplication.timeSinceStartup + 1.0;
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
        if (pendingForest && !EditorApplication.isPlayingOrWillChangePlaymode && !EditorApplication.isCompiling)
        {
            pendingForest = false;
            bool dirty = false;
            for (int si = 0; si < SceneManager.sceneCount; si++) dirty |= SceneManager.GetSceneAt(si).isDirty;
            if (dirty) Debug.LogWarning("[FestivalBridge] forestrebuild refused: a scene has unsaved changes - save it first");
            else
            {
                try { ForestSpringBuilder.Build(); Debug.Log("[FestivalBridge] forestrebuild done"); }
                catch (System.Exception e) { Debug.LogException(e); Debug.LogError("[FestivalBridge] forestrebuild FAILED"); }
            }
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
                case "forestrebuild":           // ForestSpringBuilder.Build (leaves Play mode first)
                    pendingForest = true;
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
                case "celbefore":
                case "celafter":
                    if (!EditorApplication.isPlaying) CaptureCelScenes(cmd.Substring(3));
                    break;
                case "revbefore":
                case "revafter":
                    if (!EditorApplication.isPlaying) CaptureRevision(cmd.Substring(3));
                    break;
                case "inkab":
                    if (!EditorApplication.isPlaying) CaptureInkAB();
                    break;
                case "celparity":
                    if (!EditorApplication.isPlaying) CaptureCelParity();
                    break;
                case "harborcelparity":     // the open harbor scene: Harbor Cel materials on Theme Cel with HarborThemeCelValues, in memory
                    if (!EditorApplication.isPlaying) CaptureCelParity("BGMaster/Harbor Cel", HarborThemeCelValues);
                    break;
                case "open-Steampunk":
                case "open-ForestSpring":
                case "open-ApricotHarborPlaza":
                case "open-ApricotHarbor":
                {
                    bool dirty = false;
                    for (int si = 0; si < SceneManager.sceneCount; si++) dirty |= SceneManager.GetSceneAt(si).isDirty;
                    if (dirty || EditorApplication.isPlaying) { Debug.LogWarning($"[FestivalBridge] {cmd} refused: unsaved scene changes or Play mode"); break; }
                    UnityEditor.SceneManagement.EditorSceneManager.OpenScene($"Assets/Scenes/{cmd.Substring(5)}.unity");
                    break;
                }
                case "steamcelapply":
                    if (!EditorApplication.isPlaying) ThemeSceneBuilder.RefreshMaterials(SteampunkBuilder.Theme);
                    break;
                case "citycelapply":
                    if (!EditorApplication.isPlaying) ThemeSceneBuilder.RefreshMaterials(CityFestivalBuilder.Theme);
                    break;
                case "streetcelapply":
                    if (!EditorApplication.isPlaying) ThemeSceneBuilder.RefreshMaterials(StreetFestivalBuilder.Theme);
                    break;
                case "floorab":
                    if (!EditorApplication.isPlaying) CaptureFloorAB();
                    break;
                case "harbor-removefishmongers":   // Apricot Harbor Revision 2: delete the person figures, save the plaza scene
                {
                    const string plaza = "Assets/Scenes/ApricotHarborPlaza.unity";
                    if (EditorApplication.isPlaying || SceneManager.GetActiveScene().path != plaza)
                    { Debug.LogWarning("[FestivalBridge] harbor-removefishmongers refused: open the harbor plaza scene, not in Play mode"); break; }
                    int removed = 0;
                    foreach (var t in Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                        if (t && t.name == "Fishmonger")
                        {
                            Debug.Log($"[FestivalBridge] removing Fishmonger at {V(t.position)} under '{(t.parent ? t.parent.name : "-")}'");
                            Object.DestroyImmediate(t.gameObject); removed++;
                        }
                    if (removed > 0) UnityEditor.SceneManagement.EditorSceneManager.SaveScene(SceneManager.GetActiveScene());
                    Debug.Log($"[FestivalBridge] harbor-removefishmongers removed {removed}, scene saved");
                    break;
                }
                case "scenedirty":
                    for (int si = 0; si < SceneManager.sceneCount; si++)
                        Debug.Log($"[FestivalBridge] scenedirty {SceneManager.GetSceneAt(si).path} dirty={SceneManager.GetSceneAt(si).isDirty}");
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
