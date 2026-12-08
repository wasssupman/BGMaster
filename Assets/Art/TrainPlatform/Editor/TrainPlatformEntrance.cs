using System;
using System.IO;
using System.Linq;
using Somnia.Features.Map.ThemeContent;
using UnityEditor;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Timeline;

// TrainPlatform countdown entrance (project rule 2026-11-28, world plan in ArtSource/TrainPlatform/PRODUCTION.md): the
// battle camera stays fixed; during the 5 s countdown a four-car commuter train glides in on the far track from the
// right, eases to a halt by 4.0 s, and its platform-side doors slide open (4.2-4.9 s, each leaf 0.65 m into its
// pocket) and stay open. Looping props (shared ThemeMotion): the amber approach lamp blinks; the trees sway in the
// shader. No camera cuts. One clip on the train root animates the train and every door leaf (child paths).
internal static class TrainPlatformEntrance
{
    const string TimelinePath = TrainPlatformBuilder.Root + "/TrainPlatformEntrance.playable";
    const string ClipPrefix = "TrainPlatform Entrance / ";
    public const float Length = 5f, ArriveAt = 4.0f, DoorsFrom = 4.2f, DoorsOpen = 4.9f;
    const float Approach = 50f;          // m: the train starts 50 m to the right (Blender +x = Unity -x), ~90 km/h
    const float Leaf = .65f;             // m each door leaf slides (polish 3: 1.3 m double doors again)

    static Transform Find(string name) => TrainPlatformBuilder.Find(name);

    static Transform[] TrainParts()
    {
        var root = GameObject.Find(TrainPlatformBuilder.Title);
        return root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("TRN_")).ToArray();
    }

    public static PlayableDirector Create()
    {
        // the train root: every TRN_ part under one transform at the origin of its zone
        var parts = TrainParts();
        if (parts.Length == 0) throw new InvalidOperationException("TrainPlatform layout has no TRN_ parts.");
        var zone = parts[0].parent;
        var old = zone.Find("Train");
        if (old) { foreach (var p in parts) p.SetParent(zone, true); UnityEngine.Object.DestroyImmediate(old.gameObject); }
        var train = new GameObject("Train").transform;
        train.SetParent(zone, false);
        foreach (var p in parts)
        {
            ClearBatchingFlags(p.gameObject);
            p.SetParent(train, true);
        }

        var oldDirector = GameObject.Find("Train Platform Entrance");
        if (oldDirector) UnityEngine.Object.DestroyImmediate(oldDirector);
        var director = new GameObject("Train Platform Entrance").AddComponent<PlayableDirector>();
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

        var clip = new AnimationClip { name = ClipPrefix + "Train", frameRate = 30 };
        AssetDatabase.AddObjectToAsset(clip, timeline);
        void Curve(string path, string prop, AnimationCurve c) =>
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, typeof(Transform), prop), c);

        // the train eases in: x(t) = -A (1 - t/T)^2, speed 2A/T at the start, 0 on arrival
        float A = Approach, T = ArriveAt;
        Curve("", "m_LocalPosition.x", new AnimationCurve(
            new Keyframe(0f, -A, 0f, 2f * A / T), new Keyframe(T / 2f, -A / 4f, A / T, A / T),
            new Keyframe(T, 0f, 0f, 0f), new Keyframe(Length, 0f, 0f, 0f)));
        Curve("", "m_LocalPosition.y", AnimationCurve.Constant(0, Length, 0f));
        Curve("", "m_LocalPosition.z", AnimationCurve.Constant(0, Length, 0f));

        // the leaves were exported open (held state); closed is 0.65 m toward the door centre:
        // L leaf (Blender door - 0.65) closes toward Blender +x = Unity -x; R leaf the other way
        foreach (var leaf in parts.Where(p => p.name.Contains("_Door")))
        {
            var lp = leaf.localPosition;
            float closed = lp.x + (leaf.name.EndsWith("_L") ? -Leaf : Leaf);
            Curve(leaf.name, "m_LocalPosition.x", new AnimationCurve(
                new Keyframe(0f, closed), new Keyframe(DoorsFrom, closed, 0f, 0f),
                new Keyframe(DoorsOpen, lp.x, 0f, 0f), new Keyframe(Length, lp.x)));
            Curve(leaf.name, "m_LocalPosition.y", AnimationCurve.Constant(0, Length, lp.y));
            Curve(leaf.name, "m_LocalPosition.z", AnimationCurve.Constant(0, Length, lp.z));
        }

        if (!train.TryGetComponent(out Animator animator)) animator = train.gameObject.AddComponent<Animator>();
        var trackA = timeline.CreateTrack<AnimationTrack>(null, "Train pulls in, doors open");
        trackA.trackOffset = TrackOffset.ApplyTransformOffsets;
        var tc = trackA.CreateClip(clip);
        ((AnimationPlayableAsset)tc.asset).removeStartOffset = false;
        tc.displayName = "Train pulls in, doors open";
        tc.start = 0;
        tc.duration = Length;
        director.SetGenericBinding(trackA, animator);

        // loops: the amber approach lamp blinks (on its own object, not animated by the Timeline)
        var lamp = Find("PRP_Lamp");
        ClearBatchingFlags(lamp.gameObject);
        foreach (var r in lamp.GetComponentsInChildren<MeshRenderer>(true)) r.shadowCastingMode = ShadowCastingMode.Off;
        if (!lamp.TryGetComponent(out ThemeMotion m)) m = lamp.gameObject.AddComponent<ThemeMotion>();
        m.mode = ThemeMotion.Mode.Blink;
        m.period = 1.0f;
        m.duty = .5f;
        m.phase = 0f;

        EditorUtility.SetDirty(timeline);
        AssetDatabase.SaveAssets();
        return director;
    }

    internal static void ClearBatchingFlags(GameObject go)
    {
        foreach (var part in go.GetComponentsInChildren<Transform>(true))
        {
            var flags = GameObjectUtility.GetStaticEditorFlags(part.gameObject);
            GameObjectUtility.SetStaticEditorFlags(part.gameObject, flags & ~StaticEditorFlags.BatchingStatic);
            PrefabUtility.RecordPrefabInstancePropertyModifications(part.gameObject);
        }
    }

    // Battle-camera stills of the entrance (0, 1.5, 3, 4.5 and 5 s, and 9 s with the loops), and with video = 20 fps
    // frames of the first 10 s into Library/TrainPlatformBridge/frames_<stamp>/. Returns the frame folder or null.
    public static string Capture(PlayableDirector director, string stamp, bool video)
    {
        var camera = Camera.main;
        var motions = UnityEngine.Object.FindObjectsByType<ThemeMotion>(FindObjectsInactive.Include);
        var train = Find("Train");
        var parts = TrainParts();
        var rest = parts.Select(p => p.localPosition).ToArray();
        var trainRest = train.localPosition;
        director.timeUpdateMode = DirectorUpdateMode.Manual;
        string frames = null;
        try
        {
            director.Play();
            void At(double t)
            {
                director.time = Math.Min(t, Length);
                director.Evaluate();
                foreach (var m in motions) m.Apply((float)t);
            }
            foreach (var (t, label) in new[] { (0.0, "0s"), (1.5, "1_5s"), (3.0, "3s"), (4.5, "4_5s_doors"), (5.0, "5s_hold"), (9.25, "9s_loops") })
            {
                At(t);
                ThemeSceneBuilder.CaptureCamera(camera, Path.Combine(TrainPlatformBuilder.Renders, $"trainplatform_entrance_{stamp}_{label}.png"));
                Debug.Log($"[TrainPlatform] entrance t={t:F2} train x={train.localPosition.x:F2}");
            }
            if (video)
            {
                frames = Path.Combine("Library", "TrainPlatformBridge", $"frames_{stamp}");
                Directory.CreateDirectory(frames);
                int n = 0;
                for (float t = 0; t < 10f; t += 1f / 20f)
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
            train.localPosition = trainRest;
            for (int i = 0; i < parts.Length; i++) parts[i].localPosition = rest[i];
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
