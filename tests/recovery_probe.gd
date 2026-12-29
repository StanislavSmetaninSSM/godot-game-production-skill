extends SceneTree
const Recovery=preload("res://recovery.gd")

func wall(p,s):
    var body=StaticBody3D.new()
    root.add_child(body)
    body.position=p
    var shape=CollisionShape3D.new()
    shape.shape=BoxShape3D.new()
    shape.shape.size=s
    body.add_child(shape)
    return body

func _init():
    run.call_deferred()

func run():
    var p=Vector3(30,0,20)
    wall(p-Vector3.UP*.1,Vector3(6,.2,6))
    wall(p+Vector3(.55,1,0),Vector3(.06,2,1))
    var roof=wall(p+Vector3(0,1.46,-1),Vector3(.7,.15,.7))
    var far=Vector3(65536,0,20)
    wall(far-Vector3.UP*.1,Vector3(4,.2,3))
    wall(far+Vector3(.25,1,0),Vector3(.025,2,1))
    await physics_frame
    await physics_frame
    var space=root.world_3d.direct_space_state
    var state=Recovery.new()
    var pelvis=p+Vector3.UP*.32
    var config=Recovery.new()
    assert(config.configure(.23,1.85,1,1.5))
    assert(not state.configure(.23,.1,1,1.5))
    assert(not state.begin_rise(space,pelvis,p))
    assert(config.drop() and not config.drop())
    assert(not config.resume())
    assert(not config.begin_rise(space,pelvis,p+Vector3.RIGHT*1.2))
    assert(not config.begin_rise(space,pelvis,Vector3.ZERO))
    assert(not config.begin_rise(space,pelvis,p+Vector3.FORWARD))
    assert(not config.begin_rise(space,pelvis,p+Vector3(NAN,0,0)))
    assert(config.owner == Recovery.FALL)
    roof.queue_free()
    await physics_frame
    await physics_frame
    assert(config.begin_rise(space,pelvis,p+Vector3.FORWARD))
    assert(config.owner == Recovery.RISE and not config.drop())
    assert(config.feet.distance_to(p+Vector3.FORWARD)<.12)
    assert(config.resume() and not config.resume())
    assert(config.owner == Recovery.DRIVE)
    assert(config.drop())
    assert(not config.begin_rise(space,p+Vector3.RIGHT*.55+Vector3.UP*.35,p))
    assert(not config.begin_rise(space,p+Vector3.LEFT*2.8+Vector3.UP*.35,p+Vector3.LEFT*3.6))
    var remote=Recovery.new()
    assert(remote.configure(.085,1.2,1,1.1) and remote.drop())
    assert(not remote.begin_rise(space,far+Vector3.UP*.28,far+Vector3.RIGHT*.5))
    print("RECOVERY PASS")
    quit()
