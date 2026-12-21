extends SceneTree

const Limb = preload("res://limb_2d.gd")


func _initialize() -> void:
    run.call_deferred()


func link(parent: Node2D, size: float, offset: float) -> Bone2D:
    var b := Bone2D.new()
    b.set_autocalculate_length_and_angle(false)
    b.set_bone_angle(0)
    b.set_length(size)
    b.position.x = offset
    b.rest = b.transform
    parent.add_child(b)
    return b


func run() -> void:
    var o := Vector2(12, -3)
    for sign_x in [-1, 1]:
        for sign_y in [-1, 1]:
            var t := o + Vector2(6 * sign_x, 0)
            var r := Limb.solve(o, t, o + Vector2(0, sign_y * 8), 5, 5)
            assert(r.ok and r.tip == t and r.joint.is_equal_approx(o + Vector2(3 * sign_x, 4 * sign_y)))
    for bad in [[0, 4, 4], [-2, 5, 4], [4, 0, 4], [2, 5, 2], [2, 5, 8],
            [4, 4, 0], [4, 5, NAN], [INF, 4, 2]]:
        var r := Limb.solve(o, o + Vector2(bad[2], 0), Vector2.UP, bad[0], bad[1])
        assert(not r.ok and r.reason != "" and r.has_all(["joint", "tip"]))
    assert(not Limb.solve(o, o + Vector2.RIGHT, o, 2, 2).ok)
    for edge in [3, 7]:
        assert(Limb.solve(o, o + Vector2(edge, 0), o, 2, 5).ok)
    var mount := Node2D.new()
    root.add_child(mount)
    mount.transform = Transform2D(0.42, o)
    mount.scale.x = -1
    var skeleton := Skeleton2D.new()
    mount.add_child(skeleton)
    var a := link(skeleton, 4, 0)
    var b := link(a, 3, 4)
    var tip := link(b, 1, 3)
    var target := skeleton.to_global(Vector2(3, 4))
    var pole := skeleton.to_global(Vector2(7, 0))
    assert(Limb.aim(a, b, target, pole).ok)
    assert(tip.global_position.distance_to(target) < 0.001)
    assert(skeleton.to_local(b.global_position).x > 3)
    var old := [a.transform, b.transform]
    assert(not Limb.aim(a, b, target + Vector2(80, 0), pole).ok)
    assert([a.transform, b.transform] == old)
    var contact := Limb.new()
    var local := Transform2D(-0.5, Vector2(6, 8))
    contact.plant(mount, mount.global_transform * local)
    mount.rotate(0.7)
    mount.position.x += 12
    assert(contact.follow(mount))
    assert(contact.pose.is_equal_approx(mount.global_transform * local))
    assert(not contact.follow(null) and not contact.follow(mount))
    contact.plant(mount, local)
    assert(not contact.follow(skeleton) and not contact.follow(mount))
    contact.plant(mount, local)
    mount.free()
    assert(not contact.follow(null))
    print("RIG_2D_COMPLETE")
    quit()
