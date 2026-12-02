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

    // ------------------------------------------------------------------ Dreamsquad theme export
    // The 21 x 12 square as one Dreamsquad theme prefab (theme key ApricotHarborPlaza, assigned by the dreamsquad
    // coordinating session). Dreamsquad rules (docs/map-editor/level-designer-guide.md): origin = centre of board cell
    // (0,0), 1 cell = 1 m, X+ right, Z+ screen up, art only (no colliders or scripts), URP 2D renderer with
    // BGMaster/Harbor Cel's Universal2D pass. Dreamsquad's Harbor Cel has no shared-vertex mode, so the meshes come
    // from the unoptimized FBX (ArtSource/ApricotHarbor/Unoptimized, copied with new GUIDs into the staging folder).
    // Shared assets with the same GUID in both projects are only referenced: HarborColors, HarborWater, SummerHorizon.
    const string Stage = "Assets/_DreamsquadExport";
    const string StageArt = Stage + "/Theme/ApricotHarborPlaza";
    const string StagePrefab = Stage + "/Themes/ApricotHarborPlaza/ApricotHarborPlaza.prefab";
    const float DreamGroundY = -0.19f;                                   // MapTheme groundY, as the harbor theme
    static readonly string[] ExportRoots = { "SummerHorizon", "Harbor life", "Station street and clocktower",
        "Canal and landings", "Cafe lane", "Market lane", "Promenade", "Battle Plaza 21 x 12" };
    static readonly string[] Dropped = { "Gulls over the canal", "Crossing beacons", "Arena limits" };

    public static void ExportDreamsquad()
    {
        try
        {
            AssetDatabase.Refresh();
            var town = MeshesByName(StageArt + "/ApricotHarborPlazaTown.fbx");
            var quays = MeshesByName(StageArt + "/ApricotHarborPlazaQuays.fbx");
            string squarePath = StageArt + "/ApricotHarborPlazaSquare.asset";
            if (!AssetDatabase.LoadAssetAtPath<Mesh>(squarePath)) AssetDatabase.CopyAsset(SquareMesh, squarePath);
            var square = AssetDatabase.LoadAssetAtPath<Mesh>(squarePath);
            var palette = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/ApricotHarbor/HarborColors.mat");
            var water = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/ApricotHarbor/HarborWater.mat");
            var horizon = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/ApricotHarbor/SummerHorizon.mat");
            var paving = ExportPavingMaterial(palette);

            EditorSceneManager.OpenScene(TargetScene, OpenSceneMode.Single);
            var root = new GameObject("ApricotHarborPlaza");
            var content = new GameObject("Harbor plaza").transform;
            content.SetParent(root.transform, false);
            // the square's centre on the board's centre cell, screen-up turned from -z to +z, paving top at groundY
            content.localPosition = new Vector3((Arena.x - 1f) / 2f, DreamGroundY - Lift, (Arena.y - 1f) / 2f);
            content.localRotation = Quaternion.Euler(0, 180, 0);

            var problems = new StringBuilder();
            foreach (string name in ExportRoots)
            {
                var src = GameObject.Find(name) ?? throw new System.Exception("missing root " + name);
                var copy = Object.Instantiate(src, content);
                copy.name = name;
            }
            foreach (var t in content.GetComponentsInChildren<Transform>(true).Where(t => Dropped.Contains(t.name)).ToList())
                Object.DestroyImmediate(t.gameObject);
            for (int pass = 0; pass < 4; pass++)
                foreach (var c in content.GetComponentsInChildren<Component>(true))
                    if (!(c is Transform || c is MeshFilter || c is MeshRenderer)) Object.DestroyImmediate(c);

            int swapped = 0;
            foreach (var mf in content.GetComponentsInChildren<MeshFilter>(true))
            {
                var m = mf.sharedMesh;
                string path = m ? AssetDatabase.GetAssetPath(m) : "";
                Mesh to = null;
                if (path == "Assets/Art/ApricotHarbor/ApricotHarbor.fbx") town.TryGetValue(m.name, out to);
                else if (path == "Assets/Art/ApricotHarbor/Plaza/PlazaQuays.fbx") quays.TryGetValue(m.name, out to);
                else if (path == SquareMesh) to = square;
                else if (path == "Assets/Art/ApricotHarbor/SummerHorizon.fbx") to = m;
                if (to) { mf.sharedMesh = to; swapped++; }
                else problems.AppendLine($"  no export mesh for {PathOf(mf.transform)} ({m?.name} from {path})");
            }
            foreach (var mr in content.GetComponentsInChildren<MeshRenderer>(true))
            {
                var mats = mr.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    string n = mats[i] ? mats[i].name : "";
                    mats[i] = n == "HarborColorsShared" || n == "HarborColors" ? palette : n == "HarborWater" ? water :
                              n == "SummerHorizon" ? horizon : n == "HarborSquarePaving" ? paving : null;
                    if (!mats[i]) problems.AppendLine($"  no export material for {PathOf(mr.transform)} ({n})");
                }
                mr.sharedMaterials = mats;
                mr.sortingOrder = 0;                                             // theme floor and backdrop: 0-999
            }
            System.IO.Directory.CreateDirectory(Path.GetDirectoryName(StagePrefab));
            PrefabUtility.SaveAsPrefabAsset(root, StagePrefab);
            AddMapTheme(StagePrefab, root.name);
            Debug.Log($"[HarborSquare21] exported {StagePrefab}: {swapped} meshes, " +
                      $"{content.GetComponentsInChildren<MeshRenderer>(true).Length} renderers\n" +
                      (problems.Length > 0 ? "PROBLEMS\n" + problems : "no problems"));

            // a look through the battle camera, moved into the Dreamsquad frame (placement check, not evidence)
            var cam = Camera.main;
            var centre = content.position + Vector3.up * Lift;
            cam.transform.SetPositionAndRotation(centre + content.rotation * BattleCameraDefaults.Position,
                content.rotation * BattleCameraDefaults.Rotation);
            foreach (string name in ExportRoots) GameObject.Find(name).SetActive(false);
            foreach (var g in new[] { "Spine GameObject (GreenElf)", "Spine GameObject (Greatsword)" }) GameObject.Find(g)?.SetActive(false);
            ThemeSceneBuilder.CaptureCamera(cam, Path.Combine(Renders, $"dreamsquad_export_ApricotHarborPlaza_{Stamp}.png"));
        }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); return; }
        EditorApplication.Exit(0);
    }

    // The root's MapTheme. The component lives only in Dreamsquad (Somnia.Features.Map.MapTheme, script guid 817bfda4...),
    // so it is written into the saved prefab as YAML; Dreamsquad resolves it on import.
    static void AddMapTheme(string prefabPath, string rootName)
    {
        string text = File.ReadAllText(prefabPath);
        var docs = System.Text.RegularExpressions.Regex.Split(text, @"(?m)^(?=--- )");
        string rootGo = null;
        foreach (var d in docs)
            if (d.StartsWith("--- !u!4 ") && d.Contains("m_Father: {fileID: 0}"))
                rootGo = System.Text.RegularExpressions.Regex.Match(d, @"m_GameObject: \{fileID: (-?\d+)\}").Groups[1].Value;
        if (string.IsNullOrEmpty(rootGo)) throw new System.Exception("no root in " + prefabPath);
        string id = "2100917810356946094";
        if (text.Contains("&" + id)) throw new System.Exception("MapTheme id already used in " + prefabPath);
        var sb = new StringBuilder();
        foreach (var d in docs)
        {
            string doc = d;
            if (doc.StartsWith("--- !u!1 &" + rootGo + "\n") || doc.StartsWith("--- !u!1 &" + rootGo + "\r"))
                doc = System.Text.RegularExpressions.Regex.Replace(doc, @"(  m_Component:\n(?:  - component: \{fileID: -?\d+\}\n)+)",
                    m => m.Groups[1].Value + "  - component: {fileID: " + id + "}\n");
            sb.Append(doc);
        }
        sb.Append("--- !u!114 &" + id + "\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n" +
                  "  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: " + rootGo + "}\n" +
                  "  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {fileID: 11500000, guid: 817bfda42a845764b8baaa01b102dee6, type: 3}\n" +
                  "  m_Name: \n  m_EditorClassIdentifier: Somnia.Features.Map.Visuals::Somnia.Features.Map.MapTheme\n" +
                  "  themeKey: " + rootName + "\n  boardWidth: " + (int)Arena.x + "\n  boardHeight: " + (int)Arena.y + "\n" +
                  "  compactBoardWidth: 0\n  groundY: " + DreamGroundY.ToString(System.Globalization.CultureInfo.InvariantCulture) + "\n" +
                  "  boardWideSpawnScenery: {fileID: 0}\n");
        File.WriteAllText(prefabPath, sb.ToString());
    }

    static System.Collections.Generic.Dictionary<string, Mesh> MeshesByName(string fbx)
    {
        var d = new System.Collections.Generic.Dictionary<string, Mesh>();
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(fbx).OfType<Mesh>()) d[m.name] = m;
        if (d.Count == 0) throw new System.Exception("no meshes in " + fbx);
        return d;
    }

    // Harbor Cel (the shader both projects share by GUID) with the square's paving, tinted like the palette
    static Material ExportPavingMaterial(Material palette)
    {
        string path = StageArt + "/ApricotHarborPlazaPaving.mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!mat) { mat = new Material(palette.shader); AssetDatabase.CreateAsset(mat, path); }
        mat.CopyPropertiesFromMaterial(palette);
        mat.shaderKeywords = new string[0];
        mat.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(StageArt + "/ApricotHarborPlazaPaving.png"));
        mat.SetTextureScale("_BaseMap", Vector2.one);
        // Harbor Cel paints window glass stripes on the palette atlas swatch u 0.25-0.375, v >= 0.75 (shop and tram
        // panes). The square's uv runs u 0-1.77, so part of the paving got glass stripes: shifting u by one whole
        // repeat moves it out of that range and shows exactly the same paving (u repeats).
        mat.SetTextureOffset("_BaseMap", new Vector2(1f, 0f));
        if (mat.HasProperty("_PaletteCells")) mat.SetFloat("_PaletteCells", 0);
        EditorUtility.SetDirty(mat);
        AssetDatabase.SaveAssets();
        return mat;
    }

    // renders the export prefab with one group of objects hidden at a time, to find what draws the pale stripes
    public static void ProbeStripes()
    {
        try
        {
            EditorSceneManager.OpenScene(TargetScene, OpenSceneMode.Single);
            foreach (var g in EditorSceneManager.GetActiveScene().GetRootGameObjects())
                if (g.name != "Plaza view" && g.name != "Morning Sun") g.SetActive(false);
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(StagePrefab));
            var content = inst.transform.Find("Harbor plaza");
            var cam = Camera.main;
            cam.transform.SetPositionAndRotation(content.position + Vector3.up * Lift + content.rotation * BattleCameraDefaults.Position,
                content.rotation * BattleCameraDefaults.Rotation);
            string dir = "/private/tmp/claude-501/-Users-sy-dev-BGMaster/dd14b34d-c6eb-4864-b9b1-b09e5e289e93/scratchpad/stripes";
            Directory.CreateDirectory(dir);
            ThemeSceneBuilder.CaptureCamera(cam, Path.Combine(dir, "all.png"));
            var targets = content.GetComponentsInChildren<MeshRenderer>(true).Select(r => r.transform).ToList();
            foreach (var t in targets)
            {
                var r = t.GetComponent<MeshRenderer>();
                r.enabled = false;
                ThemeSceneBuilder.CaptureCamera(cam, Path.Combine(dir, "off_" + PathOf(t).Replace("/", "_").Replace(" ", "") + ".png"));
                r.enabled = true;
            }
        }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); return; }
        EditorApplication.Exit(0);
    }

    // which export-prefab renderers cover a ground point (BGMaster scene coordinates, before the Dreamsquad turn)
    public static void ProbeExport()
    {
        try
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(StagePrefab);
            var sb = new StringBuilder("[HarborSquare21] export renderers whose bounds cover the probe area\n");
            var content = prefab.transform.Find("Harbor plaza");
            foreach (var r in prefab.GetComponentsInChildren<MeshRenderer>(true))
            {
                var mf = r.GetComponent<MeshFilter>();
                if (!mf || !mf.sharedMesh) continue;
                var local = content.worldToLocalMatrix * r.transform.localToWorldMatrix;   // into BGMaster scene axes
                var b = mf.sharedMesh.bounds;
                Vector3 mn = Vector3.one * 1e9f, mx = -mn;
                for (int i = 0; i < 8; i++)
                {
                    var c = local.MultiplyPoint3x4(b.center + Vector3.Scale(b.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2f - 1)));
                    mn = Vector3.Min(mn, c); mx = Vector3.Max(mx, c);
                }
                if (mx.x < -11.5f || mn.x > -9.2f || mx.z < 3.5f || mn.z > 7.6f) continue;
                sb.AppendLine($"  {PathOf(r.transform)} mesh={mf.sharedMesh.name} mats={string.Join(",", r.sharedMaterials.Select(m => m ? m.name : "null"))} min({mn.x:F2},{mn.y:F2},{mn.z:F2}) max({mx.x:F2},{mx.y:F2},{mx.z:F2})");
            }
            Debug.Log(sb.ToString());
        }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); return; }
        EditorApplication.Exit(0);
    }

    // what the variant scene renders: mesh source, mesh, materials, components (for the Dreamsquad export)
    public static void ListDependencies()
    {
        try
        {
            EditorSceneManager.OpenScene(TargetScene, OpenSceneMode.Single);
            var sb = new StringBuilder("[HarborSquare21] dependencies\n");
            var meshSrc = new System.Collections.Generic.Dictionary<string, int>();
            var matSrc = new System.Collections.Generic.Dictionary<string, int>();
            foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None))
            {
                string mesh = "-", src = "-";
                if (r is MeshRenderer) { var m = r.GetComponent<MeshFilter>()?.sharedMesh; if (m) { mesh = m.name; src = AssetDatabase.GetAssetPath(m); } }
                else if (r is SkinnedMeshRenderer smr && smr.sharedMesh) { mesh = smr.sharedMesh.name; src = AssetDatabase.GetAssetPath(smr.sharedMesh); }
                meshSrc[src] = meshSrc.TryGetValue(src, out var n) ? n + 1 : 1;
                foreach (var mt in r.sharedMaterials) { string p = mt ? AssetDatabase.GetAssetPath(mt) + " (" + mt.shader.name + ")" : "null"; matSrc[p] = matSrc.TryGetValue(p, out var k) ? k + 1 : 1; }
                sb.AppendLine($"  {PathOf(r.transform),-80} {r.GetType().Name} mesh={mesh} src={src} active={r.gameObject.activeInHierarchy}");
            }
            sb.AppendLine("mesh sources:"); foreach (var kv in meshSrc) sb.AppendLine($"  {kv.Value,4} {kv.Key}");
            sb.AppendLine("materials:"); foreach (var kv in matSrc) sb.AppendLine($"  {kv.Value,4} {kv.Key}");
            var comps = new System.Collections.Generic.Dictionary<string, int>();
            foreach (var c in Object.FindObjectsByType<Component>(FindObjectsSortMode.None)) { var t = c.GetType().Name; comps[t] = comps.TryGetValue(t, out var k) ? k + 1 : 1; }
            sb.AppendLine("components:"); foreach (var kv in comps.OrderBy(k => k.Key)) sb.AppendLine($"  {kv.Value,4} {kv.Key}");
            sb.AppendLine("roots:"); foreach (var g in EditorSceneManager.GetActiveScene().GetRootGameObjects()) sb.AppendLine($"  {g.name} active={g.activeSelf}");
            Debug.Log(sb.ToString());
        }
        catch (System.Exception e) { Debug.LogException(e); EditorApplication.Exit(1); return; }
        EditorApplication.Exit(0);
    }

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
