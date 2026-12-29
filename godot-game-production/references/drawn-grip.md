# Drawn hands in 2D • reach and exchange

Use with [arm gestures](arm-gestures.md) and [prop transfer](prop-transfer.md). A hand tracking a socket can still look broken. Judge the final drawing first.

## Before separating the character

1. Commission or draw the whole character at rest, reaching and bearing the chosen object in the game view. Keep the face, shoulder widths, cloth, light, scale and camera consistent. Record left/right, near/far, palm/back and the visible thumb. A torso-only sheet cannot approve the arms. Retain the reference beside the capture.
2. Trace shoulder to elbow to wrist to the center of grip **in image space**. Mark which part is hidden. Invert the view and follow one arm at a time. An accurate depth rig can project into a hairpin at the wrist. Move the drawn elbow or shoulder, choose another view, foreshorten with a separate drawing or hide the correct part. Avoid constant elbow offsets. A projected angle diagnoses staging, not anatomical joint limits.
3. Build key drawings for rest, anticipation, reach, first contact, partial wrap, closed grip, load, release and recovery. Study a round knob separately from a vertical handle. Provide separate palm and back views. Mirroring the same drawing preserves the visible side of the hand. Where the action stays in one plane, fewer silhouettes can suffice after checking each phase. Draw in-betweens wherever the change of silhouette reads as a pop. Publish only the views actually used.

## Painting, rigging and load

- Construct the palm as one volume, an opposing thumb mass and grouped bent fingers with an asymmetric arc of knuckles. Vary lengths, negative spaces and curl. Avoid parallel bars and a repeated open star pose. Paint the wrist under the cuff. Match line width, material response, grain, hue and soft edges to the untouched torso. Keep characters distinguishable.
- Draw a continuous tapered sleeve with a clear rounded shoulder inside the armhole. Stretch cloth on the outer bend and compress it at the inner bend. Use separate painted tension states, an articulated strip or corrective drawings. Keep cuff width independent from arm length. Mask seams inside the cloth. An exposed pivot disc or a constant set of elbow scratches is a failed pose on a cloth character.
- Author gaze, weight and shoulder lead before the hand locks. Keep an idle partner relaxed until the approach. Drive the contact frame from object motion. Keep the roll of the hand compatible with the handle while the elbow moves. At release open fingers before withdrawing along a clear path.
- In Godot a wrist can parent multiple Sprite2D parts. Place the back portion behind the actual rail and the wrapping fingers in front, or use a purpose-drawn contact cel with a masked opening. Use a consistent drawing order. Never jump an entire wrist across the chest to reveal a hand. Inspect every layer boundary with and without the prop. Watch both sides of the grip at once during an exchange. Confirm the thumb, overlap and finger silhouettes in the final pixels. A convenient pivot or an input curl scalar is insufficient.

## Inspect the final pictured arm

- Place a small region inside the sleeve just before the wrist and another inside the glove just after it, following each segment's direction. Verify material or ID coverage in both patches and the actual boundary between them. Inspect the same joints at the edge of the vest, prop, desk and near sleeve. A visible palm floating over a vest with its entire forearm behind it fails even when every bone is continuous. Where occlusion is intended, record its layer and frame interval.
- Track differences between hand-centered patches on consecutive frames and inspect the largest changes, including the idle partner and recovery after delivery. After a drop-off, check the final resting place against the **occupied** shelf. Clear the handle and rim with the fingertips before going home. Check the drawing on both sides of every depth change. Vary the silhouette or finger timing if a swap flashes or leaves ghost fingers.
- Validate the final composite. During a full fade, record an additional pass with only the overlay disabled. Compare the pose traces and require identical images outside the transition. Report sampling limits. A color hit near a socket can come from a similarly colored object or another hand.

## Fast grips and releases

Compare three passes on the same ticks. Use the whole scene, the isolated glove registered at the wrist and the glove against the actual prop. Disable motion blur and frame interpolation for diagnosis. Play once at delivery speed and step the frames either side of each large change in the registered view.

1. Mark anticipation, first touch, hook, load, opening and clearance. Lock the gameplay frames. Assign part of the approach to opening the fingers, then allocate separate onsets and arcs to the digits. Keep the last knuckle moving through release until the fingertips clear the handle. Check cancelled reaches and a vanished prop. The support hand must relax as well.
2. Commission breakdowns showing the dorsal and palm views as well as any different grip such as a round knob. Inspect length, thumb opposition and which fingertips can be seen. Draw enough **distinct** intermediate contacts or use articulated fingers with painted pads, stable palm and covered seams. For a rig, keep the proximal, middle and distal links turning through depth. Preserve a rounded pad when projected length approaches zero. Use a separate two-link thumb and its mobile base. Avoid dissolving incompatible silhouettes, thresholding a crossfade, switching the entire hand at a contact marker or concealing a pop with blur.
3. Use the projected shaft axis in hand coordinates. Reveal fingertips around the outer tangent as they hook back over the metal. If a patch of leather appears in the middle of the bar before the edge is covered, inspect it as a potential disconnected fingertip. Maintain coverage below a moving mask to avoid dark seams. Inspect the opening and closing in both directions and under wrist roll.
4. Measure the rendered hand after posing. A smooth closure weight can still produce a single-frame switch. Check the largest jumps, local texture and occupied gaps even when the outline passes. Keep a baseline, freeze the limits before changing the rig and reject a static substitute.

### Registered silhouette test

Run `python scripts/hand_exposures.py exposures.json hands.rgba`. This complements the four-marker and layer test. It requires Python 3.10+ and no external packages. Exit 0 indicates pass, 1 a visual measurement violation, 2 invalid input.

```json
{"count":24,"width":112,"height":96,"hands":["near","far"],"max_change":0.12,
 "spans":[[3,14,0,0.07,6],[6,18,1,0.06,6]]}
```

- Capture one tightly packed RGBA8 buffer per consecutive tick, concatenated in order without headers. Each frame is one horizontal strip of transparent cells of `width` × `height` in the listed order. Hide scenery, prop and sleeve. Keep the real hand materials, timing and both grip layers. Reset only the transform of each wrist to the same position, scale and rotation within its cell on every tick. Leave a clear border. Confirm timing independently with numbered records since the raw file has no tick IDs.
- For alpha ≥128, the area of changed pixels divided by the area of the union must stay within `max_change` between consecutive frames. A clipped outline fails. Every hand needs at least one declared active span [first, last, hand index, minimum change between endpoint shapes, minimum number of moving intervals]. Use inclusive zero-based indices. A moving interval changes at least 0.003 of the union. Split out-and-back gestures at the apex. Calibrate fractions for the scale and poses. The example values are specific to a painted close-up.
- This metric misses interior details, color changes, incorrect grip depth and some disconnected fragments. Check the actual rendered overlap against the prop while stepping through every contact. Re-run real-time pacing in a separate visible window without capture or fixed time steps.

## Reusable check

Run `python scripts/drawn_grip.py plan.json trace.json`. Exit 0 means the numerical criteria passed, 1 means violations, 2 means invalid input. This is an additional test for a shot where both arm directions must read on screen. It does not judge the illustration, verify occluded pixels, or replace the separate authority, pacing and contact checks.

Example plan with arbitrary units at game scale. Calibrate limits first for the shot, draw style, sample rate and intended foreshortening.

```json
{"count":90,"hands":["back","palm"],"holds":[[36,59,0,"bar"],[39,55,1,"bar"]],"max_turn":75,"min_forearm":14,"max_step":18,"max_pair_step":0.55,"socket_tolerance":1.5}
```

Supply one row per exposure as a JSON array. A row has contiguous zero-based integer `tick` and `drawn` with one record per hand in plan order. A hold is [first, last, hand index, grip kind], inclusive. The following is one hand record.

```json
{"arm":[40,40,60,85,105,63,136,58],"art":"back","grip":"bar","layers":[5,6,7],"miss":0.2,"closed":1,"seated":true,"ink":0.2,"folds":0.72,"exposed":1}
```

- `arm` is four final XY pairs in one projected pixel space, beginning at the painted shoulder, elbow, wrist, then contact point on the hand. Include hidden markers when a layer occludes them. The angle is the unsigned turn from elbow → wrist to wrist → contact. Zero continues forward. Use this test only where the indicated directions must remain readable at all times. Extremely short projections need a separate staging test.
- `art` identifies the actual drawing family, `grip` the object type. `layers` gives actual back, prop, front stack positions after hierarchy. During a planned hold require strict order, measured socket `miss` within tolerance, `closed` ≥0.9 and `seated` true. Check contact on the intended surface independently of the transform origin.
- Use normalized weights [0,1] for finger closure `closed`, drawing progression `exposed`, garment compression `folds` and wrist overlap `ink`. Sample the displayed state after applying animation. Compare consecutive changes, including release. A deliberate held drawing may have a constant value. Pair with raster checks for an actual jump or detached cuff and compare both directions before acceptance.
- Record a known-bad case for the old wrist reversal, flattened layer order, missing row and one-frame drawing change. Inspect final painted poses at normal speed and at increased scale, also while stepping. Compare every recorded frame against the live telemetry and inspect critical joins manually. Measure live window cadence in separate equivalent sessions without capture. Do not infer animation quality from FPS or from a changing background.

Further study: [Preston Blair, Hands](https://eclass.aegean.gr/modules/document/file.php/511154/Animation%20Books/Animation%20by%20Preston%20Blair.pdf#page=17), [Michael Hampton on expressive hands](https://www.proko.com/course-lesson/how-to-draw-expressive-hands), [compression folds](https://www.proko.com/course-lesson/intro-to-compression-half-lock-folds), [Happy Harvest rig and hand swaps](https://learn.unity.com/article/how-to-animate-2d-characters).
