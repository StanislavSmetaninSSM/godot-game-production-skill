# Follow cameras, clearance and recovery

Use with [gameplay evidence](gameplay-evidence.md) and [release checks](release-checks.md).
Keep the gameplay camera, field of view, near plane, aspect and camera ownership
explicit. Test the final view in motion. A still image or high average FPS can hide
a one-frame hit, clipped head, repeated physics pose or a hard outward snap.

## Pick the correct owner

- Derive the pivot from the actor's resolved root and a stable local height.
  Aim from a meaningful driver such as player intent or a path tangent. Do not
  inherit individual steps, head bob, wheel hop or a bone's animated roll by
  accident. Keep intentional shake separate and inside the final clearance test.
- Update the subject before the follower. Use one clock. For interpolation, sample
  both at the same presentation time. Do not combine an interpolated parent with
  another full filter on the child. Reset interpolation and history on a cut,
  respawn or teleport. Respect manual look and cancel automatic return on fresh input.
- Unwrap yaw across ±π before smoothing. Supply intermediate headings on deliberate
  half turns so the direction is unambiguous. Check both turns and a reversal
  before the camera finishes returning. Bound travel, angle and change of velocity
  at the chosen rate before iterating. Inspect screen motion at gameplay zoom too.

## Guard the volume and line of sight

1. Mark real occluders on the probe mask. Include low ceilings, side faces, thin
   posts, ground and moving blockers. Exclude the followed actor, triggers and
   effects. Fit colliders around trim, compare against the rendered mesh.
2. Sweep a volume from pivot to eye. Include the near-plane corners. For an
   unshifted perspective lens with vertical FOV, half height is
   `near * tan(fov_y / 2)`, half width is half height times aspect. Use at least
   the length of the vector (half width, half height, near), plus margin, for
   a sphere centered on the eye. Recompute for zoom or aspect changes. For
   orthographic, shifted or asymmetric views use actual corners or a fitted shape.
3. Also check initial overlap, the endpoint and the segment **between successive
   eyes**. A thin obstacle can lie between two legal positions. Query head and
   torso independently, then inspect silhouette, feet and foreground in actual
   frames. Keep the HUD outside the subject's safe area.
4. If blocked, try lowering the angle under a beam, moving closer, or a verified
   side route. Limit inward motion by current clearance, ease outward only into
   clear space. Do not lerp through a wall. If no minimum-distance pose survives,
   signal failure and choose another verified composition. A pivot inside geometry
   needs repair before smoothing.

## Known route, static blockers

Copy [camera_route.gd](../scripts/camera_route.gd) into the project. Plan in a
physics callback after collision registration, before timing the shot. Each row
is a world-space pivot and yaw in radians. Local forward is -Z. All distances are
in world units. The search is deliberately limited to lowering then shortening.

```gdscript
var follow = preload("res://camera_route.gd").new(3, 6.6, 3.45, 0.27)
var take = follow.plan(get_world_3d().direct_space_state, samples, 42)
if not take.ok:
    push_error("Shot %d blocked, %s" % [take.index, take.reason])
    return
var shot = take.shots[tick]
camera.global_position = shot.eye
camera.look_at(shot.pivot, Vector3.UP)
```

Here 3 is a bit mask, not layer number 3. 42 is a filter half-width in physics
ticks, not a universal delay. The planner knows the future path. It spreads each
upper limit before applying a positive weighted average. An isolated restriction
still constrains the resulting shot. It checks both sweeps again. Do not cache
this track across layout, timing or route changes. A discontinuous input, noisy
pivot or oversized step can still violate motion limits. Test the resulting track.

## Free play and moving occluders

For live control, work from current contacts and intent. Use `limit(space, pivot,
direction)` to cap distance on a candidate direction. Test `clear_path` on the
actual boom and last-eye to new-eye segment each physics tick. Probe a short
predicted path if available, revalidate against current blockers. Approach the
preferred length with a time-based response such as
`lerpf(current, preferred, 1.0 - exp(-rate * delta))`, clamped to the safe cap.
Use hysteresis to keep the chosen side stable. Recheck sight and the subject's
screen bounds before committing. A moving door may invalidate even the previous
eye. Do not replay a precomputed take against live input or claim interactive
latency from an authored rail.

## Evidence to keep

- Run the same path with a deliberately unprotected boom. Require an observed
  miss, then demonstrate zero penetrations, visible subject and recovery to the
  intended angle and length after a clear interval. Compare input and actor poses.
- Log one ordered row per tick including pivot, desired and actual orientation,
  eye, distance, collision and sweep, screen landmarks and frame index. Reject
  gaps, repeats, non-finite values and missing encounters. Check changes of
  direction using continuous angles or quaternion distance. Check second
  differences as well as maximum speed. Test rejection using a bad trace.
- Inspect entry, closest approach, turn apex, release and settled view, including
  neighboring frames. Watch wall edges across the frame and projection seams in
  the sky. Match real-time window cadence to physics. Keep the fixed-step capture
  separate. Warm the actual view including labels, shaders and overlays before
  measuring. Preserve the failed cold-start evidence. Never renumber around
  a double physics step or drop an outlier. For a 1:1 test, reject the take
  if any rendered frame index differs from its actual physics tick, even when
  the frame interval statistics pass.
- For a visibility claim, compare a flat depth-tested subject ID pass with a
  subject-only pass, with the same camera, pose, culling and resolution. Reject
  empty masks. Inspect differences at full size, including contacts at each
  foot. Coplanar surfaces can share edge samples. Diagnose the render surfaces
  without moving the physics support or relaxing the acceptance check. Repeat
  on a different layout, lens and subject before generalizing.
