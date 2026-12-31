# Flat actors in a world with height

Use for hybrid stages, isometric travel and stacked routes after selecting the
game camera and [2D technique](godot-2d.md). Record which representation owns
support, lighting, blocking, animation and camera input. A useful challenge is
a courier passing a pillar on both sides, then crossing one XZ position below
and above a bridge. Repeat after changing the view.

## Choose a depth model

- In a single flat CanvasItem world, put the sort origin at the soles, not
  at the texture centre. Split tall scenery at real passage boundaries. Keep
  separate walkable floors with explicit connections when a cell has two
  heights. An elevated floor needs its own rear, actor and front layers.
  Sorting by projected Y alone cannot encode an overpass. For moving actors
  use a stable tie rule. Test overlap in both orders.
- In a Y-up 3D stage, anchor a Sprite3D or textured upright quad to the actual
  world foot. Keep the depth test on. For opaque artwork use alpha cutout with
  depth writes and no opaque pixels outside the silhouette. Check the real
  MSAA and filter path for dark fringes. Transparent effects and UI have their
  own rules. Never fix an overlap by forcing an entire actor in front.
- Turn the plane around world up to face an unrolled camera. For a flat
  illustration of fixed screen aspect in an orthographic view, compensate
  vertical foreshortening once if needed. Check top clearance and the lowest
  opaque row after compensation. On slopes check both outer edges of the
  silhouette. A card can intersect a ramp despite a perfect centre pivot.
  Limit the card's contact footprint, fit feet to the plane or split the rig.
  For a perspective camera use actual projective scale. Avoid scaling twice.
  Subdivide a deformed quad in both directions. Four corners can shear the
  head along with the shoes. Keep ramp fitting local to the feet, test the
  toes at entry and exit and check both ramp directions. For vector artwork
  avoid enlarging a one-pixel antialiased circle to the size of a head. Its
  filter fringe can expand into a halo and corrupt the depth cutout.

## Keep physics and presentation in agreement

Copy [height_view.gd](../scripts/height_view.gd) into the project. Query the
same World3D as the camera on a physics tick. Example for gradual grounded
travel on walkable static surfaces, expressed in metres:

```gdscript
const View = preload("res://height_view.gd")
var heading := Vector3.BACK
var sector := -1

func grounded(next_xz, foot, camera, space, floor_mask):
    var candidate = Vector3(next_xz.x, foot.y, next_xz.y)
    var hit = View.floor_at(space, candidate, 0.12, 0.15, floor_mask)
    if hit.is_empty():
        return {}  # The controller must handle a ledge, step or airborne state.
    var motion = hit.position - foot
    if Vector2(motion.x, motion.z).length() > 0.0001:
        heading = motion
    sector = View.octant(heading, camera.global_basis, sector)
    return hit
```

- Set the starting floor explicitly. Seed the next ray from the previous
  contact height. Use a rise and drop larger than the steepest allowed
  one-tick change and smaller than the separation of unrelated floors. Use
  only walkable layers. The first unsuitable hit fails the query. Never
  probe from the sky to decide which floor an actor occupies. Use the actual
  body controller for sweeps, walls, head clearance, jumping and landing.
  The helper is a point sample and cannot replace those tests.
- Derive a contact shadow from this same hit. Align it to the surface normal,
  cap its footprint at discontinuities and apply only a small normal offset.
  Do not cast a second detached rectangle from the card. Check lit areas,
  moving shadows, both ends of the ramp and the space under the bridge.
  Track the rendered contact point for each planted foot in addition to
  the shared pivot. On a straight crossing, project motion onto the camera's
  ground-right axis and add the signed artwork offset in world units. A planted
  centre should hold steady there. If it slides, drive stance by distance
  travelled on the supporting surface, projected to the drawing plane.
  Join swing with matching position and velocity. On turns or moving ground
  use a support-local anchor and reproject it each tick. Check the actual
  contact pixels when depth or pose hides one foot. In an oblique view
  horizontal compensation alone can leave sliding in depth. Recover both
  world ground coordinates of the contact. On a straight path you can bend
  the lower strip into the travel plane or place separate feet at the true
  depth. Avoid a near-zero projection divisor on paths facing the camera.
  Keep the head, belly, costume and bag outlines rigid. Project the target
  for each foot into the drawing first, then bend the depth strip only
  where necessary. In an unrolled orthographic view a depth displacement
  toward the camera along the ground lowers the image. If already painted
  at the correct screen position, counter it with a vertical displacement
  of depth times tan(camera elevation). Do not apply the correction twice.
  Check the feet under rails and the whole silhouette in both slope directions.
- Use View.azimuth for continuous artwork. View.octant numbers the horizontal
  camera-relative headings from 0 toward the viewer, 2 right, 4 away, 6 left.
  Hysteresis holds the prior sector a little beyond each boundary. Retain
  the last world heading during an orbit at rest. Handle unknown direction
  explicitly. Pure overhead or rolled cameras need a different basis.
  Inspect near and far eyes, straps, letters, hands and leading foot during
  turns. A flipped texture can swap physical and handed details.

## Prove which pixels should win

1. Select witness points inside opaque areas on the head, torso and feet.
   View.sight(space, camera, witness, blocker_mask) returns a dictionary with
   clear, blocker, pixel and distance. An empty result is missing evidence.
   Use accurately matched blockers. An orthographic ray starts at its own
   screen position. A ray from the camera centre gives false occlusions.
2. Record rendered pixels independently. Compare the native frame with a
   paired pass hiding only one actor, leaving lighting, shadows, timing and
   the other actor unchanged. Probe an interior patch away from MSAA edges.
   Test full cover, partial cover, exit and one traversal with neither actor
   erased by a transparent corner of the other. Use art masks or a separate
   ID pass for thin or ambiguous patches. Ignore neither offscreen samples
   nor unexpected empty crops. Force a wrong depth test as a negative control.
   Include posts, flowers and trim in the visibility query if they can cover
   a witness. A separate ray-only layer made from the visible static mesh
   keeps decoration out of movement collisions. For a thin rail, project
   the centres of all nine pixels in a 3x3 patch onto the card plane. Compare
   the coverage pattern, since one central ray cannot classify a mixed edge.
   In a deterministic native pair first check for differences outside the
   actor bounds. Use exact RGB changes for similar colours if this check is
   clean. A large threshold can confuse an orange sleeve with orange wood.
   Keep a separate expectation for a second actor crossing the same pixels.
3. Exercise both sides of a column, the upper lip and underside of a bridge,
   overlapping actors, ascending and descending, eight travel directions,
   an orbit and an idle hold. Check visibility against height, screen scale,
   support ID, shadow offset and actual world position on the same tick.
   Repeat on a different layout and unit scale. Compare a real window with
   the separate recording as in [motion quality](motion-quality.md).
   Test contact with the shadow alone disabled in another pass. Verify
   directional shadows at the effective near and far camera distances. Keep
   the entire sprite clear of HUD panels during the orbit and zoom.
4. Profile support, camera, drawing and submission separately. Cache unit
   contours and coverage textures at drawing resolution. Precompute only
   camera samples that are independent of gameplay. Keep movement, facing,
   live support and centre rays on physics ticks. Run the larger patch probes
   on the actual comparison ticks in both window and capture modes. Keep
   the same artwork, lighting, antialiasing and pose rate during timing tests.
   Document any non-default launch conditions, including process priority.
   Keep failed runs and distinguish an observed result under those conditions
   from the default launch. Do not silently change the user's machine settings.
