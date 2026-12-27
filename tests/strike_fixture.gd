extends SceneTree

const Sweep = preload("res://strike_contact.gd")

func one(x: float, y := 0.0) -> PackedVector3Array:
    return PackedVector3Array([Vector3(x, y, 0)])

func _initialize():
    var t := one(0)
    var s = Sweep.new([0.125], [0.375], 0.1, 0.5)
    assert(s.advance(one(-2), t, 0.25, 1).hit.is_empty())
    # Both endpoints miss. The target itself moves by -1.
    var fast = s.advance(one(2), one(-1), 0.25, 1)
    assert(fast.ok and is_equal_approx(fast.hit.fraction, 0.3))
    assert(is_equal_approx(fast.hit.closing, 20.0))
    assert(fast.hit.normal.is_equal_approx(Vector3.LEFT))
    assert(fast.hit.point.is_equal_approx(Vector3(-0.675, 0, 0)))
    assert(is_equal_approx(fast.depth, 0.5) and fast.gap > 0)
    assert(s.advance(one(-2), t, 0.25, 1).hit.is_empty()) # spent attack
    assert(not s.advance(one(0), t, 0.25, 2).hit.is_empty())
    assert(s.advance(one(0), t, 0.25, 3).hit.is_empty())
    assert(s.advance(one(0.54), t, 0.25, 3).hit.is_empty())
    assert(s.advance(one(0), t, 0.25, 3).hit.is_empty()) # inside release margin
    assert(s.advance(one(2), t, 0.25, 3).hit.is_empty())
    assert(not s.advance(one(0.25), t, 0.25, 3).hit.is_empty())
    assert(s.advance(one(2), t, 0.25, -1).hit.is_empty())
    assert(s.advance(one(-2), t, 0.25, -1).hit.is_empty()) # interrupted
    assert(s.advance(one(-2, 1), t, 0.25, 4).hit.is_empty())
    assert(s.advance(one(2, 1), t, 0.25, 4).hit.is_empty()) # miss
    assert(s.advance(one(2), t, 0.25, 4).hit.is_empty())
    assert(s.advance(one(0.5), t, 5.0, 4).hit.is_empty()) # slow entry
    assert(s.advance(one(0), t, 0.25, 4).hit.is_empty()) # no late activation
    assert(s.advance(one(2), t, 0.25, 4).hit.is_empty())
    assert(not s.advance(one(0.5), t, 0.25, 4).hit.is_empty()) # exact endpoint
    var initial = Sweep.new([0.125], [0.375], 0.1, 0.5)
    assert(initial.advance(t, t, 0.25, 1).hit.is_empty())
    assert(initial.advance(one(2), t, 0.25, 1).hit.is_empty())
    assert(not initial.advance(one(NAN), t, 0.25, 1).ok)
    assert(initial.advance(one(-2), t, 0.25, 1).hit.is_empty()) # no bridge across bad data
    assert(not initial.advance(one(2), t, 0.0, 2).ok)
    assert(not initial.advance([], t, 0.25, 2).ok)
    assert(not Sweep.new([-1.0], [1.0], 0.1, 0.5).advance(t, t, 1.0, 1).ok)
    # Middle of a rotating weapon reaches the second target site first.
    var multi = Sweep.new([0.1, 0.1, 0.1], [0.15, 0.15], 0.1, 0.1)
    var target = [Vector3(0, 1, 0), Vector3(0, 0.25, 0)]
    multi.advance([Vector3(-2, -1, 0), Vector3(-2, 0, 0), Vector3(-2, 1, 0)], target, 1., 1)
    var cross = multi.advance([Vector3(0, -1, 0), Vector3(2, 0.5, 0), Vector3(4, 2, 0)], target, 1., 1)
    assert(cross.hit.weapon_site == 1 and cross.hit.target_site == 1)
    assert(cross.hit.fraction < 0.5)
    # Vector3 endpoint rounding must not eat a contact on a decimal boundary.
    var roundoff = Sweep.new([0.04], [0.06], 0.01, 0.2)
    roundoff.advance(one(-0.2), t, 1.0 / 60.0, 1)
    assert(roundoff.advance(one(-0.10001), t, 1.0 / 60.0, 1).hit.is_empty())
    roundoff.advance(one(-0.2), t, 1.0 / 60.0, 1)
    var boundary = roundoff.advance(one(-0.1), t, 1.0 / 60.0, 1)
    assert(not boundary.hit.is_empty())
    assert(is_equal_approx(boundary.hit.fraction, 1.0))
    assert(roundoff.advance(one(-0.2), t, 1.0 / 60.0, 2).hit.is_empty())
    assert(boundary.gap == 0.0)
    # With zero margin the rounded end still blocks a second attack until clear.
    var zero = Sweep.new([0.04], [0.06], 0.0, 0.2)
    zero.advance(one(-0.2), t, 1.0 / 60.0, 1)
    assert(not zero.advance(one(-0.1), t, 1.0 / 60.0, 1).hit.is_empty())
    assert(zero.advance(one(-0.05), t, 1.0 / 60.0, 2).hit.is_empty())
    zero.advance(one(-2.0), t, 1.0 / 60.0, 2)
    var just_inside = zero.advance(one(-0.09999997), t, 1.0 / 60.0, 2)
    assert(just_inside.gap < 0 and not just_inside.hit.is_empty())
    var tangent = Sweep.new([0.04], [0.06], 0.01, 0.2)
    tangent.advance(one(-0.2, 0.1), t, 1.0 / 60.0, 1)
    assert(tangent.advance(one(0.2, 0.1), t, 1.0 / 60.0, 1).hit.is_empty())
    print("STRIKE_FIXTURE_OK")
    quit()
