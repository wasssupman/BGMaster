// Generated into com.bgmaster.themes by BGMaster Tools/ThemeExport. Do not edit in the game project.
//
// BGMaster is the source of truth for this package. This file:
//  - marks every asset in the package as not editable and blocks saving, moving and deleting it;
//  - reports a package file that changed on disk as soon as Unity re-imports it;
//  - checks the package folder against MANIFEST.json before every player build (and once on load).
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.VersionControl;
using UnityEngine;

namespace BGMaster.Themes.Editor
{
    public static class ThemePackage
    {
        public const string Name = "com.bgmaster.themes";
        public const string AssetRoot = "Packages/" + Name + "/";
        const string Manifest = "MANIFEST.json";
        static readonly HashSet<string> Unhashed = new HashSet<string> { Manifest, Manifest + ".meta" };

        public static bool Owns(string path) =>
            !string.IsNullOrEmpty(path) && path.Replace('\\', '/').StartsWith(AssetRoot, StringComparison.Ordinal);

        public static string FolderOnDisk()
        {
            var info = UnityEditor.PackageManager.PackageInfo.FindForAssetPath(AssetRoot + "package.json");
            return info != null ? info.resolvedPath : Path.GetFullPath(AssetRoot);
        }

        [Serializable] class Entry { public string path; public string sha256; }
        [Serializable] class Source { public string commit; }
        [Serializable] class ManifestData { public Source bgmaster; public string treeSha256; public Entry[] files; }

        static Dictionary<string, string> LoadManifest(string root, out string commit)
        {
            commit = "?";
            var manifestPath = Path.Combine(root, Manifest);
            if (!File.Exists(manifestPath)) return null;
            var data = JsonUtility.FromJson<ManifestData>(File.ReadAllText(manifestPath));
            commit = data.bgmaster != null ? data.bgmaster.commit : "?";
            return data.files.ToDictionary(f => f.path, f => f.sha256);
        }

        static string HashFile(SHA256 sha, string full)
        {
            using (var fs = File.OpenRead(full))
                return BitConverter.ToString(sha.ComputeHash(fs)).Replace("-", "").ToLowerInvariant();
        }

        /// <summary>Differences between the whole package folder and MANIFEST.json; empty when they match.</summary>
        public static List<string> Verify(out string commit)
        {
            var root = FolderOnDisk();
            var want = LoadManifest(root, out commit);
            if (want == null) return new List<string> { Manifest + " 없음" };
            var have = new Dictionary<string, string>();
            using (var sha = SHA256.Create())
            {
                foreach (var full in Directory.GetFiles(root, "*", SearchOption.AllDirectories))
                {
                    if (Path.GetFileName(full) == ".DS_Store") continue;
                    var rel = full.Substring(root.Length).TrimStart('/', '\\').Replace('\\', '/');
                    if (Unhashed.Contains(rel)) continue;
                    have[rel] = HashFile(sha, full);
                }
            }
            var problems = new List<string>();
            foreach (var p in want.Keys.Except(have.Keys).OrderBy(p => p, StringComparer.Ordinal)) problems.Add("없음: " + p);
            foreach (var p in have.Keys.Except(want.Keys).OrderBy(p => p, StringComparer.Ordinal)) problems.Add("추가됨: " + p);
            foreach (var p in want.Keys.Intersect(have.Keys).OrderBy(p => p, StringComparer.Ordinal))
                if (want[p] != have[p]) problems.Add("바뀜: " + p);
            return problems;
        }

        /// <summary>Same check limited to the given asset paths (and their .meta files).</summary>
        public static List<string> VerifyPaths(IEnumerable<string> assetPaths, out string commit)
        {
            var root = FolderOnDisk();
            var want = LoadManifest(root, out commit);
            var problems = new List<string>();
            if (want == null) { problems.Add(Manifest + " 없음"); return problems; }
            using (var sha = SHA256.Create())
            {
                foreach (var asset in assetPaths.Where(Owns))
                {
                    var rel0 = asset.Replace('\\', '/').Substring(AssetRoot.Length);
                    foreach (var rel in new[] { rel0, rel0 + ".meta" })
                    {
                        if (Unhashed.Contains(rel)) continue;
                        var full = Path.Combine(root, rel);
                        bool exists = File.Exists(full), listed = want.ContainsKey(rel);
                        if (exists && !listed) problems.Add("추가됨: " + rel);
                        else if (!exists && listed) problems.Add("없음: " + rel);
                        else if (exists && HashFile(sha, full) != want[rel]) problems.Add("바뀜: " + rel);
                    }
                }
            }
            return problems;
        }

        public static string Report(List<string> problems, string commit) =>
            $"[BGMaster Themes] 패키지가 BGMaster {Short(commit)}에서 내보낸 상태와 다릅니다 ({problems.Count}건). " +
            "메인에서 고치지 말고 BGMaster에서 고친 뒤 다시 내보내세요.\n  - " + string.Join("\n  - ", problems.Take(20));

        static string Short(string c) => c != null && c.Length > 7 ? c.Substring(0, 7) : c;

        [MenuItem("Tools/BGMaster Themes/Verify Package")]
        static void VerifyMenu()
        {
            var problems = Verify(out var commit);
            if (problems.Count == 0) Debug.Log($"[BGMaster Themes] 일치: BGMaster {Short(commit)}");
            else Debug.LogError(Report(problems, commit));
        }

        [InitializeOnLoadMethod]
        static void VerifyOnLoad()
        {
            EditorApplication.delayCall += () =>
            {
                var problems = Verify(out var commit);
                if (problems.Count > 0) Debug.LogWarning(Report(problems, commit));
            };
        }
    }

    sealed class ThemePackageGuard : AssetModificationProcessor
    {
        const string Blocked = "[BGMaster Themes] 이 패키지는 BGMaster가 원본이라 여기서 저장할 수 없습니다. BGMaster에서 고친 뒤 다시 내보내세요: ";

        static bool IsOpenForEdit(string[] paths, List<string> notEditable, StatusQueryOptions options) => Check(paths, notEditable);
        static bool CanOpenForEdit(string[] paths, List<string> notEditable, StatusQueryOptions options) => Check(paths, notEditable);

        static bool Check(string[] paths, List<string> notEditable)
        {
            var ok = true;
            foreach (var p in paths)
                if (ThemePackage.Owns(p)) { notEditable.Add(p); ok = false; }
            return ok;
        }

        static string[] OnWillSaveAssets(string[] paths)
        {
            var blocked = paths.Where(ThemePackage.Owns).ToArray();
            if (blocked.Length == 0) return paths;
            Debug.LogWarning(Blocked + string.Join(", ", blocked));
            return paths.Where(p => !ThemePackage.Owns(p)).ToArray();
        }

        static AssetMoveResult OnWillMoveAsset(string from, string to)
        {
            if (!ThemePackage.Owns(from) && !ThemePackage.Owns(to)) return AssetMoveResult.DidNotMove;
            Debug.LogWarning(Blocked + from + " -> " + to);
            return AssetMoveResult.FailedMove;
        }

        static AssetDeleteResult OnWillDeleteAsset(string path, RemoveAssetOptions options)
        {
            if (!ThemePackage.Owns(path)) return AssetDeleteResult.DidNotDelete;
            Debug.LogWarning(Blocked + path);
            return AssetDeleteResult.FailedDelete;
        }
    }

    /// <summary>Reports a package file that changed on disk the moment Unity re-imports it.
    /// Some editor paths write an asset without OnWillSaveAssets (e.g. MoveAsset saves a dirty asset first).</summary>
    sealed class ThemePackageImportWatch : AssetPostprocessor
    {
        static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] movedTo, string[] movedFrom)
        {
            var touched = imported.Concat(deleted).Concat(movedTo).Concat(movedFrom).Where(ThemePackage.Owns).ToArray();
            if (touched.Length == 0) return;
            var problems = ThemePackage.VerifyPaths(touched, out var commit);
            if (problems.Count > 0) Debug.LogError(ThemePackage.Report(problems, commit));
        }
    }

    sealed class ThemePackageBuildCheck : IPreprocessBuildWithReport
    {
        public int callbackOrder => -1000;

        public void OnPreprocessBuild(BuildReport report)
        {
            var problems = ThemePackage.Verify(out var commit);
            if (problems.Count > 0) throw new BuildFailedException(ThemePackage.Report(problems, commit));
        }
    }
}
