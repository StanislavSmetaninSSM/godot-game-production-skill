# Paw clearance, continuous skin and a moving brush

Use on a 3D quadruped during blocking, after skinning, and again after engine import. Choose the checks that apply to the design. For repeated timing or weak follow-through also use [quadruped walking](../quadruped-walk.md). A tail-only correction can keep the original foot timing.

## Before committing to a rig

- Open the [concept and registered views](reference-views.md). Mark the ground, pad envelope, claw and heel extents, limb roots and pole directions, tail insertion, major sections and final curl. Separate bone locations from fur contours. Reserve a view of the inner legs and a rear oblique of the tail against empty space.
- Test each chain in isolation. A greeting with a convincing front paw can leave the hind paws weighted entirely to the body. Flex every wrist, knee, hock and foot, check left/right isolation, travel limits, sole contact, pads, toe seams, eyes, ears and expression targets. Check the same pose after export with the actual influence limit and modifiers. Preserve the source take.
- Set the intended gait, support frame, units, expected ticks, sample rate, required clearance and distortion limits before testing. Fit tolerances to the model's size and use. Keep collision geometry, surface samples and the final material view separate.

## Plan the whole stride

1. For a continuous four-beat walk, plan successive contacts, including a lead-in and exit beyond the observed interval. Preserve the species' sequence. Integrate the changing speed into distance. Centre each world footprint over its hold. Solve backward from the planted paw to the moving shoulder or hip with [anatomical poles and feasible lengths](../biomechanics.md). Roll around the contacting pad. Recompute the lowest surface point after rotation.
2. Vary reach, pickup, time to apex, wrist fold and toe opening within complete strides. Keep a continuous phase for chest, hips, gaze, ears and tail. Check lateral transfer on both sides against the actual support pattern. Test per-paw and combined timing with [gait_variation.py](../../scripts/gait_variation.py). A deliberate march or another gait needs its own baseline.
3. Track all six paw pairs **during swing as well as stance**, including the far side. Test pickup, crossover, landing and the frames between. Increase sampling or use swept geometry where adjacent poses could cross. Hold the camera still for a leg-only review, then replay at game scale and normal speed.
4. If a hind toe catches the same-side front heel, test earlier fore pickup, delayed hind pickup or different acceleration through the swing. Preserve the touchdown order and locked footprints first. If reach still conflicts, plan new unlocked footprints and solve the limb again. Recheck simultaneous support, roll, stride speed, balance and opposite-side clearance. Shortening paws, sinking them into the floor, hiding them behind fur or changing playback speed loses the evidence.

## Measure the deformed surface

Use [walk_surfaces.py](../../scripts/walk_surfaces.py) with NumPy in the analysis environment. The game needs no Python dependency. Capture post-animation samples in engine order, including motion from parents, root travel, IK and any procedural offsets. Prefer evaluated geometry. For linear skinning, apply morphs in bind space, then sum the weighted products of each current joint matrix and its corresponding inverse bind on the same vertex. Include the mesh transform once. Validate a sample against the evaluated mesh. A single rigid transform is appropriate only after checking the weights of every sampled point. Include separate toes and pads.

For the flat-floor screen, choose a common orthonormal frame with +Y up and ground at zero. Use the same axes for all four bounds. On moving or uneven ground compute contact and slide in each actual support frame separately. Never mix four local spaces when comparing paw distances. Record the actual first tick and expected count independently of the captured rows. In Python, put the skill's scripts directory on the import path.

```python
import numpy as np
from walk_surfaces import paw_clearance, peak_stretch, tail_sections

# Each cloud covers one complete lower paw, shape [frames, vertices, 3].
# For long takes accumulate the two extrema in chunks to bound memory.
boxes = {name: np.stack([cloud.min(axis=1), cloud.max(axis=1)], axis=1)
         for name, cloud in clouds.items()}
span = dict(first=start_tick, count=expected_frames)
feet = paw_clearance(ticks, boxes, **span, contact=floor_band,
                     max_sink=allowed_sink, min_gap=clearance, min_support=2)
tail = tail_sections(ticks, rest_rings, moving_rings, **span,
                     area_limits=(low_area, high_area), min_forward=advance_floor)
worst = peak_stretch(bind_xyz, posed_xyz, edge_indices)
```

| Observation | Meaning and decision |
| --- | --- |
| `feet["pairs"]` | The Euclidean gap between two axis-aligned boxes bounds surface separation from below. Inspect inclusive suspect spans and the closest tick of each named pair. Touching boxes are flagged even with zero margin. Confirm actual contact with the deformed triangles and containment or a validated finer proxy. Keep unresolved candidates open. |
| `support_min`, `floor_min`, `landings` | Support is derived from the lowest point in the inclusive floor band from −max_sink to contact. Compare transitions to planned contacts by anatomical ID. Initial holds are partial. Use [inspect_limb](../../scripts/biomechanics.py) to measure drift of persistent material anchors from the start of each hold. Test the full pad during roll and handoff. A low stray vertex alone cannot establish load-bearing contact. |
| `worst["edge"]`, `worst["ratio"]` | Supply matching XYZ vertices and integer edge pairs from the same topology. Compare each posed edge length to its own nonzero rest length. Retain the peak with tick and vertex IDs. Inspect its neighbours and adjacent frames under clay and final shading, including inner leg, belly and hip. Report sampled coverage. A high ratio on a tiny edge needs a scale check. |
| `tail["area_min"]`, `area_max`, `mid_area_min`, `mid_area_max`, `forward_min` | Each result gives a value and worst tick and ring. Midpoint results name the earlier ring of the pair. Forward also identifies the point and which end's normal exposed the fold. Review the posed sections, free contour and tip separately. |

Both `clear` flags concern only the supplied samples and thresholds. Missing frames, incomplete required geometry, uncertain vertex correspondence or missing views leave the relevant check unresolved. Validate sample membership before reducing vertices to bounds. Reject missing or masked observations before conversion or reduction can erase the gap.

### Repair a pulled seam

Locate the strained edge on the original mesh. Check for a hard height cutoff in the weights, crossed left/right influences near the centreline or a rigid decoration stretching a moving skin. Blend weights along connected surface edges. Protect rigid contacts and expression regions, keep the midline attached to the trunk, then prune to the export budget and normalise again. Recheck after import. Preserve the intended body volume and coat pattern. Use [joint perimeter checks](../biomechanics.md) for actual closure.

### Preserve a curled tip

Inspect the white or marked area in profile, rear, plan and a disconfirming oblique, both at rest and at peak bend to each side. Isolate the base mesh, individual locks and final shading. A horn, cap seam or floating tuft can remain even with perfect bone timing and section areas.

- For one continuous brush, carry successive loops along a curved centreline, turn each section gradually with the tangent, guide the coat UVs along the arc and taper the final curl. Blend neighbouring tail influences by distance along the strand. A curved tip near the back can pick up unintended body weights if bound by world height or proximity. Keep the visible root seated through the turn.
- Preserve intentional separate locks. Seat their bases in the coat, check free ends and contact with [layered fur](../character-art.md), and review their changing silhouette. Compare the repaired tip to the approved marking boundary and original volume.
- For the numerical check use ordered rest points [rings, points, 3] and posed points [frames, rings, points, 3]. Keep the same point IDs, winding and ring order from base to tip. Omit repeated seam vertices and a singular final pole. Inspect the pole visually. Register each curved ring so connecting edges advance consistently through both neighbouring ring planes in the bind shape.
- The tool compares polygon area-vector magnitudes to each ring's own bind area. It also checks the area midway along corresponding edges against the same construction at rest. A half-turn can pinch this middle section while the sampled end rings retain their full area. It projects each connecting edge onto both ring normals and compares each signed advance with the matching rest projection. A zero or reversed advance, collapsed section or local bulge warrants inspection. Inspect twist and self-intersection between sections on the actual triangulated skin. Midpoint sampling alone can miss folds elsewhere along an edge. For disconnected fur, non-tubular shapes or folded rest topology choose other evidence. Measure local bend delay separately with [assess_wave](../../scripts/gait_variation.py). Check silhouettes in still air through straight travel and changes of direction.

Finish with [clip transfer](animation.md) and [playback evidence](../motion-quality.md). Save matched before/after frames at the worst ticks and in motion. Include both the failures and their corrected measurements.
