extends SceneTree
const Gate = preload("res://jump_input.gd")
var errors = 0

func check(ok, label):
    if not ok:
        printerr("failed: ", label)
        errors += 1

func _initialize():
    for age in [5, 6, 7]:
        var g = Gate.new()
        g.edge(true)
        for n in age:
            check(g.step(false).kind == "", "premature")
        var event = g.step(true)
        check(event.kind == ("floor" if age <= 6 else ""), "buffer " + str(age))
        check(not g.edge(true, true) and not g.edge(true), "echo or held")
        check(g.step(true).kind == "", "held landing")
    for age in [4, 5, 6]:
        var g = Gate.new()
        g.step(true)
        for n in age - 1:
            g.step(false)
        g.edge(true)
        check(g.step(false).kind == ("edge" if age <= 5 else ""), "edge " + str(age))
        g.edge(false)
        g.edge(true)
        check(g.step(false).kind == "", "air jump")
    var j = Gate.new()
    check(not j.edge(true, true), "echo alone")
    j.edge(true)
    j.edge(false)
    j.step(false)
    var tap = j.step(false, -1)
    check(tap.kind == "wall" and tap.away == -1 and tap.cut and tap.age == 1, "early tap")
    check(not j.step(false).cut, "one cut")
    j.edge(true)
    check(j.step(true, 1).kind == "floor", "corner")
    j.edge(false)
    j.edge(true)
    var both = j.step(false)
    check(both.cut and both.kind == "", "release then re-press")
    j.suspend()
    check(not j.edge(true), "held across pause")
    check(j.step(true).kind == "", "flushed token")
    j.edge(false)
    j.edge(true)
    check(j.step(true).kind == "floor", "rearm")
    j.edge(false)
    check(j.step(false).cut and not j.step(false).cut, "short jump")
    var zero = Gate.new(0, 0)
    zero.step(true)
    zero.edge(true)
    check(zero.step(false).kind == "" and zero.step(true).kind == "", "zero windows")
    if not errors:
        print("JUMP PASS")
    quit(1 if errors else 0)
