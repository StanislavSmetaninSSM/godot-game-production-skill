# 2D-03 · Draw the action before rigging

For the next pass, carry these decisions and event ticks into [breakdowns and continuous motion](2d-breakdowns.md). Mark where each trailing heel and toe leave the floor.

Use the [agreed character](2d-character-design.md) and the relevant [working views](2d-reference-views.md). Keep the [visual contract](visual-contract.md) and [production asset](production-assets.md) rules. Preserve earlier files. A new direction or redesign follows the project's approval process. A **key pose** describes a meaningful change in the actor. An **exposure** schedules a drawing for one or more render ticks. The same drawing can return later.

## Stage one action

1. Write what a viewer should understand without sound or captions. Set direction, the camera, ground, travel, object path and the instant of each decision. Give each beat a verb, a visible change and a duration. Plan the approach, consequence and recovery. Allow different holds for a passing foot, a discovery and a reaction.
2. Keep a simple exposure list in story order. Record drawing ID, source revision and cell, ticks, planted side and ground mark, gaze, near shoulder, acting hand, any hidden limb and the intended prop contact. State the units, measurement points and allowed errors **before** checking the render. Name the anatomical side independently of the screen direction. Mark an uncertain side for review.
3. For a walk into a gesture, show opposing arm and leg swings, contact, compression and a passing foot. Let the eyes find the target, brake over the planted foot, turn the rib cage over the pelvis and transfer weight before extending the arm. Show hand preparation, arrival, load, release and a step out. A turn may need its own [breakdowns](2d-turns-and-hair.md). Choose the beats the action actually requires.
4. Use the [image adapter](image-generation.md) when drawing with a generator. Start with the strongest poses. Give each small batch the same full-body master, the relevant view, the accepted neighbour and the intended change. Request consistent perspective, lighting and costume, entire figures with clear margins and separate cells. Keep raw sheets and prompts. Record the boundaries of each approved drawing. Check that a boot or long scarf never enters another crop.

## Inspect each cut both ways

- Hide props, effects, accessories where possible, labels and camera motion. Read an opaque flat silhouette on one common baseline at play size and at the smallest target size. Retain the in-scene strip too. A recentred contact sheet can conceal sliding. Check the first and last drawings of each hold and the cut between them.
- Trace both arms from shoulder to cuff to palm through the adjacent drawings. Check thumb side, shoulder depth, forearm length, negative space, how the far hand disappears and where it returns. A palm on the same side of the screen can belong to the other arm. Reject a second near sleeve, an unexplained side swap, broken joint or hand floating outside the sleeve. Redraw the affected group and compare both neighbours again.
- Compare cap or skull width, face angle, torso length, belt, coat edges, knees, cuffs and sole width against the corresponding view. Preserve uniform scale. A crouch should lower the head. Fitting each drawing to the same bounding height erases this change. Do not repair a weak pose by stretching the actor or waving the scarf.
- Place the actor by the actual load-bearing point. Measure the rendered sole against the floor across cuts as well as within each hold. Give a heel roll, pivot or new plant an explicit handover. Track the second contact separately in sustained double support. A planned fixed point alone cannot prove that a shoe touches the ground.
- Inspect the trailing toe even with the heel raised. Follow the same part of its contour through the cut. If it jumps, redraw the anticipation from the contact pose with both boots fixed or draw an explicit unloading step. Moving the whole actor breaks the first plant. Compare the new toe, knee and hip against both neighbours.
- For contact, choose two visible surfaces such as a palm edge and the bottom of a lantern. Show a gap before, follow the moving hand through each held drawing and restore a gap after release. Review gaze, wrist angle and the prop's arc at normal speed. Inspect the contact without bloom. A numeric match cannot prove correct layering or hand ownership.

## Verify a timed Godot strip

Keep the stage fixed and place complete drawings at the planned ticks. Provide pause, adjacent keys, silhouette and small-view checks. Save the clean 1× take, representative game frames and a draw trace. Check real-time [frame pacing](motion-quality.md) separately from capture. Report tick count, measured FPS, number of exposures and distinct source drawings. A timed animatic establishes action and timing. Reserve claims about smoothness for [body motion](2d-body-motion.md) and [in-between checks](2d-smooth-motion.md) on the animated result.

For a fixed-camera strip, run `python scripts/key_poses_2d.py plan.json draws.json`. Freeze the plan separately. Read actual drawing IDs from the selected textures and transform measured landmarks into the same pixel space. Log each draw in order from zero. A minimal illustrative plan and trace follow.

```json
{"fps":60,"tolerance_px":2,"marks":{"step":[100,200]},
 "poses":[{"drawing":"open","ticks":2,"support":"step"},
          {"drawing":"lift","ticks":2,"support":"step"}],
 "contact":[0,1,2,3]}
```

```json
[{"tick":0,"drawing":"open","support":"step","point":[100,200],"palm":[125,90],"object":[130,70]},
 {"tick":1,"drawing":"open","support":"step","point":[100,200],"palm":[125,90],"object":[125,90]},
 {"tick":2,"drawing":"lift","support":"step","point":[100,200],"palm":[128,85],"object":[128,85]},
 {"tick":3,"drawing":"lift","support":"step","point":[100,200],"palm":[128,85],"object":[138,70]}]
```

- Each mark is a fixed target for one planted landmark. Declare `support: null` in flight and set both support and point to null in the corresponding draws. Supply at least two distinct drawing IDs. For a moving camera, project into a fixed floor space first.
- Optional `contact` lists one separated tick before contact, first and last held ticks inclusive and a separated tick afterwards. Include palm and object points on those samples and throughout the hold. Omit the field for a strip without prop contact. Run separately for additional contacts or a second fixed support.
- If the shot starts with an existing grip, use null for the first separation sample and begin the hold at tick zero. For a continuing grip use null for the last separation sample and hold through the last tick. For example, `[0,1,3,null]` covers a pickup without a release in a four-tick shot.
- The tolerance is inclusive Euclidean distance from a mark, between consecutive points of the same plant and between contact surfaces. The tool checks the submitted schedule, points and IDs. It cannot inspect pixels, distinguish relabelled copies, measure wall time or judge anatomy. Compare against images and an independent timing log. Exit codes are 0 for agreement, 1 for mismatches and 2 for invalid input.
