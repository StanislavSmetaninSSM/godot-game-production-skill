"""Regression test for contacts on surfaces with unused vertices."""

import sys
import bpy

sys.path.insert(0, sys.argv[-1])
from blender_audit import contact, describe
from compare_3d import delivery_delta

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
for i, h in enumerate((3, 0, 1)):
    mesh = bpy.data.meshes.new(str(i))
    points = [(0, 0, h), (0, 1, h), (1, 0, h)]
    if i == 0:
        points.append((0, 0, 0))
    if i == 2:
        points[1] = (0, 0, h)
    mesh.from_pydata(points, [], [(0, 1, 2)])
    scene.collection.objects.link(bpy.data.objects.new(str(i), mesh))

graph = bpy.context.evaluated_depsgraph_get()
result = contact(scene, graph, ["0", "1"])
assert abs(result["sampled_gap_upper_bound"] - 3) < 1e-6, result
assert result["samples"] == 6, result
try:
    contact(scene, graph, ["2", "1"])
except ValueError:
    pass
else:
    raise AssertionError("A degenerate face supplied a contact surface")
print("CONTACT_SURFACES_OK")

mesh = bpy.data.meshes.new("Patch")
mesh.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2), (2, 3, 0)])
obj = bpy.data.objects.new("Patch", mesh)
scene.collection.objects.link(obj)
for name in ("Fur", "Tip"):
    mesh.materials.append(bpy.data.materials.new(name))


def snapshot(index):
    mesh.polygons[1].material_index = index
    mesh.update()
    bpy.context.view_layer.update()
    row = describe(obj, bpy.context.evaluated_depsgraph_get())
    return dict(schema="local-model/v1", frame=1, objects={"Patch": row}, clips={})


before, after = snapshot(1), snapshot(0)
delta = delivery_delta(before, after, 0.001)
assert any(change[1] == "used_slots" for change in delta), delta
print("MATERIAL_ASSIGNMENT_OK")
