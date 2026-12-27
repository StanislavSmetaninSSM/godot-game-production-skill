# Share a 3D animation across skeletons

Use for a new performer of an existing clip. Preserve both source and target rest poses, original skin binds, materials, source file, authoritative controller and event ledger. Work on a delivery copy. Check permissions for rigs and clips. For creating motion see [animation](animation.md). For multiple layers see [blending](blending.md).

## Choose a route

- With matching humanoid profiles prefer Godot's [scene import and retargeting](https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/retargeting_3d_skeletons.html). Under Skeleton3D retarget settings create a BoneMap with SkeletonProfileHumanoid for each rig. Check the auto map by hand, including hips, upper spine, left and right hands, feet and parents. Save maps separately. Review name remapping, track filtering and rest correction on a copy. Inspect skins and attachments again if rest transforms changed. Keep imported animations as a reusable library when appropriate. Avoid a second axis correction on a normalized import.
- For matching chains with different rest axes, the optional [retarget.gd](../../scripts/retarget.gd) bakes a new animation in memory. It supports linear rotation tracks and root position in skeleton units. Supply an aligned source rest and target reference pose. Use an explicit target neutral calibration for a different arm spread. Keep the reference, original rig and socket calibration together.
- For extra twist or helper parents in a mapped chain, nonuniform scale, differing joint counts or a different body plan, solve the correspondence in the authoring rig, constrain the receiving controls and bake the deform skeleton. Review twists, singular poses and contacts. A direct name change cannot correct axes. Never silently collapse missing links.

## Inventory before transfer

Record source and target file hashes, engine version, importer options and exact player root paths. For each required role list both names, parents, local reference translation and orientation, anatomical side and socket. Include required unanimated bones and every ancestor. Reject missing or multiply assigned joints before touching the destination. Check left and right in a front view and with a deliberate single-sided raise. Compare local axes in skeleton space with the visible mesh. Align body forward, up, handedness, units and object scale first. Test a neutral pose with skins visible. A T pose and an A pose need a common anatomical reference even if all names match.

Godot 4 rotation keys include the bone rest. For a local source key Q, let P and B be the rotations of its parent and bone in the reference pose, accumulated inside the [skeleton](https://docs.godotengine.org/en/4.7/classes/class_skeleton3d.html). Use identity for a missing parent. Compute the target local rotation as

```text
inverse(P_target) * P_source * Q * inverse(B_source) * B_target
```

This preserves the motion relative to the reference axes. Keep limb offsets from the receiving skeleton. For root position subtract the original rest position, scale the displacement once by the measured leg length ratio and add the target rest position. Decide whether root motion or the controller owns travel. When keeping an in-place step, adjust travel per cycle to planted stride and measure ground slip. Check the existing motion scale and any import normalization before applying any ratio.

## Use the optional baker

Copy the script into the consuming project. Supply actual Skeleton3D nodes. The two NodePaths are relative to the respective animation mixer roots, without bone subnames. Use the exact source bone names as dictionary keys. Every entry is required. Both hierarchies must match directly through the root and have rigid, unscaled local rests. In the helper's convention the rest character faces −Z, up is +Y, source suffix .R requires positive X on both rigs and .L negative X. For other naming conventions check sides separately. Supply target neutral overrides as unit local quaternions keyed by source name. Each override needs an enabled rotation track. Missing channels otherwise assume the receiving rest, so reset both poses before independent playback.

```gdscript
var baker = preload("res://retarget.gd")
var result = baker.transfer(donor, receiver, source_clip, full_name_map,
        ^"Rig", ^"Armature/Bones", target_leg_length / source_leg_length, neutral)
if not result.ok:
    push_error(result.error)
    return
library.add_animation("Transferred", result.clip)
```

Supply an isolated, uncompressed, nonempty [Animation](https://docs.godotengine.org/en/4.7/classes/class_animation.html) with one enabled, keyed linear track per path and channel. Godot can play compressed tracks but their keys cannot be edited in place. Reimport a working copy without track compression or bake its decoded poses to a fresh uncompressed clip. Resample unsupported curves first and inspect the result at the target tick rate. Preserve time, loop and named markers. Separate method calls, audio, scale, non-root translations and unrelated tracks before baking. Give effects to one controller. Check the marker against physical contact separately. Reject an incompatible input instead of quietly dropping a track.

## Equip and prove

A matching socket can preserve a reversed grip. Check [wrist, finger order, point and edge](equipment.md) against the receiving performer before approving the transfer.

Attach a [BoneAttachment3D](https://docs.godotengine.org/en/4.7/classes/class_boneattachment3d.html) to the mapped hand, leave pose override off and place a child socket at the calibrated palm. Set the grip using the weapon's own handle and forward axis. Compare a marker on the actual mesh handle with a separate palm landmark in world space after evaluation. Check edge direction as well as distance. For two hands adjust the support arm with [IK](runtime-ik.md). Do not force the original arm length or move a target to follow the blade.

A manual seek and a physics query in the same callback can observe different poses. In Godot 4.7 with a direct attachment, no modifiers and override off, use this order for a same-tick sample. Verify the mount against the current skeleton transform before sweeping the weapon.

```gdscript
player.seek(seconds, true)
var hand_world = rig.global_transform * rig.get_bone_global_pose(hand_id)
mount.on_skeleton_update()
if not mount.global_transform.is_equal_approx(hand_world):
    push_error("Grip is stale")
    return
```

For ordinary playback let the engine update the attachment. With modifiers or IK, observe the final skeleton update and verify the actual socket after the last pose writer. Avoid the deprecated whole-skeleton force-update call.

1. Play original, naive copy and corrected poses through the same schedule. Compare clip durations, loop seam, asymmetric extremities, sole height, drift on each support, local angular steps and marker times. Inspect front, profile and silhouette in motion.
2. Sweep the business end against a stationary collider and include a displaced-target miss. Check visible response, side and event count with the controller. A marker alone cannot prove contact. Try a missing required hand, swapped sides, changed parent and altered contact tick.
3. Import from source again in a clean copy without engine caches. Reload saved clips and sockets, re-run the checks and compare the observations. Keep input hashes, frame timing, evidence of failures, corrections and any limits. See [motion](motion.md) for presentation and runtime evidence.
