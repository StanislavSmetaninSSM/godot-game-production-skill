## Local contact constraints for small unskinned props, or sibling CanvasItems.
extends RefCounted

var _rest: ArrayMesh
var _affected: PackedInt32Array
var _data: Array[Array] = []


## Bind an immutable source once. All surfaces must be plain, unskinned triangles.
func bind_mesh(rest: ArrayMesh, affected: PackedInt32Array) -> bool:
    _rest = null
    _data.clear()
    if rest == null or affected.is_empty() or rest.get_blend_shape_count() != 0:
        return false
    var count := rest.get_surface_count()
    for i in affected:
        if i < 0 or i >= count:
            return false
    for i in count:
        var a := rest.surface_get_arrays(i)
        if (rest.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES
                or a[Mesh.ARRAY_BONES] != null or a[Mesh.ARRAY_WEIGHTS] != null):
            return false
        var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
        for p in points:
            if not p.is_finite():
                return false
        _data.append(a)
    _affected = affected.duplicate()
    _rest = rest
    return true


## Pass the common plane expressed in this mesh's rigid local frame. The two
## owners keep opposite signs. Always deform from rest, never last tick's result.
func resolve(boundary: Plane, side: int, gap: float, softness: float) -> ArrayMesh:
    if (_rest == null or side not in [-1, 1] or not boundary.is_finite()
            or not boundary.normal.is_normalized() or not is_finite(gap) or gap < 0.0
            or not is_finite(softness) or softness <= 0.0):
        return null
    var result := ArrayMesh.new()
    var n := boundary.normal * side
    var limit := boundary.d * side + gap * .5
    for i in _data.size():
        var a := _data[i].duplicate()
        if i in _affected:
            var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX].duplicate()
            var normals: PackedVector3Array
            var tangents: PackedFloat32Array
            var has_normals := a[Mesh.ARRAY_NORMAL] != null
            var has_tangents := a[Mesh.ARRAY_TANGENT] != null
            if has_normals:
                normals = a[Mesh.ARRAY_NORMAL].duplicate()
            if has_tangents:
                tangents = a[Mesh.ARRAY_TANGENT].duplicate()
            for j in points.size():
                var p := points[j]
                var h := n.dot(p) - limit
                if h >= softness:
                    continue
                # C1 transition into a strictly positive distance. The slope
                # drives the tangent transform and inverse transpose for normals.
                var scale := softness / (2.0 * softness - h)
                var slope := scale * scale
                if not is_finite(slope) or slope <= 0.0:
                    return null
                points[j] = p + n * (softness * scale - h)
                if not points[j].is_finite():
                    return null
                if has_normals:
                    var v := normals[j]
                    normals[j] = (v * slope + n * (n.dot(v) * (1.0 - slope))).normalized()
                if has_tangents:
                    var k := j * 4
                    var t := Vector3(tangents[k], tangents[k+1], tangents[k+2])
                    t = (t + n * (n.dot(t) * (slope - 1.0))).normalized()
                    tangents[k] = t.x
                    tangents[k+1] = t.y
                    tangents[k+2] = t.z
            a[Mesh.ARRAY_VERTEX] = points
            if has_normals:
                a[Mesh.ARRAY_NORMAL] = normals
            if has_tangents:
                a[Mesh.ARRAY_TANGENT] = tangents
        result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
        if result.get_surface_count() != i + 1:
            return null
        result.surface_set_material(i, _rest.surface_get_material(i))
        result.surface_set_name(i, _rest.surface_get_name(i))
    return result


## Move only the fabric. Keep loops, hardware and hair alive on their own layers.
func place_cover(fabric: CanvasItem, under: Array, above: Array, rear: bool,
        profile_z: int, rear_z: int) -> bool:
    if (not is_instance_valid(fabric) or not fabric.get_parent() or under.is_empty()
            or profile_z < RenderingServer.CANVAS_ITEM_Z_MIN
            or rear_z > RenderingServer.CANVAS_ITEM_Z_MAX or profile_z >= rear_z):
        return false
    for item in under + above:
        if (not item is CanvasItem or not is_instance_valid(item) or item == fabric
                or item.get_parent() != fabric.get_parent() or item.top_level or fabric.top_level
                or item.z_as_relative != fabric.z_as_relative):
            return false
    for item in under:
        if item.z_index <= profile_z or item.z_index >= rear_z:
            return false
    for item in above:
        if item.z_index <= rear_z:
            return false
    fabric.z_index = rear_z if rear else profile_z
    return true


## Minimum nonnegative translation of a rigid outer part along an approved
## unit axis. Plane normal points out of the protected volume. All arguments
## share one orthonormal frame. INF means invalid or beyond the allowed travel.
func outward_travel(points: PackedVector3Array, boundary: Plane, axis: Vector3,
        clearance: float, max_travel: float) -> float:
    if (points.is_empty() or not boundary.is_finite() or not boundary.normal.is_normalized()
            or not axis.is_finite() or not axis.is_normalized()
            or not is_finite(clearance) or clearance < 0.0
            or not is_finite(max_travel) or max_travel < 0.0):
        return INF
    var gain := boundary.normal.dot(axis)
    if gain <= 0.00001:
        return INF
    var minimum := INF
    for point in points:
        var distance := boundary.distance_to(point)
        if not is_finite(distance):
            return INF
        minimum = minf(distance, minimum)
    var travel := maxf(0.0, (clearance - minimum) / gain)
    return travel if is_finite(travel) and travel <= max_travel else INF
