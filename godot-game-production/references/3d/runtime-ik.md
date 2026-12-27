# Runtime inverse kinematics in motion

Use for approved 3D movement when a changing support, handhold or other target affects a pose in play. Start with [the source motion](animation.md). Keep its rhythm, character, transfer settings and world travel owner. A timing-only edit, review, baked export or isolated clip check does not authorize adding runtime code. Follow the game's motion coverage and gameplay ownership rules.

## Pick a chain and a clock

1. Identify the actual imported action, rest axes, bone parents, unit scale, sockets and the intended contact interval. Trace a neutral pose with one bent joint before tuning the gait. Keep twist chains, nonuniform scale, dynamic bone lengths and procedural tails outside the simple helper. For those, select the rig's own solver or a suitable multi-joint constraint and repeat the same observations.
2. With Godot **4.7**, check [TwoBoneIK3D](https://docs.godotengine.org/en/4.7/classes/class_twoboneik3d.html) and [SkeletonModifier3D](https://docs.godotengine.org/en/4.7/classes/class_skeletonmodifier3d.html) on the actual build. For an older engine use a compatible implementation or bake fixed targets if permitted. A missing class can fail parsing even behind a runtime branch.
3. For direct rigid chains, copy [runtime_ik.gd](../../scripts/runtime_ik.gd) into a trusted disposable project. One helper per disjoint limb. Bind once with a live Skeleton3D, using exact bone names. It adds a native solver and a following terminal orientation modifier under the skeleton. The goal and pole are independent of the solved bones. No scene edits, controller or automatic foot planner are bundled with the helper.
4. Sequence movement once per tick. Advance the unchanged base pose and world travel, read support and grip, choose one bounded pelvis adjustment, then submit all targets and run the modifier stack once. Sample before restoration. Keep the mixer and the skeleton on a consistent clock. For a manual fixture configure both callbacks before playback. Do not also advance them automatically.

```gdscript
# Example fields and setup on an existing controller in a trial project.
const Chain = preload("res://runtime_ik.gd")
var foot = Chain.new()

func prepare(rig: Skeleton3D, player: AnimationPlayer) -> bool:
    player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    rig.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
    if not foot.bind(rig, "UpperL", "ShinL", "BootL"):
        push_error(foot.reason)
        foot.free() # This new instance was never attached.
        return false
    return true
```

Start the verified clip with `player.play(clip)` and evaluate with `player.advance(0)`. Each physics tick evaluate `player.advance(dt)` or seek deterministic samples for an isolated pose test. A seek skips traversed events. Exercise actual event timing separately. Apply corrections to that frame's fresh pose. Restore any channel the base clip leaves unkeyed before applying the next offset. After setting all limbs call `rig.advance(dt)` once. Wait for the resulting update before submitting a new sample. Keep targets in world space. A bone global pose is relative to the skeleton, so multiply by `rig.global_transform` to measure in the world.

## Feet on steps, stones or a moving support

- In physics, forecast the landing point from the next contact time, controller displacement, yaw and sole offset. Probe above and below it using [intersect_ray](https://docs.godotengine.org/en/4.7/classes/class_physicsdirectspacestate3d.html#class-physicsdirectspacestate3d-method-intersect-ray) or a shape query. Use the walkable mask, exclude the actor and filter out ceilings, walls and excessive slopes. Inspect heel, toe and sides near edges. Use the actual collider and its full transform.
- Preserve heading. Project forward onto the hit plane and rebuild an orthonormal basis using the normal and the rig's calibrated forward/up axes. Keep the previous valid tangent if projection degenerates. For an aligned sole frame and a fixed bone-to-sole transform `S`, the terminal bone goal is `sole_world * S.affine_inverse()`. A sole pivot several centimeters below the ankle matters on slopes.
- On entering stance call `foot.plant(hit.collider, goal)` **once**. This caches the anchor in support space. Call `foot.aim_planted(pole_world)` every stance tick including the first. Recasting the foot to a fresh point every tick permits skating. Validate continued support at the moving anchor. A rigid platform can translate and turn. For deforming ground use an appropriate moving local reference instead.
- At lift call `foot.release()`. Blend the swing from that actual pose to the forecast landing, including the normal. Use `foot.aim(goal, pole_world, weight)` for planned swing poses, or blend to a matching authored swing before release. End the arc at the new anchor with matched velocity. In the 1.2 m stride test, delaying forward swing by 13% on a rising step lets the toe clear the riser. Tune this against the shoe and terrain. Probe between endpoints and over intervening stones. Check swing clearance independently of stance.
- Derive pelvis height from reliable supporting legs and predicted extension, respecting their feasible ranges. Preserve the authored bounce. Bound the change in meters and speed per second, with a stable fallback when constraints conflict. Move this parent before solving limbs. Keep scarf, antenna, plume or recoil motion on downstream branches without feeding it into planted targets.
- For four legs give each foot its own phase, last support, lock, swing and next hit. Test diagonal pairs (FL + BR followed by FR + BL) at offsets 0 and 0.5 for a trot. Stagger lift or change gait if balance requires more support. Check each leg at uneven heights and the simultaneous load on the body. Do not treat two-foot dynamic support as static stability.

Place the pole in the intended bend direction off the root-to-goal line, relative to the hip or shoulder. Rotate the guide with the actor. On a sharp turn, preserve bend continuity and avoid crossing the axis. Check each boolean return and record `reason`. The helper disables both modifiers on invalid input. It rejects non-rigid transforms, non-finite inputs, singular poles and targets at or outside the safe reach interval between the difference and sum of segment lengths. It never stretches bones. Validate the segment lengths and bend margin on the imported rig. A weight from 0 to 1 blends modifier influence, without guaranteeing a linear endpoint path.

On a miss, collider change, invalid reach or lost platform, release the stale anchor, record the failed expected contact and use the base pose or a bounded recovery. Ease before a predictable release. Replant only on a confirmed hit. On stop, pivot, jump, interruption, spawn or teleport, explicitly reset the relevant gait state. Do not chase an unreachable goal by driving the whole actor. Call `dispose()` when removing a helper from a surviving rig, or free the whole rig with its modifiers.

## Plan a step across moving surfaces

For a rigid foot with a rectangular footprint, copy [foot_support.gd](../../scripts/foot_support.gd) beside [runtime_ik.gd](../../scripts/runtime_ik.gd). This optional layer handles a single foot. It owns its contact instead of calling plant on the same chain. Use the lower-level recipe above for grips, toes with separate joints or another planner. Use one clock, one world travel owner and one chain per foot.

```gdscript
# After binding the chain. S maps the bone frame to the sole center on the ground.
const Support = preload("res://foot_support.gd")
var step = Support.new(chain, S, Vector2(width, length) * 0.5, walkable_mask)
# In physics after moving the body and sampling the base clip, before rig.advance(dt).
# Assign step.excluded to an Array[RID] containing the actor's physics bodies as needed.
var space = actor.get_world_3d().direct_space_state
var ok: bool
if touchdown:
    ok = step.land(space, confirmed_sole, pole)
elif stance:
    ok = step.hold(space, pole)
else:
    var landing = Support.predict(nominal_sole, velocity, yaw_rate, seconds_left)
    ok = step.swing(lift_pose, landing, fraction, height, pole)
if not ok:
    record_miss(step.reason)
    # Transition the controller to recovery. The helper already disabled this limb.
```

Before probing, make sure the queried collider and the visible platform represent the same physics tick. When a script directly moves a StaticBody3D and then immediately queries it, compare a surface ray with the new transform. Pending transform notifications can leave the old collider in space. If needed, have the platform owner call [force_update_transform()](https://docs.godotengine.org/en/4.7/classes/class_node3d.html#class-node3d-method-force-update-transform) on the moved body before the queries. Do not widen penetration tolerances to conceal a stale query. With physics-driven platforms sample the committed transform and respect the movement owner's clock.

1. Use metres and a rigid sole frame (+Y up, X width, Z length). Calibrate the ankle offset and rectangle on the actual mesh. Exclude self and use a positive walkable mask. In a metre-scale trial this helper confirms the center, heel, toe and four corners against **one** live PhysicsBody3D using 25 mm rays on each side, 2 mm plane tolerance, near-aligned normals and up dot ≥ 0.7. The scene owns slope limits and surface choice. Narrow holes, deforming decks, seams between bodies, high-speed sweeps and toe rolls need more samples or a different shape query. Probe costs scale with the number of feet.
2. At lift keep the actual previous solved sole. Predict the center at touchdown with the current velocity, world yaw rate in radians/s and nonnegative time left. For acceleration, curved paths or rotating platforms, integrate the controller and compose the expected deck transform with the local landing. Probe the corresponding point on the current deck. Re-evaluate remaining travel on input changes. On reversal start a new arc from the current pose or bound the endpoint correction over the remaining time. Keep the other foot planted. Test the implied hip distances against both reach limits before committing the pelvis. Shorten the step or change timing instead of stretching.
3. Swing uses normalized phase 0–1, eased translation and rotation plus a smooth world-up arc. It does not test clearance or attach the foot. Match deck velocity with a moving endpoint near touchdown. Recheck the whole path, increase height or delay travel over a lip. Confirm the landing plane with current hits and aligned heading. Only land on a new contact event. Hold recomputes the cached local frame in world space and checks identity, physical coverage and reach each tick. A surviving node can lose collision. Never replant just because the ray finds a lower deck.
4. Check every result. On loss, cancellation, teleport or a missing forecast call release on every affected leg, including a swing aimed at the lost deck. Failed operations already release that limb. Keep the last solved pose for continuity, never as proof of support. Blend from it in character space to the live base over a short bounded interval with no stale lock. Let the movement controller handle falling and recovery. Confirm a fresh contact before taking weight. The last successful step.sole is a requested pose, not a measurement.
5. For each stance calculate drift from the first **measured** sole in support space, including orientation. Compare against the separate planned target and surface too. Track the actual six outsole samples against current collider surfaces throughout swing and landing, plus segment lengths, local angular jumps and release latency. Check all expected windows including the last one, reject missing rows and repeat with IK off. Compare render timestamps with physics indices in a warmed live run separately from a fixed-step film. See [Godot 4.7 modifier timing](https://docs.godotengine.org/en/4.7/classes/class_skeletonmodifier3d.html).

## Two hands on a moving weapon

For either hand, establish the [intended grip and wrist posture](equipment.md) before fitting constraints. Sample both hands after the solve.

Use one authoritative weapon transform. With the dominant hand driving a rigid blade, read that bone after the base pose and before solving the other arm. For a later modifier on the dominant arm, obtain the updated source at the correct point in the stack. Avoid a previous-frame attachment transform. Never drive the weapon back from the support hand.

```gdscript
var main_world := rig.global_transform * rig.get_bone_global_pose(main_index)
var weapon_world := main_world * main_to_weapon
var palm_goal := weapon_world * support_socket * palm_to_socket.affine_inverse()
var valid := support_arm.aim(palm_goal, elbow_pole_world, grip_weight)
```

Calibrate both position and rotation. Confirm grip spacing against actual finger geometry, wrist roll, elbow clearance, blade direction and reach throughout each guard. Use the owning action's attach and detach windows. Ease off on release and handle interrupted equips. In the example the grip is 0.30 m down the dominant hand's local Z axis. That offset is specific to the imported rig.

## Evidence from the final pose

[Physical skeleton updates](https://docs.godotengine.org/en/4.7/classes/class_skeleton3d.html#class-skeleton3d-signal-skeleton-updated) are the observation point here. Connect to `rig.skeleton_updated` before playback. Read each solved transform inside the callback. Manual advance can queue work and Godot restores the base pose after modification. Correlate the sample with one scheduled frame, after all relevant modifiers. Record missing or duplicate callbacks. The [clip sampler](../../scripts/sample_animation.gd) can check imported local tracks. It cannot prove a controller, surface contact or corrected pose.

Declare contact windows, required views and tolerances before recording. Compare IK disabled and enabled with identical source digest, timeline, controller path, supports, seed and camera. For each expected sample keep the limb, phase, measured contact and independently specified target, support transform or equivalent local reference, rotation error, validity and fallback reason. Record peak and typical distance, contact drift from the initial point in support space and orientation difference. Grip error includes relative rotation. Check gaps and penetration separately. Do not drop missed samples. Example thresholds for small meter-scale rigs are 5 mm and 2 degrees. Match the actual game scale and framing.

Inspect both runs at intended speed plus slow contact frames, lift, landing, extreme bend, transitions and the camera-facing silhouette. Check secondary motion, joint flips, feet cutting through intervening geometry, release on missing support, stretched limbs and feedback loops. A passing fixed path cannot certify arbitrary gameplay, collision response, action events or release readiness.
