## One independently scheduled foot. Use with a bound runtime_ik.gd chain.
## Sole convention: Y up, X width, Z length, origin at center of contact.
extends RefCounted

var sole := Transform3D.IDENTITY
var reason := "free"
var excluded: Array[RID] = []
var _chain: SkeletonModifier3D
var _offset: Transform3D
var _half: Vector2
var _mask: int
var _body: PhysicsBody3D
var _anchor: Transform3D


func _init(chain: SkeletonModifier3D, bone_to_sole: Transform3D, half_extents: Vector2, mask: int):
    _chain = chain
    _offset = bone_to_sole
    _half = half_extents
    _mask = mask


## Constant world velocity at the sole center and yaw in radians/s around world up.
static func predict(now: Transform3D, velocity: Vector3, yaw_rate: float, seconds: float) -> Transform3D:
    return Transform3D(Basis(Vector3.UP, yaw_rate * seconds) * now.basis,
        now.origin + velocity * seconds)


func release(note := "free") -> bool:
    _body = null
    if is_instance_valid(_chain):
        _chain.release()
    reason = note
    return false


func _ready_to_aim() -> bool:
    return (is_instance_valid(_chain) and _chain.is_inside_tree()
        and _chain._rigid(_offset) and _half.is_finite()
        and _half.x > 0.0 and _half.y > 0.0 and _mask != 0)


## Confirm a proposed sole plane, not a search for the nearest available surface.
func _probe(space: PhysicsDirectSpaceState3D, pose: Transform3D) -> PhysicsBody3D:
    if not space or not _chain._rigid(pose) or pose.basis.y.y < 0.7:
        return null
    var support: PhysicsBody3D
    for p in [Vector2.ZERO, Vector2(0,1), Vector2(0,-1),
            Vector2(1,1), Vector2(-1,1), Vector2(1,-1), Vector2(-1,-1)]:
        var point := pose * Vector3(p.x * _half.x, 0, p.y * _half.y)
        var dy := pose.basis.y * 0.025
        var ray := PhysicsRayQueryParameters3D.create(point + dy, point - dy, _mask, excluded)
        var hit := space.intersect_ray(ray)
        if hit.is_empty() or not hit.collider is PhysicsBody3D:
            return null
        var body: PhysicsBody3D = hit.collider
        if (body.is_queued_for_deletion() or not body.is_inside_tree()
                or not _chain._rigid(body.global_transform) or (support and support != body)
                or point.distance_to(hit.position) > 0.002 or pose.basis.y.dot(hit.normal) < 0.9994):
            return null
        support = body
    return support


func _aim(pose: Transform3D, pole: Vector3, weight: float) -> bool:
    if not _chain.aim(pose * _offset.affine_inverse(), pole, weight):
        return release(_chain.reason)
    sole = pose
    return true


## Explicit contact event. Never call this on every stance tick.
func land(space: PhysicsDirectSpaceState3D, pose: Transform3D, pole: Vector3) -> bool:
    release()
    if not _ready_to_aim():
        return release("invalid setup")
    _body = _probe(space, pose)
    if not _body:
        return release("no full support")
    _anchor = _body.global_transform.affine_inverse() * pose
    reason = "landed"
    return _aim(pose, pole, 1.0)


func hold(space: PhysicsDirectSpaceState3D, pole: Vector3) -> bool:
    if (not _ready_to_aim() or not is_instance_valid(_body) or not _body.is_inside_tree()
            or _body.is_queued_for_deletion()):
        return release("lost support")
    var pose := _body.global_transform * _anchor
    if _probe(space, pose) != _body:
        return release("support changed")
    reason = "held"
    return _aim(pose, pole, 1.0)


## Sample a smooth transfer. Caller validates the path and refreshes the landing forecast.
func swing(start: Transform3D, target: Transform3D, phase: float, lift: float,
        pole: Vector3, weight := 1.0) -> bool:
    _body = null
    if (not _ready_to_aim() or not _chain._rigid(start) or not _chain._rigid(target)
            or not is_finite(phase) or phase < 0 or phase > 1 or not is_finite(lift) or lift < 0):
        return release("invalid swing")
    var pose := start.interpolate_with(target, smoothstep(0.0, 1.0, phase))
    pose.origin.y += lift * 16.0 * phase * phase * (1.0 - phase) * (1.0 - phase)
    reason = "swing"
    return _aim(pose, pole, weight)
