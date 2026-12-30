extends RefCounted
## One instance per intact object's lifetime. Call on the physics thread of
## the scene (normally the main thread). The return value is a one-shot grant.

class Budget:
    var limit: int
    var active := 0

    func _init(max_pieces: int):
        limit = maxi(0, max_pieces)

var broken := false
var _threshold: float
var _pool: Budget
var _leased := 0

func _init(threshold: float):
    _threshold = threshold

## Impulse into the surface and outward collision normal, in the same space.
## Returns -1 for no transition, otherwise the number of permitted pieces.
## Zero still means broken. Never gate score or collider removal on available FX.
func impact(impulse: Variant, outward: Variant, requested: int, pool: Budget) -> int:
    if broken or not pool or requested < 0 or not is_finite(_threshold) or _threshold <= 0:
        return -1
    if not (impulse is Vector2 or impulse is Vector3) or typeof(impulse) != typeof(outward):
        return -1
    if not impulse.is_finite() or not outward.is_finite() or outward.is_zero_approx():
        return -1
    var incoming: float = -impulse.dot(outward.normalized())
    if not is_finite(incoming) or incoming < _threshold:
        return -1
    broken = true
    _pool = pool
    _leased = clampi(pool.limit - pool.active, 0, requested)
    pool.active += _leased
    return _leased

## Retire this whole group only after all its bodies have left simulation.
## Also call on unload. A second call cannot spend another object's allocation.
func retire() -> void:
    if _pool:
        _pool.active -= _leased
        _leased = 0
        _pool = null
