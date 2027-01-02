extends RefCounted
## Static-world follow shot for a known sequence of physics samples.
## Y up, radians. Yaw zero places the lens behind a subject facing -Z.
var pitch := deg_to_rad(18.0)
var low_pitch := deg_to_rad(8.0)
var reach: float
var minimum: float
var _configured: bool
var _query := PhysicsShapeQueryParameters3D.new()

func _init(mask: int, distance: float, min_distance: float, radius: float):
    reach = distance
    minimum = min_distance
    var sphere := SphereShape3D.new()
    _configured = radius > 0.0 and is_finite(radius) and mask > 0 and is_finite(distance) and is_finite(min_distance)
    if _configured:
        sphere.radius = radius
    _query.shape = sphere
    _query.collision_mask = mask if _configured else 0

static func arm(yaw: float, elevation: float) -> Vector3:
    return Vector3(sin(yaw) * cos(elevation), sin(elevation), cos(yaw) * cos(elevation))

## Check initial overlap separately. cast_motion ignores initial intersections.
func _fraction(space: PhysicsDirectSpaceState3D, start: Vector3, move: Vector3) -> float:
    if not _configured or not start.is_finite() or not move.is_finite():
        return 0.0
    _query.transform = Transform3D(Basis.IDENTITY, start)
    _query.motion = Vector3.ZERO
    if not space.intersect_shape(_query, 1).is_empty():
        return 0.0
    if move.is_zero_approx():
        return 1.0
    _query.motion = move
    return space.cast_motion(_query)[0]

func clear_path(space: PhysicsDirectSpaceState3D, start: Vector3, end: Vector3) -> bool:
    return _fraction(space, start, end - start) >= 1.0 and _fraction(space, end, Vector3.ZERO) > 0.0

## Available boom length in metres. Keep a small gap at an actual hit.
func limit(space: PhysicsDirectSpaceState3D, pivot: Vector3, direction: Vector3) -> float:
    if direction.is_zero_approx():
        return 0.0
    var f := _fraction(space, pivot, direction.normalized() * reach)
    return reach if f >= 1.0 else maxf(0.0, f * reach - 0.04)

## For an upper bound, expand each restriction before smoothing. Every term
## contributing to sample i is then <= its original cap, even at a single post.
static func _ease(values: Array, span: int, cap: bool) -> Array:
    var values_in := values.duplicate()
    var last := values.size() - 1
    if cap:
        for i in values.size():
            var v: float = values[i]
            for j in range(maxi(i - span, 0), mini(i + span, last) + 1):
                v = minf(v, values[j])
            values_in[i] = v
    var out := []
    var weights := []
    var total := 0.0
    for j in range(-span, span + 1):
        var w := 1.0 + cos(PI * j / (span + 1.0))
        total += w
        weights.append(w)
    for i in values.size():
        var base: float = values_in[i]
        var delta := 0.0
        for j in weights.size():
            delta += (values_in[clampi(i + j - span, 0, last)] - base) * weights[j]
        out.append(base + delta / total)
    return out

static func _failure(i: int, reason: String) -> Dictionary:
    return {"ok": false, "index": i, "reason": reason, "shots": []}

## Sample keys: pivot (Vector3) and yaw (float). Span is the smoothing
## half-width in physics ticks. Replan on layout changes, never during draw.
func plan(space: PhysicsDirectSpaceState3D, samples: Array, span: int) -> Dictionary:
    if not _configured or not is_finite(minimum) or not is_finite(reach):
        return _failure(-1, "invalid configuration")
    if samples.is_empty() or span < 1 or minimum <= 0 or minimum > reach or _query.collision_mask == 0:
        return _failure(-1, "invalid route, span, mask or distance")
    if not is_finite(low_pitch) or not is_finite(pitch) or low_pitch > pitch or absf(pitch) >= PI/2 or absf(low_pitch) >= PI/2:
        return _failure(-1, "invalid elevations")
    span = mini(span, samples.size())
    var yaw := []
    for i in samples.size():
        var row = samples[i]
        if not row is Dictionary or not row.get("pivot") is Vector3 or not row.pivot.is_finite():
            return _failure(i, "invalid pivot")
        if typeof(row.get("yaw")) not in [TYPE_FLOAT, TYPE_INT] or not is_finite(row.yaw):
            return _failure(i, "invalid heading")
        var a: float = row.yaw
        if i > 0:
            a = yaw[i-1] + wrapf(a - yaw[i-1], -PI, PI)
        yaw.append(a)
    yaw = _ease(yaw, span, false)
    var elevation := []
    for i in samples.size():
        var p: Vector3 = samples[i].pivot
        var duck := limit(space, p, arm(yaw[i], pitch)) < reach and limit(space, p, arm(yaw[i], low_pitch)) >= reach
        elevation.append(low_pitch if duck else pitch)
    elevation = _ease(elevation, span, true)
    var lengths := []
    for i in samples.size():
        var length := limit(space, samples[i].pivot, arm(yaw[i], elevation[i]))
        if length < minimum:
            return _failure(i, "insufficient clearance")
        lengths.append(length)
    lengths = _ease(lengths, span, true)
    var shots := []
    for i in samples.size():
        var p: Vector3 = samples[i].pivot
        var eye: Vector3 = p + arm(yaw[i], elevation[i]) * lengths[i]
        if not clear_path(space, p, eye):
            return _failure(i, "obstructed boom")
        if i > 0 and not clear_path(space, shots[i-1].eye, eye):
            return _failure(i, "obstructed transition")
        shots.append({"eye": eye, "pivot": p, "yaw": yaw[i], "pitch": elevation[i], "length": lengths[i]})
    return {"ok": true, "shots": shots}
