extends RefCounted
## One observer per weapon/target pair. See references/3d/combat-animation.md.
## Fixed-radius spheres with linearly moving centres, in one world frame.
## The caller owns gameplay, time, site identity and attack IDs.

var _radii: PackedFloat64Array
var _other: PackedFloat64Array
var _release: float
var _speed: float
var _valid: bool
var _blade := PackedVector3Array()
var _target := PackedVector3Array()
var _held := false
var _last := -1
var _spent := -1


func _init(weapon_radii: PackedFloat64Array, target_radii: PackedFloat64Array,
        release_gap: float, min_closing: float):
    _radii = weapon_radii.duplicate()
    _other = target_radii.duplicate()
    _release = release_gap
    _speed = min_closing
    _valid = (not _radii.is_empty() and not _other.is_empty()
            and is_finite(_release) and _release >= 0.0
            and is_finite(_speed) and _speed > 0.0)
    for radii in [_radii, _other]:
        for radius in radii:
            if not is_finite(radius) or radius <= 0.0:
                _valid = false


func _complete(points: PackedVector3Array, count: int) -> bool:
    if points.size() != count:
        return false
    for point in points:
        if not point.is_finite():
            return false
    return true


func _invalid() -> Dictionary:
    # Never infer travel across a dropped pose. Keep consumed attack IDs.
    _blade.clear()
    _target.clear()
    return {"ok": false, "hit": {}}


## Submit every consecutive pose, even outside active windows.
## attack is -1 for inactive or a monotone nonnegative ID for this interval.
## Closing a window consumes its ID. A new ID cannot hit through held contact.
func advance(blade: PackedVector3Array, target: PackedVector3Array,
        delta: float, attack: int) -> Dictionary:
    if (not _valid or not is_finite(delta) or delta <= 0.0 or attack < -1
            or (attack >= 0 and attack < _last)
            or not _complete(blade, _radii.size()) or not _complete(target, _other.size())):
        return _invalid()
    if attack < 0:
        _spent = _last
    else:
        _last = attack

    var seed := _blade.is_empty()
    var gap := INF
    var depth := 0.0
    var first := INF
    var entry := {}
    for i in blade.size():
        for j in target.size():
            var radius := _radii[i] + _other[j]
            var finish := blade[i] - target[j]
            var start := finish if seed else _blade[i] - _target[j]
            var travel := finish - start
            var length_sq := travel.length_squared()
            if not is_finite(length_sq) or not is_finite(finish.length_squared()):
                return _invalid()
            # Vector3 and radius calculations can have different precision.
            # Snap only the end gap within a few float32 ulps of the radius.
            var tolerance := radius * 2.4e-7
            var end_gap := finish.length() - radius
            if absf(end_gap) <= tolerance:
                end_gap = 0.0
            gap = minf(gap, end_gap)
            # Closest approach determines penetration. The earlier root
            # determines contact time, direction and the two surface points.
            var center := -start.dot(travel) / length_sq if length_sq > 0.0 else 0.0
            var nearest := (start + travel * clampf(center, 0.0, 1.0)).length()
            if center >= 1.0 or seed:
                # Do not reconstruct a tiny end offset as start + a long chord.
                nearest = radius + end_gap
            depth = maxf(depth, radius - nearest)
            var boundary := end_gap == 0.0 and center >= 1.0
            if seed or _held or (nearest > radius and not boundary) or center <= 0.0:
                continue
            var radial_sq := radius * radius - (start + travel * center).length_squared()
            # Near a tangent the discriminant itself is at roundoff scale.
            if radial_sq <= 2.0 * radius * tolerance:
                continue
            var u := clampf(center - sqrt(radial_sq / length_sq), 0.0, 1.0)
            if u >= first:
                continue
            first = u
            var normal := (finish if u == 1.0 else start + travel * u).normalized()
            var closing := -travel.dot(normal) / delta
            var point := _target[j].lerp(target[j], u) + normal * _other[j]
            if not normal.is_finite() or not point.is_finite() or not is_finite(closing):
                return _invalid()
            entry = {"weapon_site": i, "target_site": j, "fraction": u,
                    "normal": normal, "point": point, "closing": closing}

    var hit := {}
    if attack > _spent and not entry.is_empty() and entry.closing >= _speed:
        hit = entry
        hit.attack = attack
        _spent = attack
    # A through-crossing can already be clear at the end of this interval.
    _held = gap <= _release and (gap <= 0.0 or (not seed and (_held or not entry.is_empty())))
    _blade = blade.duplicate()
    _target = target.duplicate()
    return {"ok": true, "hit": hit, "gap": gap, "depth": depth}
