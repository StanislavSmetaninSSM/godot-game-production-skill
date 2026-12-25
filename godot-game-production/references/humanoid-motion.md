# Human and humanoid movement during a walk

Use for a biped whose footfalls are convincing but whose hands, shoulders, face or carried object still repeat one gesture. Start with [natural movement](natural-motion.md). Choose an action and identify the contacts and deliberate repetitions that must survive. Marching in formation, using crutches or keeping a weapon trained on a fixed target can require regular movement.

For side-view sprites and drawn characters, use [upper-body acting in 2D](2d-humanoid-motion.md) and the xy profile. Preserve anatomical sides and intentional exposure timing.

## Establish the control

- Save the evaluated walk the viewer saw. Preserve the route, footfalls, body scale, camera, held item, speed and controller input. Change one layer at a time. Include a view of the far arm and a normal gameplay view.
- Inspect rest axes, joint limits and which bones actually carry the clothing and equipment. Mark the sternum, head centre and forward axis, pelvis, both shoulders, elbows and wrists, heels, toes, grip and a point along the tool. A point at the head pivot alone cannot measure a glance.
- Check stance and reach after animation, IK and equipment attachment. For an unbroken passage save simulation poses, real post-draw times, pose indices and the fixed-rate film separately. Use [motion coverage](motion-quality.md) and [character contacts](character-contacts.md).

## Build a performance

1. Anchor the walk to the controller and the floor. Derive a continuous step phase from successive measured or planned contacts. Let the pelvis accept the support leg's load. Solve both legs after changing the pelvis, honouring existing stance anchors and reach. Reduce a conflicting gesture before allowing a planted foot to slide.
2. Give the actor something to notice or carry. As attention shifts, turn the eyes or head first and let the shoulders follow by a smaller angle. Ease back to the path. Allow some stretches of quiet walking. Record when each cue begins and releases. Tie cues to the scene or input rather than scheduling the same gesture on every fourth step.
3. Keep shoulder opposition and the arm's gravitational return. Vary how far the upper arm travels, the elbow's recovery and the wrist's path. A load often shortens the arc on one side. A free hand can open, reach or settle at a different time. Maintain clearance from the hip, armour and other arm at both extremes and during transitions.
4. For a rigid one-hand prop, filter the intended orientation upstream of the wrist. Keep the grip centred and its axis aligned every frame. Measure the delay between the command and the evaluated hand or prop angle. A swinging prop detached from the grip fails. A second grip requires a separate constraint and [IK validation](3d/runtime-ik.md). Do not filter a gameplay hit window, muzzle or aim independently of its authority.
5. Inspect early, middle and late sections in real time. Compare the closest remaining stretches of several strides after removing travel. Check first and second differences, per-frame angle changes, joint lengths, reversals, head clearance and grip on the actual poses. Revisit the worst timestamps at 1×. Fixed drawing cadence alone cannot demonstrate natural movement.

## Godot 4 example

Copy [humanoid_motion.gd](../scripts/humanoid_motion.gd) next to the actor. It is a stateful control layer for an upright walker with a free left hand and a rigid item in the right. It uses metres, radians, +Y up and −Z forward. Mirror and calibrate for other rigs. Own one instance per character. Call once per fixed simulation tick. Split stalls into simulation steps. Keep state through ordinary contacts and seed it before the first visible pose. Reset after a teleport, explicit seek or ownership change. Warm up again if necessary.

```gdscript
var motion = preload("res://humanoid_motion.gd").new()

func body_controls(dt, step_index, fraction, effort, look, guard, recovery, breath):
    # Step zero starts at right contact. fraction reaches one at left contact.
    var phase = PI * (step_index + fraction)
    return motion.sample(dt, phase, effort, look, guard, recovery, breath)
```

Feed continuous authored or gameplay signals. The signed effort, free-arm recovery and breath range from −1 to 1. Guard ranges from 0 to 1. Look is a Vector2 of yaw and pitch. The helper rejects invalid time steps and nonfinite signals with an empty dictionary. Keep the last valid pose and report the invalid inputs. Never drive variation with per-frame randomness.

- Add `hip` to a calibrated pelvis translation. Use `pelvis`, `chest` and `head` as Euler **orientations in actor space**. Apply rest-axis correction and convert to parent space once. These are absolute controls for the example, not deltas to add to a fully posed rig.
- `free` and `loaded` are upper-arm pitch in chest space. Apply `elbow` and `support` as local flexion. Calibrate lateral splay for armour and body width. Check limits even for combined cues.
- `blade_target` is the desired pitch. `blade` is the lagged wrist pitch in actor space. `gaze`, `turn`, `load` and `rest` expose intermediate controls for inspection or custom mappings. This layer does not perform IK, decide where to look, or enforce collision clearance.

## Check repetition independently of step timing

On a straight path remove world travel. On curves first express all points in a continuous heading frame attached to the path, without cancelling chest rotation. Use [walk_rhythm.py](../scripts/walk_rhythm.py) to inspect the timing separately. Verify that left and right alternate before discarding the foot identities. Split turns, stops, impacts and missing samples. Register each full stride using three successive contacts of alternating feet. This alignment is for diagnosis only. Keep playback at 1×.

```python
from humanoid_motion import gesture_profile

# Each list holds xyz triples from equally spaced final poses in a common frame.
root_view = gesture_profile(left_hand, travel_origin, contact_ticks)
arm_view = gesture_profile(left_hand, left_shoulder, contact_ticks)
```

[gesture_profile](../scripts/humanoid_motion.py) uses only Python's standard library. Supply at least two full strides starting with the same anatomical foot. Use comparable contact conventions for both versions. Incomplete end cycles are excluded. Repeat for the other arm and meaningful body markers.

- `phase_rms` is the RMS distance to the mean phase-aligned path in input units. A larger number can come from carrying a hand higher or moving the torso.
- `shape_rms` centres each cycle and divides by its own RMS radius after subtracting the anchor. It measures change of direction and timing within the swing even after removing position and scalar amplitude. Nearly stationary joints amplify noise. Inspect physical excursion first. Stationary cycles raise an error.
- `worst_pair` identifies the closest normalised cycles and their first contact indices. Check these and longer stretches on the original clock. Inspect both adjacent and distant passages. Do not optimise for a large distance or universal cut-off. Increased jitter and unsafe contacts disqualify an otherwise more varied result.

For one 90-second patrol at 60 Hz, reviewers compared the free wrist relative to travel and to its shoulder, measured both hands in three 30-second sections, and searched pairs of 4.8-second windows using upper-body positions. Keep the test duration, thresholds, held-tool behaviour and intentional repetition specific to the performance.
