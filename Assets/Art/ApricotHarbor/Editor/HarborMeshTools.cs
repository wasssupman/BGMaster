using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Shared-vertex harbor meshes: the FBX written by ArtSource/ApricotHarbor/Source/harbor_optimize.py carry one uv
// per palette cell and shared (smoothed) normals; HarborCel rebuilds facets and painted swatches when the
// material's _PaletteCells is on (HarborSurface.hlsl). Only those two FBX get that material (HarborColorsShared,
// a copy of HarborColors): other HarborColors users (the HarborDay gull meshes) keep their own uvs and normals.
// Tangents are not imported: nothing uses them, and MikkTSpace on those uvs would split the shared vertices again.
// Snapshots run as a queue, one step every few editor updates: URP's Forward+ light jobs from one camera
// request must finish before the next request, or the render throws (ZBinningJob) and comes back black.
[InitializeOnLoad]
public static class HarborMeshTools
{
    static readonly System.Collections.Generic.Queue<System.Action> steps = new();
    static int wait;

    static HarborMeshTools() => EditorApplication.update += Step;

    static void Step()
    {
        if (steps.Count == 0 || --wait > 0) return;
        wait = 4;
        steps.Dequeue()();
    }

    static readonly string[] Models =
    {
        "Assets/Art/ApricotHarbor/ApricotHarbor.fbx",
        "Assets/Art/ApricotHarbor/Plaza/PlazaQuays.fbx",
    };
    const string PaletteMaterial = "Assets/Art/ApricotHarbor/HarborColors.mat";
    const string SharedMaterial = "Assets/Art/ApricotHarbor/HarborColorsShared.mat";
    static readonly string[] Scenes = { "Assets/Scenes/ApricotHarbor.unity", "Assets/Scenes/ApricotHarborPlaza.unity" };
    const string Out = "ArtSource/ApricotHarbor/Renders";

    [MenuItem("BGMaster/Apricot Harbor/Apply Shared-Vertex Import Settings")]
    public static void ApplySettings()
    {
        AssetDatabase.Refresh();
        var palette = AssetDatabase.LoadAssetAtPath<Material>(PaletteMaterial);
        palette.SetFloat("_PaletteCells", 0f);                 // per-face meshes (gulls) stay as authored
        EditorUtility.SetDirty(palette);
        var shared = AssetDatabase.LoadAssetAtPath<Material>(SharedMaterial);
        if (!shared)
        {
            shared = new Material(palette) { name = "HarborColorsShared" };
            AssetDatabase.CreateAsset(shared, SharedMaterial);
        }
        shared.CopyPropertiesFromMaterial(palette);
        shared.SetFloat("_PaletteCells", 1f);
        EditorUtility.SetDirty(shared);
        AssetDatabase.SaveAssets();
        var id = new AssetImporter.SourceAssetIdentifier(typeof(Material), "HarborColors");
        foreach (var path in Models)
        {
            var mi = (ModelImporter)AssetImporter.GetAtPath(path);
            bool remapped = mi.GetExternalObjectMap().TryGetValue(id, out var current) && current == shared;
            if (remapped && mi.importTangents == ModelImporterTangents.None && mi.importNormals == ModelImporterNormals.Import) continue;
            mi.importTangents = ModelImporterTangents.None;
            mi.importNormals = ModelImporterNormals.Import;
            mi.AddRemap(id, shared);
            mi.SaveAndReimport();
        }
        // scene instances that override the model's material still point at HarborColors: swap those too
        foreach (var scenePath in Scenes)
        {
            var scene = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            int swapped = 0;
            foreach (var mf in Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                if (!mf.sharedMesh || !Models.Contains(AssetDatabase.GetAssetPath(mf.sharedMesh))) continue;
                var r = mf.GetComponent<Renderer>();
                if (!r) continue;
                var mats = r.sharedMaterials;
                bool hit = false;
                for (int i = 0; i < mats.Length; i++)
                    if (mats[i] == palette) { mats[i] = shared; hit = true; }
                if (!hit) continue;
                Undo.RecordObject(r, "Harbor shared-vertex material");
                r.sharedMaterials = mats;
                swapped++;
            }
            if (swapped > 0) EditorSceneManager.SaveScene(scene);
            Debug.Log($"[HarborMeshTools] {Path.GetFileName(scenePath)}: {swapped} renderer overrides moved to HarborColorsShared");
        }
        Debug.Log("[HarborMeshTools] shared-vertex settings applied");
    }

    // Default view + the orbit camera's tightest zoom of both harbor scenes, plus their mesh totals.
    public static void Snapshot(string tag, System.Action done = null)
    {
        AssetDatabase.Refresh();
        Shoot("Assets/Scenes/ApricotHarbor.unity", $"harbor_{tag}");
        Shoot("Assets/Scenes/ApricotHarborPlaza.unity", $"plaza_{tag}");
        if (done != null) steps.Enqueue(done);
    }

    static void Shoot(string scenePath, string name)
    {
        steps.Enqueue(() => { EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single); LogStats(name); });
        float keep = 0f;
        steps.Enqueue(() => Render(Camera.main, null));      // first frame after opening has no depth/normal history
        steps.Enqueue(() => Render(Camera.main, $"{Out}/{name}.png"));
        steps.Enqueue(() =>
        {
            var cam = Camera.main;                          // HarborOrbitCamera zoom limits
            if (cam.GetComponent("CinemachineBrain") is Behaviour brain) brain.enabled = false;  // it rewrites the lens
            if (cam.orthographic)                           // plaza: frame the street behind the court, not its floor
            { keep = cam.orthographicSize; cam.orthographicSize = 3.2f; cam.transform.position += cam.transform.up * 7.5f; }
            else { keep = cam.fieldOfView; cam.fieldOfView = 22f; }
            Render(cam, null);
        });
        steps.Enqueue(() =>
        {
            var cam = Camera.main;
            Render(cam, $"{Out}/{name}_zoom.png");
            if (cam.orthographic) { cam.orthographicSize = keep; cam.transform.position -= cam.transform.up * 7.5f; }
            else cam.fieldOfView = keep;
            if (cam.GetComponent("CinemachineBrain") is Behaviour brain) brain.enabled = true;
        });
    }

    static void LogStats(string name)
    {
        long verts = 0, tris = 0;
        var per = new System.Collections.Generic.Dictionary<string, (int v, long t, int n)>();
        var users = new System.Collections.Generic.SortedSet<string>();
        foreach (var mf in Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
        {
            var m = mf.sharedMesh;
            if (!m) continue;
            var r = mf.GetComponent<Renderer>();
            bool optimised = Models.Contains(AssetDatabase.GetAssetPath(m));
            bool palette = r && r.sharedMaterials.Any(x => x && x.name == "HarborColorsShared");
            if (r && optimised != palette && r.sharedMaterials.Any(x => x && x.name.StartsWith("HarborColors")))
                users.Add(Path.GetFileName(AssetDatabase.GetAssetPath(m)) + ":" + m.name);
            long t = 0;
            for (int i = 0; i < m.subMeshCount; i++) t += m.GetIndexCount(i) / 3;
            verts += m.vertexCount; tris += t;
            per.TryGetValue(m.name, out var e);
            per[m.name] = (m.vertexCount, t, e.n + 1);
        }
        var sb = new StringBuilder($"[HarborMeshTools] {name} verts={verts} tris={tris}");
        foreach (var kv in per.OrderByDescending(kv => kv.Value.v * kv.Value.n).Take(8))
            sb.Append($"\n  {kv.Key} v={kv.Value.v} t={kv.Value.t} x{kv.Value.n}");
        sb.Append($"\n  material mismatches (optimised mesh without HarborColorsShared or the reverse): {users.Count} {string.Join(", ", users.Take(6))}");
        Debug.Log(sb.ToString());
    }

    static void Render(Camera cam, string path, int W = 1920, int H = 1080)
    {
        var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 1 };
        var prev = cam.targetTexture;
        cam.targetTexture = rt;
        var request = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
        if (RenderPipeline.SupportsRenderRequest(cam, request)) RenderPipeline.SubmitRenderRequest(cam, request);
        else cam.Render();
        var active = RenderTexture.active;
        RenderTexture.active = rt;
        var tex = new Texture2D(W, H, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, W, H), 0, 0);
        tex.Apply();
        RenderTexture.active = active;
        cam.targetTexture = prev;
        if (path != null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            File.WriteAllBytes(path, tex.EncodeToPNG());
        }
        Object.DestroyImmediate(tex);
        rt.Release();
        Object.DestroyImmediate(rt);
    }
}
