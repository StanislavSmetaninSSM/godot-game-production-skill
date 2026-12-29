# Arm gestures and palm contact

For a drawn hand, continue with [2D acting details](2d-acting-details.md) to check individual fingers and the visible palm during contact.

Apply this to a visible reach, palm-up offer, wave, tool presentation or catch. Use the existing grip and collision checks for a loaded hand. A natural hinge can still put the wrong hand on screen or let a prop pass through the fingers.

## Establish the pose before adding detail

- Record anatomical left/right, camera direction and whether the art is mirrored. Compare front and oblique reference poses at rest, halfway up, contact and release. Mark the shoulder cap, elbow crease and point, wrist, knuckle line, thumb root and tip, palm normal and intended contact. Locate the thumb on the correct side for that hand and forearm rotation. Count the exposed fingers in each view.
- Trace the action from chest and shoulder to elbow, forearm, wrist and fingertips. Keep the upper arm and forearm as separate lengths. Decide where the elbow can travel and how the forearm turns the palm over. A whole bent sleeve rotating around the shoulder usually carries the wrist with it. If the elbow angle never changes when the task calls for a reach, draw another pose or add the missing joint. For a floating light, show the space between it and the fingers. For a solid object, test the intended contact surface and support load.
- In 2D place pivots inside the sleeve and under the cuff. Paint overlapping ends and let the folds compress at the inside of the elbow. Draw the hand in the needed view, with an uninterrupted wrist contour. Use a new drawing when foreshortening or visibility changes. Never fix a reversed palm by twisting a flat hand through the arm. For reusable vector pieces retain each joint's drawing and animate its transform. Measure pacing before and after changing the drawing path.
- In 3D use body-relative targets, a stable elbow pole and an independent wrist. Distribute roll down the forearm. Mechanical hinges need an axis and stops. Compare the knuckle direction, palm normal and actual fingertip mesh to the target. Watch for a flipped pole, reversed finger cull, shoulder separation and interpenetration from a second camera.
- Check slow approach, fast interruption, hold, handoff and recovery while the torso moves. Lead with attention, move the shoulder and elbow, then settle the hand. Inspect the final camera at normal speed and scrub the extremes. A single correct still is insufficient.

## Check the body behind the arm

Start with the shot at game scale. Hide the working arm. Can you tell which way the body faces and where the character is putting weight? Show the arm and hide the prop. Can you still read which shoulder supports the gesture? A front-facing torso with a reaching sleeve hinged at its outer edge can pass every elbow and wrist check.

1. Establish the target, feet or seat, pelvis, rib cage, both shoulders and gaze. Choose a comfortable reach or a weight transfer from reference. For a side reach across the body, draw the near and far sides from that camera before detailing fingers. Mark the breastbone, belt center, shoulder caps, neck insertion, ear and nose. Decide which arm is nearer. Switching arms changes the thumb, cuff, sleeve overlap and contact path. Preserve handedness if it matters to the action.
2. Block rest, anticipation, halfway, hold, release and recovery. Let attention lead when appropriate. Project the nearer shoulder forward and allow the other side to recede. Carry the neckline and collar with the chest. Let the hips and supporting foot take the load. Check that feet stay planted during the transfer. Avoid forcing a turn for a small wave, an already aligned character or an intentionally fixed pelvis.
3. For a 2D turn, draw the oblique view. Check side-panel widths, lapels, pocket, buckle, collar and which ear is visible together. Use separate poses for visibility changes and a rig with depth for smaller excursions. Translating or rolling a front drawing leaves both sides equally exposed. Inspect the far arm at both extremes. Ink through the wrist into the palm, move the thumb with the hand and relax the digits during recovery. In 3D inspect pelvis and clavicles with IK active and with a second camera.
4. Review a locked wide shot as well as the final framing. Watch at normal speed, then compare matching frames with the reference. Inspect the silhouette, support, gaze, occlusion and wrist seam independently. A tidy trajectory does not establish a believable pose.

### Measure a planned turn

Use this additional test for a reach that explicitly includes chest turn, pelvis participation, lateral weight shift and a return. Choose limits from the shot design. Log **actual** projected landmarks after rig evaluation in one common plane. For each consecutive frame from zero supply `frame`, `shoulders` and `hips` (each two XY points, ordered screen left to right at rest), `chest` (a point on the front center seam) and `belt` (the buckle or pelvis front). Stick to the same anatomical points. Never substitute the requested angle, a decorative swinging sash or foot positions for the measured rig. Use a locked view or counter the camera motion. Split before the projection reverses or a pair coincides.

```python
from gesture_quality import inspect_body_turn

result = inspect_body_turn(
    body_rows, count=960, reaches=[(54, 182, 232, 336), (392, 486, 512, 622)],
    direction=1, chest_min=.22, belt_min=.14, lead_min=.30, recovery=.09,
)
if not result["ok"]:
    raise ValueError(result["failures"])
```

Each interval gives the rest frame, first and last inclusive hold frames and recovered frame. Positive direction is toward the second point of each pair. For every hold frame compare with rest. Measure chest offset from the shoulder midpoint along the shoulder axis in shoulder widths, buckle offset from hip midpoint along the hip axis in hip widths and shoulder midpoint offset along the hip axis in hip widths. Check maximum absolute residual across these three channels at recovery. The report lists their signed minima in that order and the residual for each reach.

These are screen-space measurements for one composition. They do not measure physical angles, foot pressure or continuity during transitions. Check the timing and artwork separately. An unchanged body translated, rolled or uniformly scaled must fail the same contract, even with a valid hand track. Include a negative test using the resting pose throughout. For a seated, pre-turned or off-axis reach, choose relevant markers and a suitable contract instead of imposing this example.

## Check the pair before accepting either arm

A reaching hand can be correct while the other sleeve still comes from an older drawing. After changing one limb, bring both into the same review. Identify intentional asymmetry first, for example a single gauntlet. Preserve it.

1. Compare shoulder-to-elbow, elbow-to-wrist and wrist-to-knuckle lengths in the same rig space. Mark the sleeve hem, cuff edges and the start of exposed skin. Check hand breadth, finger taper, seams, fasteners, highlight direction and line weight. A shared skeleton alone leaves a mismatched painted cuff undetected.
2. For a matched costume, share the construction and size data. Keep distinct pose tracks, handed thumb overlap and finger curl. In 2D, check for a leftover one-piece sprite on the passive side after articulating the active arm. In 3D, check paired bind transforms, sleeve volumes, weights and material overrides. Do not stretch the far side to match a perspective projection.
3. Pull the two **runtime instances** into a diagnostic view. Use the same camera scale, neutral light and a common test pose with shoulders registered. Inspect sleeves side by side, including the gap from cuff to wrist. For identical drawings, compare the rendered sleeve regions after integer alignment. Require a visible painted area on each side. Exclude the intentionally different thumbs and fingers from that pixel check and inspect them visually. For different projections or bespoke designs compare landmarks and approved differences instead.
4. Restore normal light and occlusion. Review both limbs together at rest, halfway, maximum reach and release. Check that the far arm stays attached, moves independently and passes behind the body when appropriate. Check the near hand and the original contact again.
5. Run `inspect_gesture` separately on both final tracks with appropriate bend and wrist limits. Only assign contact windows to the hand that interacts. A resting arm can have a smaller range. Fail missing observations. In copies, shorten one forearm and change only a cuff or sleeve drawing. Confirm that the first change fails the joint check and the second fails the art comparison. Save both the registered pair and the normal shot.

## Measure the final rig

Use [gesture_quality.py](../scripts/gesture_quality.py) from Python with the skill scripts directory on the module path. Each row is a dictionary with consecutive integer frame from zero and same-dimensional point arrays for shoulder, elbow, wrist, knuckle and palm. Supply a normal vector and a target point on held frames. The normal is required throughout. Record the final transforms after IK, parenting and animation. Keep a continuous shot in one coordinate system. For 2D use the drawing plane before camera zoom. For 3D use world or common rig units, never projected pixel lengths. Split at intentional perspective reversals and inspect the transition visually.

```python
from gesture_quality import inspect_gesture

check = inspect_gesture(
    rows, count=960, lengths=(89, 91, 38), tolerance=0.03,
    bend=(38, 127), wrist_limit=33, holds=[(182, 232), (486, 512)],
    up=(0, -1), hover=(20, 22), lateral=1, palm_limit=16,
)
if not check["ok"]:
    raise ValueError(check["failures"])
```

The numbers above are a single stylized palm-up shot with downward-positive Y. Calibrate limits from the target poses before measuring. The three lengths end at the elbow, wrist and knuckle. Angles use degrees, with zero for a straight continuation. Holds include both endpoints. Height and lateral error use the supplied up vector. The first bad frame is reported per rule. A sudden reversal of the bend plane is flagged for review. Missing frames or invalid directions invalidate the measurement.

Compare the measured elbow range with the intended change. Inspect wrist and shoulder motion, skinning, silhouette, thumb placement, cloth, apparent volume and target clearance in pixels. The checker cannot judge anatomy from textures. A rigid arm can pass a length check. Corrupt one wrist direction, move the prop off the palm and remove an observation in copies of the log. Confirm the expected failures. Save the release pose, worst frames and at least one independent review.
