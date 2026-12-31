extends RefCounted
## Planar, integer-tick perception memory. Supply null for unavailable observations.
## One instance per observer. The mover owns path feasibility and actual position.
var _points: Array
var _cursor := 0
var _last := -1
var _mode := "patrol"
var _memory := Vector2.ZERO
var _observed := -1
var _since := 0
var _grace: int
var _search: int
var _investigate: int
var _reach: float
var _valid: bool

func _init(points: Array, lost_ticks: int, search_ticks: int, sound_ticks: int, reach: float):
    _points = points.duplicate()
    _grace = lost_ticks
    _search = search_ticks
    _investigate = sound_ticks
    _reach = reach
    _valid = (points.size() >= 2 and mini(lost_ticks, mini(search_ticks, sound_ticks)) > 0
        and reach > 0.0 and is_finite(reach))
    for p in points:
        if typeof(p) != TYPE_VECTOR2 or not p.is_finite():
            _valid = false
    if _valid:
        for i in points.size():
            if points[i].distance_to(points[i-1]) <= reach * 2.0:
                _valid = false

## First frame may start at any nonnegative tick. Invalid input changes nothing.
## Seen has priority. Sound is a pulse, accepted only on patrol or return.
func advance(tick: int, at: Vector2, seen: Variant, heard: Variant) -> Dictionary:
    if not _valid or tick < 0 or (_last >= 0 and tick != _last + 1) or not at.is_finite():
        return {"ok": false}
    for sample in [seen, heard]:
        if sample != null and (typeof(sample) != TYPE_VECTOR2 or not sample.is_finite()):
            return {"ok": false}
    _last = tick
    var previous := _mode
    var reason := ""
    if seen != null:
        if _mode != "chase":
            reason = "sighted" if _mode != "search" else "reacquired"
        elif tick > _observed + 1:
            reason = "visible_again"
        _mode = "chase"
        _memory = seen
        _observed = tick
    elif _mode == "chase":
        if tick - _observed >= _grace:
            _mode = "search"
            reason = "lost_sight"
        elif tick == _observed + 1:
            reason = "last_seen"
    elif _mode == "investigate":
        if at.distance_to(_memory) <= _reach or tick - _since >= _investigate:
            reason = "source_reached" if at.distance_to(_memory) <= _reach else "sound_timeout"
            _mode = "search"
    elif _mode == "search":
        if tick - _since >= _search:
            _mode = "return"
            reason = "search_timeout"
    elif heard != null:
        _mode = "investigate"
        _memory = heard
        _observed = tick
        reason = "heard"
    elif at.distance_to(_points[_cursor]) <= _reach:
        reason = "resumed" if _mode == "return" else "waypoint"
        _mode = "patrol"
        _cursor = (_cursor + 1) % _points.size()
    if previous != _mode:
        _since = tick
    var tracking := _mode != "patrol" and _mode != "return"
    var goal: Vector2 = _memory if tracking else _points[_cursor]
    return {"ok": true, "state": _mode, "reason": reason, "goal": goal,
        "waypoint": _cursor, "observed": _observed if tracking else -1, "since": _since}
