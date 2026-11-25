"""G4 check (Steampunk): re-import every exported prop FBX and compare it with the Blender library.

Two halves:
  * live Blender (MCP):  exec(open(".../steam_fbx_check.py").read()); reference()   -> writes the library reference json
  * headless Blender:    Blender -b --factory-startup --python steam_fbx_check.py -- <reference.json>
    imports each FBX into an empty scene and checks bounds (2 mm), LGT_ socket names/positions and that the
    materials are only MAT_Steam_*. Prints one line per prop and a final "FBX CHECK n/n".
The FBX use axis -Z forward / Y up with baked space transform, so a re-import into Blender lands back in Blender axes.
"""
import json, os, sys
import bpy

ROOT = "/Users/sy/dev/BGMaster"
PROPS = os.path.join(ROOT, "Assets/Art/Steampunk/Props")
TOL = 0.002


def _bounds(obs):
    pts = [ob.matrix_world @ v.co for ob in obs if ob.type == "MESH" for v in ob.data.vertices]
    return [[round(min(p[i] for p in pts), 4) for i in range(3)], [round(max(p[i] for p in pts), 4) for i in range(3)]]


def reference(path=os.path.join(ROOT, "Library", "steam_fbx_reference.json")):
    ref = {}
    for ob in bpy.data.collections["COL_PropLibrary"].objects:
        if ob.type != "MESH":
            continue
        ref[ob.name] = dict(bounds=_bounds([ob]),
                            sockets={c.name.split(".")[0]: [round(x, 4) for x in (ob.matrix_world @ c.location)]
                                     for c in ob.children})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(ref, open(path, "w"), indent=1)
    print("reference", len(ref), "props ->", path)


def check(ref_path):
    ref = json.load(open(ref_path))
    ok = 0
    for name, r in sorted(ref.items()):
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.ops.import_scene.fbx(filepath=os.path.join(PROPS, name + ".fbx"))
        obs = list(bpy.context.scene.objects)
        meshes = [o for o in obs if o.type == "MESH"]
        errs = []
        b = _bounds(meshes)
        d = max(abs(b[k][i] - r["bounds"][k][i]) for k in range(2) for i in range(3))
        if d > TOL:
            errs.append(f"bounds off by {d * 1000:.1f} mm")
        sockets = {o.name.split(".")[0]: o.matrix_world.translation for o in obs if o.type == "EMPTY"}
        if set(sockets) != set(r["sockets"]):
            errs.append(f"sockets {sorted(set(sockets) ^ set(r['sockets']))}")
        else:
            sd = max([0.0] + [max(abs(sockets[k][i] - r["sockets"][k][i]) for i in range(3)) for k in sockets])
            if sd > TOL:
                errs.append(f"socket off by {sd * 1000:.1f} mm")
        mats = {m.name.split(".")[0] for o in meshes for m in o.data.materials if m}
        if not mats or any(not m.startswith("MAT_Steam_") for m in mats):
            errs.append(f"materials {sorted(mats)}")
        ok += not errs
        print("FBX", name, "OK" if not errs else "FAIL " + "; ".join(errs))
    print(f"FBX CHECK {ok}/{len(ref)}")


if __name__ == "__main__" and "--" in sys.argv:
    check(sys.argv[sys.argv.index("--") + 1])
