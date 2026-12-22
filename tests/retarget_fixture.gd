extends SceneTree

const PATH=^"Rig"
const OUT=^"Armature/Bones"
const MAP={"Hips":"Hub","Hand.R":"Claw","Hand.L":"Paw"}
const TURN=Vector3.UP
const TILT=Vector3.RIGHT

func skeleton(names,twist):
    var s=Skeleton3D.new()
    root.add_child(s)
    for i in names.size():
        s.add_bone(names[i])
        if i>0:s.set_bone_parent(i,0)
        s.set_bone_rest(i,Transform3D(Basis(TURN,twist*(1 if i else -1)),[Vector3.UP, TILT,-TILT][i]))
    return s

func _initialize():
    run.call_deferred()

func run():
    var a=skeleton(MAP.keys(),0.)
    var b=skeleton(MAP.values(),.82)
    var pose=Quaternion(TILT,.7)
    var orig=b.get_bone_global_rest(1)
    var anim=Animation.new()
    anim.length=2.
    anim.loop_mode=Animation.LOOP_LINEAR
    anim.add_marker("Strike",.65)
    anim.set_marker_color("Strike",Color.CORAL)
    var i=anim.add_track(Animation.TYPE_ROTATION_3D)
    anim.track_set_path(i,^"Rig:Hand.R")
    anim.rotation_track_insert_key(i,0.,Quaternion.IDENTITY)
    anim.rotation_track_insert_key(i,.65,pose)
    var j=anim.add_track(Animation.TYPE_POSITION_3D)
    anim.track_set_path(j,^"Rig:Hips")
    anim.position_track_insert_key(j,.65,Vector3.UP*1.2)
    var parent=b.get_bone_rest(0).basis.get_rotation_quaternion()
    var bad=rad_to_deg((parent*pose).angle_to(pose))
    assert(bad>40.)
    print("NAIVE_WRONG degrees=",bad)
    if not FileAccess.file_exists("res://retarget.gd"):
        print("MISSING_TOOL")
        quit(1)
        return
    var api=load("res://retarget.gd")
    var result=api.transfer(a,b,anim,MAP,PATH,OUT,.5)
    assert(result.ok,result.get("error",""))
    var dst=result.clip
    assert(dst!=anim and dst.length==anim.length and dst.loop_mode==anim.loop_mode)
    assert(dst.has_marker("Strike") and dst.get_marker_time("Strike")==anim.get_marker_time("Strike"))
    assert(dst.get_marker_color("Strike")==Color.CORAL)
    assert(dst.track_get_path(i)==^"Armature/Bones:Claw" and dst.track_get_path(j)==^"Armature/Bones:Hub")
    for time in [0.,.24,.65]:
        assert((parent*dst.rotation_track_interpolate(i,time)).angle_to(anim.rotation_track_interpolate(i,time))<.002)
    assert(dst.position_track_interpolate(j,.65).is_equal_approx(Vector3.UP*1.1))
    var character=Node3D.new()
    root.add_child(character)
    var armature=Node3D.new()
    armature.name="Armature"
    character.add_child(armature)
    b.reparent(armature)
    b.name="Bones"
    b.reset_bone_poses()
    var mount=BoneAttachment3D.new()
    b.add_child(mount)
    mount.bone_name="Claw"
    var player=AnimationPlayer.new()
    character.add_child(player)
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var lib=AnimationLibrary.new()
    lib.add_animation("Grip",dst)
    player.add_animation_library("",lib)
    player.play("Grip")
    player.seek(.65,true)
    var wanted=b.get_bone_global_pose(1)
    assert(wanted.basis.get_rotation_quaternion().angle_to(pose)<.002)
    print("SOCKET_BEFORE ",mount.transform.origin.distance_to(wanted.origin))
    mount.on_skeleton_update()
    assert(mount.transform.is_equal_approx(wanted),"stale socket")
    print("SOCKET_OK")
    var neutral=Quaternion(Vector3.BACK,.38)
    result=api.transfer(a,b,anim,MAP,PATH,OUT,.5,{"Hand.R":neutral})
    assert(result.ok and result.clip.rotation_track_interpolate(i,0.).is_equal_approx(neutral))
    assert(b.get_bone_global_rest(1).is_equal_approx(orig) and anim.track_get_path(i)==^"Rig:Hand.R")
    var missing=MAP.duplicate()
    missing["Hand.R"]="MissingPalm"
    var err=api.transfer(a,b,anim,missing,PATH,OUT)
    assert(not err.ok and "Hand.R" in err.error and "MissingPalm" in err.error)
    for broken in [{},{"Hips":"Hub"},{"Hips":"Hub","Hand.L":"Claw","Hand.R":"Paw"},{"Hips":"Hub","Hand.R":"Claw","Hand.L":"Claw"}]:
        assert(not api.transfer(a,b,anim,broken,PATH,OUT).ok)
    for scale in [-1.,0.,INF,NAN]:
        assert(not api.transfer(a,b,anim,MAP,PATH,OUT,scale).ok)
    assert(not api.transfer(a,b,anim,MAP,^"Other",OUT).ok)
    assert(not api.transfer(a,b,anim,MAP,PATH,OUT,1.,{"typo":neutral}).ok)
    var bad_clip=anim.duplicate()
    bad_clip.track_set_path(j,^"Rig:Hand.L")
    assert(not api.transfer(a,b,bad_clip,MAP,PATH,OUT).ok)
    bad_clip=anim.duplicate()
    bad_clip.add_track(Animation.TYPE_METHOD)
    assert(not api.transfer(a,b,bad_clip,MAP,PATH,OUT).ok)
    var compressed=anim.duplicate()
    compressed.compress()
    assert(compressed.track_is_compressed(i))
    var refused=api.transfer(a,b,compressed,MAP,PATH,OUT)
    assert(not refused.ok and "compressed" in refused.error)
    b.set_bone_parent(2,1)
    assert(not api.transfer(a,b,anim,MAP,PATH,OUT).ok)
    print("TRANSFER_OK")
    quit()
