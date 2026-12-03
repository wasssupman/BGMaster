using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Apricot Harbor, 21 x 12 battle-area variant (user, 2026-12-02): the harbor theme unchanged, the battle area
// 21 x 12 m, nothing on it, and no border around it - the plaza paving runs on as one town square.
// The original scene (Assets/Scenes/ApricotHarborPlaza.unity, 29 x 12) is not touched.
// Batch entry points:  -executeMethod HarborSquare21.Survey   (Before capture + ground survey + top view)
//                      -executeMethod HarborSquare21.Build    (writes the variant scene and its captures)
public static class HarborSquare21
{
    const string SourceScene = "Assets/Scenes/ApricotHarborPlaza.unity";
    const string Renders = "ArtSource/ApricotHarbor/Renders";
    static string Stamp => System.DateTime.Now.ToString("yyyyMMdd-HHmmss");

    // ------------------------------------------------------------------ survey (read only)
    public static void Survey()
    {
        try
        {
            EditorSceneManager.OpenScene(SourceScene, OpenSceneMode.Single);
            string stamp = Stamp;
            var cam = Camera.main;
            ThemeSceneBuilder.CaptureCamera(cam, Path.Combine(Renders, $"revision_before_ApricotHarborPlaza21_{stamp}.png"));
            TopView(Path.Combine(Renders, $"survey_top_ApricotHarborPlaza_{stamp}.png"), 70f);

            var sb = new StringBuilder("[HarborSquare21] ground survey (world bounds, Unity axes; screen top = -z)\n");
            foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).OrderBy(r => r.bounds.min.y))
            {
                var b = r.bounds;
                if (b.max.x < -30 || b.min.x > 30 || b.max.z < -16 || b.min.z > 16) continue;
                string mats = string.Join(",", r.sharedMaterials.Where(m => m).Select(m => m.name));
                string mesh = r is MeshRenderer ? r.GetComponent<MeshFilter>()?.sharedMesh?.name : r.GetType().Name;
                sb.AppendLine($"  {PathOf(r.transform),-70} min({b.min.x:F2},{b.min.y:F2},{b.min.z:F2}) max({b.max.x:F2},{b.max.y:F2},{b.max.z:F2}) mesh={mesh} mats={mats}");
            }
            Debug.Log(sb.ToString());
            Debug.Log(HeightProfile());
        }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); return; }
        EditorApplication.Exit(0);
    }

    // ground heights along a few lines: temporary mesh colliders on the ground meshes (in memory, never saved)
    public static string HeightProfile()
    {
        var added = new System.Collections.Generic.List<Collider>();
        foreach (var mf in Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None))
        {
            var n = mf.sharedMesh ? mf.sharedMesh.name : "";
            if (n == "Harbor foundations" || n == "Landings and dock stairs" || n == "03_Streets" || n == "Court")
                added.Add(mf.gameObject.AddComponent<MeshCollider>());
        }
        Physics.SyncTransforms();
        var sb = new StringBuilder("[HarborSquare21] ground heights (x, z -> y, mesh)\n");
        void Line(string label, System.Func<float, Vector3> at, float from, float to, float step)
        {
            sb.AppendLine("  " + label);
            for (float s = from; s <= to + 1e-3f; s += step)
            {
                var p = at(s);
                string hit = "-";
                foreach (var h in Physics.RaycastAll(p + Vector3.up * 5f, Vector3.down, 10f).Where(h => added.Contains(h.collider)).OrderBy(h => h.distance).Take(2))
                    hit = hit == "-" ? $"{h.point.y:F3} {h.collider.GetComponent<MeshFilter>()?.sharedMesh?.name}" : hit + $" | {h.point.y:F3} {h.collider.GetComponent<MeshFilter>()?.sharedMesh?.name}";
                sb.AppendLine($"    ({p.x:F2}, {p.z:F2}) -> {hit}");
            }
        }
        foreach (float x in new[] { 0f, 9f, 15f })
            Line($"x = {x}, z from -9 to 9", z => new Vector3(x, 0, z), -9f, 9f, 0.25f);
        foreach (float z in new[] { -6.7f, 0f, 6.7f })
            Line($"z = {z}, x from 12 to 22", x => new Vector3(x, 0, z), 12f, 22f, 0.5f);
        // highest ground point in the old sand bands (the loose stone chips) and the exact kerb / coping edges
        void Band(string label, float x0, float x1, float z0, float z1)
        {
            float best = -9; Vector3 at = default;
            for (float x = x0; x <= x1; x += 0.05f)
                for (float z = z0; z <= z1; z += 0.05f)
                    foreach (var h in Physics.RaycastAll(new Vector3(x, 5, z), Vector3.down, 10f).Where(h => added.Contains(h.collider)))
                        if (h.collider.GetComponent<MeshFilter>().sharedMesh.name == "Harbor foundations" && h.point.y > best) { best = h.point.y; at = h.point; }
            sb.AppendLine($"  {label}: highest foundations point {best:F3} at ({at.x:F2}, {at.z:F2})");
        }
        Band("north band z -7.2..-6.0", -14f, 14f, -7.2f, -6.0f);
        Band("south band z 6.0..7.2", -14f, 14f, 6.0f, 7.2f);
        Band("west band x -16.2..-14.5", -16.2f, -14.5f, -6f, 6f);
        Band("east band x 14.5..16.2", 14.5f, 16.2f, -6f, 6f);
        Line("x = 0, z -7.6..-6.8 fine", z => new Vector3(0, 0, z), -7.6f, -6.8f, 0.05f);
        Line("x = 0, z 7.0..7.7 fine", z => new Vector3(0, 0, z), 7.0f, 7.7f, 0.05f);
        foreach (var c in added) Object.DestroyImmediate(c);
        return sb.ToString();
    }

    // ------------------------------------------------------------------ build the variant
    const string TargetScene = "Assets/Scenes/ApricotHarborPlaza21x12.unity";
    const string PlazaDir = "Assets/Art/ApricotHarbor/Plaza";
    const string PavingTex = PlazaDir + "/HarborSquarePaving.png";      // ArtSource/ApricotHarbor/Source/square_paving.py
    const string PavingMat = PlazaDir + "/HarborSquarePaving.mat";
    const string SquareMesh = PlazaDir + "/HarborSquare.asset";
    static readonly Vector2 Arena = new Vector2(21f, 12f);
    // The paved square: from the north kerb to the quay coping, and out to the side lanes (measured with Survey).
    // - North: the kerb starts at z -7.45 (top 0.062 m), the street behind it is 0.039 m; the paving runs under both.
    // - South: the coping starts at z +7.35 (top 0.020 m); the paving stops just before it.
    // - It sits at 0.025 m: over the old sand-coloured promenade band (about 0 m) and over the loose stone chips and the
    //   thin edging strip the street mesh has along the promenade (0.020 m), which would look like litter on paving.
    const float West = -16.2f, East = 16.2f, North = -8.0f, South = 7.33f, Lift = 0.025f;
    const float TileU = 2048f / 112f, TileV = 1792f / 112f;              // metres per texture repeat (112 px per metre)
    const float SidesIn = 3.0f;                                          // side furniture moved in (user choice B)

    public static void Build()
    {
        try
        {
            ImportPaving();
            var mat = PavingMaterial();
            var mesh = SquarePlane();

            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(TargetScene)) AssetDatabase.DeleteAsset(TargetScene);
            if (!AssetDatabase.CopyAsset(SourceScene, TargetScene)) throw new System.Exception("scene copy failed");
            var scene = EditorSceneManager.OpenScene(TargetScene, OpenSceneMode.Single);

            var plaza = GameObject.Find("Battle Plaza 29 x 12") ?? throw new System.Exception("no Battle Plaza 29 x 12");
            plaza.name = $"Battle Plaza {Arena.x:0} x {Arena.y:0}";
            var court = plaza.transform.Find("Limestone court").gameObject;
            court.name = "Harbor square paving";
            court.GetComponent<MeshFilter>().sharedMesh = mesh;
            court.GetComponent<MeshRenderer>().sharedMaterial = mat;
            var floor = court.GetComponent<BoxCollider>();
            floor.size = new Vector3(Arena.x, floor.size.y, Arena.y);

            var limits = plaza.transform.Find("Arena limits");
            float hx = Arena.x / 2f + 0.1f, hz = Arena.y / 2f + 0.1f;
            Limit(limits, "North", new Vector3(0, 2, -hz), new Vector3(Arena.x + 0.4f, 4, 0.2f));
            Limit(limits, "South", new Vector3(0, 2, hz), new Vector3(Arena.x + 0.4f, 4, 0.2f));
            Limit(limits, "West", new Vector3(-hx, 2, 0), new Vector3(0.2f, 4, Arena.y));
            Limit(limits, "East", new Vector3(hx, 2, 0), new Vector3(0.2f, 4, Arena.y));

            // User choice B (2026-12-02): the side furniture of the promenade (flower boxes, seats, lamps, trees,
            // bunting at |x| about 15-16 m) moves in by SidesIn metres, just outside the narrower battle area, so the
            // square gets its edges from furniture instead of a border.
            foreach (Transform t in GameObject.Find("Promenade").transform)
            {
                var p = t.position;
                if (Mathf.Abs(p.x) < 14.5f || Mathf.Abs(p.z) > 7.6f) continue;
                t.position = new Vector3(p.x - Mathf.Sign(p.x) * SidesIn, p.y, p.z);
            }

            var blockers = Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None)
                .Where(r => r.gameObject != court && !r.name.StartsWith("Spine") && r.bounds.max.y > 0.05f &&
                            r.bounds.max.x > -Arena.x / 2 && r.bounds.min.x < Arena.x / 2 &&
                            r.bounds.max.z > -Arena.y / 2 && r.bounds.min.z < Arena.y / 2 &&
                            r.bounds.size.x < 60f)
                .Select(r => PathOf(r.transform)).ToList();
            Debug.Log("[HarborSquare21] renderers standing on the battle area: " + (blockers.Count == 0 ? "none" : string.Join(", ", blockers)));

            EditorSceneManager.SaveScene(scene);
            string stamp = Stamp;
            ThemeSceneBuilder.CaptureCamera(Camera.main, Path.Combine(Renders, $"revision_after_ApricotHarborPlaza21_{stamp}.png"));
            TopView(Path.Combine(Renders, $"top_ApricotHarborPlaza21_{stamp}.png"), 70f);
            Debug.Log($"[HarborSquare21] built {TargetScene}");
        }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); return; }
        EditorApplication.Exit(0);
    }

    // Preview only (not saved): the side furniture of the promenade (flower boxes, seats, lamps, trees, bunting at
    // |x| about 15-16 m) moved in by `shift` metres toward the 21 m battle area, captured for the user to compare.
    public static void PreviewSidesIn()
    {
        try
        {
            EditorSceneManager.OpenScene(TargetScene, OpenSceneMode.Single);
            const float shift = 3.0f;
            var moved = new StringBuilder();
            foreach (Transform t in GameObject.Find("Promenade").transform)
            {
                var p = t.position;
                if (Mathf.Abs(p.x) < 14.5f || Mathf.Abs(p.z) > 7.6f) continue;
                t.position = new Vector3(p.x - Mathf.Sign(p.x) * shift, p.y, p.z);
                moved.Append($"{t.name} x {p.x:F2}->{t.position.x:F2}; ");
            }
            Debug.Log("[HarborSquare21] preview moved: " + moved);
            string dir = "/private/tmp/claude-501/-Users-sy-dev-BGMaster/dd14b34d-c6eb-4864-b9b1-b09e5e289e93/scratchpad";
            ThemeSceneBuilder.CaptureCamera(Camera.main, Path.Combine(dir, $"preview_sides_in_{Stamp}.png"));
        }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); return; }
        EditorApplication.Exit(0);
    }

    // The Dreamsquad theme is built by ApricotHarborPlazaGame (Assets/Art/ApricotHarborPlaza/Editor) on the theme staging
    // structure (docs/theme-staging.md). The first export (staging folder Assets/_DreamsquadExport, materials made inside
    // Dreamsquad) lived here until 2026-12-03; see git history (83b92e7).

    static void Limit(Transform limits, string name, Vector3 pos, Vector3 size)
    {
        var t = limits.Find(name);
        t.localPosition = pos;
        var box = t.GetComponent<BoxCollider>();
        box.center = Vector3.zero;
        box.size = size;
    }

    static void ImportPaving()
    {
        AssetDatabase.ImportAsset(PavingTex, ImportAssetOptions.ForceSynchronousImport);
        var ti = (TextureImporter)AssetImporter.GetAtPath(PavingTex);
        ti.textureType = TextureImporterType.Default;
        ti.sRGBTexture = true;
        ti.mipmapEnabled = true;
        ti.wrapModeU = TextureWrapMode.Repeat;     // the paving repeats sideways (seamless, see square_paving.py)
        ti.wrapModeV = TextureWrapMode.Clamp;      // one repeat covers the square's depth
        ti.anisoLevel = 4;
        ti.maxTextureSize = 2048;
        ti.SaveAndReimport();
    }

    static Material PavingMaterial()
    {
        var mat = AssetDatabase.LoadAssetAtPath<Material>(PavingMat);
        if (!mat)
        {
            AssetDatabase.CopyAsset(PlazaDir + "/BlossomLimestone.mat", PavingMat);
            mat = AssetDatabase.LoadAssetAtPath<Material>(PavingMat);
        }
        var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(PavingTex);
        mat.SetTexture("_BaseMap", tex);
        if (mat.HasProperty("_MainTex")) mat.SetTexture("_MainTex", tex);
        mat.SetTextureScale("_BaseMap", Vector2.one);
        mat.SetTextureOffset("_BaseMap", Vector2.zero);
        EditorUtility.SetDirty(mat);
        AssetDatabase.SaveAssets();
        return mat;
    }

    static Mesh SquarePlane()
    {
        var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(SquareMesh);
        bool created = !mesh;
        if (created) mesh = new Mesh { name = "HarborSquare" };
        mesh.Clear();
        var v = new[] { new Vector3(West, Lift, North), new Vector3(East, Lift, North), new Vector3(East, Lift, South), new Vector3(West, Lift, South) };
        mesh.vertices = v;
        mesh.uv = v.Select(p => new Vector2((p.x - West) / TileU, (p.z - North) / TileV)).ToArray();
        mesh.normals = Enumerable.Repeat(Vector3.up, 4).ToArray();
        mesh.triangles = new[] { 0, 2, 1, 0, 3, 2 };
        mesh.RecalculateBounds();
        mesh.RecalculateTangents();
        if (created) AssetDatabase.CreateAsset(mesh, SquareMesh);
        else EditorUtility.SetDirty(mesh);
        AssetDatabase.SaveAssets();
        return mesh;
    }

    static string PathOf(Transform t) => t.parent ? PathOf(t.parent) + "/" + t.name : t.name;

    // straight-down orthographic view of the ground around the arena, for planning (not evidence)
    static void TopView(string path, float width)
    {
        var go = new GameObject("TopView");
        var cam = go.AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = width * 0.5f * 9f / 16f;
        cam.transform.SetPositionAndRotation(new Vector3(0, 60, 0), Quaternion.Euler(90, 180, 0));
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = Color.black;
        cam.nearClipPlane = 1; cam.farClipPlane = 120;
        go.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        ThemeSceneBuilder.CaptureCamera(cam, path);
        Object.DestroyImmediate(go);
    }
}
