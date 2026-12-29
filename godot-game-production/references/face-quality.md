# Facial geometry and expression

For drawn faces, require [paired comparisons against the original expressions](2d-face-reference.md) before accepting the result.

For drawn characters use [2D acting details](2d-acting-details.md) to check the eyelid paths and gaze within each head view.
Check [pupil visibility and gaze](2d-eye-readability.md) through changes of view, partial opening and closure. Separate each eye's visible pupil from the ring of iris color.

For spoken lines and cutoffs, combine these contour checks with [speech animation](speech-animation.md).

Use alongside [character art](character-art.md) when building or repairing a face. Keep a neutral view and the strongest approved expression at game scale. Mark what the audience should notice, where each feature attaches, which lines must join and when the far side should disappear. Preserve characteristic asymmetry, eye spacing, muzzle volume and resting expression.

## Choose the support for each feature

| Design | Construction and review |
| --- | --- |
| Painted 3D face | Evaluate eye, iris, catchlight and lid pigment on the same deformed head surface. Use stable UVs or local coordinates limited to the intended side and patch. Check seams, mirror orientation and projection through to the back. Clip the whole eye to one moving aperture. Draw one curved lid at closure. |
| Sculpted face | Fit the globe into the socket. Move the lids along its curvature, keep the tear line attached and check for penetrations at the extremes of gaze. Preserve intentional projection of the cornea. Check pigment against its intended support, which may include the globe. |
| Drawn rig or pixel art | Inspect the actual masks, pivots, layer order and authored turn drawings at native resolution. Keep deliberate holds, stepped substitutions and graphic breaks. Use the approved drawings to judge the transition. |

A painted eye can split into several strokes in profile when its layers sit at different depths. Recoloring the layers at closure leaves that separation intact. For a surface design, remove duplicate shells from the draw and retain any rig landmarks needed by animation. For intentional relief, examine signed distance to the deformed host and verify the projected overlap throughout the turn.

## Inspect the projection

1. Freeze one pose. Capture front, both profiles and intermediate angles in both directions. For a rounded muzzle, sweep through 30–60° on each side and sample more densely where the far eye disappears. Repeat with pitch and roll, a raised and lowered muzzle, open eyes, partial closure, full closure and reopening. Include the worst reported pose. Compare the same frames under gameplay lighting and in a close crop.
2. Register two diagnostic passes by pose ID, camera, resolution and sample positions. Render a support mask with facial graphics disabled, preserving the host and occluders. Render a separate ID mask for the visible feature with normal depth and clipping. Use consistent binary coverage rules at edges. Save both masks and the difference overlay. Inspect the final antialiased image too.
3. Count all visible feature pixels and the subset outside the support. For flush pigment require zero outside. Check each side and component separately, including highlights and closed lids. Pair occluded views with views where the feature should be visible. Check expected visibility in **each** view independently. A silhouette check alone misses a stray mark on the cheek, a vanished eye or a doubled lid within the head.
4. Trace the intended smile in the rendered image. Sample across its width along the expected curve and report the longest uncovered run in pixels. A connected mesh may disappear behind the muzzle in front view. For a continuous smile require coverage through the midpoint and both intended corners. Track the far corner through both turns and from below. Look for a detached hook, a clipped end or a whisker-like pair of arcs. Respect designed gaps.

## Opening and closing the mouth

Treat the closed smile as one expression state. Inventory every source of the line, including albedo, decals, geometry, shader strokes and the 2D drawing underneath a replacement mouth. Scrub with the aperture isolated. If a complete smile remains on the muzzle, remove it from the base art or bind its coverage to the expression. Preserve intentional facial markings.

- Give both lips shared corners and one opening control. A single deforming surface can relax the closed curve first and round the lower lip next. With separate drawings, replace the closed line as the first gap forms. Fading two intact outlines together can leave a second arc. Keep teeth and tongue inside the aperture. Check the join below the nose and the far corner against the actual curved surface throughout the transition.
- Capture the last closed frame, first separation, partial and full opening, then all intervening frames back to closure. Use head-relative front, oblique and grazing views in the target engine. Check the moving head in the game camera too. Compare the imported shape weights to the source by **mesh and shape name**. Adding mouth shapes must leave blink sampling on the eyelids.
- For a continuous dark mouth, scan multiple vertical strips between the midline and the fangs on both sides. Look for a light gap splitting the opening from a surviving smile. Exclude intentional highlights, teeth and occlusions. Fail a duplicated contour even when each arc is connected and inside the head. Inspect both corners and the silhouette separately. Keep a broken example as a negative control for the same views and sampling regions.

- At partial opening a straight interpolation between two positions on a curved muzzle can take a lip or the tongue inside the fur. Measure depth along the actual animated path, including combined shape weights. Fit the offending area to the surface and check for floating edges in profile. When the lips meet, tuck the interior behind the rims. A thin band of visible tongue or teeth can flicker under antialiasing.
- Choose strips where the design requires one uninterrupted visible interval in **every** frame. Include clear background at both ends. Register the mouth to the head before sampling. Build a binary mask from the final visible mouth or a matching feature ID pass, retaining any stray closed line. Filling holes, merging runs or masking out the old drawing can hide the defect. Inspect overlapping strokes visually even when no gap remains.

## Measure what moves

Follow the head with a frontal diagnostic camera. Record consecutive displayed pose IDs and visible aperture pixels for each eye, excluding the lid stroke. Normalize each side by its own fully open reference with matching projection. Investigate values outside [0, 1] before scoring. Keep raw counts. An occluded far eye is unsuitable for this measurement.

- Check every complete blink from rest through closure and back. Verify the iris retains its scale behind the moving boundary. Inspect the lid curve, pupils and highlights frame by frame. A valid area trace can still accompany a pinched iris or straight, angry-looking upper lid.
- Compare closing, closed and reopening durations, curves and intervals across events. Variable gaps can conceal a repeated identical motion. For natural acting, place changes around attention shifts and physical effort. Preserve quiet periods. Review winks, squints and deliberate snaps against their own beats.
- Track each required feature relative to the head. Examples include gaze offset within the eye, brow height, cheek lift and lip-corner curvature. Compare a glance toward an obstacle, the duck and recovery. Verify the order, direction and release of the movements in matched images. Hold the head still to isolate expression. Compare against frozen facial controls during a head turn. Check characteristic ear timing too.

## Score the observations

Import [face_quality.py](../scripts/face_quality.py) from the skill's `scripts` directory. The caller supplies the ordered observations and checks pose IDs against the capture manifest. Use ordinary Python integers and floats. Malformed inputs raise `ValueError`. Inspect `ok` and retain the diagnostics for each call.

```python
import face_quality as fq

contour = fq.inspect_contour(view_counts, count=len(planned_views))
mouth = fq.inspect_mouth(strips, count=planned_frames, columns=len(xs), height=y1-y0)
blinks = [fq.inspect_blink(window, max_step=.32) for window in bilateral_blinks]
acting = fq.inspect_expression(tracks, count=planned_frames, min_ranges=minimums)
```

- Each `view_counts` pair is `(visible_px, leaked_px)`. An empty signal across all views fails. Map the zero-based `first_bad` index to the view manifest and review the maximum leak.
- For `inspect_mouth`, use `[frame][column][pixel]` in manifest order, with **integer** 1 for visible mouth and 0 for background. For a binary NumPy mask of one frame, `mask[y0:y1, xs].T.astype(int).tolist()` gives ordered columns for a list of horizontal positions `xs`. Set count, columns and height from the capture plan. The minimum height is three pixels. A strip touching an endpoint counts as clipped, an empty one as missing and multiple interior runs as split. Each failing strip contributes once to `counts`. Map `first_bad` (frame index, column index, reason) and `bad_frames` back to the source. Both indices start at zero. This test cannot establish that the mouth actually opens. Compare the aperture and intended acting to the source.
- In the Sorrel study, two bands of 16 columns flagged 113 of 151 greeting frames and 120 of 171 walking frames before repair. The same samples flagged zero after repair. These counts describe two specific views. Calibrate each new character with a known broken and a known clean sequence.
- Each window holds `(left, right)` normalized areas. Both sides need intermediate poses in each direction and a shared closure. Defaults allow open endpoints ≥0.98, require closure at 0 and allow 0.01 reverse movement from the running extreme. Calibrate `open_min`, `closed_max` and `noise` against mask repeatability. Noise never increases the step allowance. For the 60 Hz Ember study the largest allowed adjacent change is 0.32 per eye. The previous left eye dropped from 12,755 to 3,686 pixels against an open area of 18,783, a change of 0.483 in one draw. Review the pair ending at each eye's zero-based `peak_frame`. Choose limits for the actual cadence and style.
- Each track row is a dictionary such as `{"frame": 0, "gaze_x": 0.04, "brow": 0.02}`. Supply consecutive frames from zero and a positive minimum excursion for each required channel in matching units. Set these from the intended poses and a stationary noise sample. Inspect `ranges` and the channels below threshold in `flat`. A spike or jitter can pass a range check. Confirm sustained poses, transitions and visible changes in the final material.

Retain the full sequence, event windows, worst pairs, baseline comparisons and normal-speed playback. Verify expected event counts and report any missing views or incomplete windows. Keep diagnostic capture separate from [real-time pacing](motion-quality.md#frame-pacing-in-godot). Match the pose sequence across both runs.
