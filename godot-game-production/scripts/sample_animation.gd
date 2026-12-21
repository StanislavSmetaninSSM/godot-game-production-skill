## Standalone local-transform diagnostic for an imported GLB in a disposable project.
extends SceneTree

func _initialize() -> void:
    _sample.call_deferred()


func _fail(reason: String) -> void:
    printerr("Cannot sample animation: ", reason)
    quit(2)


func _xyz(v: Vector3) -> Array:
    return [v.x, v.y, v.z]


func _arc(a: Quaternion, b: Quaternion) -> float:
    # q and -q encode the same orientation. atan2 retains small angles.
    var delta := a.inverse() * b
    return 2.0 * atan2(Vector3(delta.x, delta.y, delta.z).length(), absf(delta.w))


func _sample() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() != 4:
        return _fail("expected res://model.glb clip node[:bone] intervals")
    var path := args[0]
    var clip := args[1]
    var parts := args[2].split(":")
    var count := args[3].to_int()
    if not args[3].is_valid_int() or count < 2 or count > 4096:
        return _fail("interval count must be an integer in 2..4096")
    if not path.begins_with("res://") or path.get_extension().to_lower() != "glb" or path.simplify_path() != path:
        return _fail("use a project GLB path")
    if parts.size() > 2 or parts[0].is_empty() or parts[0].begins_with("/") or ".." in parts[0].split("/"):
        return _fail("expected a relative target")
    var digest := FileAccess.get_sha256(path)
    if digest.is_empty():
        return _fail("missing GLB")
    var packed := load(path) as PackedScene
    if packed == null:
        return _fail("import the GLB first")
    var model := packed.instantiate()
    root.add_child(model)
    var players := model.find_children("*", "AnimationPlayer", true, false)
    if players.size() != 1:
        return _fail("expected exactly one AnimationPlayer")
    var player := players[0] as AnimationPlayer
    if clip.is_empty() or not player.has_animation(clip):
        return _fail("unknown clip, available " + str(player.get_animation_list()))
    var target := model.get_node_or_null(NodePath(parts[0])) as Node3D
    if target == null or (model != target and not model.is_ancestor_of(target)):
        return _fail("missing Node3D target")
    var skeleton := target as Skeleton3D
    var bone := -1
    if parts.size() == 2:
        if skeleton == null or parts[1].is_empty():
            return _fail("bone needs a Skeleton3D and exact name")
        bone = skeleton.find_bone(parts[1])
        if bone < 0:
            return _fail("missing bone")
    var anim := player.get_animation(clip)
    var duration := anim.length
    var original_loop := anim.loop_mode
    var tracks: Array = []
    var origin := player.get_node_or_null(player.root_node)
    if not is_finite(duration) or duration <= 0 or origin == null:
        return _fail("invalid clip or root")
    var binding := str(origin.get_path_to(target))
    if bone >= 0:
        binding += ":" + parts[1]
    for i in anim.get_track_count():
        if anim.track_is_enabled(i) and str(anim.track_get_path(i)) == binding and anim.track_get_type(i) in [
            Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D
        ]:
            tracks.append(i)
    if tracks.is_empty():
        return _fail("no direct transform track for " + binding)
    # This CLI instantiates a single model in a fresh process. No library is saved.
    player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    anim.loop_mode = Animation.LOOP_NONE
    player.play(clip, 0.0)
    player.advance(0.0)
    var rows: Array = []
    var first_p := Vector3.ZERO
    var first_q := Quaternion.IDENTITY
    var first_s := Vector3.ZERO
    var prev_p := Vector3.ZERO
    var prev_q := Quaternion.IDENTITY
    var prev_s := Vector3.ZERO
    var travel := 0.0
    var rotation := 0.0
    var scaling := 0.0
    for i in range(count + 1):
        var t := duration * float(i) / count
        player.seek(t, true)
        var p := skeleton.get_bone_pose_position(bone) if bone >= 0 else target.position
        var q := skeleton.get_bone_pose_rotation(bone) if bone >= 0 else target.quaternion
        var s := skeleton.get_bone_pose_scale(bone) if bone >= 0 else target.scale
        if not p.is_finite() or not q.is_finite() or not q.is_normalized() or not s.is_finite():
            return _fail("invalid pose at " + str(t))
        if i == 0:
            first_p = p
            first_q = q
            first_s = s
        else:
            travel += prev_p.distance_to(p)
            rotation += _arc(prev_q, q)
            scaling += prev_s.distance_to(s)
        rows.append({"t":t, "position":_xyz(p), "xyzw":[q.x,q.y,q.z,q.w], "scale":_xyz(s)})
        prev_p = p
        prev_q = q
        prev_s = s
    anim.loop_mode = original_loop
    if travel == 0 and rotation == 0 and scaling == 0:
        return _fail("no sampled local motion, check binding and sampling rate")
    if digest != FileAccess.get_sha256(path):
        return _fail("source changed during sampling")
    print("POSE_SAMPLE ", JSON.stringify({
        "glb_sha256":digest, "clip":clip, "target":args[2], "duration":duration,
        "original_loop_mode":original_loop, "tracks":tracks, "samples":rows,
        "position_path":travel, "rotation_path_rad":rotation, "scale_path":scaling,
        "end_gap":prev_p.distance_to(first_p), "end_angle_rad":_arc(first_q,prev_q),
        "end_scale_gap":prev_s.distance_to(first_s), "space":"parent-local", "status":"REVIEW_REQUIRED"
    }, "", true, true))
    quit(0)
