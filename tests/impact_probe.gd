extends SceneTree

var events = []
var failures := 0
var dispatch
func expect(test: bool) -> void:
    if not test:
        failures += 1
        push_error("impact invariant failed: " + str(events))

func receive(tick: int, attack: int, victim: int, hit: Dictionary) -> void:
    events.append([tick, attack, victim, hit.point])
    expect(not dispatch.accept(tick, victim, hit))

func _initialize() -> void:
    dispatch = preload("res://impact_dispatch.gd").new()
    dispatch.impact.connect(receive)
    var hit = {"attack": 0, "point": Vector3.ONE, "normal": Vector3.UP, "fraction": 0.7,
        "closing": 3.0, "target_site": 1, "weapon_site": 2}
    expect(dispatch.begin_tick(7, 0))
    expect(not dispatch.accept(7, 1, {}))
    expect(not dispatch.accept(7, 1, {"attack": 0}))
    for key in ["fraction", "closing", "normal", "point", "target_site", "weapon_site"]:
        var bad = hit.duplicate()
        bad[key] = {"fraction": NAN, "closing": -1., "normal": Vector3.ZERO,
            "point": Vector3(INF,0,0), "target_site": -1, "weapon_site": 0.4}[key]
        expect(not dispatch.accept(7, 1, bad))
    expect(not dispatch.accept(7, -1, hit))
    expect(not dispatch.accept(8, 1, hit))
    dispatch.cancel()
    expect(not dispatch.accept(7, 1, hit))
    expect(dispatch.begin_tick(8, 0))
    expect(not dispatch.accept(8, 1, hit))
    expect(dispatch.begin_tick(9, 1))
    expect(not dispatch.accept(9, 1, hit))
    hit.attack = 1
    expect(dispatch.accept(9, 1, hit))
    expect(dispatch.accept(9, 2, hit))
    expect(dispatch.begin_tick(10, 1))
    expect(not dispatch.accept(10, 1, hit))
    dispatch.cancel()
    expect(dispatch.begin_tick(11, -1))
    expect(not dispatch.begin_tick(11, 2))
    expect(not dispatch.begin_tick(12, 1))
    expect(dispatch.begin_tick(12, 2))
    hit.attack = 2
    expect(not dispatch.accept(11, 1, hit))
    expect(dispatch.accept(12, 1, hit))
    dispatch.cancel()
    expect(events == [[9,1,1,Vector3.ONE],[9,1,2,Vector3.ONE],[12,2,1,Vector3.ONE]])
    if failures == 0:
        print("IMPACT PASS")
    quit(failures)
