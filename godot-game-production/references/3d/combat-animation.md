# 3D melee animation and first contact

Use for a weapon strike, block or recovery within approved [animation work](animation.md). Review means report findings. Preserve any constraints on timing, rig edits, gameplay and export.

## Block the exchange from the target back

1. Name the intention, striking surface, target material, intended mark, approach direction, support and exit. Mark anticipation, commitment, first possible contact, actual contact or miss, reaction and recovery on one timeline. Identify which frame can branch into another action. In a staged take fit the choreography to its distance. In play test changing reach, moving targets, blocked space, interruption and return to control.
2. Start at contact. Place the target **surface** and the intended part of the weapon there, allowing for edge orientation, width and tip taper. Fit both arms, chest, hips and stance to the reach. For a short reach move the feet or trunk within the action, or allow a miss. Avoid stretching bones, snapping the wrist or dragging the target into the arc.
3. Trace the tip, cutting edge, guard and pommel through the approach and exit in world space. Draw the arcs in profile and from above. Check which side leads and whether an edge, the flat, haft or point arrives first. A blunt head needs its striking face. A sideways graze need not carry the energy of a perpendicular blow.
4. Give the performer a reason to move. Track gaze and guard, load a support, drive through the hips and ribs, then let shoulder, elbow and hand carry the weapon. Offset their starts, peaks and stops according to mass and intent. A quick point-led thrust may start with the hand. Let the free arm balance without mirroring. Keep a [supporting grip](runtime-ik.md#two-hands-on-a-moving-weapon) on the evaluated weapon. Check [grip and roll](equipment.md) through the entire motion, including blends and release.

| Action | Distinguishing motion | Frequent correction |
| --- | --- | --- |
| Diagonal cut | Load on one side, step into an oblique edge path, turn chest through contact | Check lateral travel from above. Avoid a vertical chop with only wrist roll. |
| Returning cut | Recover across the body, load the other side, present the edge back across the target | Rebuild elbow clearance, shoulders and weight shift. Playing the first cut backwards reverses its acceleration. |
| Thrust | Establish range, align the point, extend and carry the body forward, recover along the line | In profile inspect the elbow on both sides of maximum reach. Lower or redirect its pole, compensate with the step, torso and pitch, then recheck the tip. |
| Overhead | Carry the mass overhead, descend through the knees and trunk, meet the upper surface, then absorb or rebound | Check helmet, arm plate and top framing. Keep acceleration into the strike. An ease-out to a stationary touch makes a heavy weapon feel weightless. |

Vary rhythm by changing distance, preparation, reversals, commitment and recovery. Preserve intentional timing and player windows. Look for identical pauses, uniformly spaced peaks or all joints settling together. Check the whole sequence at normal speed. Random jitter and speeding up playback hide poor staging.

## Keep the body credible under load

- In side and oblique views inspect shoulder→elbow→wrist, elbow pole continuity, twist, thumb, fingers and contact. A perfect hand socket can coexist with an elbow that appears bent backwards. Compare signed displacement against an accepted silhouette in a short, consistent view. Confirm with the rig's bend plane and joint limits. A high elbow in another guard may be intentional.
- During each [plant](../biomechanics.md) compare heel, ball and toe with their own anchors on the moving support. Distinguish pivot, roll, transfer and lift from sliding. Check that the stance can arrest the motion, including a miss. A moving pelvis is a useful cue, not a measured centre of pressure.
- Drive the shoulder plate with the rising arm and chest. Check both compressed and lifted poses for exposed joints and intersections. If a plate slides in the runtime but sticks after [baking](blender-bake.md), inspect connected-bone translation, parenting and constraints on reopening the file.
- Recheck [cloth order and attachments](equipment.md) under twist, advance and braking. Bind the top of the cloak to the moving shoulder line and let lower folds lag. Constrain the rear cloth against the trailing heel and the front panel against the advancing knee separately. Keep hanging hardware beside or over the correct layer, with enough slack for a damped swing. Inspect final skinned vertices, fasteners and seams after filtering. A probe with no overlapping projection supplies no distance. Use another view or a lateral clearance where pieces should stay side by side.

## Resolve the first encounter

Use the existing gameplay owner. Give every swing a stable ID and each eligible target a stable identity. Sample both participants on the same authoritative tick after movement, [animation mixing](blending.md), IK and attachment updates. Include root motion once. Check the actual evaluated pose against what physics sees. Use a previous snapshot from this same phase.

- The animation can authorize an active window. The owner resolves **whether, where and when** surfaces meet. Sweep the working length between samples, including moving targets. Query blockers, shields and striking surfaces together in temporal order. Do not award damage through an earlier obstruction. Check body, costume and scenery separately even when they cannot take damage.
- At first entry retain time within the interval, weapon and target sites, point, target outward normal and relative closing speed. Project both site velocities onto the same normal, including target translation and rotation. A closest point at maximum penetration can have the opposite normal. Keep the worst overlap as a separate diagnostic.
- Account for material and action. For a yielding post, push into the surface, apply the off-centre moment around its mount, limit deflection and damp the return. For a rigid block show compression, recoil or deflection on the wielder. For a passing cut allow continuation. A miss needs its own deceleration. Inspect blade and body on the first frames after contact. A stalled, deeply embedded blade under a shower of sparks still fails.
- Log the swing ID, target ID, contact tick, accepted result and each consumer invocation together. If the player sees two hits, distinguish repeated damage from a single hit with duplicate feedback. One accepted event feeds the response, damage, hit pause, sparks, sound and camera where applicable. Spawn effects at the contact point and orient from the surface. Test with effects disabled. Ensure pause, held overlap, target rebound, duplicate callbacks, blending and replay cannot emit a second hit. Define separate windows for deliberate multi-hits. Cancel pending events on interruption and reset sweep history on teleports, seeks, weapon changes or respawn.

### Optional Godot example

Copy [strike_contact.gd](../../scripts/strike_contact.gd) into the project if its model fits. Use one persistent instance per weapon–target pair. This example covers a single eligible target. In a game with several targets or occluders the game owner must arbitrate the candidates before publishing any result.

```gdscript
# Example metres. Calibrate every radius and local offset from the meshes.
var pair = preload("res://strike_contact.gd").new(
        [0.02, 0.015, 0.005], [0.14, 0.14], 0.025, 0.3)

func observe(weapon_sites: PackedVector3Array, target_sites: PackedVector3Array,
        dt: float, active_id: int) -> Dictionary:
    var r = pair.advance(weapon_sites, target_sites, dt, active_id)
    if not r.ok:
        push_error("Invalid sweep. Recheck the pose interval.")
        return {}
    return r.hit
```

- Pass dense, ordered **world centres** with the same count and identity as the radii. For example, transform each weapon-local site by the final weapon transform. Use positive constant radii, nonnegative release gap and positive minimum closing speed. The constructor values above are a tiny interface example. Cover the working edge and target with enough sites for the smallest feature. Audit seams between sites and rounding against the real surfaces. Separate tip, edge and non-striking areas. Spheres alone cannot tell blade roll or infer which face struck.
- Seed with one pose, then call once per contiguous interval with elapsed **seconds**. Use increasing nonnegative IDs, the same ID throughout one active window, and `-1` during inactive intervals. Continue sampling across windup and recovery. Split at window boundaries. Freeze sampling when simulation is paused. Activation while embedded has no fresh entry. A spent ID stays spent. Release requires observed clearance above the gap. Recreate the pair at discontinuities and retain any already consumed IDs in the game owner.
- On valid input `gap` is the minimum signed end gap and `depth` is the largest sphere overlap anywhere in the interval, in scene units. `hit` is empty or contains `attack, weapon_site, target_site, fraction, point, normal, closing`. Indices start at zero. `fraction` is **time** from previous pose to current pose, never distance down the blade. Relative closing is in scene units per second. Slow entries and tangencies do not strike. The end gap snaps to zero within 2.4 × 10⁻⁷ of the summed radius in relative terms. Very shallow grazing contacts inside the numerical tolerance are ambiguous. Validate them separately and keep coordinates near the action. Invalid samples break history. Stop the affected check and recapture.
- The helper solves linear centre travel analytically per site pair. It considers only the first entry per interval. Subdivide with evaluated intermediate transforms for fast rotation, deformation, exit and re-entry or ambiguous ties. Interpolating endpoints again cannot recover a missing arc. Narrow the candidate set before testing many pairs. For exact surfaces or a production physics solver, use project geometry and validate the same cases.

## Inspect the timing against the pose

Use [strike_motion.py](../../scripts/strike_motion.py) with NumPy and the skill's scripts directory on the import path. Freeze integer ticks, uniform sampling rate, sites, camera, expected windows and style-specific limits before capture. Keep every consecutive sample, including both ends. Supply finite XYZ arrays of shape `(count, 3)` in one fixed frame and distance unit, except the planted point measured in its support frame.

```python
from strike_motion import exchange, profile

shot = profile(ticks, first=start, count=n, shoulder=shoulder, elbow=elbow,
               wrist=wrist, axis=shot_up, max_offset=approved_upper_bound)
beat = exchange(ticks, first=start, count=n, fps=rate, impact=contact_tick,
                blade=weapon_site, target=target_site, normal=outward,
                body=pelvis, drive=drive_axis, plant=boot_anchor,
                stance=(plant_start, last_planted), min_close=min_speed,
                min_fraction=retained, min_drive=min_travel,
                max_slip=slip_budget, min_open=exit_gain)
```

- `profile` reports the greatest signed projection of elbow minus shoulder/wrist midpoint onto a fixed axis, its tick and inclusive failure spans. Use a separately cropped interval around the reported pose. Flip the axis for the opposite side. Calibrate for limb lengths, framing and the intended bend. It cannot diagnose anatomical injury or axial rotation.
- `exchange` screens one driven contact and withdrawal. Use the tick ending the first contact interval, at least two approach intervals and one later sample. Track the **same** striking and struck sites throughout, even as the nearest pair changes. Supply the outward normal at first touch. Closing is the average projected relative speed over the incoming interval. Retention divides positive closing by its positive peak from the start through contact, or gives zero without a positive peak. Check the peak tick for premature braking. Record closer samples if a fast rebound falls within one interval.
- Measure signed body travel from start to impact along the intended drive. Check maximum drift from the first planted sample through the declared inclusive stance, which must include impact. The entire interval is the default stance. Check every other supporting marker and handoff independently. Opening is the gain in relative separation along the original normal from impact to the end. For a slide, bind, airborne attack or continuing cut choose appropriate observations instead. Read `withdrawal` (weapon motion along that normal) and `target_departure` (target motion away from the weapon) separately. A departing target alone can create separation. If this action requires a pullback, supply `min_withdrawal` in the chosen frame. Also inspect hand motion relative to the shoulder and recovery of guard. A retreating actor can carry a frozen hand.
- Use positive speed and rate, a retention bound in [0, 1] and nonnegative distance limits. Read `issues` and the raw measurements. These observations cannot prove an intersection, a convincing pose or correct gameplay.

## Exercise the failures

Compare the original and repair using the same build settings. Review the entire beat at 1×, then synchronize side and elevated views before, during and after contact. Check the gameplay camera for foreground occlusion, tip and feet throughout. Keep a clear view of the mark without shrinking gear. Check pose and event agreement after export. Verify [frame delivery](../quality-tools.md) separately from fixed-step capture.

Run a clean strike, near miss, displaced target, opposing and matching target motion, fast crossing with both endpoints clear, initial overlap, sustained contact, exit and next attack. Also try a cancel, obstruction and blend during contact where supported. Confirm zero response on a miss, one response for a single accepted strike and no stale effect on recovery. Log the first failing tick with pose, event, response and neighbouring frames. Recheck earlier attacks after a repair. For interactive play trace input through the authoritative result and return to control in the [target build](../gameplay-evidence.md). A baked exercise proves only the tested choreography.
