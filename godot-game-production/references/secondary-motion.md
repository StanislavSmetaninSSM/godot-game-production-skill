# Secondary motion in Godot 2D and 3D

For a drawn scarf or paired strips, verify [2D acting details](2d-acting-details.md) for each attachment and the delayed bend along each strip.

For a mechanical rhythm at normal speed, see [natural movement](natural-motion.md). Compare successive swings of each limb before judging the contribution of loose parts.

For a 2D turn, a facing pop or stiff hair, follow [turns and hair](2d-turns-and-hair.md). Check intermediate drawings, gradual occlusion and both hair roots in the rendered poses.

For 3D capes, chains and bells, use [equipment checks](3d/equipment.md) to test both the final surfaces and the attachments after damping and import.

For tails, hair, cloth edges, straps and loose gear, identify the contact or gesture that should read first. Keep hitboxes, actions, travel, IK and the base pose with their current owners. A visual chain only reads the final socket and wind. If it can affect gameplay, plan a separate authoritative simulation. Preserve timing-only, bake and delivery boundaries.

For a mechanical four-beat gait or a stiff tail during travel, read [quadruped walk](quadruped-walk.md). After retiming a gait, recheck the approved pivot and track propagation across several links without wind. Inspect actual cross sections, inside bends, lighting and foreshortening during turns.

## Pick the mechanism

- For a directed accent key a delayed arc and a smaller return, varying offsets down the chain. Preserve silhouette through the turn. Inspect the held ending, loop and interruption at normal speed.
- For a skinned 3D chain consider [SpringBoneSimulator3D](https://docs.godotengine.org/en/4.7/classes/class_springbonesimulator3d.html) on the actual build. Check rest axes, center, tip extension, collision shapes, update order and reset. Read the final modifiers at [skeleton_updated](https://docs.godotengine.org/en/4.7/classes/class_skeleton3d.html#class-skeleton3d-signal-skeleton-updated). Never drive a bone with two solvers.
- For a small procedural tuft, tubular tail or strip with authored guides, copy [secondary_chain.gd](../scripts/secondary_chain.gd) into the trial project. Each strand has one owner and private history. This is a damped point chain with length and guide-angle limits. It does not simulate a fabric surface, self-collision or contact forces.

## Update order and calibration

1. Choose a stable simulation frame. Use world metres in 3D, or Vector3(x, y, 0) in unscaled 2D world pixels. Use screen-down Y consistently in 2D. Move both the guide and external accelerations into that frame. Never feed camera motion into the chain. A parent-local simulation ignores world travel unless you add the corresponding inertial input.
2. Attach the root to the pelvis, hairline, shoulder seam or buckle in the **finished** pose. Build an ordered guide from root to tip. Preserve segment lengths as the base turns. A flipped X scale or a projected foreshortened mesh can collapse a guide. Instead turn over several poses, simulate in 3D before projecting, or blend to a matching authored pose across an explicit reset. Keep the chain out of the next base pose.
3. On spawn, teleport, topology/scale change, discontinuous view swap or loop cut, reset from a valid, clear guide. An ordinary stop must retain momentum. In one [physics step](https://docs.godotengine.org/en/4.7/classes/class_node.html#class-node-private-method-physics-process) after body travel and the final socket update, advance exactly once. Use the same fixed tick for both. Render the stored result. Variable render intervals must never advance the history again.

```gdscript
const Strand = preload("res://secondary_chain.gd")
var strand = Strand.new()

# In the pose owner. All points are in one stable frame.
func follow(guide: PackedVector3Array, dt: float, wind: Vector3, cut: bool) -> bool:
    var ok = strand.reset(guide) if cut else strand.step(guide, dt, wind)
    if not ok:
        push_warning(strand.reason)
        return false
    draw_strand(strand.points) # Convert to mesh-local coordinates here.
    return true
```

Set rate (angular frequency in rad/s), damping (ratio) and cone (radians around each current guide segment). Start at 22, 0.78 and 0.95 for a 60 Hz trial. The tip frequency falls to 65% of the root setting. Raise rate to reduce lag, raise damping to suppress overshoot, narrow the cone to limit foldback. The cone limits deviation from the guide, not the angle between neighbors. Inspect curvature too. Keep rate × dt ≤ 0.85, 0 < dt ≤ 1/30 s, damping in (0, 2] and cone in (0, π/2). The helper rejects length changes above 0.2%. Corrections can introduce velocity. Inspect a sharp turn before increasing wind. Wind is acceleration in units/s². A constant load shifts equilibrium, so remove it for a rest test.

## Shapes and clearance

For contact between character parts and view-dependent coverage, also use [character contacts](character-contacts.md). Include rigid and untracked parts such as a cheek, collar or clasp in the pair list.

- **Tail.** Carry the base tangent out of the pelvis. Transport a consistent cross section down the curve, taper its tip and protect its width around the rump. A world-up cross product can flip near vertical. Keep a previous tangent or parallel-transported frame. Preserve the painted tip at a stable material coordinate.
- **Hair and straps.** Separate rooted locks from swinging lengths. Use shorter, stiffer strands at the face. Retain strap width and buckle orientation. Check that rear locks stay behind the face and that a far-side strap remains on the correct side at a reversal.
- **Cloak.** Anchor the shoulder seam at both ends. Use multiple rails or a central curve with authored width and curvature. Enforce cross-width, avoid inverted triangles, and test the hem and interior against the back, knees and arch. Keep UVs in rest space. In [Polygon2D](https://docs.godotengine.org/en/4.7/classes/class_polygon2d.html) update actual vertices and preserve texture coordinates. Record occlusion order separately from physical clearance.
- For obstacles choose a reachable guide, adjust before contact, then verify the final shape. Check swept segments and section radii, not only the tip. Record precisely which root overlap is intentional. A 2D back layer can overlap the silhouette by design. A physical point entering a wall on the same plane is a defect. Inspect sides and rear, plus the actual gameplay view.
- Pass an optional pure predicate as the fourth step argument. It receives two proposed endpoints and the 1-based end index. Return a boolean after checking that segment with its clearance. Failure rejects the entire step and retains previous history. Record the miss. Retry from the same history with a safe adjusted guide or display a prevalidated fallback and reset. A reset does not run this predicate. Never draw stale points on a moving root. Verify the final ribbon/tube separately, including interpolation overshoot and contacts between strands.

## Evidence before acceptance

Declare windows for acceleration, sudden stop, settling, turn, wind change and an obstacle crossing. Choose limits for pinned roots, lengths, tip displacement per tick, change of angle, penetration, settling and visible lag before recording. Compare three runs with identical base poses, path and camera: full simulation, no wind and rigid attachment. Measure continued motion **after the socket stops** and compare the final quiet interval to the unloaded guide. A swinging character or moving camera alone proves nothing. Reverse the wind without resetting the chain. Check the sign and delay of tip deflection against the no-wind run.

Sample the geometry actually consumed, including roots, interior points and ends. Inspect the weakest pose, turn, seams and overlays at normal speed and frame by frame. Reject missing ticks, duplicated rows, non-finite values, an unattached root or falsely frozen end. Match post-draw poses against the reference over warmed real-time cycles separately from decoding a fixed-step movie. Count deliberate rest holds separately. State tick rate, peaks, repeated draws, hardware, visibility assumptions and the limits of sampled collisions.
