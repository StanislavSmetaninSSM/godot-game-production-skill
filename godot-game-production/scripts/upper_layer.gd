## One instance per actor and independent action. Physics ticks start at zero.
extends RefCounted

var _rise := 0
var _fall := 0
var _commit := 0
var _next := 0
var _age := 0
var _level := 0.0


## Exact animation track paths relative to the mixer's root.
## The caller must verify membership against the actual clips and rig.
static func filtered(paths: Array) -> AnimationNodeBlend2:
    if paths.is_empty():
        return null
    var node := AnimationNodeBlend2.new()
    node.filter_enabled = true
    node.sync = true
    for path in paths:
        if typeof(path) != TYPE_NODE_PATH or path.is_empty() or path.is_absolute():
            return null
        if node.is_path_filtered(path):
            return null
        node.set_filter_path(path, true)
    return node


## A successful setup starts a new sequence. Invalid values leave the old one intact.
func setup(rise_ticks: int, fall_ticks: int, commit_ticks: int) -> bool:
    if mini(rise_ticks, mini(fall_ticks, commit_ticks)) < 1:
        return false
    _rise = rise_ticks
    _fall = fall_ticks
    _commit = commit_ticks
    _next = 0
    _age = 0
    _level = 0.0
    return true


## Resolve input and cancellation first. A rejected tick consumes no state.
func step(tick: int, held: bool) -> Dictionary:
    if _rise == 0 or tick != _next:
        return {"ok": false}
    _next += 1
    _age = _age + 1 if held else 0
    _level = move_toward(_level, 1.0 if held else 0.0, 1.0 / (_rise if held else _fall))
    return {
        "ok": true,
        "age": _age,
        "weight": smoothstep(0.0, 1.0, _level),
        "event": _age == _commit,
    }
