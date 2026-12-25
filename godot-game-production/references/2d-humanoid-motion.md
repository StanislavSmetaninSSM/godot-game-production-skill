# Upper-body acting in a 2D walk

Use when a side-view biped's feet already vary but arms, shoulders or head repeat. Follow [humanoid movement](humanoid-motion.md) for the control, load and contact contract. Preserve the approved drawings, pivots, exposures and [layer contacts](character-contacts.md). Identify the gesture that belongs to the role, including deliberate holds.

## Find the repeated movement

1. Save the accepted walk and replay it at 1×. Keep path, speed, art, lighting, camera, feet, visibility and input identical. Record delivered pose IDs and post-draw times separately from fixed-rate film. For a long walk use multiple quiet and active stretches, including the final third.
2. Track evaluated sprite or bone transforms after posing. Save pelvis, sternum, head pivot and a second face marker, both shoulders, elbows and wrists, foot contacts and prop socket and tip. Remove scrolling and parent transforms. For drawings mark the same anatomical landmarks on the exposed frames, retain all holds and check missing landmarks manually. Review the far hand where visible. Split on turns, cuts, contact changes or scale changes. A mirrored direction requires explicit anatomical correspondence.
3. In one side view, compare each wrist relative to its **own** shoulder. Track the face marker relative to its own pivot and the sternum relative to the pelvis. Compare a carrying wrist separately from its prop. Record the motion in pixels at gameplay scale as well as changes of the normalised path. Camera movement, variable footfall intervals and amplitude changes alone can conceal a repeated swing.

```python
from humanoid_motion import planar_gesture_profile

# xy samples in one fixed plane, one value for every displayed pose.
# Check that contacts alternate and include a first and last full stride.
p = planar_gesture_profile(wrist_xy, shoulder_xy, touch_ticks)
print(p["cycles"], p["phase_rms"], p["shape_rms"], p["worst_pair"])
```

[The helper](../scripts/humanoid_motion.py) uses the same half-stride registration as the 3D profile. Give it lists of finite xy pairs and distinct increasing integer contact indices. Validate actual heel or toe landings in the support frame first. Each cycle spans A → B → A. Use identical starting-foot parity when splitting into thirds. The first score is RMS spread about the mean registered path in input units. The second centres and scales each cycle separately before measuring its spread. Skip intentionally fixed gestures and record them as holds. A stationary path raises an error. Subpixel excursions can amplify noise. Inspect visible angles, reach, drawings and nearby frames.

## Change the action

- Plan a few reasons to move over the route, with approach, pause and recovery. Let gaze lead a smaller shift of the chest and a change of elbow bend. Allow unremarkable stretches. Separate the two arms in time. Change the return path and duration of the forward suspension, not just the extent of travel. Keep weight transfer and counter-swing. Never shake the joints or schedule a flourish every N steps.
- [Godot sample controls](../scripts/humanoid_motion_2d.gd) assume a right-facing figure, radians from hanging down and absolute segment angles in one plane. The helper returns **offsets**, calibrated for a base swing around 0.49 rad at the shoulder and 0.39 rad in the forearm. Tune them to the drawing. Phase advances π between successive footfalls, starting at the back swing for this arm. Offset the opposite arm by π. Use bounded, continuous inputs. For a hierarchy convert absolute orientations into parent space before assigning local rotations.

```gdscript
const Motion = preload("res://humanoid_motion_2d.gd")

func arm_angles(phase, drive, fold, tuck, base_angles):
    # x/y are absolute angles, z is the hand relative to the lower arm.
    var delta = Motion.free_arm(phase, drive, fold, tuck)
    return base_angles + delta
```

- Drive and fold take values from −1 to 1. Tuck takes 0 to 1. Use `Motion.cue(t, start, peak, release, end)` with one time unit throughout. For a loaded arm use `Motion.carry(phase, brace, lift)` with signed unit inputs instead. Ease near extension, check anatomical bend and rebuild the wrist from fixed segment lengths. Solve target contacts after offsets. Attach rigid props to the final hand. Integrate freely hanging loads from the actual moving pivot using a fixed timestep. Reset velocity on a cut. A gesture must never displace a locked grip.
- For drawn animation, use trajectories as guides for posing keys, breakdowns and in-betweens. Keep the original linework, volume and intentional exposure pattern. Inspect profile, sleeve seams, fingers, belt, cuffs, hair and cloak at reversals. Check overlaps on the final sprites, especially a free hand approaching a lamp or blade. A wrist-to-pivot distance alone says little about fingertips.

## Retest

Measure both variants over the whole walk and each third. Keep the control contacts and their timing. Check velocity, second differences, joint limits, leg drift, support, grip and layer order. Compare the closest non-overlapping stretches on the original clock, including distant pairs. For example, subtract pelvis translation, compare equal-duration positions of head markers, chest, both shoulders, elbows and wrists over 4.8 s at every start, and rank by RMS distance. Exclude the swinging lamp itself. Show both the closest original pair and the closest remaining pair, at the same timestamps for both versions. Check the film at 1×. More spread from jitter, lost volume, clipping or wobbling hands fails. No score establishes naturalness by itself.
