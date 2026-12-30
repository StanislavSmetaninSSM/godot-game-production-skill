# Breakable obstacles in Godot 4

Use for a passage, cover or prop with a persistent gameplay change. Keep the untouched scene for comparison. In 3D also follow [object preparation](3d/objects.md). In 2D cut the same source silhouette into polygons in sprite-local coordinates and keep the drawing order at rest. Inspect the unbroken assembly, an oblique view for thickness, and contact at gameplay scale. A flash cannot substitute for a state change.

## Decide before the hit

- Record target lifetime, collision layers, damage law, expected approach, opening size, neighbor and actual moving shape. Use one set of units per dimension. Set a shared live-body cap and retirement time before testing. Include the peak simultaneous load.
- Sample the incoming momentum before bounce. In this single-impact example the strength is `-impulse.dot(outward.normalized())`. Both vectors must be in the same world space, and the normal points out of the target towards the striker. A tangent or departing hit cannot break it. Other damage rules require their own tests. A force per second and an impulse are different quantities.
- Copy [breakable.gd](../scripts/breakable.gd) into the project. Make one owner per intact lifetime and one budget per scene. Resolve in the physics step. Do not instantiate a new owner per callback.

```gdscript
const Gate = preload("res://breakable.gd")
var gate = Gate.new(5.0) # This example uses a threshold of 5.

func strike(momentum, normal, shared_budget):
    var slots = gate.impact(momentum, normal, parts.size(), shared_budget)
    if slots < 0:
        return
    intact_shape.set_deferred("disabled", true)
    intact_art.hide()
    # Enable any remaining rim shapes separately. Zero slots still opens the gap.
    queue_fragments.call_deferred(slots, momentum)
    award_once()
```

Here the host supplies the nodes, parts, spawn and reward functions. The owner commits **before** issuing callbacks. Only a nonnegative result permits those side effects. Replaying a trigger during the deferred switch must give no new score, impulse or spawn. Keep stale callbacks bound to the original lifetime on reset. Preserve broken state on reload if the game persists it.

## Check what the engine did

Keep intact, rim, floor, actor and transient fragment layers separate. Apply one impulse per admitted body at release, then allow physics to take over. Use a few convex pieces with real depth. Split timber along grain, glass from the hit point and blocks along joints. Let minor splinters expire as effects. Avoid explosive interpenetration at spawn. Count actual live bodies independently of reservations. Remove or park the entire group, then call `gate.retire()` even on unload. Retiring does not repair a broken object. Try two targets sharing a full pool, then reuse the freed capacity with a fresh lifetime.

Before the hit sweep the actor against the intact object. After the deferred change, wait for physics, then move a full-size body all the way through and sweep the same shape into the neighboring wall. Record real collision results, end position, award sink and visible state. Test a deliberately retained collider. Check the frame before, on and after contact in the engine and compare with the old behavior. Measure live frame pacing separately.

Check the first free step, too. Create the convex shape with its vertices before attaching it. Compare the first unobstructed linear and angular velocities to the intended impulse and lever arm. If a freshly added body reacts as if it had unit mass or fails to spin, prepare the body before contact or let physics initialize its shape and inertia before the single impulse. Applying the impulse a second time hides the error. In a shot with a short debris lifetime, retire the pieces during the cut or use a readable exit so the visible pile does not disappear in one frame.

## Reproducible nominal trial

Write the plan *before* the run, e.g. `{"objects":{"glass":5,"crate":9},"ticks":480,"cap":12}`. Run one object at a time, clearing the pool between them. Use a separate saturation test for zero slots. Run `python break_trace.py plan.json trace.json` from the skill scripts directory. Expect exit 0 and no issues. Remove an observation in a copy and require rejection.

- `active` is an array of actual live fragment counts indexed by physics tick, starting and ending at zero. `events` is an array of observations with `id` (plan key), `event`, integer `tick`, signed `normal` impulse component (zero without an impact), cumulative integer `hits` from the reward sink for this target, and boolean `blocked` from the sweep. Collider status on the two synchronous break callbacks is transitional.
- Record these events in order for each target, at distinct increasing ticks except `same`. Start `blocked`, then `weak` (positive below threshold), `away` (negative), `glance` (tangent), `break` (at or above threshold with fragments counted), `same` (strong duplicate in the very same tick), `repeat` (later strong stale callback), `cross` (successful travel), `neighbor` (still blocked), `settled` (empty pool, opening still clear).
- This checker validates observations, not the origin of a collision or the quality of a fracture. Keep scene, source, action trace and screenshots. A missing collision may also be a wrong mask or a test that never reached its target.

[CollisionShape3D](https://docs.godotengine.org/en/stable/classes/class_collisionshape3d.html) · [PhysicsBody3D](https://docs.godotengine.org/en/stable/classes/class_physicsbody3d.html) · [RigidBody3D](https://docs.godotengine.org/en/stable/classes/class_rigidbody3d.html)
