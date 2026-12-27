# Editable Blender handoff for procedural movement

Use for an authorized editable character or clip delivery. Confirm what the recipient will change. A request to inspect or repair a walk needs the actual take they saw, including defects. Preserve the source and put any improvements in a separate action. Never publish or send a file just because a recipient is named.

## 1. Capture the evaluated performer

- Identify the exact scene, revision, seed, sample rate, warm-up, frame interval, scale, heading, reference video and any runtime switches. Start at the same time. Compare an independent marker trace against the reference take.
- Inventory the imported meshes **and** what the engine creates. Include dynamically built limbs, eye scale, fitted garments, procedural paw rotations, the deformed tail, moving props and any final IK. A GLB alone can omit moving parts entirely.
- Step at the source's fixed clock, normally 60 ticks/s. Read after animation, support placement, IK, contact correction and secondary simulation. For a Skeleton3D under modifiers sample its final pose at the appropriate skeleton update signal. Avoid advancing the player a second time. Keep contact flags and sole positions alongside the transforms.
- Capture four Godot vectors per frame in order. For a node use its global transform. For a bone multiply the skeleton world matrix by the skeleton-relative global pose. For each take record the corresponding bind transform in the same space.

```gdscript
func columns(t: Transform3D) -> Array:
    var rows := []
    for v in [t.basis.x, t.basis.y, t.basis.z, t.origin]:
        rows.append([v.x, v.y, v.z])
    return rows
# At the chosen final tick, for each mapped joint
# sample = columns(skeleton.global_transform * skeleton.get_bone_global_pose(i))
```

If a deforming mesh has no bones, retain topology, normals, UV boundaries, materials, section centers, radius and twist. For tubes derive Y from the centerline tangent and X from a consistent surface landmark projected off Y. Z is X cross Y. Transport the previous frame through degenerate spans or report a failed capture. Check winding and UV direction in Blender. Store the evaluated vertex buffer separately for verification. Varying topology or major volume changes may need authored reconstruction, corrective shapes or a disclosed cache. A cache alone cannot satisfy a request for editable joints.

## 2. Build the skin and editing hierarchy

1. Work in a separate file. Prefer an intact original armature. If missing, construct a root, body, pelvis/spine, anatomical limb chains, feet, head, ears, eyes and secondary controls appropriate to this character. Match pivots to the observed joints. Match left/right to the character. Avoid inferring anatomy from a camera silhouette.
2. Provide editable FK controls over the bake. A practical hierarchy alternates a keyed motion bone, its neutral unkeyed child control and the next keyed bone. Parent deformation sections to the appropriate controls. This keeps dense sampled curves separate from sparse corrections. Hide technical bones in named collections. Document how to reveal each collection. Label FK and any tested IK switches accurately.
3. Bind meshes with Armature modifiers, normalized named groups and sensible overlap through flexible joints. Rigid plates, eyes and paws may use one influence. Test flexion, seams, volume and texture continuity during edits. Check every weighted bone exists, deforms and participates. Remove double application of object motion.

## 3. Write editable actions

[procedural_bake.py](../../scripts/procedural_bake.py) targets Blender 4.5 LTS with its bundled NumPy. Import it from the installed skill's scripts directory in a trusted build script. Use a clean working copy in Object mode with quaternion rotations, standard full inheritance, local location, no constraints, NLA or drivers. Resolve source constraints before capture. Leave joints disconnected when their lengths change. Keep a separate source rig if it has other controls. The helper writes and activates a new action, sets scene timing and leaves file saving to the caller.

```python
# rig is an existing armature. Each sample array is [ticks, 4, 3].
# bind maps every Blender bone to its Godot bind columns [4, 3].
import numpy as np
import procedural_bake as pb
to_rig = np.linalg.inv(np.array(rig.matrix_world))
tracks = {}
for bone in rig.data.bones:
    name = bone.name
    samples = to_rig @ pb.from_godot(recorded[name])
    reference = to_rig @ pb.from_godot(bind[name])
    tracks[name] = pb.bind_track(samples, reference, bone.matrix_local)
action = pb.bake_action(rig, tracks, ticks, "Walk | Travel", fps=60,
                        offsets=neutral_control_names)
```

- Map axes once. Godot (x,y,z) becomes (x,−z,y). Use the same positive meters multiplier for both conversions. Record relative to a fixed origin for long paths. Reuse the parent sampling frame for each neutral child with its own Blender rest matrix. The first sample is only a valid bind if that exact frame built the skin.
- The helper cancels parent motion and relative rest transforms, makes quaternion signs continuous, uses linear interpolation and retains a key per moving sample. Static channels have one key. It rejects missing ticks, singular/reflected frames, local shear and unsupported inheritance. Resolve these at source. This is a same-character transfer, not a general proportions solver.
- Preserve the full action with root motion. For a stationary excerpt subtract the same root displacement from every joint before baking. Keep turns unless explicitly removing heading. Store both actions with persistent users and clear ranges. A walk excerpt is only a seamless loop after matching seam pose, contacts and velocity. Indicate the active action, range and how to switch.

### Catch a saved action that reopens frozen

When writing Blender 4.5 F-curves directly, populate the action before assigning it. Legacy curves can allocate a slot lazily. Check the actual animation data of the armature **and** the shape-key datablock. For each slotted action, verify the bound slot belongs to that action and contains the intended paths for its owner. If the writer created one new action per owner with exactly one compatible slot, bind that slot after creating the curves. For shared or existing actions match by owner and channels. Never guess the first slot on a multi-target action.

Save a copy, reopen it in a fresh Blender process and sample evaluated bone positions, orientations and a changing shape value in the same time domain. Compare a neutral sample, a mid-swing, peak flexion, closed lids and the final displayed pose to the source, restoring any separate travel curve once. Also test an edit as described below. Nonempty key lists can coexist with a stationary rig or unbound eyelids.

## 4. Verify the delivered file

For [held and hanging equipment](equipment.md), separate optional editing controls from deform bones. For a dense FK bake, match any IK handles to the evaluated wrists and ankles with influence initially off. Enable each in a disposable copy and check contact, poles and reach. Check the untouched take again on reopen. For travel over long distances, provide a follow view without parenting the character to the camera. Play through inspection views to catch one-frame angle changes intended only for stills.

- Pack textures, remove external rig dependencies, add an internal text note and save to a new path. Open an isolated copy in a clean Blender process with auto-execution disabled. Verify material images actually load, weights sum to one, clips reopen, current FPS and ranges match, and the visible meshes follow their rig.
- Compare evaluated world-space paws, soles in stance, head, twist and deformed vertices against the independent trace. Restore removed root displacement before comparison. Report peak and mean errors in physical units, worst frames and any untested regions. Set tolerances for the asset before accepting. Inspect side and three-quarter playback at 1×. A configured frame rate alone does not prove interactive playback speed.
- Rotate a real visible control in Pose Mode, insert a key in a disposable copy, check descendant mesh movement, save and reopen. Verify the edit persisted, and hash the untouched delivery. Include preview, source range, dependencies and editing notes. Treat dense bake fidelity and gait quality as separate questions.
- Blender MCP is optional. If specifically requested, use a local trusted connection, check the active file and exercise Play and Stop in the actual UI. Keep the file usable without MCP or startup scripts. Never install software as part of an ordinary export without authorization.
