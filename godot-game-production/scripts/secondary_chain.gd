## One visual strand in a stable frame. Use Vector3(x, y, 0) for 2D.
extends RefCounted

## Natural angular frequency in rad/s, damping ratio and guide deviation in radians.
var rate := 22.0
var damping := 0.78
var cone := 0.95
var reason := "uninitialized"
var _points := PackedVector3Array()
var _velocity := PackedVector3Array()
var _lengths := PackedFloat64Array()

## Read-only snapshot. Entry zero is the current socket, the last entry is the tip.
var points: PackedVector3Array:
    get:
        return _points.duplicate()


func _reject(note: String) -> bool:
    reason = note
    return false


## Seed at spawn or a discontinuity. A failed reset leaves no live strand.
func reset(guide: PackedVector3Array) -> bool:
    _points.clear()
    _velocity.clear()
    _lengths.clear()
    if guide.size() < 2 or not guide[0].is_finite():
        return _reject("need a finite root and at least one segment")
    for i in range(1, guide.size()):
        var distance := guide[i].distance_to(guide[i-1])
        if not is_finite(distance) or distance < 0.00001:
            _lengths.clear()
            return _reject("invalid length at segment %d" % i)
        _lengths.append(distance)
    _points = guide.duplicate()
    _velocity.resize(guide.size())
    _velocity.fill(Vector3.ZERO)
    reason = "reset"
    return true


## Call once per physics sample. An optional pure predicate receives (a, b, end_index).
## A failed step never commits a partial chain. Discard the old pose on failure.
func step(guide: PackedVector3Array, dt: float, acceleration := Vector3.ZERO,
        clear_segment := Callable()) -> bool:
    if _points.is_empty() or guide.size() != _points.size():
        return _reject("reset with a complete guide first")
    if (not is_finite(dt) or dt <= 0.0 or dt > 1.0/30 + 0.000001
            or not is_finite(rate) or rate <= 0.0 or rate * dt > 0.85
            or not is_finite(damping) or damping <= 0.0 or damping > 2.0
            or not is_finite(cone) or cone <= 0.0 or cone >= PI/2):
        return _reject("invalid timestep, response or cone")
    if not acceleration.is_finite() or not guide[0].is_finite():
        return _reject("invalid acceleration or socket")
    if not clear_segment.is_null() and not clear_segment.is_valid():
        return _reject("invalid clearance predicate")
    var next := PackedVector3Array([guide[0]])
    var speeds := PackedVector3Array([Vector3.ZERO])
    for i in range(1, guide.size()):
        var length := _lengths[i-1]
        var rest := guide[i] - guide[i-1]
        if not rest.is_finite() or absf(rest.length()-length) > length*0.002:
            return _reject("guide length changed at segment %d" % i)
        var axis := rest.normalized()
        var omega := rate * (1.0 - 0.35 * i / float(guide.size()-1))
        var drag := 2.0*damping*omega
        var force := (guide[i] - _points[i]) * omega * omega + acceleration
        var speed := (_velocity[i] + force*dt) / (1.0 + dt*drag + dt*dt*omega*omega)
        var offset := _points[i] + speed*dt - next[-1]
        if not offset.is_finite() or not is_finite(offset.length_squared()):
            return _reject("unstable segment %d" % i)
        var along := offset.dot(axis)
        var side := offset - axis*along
        var direction := axis
        if along > 0 and side.length() <= along*tan(cone):
            direction = offset.normalized()
        elif side.length() > 0.000001*length:
            direction = (axis*cos(cone) + side.normalized()*sin(cone)).normalized()
        var point := next[-1] + direction*length
        var v := (point - _points[i])/dt
        if (not v.is_finite() or not point.is_finite()
                or absf(point.distance_to(next[-1])-length) > length*.002):
            return _reject("insufficient precision at segment %d" % i)
        if not clear_segment.is_null():
            var clear = clear_segment.call(next[-1], point, i)
            if typeof(clear) != TYPE_BOOL or not clear:
                return _reject("blocked segment %d" % i)
        next.append(point)
        speeds.append(v)
    _points = next
    _velocity = speeds
    reason = "advanced"
    return true
