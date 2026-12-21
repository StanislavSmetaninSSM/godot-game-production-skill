## Two rigid links in one 2D pose space. See references/2d-rigging.md.
extends RefCounted

const EPS := 0.00001
var _owner: Node2D
var _local := Transform2D.IDENTITY
## Read only after follow(current_hit) returns true.
var pose := Transform2D.IDENTITY


static func _fail(why: String) -> Dictionary:
    return {"ok": false, "reason": why, "joint": Vector2.ZERO, "tip": Vector2.ZERO}


## The pole selects the joint's side of the root-goal line.
static func solve(root: Vector2, goal: Vector2, pole: Vector2, upper: float, lower: float) -> Dictionary:
    if not root.is_finite() or not goal.is_finite() or not pole.is_finite():
        return _fail("invalid point")
    if not is_finite(upper) or not is_finite(lower) or minf(upper, lower) <= EPS:
        return _fail("invalid length")
    var distance := root.distance_to(goal)
    if distance <= EPS:
        return _fail("coincident target")
    if not is_finite(distance) or distance > upper + lower or distance < absf(upper - lower):
        return _fail("out of reach")
    var axis := (goal - root) / distance
    var normal := Vector2(-axis.y, axis.x)
    var direction := normal.dot(pole - root)
    var x := (distance * distance + (upper - lower) * (upper + lower)) / (2.0 * distance)
    var height := sqrt(maxf(upper * upper - x * x, 0.0))
    if height > EPS and absf(direction) <= EPS:
        return _fail("ambiguous bend")
    var joint := root + axis * x + normal * signf(direction) * height
    if not joint.is_finite():
        return _fail("invalid solution")
    return {"ok": true, "reason": "", "joint": joint, "tip": goal}


## World targets. Direct child, unit scale, no skew, explicit +X axes.
## On failure neither bone changes. Returned points use the upper parent's space.
static func aim(a: Bone2D, b: Bone2D, goal: Vector2, pole: Vector2) -> Dictionary:
    if not is_instance_valid(a) or not is_instance_valid(b) or b.get_parent() != a:
        return _fail("invalid chain")
    var frame := a.get_parent() as Node2D
    if (not frame or a.top_level or b.top_level or not frame.global_transform.is_finite()
            or absf(frame.global_transform.determinant()) <= EPS):
        return _fail("invalid frame")
    if not b.position.is_equal_approx(Vector2(a.get_length(), 0)):
        return _fail("invalid joint offset")
    for bone: Bone2D in [a, b]:
        if (not bone.scale.is_equal_approx(Vector2.ONE) or not is_zero_approx(bone.skew)
                or not is_zero_approx(bone.get_bone_angle())):
            return _fail("expected unscaled +X links")
    var r := solve(a.position, frame.to_local(goal), frame.to_local(pole),
            a.get_length(), b.get_length())
    if r.ok:
        a.rotation = a.position.angle_to_point(r.joint)
        b.rotation = r.joint.angle_to_point(r.tip) - a.rotation
    return r


## One instance per anchor. Plant only on a controller-confirmed new contact.
func plant(body: Node2D, desired: Transform2D) -> bool:
    release()
    if (not is_instance_valid(body) or body.is_queued_for_deletion() or not desired.is_finite()
            or not body.global_transform.is_finite() or absf(body.global_transform.determinant()) <= EPS):
        return false
    _owner = body
    _local = body.global_transform.affine_inverse() * desired
    return follow(body)


## Pass the current query result, including null on loss. Never auto-reacquire.
func follow(current_hit: Node2D) -> bool:
    if (is_instance_valid(_owner) and current_hit == _owner and not _owner.is_queued_for_deletion()
            and absf(_owner.global_transform.determinant()) > EPS):
        pose = _owner.global_transform * _local
        if pose.is_finite():
            return true
    release()
    return false


func release() -> void:
    _owner = null
    _local = Transform2D.IDENTITY
    pose = Transform2D.IDENTITY
