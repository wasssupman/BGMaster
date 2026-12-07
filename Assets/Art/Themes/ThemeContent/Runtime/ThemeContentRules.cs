using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Timeline;

namespace Somnia.Features.Map.ThemeContent
{
    /// <summary>
    /// The content rules of a map theme, shared by the BGMaster export and the game's registration test (runtime-safe:
    /// no UnityEditor). <see cref="Check"/> reads a theme root without changing it; <see cref="CheckEndPose"/> poses
    /// the entrance's last frame on an instance and puts everything back.
    /// </summary>
    public static class ThemeContentRules
    {
        public enum Severity { Error, Warning }

        public readonly struct Issue
        {
            public readonly Severity Severity;
            public readonly string Path;
            public readonly string Message;
            public Issue(Severity severity, string path, string message) { Severity = severity; Path = path; Message = message; }
            public override string ToString() => $"{Severity}: {Path}: {Message}";
        }

        public static List<Issue> Check(GameObject root)
        {
            var issues = new List<Issue>();
            if (root == null) { issues.Add(new Issue(Severity.Error, "", "no theme root")); return issues; }
            if (root.GetComponent<MapTheme>() == null)
                issues.Add(new Issue(Severity.Error, root.name, "the theme root has no MapTheme"));
            if (root.GetComponent<Animator>() != null)
                issues.Add(new Issue(Severity.Error, root.name, "Animator on the theme root (the game owns the root transform)"));

            // The theme brings its sun: Theme Cel takes its bands and cast shadows from the main light, and the map has
            // no light of its own (user 2026-12-07). The brightest Directional Light is the main light.
            int suns = 0, shadowing = 0;
            foreach (var light in root.GetComponentsInChildren<Light>(true))
                if (light.enabled && ActiveUnder(light.transform, root.transform) && light.type == LightType.Directional)
                {
                    suns++;
                    if (light.shadows != LightShadows.None) shadowing++;
                }
            bool cel = false;
            var outlineOff = new HashSet<Material>();
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
                foreach (var m in r.sharedMaterials)
                {
                    if (m == null || m.shader == null || m.shader.name != "BGMaster/Theme Cel") continue;
                    cel = true;
                    // the outline pass runs for every renderer unless the material turns it off
                    if (m.GetFloat("_InkWidth") <= 0 && m.GetShaderPassEnabled("SRPDefaultUnlit") && outlineOff.Add(m))
                        issues.Add(new Issue(Severity.Warning, m.name, "no outline (_InkWidth 0) but its pass is on: an empty draw per renderer; disable SRPDefaultUnlit"));
                }
            if (cel && suns == 0)
                issues.Add(new Issue(Severity.Error, root.name, "Theme Cel without a Directional Light (the theme brings its sun; the map has none)"));
            if (shadowing > 1)
                issues.Add(new Issue(Severity.Warning, root.name, $"{shadowing} Directional Lights cast shadows: only the main light's (the brightest) are drawn"));
            foreach (var c in root.GetComponentsInChildren<Component>(true))
            {
                if (c == null) { issues.Add(new Issue(Severity.Error, root.name, "missing script")); continue; }
                string type = c.GetType().Name;
                if (type == "SignalReceiver")
                    issues.Add(new Issue(Severity.Error, PathOf(c.transform, root), "SignalReceiver (staging only shows; the server state drives the game)"));
            }

            var stage = root.GetComponent<ThemeStage>();
            foreach (var director in root.GetComponentsInChildren<PlayableDirector>(true))
            {
                string at = PathOf(director.transform, root);
                bool known = stage != null && (director == stage.Entrance || director == stage.Ambience);
                if (!known)
                    issues.Add(new Issue(Severity.Error, at, "PlayableDirector not referenced by the root's ThemeStage"));
                if (director.playOnAwake)
                    issues.Add(new Issue(Severity.Error, at, "Play On Awake is on (the host plays the entrance)"));
                CheckTimeline(director, root, at, issues);
            }
            if (stage != null && stage.Entrance != null && !stage.Entrance.transform.IsChildOf(root.transform))
                issues.Add(new Issue(Severity.Error, root.name, "the entrance director is outside the theme root"));
            if (stage != null && stage.PreviewEntranceOnStart)
                issues.Add(new Issue(Severity.Error, root.name, "ThemeStage plays its entrance on Start (authoring preview only; the game plays it)"));
            return issues;
        }

        private static bool ActiveUnder(Transform t, Transform root)
        {
            for (; t != null; t = t == root ? null : t.parent)
                if (!t.gameObject.activeSelf) return false;
            return true;
        }

        private static void CheckTimeline(PlayableDirector director, GameObject root, string at, List<Issue> issues)
        {
            var timeline = director.playableAsset as TimelineAsset;
            if (timeline == null)
            {
                issues.Add(new Issue(Severity.Error, at, "the director's asset is not a Timeline"));
                return;
            }
            var billboards = new List<Transform>();
            foreach (var c in root.GetComponentsInChildren<Component>(true))
                if (c != null && c.GetType().Name == "MapBillboard") billboards.Add(c.transform);

            foreach (var track in timeline.GetOutputTracks())
            {
                string type = track.GetType().Name;
                string where = $"{at} / {timeline.name} / {track.name}";
                if (type.Contains("Cinemachine"))
                { issues.Add(new Issue(Severity.Error, where, "camera track (the game's map camera owns the camera)")); continue; }
                if (track is AudioTrack)
                { issues.Add(new Issue(Severity.Error, where, "audio track (sound goes through the game's audio)")); continue; }
                if (track is SignalTrack || track.GetType().Name.Contains("Signal"))
                { issues.Add(new Issue(Severity.Error, where, "signal track (staging only shows)")); continue; }
                if (track is ControlTrack)
                    issues.Add(new Issue(Severity.Warning, where, "control track: seeking re-simulates particles; keep them short"));

                var bound = director.GetGenericBinding(track);
                if (bound == null)
                {
                    if (track is AnimationTrack) issues.Add(new Issue(Severity.Error, where, "animation track without a binding"));
                    continue;
                }
                Transform t = bound is Component comp ? comp.transform : bound is GameObject go ? go.transform : null;
                if (t == null) continue;
                if (!t.IsChildOf(root.transform))
                { issues.Add(new Issue(Severity.Error, where, $"binds '{t.name}' outside the theme root")); continue; }
                if (t == root.transform)
                    issues.Add(new Issue(Severity.Error, where, "animates the theme root (the game owns it)"));
                foreach (var b in billboards)
                    if (b == t || b.IsChildOf(t))
                        issues.Add(new Issue(Severity.Warning, where,
                            $"animates '{t.name}', a billboard root or its ancestor: do not animate its rotation"));
            }
        }

        /// <summary>
        /// The entrance's last frame must equal the saved pose (the theme is saved after the entrance). Poses the last
        /// frame on this instance, compares every transform below the root, then puts the saved pose back.
        /// </summary>
        public static List<Issue> CheckEndPose(ThemeStage stage, float tolerance = .002f)
        {
            var issues = new List<Issue>();
            if (stage == null || !stage.HasEntrance) return issues;
            var root = stage.transform;
            var all = root.GetComponentsInChildren<Transform>(true);
            var saved = new (Vector3 p, Quaternion r, Vector3 s)[all.Length];
            for (int i = 0; i < all.Length; i++) saved[i] = (all[i].localPosition, all[i].localRotation, all[i].localScale);
            stage.PoseEntrance(stage.EntranceLength);
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                float dp = (t.localPosition - saved[i].p).magnitude, ds = (t.localScale - saved[i].s).magnitude;
                float dr = Quaternion.Angle(t.localRotation, saved[i].r);
                if (dp > tolerance || ds > tolerance || dr > .2f)
                    issues.Add(new Issue(Severity.Error, PathOf(t, root.gameObject),
                        $"entrance end pose differs from the saved pose (move {dp:F3} m, turn {dr:F2} deg, scale {ds:F3})"));
            }
            stage.Entrance.Stop();
            for (int i = 0; i < all.Length; i++)
            {
                all[i].localPosition = saved[i].p;
                all[i].localRotation = saved[i].r;
                all[i].localScale = saved[i].s;
            }
            return issues;
        }

        private static string PathOf(Transform t, GameObject root)
        {
            var parts = new List<string>();
            for (var x = t; x != null; x = x.parent)
            {
                parts.Add(x.name);
                if (x == root.transform) break;
            }
            parts.Reverse();
            return string.Join("/", parts);
        }
    }
}
