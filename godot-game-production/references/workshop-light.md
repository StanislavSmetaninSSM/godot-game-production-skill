# Check changing light, material response and shadow motion

Use for a lighting pass in an approved 2D or 3D scene. Preserve the visual
contract and existing asset sources. Follow [production assets](production-assets.md)
for surface art. Keep exposure, resolution, camera, colour transform, object pose
and test times repeatable. Save the exact renderer, hardware and project settings.

## Establish which objects a player must see

- List the exit, controllable figure and hazard or equivalents. Inspect the same
  gameplay frame in daylight, darkness and under a passing light. Mark the
  silhouette and its immediate background. Review at play size. Check the cue
  through the darkest point, flare and transition, including without labels.
  Colour contrast alone cannot identify a doorway or show a dangerous edge.
- Compare a closer material view at each setting. Keep albedo free of baked
  reflections. Check wood grain for seams and direction, cloth for broad folds,
  weave shimmer and stretch, and a damp metal surface for a moving, bounded
  reflection. Inspect the UV seam at native scale under raking light in every
  camera. Put the seam behind fixed samples. For rotating objects match the
  texture across the boundary and check a full revolution. Change only the roughness or coating for a dry control. Match
  geometry and light. Inspect highlight width, clipped area and reflected colour.
  A wet dielectric film over metal and a roughness change are different models.
- In 2D keep normal data separate from painted colour. Use CanvasTexture with
  PointLight2D or a canvas shader. Check a known convex feature with the lamp
  on both sides. Mirror the art horizontally and keep the lamp fixed. The
  world-facing slope must still brighten. If manually mirroring UVs, invert
  the tangent X component once. Avoid double correction if the transform
  already flips the basis. Test vertical orientation separately. Test an
  off-axis detail so a symmetric sprite cannot hide a missing mirror.
  Verify the PointLight2D layer range includes the CanvasLayer and check the
  item masks. Require a nonzero change across the sweep on each sprite.
  A pair of equally unlit objects can pass a symmetry check. In the tested
  Sprite2D.flip_h path the tangent already follows the art. Deliberately
  reverse X once more and verify that the wrong slope fails.
  Inspect LightOccluder2D masks, winding, the receiving layer and shadow gaps.
  Compare pixels on the visible caster itself with casting on and off. An
  occluder on the near face can blacken the beam even with perfect projection
  on the floor. Match the occluding edge to its far surface for that light
  direction, or separate the masks. Retest when the light passes behind it.

## Challenge a moving shadow

1. Separate light travel, camera travel and caster animation. Exercise both sweep
   directions and turnarounds, a stationary hold, close contact, corners, cascade
   boundaries and the actual camera. Bind the lamp mesh and light to the same
   transform. Include the first visible warm-up pose. See [moving trim](3d/terrain-route.md)
   for the matched head-relative test.
2. Fix a witness surface with a known edge. Capture consecutive frames at
   native resolution before encoding. Capture the same ticks again with only
   that object's casting disabled. The receiver, visible object, light, exposure,
   normal map, animation and camera must match. Check a lit patch outside
   the shadow and a protected patch inside the umbra. If the covered patch
   brightens like the open one, inspect gaps, thickness, bias, face orientation,
   shadow range and caster layers. Disabling shadows is a diagnostic control.
3. Measure separate failure modes. Check a local patch for boundary crawling,
   the entire patch for flashing and the actual travel for freezing. Subtract
   independently predicted motion before scoring jitter. Avoid temporal smoothing
   that simply trails a real contact. Inspect the worst ticks at normal speed
   and frame by frame. Repeat with a deliberately coarse shadow map, obstructed
   light or broken normal sign. A check that accepts the defect is incomplete.
4. Spend resolution on the affected frustum or positional atlas. Try split,
   spot cone and range before larger global maps. Tune filter and bias while
   confirming contact still meets the foot, hat or tool. Watch for acne, floating
   shadows, losing a thin caster, overlapping lights and noisy specular edges.
   Preserve the first failure and costs. Repeat native frame and physics checks
   on the final settings. See [window pacing](../scripts/window_pacing.py).
   A fixed-rate movie cannot establish live performance.

## Measuring an isolated band

[shadow_motion.py](../scripts/shadow_motion.py) requires Python and NumPy.
Import from the skill scripts directory. Use two registered stacks of display
luminance in 0–255 units, shaped frames × rows × columns. Measure a thin strip
with exactly one dark interval per row. Never include the object itself.
Project both edges from known geometry into the same crop in pixels (zero is
the first pixel centre). For a point light L and a thin rectangular occluder
at depth Z, intersect each ray from L through an edge with the sampled receiver
row, then project to screen. Include the extrema of both faces if thickness
matters. Use a separate row model or a thinner crop for oblique penumbrae.

```python
from shadow_motion import measure_strip
result = measure_strip(ticks=ticks, shadow=lit_with_cast, clear=lit_without_cast,
                       edges=predicted_edges)
if not result["stable"]:
    raise ValueError(result)
```

Minimums are 24 consecutive integer ticks, two rows, 16 columns and six pixels
of predicted travel. Keep a lit margin on both sides. Validate light, camera,
timestamps and the dimensions before the call. Check the full expected
shape and tick count for every separate crop before splitting into lighting
phases. A truncated last phase may still contain a valid-looking triplet. The helper uses row-relative
half-contrast crossings. It rejects missing, clipped, overlapping, underexposed
or stationary bands. It measures the distance of each edge residual from the
interpolation between adjacent ticks and reports absolute offset and whole-strip
brightness pulses separately. Include guard frames around endpoints of
interest because a centred difference cannot score the first or last frame.
A strip average can hide local flashes. Also track a small registered region
under a moving brim or bevel and inspect the worst local triplets. Default limits are diagnostic examples (95th
percentile 1 px, peak 1.8 px, offset 3 px, flash 12 display levels, contrast
0.12). Set limits for the actual scale before comparing variants. A rejected
capture supplies no passing score. A clean strip does not certify other shadows,
global exposure, receiver detail, a mirror operation or the rest of the game.
