using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// The painted floor, Unity side (theme-production/references/painted-look.md; user 2026-12-11 "ㄱㄱㄱ", from CityDream
// polish 7). A theme's floor the game shots see gets one unique texture: the tiled floor rendered from above (Blender,
// Tools/FloorPaint/floorpaint_blender.py) times a smooth gain taken from Codex's painting of the battle view over the
// engine's own capture of it (Tools/FloorPaint/floorpaint.py compose). This file makes the engine's side of that:
//   - CaptureInputs: the view as seen for Codex to paint over (the floor's point-light pools, the transparent cards,
//     the particles and the sun's cast shadows off: the painting carries pools, contact darkness, surface variation
//     and air; long cast shadows stay with the real-time sun), a green mask of where the floor shows (a check), an ID
//     pass (per pixel the floor's FloorPaintUV and whether it is floor, the hero that moves in, or anything else), the
//     floor alone (where the frame reaches), and the lights' screen positions for the painting prompt.
//   - ApplyGameShot / CaptureGameShots: a map's game camera shot in the theme's own BGMaster frame.
// The floor meshes carry their floor-paint UV as the second UV set (floorpaint_blender.apply). Nothing shared is saved:
// materials, renderers, the sun and the camera are restored.
public static class FloorPaintKit
{
    [Serializable]
    public class Spec
    {
        public string theme, texture, material, src, build;
        public int[] size;
        public float[] rect;
        public float yaw, min_up;
        public string[] floor, cut, hero;
    }

    public static Spec Load(string path) =>
        JsonUtility.FromJson<Spec>(File.ReadAllText(path)) ?? throw new InvalidOperationException("no floor-paint spec " + path);

    // ------------------------------------------------------------------ game shots in the theme's frame
    // The game places the theme content at contentOffset, turned contentYaw about y (each theme's *Game.cs Assemble);
    // the shot's frame is mapped back through that.
    public static void ApplyGameShot(Camera cam, ThemeStageKit.Shot shot, float aspect, Vector3 contentOffset,
                                     float contentYaw, int boardWidth = 21, int boardHeight = 12)
    {
        var f = ThemeStageKit.FrameBoard(boardWidth, boardHeight, aspect, shot);
        ThemeStageKit.Apply(cam, f);
        var back = Quaternion.Euler(0f, -contentYaw, 0f);
        cam.transform.SetPositionAndRotation(back * (f.Position - contentOffset), back * f.Rotation);
        cam.aspect = aspect;
    }

    public static readonly (string tag, int width)[] Aspects = { ("4x3", 1440), ("16x9", 1920), ("21x9", 2520) };

    // <prefix>_gameshot_<shot>_<aspect>_<stamp>.png for each shot and aspect; the camera is put back
    public static void CaptureGameShots(Camera cam, IEnumerable<ThemeStageKit.Shot> shots, Vector3 contentOffset,
                                        float contentYaw, string dir, string prefix, string stamp)
    {
        var keep = Keep(cam);
        try
        {
            foreach (var shot in shots)
                foreach (var (tag, w) in Aspects)
                {
                    ApplyGameShot(cam, shot, w / 1080f, contentOffset, contentYaw);
                    RenderPng(cam, Path.Combine(dir, $"{prefix}_gameshot_{shot.Name}_{tag}_{stamp}.png"), w, 1080);
                }
        }
        finally { keep(); }
    }

    // ------------------------------------------------------------------ the floor-paint inputs
    // Writes into dir: <prefix>_floorbase_<stamp>.png (Codex paints over this), _floormask_ (green where the floor
    // shows), _floorid_ (.f32 + .json + a preview .png), _floorframe_ (.f32: the floor alone), _floorlights_ (.json).
    public static void CaptureInputs(Camera cam, Spec spec, string dir, string prefix, string stamp, int W = 1920, int H = 1080)
    {
        Directory.CreateDirectory(dir);
        cam.aspect = (float)W / H;
        var all = UnityEngine.Object.FindObjectsByType<Renderer>().Where(r => r.enabled && r.gameObject.activeInHierarchy).ToArray();
        string[] floorNames = (spec.floor ?? new string[0]).Concat(spec.cut ?? new string[0]).ToArray();
        var floor = all.Where(r => Own(r, floorNames)).ToArray();
        if (floor.Length == 0) throw new InvalidOperationException($"[FloorPaint] no floor renderer named {string.Join(", ", floorNames)}");
        var hero = all.Where(r => !floor.Contains(r) && Under(r, spec.hero)).ToArray();
        bool Solid(Renderer r) => (r is MeshRenderer || r is SkinnedMeshRenderer) && !r.sharedMaterials.Any(m => m && m.renderQueue >= 2500);
        var transient = all.Where(r => !Solid(r)).ToArray();            // particles, trails, transparent cards
        var gains = floor.SelectMany(r => r.sharedMaterials).Where(m => m && m.HasProperty("_LanternGain")).Distinct()
                         .ToDictionary(m => m, m => m.GetFloat("_LanternGain"));
        var sun = RenderSettings.sun;
        var sunShadows = sun ? sun.shadows : LightShadows.None;
        var camData = cam.GetComponent<UniversalAdditionalCameraData>();
        bool post = camData && camData.renderPostProcessing;
        var clear = cam.clearFlags;
        var bg = cam.backgroundColor;
        var inks = cam.GetComponents<MonoBehaviour>().Where(b => b.enabled && b.GetType().Name.Contains("Ink")).ToArray();
        string F(string kind, string ext) => Path.Combine(dir, $"{prefix}_{kind}_{stamp}.{ext}");
        try
        {
            foreach (var m in gains.Keys) m.SetFloat("_LanternGain", 0f);
            foreach (var r in transient) r.enabled = false;
            if (sun) sun.shadows = LightShadows.None;
            RenderPng(cam, F("floorbase", "png"), W, H);

            foreach (var r in floor) r.enabled = false;
            if (camData) camData.renderPostProcessing = false;
            foreach (var b in inks) b.enabled = false;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.green;
            RenderPng(cam, F("floormask", "png"), W, H);
            foreach (var r in floor) r.enabled = true;

            var solid = all.Where(r => Solid(r)).ToArray();
            IdPass(cam, solid, floor, hero, W, H, F("floorid", "f32"), F("floorid", "png"));
            IdPass(cam, floor, floor, new Renderer[0], W, H, F("floorframe", "f32"), null);
            Lights(cam, floor, W, H, F("floorlights", "json"));
        }
        finally
        {
            foreach (var kv in gains) kv.Key.SetFloat("_LanternGain", kv.Value);
            foreach (var r in transient) r.enabled = true;
            foreach (var r in floor) r.enabled = true;
            if (sun) sun.shadows = sunShadows;
            if (camData) camData.renderPostProcessing = post;
            foreach (var b in inks) b.enabled = true;
            cam.clearFlags = clear;
            cam.backgroundColor = bg;
            cam.ResetAspect();
        }
        Debug.Log($"[FloorPaint] {spec.theme}: inputs {prefix}_*_{stamp} ({floor.Length} floor renderers, {hero.Length} hero, " +
                  $"{transient.Length} transient off, {gains.Count} floor materials)");
    }

    // the renderer's own GameObject or its prefab asset carries one of the names
    static bool Own(Renderer r, string[] names)
    {
        if (names == null || names.Length == 0) return false;
        string prefab = Path.GetFileNameWithoutExtension(PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(r.gameObject) ?? "");
        return names.Contains(r.gameObject.name) || names.Contains(prefab);
    }

    // ... or any of its parents does (the hero is a group: a train, a bus with its doors)
    static bool Under(Renderer r, string[] names)
    {
        if (names == null || names.Length == 0) return false;
        for (var t = r.transform; t; t = t.parent)
        {
            if (names.Contains(t.name)) return true;
            string prefab = Path.GetFileNameWithoutExtension(PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(t.gameObject) ?? "");
            if (names.Contains(prefab)) return true;
        }
        return false;
    }

    // Draws `draw` with the ID shader into a float target through the camera's own matrices (no camera render: no
    // post, no HDR target, no ink, exact values). 32-bit float RGBA rows, bottom row first; json beside it.
    static void IdPass(Camera cam, Renderer[] draw, Renderer[] floor, Renderer[] hero, int W, int H, string path, string preview)
    {
        var shader = Shader.Find("Hidden/BGMaster/FloorPaintID") ?? throw new InvalidOperationException("FloorPaintID shader missing");
        Material Mark(float v) { var m = new Material(shader) { hideFlags = HideFlags.HideAndDontSave }; m.SetFloat("_Mark", v); return m; }
        var mFloor = Mark(1f); var mHero = Mark(.5f); var mOther = Mark(0f);
        var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear) { antiAliasing = 1 };
        rt.Create();
        var cmd = new CommandBuffer { name = "FloorPaint ID" };
        try
        {
            var vp = GL.GetGPUProjectionMatrix(cam.projectionMatrix, true) * cam.worldToCameraMatrix;
            cmd.SetRenderTarget(rt);
            cmd.ClearRenderTarget(true, true, new Color(0f, 0f, 0f, 0f));
            cmd.SetGlobalMatrix("_FloorPaintVP", vp);
            foreach (var r in draw)
            {
                var mf = r.GetComponent<MeshFilter>();
                var mesh = r is SkinnedMeshRenderer s ? s.sharedMesh : mf ? mf.sharedMesh : null;
                if (!mesh) continue;
                var mat = floor.Contains(r) ? mFloor : hero.Contains(r) ? mHero : mOther;
                for (int i = 0; i < mesh.subMeshCount; i++) cmd.DrawRenderer(r, mat, i, 0);
            }
            Graphics.ExecuteCommandBuffer(cmd);
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            var tex = new Texture2D(W, H, TextureFormat.RGBAFloat, false, true);
            tex.ReadPixels(new Rect(0, 0, W, H), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            File.WriteAllBytes(path, tex.GetRawTextureData());
            File.WriteAllText(Path.ChangeExtension(path, ".json"), JsonUtility.ToJson(new RawInfo { width = W, height = H }, true));
            if (preview != null)
            {
                var px = tex.GetPixels();
                for (int i = 0; i < px.Length; i++) px[i].a = 1f;
                var p = new Texture2D(W, H, TextureFormat.RGBA32, false, true);
                p.SetPixels(px);
                p.Apply();
                File.WriteAllBytes(preview, p.EncodeToPNG());
                UnityEngine.Object.DestroyImmediate(p);
            }
            UnityEngine.Object.DestroyImmediate(tex);
        }
        finally
        {
            cmd.Release();
            rt.Release();
            UnityEngine.Object.DestroyImmediate(rt);
            UnityEngine.Object.DestroyImmediate(mFloor); UnityEngine.Object.DestroyImmediate(mHero); UnityEngine.Object.DestroyImmediate(mOther);
        }
    }

    [Serializable] class RawInfo { public int width, height, channels = 4; public string dtype = "float32", rows = "bottom-up",
        channels_are = "R,G = FloorPaintUV (u, v); B = 1 floor, .5 hero, 0 other; A = 1 drawn"; }

    // the theme's point and spot lights: where each sits on screen and where the floor under it is (the highest floor
    // renderer whose bounds hold it), top-left pixel origin, for the painting prompt
    static void Lights(Camera cam, Renderer[] floor, int W, int H, string path)
    {
        var vp = cam.projectionMatrix * cam.worldToCameraMatrix;
        string Px(Vector3 p)
        {
            var c = vp * new Vector4(p.x, p.y, p.z, 1f);
            if (c.w <= 0f) return "null";
            float x = (c.x / c.w * .5f + .5f) * W, y = (1f - (c.y / c.w * .5f + .5f)) * H;
            return string.Format(CultureInfo.InvariantCulture, "[{0:0}, {1:0}]", x, y);
        }
        var sb = new StringBuilder("{\n \"size\": [" + W + ", " + H + "],\n \"lights\": [");
        bool first = true;
        foreach (var l in UnityEngine.Object.FindObjectsByType<Light>().Where(l => l.enabled && l.gameObject.activeInHierarchy &&
                                                                               (l.type == LightType.Point || l.type == LightType.Spot)))
        {
            var p = l.transform.position;
            var under = floor.Where(r => r.bounds.min.x <= p.x && p.x <= r.bounds.max.x && r.bounds.min.z <= p.z && p.z <= r.bounds.max.z
                                         && r.bounds.max.y <= p.y).Select(r => r.bounds.max.y).DefaultIfEmpty(float.NaN).Max();
            string ground = float.IsNaN(under) ? "null" : Px(new Vector3(p.x, under, p.z));
            sb.Append(first ? "\n" : ",\n");
            first = false;
            sb.AppendFormat(CultureInfo.InvariantCulture,
                "  {{\"name\": \"{0}\", \"light_px\": {1}, \"ground_px\": {2}, \"height\": {3:0.00}, \"range\": {4:0.0}, \"intensity\": {5:0.00}, " +
                "\"color\": [{6:0.00}, {7:0.00}, {8:0.00}]}}",
                PathOf(l.transform), Px(p), ground, float.IsNaN(under) ? p.y : p.y - under, l.range, l.intensity, l.color.r, l.color.g, l.color.b);
        }
        sb.Append("\n ]\n}\n");
        File.WriteAllText(path, sb.ToString());
    }

    static string PathOf(Transform t) => t.parent ? PathOf(t.parent) + "/" + t.name : t.name;

    // ------------------------------------------------------------------ helpers
    static Action Keep(Camera cam)
    {
        var (p, r, fov, near, far) = (cam.transform.position, cam.transform.rotation, cam.fieldOfView, cam.nearClipPlane, cam.farClipPlane);
        return () =>
        {
            cam.transform.SetPositionAndRotation(p, r);
            cam.fieldOfView = fov; cam.nearClipPlane = near; cam.farClipPlane = far;
            cam.ResetAspect();
        };
    }

    // the camera as seen (its post and ink), W x H; the first pass warms up depth/normal history
    public static void RenderPng(Camera cam, string path, int W, int H)
    {
        cam.aspect = (float)W / H;
        for (int pass = 0; pass < 2; pass++)
        {
            var camData = cam.GetComponent<UniversalAdditionalCameraData>();
            LayerMask mask = camData ? camData.volumeLayerMask : (LayerMask)~0;
            if (camData && camData.volumeStack != null) VolumeManager.instance.Update(camData.volumeStack, cam.transform, mask);
            else VolumeManager.instance.Update(cam.transform, mask);
            var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 1 };
            var prev = cam.targetTexture;
            cam.targetTexture = rt;
            var request = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
            if (RenderPipeline.SupportsRenderRequest(cam, request)) RenderPipeline.SubmitRenderRequest(cam, request);
            else cam.Render();
            cam.targetTexture = prev;
            if (pass == 1)
            {
                var active = RenderTexture.active;
                RenderTexture.active = rt;
                var tex = new Texture2D(W, H, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, W, H), 0, 0);
                tex.Apply();
                RenderTexture.active = active;
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                File.WriteAllBytes(path, tex.EncodeToPNG());
                UnityEngine.Object.DestroyImmediate(tex);
                Debug.Log($"[FloorPaint] captured {path}");
            }
            rt.Release();
            UnityEngine.Object.DestroyImmediate(rt);
        }
    }
}
