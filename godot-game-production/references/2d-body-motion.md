# When a 2D character looks like a moving picture

If individual gestures read clearly but the actor still jumps from one to another, follow [2D breakdowns](2d-breakdowns.md). Look for a missing lift, swing, turn, contact or recovery between consecutive poses.

Before adding a rig or more frames, inspect the [timed key poses](2d-key-poses.md). If the action or supporting foot is ambiguous at a cut, correct the drawings and placement first.

Check the [character design](2d-character-design.md) in stills first. If the silhouette or apparent age has already changed in the neutral pose, correct the source or assembly before adding intermediate drawings.

For a mechanical rhythm at normal speed, see [natural movement](natural-motion.md). Compare successive swings of each limb before judging the contribution of loose parts.

For a 2D turn, a facing pop or stiff hair, follow [turns and hair](2d-turns-and-hair.md). Check intermediate drawings, gradual occlusion and both hair roots in the rendered poses.

Use this with [smooth motion](2d-smooth-motion.md) when the actor seems like a cutout, a walk slides or a high frame count still feels sparse. Preserve the agreed medium. A generated sequence still needs its individual drawings. An articulated or vector performance needs actual changes to the figure. Never count one as the other.

Keep an approved still beside the same pose in the current build at game scale. Compare face, proportions, line weight, material, colours and costume landmarks. A diagnostic silhouette is disposable. If an experiment spoils both the design and the motion, return to the approved art, change one variable at a time and check each result in motion. Reject a smooth take that loses the character or the intended gait.

## Start with the actor alone

1. Save the failing action at play size and normal speed. Keep its reference, clock, floor, distance and event timings. Record where the audience should see a decision, a weight change, an impact or a held thought. Separate travel, turns, actions and rest.
2. Run it with the camera locked. Hide background, particles, hair extensions, cape, ribbons and shadows in a **diagnostic pass only**. Follow the pelvis horizontally or register the drawing to a common pivot. Keep a floor guide and the vertical rise and fall. Inspect the silhouette in time, then a strip at contact, load, passing, high point and opposite contact. Can someone tell which foot carries weight and what the hands are doing?
3. Compare the full picture and body pass. Count animation samples, changes to important body groups, new silhouettes and source drawings separately. A single drawing translated, rotated, bounced, zoomed or cross-faded still has one pose. A moving sleeve cannot establish a working elbow. If the torso reads as a board, check its profile, tension and counter-rotation. If a drawing changes but the gesture does not, revise the keys.
4. Budget the **whole** shot. Retain intentional stillness. Where the actor needs to stay engaged, stage a decision, glance, weight transfer, reach and recovery. Tiny procedural oscillation everywhere is a poor substitute. Avoid a switch from one held face directly to another at a turn.

## Design changes of shape

- Draw the line of action first. For a walk, place the heel before loading the pelvis, bend through the passing knee, unload the rear heel around its toe, then lift the foot into the next placement. Keep the active contact in support coordinates. Give the toe an arc, clearance and a landing angle. Keep strides consistent with measured travel. Finish a stop with a closing step, compression and recovery.
- Offset hips and shoulders in depth. Let the ribcage lead or resist the hips. Vary foreshortening, overlap and the outside contour on both sides. Swing the arms from separate sockets, counter the legs and delay elbow, wrist and fingers. Stage hands clear of the torso at key moments.
- Reconstruct the silhouette and internal lines through flexion. Follow the tension side of a trouser leg, bunch the other side, bend the cuff around the elbow and turn the waistband with the pelvis. Use corrective drawings or separately controlled contours where a rigid piece cannot convey volume. Keep seams joined. Preserve proportions and the original design.
- Lead turns with gaze, then head, sternum, weight transfer and stepping feet. Supply intermediate angles with the correct visible cheek, nose, ear, hairline, shoulder and boot. Change the order of near and far parts at a motivated overlap. Test each facing. Check hand shape, eyelids, jewelry and expressions at game size.
- On both walk directions, inspect the passing pose one frame at a time. Where the hands cross the thighs and boots cross the shins, resolve the full depth order of the overlapping pieces. In a layered rig, check the actual draw order after mirroring. Equal Z indices can put the far boot above the near shin when sibling order stays fixed. Include a control with a deliberately misplaced hand or boot.
- Add delayed cloth and hair only after the bare movement reads. Recheck [contact order](character-contacts.md), support, body readability and the final timing with everything enabled.

## Optional measurement

[body_2d.py](../scripts/body_2d.py) accepts consecutive rows from a real pose trace. Each row has integer tick and named [x, y] positions in one screen space. Use stable, well-separated anchors. The second point sets orientation and scale, so also check absolute motion in world space. Use a window per action, with visibility and tolerances chosen before testing. The example expects sixty samples of a continuously articulated stride.

```python
from body_2d import inspect_window

report = inspect_window(rows, ("hip", "neck"),
    {"legs": ["knee_l", "knee_r", "toe_l", "toe_r"],
     "arms": ["wrist_l", "wrist_r"]},
    0, 59, epsilon=0.25, max_hold=0)
```

Indices are inclusive in a zero-based trace. A group changes if any of its points moves by at least epsilon in first-frame pixels after registration. A hold counts consecutive intervals below that threshold. At a planned slow reversal allow its declared duration, or inspect separate intervals around an approved hold. For a loop include the next first pose to test the seam. Avoid nearly coincident anchors and do not compare across a camera cut. Require separate groups where one active joint could conceal a frozen limb.

Test a translated and rotated cutout, a moving cape over a held body and one pose every five ticks. Reject those controls for a continuous performance. A positive result can still come from jitter, marker noise or an invisible skeleton. Inspect changes in the actual rendered contour, meaningful pose progression, contacts, layer order and the real-time draw log before accepting. Keep a matched-speed comparison. Report actual drawing counts, rig samples and observed stutters honestly.
