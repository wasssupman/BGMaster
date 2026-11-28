using System.Collections.Generic;
using System.IO;
using System.Linq;
using Unity.Cinemachine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Rendering.Universal;
using UnityEngine.Timeline;

// Builds Assets/Scenes/CartoonSubway.unity (old underground transfer station, cel-shaded cartoon) from the Blender
// export of ArtSource/CartoonSubway (subway_scene.py export()): Props/*.fbx + CartoonSubwayLayout.json, through the
// shared ThemeSceneBuilder. Brief, world plan and log: ArtSource/CartoonSubway/PRODUCTION.md.
// Every mesh has real UVs into a painted texture (Codex paintings fitted by fit_textures.py), passed as ExtraMaterials;
// the glow parts use MAT_Sub_Glow on T_SubGlow_BC. Battle area 24 x 14 m (user).
// After the shared build: textures back to 2048, the light pool, the train rig, the intro / outro Timelines with
// Cinemachine shots, and time-stamped captures (battle view, one frame per shot, intro frames for a video).
// Menu: BGMaster/CartoonSubway/Rebuild Scene. Batch: -executeMethod CartoonSubwayBuilder.BuildFromCommandLine
public static class CartoonSubwayBuilder
{
    static ThemeSceneBuilder.LightSpec L(float r, float g, float b, float range, float intensity) =>
        new() { color = new Color(r, g, b), range = range, intensity = intensity };

    static ThemeSceneBuilder.ExtraMaterial X(string name, bool repeat, bool glow = false) =>
        new() { mat = "MAT_Sub_" + name, tex = "T_Sub" + name + "_BC", wrap = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp, glow = glow };

    const string Root = "Assets/Art/CartoonSubway";

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "CartoonSubway", Title = "Cartoon Subway Station", Root = Root, ScenePath = "Assets/Scenes/CartoonSubway.unity",
        LayoutFile = "CartoonSubwayLayout.json", RendersDir = Path.Combine("ArtSource", "CartoonSubway", "Renders"),
        ColorsMat = "MAT_Sub_Colors", GlowMat = "MAT_Sub_Glow", PlazaMat = null, StreetMat = null,
        ConfettiMat = "MAT_Sub_Dust", MotesMat = "MAT_Sub_Motes", InkMat = "MAT_Sub_Ink", VolumeAsset = "CartoonSubwayVolume",
        ColorsTex = "T_SubGlow_BC", PlazaTex = null, StreetTex = null,
        ExtraMaterials = new[]
        {
            X("FloorHero", false),                // the lit stage floor X -18 .. 18 (one painting)
            X("Floor", true), X("Edge", true), X("Wall", true), X("Track", true), X("Concrete", true), X("Tunnel", true),
            X("Column", false), X("Train", false), X("Props", false),
            X("Escalator", false),                // escalator tread + brass handrail strip (stairs, escalator)
            X("Interior", false, glow: true),     // car interior seen through the open doors: self-lit, gain set in After()
            X("Props2", false),                   // ticket machine, snack vending, news box, boxes, glass lift, name board, poster
            X("Signs", false, glow: true),        // green emergency exit sign: the third accent colour
        },
        // socket kinds written by subway_scene.py (LGT_<Kind>_nn)
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Fluo"] = L(.80f, .95f, 1f, 6.0f, 2.0f),      // hanging fluorescent fixtures, 4.2 m up
            ["Vend"] = L(1f, .58f, .28f, 3.2f, 1.0f),      // vending machines (smooth pools since 9d28655: lower gain)
            ["Car"] = L(1f, .84f, .58f, 2.6f, 1.5f),       // train interior spilling out of each open door onto the edge strip
            ["Head"] = L(1f, .92f, .70f, 16f, 6f),         // headlights (cinematic)
            ["Signal"] = L(1f, .25f, .2f, 2.5f, 1.5f),     // tunnel signal
            ["SignalGreen"] = L(.3f, 1f, .45f, 3.5f, 1.6f),   // green signals deep in the tunnels
            ["Strip"] = L(.82f, .95f, 1f, 4.5f, .9f),     // the fluorescent row over the train roof
            ["Exit"] = L(.3f, 1f, .5f, 3f, .9f),          // green exit sign
        },
        DefaultLight = "Fluo",
        Ambient = new Color(.36f, .40f, .52f), Background = new Color(.05f, .07f, .14f),   // navy instead of pure black
        // key: cool fluorescent overhead, a little from the camera side and screen left, so the columns and the train
        // throw short crisp shadows to the back right. Blender travel (0.25, 0.35, -0.9) -> Unity (-x, z, -y).
        KeyColor = new Color(.90f, .97f, 1f), KeyIntensity = 1.05f, KeyDirection = new Vector3(-.25f, -.90f, -.35f),
        Rim = true, RimColor = new Color(.55f, .70f, .85f), RimIntensity = .25f, RimDirection = new Vector3(.2f, -.4f, -.9f),
        // navy shadows, lifted (user: "너무 어둡다. 주변광이 더 밝게, 사물이 잘 보이는 조명으로"). Bug fixed here: the final
        // polish put a comment before Sun on this line, so Sun was black and every lit face went dark.
        Shade = new Color(.44f, .48f, .72f), Mid = new Color(.78f, .84f, .98f), Sun = new Color(1f, 1f, .98f),
        ShadeFloor = new Color(.05f, .06f, .09f),
        StreetSun = new Color(1f, 1f, .98f),
        Sway = 0f, Flutter = 0f,
        Glow = 2.2f, Flicker = .06f, LightFlicker = .22f,          // tired fluorescent tubes
        BloomThreshold = .95f, BloomIntensity = .7f, BloomScatter = .55f, BloomTint = new Color(.9f, .97f, 1f),
        VignetteIntensity = .34f, VignetteSmoothness = .5f, VignetteColor = new Color(.02f, .03f, .09f),
        Contrast = 10f, PostSaturation = 8f,
        ConfettiColors = new Color[] { new(.55f, .58f, .60f), new(.42f, .45f, .48f) },     // a few falling dust flakes
        ConfettiRate = 1.5f,
        MotesName = "Dust Motes", MoteA = new Color(.85f, .95f, 1f), MoteB = new Color(1f, 1f, 1f), MoteBoost = .9f,
        InkColor = new Color(.07f, .09f, .14f, 1f), InkWidth = 2.5f, InkCrease = .57f,
        NoShadow = new HashSet<string> { "SM_WorldGround", "SM_Catenary", "SM_Vault", "SM_Newspaper", "SM_PlatformFloor",
                                         "SM_TrackBed", "SM_PlatformEdge" },
        BoundsLog = new[] { "SM_PlatformFloor", "SM_TrainCar", "SM_StairBlock" },
        ArenaSize = new Vector2(24f, 14f),
        ArenaName = "Battle Area 24 x 14", KeyLightName = "Fluorescent Key", PostName = "Subway Post",
    };

    // ------------------------------------------------------------------ cinematic numbers (Blender metres, see PRODUCTION.md)
    // user 2026-11-28: no film-style camera cuts. The intro is the 5 s battle countdown seen through the battle camera:
    // the train runs in from the right, stops, the doors open and the car lights stay on.
    const float ArriveFrom = 70f;       // train front starts just right of the battle frame (Blender +X)
    const float ArriveTime = 3.6f;      // ease-out to a stop at the platform
    const float DoorOpen = 3.8f, DoorTime = .6f, DoorSlide = .55f;
    const float IntroEnd = 5f;          // the countdown
    const float OutroLength = 6f;       // doors close, the train leaves to the left (battle camera)
    const float DepartTo = 110f;

    static Vector3 U(float x, float y, float z) => new(-x, z, -y);                 // Blender -> Unity
    static Quaternion Look(Vector3 from, Vector3 to) => Quaternion.LookRotation(to - from, Vector3.up);

    [MenuItem("BGMaster/CartoonSubway/Rebuild Scene")]
    public static void Build()
    {
        ThemeSceneBuilder.Build(Theme);
        After(false);
    }

    public static void BuildFromCommandLine()
    {
        try { Rebuild(System.Environment.GetCommandLineArgs().Contains("-subwayVideo")); EditorApplication.Exit(0); }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }

    // full rebuild without the save prompt (bridge and batch): the scene is generated, nothing hand-made lives in it
    public static void Rebuild(bool video)
    {
        var m = typeof(ThemeSceneBuilder).GetMethod("BuildInternal", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static);
        m.Invoke(null, new object[] { Theme });
        After(video);
    }

    [MenuItem("BGMaster/CartoonSubway/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    // ------------------------------------------------------------------ after the shared build
    static void After(bool video)
    {
        // the shared builder caps extra textures at 1024; this theme paints up to 2048 per asset (user rule)
        foreach (var x in Theme.ExtraMaterials)
        {
            var ti = (TextureImporter)AssetImporter.GetAtPath($"{Root}/Textures/{x.tex}.png");
            if (ti.maxTextureSize != 2048) { ti.maxTextureSize = 2048; ti.SaveAndReimport(); }
        }
        // keep the scene the shared build left open: reopening it in batch mode leaves the volume stack unset and
        // every later render black (SetupColorLut colorAdjustments null)
        var interior = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/MAT_Sub_Interior.mat");
        if (interior) { interior.SetFloat("_Glow", 1.3f); interior.SetFloat("_Flicker", 0f); EditorUtility.SetDirty(interior); }
        var signs = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/MAT_Sub_Signs.mat");
        if (signs) { signs.SetFloat("_Glow", 1.25f); signs.SetFloat("_Flicker", 0f); EditorUtility.SetDirty(signs); }
        var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
        if (scene.path != Theme.ScenePath) scene = EditorSceneManager.OpenScene(Theme.ScenePath, OpenSceneMode.Single);
        var root = GameObject.Find(Theme.Title).transform;

        Light AddLight(string name, Transform parent, Vector3 pos, Color c, float intensity, float range, LightType type = LightType.Point)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.position = pos;
            var l = go.AddComponent<Light>();
            l.type = type; l.color = c; l.intensity = intensity; l.range = range;
            l.shadows = LightShadows.None; l.renderMode = LightRenderMode.ForcePixel;
            return l;
        }
        // the lit middle: the ceiling fluorescent row over the battle area (cut away for the camera), as light only.
        // Smooth pools since 9d28655: ~ +0.2 albedo in the middle, fading to the sides.
        var ceiling = new GameObject("Ceiling Strip Lights").transform;
        ceiling.SetParent(root, false);
        foreach (var x in new[] { -6f, 0f, 6f })    // low and short-ranged, so the light gathers in the middle
            AddLight("LGT_CeilingStrip", ceiling, U(x, .5f, 5f), new Color(.86f, .95f, 1f), 5f, 11f);
        // near trench: low trackside lamps on the near wall foot (out of frame), so the ballast, sleepers and the near
        // rail read in the dark foreground band
        var trench = new GameObject("Trackside Lights").transform;
        trench.SetParent(root, false);
        foreach (var x in new[] { -15f, -7.5f, 0f, 7.5f, 15f })
            AddLight("LGT_Trackside", trench, U(x, -11.7f, -.3f), new Color(.62f, .76f, 1f), 1.6f, 4.5f);
        // tunnels: dim navy fills so the cinematic never shows pure black (no fog in the shared shaders)
        var tunnelFill = new GameObject("Tunnel Fill Lights").transform;
        tunnelFill.SetParent(root, false);
        foreach (var x in new[] { 44f, 52f, 60f, 68f })
            foreach (var sx in new[] { 1f, -1f })
                AddLight("LGT_TunnelFill", tunnelFill, U(sx * x, 11.05f, 3.0f), new Color(.30f, .40f, .85f), 1.0f, 7f);

        // moving parts lose their static flags (static batching would freeze them)
        var train = root.Find("Train");
        var vault = root.Find("Cinematic Vault");
        var litter = root.Find("Litter");
        foreach (var g in new[] { train, vault, litter })
            if (g) foreach (var t in g.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);

        // train rig: an Animator parent so Timeline can drive the train group and its doors by path
        var rig = new GameObject("Train Rig");
        rig.transform.SetParent(root, false);
        train.SetParent(rig.transform, false);
        var animator = rig.AddComponent<Animator>();
        animator.applyRootMotion = false;
        if (vault)
        {
            // navy fills under the vault (cinematic only, they switch with it)
            foreach (var x in new[] { -24f, -8f, 8f, 24f })
                AddLight("LGT_VaultFill", vault, U(x, 0f, 6.8f), new Color(.32f, .42f, .90f), 1.5f, 12f);
            vault.gameObject.SetActive(false);
        }

        // warm light falling out of every open door onto the platform (a trapezoid per door): spots inside the
        // doorway, aimed out and down; they ride with the train and switch with the doors
        var doorLights = new GameObject("Door Lights").transform;
        doorLights.SetParent(train, false);
        foreach (Transform d in train)
        {
            if (!d.name.EndsWith("L") || !d.name.Contains("_Door")) continue;
            var r = train.Find(d.name.Substring(0, d.name.Length - 1) + "R");
            if (!r) continue;
            var c = (d.position + r.position) / 2f;
            var l = AddLight("LGT_Door", doorLights, new Vector3(c.x, 2.05f, c.z - .45f), new Color(1f, .70f, .40f), 3.2f, 7.5f, LightType.Spot);   // brighter scene: stronger so the warm pools still read
            l.transform.rotation = Quaternion.Euler(52f, 0f, 0f);    // out toward the platform (Unity +Z) and down
            l.spotAngle = 82f; l.innerSpotAngle = 40f;
        }

        // ---- looping prop motion (SubwayLoop, runtime): hanging boards and fixtures sway, one fixture hangs from a
        // snapped rod and swings, tired tubes flicker, three dying tubes by the stairs stutter, the vending machines
        // breathe. Pure functions of time: they loop for the whole fight.
        var all = root.GetComponentsInChildren<Transform>(true);
        Transform Inst(string n) => all.FirstOrDefault(t => t.name == n);
        IEnumerable<Transform> Prefixed(string p) => all.Where(t => t.name.StartsWith(p) && t.parent && t.parent.parent == root);
        int seq = 0;
        float Ph() => (seq++ * .37f) % 1f;
        SubwayLoop Loop(Transform t, SubwayLoop.Mode mode, float amp, float period)
        {
            var c = t.gameObject.AddComponent<SubwayLoop>();
            c.mode = mode; c.amplitude = amp; c.period = period; c.phase = Ph();
            foreach (var x in t.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(x.gameObject, 0);
            return c;
        }
        // Blender (x, y, z) local -> Unity local (-x, z, -y); hanging things pivot on their rod tops
        foreach (var n in new[] { "NameBoard_", "LedBoard_", "Clock_", "ExitSign_" })
            foreach (var t in Prefixed(n))
            { var c = Loop(t, SubwayLoop.Mode.Swing, 1.4f, 4.2f); c.pivot = new Vector3(0f, 6.5f, 0f); c.axis = Vector3.left; }
        foreach (var t in Prefixed("FluoFixture_"))
        { var c = Loop(t, SubwayLoop.Mode.Swing, .8f, 3.6f); c.pivot = new Vector3(0f, 7f, 0f); c.axis = Vector3.left; }
        foreach (var t in Prefixed("FluoFixtureBroken_"))
        {   // swings about its one remaining rod (Blender (-0.6, 0, 4.34), axis Blender Y)
            var c = Loop(t, SubwayLoop.Mode.Swing, 6f, 3.2f); c.pivot = new Vector3(.6f, 4.34f, 0f); c.axis = Vector3.back;
        }
        void Tube(string n, SubwayLoop.Mode mode, float period)
        {
            var f = Inst(n); if (!f) return;
            var l = f.GetComponentInChildren<Light>(true); if (!l) return;
            var c = Loop(l.transform, mode, 0f, period);
            c.lamp = l; c.glowRenderer = f.GetComponentInChildren<Renderer>();
        }
        foreach (var n in new[] { "FluoFixture_02", "FluoFixture_03", "FluoFixture_04" }) Tube(n, SubwayLoop.Mode.Dead, 6f);   // by the stairs
        foreach (var n in new[] { "FluoFixtureBroken_01", "FluoFixture_07", "FluoFixture_10" }) Tube(n, SubwayLoop.Mode.Flicker, 5f);
        foreach (var n in new[] { "VendingMachine_01", "VendingSnack_01" })
        {
            var f = Inst(n); var l = f ? f.GetComponentInChildren<Light>(true) : null;
            if (l) { var c = Loop(l.transform, SubwayLoop.Mode.Pulse, .18f, 2.8f); c.lamp = l; }
        }

        var battle = Object.FindAnyObjectByType<CinemachineCamera>();

        // ---- intro: the 5 s countdown in the battle view (no camera track: the battle camera stays)
        var intro = MakeTimeline("CartoonSubway_Intro", IntroEnd);
        var introDir = Director(root, "Intro Director", intro, true);
        var trainTrack = intro.CreateTrack<AnimationTrack>(null, "Train");
        introDir.SetGenericBinding(trainTrack, animator);
        var arrive = TrainClip(train, arrive: true);
        AssetDatabase.AddObjectToAsset(arrive, intro);
        var ac = trainTrack.CreateClip(arrive); ac.start = 0; ac.duration = IntroEnd;
        if (litter)
        {
            var litterAnim = litter.gameObject.AddComponent<Animator>();
            var lt = intro.CreateTrack<AnimationTrack>(null, "Newspapers");
            introDir.SetGenericBinding(lt, litterAnim);
            var lclip = LitterClip(litter);
            AssetDatabase.AddObjectToAsset(lclip, intro);
            var lc = lt.CreateClip(lclip); lc.start = 0; lc.duration = IntroEnd;
        }
        var dlTrack = intro.CreateTrack<ActivationTrack>(null, "Door lights on (stay on)");
        dlTrack.postPlaybackState = ActivationTrack.PostPlaybackState.Active;
        introDir.SetGenericBinding(dlTrack, doorLights.gameObject);
        var dlc = dlTrack.CreateDefaultClip(); dlc.start = DoorOpen; dlc.duration = IntroEnd - DoorOpen;

        // ---- outro (battle view): doors close, the train leaves to the left
        var outro = MakeTimeline("CartoonSubway_Outro", OutroLength);
        var outroDir = Director(root, "Outro Director", outro, false);
        var t2 = outro.CreateTrack<AnimationTrack>(null, "Train");
        outroDir.SetGenericBinding(t2, animator);
        var depart = TrainClip(train, arrive: false);
        AssetDatabase.AddObjectToAsset(depart, outro);
        var dc = t2.CreateClip(depart); dc.start = 0; dc.duration = OutroLength;
        var dl2 = outro.CreateTrack<ActivationTrack>(null, "Door lights off");
        dl2.postPlaybackState = ActivationTrack.PostPlaybackState.Inactive;
        outroDir.SetGenericBinding(dl2, doorLights.gameObject);
        var dlc2 = dl2.CreateDefaultClip(); dlc2.start = 0; dlc2.duration = .5f;
        AssetDatabase.SaveAssets();
        long verts = 0, tris = 0; int meshes = 0;
        foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
        {
            var mesh = mf.sharedMesh; if (!mesh) continue;
            meshes++; verts += mesh.vertexCount;
            for (int i = 0; i < mesh.subMeshCount; i++) tris += mesh.GetIndexCount(i) / 3;
        }
        Debug.Log($"[CartoonSubway] stats renderers={meshes} gpuVerts={verts} tris={tris} (vault and tunnels included)");
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene, Theme.ScenePath);

        Captures(root, introDir, outroDir, animator, battle, video);
        // leave the scene in the battle state
        introDir.time = IntroEnd - .05f; introDir.Evaluate();
        EditorSceneManager.SaveScene(scene, Theme.ScenePath);
        Debug.Log("[CartoonSubway] after-build done");
    }

    static TimelineAsset MakeTimeline(string name, float length)
    {
        string path = $"{Root}/{name}.playable";
        AssetDatabase.DeleteAsset(path);
        var tl = ScriptableObject.CreateInstance<TimelineAsset>();
        AssetDatabase.CreateAsset(tl, path);
        tl.durationMode = TimelineAsset.DurationMode.FixedLength;
        tl.fixedDuration = length;
        return tl;
    }

    static PlayableDirector Director(Transform root, string name, TimelineAsset tl, bool playOnAwake)
    {
        var go = new GameObject(name);
        go.transform.SetParent(root, false);
        var d = go.AddComponent<PlayableDirector>();
        d.playableAsset = tl;
        d.playOnAwake = playOnAwake;
        d.extrapolationMode = DirectorWrapMode.Hold;
        return d;
    }

    static void AddShot(TimelineAsset tl, CinemachineTrack track, PlayableDirector d, CinemachineVirtualCameraBase cam, float start, float end)
    {
        var clip = track.CreateClip<CinemachineShot>();
        clip.start = start; clip.duration = end - start;
        clip.displayName = cam.name;
        var shot = (CinemachineShot)clip.asset;
        shot.VirtualCamera.exposedName = GUID.Generate().ToString();
        d.SetReferenceValue(shot.VirtualCamera.exposedName, cam);
    }

    // Train group x (Unity -X = Blender +X) and the door leaves. Arrive: from 140 m up the right tunnel, ease-out stop
    // at ArriveTime, doors open. Depart: doors close, ease-in out to the left tunnel.
    static AnimationClip TrainClip(Transform train, bool arrive)
    {
        var clip = new AnimationClip { name = arrive ? "Train Arrive" : "Train Depart" };
        var x = new AnimationCurve();
        if (arrive)
        {
            for (int i = 0; i <= 16; i++)
            {
                float t = ArriveTime * i / 16f, k = 1f - t / ArriveTime;
                x.AddKey(new Keyframe(t, -ArriveFrom * k * k));      // Blender +140 -> Unity -140
            }
            x.AddKey(IntroEnd, 0f);
        }
        else
        {
            x.AddKey(0f, 0f); x.AddKey(1.0f, 0f);
            for (int i = 1; i <= 14; i++)
            {
                float t = 1f + (OutroLength - 1f) * i / 14f, k = (t - 1f) / (OutroLength - 1f);
                x.AddKey(new Keyframe(t, DepartTo * k * k));         // out toward Blender -X = Unity +X
            }
        }
        for (int i = 0; i < x.length; i++) AnimationUtility.SetKeyLeftTangentMode(x, i, AnimationUtility.TangentMode.Linear);
        for (int i = 0; i < x.length; i++) AnimationUtility.SetKeyRightTangentMode(x, i, AnimationUtility.TangentMode.Linear);
        string tp = train.name;
        clip.SetCurve(tp, typeof(Transform), "m_LocalPosition.x", x);
        clip.SetCurve(tp, typeof(Transform), "m_LocalPosition.y", AnimationCurve.Constant(0, 1, train.localPosition.y));
        clip.SetCurve(tp, typeof(Transform), "m_LocalPosition.z", AnimationCurve.Constant(0, 1, train.localPosition.z));
        foreach (Transform d in train)
        {
            if (!d.name.Contains("_Door")) continue;
            // left leaf (Blender -X) opens toward Unity +X
            float dir = d.name.EndsWith("L") ? 1f : -1f, x0 = d.localPosition.x, x1 = x0 + dir * DoorSlide;
            var c = arrive
                ? new AnimationCurve(new Keyframe(0, x0), new Keyframe(DoorOpen, x0), new Keyframe(DoorOpen + DoorTime, x1), new Keyframe(IntroEnd, x1))
                : new AnimationCurve(new Keyframe(0, x1), new Keyframe(.2f, x1), new Keyframe(.2f + DoorTime, x0), new Keyframe(OutroLength, x0));
            string p = tp + "/" + d.name;
            clip.SetCurve(p, typeof(Transform), "m_LocalPosition.x", c);
            clip.SetCurve(p, typeof(Transform), "m_LocalPosition.y", AnimationCurve.Constant(0, 1, d.localPosition.y));
            clip.SetCurve(p, typeof(Transform), "m_LocalPosition.z", AnimationCurve.Constant(0, 1, d.localPosition.z));
        }
        return clip;
    }

    // Newspaper sheets near the far edge: the braking train's wind lifts them (3.4 .. 6.6 s), they tumble along the
    // train's direction (Unity +X) and settle; the sheet by the near edge stays.
    static AnimationClip LitterClip(Transform litter)
    {
        var clip = new AnimationClip { name = "Newspapers Lift" };
        int k = 0;
        foreach (Transform p in litter)
        {
            var a = p.localPosition; var r = p.localEulerAngles;
            bool far = a.z < 0f;               // Unity -z = Blender +y (the train side)
            float t0 = .9f + .4f * k, t1 = t0 + 2.6f, drift = far ? 4.5f + 1.5f * k : 0f, lift = far ? .55f : 0f;
            AnimationCurve C(float v0, float vMid, float v1) => new(new Keyframe(0, v0), new Keyframe(t0, v0),
                new Keyframe((t0 + t1) / 2, vMid), new Keyframe(t1, v1), new Keyframe(IntroEnd, v1));
            string path = p.name;
            clip.SetCurve(path, typeof(Transform), "m_LocalPosition.x", C(a.x, a.x + drift * .55f, a.x + drift));
            clip.SetCurve(path, typeof(Transform), "m_LocalPosition.y", C(a.y, a.y + lift, a.y));
            clip.SetCurve(path, typeof(Transform), "m_LocalPosition.z", C(a.z, a.z + (far ? .6f : 0f), a.z + (far ? .9f : 0f)));
            clip.SetCurve(path, typeof(Transform), "localEulerAnglesRaw.x", C(r.x, r.x + (far ? 160f : 0f), r.x + (far ? 360f : 0f)));
            clip.SetCurve(path, typeof(Transform), "localEulerAnglesRaw.y", C(r.y, r.y + (far ? 70f : 0f), r.y + (far ? 140f : 0f)));
            clip.SetCurve(path, typeof(Transform), "localEulerAnglesRaw.z", C(r.z, r.z + (far ? 40f : 0f), r.z));
            if (far) k++;
        }
        return clip;
    }

    // ------------------------------------------------------------------ captures (time-stamped, never overwritten)
    // Everything through the battle camera: the countdown (0-5 s), the fight with the loops running, the outro.
    static void Captures(Transform root, PlayableDirector intro, PlayableDirector outro, Animator rig, CinemachineCamera battle, bool video)
    {
        string stamp = System.DateTime.Now.ToString("yyyyMMdd-HHmmss");
        string dir = Theme.RendersDir;
        var cam = Camera.main;
        cam.transform.SetPositionAndRotation(battle.transform.position, battle.transform.rotation);
        cam.fieldOfView = battle.Lens.FieldOfView;
        void Pose(PlayableDirector d, float t, float loopT) { d.time = t; d.Evaluate(); SubwayLoop.PoseAll(loopT); }
        void Shoot(string file) => ThemeSceneBuilder.CaptureCamera(cam, Path.Combine(dir, file));

        // the fight state: train standing, doors open, car lights on (just inside the clip end: at exactly the end
        // the door-light activation reads as over)
        Pose(intro, IntroEnd - .05f, 0f);
        Shoot($"unity_battle_{stamp}.png");
        foreach (var t in new[] { 0f, 1f, 2f, 3f, 4f, IntroEnd - .05f })
        {
            Pose(intro, t, t);
            Shoot($"countdown_{stamp}_{t:0.0}s.png");
            Debug.Log($"[CartoonSubway] countdown t={t:0.0} train x {rig.transform.GetChild(0).localPosition.x:0.0}");
        }
        foreach (var t in new[] { 1.5f, 3.5f })
        {
            Pose(outro, t, 20f + t);
            Shoot($"outro_{stamp}_{t:0.0}s.png");
        }

        // frames for a short video (12 fps, 960 x 540): countdown, 8 s of fight loops, outro
        if (video)
        {
            string fdir = Path.Combine(dir, $"frames_{stamp}");
            Directory.CreateDirectory(fdir);
            int n = 0;
            float clock = 0f, step = 1f / 12f;
            for (float t = 0; t <= IntroEnd - .05f; t += step, clock += step) { Pose(intro, t, clock); Render(cam, Path.Combine(fdir, $"f_{n++:0000}.png"), 960, 540); }
            for (float t = 0; t <= 8f; t += step, clock += step) { Pose(intro, IntroEnd - .05f, clock); Render(cam, Path.Combine(fdir, $"f_{n++:0000}.png"), 960, 540); }
            for (float t = 0; t <= OutroLength; t += step, clock += step) { Pose(outro, t, clock); Render(cam, Path.Combine(fdir, $"f_{n++:0000}.png"), 960, 540); }
            Debug.Log($"[CartoonSubway] video frames {n} -> {fdir}");
        }
        SubwayLoop.RestoreAll();
    }

    static void Render(Camera cam, string path, int W, int H)
    {
        var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        var prev = cam.targetTexture;
        cam.targetTexture = rt;
        var req = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
        if (UnityEngine.Rendering.RenderPipeline.SupportsRenderRequest(cam, req)) UnityEngine.Rendering.RenderPipeline.SubmitRenderRequest(cam, req);
        else cam.Render();
        var active = RenderTexture.active;
        RenderTexture.active = rt;
        var tex = new Texture2D(W, H, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, W, H), 0, 0); tex.Apply();
        RenderTexture.active = active;
        cam.targetTexture = prev;
        File.WriteAllBytes(path, tex.EncodeToPNG());
        Object.DestroyImmediate(tex); rt.Release(); Object.DestroyImmediate(rt);
    }
}
