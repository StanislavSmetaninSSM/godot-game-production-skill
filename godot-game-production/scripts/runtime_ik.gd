## Two rigid segments plus end orientation, for one Godot 4.7 skeleton.
## Attach via bind(). Supply world transforms after advancing the base clip.
extends SkeletonModifier3D

var reason := "unbound"
var _solver: TwoBoneIK3D
var _goal: Node3D
var _pole: Node3D
var _first := -1
var _middle := -1
var _end := -1
var _support: Node3D
var _anchor := Transform3D.IDENTITY


static func _rigid(t: Transform3D) -> bool:
    return (t.is_finite() and t.basis.determinant() > 0.0
        and (t.basis.transposed() * t.basis).is_equal_approx(Basis.IDENTITY))


func _reject(note: String) -> bool:
    reason = note
    active = false
    if is_instance_valid(_solver):
        _solver.active = false
    return false


func bind(rig: Skeleton3D, first: String, middle: String, end: String) -> bool:
    if get_parent() or not is_instance_valid(rig) or not rig.is_inside_tree():
        return _reject("expected a new helper and a live rig")
    _first = rig.find_bone(first)
    _middle = rig.find_bone(middle)
    _end = rig.find_bone(end)
    if (_first < 0 or _middle < 0 or _end < 0
            or rig.get_bone_parent(_middle) != _first or rig.get_bone_parent(_end) != _middle):
        return _reject("expected a direct three-joint chain")
    _solver = TwoBoneIK3D.new()
    _solver.active = false
    active = false
    rig.add_child(_solver)
    rig.add_child(self)
    _goal = Node3D.new()
    _pole = Node3D.new()
    add_child(_goal)
    add_child(_pole)
    _solver.setting_count = 1
    _solver.set_root_bone(0, _first)
    _solver.set_middle_bone(0, _middle)
    _solver.set_end_bone(0, _end)
    _solver.set_extend_end_bone(0, false)
    _solver.set_target_node(0, _solver.get_path_to(_goal))
    _solver.set_pole_node(0, _solver.get_path_to(_pole))
    reason = "ready"
    return true


func release() -> void:
    _support = null
    _reject("released")


## Call after the last update when the skeleton will outlive this chain.
func dispose() -> void:
    release()
    if is_instance_valid(_solver):
        _solver.queue_free()
    queue_free()


func plant(support: Node3D, world_goal: Transform3D) -> bool:
    release()
    if (not is_instance_valid(support) or not support.is_inside_tree()
            or not _rigid(support.global_transform) or not _rigid(world_goal)):
        return _reject("invalid support or anchor")
    _support = support
    _anchor = support.global_transform.affine_inverse() * world_goal
    reason = "planted"
    return true


func aim_planted(pole_world: Vector3, weight := 1.0) -> bool:
    if (not is_instance_valid(_support) or not _support.is_inside_tree()
            or _support.is_queued_for_deletion() or not _rigid(_support.global_transform)):
        _support = null
        return _reject("lost support")
    return aim(_support.global_transform * _anchor, pole_world, weight)


func aim(world_goal: Transform3D, pole_world: Vector3, weight := 1.0) -> bool:
    if not is_instance_valid(_solver) or not is_inside_tree() or is_queued_for_deletion():
        return _reject("bind before use")
    var rig := get_skeleton()
    if (not _rigid(rig.global_transform) or not _rigid(world_goal)
            or not pole_world.is_finite() or not is_finite(weight) or weight < 0 or weight > 1):
        return _reject("invalid transform, pole or weight")
    var a := rig.get_bone_global_pose(_first)
    var b := rig.get_bone_global_pose(_middle)
    var c := rig.get_bone_global_pose(_end)
    if not (_rigid(a) and _rigid(b) and _rigid(c)):
        return _reject("expected rigid bone transforms")
    var upper := a.origin.distance_to(b.origin)
    var lower := b.origin.distance_to(c.origin)
    var line := rig.to_local(world_goal.origin) - a.origin
    var distance := line.length()
    if distance <= absf(upper - lower) + 0.00001 or distance >= upper + lower - 0.00001:
        return _reject("outside safe reach")
    var direction := line / distance
    if (rig.to_local(pole_world) - a.origin).cross(direction).length() < 0.0001:
        return _reject("pole lies on chain axis")
    _goal.global_transform = world_goal
    _pole.global_position = pole_world
    _solver.influence = weight
    influence = weight
    _solver.active = weight > 0
    active = weight > 0
    reason = "target set"
    return true


func _process_modification_with_delta(_delta: float) -> void:
    var rig := get_skeleton()
    var parent := rig.get_bone_global_pose(_middle)
    var desired := rig.global_basis.inverse() * _goal.global_basis
    var local := parent.basis.inverse() * desired
    rig.set_bone_pose_rotation(_end, local.orthonormalized().get_rotation_quaternion())
