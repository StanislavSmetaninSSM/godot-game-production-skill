extends SceneTree
const Stream = preload("res://effect_stream.gd")
var bad := false

func expect(ok: bool, label: String):
    if not ok:
        printerr(label)
        bad = true

func _initialize():
    var fx = Stream.new(3, 2.0, 2)
    var a := Vector3.ZERO
    var b := Vector3.UP
    expect(fx.step(0, 1, a, b, 0.5, 3.0), "initial")
    expect(fx.births == 0 and fx.trail.size() == 1, "seed")
    expect(not fx.impact(2, b, 3), "wrong attack")
    expect(fx.impact(1, b, 3) and not fx.impact(1, b, 3), "one hit")
    expect(fx.burst(&"foot", 1, a, 2), "foot")
    expect(not fx.burst(&"spell", 2, b, 1), "pool full")
    expect(not fx.step(0, 1, a, b, 0.0, 0.0), "replayed tick")
    expect(fx.step(1, 1, a, b + Vector3.RIGHT, 0.5, 3.0), "continue")
    expect(fx.births == 1 and fx.trail.size() == 2, "fraction")
    expect(fx.step(2, -1, a, b, 0.0, -3.0), "cancel")
    expect(fx.trail.is_empty() and fx.active.size() == 1, "cancel preserves old burst")
    expect(not fx.impact(1, a, 2) and not fx.step(3, 1, a, b, 0., 0.), "spent")
    expect(fx.step(3, 2, a, b, 0., -3.), "new")
    expect(fx.active.is_empty() and fx.trail.size() == 1, "expiry")
    expect(fx.burst(&"spell", 2, b, 1), "capacity retry")
    expect(not fx.burst(&"foot", 1, b, 2), "no replay after expiry")
    expect(fx.step(4, 2, a, b*4, 0., -3.) and fx.trail.size() == 1, "tip teleport")
    expect(fx.step(5, 2, b*3, b*4, 0., -3.) and fx.trail.size() == 1, "base teleport")
    expect(not fx.step(7, 2, a, b, 0., 0.), "gap")
    expect(not fx.step(6, 2, a, b, -1., 0.), "negative")
    expect(not fx.step(6, 2, a, b, 1., NAN), "wind")
    expect(not fx.step(6, 2, a, a, 1., 0.), "zero blade")
    expect(not fx.burst(&"impact", 2, a, 1), "reserved")
    expect(not fx.burst(&"foot", 9, a, 0), "lifetime")
    for i in range(6, 166):
        expect(fx.step(i, 2, b*3, b*4, 0., -3.), "bounded")
    expect(fx.trail.size() == 3 and fx.active.is_empty() and fx.wind < -2.9, "settled")
    expect(fx.step(166, -1, a, a, 0., 0.) and not fx.impact(2, b, 3), "cancel before impact")
    expect(fx.trail.is_empty() and fx.active.is_empty(), "drained")
    var broken = Stream.new(1, 0.0, 0)
    expect(not broken.step(0, -1, a, a, 0., 0.), "invalid config")
    if not bad: print("EFFECTS PASS")
    quit(1 if bad else 0)
