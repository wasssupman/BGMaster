using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Timeline;

// ModernCity countdown entrance (project rule 2026-11-28): the battle camera stays fixed; during the 5 s countdown
// the hero object - the city bus - drives in from the left in the near lane and stops at the bus stop, and holds
// there. Looping props (ModernCityMotion): the green walk figures on the far signals blink, a van passes in the far
// lane now and then; the trees sway and the canal glints in the shader. No camera cuts.
internal static class ModernCityEntrance
{
    const string TimelinePath = ModernCityBuilder.Root + "/ModernCityEntrance.playable";
    const string ClipPrefix = "ModernCity Entrance / ";
    public const float Length = 5f, ArriveAt = 4.0f, DoorsOpen = 4.7f;
    const float HourAngle = 122f, MinuteAngle = 30f;     // clock at ~4:05 pm (Unity local z, clockwise from the front)

    static Transform Find(string name)
    {
        var root = GameObject.Find(ModernCityBuilder.Title);
        var t = root ? root.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == name) : null;
        if (!t) throw new InvalidOperationException($"ModernCity layout is missing '{name}'.");
        return t;
    }

    public static PlayableDirector Create()
    {
        Find("Clock hand hour").localRotation = Quaternion.Euler(0, 0, HourAngle);
        Find("Clock hand minute").localRotation = Quaternion.Euler(0, 0, MinuteAngle);

        // hero: the bus enters from just off screen left (Unity x 28 = Blender -28, its nose at the frame edge),
        // eases to a halt at the stop by 4 s, then both doors slide open (4.0-4.7 s) and stay open
        var bus = Find("Bus");
        ClearBatchingFlags(bus.gameObject);
        var doors = new[] { Find("Bus door rear"), Find("Bus door middle") };
        foreach (var d in doors)
        {
            ClearBatchingFlags(d.gameObject);
            d.SetParent(bus, true);
        }
        var old = GameObject.Find("Modern City Entrance");
        if (old) UnityEngine.Object.DestroyImmediate(old);
        var director = new GameObject("Modern City Entrance").AddComponent<PlayableDirector>();
        director.playOnAwake = true;
        director.extrapolationMode = DirectorWrapMode.Hold;
        var timeline = AssetDatabase.LoadAssetAtPath<TimelineAsset>(TimelinePath);
        if (!timeline)
        {
            timeline = ScriptableObject.CreateInstance<TimelineAsset>();
            AssetDatabase.CreateAsset(timeline, TimelinePath);
        }
        foreach (var track in timeline.GetRootTracks().ToArray()) timeline.DeleteTrack(track);
        foreach (var c in AssetDatabase.LoadAllAssetsAtPath(TimelinePath).OfType<AnimationClip>())
            UnityEngine.Object.DestroyImmediate(c, true);
        timeline.durationMode = TimelineAsset.DurationMode.FixedLength;
        timeline.fixedDuration = Length;
        director.playableAsset = timeline;

        var p = bus.localPosition;
        var clip = new AnimationClip { name = ClipPrefix + "Bus", frameRate = 30 };
        AssetDatabase.AddObjectToAsset(clip, timeline);
        var x = new AnimationCurve(new Keyframe(0f, 28f, 0f, -9.5f), new Keyframe(2.6f, 12.6f, -4.2f, -4.2f),
                                   new Keyframe(ArriveAt, p.x, 0f, 0f), new Keyframe(Length, p.x, 0f, 0f));
        AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", typeof(Transform), "m_LocalPosition.x"), x);
        AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", typeof(Transform), "m_LocalPosition.y"),
            AnimationCurve.Constant(0, Length, p.y));
        AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", typeof(Transform), "m_LocalPosition.z"),
            AnimationCurve.Constant(0, Length, p.z));
        if (!bus.TryGetComponent(out Animator animator)) animator = bus.gameObject.AddComponent<Animator>();
        var trackA = timeline.CreateTrack<AnimationTrack>(null, "Bus pulls in");
        trackA.trackOffset = TrackOffset.ApplyTransformOffsets;
        var tc = trackA.CreateClip(clip);
        ((AnimationPlayableAsset)tc.asset).removeStartOffset = false;
        tc.displayName = "Bus pulls in";
        tc.start = 0;
        tc.duration = Length;
        director.SetGenericBinding(trackA, animator);

        foreach (var d in doors)          // slide toward the tail: Blender -x = Unity +x in the bus's frame
        {
            var lp = d.localPosition;
            var dc = new AnimationClip { name = ClipPrefix + d.name, frameRate = 30 };
            AssetDatabase.AddObjectToAsset(dc, timeline);
            AnimationUtility.SetEditorCurve(dc, EditorCurveBinding.FloatCurve("", typeof(Transform), "m_LocalPosition.x"),
                new AnimationCurve(new Keyframe(0f, lp.x), new Keyframe(ArriveAt, lp.x, 0f, 0f),
                                   new Keyframe(DoorsOpen, lp.x + .92f, 0f, 0f), new Keyframe(Length, lp.x + .92f)));
            AnimationUtility.SetEditorCurve(dc, EditorCurveBinding.FloatCurve("", typeof(Transform), "m_LocalPosition.y"),
                AnimationCurve.Constant(0, Length, lp.y));
            AnimationUtility.SetEditorCurve(dc, EditorCurveBinding.FloatCurve("", typeof(Transform), "m_LocalPosition.z"),
                AnimationCurve.Constant(0, Length, lp.z));
            if (!d.TryGetComponent(out Animator da)) da = d.gameObject.AddComponent<Animator>();
            var dt = timeline.CreateTrack<AnimationTrack>(null, d.name + " opens");
            dt.trackOffset = TrackOffset.ApplyTransformOffsets;
            var dclip = dt.CreateClip(dc);
            ((AnimationPlayableAsset)dclip.asset).removeStartOffset = false;
            dclip.displayName = d.name + " opens";
            dclip.start = 0;
            dclip.duration = Length;
            director.SetGenericBinding(dt, da);
        }

        // loops
        foreach (var (name, phase) in new[] { ("Walk light left", 0f), ("Walk light right", .5f) })
        {
            var w = Find(name);
            ClearBatchingFlags(w.gameObject);
            foreach (var r in w.GetComponentsInChildren<MeshRenderer>(true))
                r.shadowCastingMode = ShadowCastingMode.Off;
            if (!w.TryGetComponent(out ModernCityMotion m)) m = w.gameObject.AddComponent<ModernCityMotion>();
            m.mode = ModernCityMotion.Mode.Blink;
            m.period = 1.1f;
            m.duty = .55f;
            m.phase = phase;
        }
        var van = Find("Van");
        ClearBatchingFlags(van.gameObject);
        if (!van.TryGetComponent(out ModernCityMotion mv)) mv = van.gameObject.AddComponent<ModernCityMotion>();
        mv.mode = ModernCityMotion.Mode.Pass;     // westbound far lane: Blender -x = Unity +x
        mv.from = -45f;
        mv.to = 45f;
        mv.travel = 9f;
        mv.period = 16f;
        mv.phase = .62f;

        EditorUtility.SetDirty(timeline);
        AssetDatabase.SaveAssets();
        return director;
    }

    static void ClearBatchingFlags(GameObject go)
    {
        foreach (var part in go.GetComponentsInChildren<Transform>(true))
        {
            var flags = GameObjectUtility.GetStaticEditorFlags(part.gameObject);
            GameObjectUtility.SetStaticEditorFlags(part.gameObject, flags & ~StaticEditorFlags.BatchingStatic);
            PrefabUtility.RecordPrefabInstancePropertyModifications(part.gameObject);
        }
    }

    // Battle-camera stills of the entrance (0, 1.5, 3, 5 s and 9 s with the loops), and with video = 20 fps frames of
    // the first 12 s into Library/ModernCityBridge/frames_<stamp>/. Returns the frame folder or null.
    public static string Capture(PlayableDirector director, string stamp, bool video)
    {
        var camera = Camera.main;
        var motions = UnityEngine.Object.FindObjectsByType<ModernCityMotion>(FindObjectsInactive.Include);
        var bus = Find("Bus");
        var rest = bus.localPosition;
        var doors = new[] { Find("Bus door rear"), Find("Bus door middle") };
        var doorRest = doors.Select(d => d.localPosition).ToArray();
        director.timeUpdateMode = DirectorUpdateMode.Manual;
        string frames = null;
        try
        {
            director.Play();
            void At(double t)
            {
                director.time = Math.Min(t, Length);
                director.Evaluate();
                foreach (var m in motions) m.Pose((float)t);
            }
            foreach (var (t, label) in new[] { (0.0, "0s"), (1.5, "1_5s"), (3.0, "3s"), (4.35, "4_35s_doors"), (5.0, "5s_hold"), (9.4, "9s_loops") })
            {
                At(t);
                ThemeSceneBuilder.CaptureCamera(camera, Path.Combine(ModernCityBuilder.Renders, $"modern_entrance_{stamp}_{label}.png"));
                Debug.Log($"[ModernCity] entrance t={t:F1} bus x={bus.localPosition.x:F2} van x={Find("Van").localPosition.x:F1}");
            }
            if (video)
            {
                frames = Path.Combine("Library", "ModernCityBridge", $"frames_{stamp}");
                Directory.CreateDirectory(frames);
                int n = 0;
                for (float t = 0; t < 12f; t += 1f / 20f)
                {
                    At(t);
                    Frame(camera, Path.Combine(frames, $"frame_{n++:D4}.png"));
                }
            }
        }
        finally
        {
            director.Stop();
            director.timeUpdateMode = DirectorUpdateMode.GameTime;
            foreach (var m in motions) m.Restore();
            bus.localPosition = rest;
            for (int i = 0; i < doors.Length; i++) doors[i].localPosition = doorRest[i];
        }
        return frames;
    }

    static void Frame(Camera camera, string path)
    {
        var rt = new RenderTexture(960, 540, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        var prev = camera.targetTexture;
        camera.targetTexture = rt;
        RenderPipeline.SubmitRenderRequest(camera, new UniversalRenderPipeline.SingleCameraRequest { destination = rt });
        var active = RenderTexture.active;
        RenderTexture.active = rt;
        var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
        File.WriteAllBytes(path, tex.EncodeToPNG());
        RenderTexture.active = active;
        camera.targetTexture = prev;
        UnityEngine.Object.DestroyImmediate(tex);
        rt.Release();
        UnityEngine.Object.DestroyImmediate(rt);
    }
}
