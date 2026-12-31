# Build and test a traversable 3D route

Use for terrain, lanes through modular architecture and distant scenery. Follow
[local 3D production](production.md) and [matched views](reference-views.md).
Keep the game camera, actor and vehicle scales, styling, established controls,
and acceptance settings. A drawing supplies design intent. Verify metres,
traversal and frame delivery in the running engine.

## Lay out the route in metres

1. Sketch stations along the path, an elevation, a cross-section at the tightest
   turn and elevations through gates. Include roof overhangs, signs, parapets,
   stair risers, curbs and hanging props. Pick ordinary and crowded observation
   zones before measuring. Reserve space for the camera orbit as well as the
   physical body. Try the largest loaded vehicle first.
2. Store the section centre and the signed lateral coordinates of both verges.
   Share border vertices across patches, including elevations, UV scale and the
   diagonal. Build collision from the same positions. Keep it independent of
   render detail. Reject folded or zero-area cells and duplicate coplanar road
   decks. For bridges, choose the intended layer and check its collider ID.
3. Attach plants to the actual surface, including tile boundaries, and keep
   their root just inside it. Test the doorsill and all four building corners.
   Extend a foundation down to the lowest corner or terrace the plot. A high
   front step with daylight underneath is a failure. Check extreme slopes in
   profile and the silhouette against the sky. Cover the reverse camera too.

## Sample the surface

[terrain_route.gd](../../scripts/terrain_route.gd) needs Godot 4. Copy the file
to the project and preload it directly. In a planar rectangular grid, subtract
the cell origin and divide by the cell spans. In a shifted lane, interpolate
the centres of the two **mesh rows** at the point's longitudinal fraction,
subtract that centre, then divide the remaining lateral offset by the strip
width. For a varying width or sheared non-parallelogram use barycentric weights
in the actual projected triangle. Never extrapolate across a missing tile.

```gdscript
const Route = preload("res://terrain_route.gd")
var y = Route.surface(uv, Vector4(h00, h10, h01, h11))
if not is_finite(y):
    push_error("Bad terrain cell")
    return
```

The helper assumes faces 00–01–10 and 10–01–11, with 01 in the direction of
travel along local −Z and 10 along +X. For travel along +Z instead,
use 00–10–01 and 10–11–01 for upward-facing collision (clockwise viewed
from above). Preserve the diagonal and verify with a ray from above. On a cell with heights 0,0,0,4 the middle
is 0 m on that mesh, while bilinear sampling places an object 1 m in the air.
Compare to ray hits after the physics server has registered the colliders,
including points on each side of the diagonal and after transforming a chunk.
Log collider, world hit, visible anchor and error. A ray to the same formula
used to place the object cannot independently validate the mesh.

## Check both travellers

- Reuse the station sequence and change the traveller. Use collision motion
  against walls. Measure the actual path and completion separately from commands.
  Inspect [foot support](../surface-walk.md), including planted soles, toe-off
  and swinging feet. For [wheels](vehicles.md), check each contact and rim
  rotation against its own signed travel. Specify where kinematic motion ends
  and physical suspension or traction would need a separate test.
- Use `Route.fits(opening, size, yaw_rad, offset, margin)` as a rectangular
  preflight. Size is width, effective height and length. Opening is the usable
  rectangle inside the arch. The margin applies on each side and overhead.
  A turned vehicle projects both width and length onto the opening. Include
  lateral offset. At a crest, account for pitch, cargo, passengers and wheel
  travel. Sweep through entry and exit with the real collider as well. A narrow
  test arch must stop the cart. Check that the walker can still pass.
- Put a camera on each side of the entrance and inspect intermediate frames
  of any orbit. A trunk may miss the hull while its crown hides the subject.
  Test visible foliage and the camera near plane, including scenery without
  colliders. Reposition the obstructing detail or move the camera along a
  validated path. Keep the useful canopy and contact shadows.

## Inspect moving shadows at the gameplay distance

A smooth frame log does not detect a crawling shadow under a cap, at a collar
or below an overhang. Inspect consecutive frames at normal speed, including
the view directly behind the traveller. Then lock a diagnostic camera relative
to the head. Keep the same motion, resolution, lighting and geometry. Compare
with a brief no-shadow control. A disappearing scalloped edge implicates shadow
sampling. If the pattern remains, inspect intersecting layers, duplicate faces,
normal maps and depth precision. Keep all shadows enabled for acceptance.

Check which directional split contains the moving subject, the ratio of texel
size to trim width, bias and the filter. Test the smallest effective change.
Sharper resolution alone can turn large jumps into visible stipple. Keep casts
on nearby surfaces, shadow contact and separation under the brim. Inspect
the actual camera again through turns and sun-to-shade transitions.

For a rigid diagnostic view, select a fixed patch of uninterrupted skin or
shell under the trim. For each adjacent pair subtract the mean luminance
change of the patch from its pixel differences. Compare the absolute residuals
(mean, upper percentiles and worst frames) at both travel speeds. This test
cannot catch whole-patch flashes or prove subjective quality. Save the crops
and review the moving image as well. Repeat the window and throughput checks
after lighting changes. Keep the chosen texture size and split specific to
the tested camera and hardware.

## Detail and frame delivery

Batch repeated static meshes by material and spatial cell. Preserve large shapes
and palettes in a proxy. Switch using camera distance to bounds with hysteresis,
for example `Route.detailed(distance, was_near, 26.0, 31.0)` in metres. Enter
the dense model at 26 m and leave at 31 m. These are example values. Test the
closest view of a long patch, the return path and the switch frame. At a fixed
station compare the same perspective with full detail. Confirm that physics,
navigation, shadows near the player and gameplay props remain usable.

Run both travellers through both zones. Count submitted primitives and draw
calls at matched views. Include timing distribution, maximum interval,
missing ticks, switches and occlusion failures. Counts describe submitted work,
not GPU execution time. Compare two consecutive visible runs using the
[window test](../../scripts/window_pacing.py) and keep unsuccessful attempts.
Inspect the first visible warm-up frame too. Pose the model before revealing
it. Require the complete draw, runtime and external window record by default.
An incomplete live run must fail even if its physics log is intact.
A fixed-step recording is useful for inspection only. Recheck a different cell
size, orientation and doorway before claiming transfer.
