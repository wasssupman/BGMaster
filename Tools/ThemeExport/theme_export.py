#!/usr/bin/env python3
"""BGMaster theme export: committed BGMaster themes -> <main>/Packages/com.bgmaster.themes.

BGMaster is the source of truth. The main repo uses the package unchanged.

  export  --main <repo>   build the package from a BGMaster commit (default HEAD) and copy it in
  check   --main <repo>   compare the package folder with its MANIFEST.json
  commit  --main <repo>   safety checks, then commit only the package folder in the main repo

The source is read from git, never from the working tree, so unsaved or uncommitted editor work in
BGMaster cannot leak into the package. Standard library only.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

TOOL_DIR = os.path.dirname(os.path.abspath(__file__))
BGMASTER = os.path.normpath(os.path.join(TOOL_DIR, "..", ".."))
TEMPLATE = os.path.join(TOOL_DIR, "template")
CONFIG = json.load(open(os.path.join(TOOL_DIR, "themes.json"), encoding="utf-8"))
PKG = CONFIG["package"]
PKG_REL = f"Packages/{PKG}"
MANIFEST = "MANIFEST.json"
UNHASHED = {MANIFEST, MANIFEST + ".meta"}
IGNORED_NAMES = {".DS_Store"}
TEXT_ASSETS = (".unity", ".mat", ".asset", ".prefab", ".controller", ".anim", ".playable",
               ".shadergraph", ".overrideController", ".mask", ".lighting")
INCLUDE_RE = re.compile(r'#include(?:_with_pragmas)?\s+"([^"]+)"')
GUID_RE = re.compile(r"guid: ([0-9a-f]{32})")
RUNTIME_ASMDEF = {
    "name": "BGMaster.Themes",
    "rootNamespace": "",
    "references": ["Unity.Cinemachine", "Unity.RenderPipelines.Universal.Runtime",
                   "Unity.RenderPipelines.Core.Runtime"],
    "autoReferenced": True,
}
EDITOR_ASMDEF = {
    "name": "BGMaster.Themes.Editor",
    "rootNamespace": "",
    "references": [],
    "includePlatforms": ["Editor"],
    "autoReferenced": False,
}


class Fail(Exception):
    pass


# --------------------------------------------------------------------------- git helpers
def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise Fail(f"git {' '.join(args)} 실패: {r.stderr.strip()}")
    return r.stdout


def git_path(repo, name):
    p = git(repo, "rev-parse", "--git-path", name).strip()
    return p if os.path.isabs(p) else os.path.join(repo, p)


class GitTree:
    """Reads files of one BGMaster commit through a single `git cat-file --batch` process."""

    def __init__(self, repo, rev):
        self.repo = repo
        self.sha = git(repo, "rev-parse", "--verify", rev + "^{commit}").strip()
        self.objects = {}
        out = git(repo, "ls-tree", "-r", "-z", "--format=%(objectname) %(path)", self.sha)
        for item in out.split("\0"):
            if item:
                oid, path = item.split(" ", 1)
                self.objects[path] = oid
        self.proc = subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def has(self, path):
        return path in self.objects

    def read(self, path):
        self.proc.stdin.write((self.objects[path] + "\n").encode())
        self.proc.stdin.flush()
        header = self.proc.stdout.readline().split()
        data = self.proc.stdout.read(int(header[2]))
        self.proc.stdout.read(1)
        return data

    def text(self, path):
        return self.read(path).decode("utf-8", errors="ignore")

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()


# --------------------------------------------------------------------------- tracing
def external_guids():
    """GUIDs that live in packages (resolved from this BGMaster checkout), mapped to a package name."""
    found = {}
    roots = [os.path.join(BGMASTER, "Packages"), os.path.join(BGMASTER, "Library", "PackageCache")]
    for root in roots:
        if not os.path.isdir(root):
            continue
        for d, _, files in os.walk(root):
            for f in files:
                if not f.endswith(".meta"):
                    continue
                with open(os.path.join(d, f), errors="ignore") as fh:
                    m = re.search(r"^guid: ([0-9a-f]{32})", fh.read(400), re.M)
                if m:
                    rel = os.path.relpath(d, root).split(os.sep)[0]
                    found[m[1]] = rel.split("@")[0]
    return found


def trace(tree, scenes):
    guid_to_path = {}
    for path in tree.objects:
        if path.startswith("Assets/") and path.endswith(".meta"):
            m = re.search(r"^guid: ([0-9a-f]{32})", tree.text(path)[:400], re.M)
            if m:
                guid_to_path[m[1]] = path[:-5]
    ext = external_guids()
    seen, todo, problems, packages = set(), [], [], set()
    for s in scenes:
        if not tree.has(s):
            raise Fail(f"커밋 {tree.sha[:7]}에 씬이 없습니다: {s}")
        todo.append((s, "(theme scene)"))
    while todo:
        path, ref = todo.pop()
        if path in seen:
            continue
        if not tree.has(path):
            problems.append(f"커밋되지 않은 파일을 참조: {path} (참조: {ref})")
            continue
        if not tree.has(path + ".meta"):
            problems.append(f".meta가 커밋되지 않음: {path}")
            continue
        seen.add(path)
        if path.endswith((".shader", ".hlsl", ".cginc")):
            for inc in INCLUDE_RE.findall(tree.text(path)):
                if inc.startswith("Packages/"):
                    packages.add(inc.split("/")[1])
                    continue
                q = os.path.normpath(os.path.join(os.path.dirname(path), inc)).replace(os.sep, "/")
                todo.append((q, path))
        for q in (path, path + ".meta"):
            if q.endswith(".meta") or q.endswith(TEXT_ASSETS):
                for g in set(GUID_RE.findall(tree.text(q))):
                    if g.startswith("0000000000000000"):
                        continue
                    if g in guid_to_path:
                        todo.append((guid_to_path[g], q))
                    elif g in ext:
                        packages.add(ext[g])
                    else:
                        problems.append(f"알 수 없는 GUID {g} (참조: {q})")
    return seen, packages, problems


def destination(path, scenes):
    """BGMaster path -> path inside the package."""
    if path in scenes:
        return "Scenes/" + os.path.basename(path)
    if path.endswith(".cs"):
        return "Runtime/" + os.path.basename(path)
    if path.startswith("Assets/Art/"):
        return "Art/" + path[len("Assets/Art/"):]
    return None


# --------------------------------------------------------------------------- package files
def det_guid(rel):
    return hashlib.md5(f"{PKG}/{rel}".encode()).hexdigest()


def meta_text(rel, is_dir):
    name = os.path.basename(rel)
    if is_dir:
        body = "folderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n"
    elif name.endswith(".cs"):
        body = ("MonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n"
                "  executionOrder: 0\n  icon: {instanceID: 0}\n")
    elif name.endswith(".asmdef"):
        body = "AssemblyDefinitionImporter:\n  externalObjects: {}\n"
    elif name == "package.json":
        body = "PackageManifestImporter:\n  externalObjects: {}\n"
    elif name.endswith((".json", ".txt", ".md")):
        body = "TextScriptImporter:\n  externalObjects: {}\n"
    else:
        body = "DefaultImporter:\n  externalObjects: {}\n"
    return (f"fileFormatVersion: 2\nguid: {det_guid(rel)}\n{body}"
            "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def write(root, rel, data):
    full = os.path.join(root, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def walk_files(root):
    out = []
    for d, dirs, files in os.walk(root):
        dirs.sort()
        for f in sorted(files):
            if f in IGNORED_NAMES:
                continue
            rel = os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
            out.append(rel)
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_hashes(root):
    return {rel: sha256(os.path.join(root, rel)) for rel in walk_files(root) if rel not in UNHASHED}


def tree_hash(files):
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(f"{rel}\0{files[rel]}\n".encode())
    return h.hexdigest()


def build_package(tree, themes, stage):
    scenes = [s for t in themes for s in CONFIG["themes"][t]["scenes"]]
    seen, packages, problems = trace(tree, scenes)
    mapping = {}
    for path in sorted(seen):
        dest = destination(path, scenes)
        if dest is None:
            problems.append(f"테마 밖 에셋을 참조: {path} (Assets/Art 밖. 테마 폴더로 옮기거나 참조를 지우세요)")
        elif "/Editor/" in "/" + path:
            problems.append(f"에디터 전용 파일이 씬에 참조됨: {path}")
        elif dest in mapping.values():
            other = next(k for k, v in mapping.items() if v == dest)
            problems.append(f"패키지 안 경로가 겹침: {dest} <- {path}, {other}")
        else:
            mapping[path] = dest
    if problems:
        raise Fail("내보낼 수 없습니다:\n  - " + "\n  - ".join(problems))

    for src, dest in mapping.items():
        write(stage, dest, tree.read(src))
        write(stage, dest + ".meta", tree.read(src + ".meta"))
    # mirrored Art/ folders keep their BGMaster folder GUIDs
    for src, dest in mapping.items():
        if not dest.startswith("Art/"):
            continue
        s, d = os.path.dirname(src), os.path.dirname(dest)
        while d != "Art":
            if tree.has(s + ".meta") and not os.path.exists(os.path.join(stage, d + ".meta")):
                write(stage, d + ".meta", tree.read(s + ".meta"))
            s, d = os.path.dirname(s), os.path.dirname(d)

    count = int(git(tree.repo, "rev-list", "--count", tree.sha).strip())
    write(stage, "package.json", json.dumps({
        "name": PKG,
        "version": f"0.1.{count}",
        "displayName": CONFIG["displayName"],
        "description": f"BGMaster {tree.sha[:7]}에서 생성. 이 폴더는 수정하지 말고 BGMaster에서 고친 뒤 다시 내보내세요.",
    }, ensure_ascii=False, indent=2) + "\n")
    write(stage, "Runtime/BGMaster.Themes.asmdef", json.dumps(RUNTIME_ASMDEF, indent=2) + "\n")
    write(stage, "Editor/BGMaster.Themes.Editor.asmdef", json.dumps(EDITOR_ASMDEF, indent=2) + "\n")
    for f in sorted(os.listdir(os.path.join(TEMPLATE, "Editor"))):
        if f.endswith(".cs"):
            with open(os.path.join(TEMPLATE, "Editor", f), "rb") as fh:
                write(stage, "Editor/" + f, fh.read())
    write(stage, ".gitattributes", "* -text\n")

    # every file and folder needs a .meta; generated ones get path-derived GUIDs
    for d, dirs, files in os.walk(stage):
        for name in dirs + files:
            if name.endswith(".meta") or name.startswith("."):
                continue
            full = os.path.join(d, name)
            rel = os.path.relpath(full, stage).replace(os.sep, "/")
            if rel == MANIFEST or os.path.exists(full + ".meta"):
                continue
            write(stage, rel + ".meta", meta_text(rel, os.path.isdir(full)))
    write(stage, MANIFEST + ".meta", meta_text(MANIFEST, False))

    files = file_hashes(stage)
    manifest = {
        "package": PKG,
        "notice": "BGMaster 내보내기 도구가 만든 폴더입니다. 수정하지 마세요.",
        "bgmaster": {"commit": tree.sha, "commitCount": count},
        "themes": {t: CONFIG["themes"][t] for t in themes},
        "requiresPackages": sorted(packages),
        "treeSha256": tree_hash(files),
        "files": [{"path": p, "sha256": files[p]} for p in sorted(files)],
    }
    write(stage, MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return manifest, mapping


# --------------------------------------------------------------------------- commands
def main_repo(path):
    main = os.path.realpath(path)
    if main == os.path.realpath(BGMASTER):
        raise Fail("대상이 BGMaster 자신입니다.")
    if not os.path.isfile(os.path.join(main, "Packages", "manifest.json")):
        raise Fail(f"Unity 프로젝트가 아닙니다 (Packages/manifest.json 없음): {main}")
    return main


def read_manifest(pkg_dir):
    path = os.path.join(pkg_dir, MANIFEST)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def compare(pkg_dir):
    man = read_manifest(pkg_dir)
    if man is None:
        return None, [f"{MANIFEST} 없음"]
    want = {f["path"]: f["sha256"] for f in man["files"]}
    have = file_hashes(pkg_dir)
    problems = [f"없음: {p}" for p in sorted(set(want) - set(have))]
    problems += [f"추가됨: {p}" for p in sorted(set(have) - set(want))]
    problems += [f"바뀜: {p}" for p in sorted(set(want) & set(have)) if want[p] != have[p]]
    if not problems and tree_hash(have) != man["treeSha256"]:
        problems.append("treeSha256 불일치")
    return man, problems


def cmd_export(a):
    main = main_repo(a.main)
    themes = a.themes.split(",") if a.themes else list(CONFIG["themes"])
    unknown = [t for t in themes if t not in CONFIG["themes"]]
    if unknown:
        raise Fail(f"themes.json에 없는 테마: {', '.join(unknown)}")
    target = os.path.join(main, PKG_REL)
    if os.path.exists(target):
        if read_manifest(target) is None and not a.force:
            raise Fail(f"{PKG_REL}가 이미 있는데 {MANIFEST}가 없습니다. 이 도구가 만든 폴더가 아닐 수 있습니다 (--force로 덮어쓰기).")
        _, local = compare(target)
        if local and read_manifest(target) is not None and not a.force:
            raise Fail("메인 저장소에서 패키지가 수정되어 있습니다. 덮어쓰려면 --force:\n  - " + "\n  - ".join(local[:20]))

    tree = GitTree(BGMASTER, a.rev)
    dirty = git(BGMASTER, "status", "--porcelain", "--", "Assets").strip()
    stage = os.path.join(main, "Packages", f".{PKG}.staging")
    old = os.path.join(main, "Packages", f".{PKG}.old")
    for p in (stage, old):
        if os.path.exists(p):
            shutil.rmtree(p)
    try:
        manifest, mapping = build_package(tree, themes, stage)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    finally:
        tree.close()

    if os.path.exists(target):
        os.rename(target, old)
    os.rename(stage, target)
    shutil.rmtree(old, ignore_errors=True)

    print(f"내보냄: BGMaster {manifest['bgmaster']['commit'][:7]} -> {target}")
    print(f"  테마: {', '.join(themes)}  에셋 {len(mapping)}개  파일 {len(manifest['files'])}개 (.meta 포함)")
    print(f"  treeSha256: {manifest['treeSha256'][:16]}")
    if dirty:
        print("  참고: BGMaster Assets에 커밋하지 않은 변경이 있습니다. 내보낸 것은 커밋된 상태입니다.")
    main_deps = json.load(open(os.path.join(main, "Packages", "manifest.json")))["dependencies"]
    embedded = set(os.listdir(os.path.join(main, "Packages")))
    missing = [p for p in manifest["requiresPackages"] if p not in main_deps and p not in embedded
               and not p.startswith("com.unity.render-pipelines.core")]
    if missing:
        print(f"  경고: 메인 프로젝트에 없는 패키지: {', '.join(missing)}")
    print("다음: 메인 에디터에서 화면을 확인한 뒤 `commit`을 실행하세요.")


def cmd_check(a):
    main = main_repo(a.main)
    man, problems = compare(os.path.join(main, PKG_REL))
    if problems:
        print(f"불일치 {len(problems)}건:")
        for p in problems[:50]:
            print("  -", p)
        return 1
    print(f"일치: BGMaster {man['bgmaster']['commit'][:7]}, 파일 {len(man['files'])}개")
    return 0


def cmd_commit(a):
    main = main_repo(a.main)
    if git(main, "rev-parse", "--is-inside-work-tree", check=False).strip() != "true":
        raise Fail("메인 저장소가 git 저장소가 아닙니다.")
    top = os.path.realpath(git(main, "rev-parse", "--show-toplevel").strip())
    if top != main:
        raise Fail(f"Unity 프로젝트가 저장소 최상위가 아닙니다 ({top}). 지금은 최상위만 지원합니다.")
    reasons = []
    branch = git(main, "symbolic-ref", "-q", "--short", "HEAD", check=False).strip()
    if not branch:
        reasons.append("브랜치가 아닌 커밋을 체크아웃한 상태(detached HEAD)입니다")
    for name, what in (("MERGE_HEAD", "병합"), ("rebase-merge", "리베이스"), ("rebase-apply", "리베이스/am"),
                       ("CHERRY_PICK_HEAD", "체리픽"), ("REVERT_HEAD", "되돌리기"), ("BISECT_LOG", "bisect")):
        if os.path.exists(git_path(main, name)):
            reasons.append(f"{what}이 진행 중입니다")
    if os.path.exists(git_path(main, "index.lock")):
        reasons.append("index.lock이 있습니다 (다른 git 작업이 진행 중)")
    man, problems = compare(os.path.join(main, PKG_REL))
    if problems:
        reasons.append("패키지 폴더가 MANIFEST와 다릅니다: " + "; ".join(problems[:5]))
    if reasons:
        raise Fail("커밋하지 않았습니다:\n  - " + "\n  - ".join(reasons))

    git(main, "add", "-A", "--", PKG_REL)
    if not git(main, "diff", "--cached", "--name-only", "--", PKG_REL).strip():
        print("변경 없음: 이미 커밋된 내용과 같습니다.")
        return 0
    sha = man["bgmaster"]["commit"]
    themes = ", ".join(man["themes"])
    msg = a.message or f"Update BGMaster themes ({themes}) to BGMaster {sha[:7]}\n\nBGMaster commit: {sha}\nTree sha256: {man['treeSha256']}\n"
    git(main, "commit", "--only", "-m", msg, "--", PKG_REL)
    head = git(main, "rev-parse", "--short", "HEAD").strip()
    others = git(main, "diff", "--cached", "--name-only").strip()
    print(f"커밋함: {branch} {head} ({PKG_REL}만)")
    if others:
        print("  다른 스테이징 작업은 그대로 남아 있습니다:", ", ".join(others.splitlines()[:10]))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export")
    e.add_argument("--main", required=True)
    e.add_argument("--rev", default="HEAD", help="BGMaster 커밋 (기본 HEAD)")
    e.add_argument("--themes", help="쉼표로 구분. 기본은 themes.json의 전부")
    e.add_argument("--force", action="store_true", help="메인에서 수정된 패키지를 덮어씀")
    c = sub.add_parser("check")
    c.add_argument("--main", required=True)
    m = sub.add_parser("commit")
    m.add_argument("--main", required=True)
    m.add_argument("--message")
    a = ap.parse_args()
    try:
        return {"export": cmd_export, "check": cmd_check, "commit": cmd_commit}[a.cmd](a) or 0
    except Fail as ex:
        print(ex, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
