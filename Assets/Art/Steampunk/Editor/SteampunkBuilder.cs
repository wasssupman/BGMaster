using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Builds Assets/Scenes/Steampunk.unity (steampunk airship dock) from the Blender export of ArtSource/Steampunk
// (steam_scene.py export()): Props/*.fbx + SteampunkLayout.json, through the shared ThemeSceneBuilder.
// Brief, zone map, gate log and evidence: ArtSource/Steampunk/PRODUCTION.md.
// The 7 landmarks and the cloud sea carry their own textures with real UVs (user rule 9), passed as
// ThemeSceneBuilder.Theme.ExtraMaterials; everything else uses the palette atlas (MAT_Steam_Colors / _Glow).
// There is no separate arena floor or street: the 29 x 12 arena is part of SM_DeckFloor (Plaza/Street left null).
// Menu: BGMaster/Steampunk/Rebuild Scene. Batch: -executeMethod SteampunkBuilder.BuildFromCommandLine
public static class SteampunkBuilder
{
    static ThemeSceneBuilder.LightSpec L(float r, float g, float b, float range, float intensity) =>
        new() { color = new Color(r, g, b), range = range, intensity = intensity };

    static ThemeSceneBuilder.ExtraMaterial X(string name, bool repeat = false) =>
        new() { mat = "MAT_Steam_" + name, tex = "T_Steam" + name + "_BC", wrap = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp };

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "Steampunk", Title = "Steampunk Airship Dock", Root = "Assets/Art/Steampunk", ScenePath = "Assets/Scenes/Steampunk.unity",
        LayoutFile = "SteampunkLayout.json", RendersDir = Path.Combine("ArtSource", "Steampunk", "Renders"),
        ColorsMat = "MAT_Steam_Colors", GlowMat = "MAT_Steam_Glow", PlazaMat = null, StreetMat = null,
        ConfettiMat = "MAT_Steam_Soot", MotesMat = "MAT_Steam_Motes", InkMat = "MAT_Steam_Ink", VolumeAsset = "SteampunkVolume",
        ColorsTex = "T_SteamColors_BC", PlazaTex = null, StreetTex = null,
        ExtraMaterials = new[]
        {
            X("Gondola"), X("Envelope"), X("BoilerHouse"), X("Crane"), X("MooringTower"), X("GasTankRack"),
            X("DeckFloor", repeat: true),          // 8 m plank tile over the whole deck (arena included)
            X("Clouds", repeat: true),             // painted cloud sea, 64 m tiling, below deck level
        },
        // socket kinds written by steam_props.py (LGT_<Kind>_nn). Ranges keep every pool off the arena floor:
        // south rail lanterns sit at y -7.8 (Unity z 7.8), 1.1 m high -> range 1.5 reaches the floor to z ~6.8;
        // the boiler glow stays on SM_BoilerFront (Blender 90 W / 0.9 m).
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Lamp"] = L(1f, .70f, .38f, 2.6f, 1.2f),       // tall gas lamps, low caged lamps (north rail), crane work lamp
            ["Lantern"] = L(1f, .68f, .36f, 1.5f, .5f),     // small caged lanterns on the south railing posts
            ["Boiler"] = L(1f, .58f, .28f, .9f, 1.0f),      // sight-glass glow on the boiler front
        },
        DefaultLight = "Lamp",
        Ambient = new Color(.42f, .40f, .54f), Background = new Color(.86f, .74f, .86f),   // peach-lavender late-afternoon sky
        // key = Blender LGT_Key_Sun: azimuth 200 (SSW), elevation 35, warm brass (Unity build 1 read too orange on the
        // deck and cloud sea with (1, .84, .62) x 1.15: warmth and intensity eased, saturation -4). Blender travel (0.28, 0.77, -0.57)
        // -> Unity (-x, z, -y). fest_kit culled hidden faces for this sun (steam_scene sets fest_kit.TO_SUN).
        KeyColor = new Color(1f, .90f, .76f), KeyIntensity = 1.05f, KeyDirection = new Vector3(-.280f, -.574f, -.770f),
        // rim = Blender LGT_Rim_Back: cool sky light from the north-east, edge separation, no shadows
        Rim = true, RimColor = new Color(.70f, .74f, 1f), RimIntensity = .3f, RimDirection = new Vector3(.3f, -.5f, .8f),
        // Apricot Harbor cel tints (HarborColors.mat: shade .43/.51/.78, mid .79/.84/.97), pushed cooler and deeper
        // per the G3 preview (MID .50/.54/1.0) and the G3 QA note on weak cool-shadow contrast
        Shade = new Color(.40f, .44f, .74f), Mid = new Color(.70f, .74f, .98f), Sun = new Color(1f, .97f, .88f),
        StreetSun = new Color(1f, .97f, .88f),
        Glow = 2.4f, Flicker = .10f, LightFlicker = .08f,                 // gas flames: a little flicker
        BloomThreshold = 1.0f, BloomIntensity = .6f, BloomScatter = .6f, BloomTint = new Color(1f, .90f, .75f),
        VignetteIntensity = .24f, VignetteSmoothness = .5f, VignetteColor = new Color(.20f, .14f, .26f),
        Contrast = 14f, PostSaturation = -4f,
        CelShader = "BGMaster/Theme Cel",   // Revision 3 (2026-11-27): first theme on the shared cel shader, same picture
        // ambience: the shared builder always makes "confetti" and "motes"; here they are a few drifting soot / ash
        // flakes and warm rising steam motes (no new shaders)
        ConfettiColors = new Color[] { new(.92f, .89f, .84f), new(.78f, .76f, .80f), new(.62f, .60f, .66f) },
        ConfettiRate = 2.5f,
        MotesName = "Steam Motes", MoteA = new Color(1f, .86f, .62f), MoteB = new Color(1f, .96f, .88f), MoteBoost = 1.4f,
        InkColor = new Color(.10f, .13f, .23f, 1f), InkWidth = 2.65f, InkCrease = .57f,   // Harbor Ink defaults
        NoShadow = new HashSet<string> { "SM_SteamExhaust", "SM_SteamStack", "SM_CalliopePuff", "SM_CloudSea",
                                         "SM_DistantAirship", "SM_MooringLines",
                                         "SM_PneumaticTube", "SM_TubeCapsule" },   // Rev 1 r3: the tube band read as a drawn south border
        BoundsLog = new[] { "SM_DeckFloor", "SM_Gondola", "SM_Envelope", "SM_BoilerFront", "SM_RailLantern" },
        ArenaName = "Battle Dock 29 x 12", KeyLightName = "Late Afternoon Sun", PostName = "Steampunk Post",
    };

    [MenuItem("BGMaster/Steampunk/Rebuild Scene")]
    public static void Build()
    {
        ThemeSceneBuilder.Build(Theme);
        AttachMotion();
    }

    // ------------------------------------------------------------------ Revision 1: ambient motion
    // The moving parts are separate props built around their pivot (steam_props.SPIN_PROPS); here each instance gets a
    // SteampunkMotion and loses its static flags (static batching would freeze it). Axes are Unity local axes of
    // the instance: Blender (x, y, z) -> Unity (-x, z, -y). Slow everywhere; south row and side strips <= 2-3 moving
    // at once; nothing over the arena moves. (Captures are taken inside the build, before this step: stills only.)
    struct M { public SteampunkMotion.Mode mode; public Vector3 axis, offset; public float speed, amplitude, period, hold, min, max; }

    static M Spin(Vector3 axis, float degPerSec) => new() { mode = SteampunkMotion.Mode.Spin, axis = axis, speed = degPerSec };
    static M Swing(Vector3 axis, float deg, float period, float hold) =>
        new() { mode = SteampunkMotion.Mode.Swing, axis = axis, amplitude = deg, period = period, hold = hold };
    static M Glow(float period, float min, float max) => new() { mode = SteampunkMotion.Mode.GlowPulse, period = period, min = min, max = max };

    static readonly Vector3 BlenderX = Vector3.left, BlenderY = Vector3.back, BlenderZ = Vector3.up;

    static readonly Dictionary<string, M[]> Motion = new()
    {
        ["SM_PropellerBlades"] = new[] { Spin(BlenderX, 90f), Spin(BlenderX, -90f) },
        ["SM_GovernorSpin"] = new[] { Spin(BlenderZ, 30f) },                 // Rev 1 r3: slow (left corner motion budget)
        ["SM_DialNeedle"] = new[] { new M { mode = SteampunkMotion.Mode.Wobble, axis = new Vector3(0f, .423f, .906f), amplitude = 5f, period = 9f } },   // Rev 1 r3: gentle tremble
        ["SM_FlowPaddle"] = new[] { Spin(BlenderZ, 160f) },
        ["SM_ArmillaryRing1"] = new[] { Spin(BlenderZ, 20f) },
        ["SM_ArmillaryRing2"] = new[] { Spin(BlenderX, -14f) },
        ["SM_ArmillaryRing3"] = new[] { Spin(BlenderY, 11f) },
        ["SM_GondolaGear"] = new[] { Spin(BlenderY, 40f), Spin(BlenderY, -40f), Spin(BlenderY, 40f) },
        // meshing pinions above the gears: other way round, 0.3 / 0.18 faster
        ["SM_GondolaPinion"] = new[] { Spin(BlenderY, -67f), Spin(BlenderY, 67f), Spin(BlenderY, -67f) },
        ["SM_CapstanFlywheel"] = new[] { Spin(BlenderZ, 35f), Spin(BlenderZ, -35f) },
        ["SM_CraneBigGear"] = new[] { Spin(BlenderY, 18f) },
        // now-and-then: semaphore arms raise 45 deg, telegraph lever, wind vane turns 50 deg
        // semaphore: both arms change pose together about every 10 s (cycle 20 s), timed between the calliope bursts
        ["SM_SemaphoreArm"] = new[] { Swing(Vector3.back, 45f, 20f, .25f), Swing(Vector3.back, 45f, 20f, .25f) },
        ["SM_TelegraphLever"] = new[] { Swing(BlenderX, 35f, 16f, .3f) },   // side lever, swings fore-aft
        ["SM_WindVane"] = new[] { Swing(BlenderZ, 20f, 14f, .4f) },          // small turn so the side profile stays to the camera
        // glowing gas: the tanks and glass segments fade in sequence (light pulse travelling toward the envelope)
        ["SM_GasTankRack"] = new[] { Glow(3.5f, .3f, .6f) },
        ["SM_GasGlass"] = new[] { Glow(3.5f, .3f, .6f), Glow(3.5f, .3f, .6f), Glow(3.5f, .3f, .6f) },
        ["SM_GasGlassV"] = new[] { Glow(3.5f, .3f, .6f), Glow(3.5f, .3f, .6f) },
        ["SM_SignalLamp"] = new[] { Glow(6f, .25f, .6f) },                   // slow fade, no blink
        // pneumatic capsules: 10 m at 0.8 m/s, 5 s pause at each receiver (Blender +-x -> Unity -+x)
        ["SM_TubeCapsule"] = new[]
        {
            new M { mode = SteampunkMotion.Mode.Slide, offset = new Vector3(-10f, 0f, 0f), speed = .8f, period = 5f },
            new M { mode = SteampunkMotion.Mode.Slide, offset = new Vector3(10f, 0f, 0f), speed = .8f, period = 5f },
        },
        // calliope: three short puffs one after another (each 1.2 s) once every 20 s, quiet otherwise
        ["SM_CalliopePuff"] = new[]
        {
            new M { mode = SteampunkMotion.Mode.Puff, period = 20f, hold = .06f, min = .05f, max = 1f },
            new M { mode = SteampunkMotion.Mode.Puff, period = 20f, hold = .06f, min = .05f, max = 1f },
            new M { mode = SteampunkMotion.Mode.Puff, period = 20f, hold = .06f, min = .05f, max = 1f },
        },
        ["SM_DistantAirship"] = new[] { new M { mode = SteampunkMotion.Mode.Drift, offset = new Vector3(-.3f, 0f, 0f), period = 60f } },   // very slow
    };

    // phase per instance (instances sorted by name): gas pulse runs tank -> glass x3 -> bridge legs
    static readonly Dictionary<string, float[]> Phase = new()
    {
        ["SM_GasTankRack"] = new[] { 0f },
        ["SM_GasGlass"] = new[] { .85f, .7f, .55f },        // GasGlass 01..03 = x -10.4, -7.0, -3.9
        ["SM_GasGlassV"] = new[] { .4f, .25f },             // legs x -1.35, +1.35
        ["SM_CalliopePuff"] = new[] { 0f, .94f, .88f },                // bursts at 0-1.2 s, 1.2-2.4 s, 2.4-3.6 s of every 20 s
        ["SM_SemaphoreArm"] = new[] { .055f, .055f },                    // pose changes at ~4-6.4 s and ~11.4-13.8 s: never with the puffs
        ["SM_TubeCapsule"] = new[] { 0f, .5f },
    };

    // Rev 1 r1 (QA 12): motion evidence - stills of the battle camera with the motion posed at several times
    // (Renders/rev1r1_motion_<stamp>_<t>.png); shader sway (lanterns) is not posed. Restores the parts afterwards.
    public static void CaptureMotionFrames(float[] times)
    {
        var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
        if (scene.path != Theme.ScenePath) EditorSceneManager.OpenScene(Theme.ScenePath, OpenSceneMode.Single);
        var parts = Object.FindObjectsByType<SteampunkMotion>(FindObjectsInactive.Exclude);
        var cam = Camera.main;
        if (!cam) { Debug.LogWarning("[Steampunk] no camera for motion frames"); return; }
        string stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        // pose log every 0.75 s over 7.5 s (the same SteampunkMotion.Apply the game's Update calls with Time.time):
        // capsule x, signal-lamp glow multiplier, semaphore arm angle, calliope puff scale
        for (float t = 0f; t <= 7.51f; t += .75f)
        {
            foreach (var c in parts) c.Apply(t);
            string Row(string prefix, System.Func<SteampunkMotion, string> f) =>
                string.Join(" ", parts.Where(m => m.name.StartsWith(prefix)).OrderBy(m => m.name).Select(f));
            Debug.Log($"[Steampunk] pose t={t:0.00}s capsules[{Row("TubeCapsule", m => m.transform.position.x.ToString("0.00"))}] " +
                      $"lampGlow[{Row("SignalLamp", m => m.CurrentGlow.ToString("0.000"))}] " +
                      $"semaphore[{Row("SemaphoreArm", m => m.transform.localEulerAngles.z.ToString("0.0"))}] " +
                      $"calliope[{Row("CalliopePuff", m => m.transform.localScale.x.ToString("0.00"))}]");
            foreach (var c in parts) c.Restore();
        }
        foreach (var t in times)
        {
            foreach (var c in parts) c.Apply(t);
            var path = Path.Combine(Theme.RendersDir, $"rev1r3_motion_{stamp}_{t:0.0}s.png");
            ThemeSceneBuilder.CaptureCamera(cam, path);
            Debug.Log($"[Steampunk] motion frame {path}");
            foreach (var c in parts) c.Restore();
        }
        Debug.Log($"[Steampunk] motion frames done ({parts.Length} moving parts)");
    }

    public static void AttachMotion()
    {
        var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
        if (scene.path != Theme.ScenePath || EditorApplication.isPlayingOrWillChangePlaymode) return;
        var found = new Dictionary<string, List<GameObject>>();
        foreach (var root in scene.GetRootGameObjects())
            foreach (var tr in root.GetComponentsInChildren<Transform>(true))
            {
                var go = tr.gameObject;
                if (!PrefabUtility.IsAnyPrefabInstanceRoot(go)) continue;
                var src = PrefabUtility.GetCorrespondingObjectFromSource(go);
                if (src == null || !Motion.ContainsKey(src.name)) continue;
                if (!found.TryGetValue(src.name, out var list)) found[src.name] = list = new List<GameObject>();
                list.Add(go);
            }
        int n = 0;
        foreach (var kv in found)
        {
            var specs = Motion[kv.Key];
            var list = kv.Value.OrderBy(g => g.name).ToList();
            for (int i = 0; i < list.Count; i++)
            {
                var go = list[i];
                var m = specs[Mathf.Min(i, specs.Length - 1)];
                var c = go.GetComponent<SteampunkMotion>() ?? go.AddComponent<SteampunkMotion>();
                c.mode = m.mode; c.axis = m.axis == Vector3.zero ? Vector3.up : m.axis; c.speed = m.speed;
                c.amplitude = m.amplitude; c.period = m.period > 0 ? m.period : 6f; c.hold = m.hold > 0 ? m.hold : .35f;
                c.min = m.min; c.max = m.max; c.offset = m.offset;
                c.phase = Phase.TryGetValue(kv.Key, out var ph) && i < ph.Length ? ph[i] : (i * .37f) % 1f;
                foreach (var t in go.GetComponentsInChildren<Transform>(true))
                    GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
                n++;
            }
        }
        // still of the game view with the motion posed at t = 0 (glow pulses dimmed, puffs between bursts); the build's own
        // capture above was taken before this step, so it shows every glow at full lamp strength
        var parts = Object.FindObjectsByType<SteampunkMotion>(FindObjectsInactive.Exclude);
        foreach (var c in parts) c.Apply(0f);
        var cam = Camera.main;
        if (cam)
        {
            var path = Path.Combine(Theme.RendersDir, $"unity_view_{System.DateTime.Now:yyyyMMdd-HHmmss}_motion.png");
            ThemeSceneBuilder.CaptureCamera(cam, path);
            Debug.Log($"[Steampunk] captured {path}");
        }
        foreach (var c in parts) c.Restore();
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene, Theme.ScenePath);
        Debug.Log($"[Steampunk] motion attached to {n} instances ({string.Join(", ", found.Select(kv => kv.Key + " x" + kv.Value.Count))})");
    }

    [MenuItem("BGMaster/Steampunk/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    public static void BuildFromCommandLine() => ThemeSceneBuilder.BuildFromCommandLine(Theme);
}

// Command channel for the steampunk theme, separate from FestivalEditorBridge (whose folder only takes its own
// fixed commands): drop an empty file into Library/SteampunkBridge/:
//   steamrebuild | steamopen | steamstats | steamframes | steammotionframes | steamprobe
//   steamframes: per-frame Game view stats (UnityStats) of the steampunk scene, 120 ticks after a 1.5 s warm-up,
//                the same method as FrameStatsProbe.
// Only these fixed commands exist; nothing from the file contents is executed.
[InitializeOnLoad]
static class SteampunkBridge
{
    const string Dir = "Library/SteampunkBridge";
    static double nextPoll, started;
    static bool pendingBuild;
    static int framePhase = -1, probePhase = -1, probeSamples;
    static double probeNext;
    static EditorWindow game;
    static readonly List<long[]> samples = new();
    static readonly string[] Fields = { "vertices", "triangles", "drawCalls", "batches", "setPassCalls", "shadowCasters" };

    static SteampunkBridge() => EditorApplication.update += Poll;

    static long Read(string name)
    {
        var p = typeof(UnityStats).GetProperty(name, System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public);
        return p == null ? -1 : System.Convert.ToInt64(p.GetValue(null));
    }

    static void Stats()
    {
        long v = 0, t = 0; int n = 0;
        foreach (var mf in Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude))
        {
            var m = mf.sharedMesh; if (!m) continue;
            for (int i = 0; i < m.subMeshCount; i++) t += m.GetIndexCount(i) / 3;
            v += m.vertexCount; n++;
        }
        Debug.Log($"[SteampunkBridge] stats scene={UnityEngine.SceneManagement.SceneManager.GetActiveScene().path} objects={n} verts={v} tris={t}");
    }

    static void Frames()
    {
        switch (framePhase)
        {
            case 0:
                if (EditorApplication.isPlayingOrWillChangePlaymode) { EditorApplication.isPlaying = false; return; }
                EditorSceneManager.OpenScene(SteampunkBuilder.Theme.ScenePath, OpenSceneMode.Single);
                game = EditorWindow.GetWindow(typeof(EditorWindow).Assembly.GetType("UnityEditor.GameView"));
                game.maximized = true; game.Focus();
                started = -1;
                EditorApplication.isPlaying = true;
                framePhase = 1;
                break;
            case 1:
                if (!EditorApplication.isPlaying) return;
                if (started < 0) started = EditorApplication.timeSinceStartup;
                if (EditorApplication.timeSinceStartup - started < 1.5) return;
                samples.Clear(); framePhase = 2;
                break;
            case 2:
                samples.Add(Fields.Select(Read).ToArray());
                if (samples.Count < 120) return;
                var cols = Fields.Select((f, i) => $"{f}={(long)samples.Average(s => s[i])} (max {samples.Max(s => s[i])})");
                Debug.Log("[SteampunkBridge] frames scene=Steampunk " + string.Join(" ", cols));
                EditorApplication.isPlaying = false;
                framePhase = 3;
                break;
            case 3:
                if (EditorApplication.isPlayingOrWillChangePlaymode) return;
                if (game) game.maximized = false;
                framePhase = -1;
                Debug.Log("[SteampunkBridge] frames done");
                break;
        }
    }

    // steamprobe (Rev 1 r3, QA 6/7): Play mode, log every 0.75 s for 6 s the capsule positions, the signal-lamp glow
    // multiplier and the semaphore arm angle - evidence that Slide / GlowPulse / Swing run in the game.
    static void Probe()
    {
        switch (probePhase)
        {
            case 0:
                if (EditorApplication.isPlayingOrWillChangePlaymode) { EditorApplication.isPlaying = false; return; }
                EditorSceneManager.OpenScene(SteampunkBuilder.Theme.ScenePath, OpenSceneMode.Single);
                started = -1; probeSamples = 0;
                EditorApplication.isPlaying = true;
                probePhase = 1;
                break;
            case 1:
                if (!EditorApplication.isPlaying) return;
                // the editor runs unfocused (the player loop only ticks on focus): queue player-loop updates so Time and
                // the SteampunkMotion.Update calls advance as they would in the focused game view
                EditorApplication.QueuePlayerLoopUpdate();
                if (started < 0) { started = EditorApplication.timeSinceStartup; probeNext = started + 1.0; }
                if (EditorApplication.timeSinceStartup < probeNext) return;
                probeNext += .75;
                var parts = Object.FindObjectsByType<SteampunkMotion>(FindObjectsInactive.Exclude);
                var caps = parts.Where(m => m.name.StartsWith("TubeCapsule")).OrderBy(m => m.name)
                                .Select(m => $"{m.name} x={m.transform.position.x:0.00}");
                var lamp = parts.Where(m => m.name.StartsWith("SignalLamp")).Select(m => $"lamp glow x{m.CurrentGlow:0.000}");
                var arm = parts.Where(m => m.name.StartsWith("SemaphoreArm")).OrderBy(m => m.name)
                               .Select(m => $"{m.name} rotZ={m.transform.localEulerAngles.z:0.0}");
                Debug.Log($"[SteampunkBridge] probe t={Time.time:0.00}s " + string.Join(" | ", caps.Concat(lamp).Concat(arm)));
                if (++probeSamples >= 9) { EditorApplication.isPlaying = false; probePhase = 2; }
                break;
            case 2:
                if (EditorApplication.isPlayingOrWillChangePlaymode) return;
                probePhase = -1;
                Debug.Log("[SteampunkBridge] probe done");
                break;
        }
    }

    static void Poll()
    {
        if (framePhase >= 0) Frames();
        if (probePhase >= 0) Probe();
        if (pendingBuild && !EditorApplication.isPlayingOrWillChangePlaymode && !EditorApplication.isCompiling)
        {
            pendingBuild = false;
            SteampunkBuilder.Build();
            Debug.Log("[SteampunkBridge] steamrebuild done");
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
                case "steamrebuild":
                    pendingBuild = true;
                    if (EditorApplication.isPlaying) EditorApplication.isPlaying = false;
                    break;
                case "steamopen":
                    if (!EditorApplication.isPlaying) SteampunkBuilder.OpenInEditor();
                    break;
                case "steamstats":
                    Stats();
                    break;
                case "steamframes":
                    if (framePhase < 0) framePhase = 0;
                    break;
                case "steamprobe":
                    if (probePhase < 0 && framePhase < 0) probePhase = 0;
                    break;
                case "steammotionframes":
                    if (!EditorApplication.isPlaying) SteampunkBuilder.CaptureMotionFrames(new[] { 0f, 3f, 6f, 9f, 12f });
                    break;
                default:
                    Debug.LogWarning($"[SteampunkBridge] unknown command '{cmd}'");
                    continue;
            }
            Debug.Log($"[SteampunkBridge] {cmd}");
        }
    }
}
