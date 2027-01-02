extends RefCounted
## One instance per local timeline. Pass a pure schema callback returning
## a fresh, nonempty, JSON-safe Dictionary, or {} on invalid data.
signal changed(snapshot: Dictionary)
signal effect(kind: String)
signal reset_transients

var _normalize: Callable
var _snapshot: Dictionary = {}
var _revision := 0
var _busy := false

func _init(normalize: Callable):
    _normalize = normalize

func token() -> int:
    return _revision

func read() -> Dictionary:
    return _snapshot.duplicate(true)

## Capture expected once when accepting a command. The first writer consumes it.
func commit(expected: int, candidate: Dictionary, kind := "") -> bool:
    if _busy or expected != _revision:
        return false
    return _accept(candidate, kind, false)

func _accept(candidate: Dictionary, kind: String, restoring: bool) -> bool:
    var clean: Dictionary = _normalize.call(candidate.duplicate(true))
    if clean.is_empty():
        return false
    _busy = true
    _revision += 1
    _snapshot = clean.duplicate(true)
    if restoring:
        reset_transients.emit()
    changed.emit(read())
    if not restoring and not kind.is_empty():
        effect.emit(kind)
    _busy = false
    return true

## Small local demo slot. Use the project's transactional writer in production.
func save_slot(path: String) -> bool:
    if _busy or _snapshot.is_empty():
        return false
    var file := FileAccess.open(path, FileAccess.WRITE)
    if not file:
        return false
    var ok := file.store_string(JSON.stringify({"v":1, "data":_snapshot}, "", true, true))
    file.flush()
    return ok and file.get_error() == OK

func restore(path: String) -> bool:
    if _busy or not FileAccess.file_exists(path):
        return false
    var file := FileAccess.open(path, FileAccess.READ)
    if not file or file.get_length() > 1048576:
        return false
    var parser := JSON.new()
    if parser.parse(file.get_as_text()) != OK:
        return false
    var obj = parser.data
    if not obj is Dictionary or obj.size() != 2 or typeof(obj.get("v")) not in [TYPE_FLOAT,TYPE_INT]:
        return false
    if obj.v != 1 or not obj.get("data") is Dictionary:
        return false
    return _accept(obj.data, "", true)
