# 2D eyes in motion

Always [compare the animated face with the original artwork](2d-face-reference.md) before acceptance. Check the aligned eyelid contours at rest and in expression. Visible pupils can still be too large, too bright or too close together.

Draw the two lids from their separate landmarks. Preserve the outside turn of the lash and the interrupted lower line where the drawing uses one. When drawing procedurally, measure the thickness across the stroke so the line can follow a steep corner. Check tapered strokes for folds as the lids meet. Keep a single closed curve shared by both lids at full closure. If a smaller pupil disappears at gameplay scale, inspect the source aspect ratio, highlight coverage and sampling before enlarging it. Recheck the portrait after every change.

Use with [acting details](2d-acting-details.md) when a character blinks, tracks an object, turns or changes drawing. A passing lid trace can hide a missing pupil. Look for the failure in the final gameplay image before adjusting the timing.

## Draw the turn

1. Keep the approved painted face and size on screen as controls. Align skull, ear, brow, nose and chin across the head views. Plot the center and horizontal and vertical radii of each socket relative to the same head anchor. Register the new drawing to that anchor. Ease the two centers between views even where the head drawing changes in one frame. Check both directions.
2. Mark visible intervals from the turnaround and occluding contour before evaluating the animation. In three-quarter views, foreshorten the far eye mainly in width. Derive the opening from the acting pose and cheek lift. Scaling both axes by the apparent width can turn the far eye into a slit. In profile allow the nose to hide it. Review first and last partial visibility, including through a blink.
3. For painted art use the [image adapter](image-generation.md) with the approved reference. Keep a clean face plate. Register the actual center of each painted iris, the upper lash stroke and the brow. Remove duplicate marks. Check color, taper and line weight against the reference at gameplay scale. Follow the moving upper lid with the lash stroke. Keep a single closed contour. Clip white, iris, pupil and glints together, with stable iris size through a blink.
4. Project the target into the same view as the head. Undo the head transform. For each eye take the bearing from its own socket, soften acquisition and release, limit travel along that bearing and move the lids with the gaze. Independent axis saturation changes the angle. Adjust the travel envelope and opening until the **pupil** survives the extremes. Preserve acting beats and the original camera.
5. Review neighboring frames through both turns, gaze reversals, landing, release, first reopening and the strongest smile. Compare the approved art with the moving face. Check for sliding outlines, texture seams, stray highlights and mismatched gaze. Preserve the rest of the pose, contact and timing tests.

## Measure the delivered frames

For walking, include [neutral stride and target checks](2d-face-in-motion.md). Separate head travel from pupil travel within the socket. Check both a close portrait and the native gameplay camera through subpixel positions. Keep the original visibility threshold when adding a small-size drawing.

Capture every tick in Godot at the smallest supported gameplay size and a registered portrait at identical times. Keep a separate live run for [frame pacing](motion-quality.md). Use the actual clamped camera. A camera zoom or compressed video can change apparent coverage.

- Freeze visibility, acting windows and tolerances independently. Register each eye separately. Log the aperture from the rendered contour or the applied draw path. Measure spacing in head coordinates at gameplay scale, including adjacent closed frames and switches of head art.
- Count pixels of the pupil core in the final gameplay render. Calibrate against known pupil, lash, hair and shadow samples. Keep glints and the iris ring out of that count. Use a material ID or paired removal pass when colors overlap. Include both views when looking for stray eye paint on a closed lid. Check the edges of each region against the full frame.
- Measure the direction from the neutral pupil pivot to the visible core centroid in the portrait, transformed back to head axes. Compare with the projected target vector at the authored lead or delay. Exclude deliberate holds and acquisition from the tracking window. A zero offset during directional tracking fails.
- Check the strength of the gaze as well as the angle. A tiny movement along the correct ray can still look straight ahead. Mark neutral pivots from the design, record any calibration shared with the rig and inspect the amount of iris covered by the lower lid. At hand contact and on reopening, show the whole face and the target together. Compare the exposed white and apparent fixation to the key drawing. Recheck core visibility when increasing travel.
- Inspect partial opening and closure separately with `detail_motion_2d.py` and a frame strip. A single weak draw in an open interval matters. First reproduce the defect on the old render and retain the measurements alongside the corrected run. Review in real time as well.

## Portable check

Run `python scripts/eye_readability_2d.py plan.json draws.json`. Supply measurements, not image paths. This check covers a shot with a visible pair, profile intervals and directional tracking. Use the applicable manual checks for a profile-only shot, fixed neutral gaze or stylized winks. Do not invent a second eye or a tracking target.

```json
{"ticks":443,"near":[[0,442]],"far":[[58,371]],"tracking":[[44,366]],
 "open_level":0.9,"min_pixels":2,"min_height_ratio":0.7,
 "max_spacing_step":2,"max_error_deg":20}
```

These are example settings for one 1280 × 720 scene. Set thresholds per design, resolution and camera. The ranges are sorted, inclusive and disjoint within each channel. Supply the full zero-based array of draws. One profile row looks like this.

```json
{"tick":0,"near":{"center":[28.55,12.65],"lid":1,"height":9.38,
 "pixels":14,"ink":360,"target":[90,-15],"offset":[1.1,-0.16]},"far":null}
```

- Use the same fields for each visible eye and explicit `null` only for planned occlusion. Keep the socket during a blink. Use consistent near and far labels within the shot. Split at any change of anatomical correspondence.
- `center` and `height` are the socket center and maximum lid separation in head-local game pixels. `lid` goes from zero at full closure to one at rest. `pixels` counts the pupil in the game view. `ink` counts interior eye paint including the pupil and excluding the lid. Any residue at full closure fails.
- At or above `open_level` each visible eye needs enough pupil pixels. Compare the smaller and larger openings as a ratio when both are open. Check absolute changes in center distance on every consecutive pair of two-eye draws.
- During tracking supply `target` and `offset` as two-component vectors in the same axes. Each expected eye needs open evidence in each tracking window it overlaps. Keep at least one open pair per far-eye interval and consecutive paired draws for spacing. Check the expected number of open draws and preserved lid tracks separately.
- Exit codes are 0 for a pass, 1 for a measured failure and 2 for rejected input. The report identifies offending ticks. Inspect these and their neighbors. This checker cannot certify character likeness, select a pigment or detect false visibility labels on its own.
