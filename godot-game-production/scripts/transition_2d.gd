## One persistent instance per actor. Call once per 60 Hz physics tick after movement.
## See references/2d-transitions.md. This helper never moves a body or emits an impulse.
extends RefCounted

var _stride := 0.0
var _walk := 0.0
var _run := 0.0
var _next := 0
var _floor := true
var _can_cut := false
var _running := false
var _phase := 0.0
var _turn := 1.0
var _target := 1
var _motion := 0.0
var _sprint := 0.0
var _air := 0.0
var _landing := 0


# An infinitesimal negative remainder may round up to exactly 1.0 on reversal.
static func _wrap_phase(value: float) -> float:
    var result := fposmod(value, 1.0)
    return 0.0 if result >= 1.0 else result


## Positive stride is the distance between successive contacts of the same foot.
## Speeds are in game pixels per second. Reset only at a deliberate discontinuity.
func setup(stride: float, walk: float, run: float, face: int = 1,
        grounded: bool = true, phase: float = 0.0) -> bool:
    if (not is_finite(stride) or not is_finite(walk) or not is_finite(run)
            or not is_finite(phase) or stride <= 0 or walk <= 0 or run <= walk
            or absi(face) != 1):
        return false
    _stride = stride
    _walk = walk
    _run = run
    _next = 0
    _floor = grounded
    _can_cut = false
    _running = false
    _phase = _wrap_phase(phase)
    _turn = face
    _target = face
    _motion = 0.0
    _sprint = 0.0
    _air = 0.0 if grounded else 1.0
    _landing = 0
    return true


## axis is intention, travel is signed support-relative displacement, up has negative vy.
## launched/cut are accepted controller edges. A rejected sample does not advance time.
func step(tick: int, axis: float, grounded: bool, travel: float, vy: float,
        launched: bool, cut: bool) -> Dictionary:
    if _stride <= 0.0 or tick != _next:
        return {"ok": false, "reason": "uninitialized or unexpected tick"}
    if (not is_finite(axis) or absf(axis) > 1 or not is_finite(travel)
            or not is_finite(vy) or not is_finite(travel / _stride)):
        return {"ok": false, "reason": "invalid motion"}
    if launched and (not _floor or grounded or cut or vy >= 0):
        return {"ok": false, "reason": "invalid takeoff"}
    if cut and (not _can_cut or grounded or _floor or vy > 0):
        return {"ok": false, "reason": "invalid jump cut"}
    var landed := grounded and not _floor
    var speed := absf(travel) * 60.0
    if grounded and _floor:
        _phase = _wrap_phase(_phase + travel / _stride)
    if absf(axis) > 0.001:
        _target = 1 if axis > 0 else -1
    _turn = move_toward(_turn, float(_target), 1.0 / 7.0)
    var facing := sin(_turn * PI * 0.5)
    var mix := smoothstep(_walk, _run, speed)
    if grounded:
        _running = mix > (0.40 if _running else 0.65)
    _motion = move_toward(_motion, clampf(speed / _walk, 0, 1), 0.10)
    _sprint = move_toward(_sprint, mix, 0.10)
    _air = move_toward(_air, 0.0 if grounded else 1.0, 0.125)
    # The two halves of the sine envelope have equal height at mirrored indices.
    # Re-enter on the rising half, or release from the current depth on takeoff.
    if landed:
        _landing = 12 - mini(_landing, 12 - _landing)
    else:
        if not grounded:
            _landing = mini(_landing, 12 - _landing)
        _landing = maxi(0, _landing - 1)
    var state: String
    if launched:
        state = "launch"
    elif cut:
        state = "cut"
    elif not grounded:
        state = "rise" if vy < 0 else "fall"
    elif landed:
        state = "land"
    elif absf(_turn - _target) > 0.00001 or travel * _target < -0.00001:
        state = "turn"
    elif speed < 0.001:
        state = "idle"
    elif absf(axis) <= 0.001:
        state = "brake"
    else:
        state = "run" if _running else "walk"
    if launched:
        _can_cut = true
    if grounded or cut or vy >= 0:
        _can_cut = false
    _floor = grounded
    _next += 1
    return {"ok": true, "reason": "", "state": state, "phase": _phase,
        "facing": facing, "motion": _motion, "sprint": _sprint, "air": _air,
        "compression": sin(PI * _landing / 12.0), "land": landed}
