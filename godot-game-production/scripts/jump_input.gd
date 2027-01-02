extends RefCounted
## One logical jump action. Call step once before each active physics move,
## with contacts from the preceding move. Empty kind means no new impulse.
var buffer_ticks: int
var grace_ticks: int
var held := false
var _tick := 0
var _floor := -1
var _press := -1
var _released := false
var _cut := false
var _rising := false

func _init(buffer: int = 6, grace: int = 5) -> void:
    buffer_ticks = maxi(0, buffer)
    grace_ticks = maxi(0, grace)

## Latest distinct press wins the single buffer slot. A release can shorten
## an existing jump even if another press arrives before the next move.
func edge(down: bool, echo: bool = false) -> bool:
    if echo or held == down:
        return false
    held = down
    if down:
        _press = _tick
        _released = false
    else:
        if _press >= 0:
            _released = true
        if _rising:
            _cut = true
    return true

## Call on both pause boundaries. Supply the actual held state on resume.
func suspend(still_down: bool = held) -> void:
    held = still_down
    _press = -1
    _floor = -1
    _released = false
    _cut = false
    _rising = false

## wall_sign points away from a wall in contact, or zero. A wall takes
## precedence over expired or recent floor contact, never a current floor.
func step(grounded: bool, wall_sign: int = 0) -> Dictionary:
    if grounded:
        _floor = _tick
        _rising = false
    var kind := ""
    var age := -1
    var cut := _cut and not grounded
    if _press >= 0 and _tick - _press > buffer_ticks:
        _press = -1
    if _press >= 0:
        if grounded:
            kind = "floor"
        elif wall_sign != 0:
            kind = "wall"
        elif _floor >= 0 and _tick - _floor <= grace_ticks:
            kind = "edge"
        if kind != "":
            age = _tick - _press
            _press = -1
            _floor = -1
            cut = _released
            _rising = not cut
    if cut:
        _rising = false
    _cut = false
    _tick += 1
    return {"kind": kind, "away": signi(wall_sign) if kind == "wall" else 0,
            "age": age, "cut": cut}
