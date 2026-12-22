# Natural movement in 2D and 3D

Use when a continuous walk still feels mechanical or accessories seem to supply all the movement. First identify the intended performance. A parade, marching clockwork, a musical cue, exhausted shuffling and a cautious search do not share a target cadence. Preserve a deliberately regular beat. Ask which decision, load or feature of the ground warrants a change.

## Separate the clocks

1. Save the take the viewer saw. Match direction, travel, support motion, camera, action times and playback speed. Keep the physics owner in charge of distance, speed, input and contacts. Record source drawings, evaluated poses, actual post-draw times and encoded timestamps separately. A smooth 60 Hz stream can repeat an identical one-second gesture.
2. Review the full actor and the legs alone at 1×. Stabilise the view horizontally for diagnosis only. Keep the floor line, vertical weight transfer and anatomical left/right labels even after turns. Observe toe-off, passing, apex, heel contact and loading. Compare successive swings **of the same limb** within each uninterrupted direction. A difference between left and right may repeat indefinitely.
3. Mark intervals between landings, duration in air, support time, forward travel and sole clearance. Register the path to the supporting surface. On a moving or sloping support transform the markers into its local tangent and normal frame first. Measure toes and heels at the rendered boot. During a roll only the active pivot must stay put. Check facing, silhouette, held objects and contact pixels too.
4. Compare the path at equal fractions of the airborne phase after removing scale and duration. A changed height can disguise a repeated curve. A changed curve can disguise unchanged timing. Reject random offsets on every frame, a single shifted start, alternating mirror copies, camera shake and extra bouncing used to hide identical footfalls.

## Two legs

Start with a short acting direction. Someone watching a butterfly may shorten the last strides to avoid startling it. A lamp carrier can reach slowly, take two guarded steps while looking down and lengthen the stride once the way clears. A confident stride can open the chest and lead with the heel. Fatigue may delay push-off and elbow recovery. Pick a few related cues for one motive. Keep asymmetry small enough to avoid an unintended limp. Avoid making every step exceptional.

- Plan a group of footprints and times together. Find where the travelling root will be near the middle of **support** and check both ends against leg reach. Lock the launch and arrival marks and the two feet required by the next action. Adjust spacing and timing within that distance. Blend starts, stops and the return to an interactive loop. Keep at least one supporting foot through ordinary walking. Never borrow these assumptions for flight or a run.
- Let a long swing gather early and open later, with toe clearance and a readable heel presentation. A compact one may pass lower and plant sooner. Draw or solve the knee, ankle, contact pivot and trouser silhouette together. Keep the continuous foot velocity near touchdown compatible with the support. Check arm and knee reversals at the boundaries of retimed steps.
- Load the pelvis over the planted side. Rotate shoulders against hips. Offset elbow, wrist and finger shapes from the shoulder. Give a loaded hand its own constraint. A glance can lead the chest and settle while the shoulders still move. Check for a rigid torso, a nod on every impact or uniform phase offsets. Preserve intentional pauses.
- In 2D, use [body motion](2d-body-motion.md), [contact rigs](2d-rigging.md), [turns](2d-turns-and-hair.md) and [pose cadence](2d-smooth-motion.md). For drawings, author the changed contacts and passing silhouettes before adding in-betweens. Inspect both facings and front/back layer ownership. In 3D, use [animation](3d/animation.md) and [runtime IK](3d/runtime-ik.md). Check the final skinned pose, lateral transfer, joint planes and the planted foot after blend and IK. A side view alone cannot show balance in depth.

## Four legs

Preserve the intended gait and species. Give the front and rear pairs their own reach, load, lag, pickup and roll. Test overlapping support and successive full periods for all four paws. Compare changes across groups of footfalls in each direction. Check the spine and head after the paws. Use [quadruped walk](quadruped-walk.md) and its four-beat analysis. Two-leg alternation would reject a valid four-beat walk.

## Secondary motion

Drive [secondary motion](secondary-motion.md) from the final moving socket. Compare the same action with loose layers hidden and restored. Cloth and hair should lag changes in direction without losing roots, slipping through adjacent layers or revealing hidden ties. For a carried pendulum, compare grip to load in the same frame, measure the length, deflection after braking and decay over a window. Hold long enough to distinguish settling from a zero crossing. For a tail compare bend timing at multiple sections without wind and inspect thickness, seams and clearance through the approved turn. Preserve [surface contacts](character-contacts.md).

For a pendulum in a translating pivot frame, subtract the pivot acceleration from the gravity vector in the same coordinate system, then project onto the unit tangent. Use consistent length and time units. Check with upward and downward accelerations while the load is off vertical. Reconstruct the response from recorded grip positions and angles. A control with the wrong vertical sign should fail. Mere motion, constant radius and eventual rest can all survive a sign error.

## Optional measurement for an intentionally varied biped walk

Use [walk_rhythm.py](../scripts/walk_rhythm.py) only for one uninterrupted alternating walk. Input ticks must be consecutive within each swing. Record a fixed boot landmark along the direction of travel and the lesser of the toe and heel clearances. Check support, drift, penetration, action timing and frame order upstream. Keep the last toe-support sample and first heel-contact sample, setting their measured near-zero clearances to zero after validation. Send at least two complete swings on each side. Do not concatenate across turns or cuts.

```python
from walk_rhythm import inspect_biped

# swings contains (last_support_tick, leg_index, [(forward, clearance), ...]).
report = inspect_biped(swings, min_interval_span=4, min_air_span=3,
                       min_height_span=5., min_travel_span=10., min_path_delta=.028)
```

These illustrative values belong to two 60 Hz, 1280 × 720 side views in pixels. Set limits before tuning each shot. The first limit applies to the range of successive landing intervals. The next three apply to each side's ranges of strictly airborne samples, peak clearance and forward distance. The last compares five interior phases, averaging Euclidean differences in normalised forward progress and height between successive paths of each leg. Before using min_path_delta, sample one identical smooth curve at the shortest and longest observed durations and at the intermediate sample counts. Include the resampling error in the noise floor. Increase sampling or inspect drawings manually if the effect cannot be separated from this error. A small sample can reveal a repeated cycle but cannot establish long-term variety. Inspect longer takes for outliers and repeating groups. A single large deviation can dominate the ranges.

Validate with a metronomic take, changed amplitude alone, tiny noise and left/right differences that repeat. Keep a same-speed comparison, the observations for each pass and any skipped checks. Verify the approved pivot, stop and interaction again. A numerical difference cannot establish visual improvement.
