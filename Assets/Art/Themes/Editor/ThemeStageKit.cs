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
    // Yaw turns the camera about the vertical before the fit (compositions, Tools/Composition; 2026-12-11). 0 is every
    // standard shot; the game's field is MapCameraShot yawDegrees (dreamsquad master 7d41a3f20, 2026-12-11).
    public readonly struct Shot
    {
        public readonly string Name;
        public readonly float Pitch, Fov, FramingFov, Margin, VerticalMargin, ScreenY, ScreenX, Yaw;
        public readonly Vector3 PositionOffset, RotationOffset;
        public Shot(string name, float pitch, float fov, float framingFov, float margin, float verticalMargin, float screenY,
                    Vector3 positionOffset = default, Vector3 rotationOffset = default, float screenX = .5f, float yaw = 0f)
        {
            Name = name; Pitch = pitch; Fov = fov; FramingFov = framingFov == 0f ? fov : framingFov; Margin = margin;
            VerticalMargin = verticalMargin; ScreenY = screenY; ScreenX = screenX; Yaw = yaw;
            PositionOffset = positionOffset; RotationOffset = rotationOffset;
        }
    }

    // ------------------------------------------------------------------ compositions (Tools/Composition/*.json)
    // A theme built for a composition other than standard pins one at ArtSource/<Theme>/Source/composition.json; the
    // Blender side reads it with Tools/Composition/composition.py. Shots are a named array so JsonUtility can read them.
    [Serializable] class CompositionShotJson { public string name; public float pitch, yaw, fov, framingFov, margin, verticalMargin, screenY, screenX = .5f; }
    [Serializable] class ToleranceJson { public float pitch, yaw, zoneMargin; }
    [Serializable] class CompositionJson { public string id; public int version; public int[] board; public float[] boardCenter; public CompositionShotJson[] shots; public ToleranceJson tolerance; }

    public readonly struct Composition
    {
        public readonly string Id; public readonly int Version, BoardWidth, BoardHeight; public readonly Shot[] Shots;
        public readonly float PitchTolerance, YawTolerance;
        /// <summary>Where the board's centre lies in the theme's world, metres (x: game x, y: game z); zero unless the
        /// board was grown to one side with the theme left in place (CityDream 29 x 12).</summary>
        public readonly Vector2 BoardCenter;
        public Composition(string id, int version, int w, int h, Shot[] shots, float pitchTolerance, float yawTolerance,
                           Vector2 boardCenter = default)
        {
            Id = id; Version = version; BoardWidth = w; BoardHeight = h; Shots = shots;
            PitchTolerance = pitchTolerance; YawTolerance = yawTolerance; BoardCenter = boardCenter;
        }
        /// <summary>The game cell coordinates of the theme's world origin (the BGMaster scene's origin): the board's
        /// centre ((w - 1) / 2, (h - 1) / 2) less BoardCenter. A theme builder places its content there.</summary>
        public Vector3 OriginCell => new((BoardWidth - 1) * .5f - BoardCenter.x, 0f, (BoardHeight - 1) * .5f - BoardCenter.y);
        public Shot this[string name]
        {
            get
            {
                foreach (var s in Shots) if (s.Name == name) return s;
                throw new KeyNotFoundException($"no shot {name} in composition {Id}");
            }
        }
    }

    public static Composition LoadComposition(string path)
    {
        var j = JsonUtility.FromJson<CompositionJson>(File.ReadAllText(path)) ?? throw new InvalidOperationException("no composition " + path);
        var shots = j.shots.Select(s => new Shot(s.name, s.pitch, s.fov, s.framingFov, s.margin, s.verticalMargin, s.screenY,
                                                 screenX: s.screenX, yaw: s.yaw)).ToArray();
        if (j.tolerance == null) throw new InvalidOperationException("composition without tolerance: " + path);
        var center = j.boardCenter is { Length: 2 } c ? new Vector2(c[0], c[1]) : Vector2.zero;
        return new Composition(j.id, j.version, j.board[0], j.board[1], shots, j.tolerance.pitch, j.tolerance.yaw, center);
    }

    // The composition as the game's map tool reads it from THEME_MANIFEST.json (dreamsquad MapThemeComposition, agreed
    // with the game session 2026-12-11): id, version, the one shot the map's placement, battle and result shots take, and
    // the pitch / yaw tolerances. No board: the game keeps the board size on MapTheme only. A game builder writes it into
    // its EXPORT.json; Tools/ThemeExport/export_game_theme.py copies it into the manifest. Without it the game treats the
    // theme as standard.
    [Serializable] public class ExportShot { public float pitch, yaw, fov, framingFov, margin, verticalMargin, screenY, screenX; }
    [Serializable] public class ExportComposition { public string id; public int version; public ExportShot shot; public float pitchTolerance, yawTolerance; }

    public static ExportComposition CompositionForExport(string pinnedPath, string shotName = "battle")
    {
        var c = LoadComposition(pinnedPath);
        var s = c[shotName];
        return new ExportComposition
        {
            id = c.Id, version = c.Version, pitchTolerance = c.PitchTolerance, yawTolerance = c.YawTolerance,
            shot = new ExportShot { pitch = s.Pitch, yaw = s.Yaw, fov = s.Fov, framingFov = s.FramingFov, margin = s.Margin,
                                    verticalMargin = s.VerticalMargin, screenY = s.ScreenY, screenX = s.ScreenX },
        };
    }


    /// <summary>Logs (never fixes) a theme's pinned composition that differs in id or version from its profile.</summary>
    public static void LogProfileDifference(string pinnedPath)
    {
        var pinned = LoadComposition(pinnedPath);
        string profile = Path.Combine("Tools/Composition", pinned.Id + ".json");
        if (!File.Exists(profile)) { Debug.LogWarning($"[Composition] {pinnedPath}: no profile {profile}"); return; }
        var p = LoadComposition(profile);
        if (p.Version != pinned.Version)
            Debug.Log($"[Composition] {pinnedPath} is {pinned.Id} v{pinned.Version}; the profile is now v{p.Version} (kept as built)");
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
    //   (CalculateGridFrame + the offsets in Calculate) at master 15ec34af (2026-11-30), plus Shot.Yaw = the game's
    //   yawDegrees, Euler(pitch, yaw, 0), at master 7d41a3f20 (2026-12-11); BoardCenter from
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
        var rotation = Quaternion.Euler(shot.Pitch, shot.Yaw, 0);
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

    // ------------------------------------------------------------------ the theme's shadow distance
    // The game's pipeline (GameMirror) draws one shadow cascade and fades it over its last 10 % (cascade border .1).
    const float GameCascadeBorder = .1f;

    /// <summary>
    /// The shadow distance a composition's board needs (user 2026-12-12: the theme owns its shadow distance, the game
    /// follows): the farthest floor in frame (the top edge of the shot, the same view depth all along it) over the three
    /// aspects 4:3-21:9, past the fade, rounded up to 10 m. CityDream 29 x 12: 88.8 m -> 100 m; 21 x 12: 74 m -> 90 m
    /// (the 12-11 shadow test the user liked). A theme puts it on its scene camera (SceneShadowDistance); the game build
    /// exports that value and the game's map tool takes it as the map's default (same rule for its own warning).
    /// Caution (game session's review, 2026-12-12, kept as the rule by the user): URP 17.6 fades the main light's shadow by
    /// the straight distance from the camera to the pixel (Shadows.hlsl GetMainLightShadowFade), not by view depth, so the
    /// top corners of a wide screen still fade: CityDream at 100 m about 32 % (4:3), 53 % (16:9), 89 % (21:9) at the
    /// top corners, about 4 % at the top centre. The approval captures show the same.
    /// </summary>
    public static float ShadowDistanceFor(Composition c, string shotName = "battle")
    {
        float far = 0f;
        foreach (float aspect in new[] { 4f / 3f, 16f / 9f, 21f / 9f })
        {
            var f = FrameBoard(c.BoardWidth, c.BoardHeight, aspect, c[shotName]);
            float ty = Mathf.Tan(f.Fov * .5f * Mathf.Deg2Rad), tx = ty * aspect;
            foreach (float x in new[] { -tx, 0f, tx })
            {
                var ray = f.Rotation * new Vector3(x, ty, 1f);       // view depth 1 per unit of t
                if (ray.y >= -1e-4f) throw new InvalidOperationException($"composition {c.Id}: the top of the frame sees the horizon");
                far = Mathf.Max(far, f.Position.y / -ray.y);        // the board's floor, game y 0
            }
        }
        return Mathf.Ceil(far / (1f - GameCascadeBorder) / 10f) * 10f;
    }

    /// <summary>Puts the theme's shadow distance on its scene camera (ThemeShadowDistance) and returns it.</summary>
    public static float SceneShadowDistance(Camera cam, float distance)
    {
        if (!cam.TryGetComponent(out ThemeShadowDistance shadows)) shadows = cam.gameObject.AddComponent<ThemeShadowDistance>();
        shadows.distance = distance;
        return distance;
    }

    /// <summary>The shadow distance the open scene's main camera draws with: its ThemeShadowDistance, else the pipeline's.</summary>
    public static float SceneShadowDistance()
    {
        var cam = Camera.main;
        if (cam && cam.TryGetComponent(out ThemeShadowDistance shadows)) return shadows.distance;
        return ((UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline).shadowDistance;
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

    // ------------------------------------------------------------------ the theme's light and post
    // The map has no light or post of its own and the game draws with URP Universal (user 2026-12-07: the theme brings
    // its sun, shadows and post; no 2D-renderer workarounds). Theme Cel takes its bands and cast shadows from the main
    // light, the brightest Directional Light.

    // shadow bias the theme scenes were authored with (BGMaster PC_RPAsset), so the shadows do not follow the game
    // pipeline's bias
    const float SunDepthBias = .1f, SunNormalBias = .5f;

    /// <summary>The theme's sun below `parent`: `localRotation` in the parent's frame (the BGMaster scene's frame).</summary>
    public static Light Sun(Transform parent, string name, Quaternion localRotation, Color color, float intensity, LightShadows shadows)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.localRotation = localRotation;
        var light = go.AddComponent<Light>();
        light.type = LightType.Directional;
        light.color = color;
        light.intensity = intensity;
        light.shadows = shadows;
        light.shadowStrength = 1f;
        light.shadowBias = SunDepthBias;
        light.shadowNormalBias = SunNormalBias;
        go.AddComponent<UniversalAdditionalLightData>().usePipelineSettings = false;   // the bias above, not the pipeline's
        return light;
    }

    /// <summary>
    /// The theme's post: a global Volume below `parent` whose profile is the asset at `profilePath` (in the theme's
    /// Game folder). `fill` overrides what the theme uses; components are kept across rebuilds, so an unchanged build
    /// saves the same bytes.
    /// </summary>
    public static Volume Post(Transform parent, string name, string profilePath, Action<VolumeProfile> fill)
    {
        var profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(profilePath);
        if (!profile)
        {
            profile = ScriptableObject.CreateInstance<VolumeProfile>();
            AssetDatabase.CreateAsset(profile, profilePath);
        }
        fill(profile);
        foreach (var c in profile.components)
        {
            if (!AssetDatabase.Contains(c)) AssetDatabase.AddObjectToAsset(c, profile);
            EditorUtility.SetDirty(c);
        }
        EditorUtility.SetDirty(profile);
        AssetDatabase.SaveAssetIfDirty(profile);
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        var volume = go.AddComponent<Volume>();
        volume.isGlobal = true;
        volume.sharedProfile = profile;
        return volume;
    }

    /// <summary>
    /// Drops the values a material keeps from shaders it used before (Unity keeps every saved property when the shader
    /// changes), so a game material holds only what its shader reads. Call right after setting the shader.
    /// </summary>
    public static void OnlyShaderProperties(Material m)
    {
        var clean = new Material(m.shader) { name = m.name };
        clean.CopyMatchingPropertiesFromMaterial(m);
        clean.renderQueue = m.rawRenderQueue;
        clean.enableInstancing = m.enableInstancing;
        clean.globalIlluminationFlags = m.globalIlluminationFlags;
        clean.doubleSidedGI = m.doubleSidedGI;
        clean.shaderKeywords = m.shaderKeywords;
        EditorUtility.CopySerialized(clean, m);
        UnityEngine.Object.DestroyImmediate(clean);
    }

    /// <summary>
    /// The post the BGMaster scenes are drawn with under their own Volume: the pipeline profile of BGMaster's
    /// PC_RPAsset (neutral tonemapping, bloom, vignette). The game's pipeline has none, so a theme carries it.
    /// </summary>
    public static VolumeProfile AuthoringPipelinePost =>
        AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset")?.volumeProfile
        ?? throw new InvalidOperationException("BGMaster's PC_RPAsset has no volume profile");

    /// <summary>
    /// Fills `to` from `sources` in order, each overriding the ones before as the volume stack does (BGMaster's
    /// pipeline profile first, then the scene's Volume): every overridden parameter is copied, the rest is left off.
    /// Effects no source has are removed.
    /// </summary>
    public static void PostFrom(VolumeProfile to, params VolumeProfile[] sources)
    {
        var used = sources.SelectMany(s => s.components.Where(c => c && c.active)).ToList();
        var types = new HashSet<Type>(used.Select(c => c.GetType()));
        foreach (var c in to.components.ToList())
            if (!c || !types.Contains(c.GetType()))
            {
                to.components.Remove(c);
                if (c) UnityEngine.Object.DestroyImmediate(c, true);
            }
        foreach (var c in to.components)
            foreach (var p in c.parameters) p.overrideState = false;
        foreach (var sc in used)
        {
            var dc = to.components.FirstOrDefault(c => c.GetType() == sc.GetType()) ?? to.Add(sc.GetType(), false);
            dc.active = true;
            for (int i = 0; i < sc.parameters.Count; i++)
                if (sc.parameters[i].overrideState)
                {
                    dc.parameters[i].SetValue(sc.parameters[i]);
                    dc.parameters[i].overrideState = true;
                }
        }
    }

    // ------------------------------------------------------------------ captures
    // Game captures render with the game's URP settings, not BGMaster's (Forward+, SSAO, four soft cascades, a pipeline
    // post profile): Assets/Settings/GameMirror holds copies of the game's pipeline asset and renderer
    // (Tools/ThemeExport/mirror_game_render.py). Dispose puts BGMaster's pipeline back.
    public const string GameMirrorPipeline = "Assets/Settings/GameMirror/UniversalRP.asset";

    public static IDisposable GameRendering()
    {
        var mirror = AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>(GameMirrorPipeline)
                     ?? throw new InvalidOperationException($"no copy of the game's render settings at {GameMirrorPipeline} (Tools/ThemeExport/mirror_game_render.py)");
        var before = QualitySettings.renderPipeline;
        QualitySettings.renderPipeline = mirror;
        return new Restore(() => QualitySettings.renderPipeline = before);
    }

    sealed class Restore : IDisposable
    {
        Action undo;
        public Restore(Action undo) { this.undo = undo; }
        public void Dispose() { undo?.Invoke(); undo = null; }
    }

    static readonly HashSet<Camera> warmed = new();

    // draws `cam` into a png, with its post (the theme's Volume) unless `post` is false; `msaa` 1 draws as the game's
    // fill test does (MSAA off), where a one-pixel gap between meshes shows the background
    public static void Render(Camera cam, string path, int width, int height, Color background, bool post = true, int msaa = 4)
    {
        var data = cam.GetUniversalAdditionalCameraData();
        data.renderPostProcessing = post;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = background;
        cam.aspect = (float)width / height;
        // the first frame of a new camera (or right after a pipeline switch) draws lit parts black and creates the
        // pipeline: draw it once into a throwaway target
        warmed.RemoveWhere(c => !c);   // capture cameras are destroyed with their preview scenes
        if (warmed.Add(cam))
        {
            var warm = new RenderTexture(64, 64, 24);
            Draw(cam, warm);
            warm.Release();
            UnityEngine.Object.DestroyImmediate(warm);
        }
        // a single-camera request skips URP's per-camera volume update, so the theme's Volume would not count
        if (VolumeManager.instance.isInitialized)
        {
            VolumeManager.instance.ResetMainStack();
            VolumeManager.instance.Update(cam.transform, data.volumeLayerMask);
        }
        var rt = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = msaa };
        Draw(cam, rt);
        var active = RenderTexture.active;
        RenderTexture.active = rt;
        var tex = new Texture2D(width, height, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, width, height), 0, 0);
        tex.Apply();
        RenderTexture.active = active;
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        File.WriteAllBytes(path, tex.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(tex);
        rt.Release();
        UnityEngine.Object.DestroyImmediate(rt);
    }

    static void Draw(Camera cam, RenderTexture rt)
    {
        var prev = cam.targetTexture;
        cam.targetTexture = rt;
        var request = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
        if (RenderPipeline.SupportsRenderRequest(cam, request)) RenderPipeline.SubmitRenderRequest(cam, request);
        else cam.Render();
        cam.targetTexture = prev;
    }
}
