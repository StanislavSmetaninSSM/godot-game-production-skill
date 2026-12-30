extends SceneTree

const Gate = preload("res://breakable.gd")

func _init():
    for n in [Vector2.RIGHT, Vector3.FORWARD]:
        var pool = Gate.Budget.new(3)
        var first = Gate.new(5.0)
        var second = Gate.new(1.0)
        var third = Gate.new(1.0)
        var tangent = Vector2.UP if n is Vector2 else Vector3.UP
        for impulse in [n*9, -n*4.99, tangent*10, n*NAN]:
            assert(first.impact(impulse, n, 2, pool) == -1)
        assert(first.impact(n*-10, n*0, 2, pool) == -1)
        assert(first.impact(n*-10, n, -1, pool) == -1)
        assert(first.impact(n*-10, Vector3.UP if n is Vector2 else Vector2.UP, 2, pool) == -1)
        assert(not first.broken and pool.active == 0)
        assert(first.impact(-n*5 + tangent*9, n*4, 2, pool) == 2)
        assert(first.impact(-n*8, n, 2, pool) == -1)
        assert(first.broken and pool.active == 2)
        assert(second.impact(-n*8, n, 4, pool) == 1)
        assert(third.impact(-n*8, n, 4, pool) == 0 and third.broken)
        assert(pool.active == 3)
        first.retire()
        first.retire()
        assert(pool.active == 1)
        assert(first.impact(-n*8, n, 1, pool) == -1)
        second.retire()
        assert(pool.active == 0)
        assert(Gate.new(0).impact(-n*8, n, 1, pool) == -1)
    print("PASS")
    quit()
