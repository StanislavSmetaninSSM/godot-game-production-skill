# Match animated faces to their original drawings

For a new or revised drawn face, **direct comparison with the approved artwork is required before accepting the performance**. Repeat after changing the art, rig, material, camera scale or expression. A previous game render helps check for regressions. It cannot replace the original drawing. If the source or a required view is unavailable, record the gap and leave likeness unverified.

## Before drawing

1. Identify the approved portrait for character identity, expression sheet for acting and pose sheet for foreshortening. Record the exact files, panels and priority where they differ. Save separate immutable copies or hashes. Keep the previous build. When the sheets disagree, choose the one relevant to the view and record the reason.
2. Choose game ticks for calm and strongest expressions, transitions, profile, first and last appearance of the far eye, and extreme gaze. Include a failure from a previous version when one exists. Record the action, eye target and any intentional tilt, occlusion or asymmetry. Plan both cameras.
3. Freeze a stable unit such as chin to crown or chin to the top of a fitted hat. Use head axes and the same definition in both views. Measure the distance between socket centers, individual eye widths and heights, iris diameter, brow distance and mouth width as appropriate. Record absolute pixel uncertainty and a limit for each normalized difference. Select limits from the design and expected measurement error before editing. Keep the actor's original aspect ratio.

## Author and review

For layered drawing, use the [image adapter](image-generation.md) with the approved portrait to prepare a clean head plate. Carry its hair part, cheek shape, skin marks, ear placement, costume accents and palette through the turn. Keep one moving owner per feature. Rebuild the eyelid and lip shapes from the actual acting drawings. Check lash taper, brow arch, visible whites, iris shape and saturation, highlight size, lip color, tongue and corner asymmetry. Check that the jaw joins the neck and that no extra mouth, lashes or cut lines are left behind.

Make a comparison board for each required expression. Put the **original first**, followed by the same pose rendered in the engine at matched head size. Show the final game frame at its native scale as well. Match size with a single uniform scale. Avoid stretching, independently resizing features or concealing evidence with labels. Use source pixels and game captures, never a newly generated likeness as evidence of the render. Label the exact tick and player counter where these differ.

Inspect the pairs visually, then play the transitions in both directions. Would a relaxed smile read as surprise? Are the eyes glassy even when both pupils pass? Does a turn change the character's age, hair color or jaw? Reject an expressive or identity mismatch even with perfect measurements. Correct the responsible layer, recapture both scales and repeat the comparison. Recheck [pupil visibility](2d-eye-readability.md), [acting](2d-acting-details.md), contact, controls and live pacing separately. Keep misses in the record.

## When drawing or revising eyes

When using illustrated replacements or when repeated procedural corrections drift from the model, follow [hand-drawn eyes](2d-drawn-eyes.md). Validate actual cel changes and the printed iris at both sizes.

For a walk, nod or target interaction, use [faces during a platformer walk](2d-face-in-motion.md). Measure the head again in the projected pose, including after a chin tuck. Check the far pupil against its own iris and record any optical compensation at the smaller scale.

1. Pick a relaxed pose and a contrasting one with the eyes open. Include the pose the viewer rejected. Put the original, previous render and candidate in that order. Register the whole head to the same tilt and size before cropping both eyes together. Keep the unrotated captures alongside. A change in head pitch or gaze can explain part of a difference. Name that difference and add a matching pose if it conceals the feature under review.
2. Trace each opening separately on the original. Mark the inner and outer corners, highest point of the upper lid, lowest point of the lower lid, the angle leaving each corner and where the lash thickens and turns. Compare sections at the same fractions of the width in head axes. Examine the white on each side of the iris, the extent covered by the upper lid, the pupil width relative to iris width and the direction of the catchlight. Compare the same features on the rendered contours. Use separate landmarks for a foreshortened eye.
3. For a shape regression, freeze at least two diagnostic lengths or ratios before the fix, with tolerance for rasterization. State the denominator and which edges are visible. Save the old failure. If a wrong pose still passes, record the visual rejection and the unmeasured difference. A smile can have the correct eye spacing and iris diameter while both corners end in points. A wide pupil can hide the colored ring.
4. Require a visual decision for each expression. Compare the whole face at normal viewing size after the close-up. Scrub into closure, out of the blink and across drawing changes. Record residual differences in the actual renders. A viewer rejection invalidates the earlier approval for that pose. Keep likeness pending when the source is ambiguous.

## Check the complete eye shape

On a shape complaint, keep separate upper and lower contours for each eye and each contrasting expression. Trace enough points to reproduce curvature at the corners and the flatter stretches. Interpolate the drawings through the performance with the gaze and lid closure on independent controls. Stretching a single arc often moves the inner corner or rounds off the lower edge. Check the attachment and pressure of each lash as the lid closes.

Compare the entire opening inside the lids with the drawing. Include the white, iris, pupil and glint. Exclude the lash, brow and skin. Inspect an overlay of the boundary on the source and on the captured frame. Check that antialiasing has left no holes along the iris. If segmentation is unreliable, annotate the capture by hand. Apply the same procedure to the old and new frames.

At matched head size, report the missing and excess area per eye and expression. An optional overlap score is the area of the intersection divided by the area of the union. For a shape-only score, allow translation to a common centroid. Keep the original head registration for the placement check. Do not independently stretch or rotate eyes to improve overlap. Pick a tolerance from the art and pixel uncertainty. A high score can hide a misplaced corner, a tilted iris or the wrong expression. Show the aligned eyes, the unaltered whole face and the live size before making a visual decision.

Examine the iris separately. Matching the opening can still leave an unintended strip of white below the iris. Compare the visible width, height and contact with each lid at matched gaze. If a drawing calls for a longer or narrower iris, keep its pupil aimed at the target and use the new projected diameter when checking pupil proportions. Check neighboring frames for sliding and clipping.

When small and large sizes need different pupil weights, check the first and last visible sliver of each blink frame by frame. Fade in the optical correction as the eye opens if applying it at full strength changes the reveal.

## Check paired evidence

Run `python scripts/face_reference_2d.py reference.json observations.json`. This local helper validates a comparison record. The reviewer must open the images, measure the landmarks and make the visual decision. It does not infer likeness, verify the depicted pose or authenticate the renderer. Save the report alongside the board. Use the capture hashes to detect subsequent replacements.

The plan maps each required pose name to an original file, its SHA-256 digest, zero-based tick, scale in source pixels and named lengths. Each pair gives a source length in pixels and maximum absolute difference as a fraction of the chosen unit. Example values apply only to this drawing. Replace the digest and paths with your own.

```json
{"smile":{"source":"model.png","sha256":"<original file SHA-256>","tick":146,
 "scale":319,"cues":{"spacing":[81,0.024],"iris":[19,0.014],"mouth":[46,0.028]}}}
```

Supply the same pose names and cue names. Observed lengths and scale are measured in the unscaled portrait capture. The game frame is a separate visual check. All paths resolve relative to the plan file. A capture pair belongs to a single tick, even when compared to multiple originals. Represent an intentionally identical hold once and verify its duration with the motion checks.

```json
{"smile":{"portrait":"close/0146.png","game":"play/0146.png","tick":146,
 "scale":255,"cues":{"spacing":63,"iris":16,"mouth":36},
 "review":"match","note":"Soft mouth corners and a muted iris remain visible in motion at both sizes."}}
```

Use `revise` for a visible discrepancy and name the affected features. Missing evidence, substituted references, empty notes, duplicate pair files and inconsistent measurements are invalid. Exit status 0 means the submitted record passed, 1 identifies discrepancies and 2 rejects invalid input. This check confers no separate approval or release authority.
