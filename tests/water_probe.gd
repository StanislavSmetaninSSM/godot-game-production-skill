extends SceneTree

const Water = preload("res://water_contact.gd")

# Same keel depth and mass, two heights of the center of mass. Compare the
# restoring torque for a small positive roll at rest, without drag.
func roll_moment(com_height: float) -> float:
    var total := 0.0
    var tilt := Basis(Vector3.RIGHT, .035)
    for z in [-.35,.35]:
        var arm := tilt * Vector3(0.,-com_height,z)
        var depth := .25 - (arm.y + com_height)
        var force := Water.column(depth,1.2,.52,Vector3.ZERO,0.)
        total += arm.cross(force).x
    return total

func _init():
    assert(roll_moment(.3932) < 0.)
    assert(roll_moment(.5132) > 0.)
    var still = Vector3.ZERO
    # At rest each submerged metre of this column displaces 500 kg.
    for mass in [35., 95., 165.]:
        var draft = mass / 500.
        assert(is_equal_approx(Water.column(draft,.5,.4,still,100.).y, mass * 9.8))
    assert(Water.column(-.2,.5,.4,Vector3.DOWN,100.) == still)
    assert(is_equal_approx(Water.column(5.,.5,.4,still,0.).y,1960.))
    assert(is_equal_approx(Water.column(.2,.5,.4,still,0.,1025.,10.).y,1025.))
    for velocity in [Vector3(1,-1,3), Vector3(-1,4,0)]:
        var drag = Water.column(.2,.5,.4,velocity,150.) - Water.column(.2,.5,.4,still,0.)
        assert(drag.dot(velocity) < 0)
    for invalid in [NAN, INF, -1.]:
        assert(Water.column(.2,invalid,.4,still,30.) == still)
        assert(Water.column(.2,.5,.4,still,invalid) == still)
    var edge = Water.Edge.new(.005,.018)
    var events = []
    for h in [-.1,-.01,.01,.12,.001,-.003,.002,-.012,.009,-.03,-.1]:
        var change = edge.sample(h)
        if change != 0:
            events.append(change)
    assert(events == [1,-1])
    assert(edge.sample(.1)==1)
    assert(edge.sample(NAN)==0 and edge.wet)
    edge.reset()
    assert(edge.sample(.22)==0 and edge.wet)
    assert(edge.sample(-.12)==-1)
    var step = Water.Foot.new()
    assert(not step.touch(true,.3))
    assert(not step.touch(false,.2))
    assert(step.touch(true,.2))
    assert(not step.touch(true,.2))
    assert(not step.touch(false,-.2))
    assert(not step.touch(true,-.1))
    assert(not step.touch(true,.1))
    step.reset()
    assert(not step.touch(true,.2))
    var invalid_edge = Water.Edge.new(0.,.01)
    assert(invalid_edge.sample(-.01)==0 and invalid_edge.sample(.2)==0 and not invalid_edge.wet)
    print("WATER PASS")
    quit()
