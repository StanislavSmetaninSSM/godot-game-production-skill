extends RefCounted
## Upright +Y recovery for a static world. Use inside _physics_process.
## Supply a solid-world mask that excludes every part of this character.
enum { DRIVE, FALL, RISE }
var owner := DRIVE
var feet := Vector3.ZERO
var _radius := 0.0
var _height := 0.0
var _mask := 0
var _reach := 0.0

func configure(radius: float, height: float, mask: int, reach: float) -> bool:
    if owner != DRIVE or not is_finite(radius) or not is_finite(height) or not is_finite(reach):
        return false
    if radius <= 0 or height < 2 * radius or mask <= 0 or reach <= 0:
        return false
    _radius = radius
    _height = height
    _mask = mask
    _reach = reach
    return true

func drop() -> bool:
    if owner != DRIVE or not _mask:
        return false
    owner = FALL
    return true

func _clear(space: PhysicsDirectSpaceState3D, shape: Shape3D, a: Vector3, b: Vector3) -> bool:
    var q := PhysicsShapeQueryParameters3D.new()
    q.collision_mask = _mask
    q.shape = shape
    q.transform = Transform3D(Basis.IDENTITY, a)
    if not space.intersect_shape(q, 1).is_empty():
        return false
    if a != b:
        q.motion = b - a
        var result := space.cast_motion(q)
        if result.size() != 2 or result[0] < 1.0:
            return false
        q.motion = Vector3.ZERO
        q.transform = Transform3D(Basis.IDENTITY, b)
        if not space.intersect_shape(q, 1).is_empty():
            return false
    return true

## Return an empty dictionary on failure. A world origin is never a failure sentinel.
## Test support, the full upright shape, then a two-segment clearance envelope
## for the pelvis. Author and test the actual limb paths separately.
func landing(space: PhysicsDirectSpaceState3D, pelvis: Vector3, candidate: Vector3) -> Dictionary:
    if not space or not _mask or not pelvis.is_finite() or not candidate.is_finite():
        return {}
    var start := Vector3(candidate.x, pelvis.y + _radius, candidate.z)
    var query := PhysicsRayQueryParameters3D.create(start, start - Vector3.UP * (_height + _radius), _mask)
    var ground := space.intersect_ray(query)
    if ground.is_empty() or ground.normal.y < .8:
        return {}
    var floor_point: Vector3 = ground.position
    if floor_point.distance_to(pelvis) > _reach:
        return {}
    var base: Vector3 = floor_point + Vector3.UP * (.012 + _radius * (1.0 / ground.normal.y - 1.0))
    var torso := CapsuleShape3D.new()
    torso.radius = _radius
    torso.height = _height
    var center := base + Vector3.UP * (_height * .5)
    if not _clear(space, torso, center, center):
        return {}
    var probe := SphereShape3D.new()
    probe.radius = _radius
    var bend := Vector3(pelvis.x, center.y, pelvis.z)
    if not _clear(space, probe, pelvis, bend) or not _clear(space, probe, bend, center):
        return {}
    return {"feet": base, "normal": ground.normal, "bend": bend}

func begin_rise(space: PhysicsDirectSpaceState3D, pelvis: Vector3, candidate: Vector3) -> bool:
    if owner != FALL:
        return false
    var result := landing(space, pelvis, candidate)
    if result.is_empty():
        return false
    feet = result.feet
    owner = RISE
    return true

func resume() -> bool:
    if owner != RISE:
        return false
    owner = DRIVE
    return true
