using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Somnia.Features.Map.ThemeContent;
using UnityEditor;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Timeline;

// Authoring side of the theme staging structure (docs/theme-staging.md): the shared helpers every theme's game build
// uses to make its entrance Timeline, check it with ThemeContentRules, and look at it through the game's own camera
// shots. Theme-specific choreography stays in each theme's builder as data (anchors, keys); nothing here is theme code.
public static class ThemeStageKit
{
    // ------------------------------------------------------------------ the game's camera shots
    // A map camera shot (dreamsquad MapCameraShot / MapCameraStance). Values come from the map's camera settings.
    public readonly struct Shot
    {
        public readonly string Name;
        public readonly float Pitch, Fov, FramingFov, Margin, VerticalMargin, ScreenY, ScreenX;
        public readonly Vector3 PositionOffset, RotationOffset;
        public Shot(string name, float pitch, float fov, float framingFov, float margin, float verticalMargin, float screenY,
                    Vector3 positionOffset = default, Vector3 rotationOffset = default, float screenX = .5f)
        {
            Name = name; Pitch = pitch; Fov = fov; FramingFov = framingFov == 0f ? fov : framingFov; Margin = margin;
            VerticalMargin = verticalMargin; ScreenY = screenY; ScreenX = screenX;
            PositionOffset = positionOffset; RotationOffset = rotationOffset;
        }
    }

    // The maps' own camera shots (dreamsquad Assets/_Project/Runtime/Features/Map/Presentations/map_00{4,5}.asset,
    // cameraSettings; read 2026-12-03 from the working tree after the user moved both battle shots, base 385e0a27).
    // A hand copy, for checking how a theme reads in the game's current cameras. The game owns its cameras (user,
    // 2026-12-03): a camera change never means rebuilding or re-exporting a theme. Each theme builder pins the shots
    // it was authored against (SkyIslandGame.Shots, ApricotHarborPlazaGame.Map004Shots); see docs/theme-staging.md.
    static readonly Shot Placement = new("placement", 90f, 25f, 0f, .94f, .62f, .54f);
    static readonly Shot Result = new("result", 90f, 24f, 0f, .96f, .64f, .54f);
    public static readonly Dictionary<string, Shot[]> MapShots = new()
    {
        ["map_004"] = new[] { Placement,
            new Shot("battle", 55f, 23f, 24f, .96f, .64f, .54f, new Vector3(0f, .087875366f, .21839523f), new Vector3(-.00000012460447f, 0f, 0f)), Result },
        ["map_005"] = new[] { Placement,
            new Shot("battle", 55f, 22f, 24f, .96f, .64f, .54f, new Vector3(0f, -2.1121235f, -7.1816063f), new Vector3(350f, 0f, 0f)), Result },
    };

    /// <summary>Before the maps' battle shots differed: now map_004's shots (the harbour plaza's map).</summary>
    [Obsolete("Use MapShots[\"map_00x\"]: the maps' camera shots differ")]
    public static Shot[] Map21x12Shots => MapShots["map_004"];

    public readonly struct Frame { public readonly Vector3 Position; public readonly Quaternion Rotation; public readonly float Fov, Near, Far;
        public Frame(Vector3 p, Quaternion r, float fov, float near, float far) { Position = p; Rotation = r; Fov = fov; Near = near; Far = far; } }

    // MIRRORED GAME CODE - keep in step with its source, or the authoring previews drift silently from the game:
    //   dreamsquad Assets/_Project/Runtime/Features/Map/Visuals/Scripts/RuntimeMapVisualCameraFraming.cs
    //   (CalculateGridFrame + the offsets in Calculate) at master 15ec34af (2026-11-30); BoardCenter from
    //   MapVisualRules.FootprintCenter. Shot values: MapShots below. The game's own fill test and renders are the
    //   reference when they disagree.
    /// <summary>
    /// The game's framing of a board (mirror of dreamsquad RuntimeMapVisualCameraFraming.Calculate, 2026-12-03):
    /// the camera fits the grid (cell (0,0) at the origin) into the shot's screen margins, then applies the offsets.
    /// </summary>
    public static Frame FrameBoard(int width, int height, float aspect, Shot shot)
    {
        float fov = shot.FramingFov, margin = shot.Margin, screenY = shot.ScreenY;
        var center = new Vector3((width - 1) * .5f, 0f, (height - 1) * .5f);
        var grid = new Bounds(center, new Vector3(width, 0f, height));
        var rotation = Quaternion.Euler(shot.Pitch, 0, 0);
        var inverse = Quaternion.Inverse(rotation);
        float tanY = Mathf.Tan(fov * Mathf.Deg2Rad * .5f), tanX = tanY * aspect;
        float offset = (2 * screenY - 1) * tanY, distance = .1f, maxDepth = 0;
        float top = shot.VerticalMargin > 0 ? offset + tanY * shot.VerticalMargin : tanY * margin;
        float bottom = shot.VerticalMargin > 0 ? offset - tanY * shot.VerticalMargin : -tanY * margin;
        float offsetX = (2 * shot.ScreenX - 1) * tanX;
        float left = offsetX - tanX * margin, right = offsetX + tanX * margin;
        for (int x = -1; x <= 1; x += 2)
        for (int y = -1; y <= 1; y += 2)
        for (int z = -1; z <= 1; z += 2)
        {
            var p = inverse * Vector3.Scale(grid.extents, new Vector3(x, y, z));
            distance = Mathf.Max(distance, .02f - p.z,
                (p.x - right * p.z) / (right - offsetX), (left * p.z - p.x) / (offsetX - left),
                (p.y - top * p.z) / (top - offset),
                (bottom * p.z - p.y) / (offset - bottom));
            maxDepth = Mathf.Max(maxDepth, p.z);
        }
        distance *= 1.001f;
        var pivot = grid.center - rotation * new Vector3(offsetX * distance, offset * distance, 0);
        var position = pivot - rotation * Vector3.forward * distance;
        float far = Mathf.Max(1000, distance + maxDepth + 1);
        if (shot.PositionOffset == Vector3.zero && shot.RotationOffset == Vector3.zero)
            return new Frame(position, rotation, shot.Fov, .01f, far);
        position += shot.PositionOffset;
        rotation *= Quaternion.Euler(shot.RotationOffset);
        return new Frame(position, rotation, shot.Fov, .01f, far);
    }

    /// <summary>Where a point lands on the screen of a frame (0..1 across and up), or null behind the camera.</summary>
    public static Vector2? Project(Frame f, float aspect, Vector3 point)
    {
        var v = Quaternion.Inverse(f.Rotation) * (point - f.Position);
        if (v.z <= .01f) return null;
        float ty = Mathf.Tan(f.Fov * .5f * Mathf.Deg2Rad), tx = ty * aspect;
        return new Vector2(.5f + v.x / v.z / tx * .5f, .5f + v.y / v.z / ty * .5f);
    }

    /// <summary>True when the point is on screen, `inset` (fraction of the screen) inside every edge.</summary>
    public static bool InView(Frame f, float aspect, Vector3 point, float inset = .02f)
    {
        var s = Project(f, aspect, point);
        return s.HasValue && s.Value.x > inset && s.Value.x < 1f - inset && s.Value.y > inset && s.Value.y < 1f - inset;
    }

    public static void Apply(Camera cam, Frame f)
    {
        cam.transform.SetPositionAndRotation(f.Position, f.Rotation);
        cam.orthographic = false;
        cam.fieldOfView = f.Fov;
        cam.nearClipPlane = Mathf.Max(f.Near, .05f);
        cam.farClipPlane = f.Far;
    }

    // ------------------------------------------------------------------ staging Timelines (reused, so rebuilds are byte-stable)
    // A build session per Timeline: Entrance/Ambience open it, Track/TrackFrom reuse tracks and clips by name (their
    // sub-asset IDs stay), FinishTimelines prunes what this build no longer made. Bindings point at the fresh build;
    // SavePrefabStable maps them onto the saved prefab's objects.
    static readonly Dictionary<TimelineAsset, HashSet<string>> touched = new();

    static PlayableDirector Staging(GameObject root, string childName, string timelinePath, double length, string field, DirectorWrapMode wrap)
    {
        if (!root.TryGetComponent(out ThemeStage stage)) stage = root.AddComponent<ThemeStage>();
        var holder = root.transform.Find("Theme Staging");
        if (holder == null) { holder = new GameObject("Theme Staging").transform; holder.SetParent(root.transform, false); }
        var t = holder.Find(childName);
        var go = t ? t.gameObject : new GameObject(childName);
        go.transform.SetParent(holder, false);
        if (!go.TryGetComponent(out PlayableDirector director)) director = go.AddComponent<PlayableDirector>();
        director.playOnAwake = false;
        director.timeUpdateMode = DirectorUpdateMode.UnscaledGameTime;
        director.extrapolationMode = wrap;
        var timeline = AssetDatabase.LoadAssetAtPath<TimelineAsset>(timelinePath);
        if (!timeline)
        {
            timeline = ScriptableObject.CreateInstance<TimelineAsset>();
            AssetDatabase.CreateAsset(timeline, timelinePath);
        }
        timeline.durationMode = TimelineAsset.DurationMode.FixedLength;
        timeline.fixedDuration = length;
        touched[timeline] = new HashSet<string>();
        director.playableAsset = timeline;
        var so = new SerializedObject(stage);
        so.FindProperty(field).objectReferenceValue = director;
        so.FindProperty("previewEntranceOnStart").boolValue = false;
        so.ApplyModifiedPropertiesWithoutUndo();
        return director;
    }

    /// <summary>
    /// The countdown entrance: ThemeStage on the root, "Theme Staging/Entrance" (Play On Awake off, unscaled time, wrap
    /// Hold) playing the Timeline at `timelinePath` of `length` seconds. The asset, its tracks and clips are reused.
    /// </summary>
    public static PlayableDirector Entrance(GameObject root, string timelinePath, double length) =>
        Staging(root, "Entrance", timelinePath, length, "entrance", DirectorWrapMode.Hold);

    /// <summary>Earlier signature (tracks were cleared by clip-name prefix); the prefix is no longer needed.</summary>
    [Obsolete("Use Entrance(root, timelinePath, length): tracks and clips are now reused by name")]
    public static PlayableDirector Entrance(GameObject root, string timelinePath, double length, string clipPrefix) =>
        Entrance(root, timelinePath, length);

    /// <summary>The ambience: "Theme Staging/Ambience", a Timeline of `length` seconds looped from the moment the theme appears.</summary>
    public static PlayableDirector Ambience(GameObject root, string timelinePath, double length) =>
        Staging(root, "Ambience", timelinePath, length, "ambience", DirectorWrapMode.Loop);

    /// <summary>Wrap a part in an unrotated rest anchor (same place) so its entrance animates it inside the anchor and
    /// anything looping can move the anchor.</summary>
    public static Transform Anchor(Transform part, string name)
    {
        if (part.parent && part.parent.name == name) return part.parent;
        var anchor = new GameObject(name).transform;
        anchor.SetParent(part.parent, false);
        anchor.position = part.position;
        anchor.rotation = part.parent ? part.parent.rotation : Quaternion.identity;
        part.SetParent(anchor, true);
        return anchor;
    }

    /// <summary>
    /// An animation track named `trackName` on `target` (an Animator is added there) with one clip covering the timeline.
    /// An existing track of that name is reused and its clip's curves cleared, so rebuilding the same choreography
    /// writes the same asset. Write every animated channel, rotation included: the track writes the whole transform.
    /// </summary>
    public static AnimationClip Track(PlayableDirector director, Transform target, string trackName, string clipName)
    {
        var timeline = (TimelineAsset)director.playableAsset;
        if (!touched.TryGetValue(timeline, out var names)) touched[timeline] = names = new HashSet<string>();
        if (!names.Add(trackName)) throw new InvalidOperationException($"two tracks named '{trackName}' in {timeline.name}");
        if (!target.TryGetComponent(out Animator animator)) animator = target.gameObject.AddComponent<Animator>();
        var track = timeline.GetOutputTracks().OfType<AnimationTrack>().FirstOrDefault(x => x.name == trackName);
        TimelineClip tc = null;
        AnimationClip clip = null;
        if (track != null)
        {
            tc = track.GetClips().FirstOrDefault();
            clip = tc != null ? ((AnimationPlayableAsset)tc.asset).clip : null;
        }
        if (track == null) track = timeline.CreateTrack<AnimationTrack>(null, trackName);
        if (clip == null)
        {
            clip = new AnimationClip { name = clipName, frameRate = 30 };
            AssetDatabase.AddObjectToAsset(clip, timeline);
            tc = track.CreateClip(clip);
        }
        clip.ClearCurves();
        clip.name = clipName;
        track.trackOffset = TrackOffset.ApplyTransformOffsets;
        ((AnimationPlayableAsset)tc.asset).removeStartOffset = false;
        tc.displayName = trackName;
        tc.start = 0;
        tc.duration = timeline.fixedDuration;
        director.SetGenericBinding(track, animator);
        return clip;
    }

    /// <summary>Like <see cref="Track"/>, with the curves copied from an existing clip (e.g. an ambience made earlier).</summary>
    public static AnimationClip TrackFrom(PlayableDirector director, Transform target, string trackName, AnimationClip source)
    {
        var clip = Track(director, target, trackName, source.name);
        foreach (var b in AnimationUtility.GetCurveBindings(source))
            AnimationUtility.SetEditorCurve(clip, b, AnimationUtility.GetEditorCurve(source, b));
        foreach (var b in AnimationUtility.GetObjectReferenceCurveBindings(source))
            AnimationUtility.SetObjectReferenceCurve(clip, b, AnimationUtility.GetObjectReferenceCurve(source, b));
        return clip;
    }

    public static void Curve(AnimationClip clip, string property, params Keyframe[] keys) =>
        AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve("", typeof(Transform), property), new AnimationCurve(keys));

    /// <summary>End the build session of every Timeline opened since: drop tracks (and their clips) this build did not make, save.</summary>
    public static void FinishTimelines()
    {
        foreach (var kv in touched)
        {
            var timeline = kv.Key;
            foreach (var track in timeline.GetRootTracks().ToList())
            {
                if (kv.Value.Contains(track.name)) continue;
                foreach (var c in track.GetClips())
                    if (c.asset is AnimationPlayableAsset a && a.clip != null && AssetDatabase.IsSubAsset(a.clip)) UnityEngine.Object.DestroyImmediate(a.clip, true);
                timeline.DeleteTrack(track);
            }
            EditorUtility.SetDirty(timeline);
            AssetDatabase.SaveAssetIfDirty(timeline);
        }
        touched.Clear();
    }

    // ------------------------------------------------------------------ prefab saved in place (byte-stable)
    /// <summary>
    /// Save a freshly built theme hierarchy as the prefab at `path` without renumbering it: the existing prefab is
    /// opened, objects found at the same path (and, for model instances, of the same model) keep their identity and
    /// take the fresh values, new ones move in, missing ones are removed, and every reference to a fresh object is
    /// pointed at its kept counterpart. An unchanged build saves the same bytes. `fresh` is consumed.
    /// </summary>
    public static void SavePrefabStable(GameObject fresh, string path)
    {
        if (!File.Exists(path))
        {
            PrefabUtility.SaveAsPrefabAsset(fresh, path, out bool ok);
            if (!ok) throw new InvalidOperationException("prefab not saved: " + path);
            return;
        }
        var existing = PrefabUtility.LoadPrefabContents(path);
        try
        {
            var map = new Dictionary<UnityEngine.Object, UnityEngine.Object>();
            Sync(fresh.transform, existing.transform, map);
            foreach (var c in existing.GetComponentsInChildren<Component>(true)) Remap(c, map);
            PrefabUtility.SaveAsPrefabAsset(existing, path, out bool ok);
            if (!ok) throw new InvalidOperationException("prefab not saved: " + path);
        }
        finally { PrefabUtility.UnloadPrefabContents(existing); }
    }

    static string SourceOf(GameObject go)
    {
        if (!PrefabUtility.IsAnyPrefabInstanceRoot(go)) return "";
        var src = PrefabUtility.GetCorrespondingObjectFromSource(go);
        return src ? AssetDatabase.GetAssetPath(src) : "";
    }

    static void Sync(Transform f, Transform e, Dictionary<UnityEngine.Object, UnityEngine.Object> map)
    {
        map[f] = e;
        map[f.gameObject] = e.gameObject;
        e.localPosition = f.localPosition;
        e.localRotation = f.localRotation;
        e.localScale = f.localScale;
        if (e.gameObject.activeSelf != f.gameObject.activeSelf) e.gameObject.SetActive(f.gameObject.activeSelf);
        e.gameObject.layer = f.gameObject.layer;
        GameObjectUtility.SetStaticEditorFlags(e.gameObject, GameObjectUtility.GetStaticEditorFlags(f.gameObject));

        // components other than Transform, matched by type and order
        var fresh = f.GetComponents<Component>().Where(c => c && !(c is Transform)).ToList();
        var kept = e.GetComponents<Component>().Where(c => c && !(c is Transform)).ToList();
        foreach (var group in fresh.GroupBy(c => c.GetType()))
        {
            var have = kept.Where(c => c.GetType() == group.Key).ToList();
            int i = 0;
            foreach (var fc in group)
            {
                var ec = i < have.Count ? have[i] : e.gameObject.AddComponent(group.Key);
                i++;
                EditorUtility.CopySerialized(fc, ec);
                map[fc] = ec;
            }
            for (; i < have.Count; i++)
                if (!PrefabUtility.IsPartOfPrefabInstance(have[i]) || PrefabUtility.IsAddedComponentOverride(have[i])) UnityEngine.Object.DestroyImmediate(have[i]);
        }
        foreach (var ec in kept.Where(c => fresh.All(fc => fc.GetType() != c.GetType())))
            if (!PrefabUtility.IsPartOfPrefabInstance(ec) || PrefabUtility.IsAddedComponentOverride(ec)) UnityEngine.Object.DestroyImmediate(ec);

        // children, matched by name and model; the order follows the fresh build
        var used = new HashSet<Transform>();
        var freshChildren = Enumerable.Range(0, f.childCount).Select(f.GetChild).ToList();
        int index = 0;
        foreach (var fc in freshChildren)
        {
            string src = SourceOf(fc.gameObject);
            Transform match = null;
            for (int k = 0; k < e.childCount; k++)
            {
                var c = e.GetChild(k);
                if (!used.Contains(c) && c.name == fc.name && SourceOf(c.gameObject) == src) { match = c; break; }
            }
            if (match != null)
            {
                used.Add(match);
                Sync(fc, match, map);
                match.SetSiblingIndex(index);
            }
            else
            {
                fc.SetParent(e, false);
                fc.SetSiblingIndex(index);
                used.Add(fc);
            }
            index++;
        }
        for (int k = e.childCount - 1; k >= 0; k--)
        {
            var c = e.GetChild(k);
            if (used.Contains(c)) continue;
            if (PrefabUtility.IsPartOfPrefabInstance(c.gameObject) && !PrefabUtility.IsAddedGameObjectOverride(c.gameObject)
                && !PrefabUtility.IsAnyPrefabInstanceRoot(c.gameObject)) continue;   // a model's own child
            UnityEngine.Object.DestroyImmediate(c.gameObject);
        }
    }

    static void Remap(Component c, Dictionary<UnityEngine.Object, UnityEngine.Object> map)
    {
        if (!c) return;
        var so = new SerializedObject(c);
        var p = so.GetIterator();
        bool changed = false;
        while (p.Next(true))
        {
            if (p.propertyType != SerializedPropertyType.ObjectReference || p.objectReferenceValue == null) continue;
            if (map.TryGetValue(p.objectReferenceValue, out var to) && to != p.objectReferenceValue)
            {
                p.objectReferenceValue = to;
                changed = true;
            }
        }
        if (changed) so.ApplyModifiedPropertiesWithoutUndo();
    }

    // ------------------------------------------------------------------ checks
    /// <summary>ThemeContentRules on a built instance (structure + end pose). Throws on errors, returns warnings.</summary>
    public static List<string> Validate(GameObject root)
    {
        var issues = ThemeContentRules.Check(root);
        var stage = root.GetComponent<ThemeStage>();
        if (stage) issues.AddRange(ThemeContentRules.CheckEndPose(stage));
        var errors = issues.FindAll(i => i.Severity == ThemeContentRules.Severity.Error);
        if (errors.Count > 0) throw new InvalidOperationException("Theme content rules:\n" + string.Join("\n", errors));
        return issues.ConvertAll(i => i.ToString());
    }

    // ------------------------------------------------------------------ captures
    public static void Render(Camera cam, string path, int width, int height, Color background)
    {
        var rt = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = background;
        cam.aspect = (float)width / height;
        var prev = cam.targetTexture;
        cam.targetTexture = rt;
        var request = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
        if (RenderPipeline.SupportsRenderRequest(cam, request)) RenderPipeline.SubmitRenderRequest(cam, request);
        else cam.Render();
        var active = RenderTexture.active;
        RenderTexture.active = rt;
        var tex = new Texture2D(width, height, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, width, height), 0, 0);
        tex.Apply();
        RenderTexture.active = active;
        cam.targetTexture = prev;
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        File.WriteAllBytes(path, tex.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(tex);
        rt.Release();
        UnityEngine.Object.DestroyImmediate(rt);
    }
}
