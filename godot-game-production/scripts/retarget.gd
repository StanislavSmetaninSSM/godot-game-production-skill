## Bake local rotation keys between aligned Skeleton3D hierarchies.
## Read references/3d/retarget.md for the coordinate and track contract.
extends RefCounted


static func _fail(message: String) -> Dictionary:
    return {"ok": false, "error": message}


static func _rigid(t: Transform3D) -> bool:
    return t.is_finite() and t.basis.determinant() > 0.0 and t.basis.is_conformal() \
        and t.basis.get_scale().is_equal_approx(Vector3.ONE)


static func _path_valid(path: NodePath) -> bool:
    return not path.is_absolute() and path.get_name_count() > 0 and path.get_subname_count() == 0


## Map every required source bone by name, including its ancestors.
## neutral overrides target local rotations, keyed by source name.
static func transfer(source: Skeleton3D, target: Skeleton3D, clip: Animation,
        names: Dictionary, source_path: NodePath, target_path: NodePath,
        translation_scale: float = 1.0, neutral: Dictionary = {}) -> Dictionary:
    if not source or not target or not clip or names.is_empty() or clip.get_track_count() == 0:
        return _fail("Missing skeleton, bone map or animation tracks")
    if not _path_valid(source_path) or not _path_valid(target_path):
        return _fail("Use relative paths to the two skeleton nodes")
    if not is_finite(translation_scale) or translation_scale <= 0.0:
        return _fail("Translation scale must be positive and finite")
    var ids := {}
    var used := {}
    for role in names:
        if typeof(role) not in [TYPE_STRING, TYPE_STRING_NAME] or typeof(names[role]) not in [TYPE_STRING, TYPE_STRING_NAME]:
            return _fail("Bone names must be strings")
        var i := source.find_bone(role)
        var j := target.find_bone(names[role])
        if i < 0 or j < 0:
            return _fail("Missing required bone %s -> %s" % [role, names[role]])
        if used.has(j):
            return _fail("Duplicate target for %s -> %s" % [role, names[role]])
        ids[i] = j
        used[j] = true
    for role in neutral:
        var q = neutral[role]
        if not names.has(role) or typeof(q) != TYPE_QUATERNION or not q.is_finite() or not q.is_normalized():
            return _fail("Invalid neutral rotation for %s" % str(role))
    var refs := {}
    for i in source.get_bone_count():
        if not ids.has(i):
            continue
        var j: int = ids[i]
        var role := source.get_bone_name(i)
        var parent := source.get_bone_parent(i)
        var other := target.get_bone_parent(j)
        if (parent >= 0 and not ids.has(parent)) or ids.get(parent, -1) != other:
            return _fail("Parent mismatch for %s -> %s" % [role, names[role]])
        var a := source.get_bone_rest(i)
        var b := target.get_bone_rest(j)
        if not _rigid(a) or not _rigid(b):
            return _fail("Non-rigid rest for %s" % role)
        if neutral.has(role):
            b.basis = Basis(neutral[role])
        var src_parent: Transform3D = refs[parent].src if parent >= 0 else Transform3D.IDENTITY
        var dst_parent: Transform3D = refs[parent].dst if parent >= 0 else Transform3D.IDENTITY
        var src := src_parent * a
        var dst := dst_parent * b
        var side := 1 if role.ends_with(".R") else (-1 if role.ends_with(".L") else 0)
        if side and (src.origin.x * side <= 0 or dst.origin.x * side <= 0):
            return _fail("Side mismatch for %s -> %s" % [role, names[role]])
        refs[i] = {"src": src, "dst": dst,
            "pre": (dst_parent.basis.transposed() * src_parent.basis).get_rotation_quaternion(),
            "post": (src.basis.transposed() * dst.basis).get_rotation_quaternion()}
    for track in clip.get_track_count():
        if clip.track_is_compressed(track):
            return _fail("Reimport without compression or bake uncompressed keys for %s" % clip.track_get_path(track))
    var result := clip.duplicate() as Animation
    var animated := {}
    for track in clip.get_track_count():
        var path := clip.track_get_path(track)
        var kind := clip.track_get_type(track)
        if path.get_subname_count() != 1 or NodePath(path.get_concatenated_names()) != source_path or path.is_absolute():
            return _fail("Unexpected track path %s" % path)
        var role := path.get_subname(0)
        var i := source.find_bone(role)
        if not ids.has(i):
            return _fail("Unmapped track %s" % role)
        if kind != Animation.TYPE_ROTATION_3D and (kind != Animation.TYPE_POSITION_3D or source.get_bone_parent(i) >= 0):
            return _fail("Only rotation and root position tracks supported at %s" % role)
        if clip.find_track(path, kind) != track or not clip.track_is_enabled(track) or clip.track_get_key_count(track) == 0:
            return _fail("Duplicate, disabled or empty track %s" % role)
        if clip.track_get_interpolation_type(track) != Animation.INTERPOLATION_LINEAR:
            return _fail("Bake to linear samples first at %s" % role)
        if kind == Animation.TYPE_ROTATION_3D:
            animated[role] = true
        result.track_set_path(track, NodePath("%s:%s" % [target_path, names[role]]))
        for key in clip.track_get_key_count(track):
            var v = clip.track_get_key_value(track, key)
            if not v.is_finite():
                return _fail("Non-finite key at %s" % role)
            if kind == Animation.TYPE_ROTATION_3D:
                if not v.is_normalized():
                    return _fail("Invalid quaternion at %s" % role)
                v = (refs[i].pre * v * refs[i].post).normalized()
            else:
                v = refs[i].dst.origin + (v - refs[i].src.origin) * translation_scale
            if not v.is_finite():
                return _fail("Invalid transferred key at %s" % role)
            result.track_set_key_value(track, key, v)
    for role in neutral:
        if not animated.has(role):
            return _fail("Neutral override needs an active rotation track for %s" % role)
    return {"ok": true, "clip": result}
