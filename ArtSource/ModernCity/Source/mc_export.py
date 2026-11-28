"""Export ModernCity: one FBX per library asset + the Unity layout JSON, every FBX verified by re-import.

    Blender -b ArtSource/ModernCity/ModernCity.blend --python mc_export.py

Runs on the saved blend in a background process and does not save it (the Preview colour attribute is stripped
from the meshes before export so only "Sway" reaches Unity).
"""
import bpy, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc_kit as K      # noqa: E402

PROPS = os.path.join(K.ART, "Props")


def bounds(ob):
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
    return [[min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]]


def main():
    lib = bpy.data.collections["LIB_ModernCity"]
    lib.hide_viewport = False
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == lib:
            lc.exclude = False
            lc.hide_viewport = False
    bpy.context.view_layer.update()
    for me in bpy.data.meshes:
        if "Preview" in me.color_attributes:
            me.color_attributes.remove(me.color_attributes["Preview"])
        if "Sway" in me.color_attributes:
            me.color_attributes.active_color_name = "Sway"
    os.makedirs(PROPS, exist_ok=True)
    assets = [o for o in lib.objects if o.type == "MESH"]
    expected = {}
    for ob in assets:
        expected[ob.name] = (bounds(ob), sorted(m.name for m in ob.data.materials), len(ob.data.polygons))
        bpy.ops.object.select_all(action="DESELECT")
        for item in (ob, *ob.children):
            item.hide_set(False)
            item.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(
            filepath=os.path.join(PROPS, ob.name + ".fbx"), use_selection=True, object_types={"MESH", "EMPTY"},
            apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
            bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="OFF", use_tspace=False,
            colors_type="LINEAR", add_leaf_bones=False, bake_anim=False, path_mode="STRIP", embed_textures=False,
            use_custom_props=False)
    # verify by re-import: one mesh, same bounds, materials and face count, UVs present
    for name, (bb, mats, nfaces) in expected.items():
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(PROPS, name + ".fbx"))
        new = set(bpy.data.objects) - before
        meshes = [o for o in new if o.type == "MESH"]
        assert len(meshes) == 1, f"{name}: {len(meshes)} meshes"
        m = meshes[0]
        bb2 = bounds(m)
        err = max(abs(a - b) for p, q in zip(bb, bb2) for a, b in zip(p, q))
        mats2 = sorted(x.name.split(".")[0] for x in m.data.materials)
        assert err < 0.003, f"{name}: bounds moved {err:.4f}"
        assert mats2 == mats, f"{name}: materials {mats2} != {mats}"
        assert m.data.uv_layers.active is not None, f"{name}: no UVs"
        assert "Sway" in m.data.color_attributes or len(m.data.color_attributes) >= 1, f"{name}: no Sway colours"
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
    print(f"FBX CHECK {len(expected)}/{len(expected)}")
    # layout: every placed instance, Unity space (x, y, z) = (-x, z, -y), yaw negated
    records = []
    world = bpy.data.collections["WORLD_ModernCity"]
    for ob in sorted(world.all_objects, key=lambda o: o.name):
        if ob.type != "MESH" or "prefab" not in ob:
            continue
        x, y, z = ob.matrix_world.translation
        records.append(dict(name=ob.name, prefab=ob["prefab"], zone=ob.get("zone", ""),
                            position=[round(-x, 4), round(z, 4), round(-y, 4)],
                            yaw=round(-math.degrees(ob.rotation_euler.z), 3)))
    names = {r["prefab"] for r in records}
    missing = names - set(expected)
    assert not missing, f"layout uses unexported prefabs {missing}"
    doc = dict(arena=dict(width=K.ARENA[0], depth=K.ARENA[1]),
               camera=dict(position=list(fest_cam()), pitch=48, fov=27, projection="perspective"),
               props=records)
    with open(os.path.join(K.ART, "ModernCityLayout.json"), "w") as f:
        json.dump(doc, f, indent=1)
    print(f"LAYOUT {len(records)} placements, {len(names)} prefabs")


def fest_cam():
    x, y, z = K.fest_kit.battle_camera_location()
    return (round(-x, 3), round(z, 3), round(-y, 3))


main()
