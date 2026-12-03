using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Timeline;

// SkyIsland countdown entrance (project rule 2026-11-28): the battle camera stays fixed; during the 5 s countdown the
// hero object - the floating stone bridge - assembles: six slabs fly in one after another from off screen left and
// below, tumble upright and settle into a stepping-stone bridge from the landing posts out to the neighbour islet,
// then the landing glows. The held end state is the finished bridge. Looping props (SkyIslandMotion): the slabs bob
// gently once locked, the floating rocks bob, the clouds drift, the sculptures' glow cores pulse; foliage sways in the
// shader. No camera cuts.
internal static class SkyIslandEntrance
{
    const string TimelinePath = SkyIslandBuilder.Root + "/SkyIslandEntrance.playable";
    const string ClipPrefix = "SkyIsland Entrance / ";
    public const float Length = 5f, Slabs = 6, LandingGlowAt = 4.35f;

    // slab i: waits off screen, flies from `t0`, arrives at `ta` (dipping a little), settles at `ts`
    static float T0(int i) => .2f + .55f * i;
    static float Ta(int i) => T0(i) + 1.1f;
    static float Ts(int i) => Ta(i) + .3f;

    public static PlayableDirector Create()
    {
        var old = GameObject.Find("Sky Island Entrance");
        if (old) UnityEngine.Object.DestroyImmediate(old);
        var director = new GameObject("Sky Island Entrance").AddComponent<PlayableDirector>();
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

        for (int i = 0; i < Slabs; i++)
        {
            var slab = SkyIslandBuilder.Find($"HERO_BridgeSlab_{i}");
            ClearBatchingFlags(slab.gameObject);
            // an unrotated anchor at the rest pose: the Timeline animates the slab inside it, the bob moves the anchor
            string anchorName = $"Bridge slab {i} rest";
            Transform anchor = slab.parent && slab.parent.name == anchorName ? slab.parent : null;
            if (!anchor)
            {
                anchor = new GameObject(anchorName).transform;
                anchor.SetParent(slab.parent, false);
                anchor.SetPositionAndRotation(slab.position, Quaternion.identity);
                slab.SetParent(anchor, true);
            }
            var e = slab.localEulerAngles;
            float t0 = T0(i), ta = Ta(i), ts = Ts(i);
            // start: off screen left (Unity +x = screen left) and well below the rim, turned over
            var from = new Vector3(13f + 1.2f * i, -5.5f, 1.5f);
            var clip = new AnimationClip { name = ClipPrefix + slab.name, frameRate = 30 };
            AssetDatabase.AddObjectToAsset(clip, timeline);
            void Curve(string prop, Type type, AnimationCurve c) =>
                AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", type, prop), c);
            Curve("m_LocalPosition.x", typeof(Transform), new AnimationCurve(
                new Keyframe(0f, from.x), new Keyframe(t0, from.x, 0f, -14f), new Keyframe(ta, 0f, 0f, 0f), new Keyframe(Length, 0f)));
            Curve("m_LocalPosition.y", typeof(Transform), new AnimationCurve(
                new Keyframe(0f, from.y), new Keyframe(t0, from.y, 0f, 9f), new Keyframe(ta - .3f, .35f, 0f, 0f),
                new Keyframe(ta, -.12f, 0f, 0f), new Keyframe(ts, 0f, 0f, 0f), new Keyframe(Length, 0f)));
            Curve("m_LocalPosition.z", typeof(Transform), new AnimationCurve(
                new Keyframe(0f, from.z), new Keyframe(t0, from.z), new Keyframe(ta, 0f, 0f, 0f), new Keyframe(Length, 0f)));
            Curve("localEulerAnglesRaw.x", typeof(Transform), new AnimationCurve(
                new Keyframe(0f, e.x + 35f), new Keyframe(t0, e.x + 35f), new Keyframe(ta - .15f, e.x, 0f, 0f), new Keyframe(Length, e.x)));
            Curve("localEulerAnglesRaw.y", typeof(Transform), new AnimationCurve(
                new Keyframe(0f, e.y + 90f), new Keyframe(t0, e.y + 90f), new Keyframe(ta - .15f, e.y, 0f, 0f), new Keyframe(Length, e.y)));
            Curve("localEulerAnglesRaw.z", typeof(Transform), new AnimationCurve(
                new Keyframe(0f, e.z - 28f), new Keyframe(t0, e.z - 28f), new Keyframe(ta - .15f, e.z, 0f, 0f), new Keyframe(Length, e.z)));
            if (!slab.TryGetComponent(out Animator animator)) animator = slab.gameObject.AddComponent<Animator>();
            var track = timeline.CreateTrack<AnimationTrack>(null, $"Slab {i} flies in");
            track.trackOffset = TrackOffset.ApplyTransformOffsets;
            var tc = track.CreateClip(clip);
            ((AnimationPlayableAsset)tc.asset).removeStartOffset = false;
            tc.displayName = $"Slab {i} flies in";
            tc.start = 0;
            tc.duration = Length;
            director.SetGenericBinding(track, animator);

            var bob = anchor.GetComponent<SkyIslandMotion>() ?? anchor.gameObject.AddComponent<SkyIslandMotion>();
            bob.mode = SkyIslandMotion.Mode.Bob;
            bob.period = 3.2f + .35f * i;
            bob.amplitude = .05f;
            bob.phase = .17f * i;
            bob.startAfter = Length;
        }

        // the landing glows once the last slab is in
        var l = SkyIslandBuilder.Find("HERO_LandingPillar_L").position;
        var r = SkyIslandBuilder.Find("HERO_LandingPillar_R").position;
        var glowGo = new GameObject("Bridge landing glow");
        glowGo.transform.SetParent(director.transform, false);
        glowGo.transform.position = (l + r) / 2f + Vector3.up * 1.9f;
        var light = glowGo.AddComponent<Light>();
        light.type = LightType.Point;
        light.color = new Color(.45f, 1f, .92f);
        light.range = 4.5f;
        light.intensity = 0f;
        light.shadows = LightShadows.None;
        light.renderMode = LightRenderMode.ForcePixel;
        var lclip = new AnimationClip { name = ClipPrefix + "Landing glow", frameRate = 30 };
        AssetDatabase.AddObjectToAsset(lclip, timeline);
        AnimationUtility.SetEditorCurve(lclip, EditorCurveBinding.FloatCurve("", typeof(Light), "m_Intensity"),
            new AnimationCurve(new Keyframe(0f, 0f), new Keyframe(LandingGlowAt, 0f), new Keyframe(LandingGlowAt + .25f, 2.4f),
                               new Keyframe(Length, 1.6f), new Keyframe(Length + .01f, 1.6f)));
        var la = glowGo.AddComponent<Animator>();
        var ltrack = timeline.CreateTrack<AnimationTrack>(null, "Landing glows");
        var lc = ltrack.CreateClip(lclip);
        lc.displayName = "Landing glows";
        lc.start = 0;
        lc.duration = Length;
        director.SetGenericBinding(ltrack, la);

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
            if (PrefabUtility.IsPartOfPrefabInstance(part.gameObject))
                PrefabUtility.RecordPrefabInstancePropertyModifications(part.gameObject);
        }
    }

    // Battle-camera stills of the entrance and the loops, and with video = 20 fps frames of the first 10 s into
    // Library/SkyIslandBridge/frames_<stamp>/. Returns the frame folder or null.
    public static string Capture(PlayableDirector director, string stamp, bool video)
    {
        var camera = Camera.main;
        var motions = UnityEngine.Object.FindObjectsByType<SkyIslandMotion>(FindObjectsInactive.Include);
        var slabs = Enumerable.Range(0, (int)Slabs).Select(i => SkyIslandBuilder.Find($"HERO_BridgeSlab_{i}")).ToArray();
        var rest = slabs.Select(s => (s.localPosition, s.localRotation)).ToArray();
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
            foreach (var (t, label) in new[] { (0.0, "0s"), (1.2, "1_2s"), (2.4, "2_4s"), (3.6, "3_6s"),
                                               (4.6, "4_6s_glow"), (5.0, "5s_hold"), (9.0, "9s_loops") })
            {
                At(t);
                ThemeSceneBuilder.CaptureCamera(camera, Path.Combine(SkyIslandBuilder.Renders, $"skyisland_entrance_{stamp}_{label}.png"));
            }
            if (video)
            {
                frames = Path.Combine("Library", "SkyIslandBridge", $"frames_{stamp}");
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
            for (int i = 0; i < slabs.Length; i++) (slabs[i].localPosition, slabs[i].localRotation) = rest[i];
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
