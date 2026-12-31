extends SceneTree

const Feedback = preload("res://feedback_state.gd")
var log_rows = []
var order = []

func schema(raw):
    if not raw is Dictionary or raw.size() != 2 or not raw.get("bag") is Array:
        return {}
    var hp = raw.get("hp")
    if typeof(hp) not in [TYPE_INT, TYPE_FLOAT] or hp != int(hp) or hp < 0 or hp > 100:
        return {}
    return {"hp": int(hp), "bag": raw.bag.duplicate(true)}

func _initialize():
    var model = Feedback.new(schema)
    model.changed.connect(func(s):
        log_rows.append(s.hp)
        s.bag.clear()
        order.append("paint"))
    model.effect.connect(func(kind): order.append(kind))
    model.reset_transients.connect(func(): order.append("stop"))
    var slot = "res://probe.json"
    var old = model.token()
    assert(not model.restore(slot))
    assert(model.commit(old, {"hp":85,"bag":["flint"]}, "hurt"))
    assert(not model.commit(old, {"hp":70,"bag":[]}, "hurt"))
    var first = model.read()
    first.bag.clear()
    assert(model.read().bag == ["flint"])
    assert(model.save_slot(slot))
    assert(model.commit(model.token(), {"hp":40,"bag":[]}, "equip"))
    var late = model.token()
    assert(model.restore(slot))
    assert(not model.commit(late, {"hp":5,"bag":[]}, "hurt"))
    assert(model.restore(slot))
    assert(model.read() == {"hp":85,"bag":["flint"]})
    assert(order == ["paint","hurt","paint","equip","stop","paint","stop","paint"])
    var last = model.token()
    for fake in ["", "{", "[]", '{"v":2,"data":{"hp":90,"bag":[]}}', '{"v":1,"data":{"hp":1.1,"bag":[]}}', '{"v":1,"data":{"hp":false,"bag":[]}}']:
        var file = FileAccess.open(slot,FileAccess.WRITE)
        file.store_string(fake)
        file.close()
        assert(not model.restore(slot))
        assert(model.token() == last and model.read().hp == 85 and order.size() == 8)
    assert(not model.commit(last, {"hp":-1,"bag":[]}, "hurt"))
    assert(model.commit(last, {"hp":70,"bag":["flint"]}, "hurt"))
    assert(log_rows == [85,40,85,85,70] and order.back() == "hurt")
    print("FEEDBACK PASS")
    quit()
