extends RefCounted
## World +Y, metres, kilograms, seconds. Each vertical column represents
## a constant waterplane area up to its maximum displaceable height.
## This returns force, not an impulse. Sample velocity at the same point.

static func column(depth: float, area: float, height: float, relative_velocity: Vector3,
        drag_per_m2: float, density: float = 1000.0, gravity: float = 9.8) -> Vector3:
    if not relative_velocity.is_finite() or not is_finite(depth) or depth <= 0.0:
        return Vector3.ZERO
    if not is_finite(area) or area <= 0.0 or not is_finite(height) or height <= 0.0:
        return Vector3.ZERO
    if not is_finite(density) or density <= 0.0 or not is_finite(gravity) or gravity <= 0.0:
        return Vector3.ZERO
    if not is_finite(drag_per_m2) or drag_per_m2 < 0.0:
        return Vector3.ZERO
    var submerged := minf(height, depth)
    var lift := density * gravity * area * submerged
    var drag := drag_per_m2 * area * (submerged / height)
    return Vector3.UP * lift - relative_velocity * drag


## One per independent mover. Positive distance means submerged. Sample once
## per physics tick. Use explicit reset on respawn or teleport to avoid a splash.
class Edge:
    var wet := false
    var _seen := false
    var _enter: float
    var _leave: float

    func _init(enter_depth: float, leave_clearance: float):
        _enter = enter_depth
        _leave = leave_clearance

    func reset() -> void:
        _seen = false
        wet = false

    ## 1 enters, -1 leaves, 0 means no confirmed crossing. First sample primes.
    func sample(depth: float) -> int:
        if not is_finite(depth) or not is_finite(_enter) or not is_finite(_leave):
            return 0
        if _enter <= 0.0 or _leave <= 0.0:
            return 0
        if not _seen:
            _seen = true
            wet = depth >= _enter
            return 0
        if not wet and depth >= _enter:
            wet = true
            return 1
        if wet and depth <= -_leave:
            wet = false
            return -1
        return 0


## One per foot. Ground contact is distinct from crossing the water surface.
## The foot can leave and return to the bed without ever leaving deep water.
class Foot:
    var _grounded := false
    var _seen := false

    func reset() -> void:
        _grounded = false
        _seen = false

    func touch(grounded: bool, depth: float) -> bool:
        var landing := _seen and grounded and not _grounded
        _seen = true
        _grounded = grounded
        return landing and is_finite(depth) and depth > 0.0
