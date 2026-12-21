extends SceneTree
const Chain = preload("res://runtime_ik.gd")
var final_pose: Transform3D
var mid: Vector3
var samples := 0

func _initialize():
    test.call_deferred()

func test():
    var rig := Skeleton3D.new()
    root.add_child(rig)
    rig.transform = Transform3D(Basis(Vector3.UP,0.39), Vector3(2.4,0.7,-1))
    rig.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
    for name in ["A","B","C"]:
        var i := rig.add_bone(name)
        if i:
            rig.set_bone_parent(i,i-1)
            rig.set_bone_rest(i,Transform3D(Basis.IDENTITY,Vector3(0,-1,0)))
    rig.reset_bone_poses()
    var chain := Chain.new()
    assert(not chain.bind(rig,"A","X","C"))
    assert(not chain.bind(rig,"A","C","B"))
    assert(chain.bind(rig,"A","B","C"))
    assert(not chain.bind(rig,"A","B","C"))
    rig.skeleton_updated.connect(func():
        final_pose=rig.global_transform*rig.get_bone_global_pose(2)
        mid=rig.to_global(rig.get_bone_global_pose(1).origin)
        samples+=1)
    var support := Node3D.new()
    root.add_child(support)
    support.global_position=rig.global_position
    var goal := rig.global_transform*Transform3D(Basis(Vector3.RIGHT,0.27),Vector3(0,-1.5,0))
    var pole := rig.to_global(Vector3(0,0,2))
    assert(chain.plant(support,goal))
    assert(chain.aim_planted(pole))
    rig.advance(1.0/60)
    await process_frame
    await process_frame
    print("frame ",samples," position ",final_pose.origin," target ",goal.origin," knee ",mid)
    assert(samples>0 and final_pose.origin.distance_to(goal.origin)<0.0001)
    assert(final_pose.basis.is_equal_approx(goal.basis))
    assert(rig.to_local(mid).z>0.5)
    var before := samples
    support.rotate_z(0.22)
    support.position.x+=0.031
    assert(chain.aim_planted(pole))
    rig.advance(1.0/60)
    await process_frame
    await process_frame
    assert(samples>before)
    var carried := support.global_transform*Transform3D(goal.basis,goal.origin-rig.global_position)
    assert(final_pose.origin.distance_to(carried.origin)<0.0001)
    assert(final_pose.basis.is_equal_approx(carried.basis))
    support.scale=Vector3(1,1,1.3)
    assert(not chain.aim_planted(pole))
    support.scale=Vector3.ONE
    assert(not chain.aim_planted(pole))
    assert(chain.plant(support,goal))
    support.free()
    assert(not chain.aim_planted(pole))
    assert(not chain.aim(goal,goal.origin))
    var far := goal
    far.origin.y-=4
    assert(not chain.aim(far,pole))
    assert(not chain.aim(goal,pole,1.1))
    assert(not chain.aim(goal,Vector3(NAN,0,0)))
    assert(chain.aim(goal,pole))
    chain.release()
    rig.reset_bone_poses()
    rig.advance(1.0/60)
    await process_frame
    await process_frame
    assert(final_pose.origin.distance_to(rig.to_global(Vector3(0,-2,0)))<0.0001)
    assert(chain.aim(goal,pole))
    chain.dispose()
    await process_frame
    await process_frame
    assert(rig.get_child_count()==0)
    print("IK_FIXTURE_COMPLETE")
    quit(0)
