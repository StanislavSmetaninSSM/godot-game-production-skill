extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    var rig := Skeleton3D.new()
    root.add_child(rig)
    rig.position.y = 1.65
    rig.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
    for label in ["Hip", "Knee", "Boot"]:
        var i := rig.add_bone(label)
        if i:
            rig.set_bone_parent(i, i-1)
            rig.set_bone_rest(i, Transform3D(Basis.IDENTITY, Vector3.DOWN))
    rig.reset_bone_poses()
    var chain = preload("res://runtime_ik.gd").new()
    assert(chain.bind(rig, "Hip", "Knee", "Boot"))
    var platform := StaticBody3D.new()
    var shape := CollisionShape3D.new()
    shape.shape = BoxShape3D.new()
    shape.shape.size = Vector3(1, 0.2, 1)
    shape.position.y = -0.1
    platform.add_child(shape)
    root.add_child(platform)
    await physics_frame
    var pole := Vector3(0, 1, 2)
    var sole := Transform3D(Basis.IDENTITY, Vector3(0.18,0,0))
    var offset := Transform3D(Basis.IDENTITY, Vector3(0,-0.1,0))
    assert(chain.plant(platform, sole * offset.inverse()))
    shape.disabled = true
    await physics_frame
    assert(chain.aim_planted(pole))
    print("NODE_ALONE_STILL_LOCKED")
    chain.release()
    assert(ResourceLoader.exists("res://foot_support.gd"), "Missing physical support check")
    var foot = load("res://foot_support.gd").new(chain, offset, Vector2(0.1,0.16), 1)
    var space := root.world_3d.direct_space_state
    assert(not foot.land(space, sole, pole))
    shape.disabled = false
    await physics_frame
    assert(not foot.land(space, Transform3D(Basis.IDENTITY,Vector3(0.44,0,0)),pole))
    assert(foot.land(space, sole, pole))
    platform.position.y += 0.008
    platform.force_update_transform()
    assert(foot.hold(space,pole), "same-tick vertical move out of sync")
    platform.position.y -= 0.008
    platform.force_update_transform()
    platform.rotate_y(0.4)
    platform.position.x += 0.06
    await physics_frame
    assert(foot.hold(space,pole))
    assert(foot.sole.is_equal_approx(platform.global_transform * sole))
    shape.disabled = true
    await physics_frame
    assert(not foot.hold(space,pole) and not chain.active)
    shape.disabled = false
    await physics_frame
    assert(not foot.hold(space,pole))
    assert(foot.land(space, sole, pole))
    var second := StaticBody3D.new()
    second.add_child(shape.duplicate())
    root.add_child(second)
    platform.collision_layer = 2
    await physics_frame
    assert(not foot.hold(space,pole))
    assert(foot.land(space,sole,pole))
    second.queue_free()
    assert(not foot.hold(space,pole) and not chain.active)
    var next = foot.predict(sole,Vector3.RIGHT,0.4,0.5)
    assert(is_equal_approx(next.origin.x,0.68))
    assert(foot.swing(sole,next,0.5,0.12,pole))
    assert(is_equal_approx(foot.sole.origin.y,0.12))
    assert(not foot.hold(space,pole))
    assert(not foot.swing(sole,next,1.1,0.12,pole))
    next.origin.y = -4
    assert(not foot.swing(sole,next,1.0,0.12,pole))
    assert(foot.reason == "outside safe reach" and not chain.active)
    print("SUPPORT_OK")
    quit()
