extends RefCounted
## One per attacker. Connect synchronous receivers before the first tick.
## Feed only this interval's strike_contact.advance(...).hit, never cached hits.
signal impact(tick: int, attack: int, victim: int, hit: Dictionary)

var _tick := -1
var _attack := -1
var _last := -1
var _closed := true
var _seen := {}

## Once per physics step before cancellation and contact resolution.
## -1 closes the active window. A cancelled ID stays closed until a new ID.
func begin_tick(tick: int, attack: int) -> bool:
    if tick <= _tick or attack < -1 or (attack >= 0 and attack <= _last and attack != _attack):
        return false
    _tick = tick
    if attack != _attack:
        _attack = attack
        _last = maxi(_last, attack)
        _seen.clear()
        _closed = attack < 0
    return true

func cancel() -> void:
    _closed = true

## Commit before notifying consumers, including reentrant callbacks.
func accept(tick: int, victim: int, hit: Dictionary) -> bool:
    if _closed or tick != _tick or victim < 0 or _seen.has(victim):
        return false
    for key in ["attack", "weapon_site", "target_site"]:
        if typeof(hit.get(key)) != TYPE_INT or hit[key] < 0:
            return false
    if hit.attack != _attack:
        return false
    for key in ["fraction", "closing"]:
        if typeof(hit.get(key)) not in [TYPE_FLOAT, TYPE_INT] or not is_finite(hit[key]):
            return false
    if hit.fraction < 0 or hit.fraction > 1 or hit.closing <= 0:
        return false
    for key in ["normal", "point"]:
        if typeof(hit.get(key)) != TYPE_VECTOR3 or not hit[key].is_finite():
            return false
    if not hit.normal.is_normalized():
        return false
    _seen[victim] = true
    var snapshot := hit.duplicate()
    snapshot.make_read_only()
    impact.emit(tick, _attack, victim, snapshot)
    return true
