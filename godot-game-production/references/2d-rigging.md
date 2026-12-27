# 2D rigs and moving contacts

For a figure that feels like a moving picture, sparse acting, stiff limbs or missing weight shifts, follow [body motion](2d-body-motion.md). Check the registered figure without accessories and compare it with the final shot.

Use within approved 2D production. Preserve the art technique, scale, pivots, collision shapes, gameplay timings and event owners. Work in game pixels at the intended camera zoom. Start with a joint diagram and moving silhouette in profile and mirrored. Dress it after checking reach, clearance, timing and overlap. Keep dimensions, handedness, names, surfaces, stride and tolerances in character data.

## Build a readable puppet

After replacing a limb drawing or adding a joint, [compare both arms](arm-gestures.md#check-the-pair-before-accepting-either-arm) in neutral light and in the final shot. Check the resting hand even when it never touches the target.

1. Mark shoulder, elbow, wrist, grip, hip, knee, ankle, heel, toe and sole edges. Separate near and far limbs. Paint overlap beneath the neighboring piece. Place the torso between arms, split props in front of and behind fingers, and check shield, hair and cloak against the moving hand. Use rigid child sprites or limb-local art for plates and boots.
2. For continuous skin, use Polygon2D with UVs, a Skeleton2D path and matching bone paths. Add vertices around flexion lines, triangulate to avoid crossing the crease and normalize weights per vertex. Start rigid away from the joint, blend across a short band and inspect texture stretch, holes and flipped triangles at maximum bend and straightening. Rebind after changing rest geometry. Verify the deformed outline in the rendered scene even if bone distances pass.
3. Use a common Node2D for facing, then Skeleton2D, then upper Bone2D → lower Bone2D → terminal Bone2D or marker. Mirror once on the common parent. Store a neutral rest transform on each bone before animating. For the optional helper, call `set_autocalculate_length_and_angle(false)`, `set_bone_angle(0)`, `set_length(pixels)` and place the next pivot at `Vector2(pixels, 0)`. Keep both links at unit scale without skew. Put artwork offsets on children. Put the sole marker below the ankle and the grip at the fingers. For other axes, convert the pose or use only the geometric solver.
4. Give each property one final writer. Resolve input, movement and object transforms in physics, evaluate the authored base pose, apply allowed contact corrections, then read final markers. Prevent a second track or modifier from overwriting these angles later in the tick. Keep the collider and events under controller authority.

## Lock to a moving object

Probe the intended support using real physics queries on the floor mask, excluding the actor. Probe along the support normal where needed. Use collider identity, shape or surface identifier, normal and contact window to decide whether a hit is valid. Reject walls, back faces, inaccessible steps and hits on another shape. Distinguish an approaching foot from a confirmed touchdown. One controller event starts each stance. Store the desired sole pose once relative to that support. Rebuilding the anchor every tick hides sliding.

Check that the visible support and the query describe the same physics step. A moving deck can give perfect local drift while its collision surface is one tick behind. In a Godot 4.7 fixture, using AnimatableBody2D with `sync_to_physics` enabled and assigning the entire transform together solved that mismatch. Read back the effective pose after synchronization. Compare rays against sole edges at peak velocity and reversals. Log both the disable command and the first confirmed miss. Recheck on the target engine and physics backend.

Copy [limb_2d.gd](../scripts/limb_2d.gd) to the consuming project. Each instance holds one anchor. For example, for a right-facing rig with a horizontal sole and a marker offset from the ankle in shoe-local pixels:

```gdscript
const Limb = preload("res://limb_2d.gd")
var lock := Limb.new()

# Call after the base pose. Pass an empty hit on release or invalid surface.
func plant_leg(hit: Dictionary, touchdown: bool, thigh: Bone2D, shin: Bone2D,
        shoe: Bone2D, sole: Marker2D, pole_world: Vector2) -> String:
    var body := hit.get("collider") as Node2D
    if touchdown and body:
        var tangent := Vector2.RIGHT.rotated(Vector2.UP.angle_to(hit.normal))
        lock.plant(body, Transform2D(tangent.angle(), hit.position))
    if not lock.follow(body):
        return "free"
    var ankle := lock.pose.origin - lock.pose.basis_xform(sole.position)
    var result := Limb.aim(thigh, shin, ankle, pole_world)
    if not result.ok:
        lock.release()
        return result.reason
    shoe.global_rotation = lock.pose.get_rotation()
    return "planted"
```

For a reflected rig, transform the desired tangent and normal into the facing parent's space and orient the shoe in that space. Mirror the pole with the character. Account for the reflected marker offset including horizontal offset. For a grip, use the object's actual socket and subtract the rotated palm-to-grip offset. Transfer motion to a lever only during confirmed grip. On target change or loss, send null immediately, clear ownership and require fresh contact. A live node can have a disabled collider. Passing the saved node back without a new query misses that case.

`Limb.solve(root, goal, pole, upper, lower)` uses one Euclidean space. The pole picks the half-plane for the joint. `Limb.aim(upper_bone, lower_bone, world_goal, world_pole)` converts world points through the upper parent and writes rotations only on success. Both return `ok`, `reason`, `joint`, `tip`. Ignore points on failure. Keep a margin from full extension and a stable pole off the goal line. For zero lengths, coincident targets, ambiguous bends or a distance outside the links' difference and sum, log the reason and keep the base pose. Adjust step planning, pelvis travel or grip eligibility before retrying. Blend in and out outside the hard contact window.

## Prove it in motion

- Define expected stance and grip intervals independently of measured successes. Log input, tick, facing, hit identity, lock changes, surface transforms, actual final joints and end markers. Fail on missing ticks, missing events, non-finite values or empty expected windows. Split intervals on a new support, shape or contact.
- In support space measure displacement from first contact and error against the intended socket. A constant offset passes drift alone. Sample the whole sole including heel, toe and intermediate points during swing, first contact and lift-off. Check the swept edge at narrow obstacles. Advance the lift or move the landing point when the toe clips a riser. State the sampling resolution and blind spots.
- Test speed and direction changes, a step, incline, translating and rotating support, moving grip, out-of-range target, and collider loss mid-step. The first confirmed miss ends the lock. Require a new plant on recovery. Compare silhouettes and dressed poses from both sides. Review video at speed and through reversals frame by frame.
- Predeclare scale-specific limits. For a roughly 240 px figure a starting fixture budget is 1 px each for anchor drift, absolute socket error and penetration. At 60 Hz sample a 1 s walk and 0.4 s run over at least two cycles via [smooth motion](2d-smooth-motion.md). Measure joint progress separately from texture identity. Freeze the body with cloth still moving and delete a log row to test the checks. Benchmark after draw without readback separately from fixed-step video.
- If rendering misses updates, profile draw calls and physics separately. For many rigid vector pieces consider caching each static drawing once at the tested zoom, keeping the bones and markers live. Recheck moving joints and edge sharpness. Measure memory use and first-frame cost before adopting the tradeoff.
- Repeat with a new build from the package alone. Vary proportions, costume, bone names, surfaces and equipment. A required solver rewrite means the transfer failed.

Godot 4.7 references for [Skeleton2D](https://docs.godotengine.org/en/4.7/classes/class_skeleton2d.html), [Bone2D](https://docs.godotengine.org/en/4.7/classes/class_bone2d.html), [ray queries](https://docs.godotengine.org/en/4.7/classes/class_physicsdirectspacestate2d.html) and [moving bodies](https://docs.godotengine.org/en/4.7/classes/class_animatablebody2d.html).
