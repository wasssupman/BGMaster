using System;
using System.IO;
using System.Linq;
using Somnia.Features.Map.ThemeContent;
using UnityEditor;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Timeline;

// CityDream countdown entrance (project rule 2026-11-28; world plan in ArtSource/CityDream/PRODUCTION.md): the battle
// camera stays fixed; during the 5 s countdown an empty city bus comes in along the bus lane from the hazy far end of
// the avenue (screen upper right), eases to a halt at its stop by 3.6 s, kneels, and opens its curb-side doors (the far
// side: their warm light spills onto the sidewalk) by 4.8 s, and holds. Nobody gets off. Loops (shared ThemeMotion):
// the pedestrian hands blink, the steam breathes, the haze drifts. No camera cuts.
internal static class CityDreamEntrance
{
    const string TimelinePath = CityDreamBuilder.Root + "/CityDreamEntrance.playable";
    const string ClipPrefix = "City Dream Entrance / ";
    public const float Length = 5f, ArriveAt = 3.6f, KneelAt = 4.0f, DoorsFrom = 4.1f, DoorsOpen = 4.8f;
    const float Approach = 47.5f;        // m: from Blender x +45 (the haze) to the stop (Blender -2.5); Blender +x = Unity -x
    const float Leaf = .5f;              // m each door leaf slides
    const float Kneel = .08f;            // m the body dips at the stop

    static Transform[] BusParts()
    {
        var root = GameObject.Find(CityDreamBuilder.Title);
        return root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("BUS_")).ToArray();
    }

    public static PlayableDirector Create()
    {
        var parts = BusParts();
        if (parts.Length == 0) throw new InvalidOperationException("CityDream layout has no BUS_ parts.");
        var zone = parts[0].parent;
        var old = zone.Find("Bus");
        if (old) { foreach (var p in parts) p.SetParent(zone, true); UnityEngine.Object.DestroyImmediate(old.gameObject); }
        var bus = new GameObject("Bus").transform;
        bus.SetParent(zone, false);
        foreach (var p in parts)
        {
            ClearBatchingFlags(p.gameObject);
            p.SetParent(bus, true);
        }
        // the open doors' light on the sidewalk (the far side): animated from dark to lit with the doors
        var body = parts.First(p => p.name == "BUS_Body");
        var glows = new Transform[2];
        float[] doorX = { -4.8f, .6f };                         // cd_scene.DOORS_X (Blender, bus-local)
        for (int i = 0; i < 2; i++)
        {
            var g = new GameObject($"BusGlow{i}");
            g.transform.SetParent(bus, false);
            // Blender bus-local (dx, +1.9, 1.3) -> Unity (-dx, 1.3, -1.9), relative to the body
            g.transform.localPosition = body.localPosition + new Vector3(-doorX[i], 1.3f, -1.9f);
            var l = g.AddComponent<Light>();
            l.type = LightType.Point;
            l.color = new Color(1f, .80f, .55f);
            l.range = 4f;
            l.intensity = 1.4f;
            l.shadows = LightShadows.None;
            l.renderMode = LightRenderMode.ForcePixel;
            glows[i] = g.transform;
        }

        var oldDirector = GameObject.Find("City Dream Entrance");
        if (oldDirector) UnityEngine.Object.DestroyImmediate(oldDirector);
        var director = new GameObject("City Dream Entrance").AddComponent<PlayableDirector>();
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

        var clip = new AnimationClip { name = ClipPrefix + "Bus", frameRate = 30 };
        AssetDatabase.AddObjectToAsset(clip, timeline);
        void Curve(string path, Type type, string prop, AnimationCurve c) =>
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, type, prop), c);

        // the bus eases in: x(t) = -A (1 - t/T)^2 (Unity -x is Blender +x, the far end), 0 on arrival
        float A = Approach, T = ArriveAt;
        Curve("", typeof(Transform), "m_LocalPosition.x", new AnimationCurve(
            new Keyframe(0f, -A, 0f, 2f * A / T), new Keyframe(T / 2f, -A / 4f, A / T, A / T),
            new Keyframe(T, 0f, 0f, 0f), new Keyframe(Length, 0f, 0f, 0f)));
        Curve("", typeof(Transform), "m_LocalPosition.y", new AnimationCurve(
            new Keyframe(0f, 0f), new Keyframe(T, 0f, 0f, 0f), new Keyframe(KneelAt, -Kneel, 0f, 0f), new Keyframe(Length, -Kneel)));
        Curve("", typeof(Transform), "m_LocalPosition.z", AnimationCurve.Constant(0, Length, 0f));

        // the leaves were exported open (held state); closed is 0.5 m toward the door centre:
        // L leaf (Blender door - ...) closes toward Blender +x = Unity -x; R leaf the other way
        foreach (var leaf in parts.Where(p => p.name.StartsWith("BUS_Door")))
        {
            var lp = leaf.localPosition;
            float closed = lp.x + (leaf.name.EndsWith("_L") ? -Leaf : Leaf);
            Curve(leaf.name, typeof(Transform), "m_LocalPosition.x", new AnimationCurve(
                new Keyframe(0f, closed), new Keyframe(DoorsFrom, closed, 0f, 0f),
                new Keyframe(DoorsOpen, lp.x, 0f, 0f), new Keyframe(Length, lp.x)));
            Curve(leaf.name, typeof(Transform), "m_LocalPosition.y", AnimationCurve.Constant(0, Length, lp.y));
            Curve(leaf.name, typeof(Transform), "m_LocalPosition.z", AnimationCurve.Constant(0, Length, lp.z));
        }
        foreach (var g in glows)
            Curve(g.name, typeof(Light), "m_Intensity", new AnimationCurve(
                new Keyframe(0f, 0f), new Keyframe(DoorsFrom, 0f, 0f, 0f), new Keyframe(DoorsOpen, 1.4f, 0f, 0f), new Keyframe(Length, 1.4f)));

        if (!bus.TryGetComponent(out Animator animator)) animator = bus.gameObject.AddComponent<Animator>();
        var trackA = timeline.CreateTrack<AnimationTrack>(null, "Empty bus pulls in, doors open");
        trackA.trackOffset = TrackOffset.ApplyTransformOffsets;
        var tc = trackA.CreateClip(clip);
        ((AnimationPlayableAsset)tc.asset).removeStartOffset = false;
        tc.displayName = "Empty bus pulls in, doors open";
        tc.start = 0;
        tc.duration = Length;
        director.SetGenericBinding(trackA, animator);

        // loops: the pedestrian hands blink, the steam breathes, the haze drifts (own objects, not in the Timeline)
        var root = GameObject.Find(CityDreamBuilder.Title);
        int k = 0;
        foreach (var t in root.GetComponentsInChildren<Transform>(true).Where(x => x.name.StartsWith("PRP_Ped")).ToList())
        {
            ClearBatchingFlags(t.gameObject);
            foreach (var r in t.GetComponentsInChildren<MeshRenderer>(true)) r.shadowCastingMode = ShadowCastingMode.Off;
            var m = Motion(t, ThemeMotion.Mode.Blink);
            m.period = 1.2f; m.duty = .55f; m.phase = (k++ * .27f) % 1f;
        }
        var steam = CityDreamBuilder.Find("PRP_Steam");
        ClearBatchingFlags(steam.gameObject);
        var ms = Motion(steam, ThemeMotion.Mode.Pulse);
        ms.amplitude = .14f; ms.period = 3.2f;
        k = 0;
        foreach (var t in root.GetComponentsInChildren<Transform>(true).Where(x => x.name.StartsWith("PRP_Haze")).ToList())
        {
            ClearBatchingFlags(t.gameObject);
            var m = Motion(t, ThemeMotion.Mode.Drift);
            m.offset = new Vector3(1.6f, .3f, 0f); m.period = 14f + 3f * k; m.phase = (k++ * .31f) % 1f;
        }

        EditorUtility.SetDirty(timeline);
        AssetDatabase.SaveAssets();
        return director;
    }

    static ThemeMotion Motion(Transform t, ThemeMotion.Mode mode)
    {
        if (!t.TryGetComponent(out ThemeMotion m)) m = t.gameObject.AddComponent<ThemeMotion>();
        m.mode = mode;
        return m;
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

    // Iso battle-camera stills of the entrance (0, 1.5, 3, 4.5 and 5 s, and 9.25 s with the loops), and with video =
    // 20 fps frames of the first 10 s into Library/CityDream/frames_<stamp>/. Returns the frame folder or null.
    public static string Capture(PlayableDirector director, string stamp, bool video)
    {
        var camera = Camera.main;
        CityDreamBuilder.ApplyIso(camera, 16f / 9f);
        var motions = UnityEngine.Object.FindObjectsByType<ThemeMotion>(FindObjectsInactive.Include);
        var bus = CityDreamBuilder.Find("Bus");
        var parts = bus.GetComponentsInChildren<Transform>(true).Where(t => t != bus).ToArray();
        var rest = parts.Select(p => p.localPosition).ToArray();
        var busRest = bus.localPosition;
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
                CityDreamBuilder.Capture(camera, Path.Combine(CityDreamBuilder.Renders, $"citydream_entrance_{stamp}_{label}.png"), 1920, 1080);
                Debug.Log($"[CityDream] entrance t={t:F2} bus x={bus.localPosition.x:F2}");
            }
            if (video)
            {
                frames = Path.Combine("Library", "CityDream", $"frames_{stamp}");
                Directory.CreateDirectory(frames);
                int n = 0;
                for (float t = 0; t < 10f; t += 1f / 20f)
                {
                    At(t);
                    CityDreamBuilder.Capture(camera, Path.Combine(frames, $"frame_{n++:D4}.png"), 960, 540);
                }
            }
        }
        finally
        {
            director.Stop();
            director.timeUpdateMode = DirectorUpdateMode.GameTime;
            foreach (var m in motions) m.Restore();
            bus.localPosition = busRest;
            for (int i = 0; i < parts.Length; i++) parts[i].localPosition = rest[i];
        }
        return frames;
    }
}
