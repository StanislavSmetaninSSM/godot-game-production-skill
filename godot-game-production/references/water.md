# Boats, water contacts and a shallow crossing in Godot 4

Use for an approved water interaction. A decorative shader, a trigger and a force model answer different questions. Keep one query for the actual height and velocity of the water at a world point and physics time. Supply the same phase and coordinates to the visual surface, the hull, dropped objects and boots. Sample at the current contact, not at the camera or actor origin. Verify the visible waterline under the gameplay camera. Disable cosmetic ripples to isolate bad physics.

## Before building

Save a baseline and specify the boat geometry, units, load positions, calm draft, limits on heel and settling, dry endpoints, minimum wet depth, support tolerance, impact count and frame budget. Keep the camera, water phase, initial velocity and disturbance identical between trials. Check a deliberately fixed draft, reversed drag, a missing observation and a noisy shoreline. Repeat using a different hull and approach.

## Floating body in +Y metres

Copy [water_contact.gd](../scripts/water_contact.gd) into a project. Use a dynamic RigidBody3D with gravity, plausible collision volume and inertia. Distribute weighted probes across the bottom, port and starboard, fore and aft. Keep their area-weighted center under the center of mass for the level case. For a world point compute the offset from body origin in **world axes**, then compute its velocity about the actual center of mass. Apply the forces once per physics update. For example, in a RigidBody3D script with an explicit custom center of mass and world gravity 9.8:

```gdscript
const Water = preload("res://water_contact.gd")

func float_point(local_bottom, area, height, water_y, flow, drag):
    var offset = global_basis * local_bottom
    var arm = offset - global_basis * center_of_mass
    var velocity = linear_velocity + angular_velocity.cross(arm)
    var depth = water_y - (global_position.y + offset.y)
    var force = Water.column(depth, area, height, velocity - flow, drag)
    apply_force(force, offset)
```

Use the actual gravity and fluid density. The simple column uses a constant effective waterplane area, displaced volume equal to area times clamped submerged height and linear drag scaled by the submerged fraction. Drag per square metre has units N·s/m³. Check that drag dotted with velocity relative to the water never adds energy. Never multiply a force by delta before apply_force. Use one impulse for a short strike, not a new impulse every tick. In 2D use displaced cross-sectional area times an explicitly chosen thickness and the same sign conventions after accounting for screen +Y down.

At rest with equal bottom heights, expected draft is total mass divided by density times the sum of the probe areas, i.e. `m/(rho * sum(area))`. Compare this with an independent measurement from the actual keel transform. Do not set Y or animation to the predicted answer. Record vertical speed, heel, recovery after an off-center impulse, draft variation over a late window and the remaining freeboard. Sum payload once. If it moves off center, update mass distribution and inertia. Test overload separately. With no remaining displacement an overloaded hull cannot establish static equilibrium. A calibrated area is an approximation for upright play. Use sectional tables or clipped volumes when flare, flooding or large roll matters.

### Test a load shift at equal mass

Recalculate the combined center from the mass-weighted local positions. Include the offset of each mass when estimating inertia about that center. Keep the force offset relative to the body origin and the velocity arm relative to the center of mass. Recompute the keel world point under roll before sampling the surface. Using the center's X/Z can introduce a phase error even when the height equation is correct.

Give the same small heel to two layouts with the same total mass. Compare the sign of the summed restoring moment about the center of mass with drag off, then measure the recovery with drag enabled. In a symmetric pair of columns at ±0.35 m, 0.25 m draft and 0.52 m displacement height, a center 0.3932 m above the keel gives a restoring moment. At 0.5132 m it becomes destabilizing in this model. Both layouts have the same upright draft. Check the actual center, inertia and waterplane before tuning drag. If the design allows a high stack, show its instability or give the player a loading constraint. Do not silently clamp rotation or reduce cargo mass.

Keep the full hull, cargo and mounts in view at the worst angle. Check bench ends and the lower corners of crates against the curved sides. Inspect both broadside and three-quarter views near the waterline. A stripe or scale on the hull helps reveal small changes. Keep distant artwork behind opaque deep water, with enough transmission near the shore to see the soles.

## Wading, impacts and feedback

- Use the real floor and controller. Track ground normal, grounded motion and actual water depth separately. Slow the horizontal motion as depth increases. Advance gait by distance travelled. Solve planted feet against the bottom including boot length, heel and toe. Test wet entry, stopping, dry exit and the return to land speed. Preserve the silhouette through translucent water.
- Create one `Water.Edge.new(enter_depth, leave_clearance)` per mover with positive thresholds above small surface noise. Sample signed depth once per physics tick. First sample primes, +1 enters, −1 exits. Reset on teleport. For fast drops bracket the crossing between samples, interpolate water position and time, and spawn the splash there. Track a real drop and its post-impact motion. A body already in water should not generate a new entry at startup.
- Use a separate `Water.Foot.new()` per leg. Call `touch(grounded, depth)` every tick, with the final contact and depth at the foot. A wet landing may occur without the foot leaving the surface. Do not replay a splash on every planted frame. Give each effect one source. Track the first and last wet frames, position error, finite lifetime and cleanup. Ensure entry and a simultaneous footfall cannot spawn coincident copies.
- Retain the ordered tick trace, actual mass, contact and event IDs and camera frames around entry and exit. Reject incomplete episodes or motion outside tolerance even when mean FPS is good. Check the complete path in a live window with [window pacing](../scripts/window_pacing.py). Fixed-step recordings only establish content and timing of the recording.

Check the complete shoe against its local support plane before tracing the ground. A rounded toe or a tread can stick below the sole even if all rays from the rig pass. For a rigid boot, transform each part’s bounds into the boot’s coordinates and flag any minimum below the defined ground plane. Confirm conservative bounds against the actual vertices for rotated or irregular parts. For skinned or deformed footwear, repeat on evaluated geometry through stance and the bank transition. Keep the sole probes for support and sliding as a separate check.

On landing, confirm the sole is on the bed within the chosen tolerance. In a cyclic gait, a phase just below one may persist during a pause. If that last fraction is treated as airborne, the splash arrives on restart. Test a stop with both boots planted and no new splash until an actual lift and landing. Watch the full wave front fade, including when it reaches dry land. Log the state of the visible effects alongside the commands that started them.

## Reporting performance

Benchmark in a visible window at the intended resolution, with the same lighting, transparent layers, wave sampling and animation throughout. Compare the full trace of physics ticks with the render sequence. Preserve every repeat, including rejected runs, and report the worst frame alongside the mean and the passing pair. A long delay after releasing the compositor can coincide with a physics catch-up even when the simulation was on budget. Log time before and after release separately. Do not attribute a stall to water, the GPU or Windows solely from the phase in which it appears. A fixed-step movie is useful for checking pose and contact, but cannot resolve the cause of a live stall.

[Godot force and impulse API](https://docs.godotengine.org/en/stable/classes/class_rigidbody3d.html) · [CharacterBody3D](https://docs.godotengine.org/en/stable/classes/class_characterbody3d.html) · [Archimedes’ principle](https://openstax.org/books/college-physics-2e/pages/11-7-archimedes-principle)
