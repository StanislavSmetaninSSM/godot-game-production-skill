extends RefCounted
## One fixed-tick producer, one weapon trail. Read the outputs after publishing
## the tick's contacts. All positions are world space (z = 0 for a 2D canvas).
var active: Array[Dictionary] = []
var trail: Array[Dictionary] = []
var births := 0
var wind := 0.0
var _fraction := 0.0
var _tick := -1
var _current := -1
var _last := -1
var _seen := {}
var _samples: int
var _distance: float
var _capacity: int

func _init(trail_samples: int, max_travel: float, burst_capacity: int):
    _samples = trail_samples
    _distance = max_travel
    _capacity = burst_capacity

## Start at zero. -1 cuts immediately. Re-entry requires a larger nonnegative
## ID. Failed validation leaves state unchanged. Stop on failure or resubmit
## the correct tick. Do not draw stale output as a new frame.
func step(tick: int, stroke: int, base: Vector3, tip: Vector3,
        drops_per_tick: float, target_wind: float) -> bool:
    if (_samples < 2 or _capacity < 1 or not is_finite(_distance) or _distance <= 0
            or tick != _tick + 1 or stroke < -1
            or (stroke >= 0 and stroke != _current and stroke <= _last)
            or not base.is_finite() or not tip.is_finite()
            or (stroke >= 0 and base == tip)
            or not is_finite(drops_per_tick) or drops_per_tick < 0 or drops_per_tick > 65535
            or not is_finite(target_wind)):
        return false
    _tick = tick
    for i in range(active.size()-1, -1, -1):
        if tick - active[i].tick >= active[i].life:
            active.remove_at(i)
    if stroke < 0 or stroke != _current:
        trail.clear()
    _current = stroke
    if stroke >= 0:
        _last = stroke
        if not trail.is_empty():
            var old: Dictionary = trail.back()
            if base.distance_to(old.base) > _distance or tip.distance_to(old.tip) > _distance:
                trail.clear()
        if trail.size() == _samples:
            trail.pop_front()
        trail.append({"base": base, "tip": tip, "tick": tick})
    if drops_per_tick == 0:
        _fraction = 0.0
    _fraction += drops_per_tick
    births = floori(_fraction)
    _fraction -= births
    wind = lerpf(wind, target_wind, 0.10)
    return true

## Supply only an accepted first contact from the gameplay owner.
func impact(stroke: int, point: Vector3, life: int) -> bool:
    return stroke == _current and _add(&"impact", stroke, point, life)

## Use a fixed set of named lanes. IDs increase independently within each lane.
func burst(lane: StringName, serial: int, point: Vector3, life: int) -> bool:
    return lane != &"impact" and lane != &"" and _add(lane, serial, point, life)

func _add(lane: StringName, serial: int, point: Vector3, life: int) -> bool:
    if (_tick < 0 or life < 1 or not point.is_finite()
            or serial <= _seen.get(lane, -1) or active.size() >= _capacity):
        return false
    _seen[lane] = serial
    active.append({"lane": lane, "serial": serial, "point": point,
            "tick": _tick, "life": life})
    return true
