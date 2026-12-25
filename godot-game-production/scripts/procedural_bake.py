"""Bake final armature-space transforms onto a plain FK rig in Blender 4.5 LTS.

The math helpers also run outside Blender with NumPy. One call represents one
continuous take. Never applies constraints, changes rest matrices or saves files.
"""


def from_godot(columns, meters=1.0):
    """Convert [...,4,3] basis columns x,y,z,origin using (+X,-Z,+Y)."""
    import numpy as np
    v = np.asarray(columns, dtype=float)
    if (v.shape[-2:] != (4, 3) or not np.isfinite(v).all()
            or not np.isfinite(meters) or meters <= 0):
        raise ValueError("expected finite Godot columns and a positive unit scale")
    c = np.array(((1,0,0), (0,0,-1), (0,1,0)))
    m = np.zeros((*v.shape[:-2],4,4))
    m[..., :3,:3] = c @ v[..., :3,:].swapaxes(-2,-1) @ c.T
    m[..., :3,3] = v[..., 3,:] @ c.T * meters
    m[..., 3,3] = 1
    return m


def _seq(values):
    import numpy as np
    m = np.asarray(values, dtype=float)
    if (m.ndim != 3 or m.shape[1:] != (4,4) or not len(m)
            or not np.isfinite(m).all()
            or not np.allclose(m[:,3], [0,0,0,1], atol=1e-7, rtol=0)
            or np.any(np.linalg.det(m[:,:3,:3]) <= 1e-10)):
        raise ValueError("invalid or reflected affine transform sequence")
    return m


def bind_track(samples, source_bind, target_rest):
    """Map an object or section's frame to a bone with its own rest orientation.

    All matrices must already be in the same armature coordinates and units.
    The bind frame is the one used to build the skin, possibly outside the take.
    """
    import numpy as np
    bind, rest = _seq([source_bind, target_rest])
    return _seq(samples) @ np.linalg.solve(bind, rest)


def channels(rest, poses, parent_rest=None, parent_poses=None):
    """Remove parent motion and the relative rest transform for FULL inheritance."""
    import numpy as np
    p = _seq(poses)
    inv = np.linalg.inv(_seq([rest])[0])
    if (parent_rest is None) != (parent_poses is None):
        raise ValueError("supply both parent rest and parent poses")
    if parent_rest is None:
        local = inv @ p
    else:
        parent = _seq(parent_poses)
        if len(p) != len(parent):
            raise ValueError("parent sample count differs")
        local = inv @ _seq([parent_rest])[0] @ np.linalg.solve(parent, p)
    axes = local[:,:3,:3]
    axes = axes / np.linalg.norm(axes, axis=1, keepdims=True)
    if not np.allclose(axes.swapaxes(1,2) @ axes, np.eye(3), atol=2e-5, rtol=0):
        raise ValueError("local shear cannot be represented by location, quaternion, scale")
    return local


def continuous(quaternions):
    """Choose the equivalent quaternion nearest to the preceding sample."""
    import numpy as np
    q = np.array(quaternions, dtype=float, copy=True)
    if q.ndim != 2 or q.shape[1] != 4 or not np.allclose(np.linalg.norm(q,axis=1), 1):
        raise ValueError("unit WXYZ quaternions expected")
    flip = np.sum(q[1:]*q[:-1], axis=1) < 0
    q[1:] *= np.cumprod(np.where(flip,-1,1))[:,None]
    return q


def validate(bones, tracks, ticks):
    """Require a complete rig and a contiguous sampling clock."""
    import numpy as np
    t = np.asarray(ticks)
    if (t.ndim != 1 or len(t) < 2 or t.dtype.kind not in 'iu'
            or not np.all(t[1:] > t[:-1]) or not np.all(np.diff(t) == 1)):
        raise ValueError("need consecutive integer ticks")
    if not tracks or set(bones) != set(tracks):
        raise ValueError("missing or unknown bones")
    for name, samples in tracks.items():
        if len(_seq(samples)) != len(t):
            raise ValueError("sample count differs for " + name)
    return len(t)


def _curve(action, name, path, index, values, linear):
    import numpy as np
    # Collapse only identical channels. Keep a key at every sampled moving tick.
    n = 1 if np.all(values == values[0]) else len(values)
    fc = action.fcurves.new(path, index=index, action_group=name)
    fc.keyframe_points.add(n)
    co = np.column_stack((np.arange(1,n+1), values[:n])).astype('f')
    fc.keyframe_points.foreach_set("co", co.ravel())
    fc.keyframe_points.foreach_set("interpolation", np.full(n, linear, dtype=np.int32))
    fc.update()


def bake_action(rig, tracks, ticks, name, fps=60, offsets=()):
    """Activate a new object action. Input poses include the rest of each bone.

    offsets are identity channels reserved for the artist. Use a clean,
    unconstrained export armature with quaternion rotations and no NLA.
    """
    import numpy as np
    import bpy
    from mathutils import Matrix
    if bpy.app.version[:2] != (4,5):
        raise RuntimeError("this action writer targets Blender 4.5 LTS")
    if rig.type != 'ARMATURE' or rig.mode != 'OBJECT' or not name or name in bpy.data.actions:
        raise ValueError("use an armature in Object mode and a fresh action name")
    if type(fps) is not int or not 1 <= fps <= 32767:
        raise ValueError("invalid integral sample rate")
    data = rig.animation_data
    if data and (data.nla_tracks or data.drivers):
        raise ValueError("use a clean armature without NLA or drivers")
    bones = rig.pose.bones
    n = validate(bones.keys(), tracks, ticks)
    offsets = set(offsets)
    if not offsets.issubset(tracks):
        raise ValueError("unknown offset control")
    prepared = {}
    for pb in bones:
        b, parent = pb.bone, pb.parent
        if (b.inherit_scale != 'FULL' or not b.use_inherit_rotation
                or not b.use_local_location or pb.constraints or pb.rotation_mode != 'QUATERNION'):
            raise ValueError("nonstandard inheritance, constraint or rotation mode on " + b.name)
        args = () if not parent else (parent.bone.matrix_local,tracks[parent.name])
        local = channels(b.matrix_local,tracks[b.name],*args)
        if b.use_connect and not np.allclose(local[:,:3,3],0,atol=1e-6):
            raise ValueError("connected joint requires translation on " + b.name)
        if b.name in offsets:
            if not np.allclose(local,np.eye(4),atol=1e-6) or not np.allclose(pb.matrix_basis,np.eye(4),atol=1e-6):
                raise ValueError("offset must be neutral on " + b.name)
            continue
        parts = [Matrix(m.tolist()).decompose() for m in local]
        loc, rot, scale = (np.array(a) for a in zip(*parts))
        prepared[b.name] = (loc, continuous(rot), scale)
    if not prepared:
        raise ValueError("no keyed bones")
    action = bpy.data.actions.new(name)
    try:
        linear = bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
        for bone, arrays in prepared.items():
            for prop, arr in zip(('location','rotation_quaternion','scale'), arrays):
                path = bones[bone].path_from_id(prop)
                for index, values in enumerate(arr.T):
                    _curve(action,bone,path,index,values,linear)
        action.use_fake_user = True
        action["source_tick"] = int(ticks[0])
        action["sample_rate"] = fps
        action.use_frame_range = True
        action.frame_start, action.frame_end = 1, n
        rig.animation_data_create().action = action
    except Exception:
        bpy.data.actions.remove(action, do_unlink=True)
        raise
    scene = bpy.context.scene
    scene.render.fps, scene.render.fps_base = fps, 1.
    scene.frame_start, scene.frame_end = 1, n
    scene.frame_set(1)
    return action
