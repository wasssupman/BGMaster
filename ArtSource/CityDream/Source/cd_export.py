"""CityDream step 4 (Blender side): one FBX per asset + the Unity layout JSON + the light sockets, every FBX verified by
re-import.

    /Applications/Blender.app/Contents/MacOS/Blender -b ArtSource/CityDream/CityDream.blend \
        --python ArtSource/CityDream/Source/cd_export.py

Runs on the saved blend in a background process and does not save it. World meshes (WLD_CityDream) export in place;
library assets (AST_CityDream) export at the origin and the layout places them (SCN_* objects carry 'asset').
Light sockets (LGT_* empties in HLP) go to CityDreamLights.json for CityDreamBuilder. Textures are copied from
ArtSource/CityDream/Textures to Assets/Art/CityDream/Textures. Unity (x, y, z) = Blender (-x, z, -y), yaw negated.
"""
import json
import math
import shutil
from pathlib import Path

import bpy

THEME = Path(bpy.data.filepath).resolve().parent
ROOT = THEME.parents[1]
ART = ROOT / "Assets" / "Art" / "CityDream"
PROPS = ART / "Props"
# the battle area from the pinned composition (29 x 12 since 2026-12-11, its centre 4 m toward +x: CityDreamBuilder
# moves the helper there; the shared builder centres it)
_COMP = json.loads((THEME / "Source" / "composition.json").read_text())
ARENA = tuple(float(v) for v in _COMP["board"])
ZONES = {"SCN_Hero": "Hero", "SCN_Props": "Dressing"}


def bounds(ob):
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
    return [[min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]]


def export(ob, path):
    bpy.ops.object.select_all(action="DESELECT")
    ob.hide_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(
        filepath=str(path), use_selection=True, object_types={"MESH"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="OFF", use_tspace=False,
        colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP", embed_textures=False,
        use_custom_props=False, use_triangles=True)


def unity(v):
    return [round(-v[0], 4), round(v[2], 4), round(-v[1], 4)]


def main():
    vl = bpy.context.view_layer
    for lc in vl.layer_collection.children:
        lc.exclude = False
    vl.update()
    if PROPS.exists():
        for f in PROPS.glob("*.fbx"):
            f.unlink()                      # assets no longer built must not linger as prefabs
    PROPS.mkdir(parents=True, exist_ok=True)
    lib = [o for o in bpy.data.collections["AST_CityDream"].objects if o.type == "MESH"]
    world = [o for o in bpy.data.collections["WLD_CityDream"].objects if o.type == "MESH"]
    expected = {}
    for ob in world:
        expected[ob.name] = (bounds(ob), sorted(m.name for m in ob.data.materials))
        export(ob, PROPS / f"{ob.name}.fbx")
    for ob in lib:
        ob.location, ob.rotation_euler, ob.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
        vl.update()
        expected[ob.name] = (bounds(ob), sorted(m.name for m in ob.data.materials))
        export(ob, PROPS / f"{ob.name}.fbx")
    for name, (bb, mats) in expected.items():
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(PROPS / f"{name}.fbx"))
        new = set(bpy.data.objects) - before
        meshes = [o for o in new if o.type == "MESH"]
        assert len(meshes) == 1, f"{name}: {len(meshes)} meshes"
        m = meshes[0]
        err = max(abs(a - b) for p, q in zip(bb, bounds(m)) for a, b in zip(p, q))
        mats2 = sorted(x.name.split(".")[0] for x in m.data.materials)
        assert err < 0.003, f"{name}: bounds moved {err:.4f}"
        assert mats2 == mats, f"{name}: materials {mats2} != {mats}"
        assert m.data.uv_layers.active is not None, f"{name}: no UVs"
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
    print(f"FBX CHECK {len(expected)}/{len(expected)}")

    records = [dict(name=ob.name, prefab=ob.name, zone="World", position=[0.0, 0.0, 0.0], yaw=0.0) for ob in world]
    for cname, zone in ZONES.items():
        for ob in sorted(bpy.data.collections[cname].objects, key=lambda o: o.name):
            if ob.type != "MESH" or "asset" not in ob:
                continue
            yaw = ob.matrix_world.to_euler().z
            records.append(dict(name=ob.name, prefab=ob["asset"], zone=zone, position=unity(ob.matrix_world.translation),
                                yaw=round(-math.degrees(yaw), 3)))
    used = {r["prefab"] for r in records}
    missing = used - set(expected)
    assert not missing, f"layout uses unexported prefabs {missing}"
    cam = bpy.data.objects["CAM_Battle"]
    doc = dict(arena=dict(width=ARENA[0], depth=ARENA[1]),
               camera=dict(position=unity(cam.location), note="theme-local iso camera, cd_blockout.iso_camera"),
               props=records)
    (ART / "CityDreamLayout.json").write_text(json.dumps(doc, indent=1))
    lights = [dict(name=o.name, kind=o.name.split("_")[1], position=unity(o.location))
              for o in bpy.data.collections["HLP"].objects if o.name.startswith("LGT_") and o.type == "EMPTY"]
    (ART / "CityDreamLights.json").write_text(json.dumps(dict(lights=lights), indent=1))
    print(f"LAYOUT {len(records)} placements, {len(used)} prefabs, {len(lights)} light sockets")

    tex = ART / "Textures"
    tex.mkdir(parents=True, exist_ok=True)
    for f in sorted((THEME / "Textures").glob("T_CD_*.png")):
        shutil.copy2(f, tex / f.name)
    print("TEXTURES", ", ".join(f.name for f in sorted(tex.glob("T_CD_*.png"))))


main()
