"""SkyIsland docx step 07 (Blender side): one FBX per asset + the Unity layout JSON, every FBX verified by re-import.

    /Applications/Blender.app/Contents/MacOS/Blender -b ArtSource/SkyIsland/SkyIsland.blend \
        --python ArtSource/SkyIsland/Source/sky_export.py

Runs on the saved blend in a background process and does not save it. The ground's 'Mask' colour attribute is
stripped (only 'Sway' reaches Unity, where the shared cel shader reads vertex colour as sway). Textures are copied
from ArtSource/SkyIsland/Textures to Assets/Art/SkyIsland/Textures.
"""
import json
import math
import shutil
from pathlib import Path

import bpy

THEME = Path(bpy.data.filepath).resolve().parent
ROOT = THEME.parents[1]
ART = ROOT / "Assets" / "Art" / "SkyIsland"
PROPS = ART / "Props"
ARENA = (21.0, 12.0)
REF_CAM = (0.0, -23.2, 26.0)
WORLD_MESHES = {"TER_Island_Main": "Terrain", "TER_Terrace": "Terrain", "TER_Island_Neighbour": "Terrain",
                "SM_SI_TerraceWall": "Main", "SM_SI_SkyBackdrop": "Sky"}
ZONES = {"SCN_Main": "Main", "SCN_Hero": "Hero", "SCN_Dressing": "Dressing", "SCN_Sky": "Sky"}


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
        use_custom_props=False, use_triangles=True)   # concave leaf-card n-gons triangulated here, not by Unity


def main():
    vl = bpy.context.view_layer
    for lc in vl.layer_collection.children:
        if lc.name in ("AST_SkyIsland", "SCN_SkyIsland"):
            lc.exclude = False
    vl.update()
    for me in bpy.data.meshes:
        if "Mask" in me.color_attributes:
            me.color_attributes.remove(me.color_attributes["Mask"])
        if "Sway" in me.color_attributes:
            me.color_attributes.active_color_name = "Sway"
    PROPS.mkdir(parents=True, exist_ok=True)

    # library assets at the origin (the layout carries the placement), plus the world-space meshes
    lib = [o for o in bpy.data.collections["AST_SkyIsland"].objects if o.type == "MESH"]
    for ob in lib:
        ob.location = (0, 0, 0)
        ob.rotation_euler = (0, 0, 0)
        ob.scale = (1, 1, 1)
    world = [bpy.data.objects[n] for n in WORLD_MESHES]
    vl.update()
    expected = {}
    for ob in lib + world:
        name = ob.name
        expected[name] = (bounds(ob), sorted(m.name for m in ob.data.materials), len(ob.data.polygons))
        export(ob, PROPS / f"{name}.fbx")

    for name, (bb, mats, nfaces) in expected.items():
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
        assert "Mask" not in m.data.color_attributes, f"{name}: mask colours leaked"
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
    print(f"FBX CHECK {len(expected)}/{len(expected)}")

    # layout: Unity (x, y, z) = Blender (-x, z, -y), yaw negated; scale kept for the theme builder
    records = []
    for name, zone in WORLD_MESHES.items():
        records.append(dict(name=name, prefab=name, zone=zone, position=[0.0, 0.0, 0.0], yaw=0.0, scale=1.0))
    for cname, zone in ZONES.items():
        for ob in sorted(bpy.data.collections[cname].objects, key=lambda o: o.name):
            if ob.type != "MESH" or "asset" not in ob:
                continue
            x, y, z = ob.matrix_world.translation
            yaw = ob.matrix_world.to_euler().z
            s = ob.matrix_world.to_scale().x
            records.append(dict(name=ob.name, prefab=ob["asset"], zone=zone,
                                position=[round(-x, 4), round(z, 4), round(-y, 4)],
                                yaw=round(-math.degrees(yaw), 3), scale=round(s, 4)))
    used = {r["prefab"] for r in records}
    missing = used - set(expected)
    assert not missing, f"layout uses unexported prefabs {missing}"
    cam = [round(-REF_CAM[0], 3), round(REF_CAM[2], 3), round(-REF_CAM[1], 3)]
    doc = dict(arena=dict(width=ARENA[0], depth=ARENA[1]),
               camera=dict(position=cam, pitch=48, fov=27, projection="perspective"), props=records)
    (ART / "SkyIslandLayout.json").write_text(json.dumps(doc, indent=1))
    print(f"LAYOUT {len(records)} placements, {len(used)} prefabs")

    tex = ART / "Textures"
    tex.mkdir(parents=True, exist_ok=True)
    for f in sorted((THEME / "Textures").glob("T_SI_*.png")):
        shutil.copy2(f, tex / f.name)
    print("TEXTURES", ", ".join(f.name for f in sorted(tex.glob("T_SI_*.png"))))


main()
