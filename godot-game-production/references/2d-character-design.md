# 2D-01 · Preserve the drawn character

Use before cutting a character into pieces, binding a rig or multiplying frames. Repeat on the assembled actor. Keep [character art](character-art.md), [production assets](production-assets.md) and [art review](art-review.md) in force. This check grants no design approval. A small stylised head, a large one and a deliberately distorted pose are all valid when the chosen design supports them.

## Establish the design before generating parts

1. Identify the approved full figure, the source for face detail, the intended bearing and the identity cues that must read at the smallest gameplay size. If still defining the look, follow the [visual contract](visual-contract.md) first. Record who owns each decision. A portrait rarely specifies leg length. A reference for a gesture may have a different build. Use it for the gesture only. Keep the original available through every revision.
2. Pick an upright stance and a contrasting action that stresses the silhouette. Name the support, direction of attention and outer contour of each. Trace the line of action from head through chest and pelvis to the weight-bearing foot. Locate the other foot, both shoulders, elbows and wrists under the clothes. Identify the spaces between limbs, coat opening and visible trouser length. Record facial spacing, relative values, ink weight and how light turns across fabric and skin. Distinguish permanent traits from pose, wind and lighting.
3. Before seeing candidates, write down the view, camera, floor, pixel height, the exact endpoints of each measurement, source values, uncertainty and allowed errors. Pick at least two independent body levels beyond the head when visible, such as belt centre and rolled cuff centre. Use stable alternatives for a masked, seated or nonhuman design. Explicitly record unresolved or hidden features. Never invent a location under clothing or count a missing view as a pass.
4. For image generation, supply the full figure and identify any secondary input by purpose. Ask for identical scale, baseline and costume, clear margins, complete extremities and the chosen rendering style. Request alpha for cutouts. Inspect the actual result including edges over contrasting scenery. Keep candidate, rejected revision and selected production art distinct. A request for equal size does not guarantee it.

## Compare before and after assembly

For more than one direction or a set of facial or hand studies, prepare [2D reference views](2d-reference-views.md). Preserve the hero drawing. Add comparable views for the visible parts instead of applying a front-only measurement to a back.

- Put the original, intact drawing and matching Godot capture side by side. First compare true play size. Then register the sole and crown with one uniform scale per **upright** figure, retaining aspect ratio. Overlay or switch guides at the chin and body levels. Retain both unmarked images and a marked comparison. Keep headwear, hair, shoe soles, floor and shadows consistently defined.
- Compare pose changes at one world scale. Keep the original scale when bending lowers the head. Check a near-rigid span such as crown to chin plus another independent feature such as the same buckle or ankle cuff. Account for perspective, tilt and foreshortening. A sudden head change without matching changes elsewhere warrants a redraw. Do not fit the bent figure back to standing height. If the view differs materially, get a comparable view or leave the measurement unresolved.
- Read both silhouettes without facial detail. Check apparent age and build, support, counterbalance, the near and far limbs, occlusions, hand size, contact and gaze. Look for a shortened thigh, disconnected boot, collapsed torso or rigid elbow. Compare each replaced piece to the original painting, including both sides, line thickness, light direction, texture and joint continuity. If a reach fails, inspect the [whole gesture](arm-gestures.md) starting at the feet.
- If the intact drawing has drifted, fix the drawing. If only the assembled version drifts, inspect crop, pivot, scale inheritance and parent transforms. If only small views fail, test value separation and simplify the smallest strokes. Avoid independently resizing body parts to make individual numbers pass. Recheck all protected cues after correction.
- Save the worst discrepancy, the corrected frame and an independent judgment at both close and minimum sizes. Separate still design, [movement](2d-body-motion.md) and real-time performance claims. Two held drawings, even with moving effects and 60 draws per second, establish only the inspected poses. Keep other gates open.

## Optional vertical measurement helper

For a comparable upright pair, save a JSON file such as the following. Coordinates increase downward in each image, in pixels. If the reference counts a hat, use its top in both images. Here the example tolerance for the relative error in height divided by head height is 10%. Each other level may move by 5% of figure height. Choose project-specific limits before comparison.

```json
{
  "reference": {"pose":"standing-right","top":10,"chin":110,"sole":710,"belt":250,"cuff":590},
  "sample": {"pose":"standing-right","top":20,"chin":70,"sole":370,"belt":140,"cuff":310},
  "ratio_tolerance": 0.10,
  "level_tolerance": 0.05
}
```

Run `python scripts/figure_2d.py stance.json` from the skill root. Supply identical pose labels and level names. The tool requires at least one extra level. It reports each normalised measurement and exits 0 within limits, 1 for drift, 2 for invalid input. Normalisation removes uniform scaling and translation. It cannot infer landmarks, detect mismatched photographs, check horizontal anatomy or judge artistic quality. Never use a standing ratio as the pass criterion for a lunge.
