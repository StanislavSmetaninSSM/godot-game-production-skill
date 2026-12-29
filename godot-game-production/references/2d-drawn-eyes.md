# Hand-drawn eyes for 2D characters

Use this for expressive drawn faces, close dialogue, repeated eye likeness failures, or a request for drawn blinks. Start with a face-only probe in a separate scene. Reuse the existing head, animation clock, camera and acting marks. Keep previous production files available. Use [face reference pairs](2d-face-reference.md), [visibility](2d-eye-readability.md) and [gaze during movement](2d-face-in-motion.md) together.

## Make the drawings

1. Freeze a model sheet and action poses. Mark which drawing defines the identity, gaze, angle and expression. Decide what is visible at the actual player size. A tiny character may need only a few readable changes.
2. Begin with an approved plate with clear eye sockets. If generating assets, use [the image adapter](image-generation.md) with the actual character sheet. Request two different eyes per row at the same angle, consistent spacing and scale, transparent margins, no surrounding face. Ask for open, surprised, descending, narrow, gently closed and smiling closed. Add more drawings where playback reveals a jump. Make a separate set for a new angle when the shape changes. A 3/4 sheet cannot establish the profile by itself.
3. For a moveable gaze, leave warm white inside each opening. Paint complete irises on a separate sheet with pupils, glints and colored rim. Keep the eyebrows separate. An alternative for a fixed gaze is a complete replacement drawing per pose. Check the alpha on actual skin, outline, eye spacing and mirroring. Remove duplicates, clipped strokes or stray ink before acceptance. Save the inputs, prompts and selected source assets.
4. Register separate near and far drawings in head coordinates. Record source rectangles and the placement anchors, including asymmetric lash tips. A uniform atlas grid may not match the painted positions. Check the distance between the corner and the bridge, the highest point of the upper lid and the bottom margin of the iris. Correct a consistently slanted registration against the head axes. Request another drawing if the silhouette or perspective is wrong.

## Animate in Godot

- Give the face one owner per feature. Hide any previous procedural eyes or baked lines. Attach the drawings to the same skull transform as the face. A separate brow may lift with anticipation. Keep it clear of the hair and the eyelid crease.
- Swap actual drawings at authored exposures. Move the upper lid first, keep the lower edge supported by the cheek and let the iris track its target underneath. Preserve the painted lash thickness. Closing in thought and squeezing the eyes with joy can require different drawings. Avoid crossfading two opaque lash lines. Never use a time-based squash of a single eye as a substitute for drawn inbetweens.
- Clip the entire iris including its glint to the interior of each eye. A shader may sample the white region of a clean sheet as a mask. Use a separate matte if skin, creases or highlights also enter the key. Check UV gutters, color space, transparent edges and the edge of the atlas at every scale. A closed cel must have no interior paint or iris. Occlusion behind the nose is separate from closure.
- Reuse textures and materials. For small sprites tune the optical weight of the printed core only if needed. Test actual pixel coverage during subpixel movement. A projected pupil can exist geometrically while its dark center disappears. Document differences across sizes, including partial closure.

## Evidence

Save the unchanged reference, previous version and candidate in the same framing. Compare both eyes at the original angle and after aligning the whole head. Review the full silhouette, lash taper, color, iris aspect and lower white gap separately. Use complete face views at native resolution. Check a held gaze through a head turn, lid changes, the reopening frame and release. Compare live playback at normal speed and frame by frame. One drawing can occupy several 60 Hz ticks. Report drawing count separately from presentation rate.

For a substitution trace run `python scripts/drawn_eyes_2d.py plan.json frames.json`. The plan is independent of the measured run. Use the printed opening of each named drawing on a common scale from 0 (closed) to 1 (widest). Choose the allowed step before retiming. Use null for planned occlusion only. Example of one half of a blink:

```json
{"ticks":3,"visible":{"near":[[0,2]],"far":[[0,2]]},"cels":{"open":1,"fall":0.5,"rest":0},"max_step":0.55,"check_open":0.9,"min_core":2,"keys":{"0":["open","open"],"2":["rest","rest"]}}
```

```json
[{"tick":0,"near":{"cel":"open","game":3,"close":20},"far":{"cel":"open","game":2,"close":12}},
 {"tick":1,"near":{"cel":"fall","game":1,"close":9},"far":{"cel":"fall","game":1,"close":5}},
 {"tick":2,"near":{"cel":"rest","game":0,"close":0},"far":{"cel":"rest","game":0,"close":0}}]
```

Use per-eye counts of dark core pixels in actual game and close captures. Calibrate the selector on known pixels and closed controls, excluding eyelashes, hair and dark iris rim. A visible trace must come from the chosen drawing in the renderer. Check all interior paint and gaze independently using `eye_readability_2d.py`. These scripts check measurements, not the truth of a label, the drawing's likeness or continuity of the entire face. Preserve failures and rerun after corrections. Exit codes are 0 for pass, 1 for measured problems and 2 for invalid data. Measure live frame intervals separately from readback, video and capture.

Drawing references include [Toon Boom's multilayer eye exercise](https://learn.toonboom.com/modules/using-multiple-layers1/topic/activity-1-creating-a-multi-layered-eye1), [character sheets](https://learn.toonboom.com/modules/character-design/topic/character-model-sheets) and [Miyuli's discussion of shape and volume](https://www.clipstudio.net/how-to-draw/archives/155631).

## Profile drawings and iris likeness

A pupil at the correct coordinate can still look wrong. Compare the visible iris and the eyelid opening separately. A skinny iris inside a good outline can give a startled look. A correct three-quarter drawing can still show too much white in profile.

1. Pin the turnaround and expression sheet. Choose one open pose on either side of the turn and matched frontal or three-quarter expressions with comparable gaze. Record the axes of the head, inner and outer canthi, crease, front edge of the profile lid, iris bounds, pupil center and glint. Use separate boxes for the near and far iris. Record uncertainty from small references. Measure the **visible** width and height in head axes after lid clipping. Do not compare the full painted disk with a partly covered iris.
2. Make a side-view set from the real profile. Include a relaxed and raised lid, descending lid, sliver and closed line where the action calls for them. Preserve the steeper front edge, orientation of the lashes, and distance from brow and nose. Check each side if the design is asymmetric. An oblique iris may need a dedicated narrow drawing and a separate pupil anchor. Register the anchor from the original pigment, even if it is offset from the center of the disk. Keep the painted glint on the intended side.
3. Choose drawings from head orientation and actual occlusion. Plan the handoff on both entry and return. A motivated blink can hide a substitution during a turn. For an open-eyed turn add intermediate angles wherever the socket, lash or iris would jump. Do not invent repeated blinks to hide missing angles. At a single-eye profile remove the entire far eye, including the brow and crease. Verify renderer state and inspect the pixels. Keep the target in the same world position when changing layers.
4. For each selected pose compare the reference, previous render and candidate. Align by head angle and scale. Inspect the unaligned face too. Compare iris aspect, visible white at the bridge and below the iris, glint, and the upper and lower boundaries. If measuring silhouette overlap with centered masks, check eye placement independently. Sample new colors in the actual render. Verify that the classifier includes the pupil inside an opening and excludes lashes, and recompute the previous result with the same method. A subpixel difference in a low-resolution drawing is weak evidence. Never average away one eye or expression.
5. Test at native scale through subpixel motion. When the core vanishes, adjust its optical weight at the affected scale first, while preserving the rim. Verify the drawing again at portrait resolution. Record any shift in gaze error and check the cast down to the hand and back. Review every phase in both directions, including the final open drawing. Keep timing runs independent of file capture.

### Angle check

Run `python scripts/eye_angles_2d.py plan.json trace.json` alongside the exposure and visibility checks. The following example covers the two directions of a turn in three sampled poses. For production use the entire sequence.

```json
{"ticks":3,"profile":[[0,0],[2,2]],"tolerance":0.05,"marks":{"0":{"near":[4,10]},"1":{"near":[8,10],"far":[6,10]}}}
```

```json
[{"tick":0,"sheet":"profile","near":[8,20],"far":null},
 {"tick":1,"sheet":"pair","near":[16,20],"far":[12,20]},
 {"tick":2,"sheet":"profile","near":null,"far":null}]
```

Use zero-based inclusive profile ranges, an absolute tolerance on width divided by height, and independent marks from at least one open drawing of each view. The script compares individual ratios at marks. Use the actual sampled eyelid set for `sheet`. A null measurement at an unmarked tick can represent a blink or an unmeasured eye. Always report visible far iris paint during profile, even away from marks. A missing measurement at a required mark fails. This check cannot prove an image is free of leftover layers or that the renderer label is correct. Inspect each transition, keep an independent visibility trace, and test one known wrong sheet as a negative control.

## Check the visible pigment through a held profile

For an open-eyed profile, keep the original turnaround as the likeness target. A new pigment texture supplies paint. It does not redefine the size, gaze or colour of the character's eye.

1. Align skull landmarks and remove camera translation, roll and scale. Compare the same gaze, side and expression. Trace a horizontal band through the pupil clear of lashes and highlights. Record the left and right ends of the visible iris, its height, the horizontal pupil centre and the strip of exposed white between the iris and the nasal edge of the opening. Check whether the coloured crescent lies on the correct side of the pupil. A matching width-to-height ratio can hide a misplaced pupil or the wrong white gap.
2. Register both eyelid margins and the two corners to their own profile drawing. Give the iris one moving centre and clip its pigment, pupil and glint to the current aperture. The painted disk, pupil and reflection can have different projected centres and foreshortening. Preserve the grain or reflections in the original style. Inspect the closing and opening sides of the angle change with both eyes open. Keep previous ink out of the whole area swept by the eye, including the old lower lid. Feather on bare skin. Inspect the temple, eyebrow, cheek and edge of the fringe for copied paint and doubled lines.
3. At the smallest game size count dark core pixels inside the visible iris in every rendered frame. Exclude lash ink and the iris rim. If only a few pixels span the iris, transfer the registered high-resolution interior to the matching game frame before counting. Eroding a rounded native mask again can erase a real pupil. Check the raw pixels on both takes. A core can disappear only on some subpixel positions of a held profile. When necessary, adjust the optical weight of the pupil at that display scale. Recheck the visible crescent, glint and gaze at both sizes.
4. Save the old take as a negative control. Run `python scripts/profile_iris_2d.py plan.json trace.json` separately for each character and facing. Use it alongside the angle and open-turn checks. Choose thresholds before accepting the new take. Keep the same band, colour rules and units for the drawing and both renders. Review actual crops at the worst frames and at normal speed. Keep the original angle and both directions of travel in the sequence.

Example of an inclusive hold in a five-tick test. Positions are horizontal in local drawing units. Height, gap and positive width use the same units. Use the same definition of height in every image, including any trimming of antialiasing. Native counts are actual game pixels.

```json
{"ticks":5,"hold":[1,3],"reference":{"left":22,"right":38,"height":40,"pupil":27,"gap":1},"limits":{"left":2,"right":2,"height":3,"pupil":2,"gap":1,"width":2},"max_step":5,"min_native":3}
```

```json
[{"tick":0,"native":9,"pupil":30},{"tick":1,"native":8,"pupil":27,"left":22,"right":38,"height":40,"gap":1},{"tick":2,"native":7,"pupil":27,"left":22,"right":38,"height":40,"gap":1},{"tick":3,"native":8,"pupil":27,"left":22,"right":38,"height":40,"gap":1},{"tick":4,"native":9,"pupil":31}]
```

The checker tests every held exposure separately and limits horizontal pupil travel on every adjacent pair. It expects a visible near pupil throughout. It cannot validate the masks, vertical gaze, ink, palette or real-time performance. Keep those checks independent.

## Keep glints, lash tips and paper grain in motion

A passing iris outline can still leave a clipped reflection, a heavy lid or a flat patch of eye white. Take one crop for each source of error at the target angle. Include the tip and the space between individual lashes. For a matte eye sample only the paper inside the white, clear of the lid, iris, shadow and background. Check the coloured print separately.

- Mark the entire catchlight on the drawing. It can cross the border between iris and white. Clip its footprint to the lid opening. Keep one main reflection, retain any tiny secondary marks and remove the old glint from the moving paint. Do not add a reflection to a matte design. Where the lid and iris travel at different speeds, locate the reflection from the moving iris before applying the lid mask. Compare enlarged frames midway through the handoff in both directions. A clean held profile can hide a second faint edge during the turn.
- Use corresponding points on the lid arcs. Preserve the gaps in the strokes, especially where the lower lash meets a light facet of the iris. Separate brow and fringe movement from the registration of thin marks. Match the sampling footprint to the display size so the close view retains individual strokes and the native view stays stable.
- Anchor paper fibres to the moving drawing. Sample a generated material in lid coordinates with mipmaps. Match the local tone, then the strength of the grain. Watch for sliding, flicker and a bright seam on the pupil. Never regenerate noise per frame.
- Inspect entry, hold and exit in both directions, at close and native size. Register the reference at the actual screen sample centres using the recorded pose and scale. Use the same masks and thresholds on the previous take and candidate. Inspect the worst frames, neighbouring frames and playback at 1×.

### Comparing a held detail

Use `scripts/eye_finish_2d.py` alongside the iris check. Import `compare(reference, observed)` from it for each zone on each held tick. Supply equally sized, aligned rectangular lists of scalar samples from 0 to 1, at least two rows and two columns. For ink or glints use soft coverage (1 means a mark) and for grain use brightness in the same colour space. Exclude unrelated highlights. The reference must contain variation.

- `loss` is total absolute coverage difference divided by reference coverage. A shifted or missing tip contributes to this error. It is not a percentage of artistic likeness.
- `tone` is the absolute difference in mean sample value.
- `contrast` is the ratio of the root sums of squared horizontal and vertical neighbour differences. A value near 1 indicates similar local contrast. Phase, direction and temporal stability still require visual checks.

Example of an inclusive two-frame plan and the measurements used by `python scripts/eye_finish_2d.py plan.json trace.json`. Choose zones and tolerances for the actual artwork before evaluating the candidate. Record one measurement per zone on every held frame and keep both the numeric trace and the renders.

```json
{"hold":[12,13],"limits":{"tips":{"loss":0.18},"stock":{"tone":0.02,"contrast":[0.7,1.3]}}}
```

```json
[{"tick":12,"tips":{"loss":0.09},"stock":{"tone":0.004,"contrast":0.93}},{"tick":13,"tips":{"loss":0.11},"stock":{"tone":0.006,"contrast":1.04}}]
```

The command validates precomputed measurements. It cannot establish that crops came from the right images. Save the source of the masks and the registration code. Never use the printed texture as a new likeness target.

## Turning with fully open eyes

Set independent inclusive windows for the outward and return turns, including held endpoints. Keep the target, camera path, head pivot, expression beats and action timing fixed for comparisons. Record an open value of 1 for each lid even while the nose hides an eye. Keep blinks and smiles at their own acting marks outside the test.

1. Place the approved profile and three-quarter face side by side. Generate or draw the missing angles as paired upper and lower lids with clear margins. Match the character's canthi, taper and visible whites. Keep iris paint, catchlight and brow anchors separate. Check each new drawing on the whole head. An open lid may change shape with angle or emotion.
2. Rotate the sockets along the skull. Anchor the mouth, ear, nose, hat and bangs to their own depths. Inspect the silhouette and the far hair emerging behind the cheek whenever a drawing changes. Preview both sides of every cut. A stable pupil can coexist with a jumping hairline.
3. Use the nasal bridge to cover one complete far eye assembly including crease and brow. Reveal a sliver of the outer lid, then iris and pupil as the viewing angle allows. Avoid floating lash dots, a vertical white stripe, a second eyebrow in profile or a suddenly complete iris. Test the reverse path independently. Only require a readable far pupil once enough of the opening is visible. Do not substitute an extra blink or dissolve two pupils together.
4. Save the full unfiltered track and the final pixels at game size and close range. Use the paired gaze check on unobstructed sockets. Include **all** partial views in the turn check. Compare a previous or intentionally defective take as a negative control. Inspect both directions at normal speed, then step through the full face and native frame. Verify frame pacing separately in a real window.

Run `python scripts/open_turn_2d.py plan.json trace.json`. Set limits before capture from the approved style, sampling rate and measured scale. Example for one 60 Hz scene with two 32-interval turns

```json
{"ticks":443,"turns":[[45,77,"reveal"],[351,383,"hide"]],"min_height":5.55,"max_step":0.235,"max_drift":0.095,"max_travel":1.25,"min_core":2,"min_partials":5}
```

Supply a JSON list with one item per tick inside the windows, ordered by tick, with no omitted samples. Example of one item

```json
{"tick":45,"lids":[1,1],"center":[30.2,12.0],"height":7.8,"near_core":75,"far_core":0,"far_area":0}
```

Use measured near pupil center and visible opening height in head-local units, after removing translation, roll and zoom. Count pupil cores and visible far aperture pixels (white, iris and pupil together) in a fixed close view. Probe the hidden side even when the layer is off. Check the color mask against outlines and skin. A missing near pupil fails even if its center has a fallback position. Normalize far area to the fully visible end of each turn. The checker orders both passes from hidden to visible, counts intermediate samples between 8% and 92%, requires far pigment from 90% and limits positive jumps, backward drift and near pupil travel per tick. It cannot identify stray lashes or verify gaze by itself. Check native pupil coverage, iris shape at reference marks, brow and facial continuity separately.
