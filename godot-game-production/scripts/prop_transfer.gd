extends RefCounted
## One authority for a physical prop. A hand is a constraint, never an extra writer.
## Keep this object alive while it owns the prop. Use one token per action attempt.
const NEXT = {"rack":"sender", "sender":"receiver", "receiver":"shelf"}
const KEY = &"_prop_transfer_authority"
var holder := ""
var epoch := 0
var _item: WeakRef

func current():
    return _item.get_ref() if _item else null

func poll() -> bool:
    var node = current()
    if is_instance_valid(node) and not node.is_queued_for_deletion() and node.is_inside_tree():
        return true
    if _item:
        if is_instance_valid(node) and node.has_meta(KEY):
            node.remove_meta(KEY)
        _item = null
        holder = ""
        epoch += 1
    return false

func bind_item(node: Node, at: String) -> int:
    if poll() or not is_instance_valid(node) or not node.is_inside_tree() or node.is_queued_for_deletion():
        return -1
    if at not in NEXT and at != "shelf":
        return -1
    if node.has_meta(KEY) and is_instance_valid(node.get_meta(KEY).get_ref()):
        return -1
    _item = weakref(node)
    node.set_meta(KEY, weakref(self))
    holder = at
    epoch += 1
    return epoch

func begin() -> int:
    if not poll(): return -1
    epoch += 1
    return epoch

func abort(token: int) -> bool:
    if not poll() or token != epoch: return false
    # The current owner remains responsible for recovery, even on the commit tick.
    epoch += 1
    return true

func commit(token: int, source: String, destination: String, source_ready: bool, destination_ready: bool) -> bool:
    if not poll() or token != epoch or holder != source or NEXT.get(source) != destination:
        return false
    if not (source_ready and destination_ready):
        abort(token)
        return false
    # No transform write and no reparent. Host updates from the winning path.
    holder = destination
    return true
