# Natural movement in 2D and 3D

Use when a continuous walk still feels mechanical or accessories seem to supply all the movement. First identify the intended performance. A parade, marching clockwork, a musical cue, exhausted shuffling and a cautious search do not share a target cadence. Preserve a deliberately regular beat. Ask which decision, load or feature of the ground warrants a change.

## Separate the clocks

1. Save the take the viewer saw. Match direction, travel, support motion, camera, action times and playback speed. Keep the physics owner in charge of distance, speed, input and contacts. Record source drawings, evaluated poses, actual post-draw times and encoded timestamps separately. A smooth 60 Hz stream can repeat an identical one-second gesture.
2. Review the full actor and the legs alone at 1×. Stabilise the view horizontally for diagnosis only. Keep the floor line, vertical weight transfer and anatomical left/right labels even after turns. Observe toe-off, passing, apex, heel contact and loading. Compare successive swings **of the same limb** within each uninterrupted direction. A difference between left and right may repeat indefinitely.
3. Mark intervals between landings, duration in air, support time, forward travel and sole clearance. Register the path to the supporting surface. On a moving or sloping support transform the markers into its local tangent and normal frame first. Measure toes and heels at the rendered boot. During a roll only the active pivot must stay put. Check facing, silhouette, held objects and contact pixels too.
4. Compare the path at equal fractions of the airborne phase after removing scale and duration. A changed height can disguise a repeated curve. A changed curve can disguise unchanged timing. Reject random offsets on every frame, a single shifted start, alternating mirror copies, camera shake and extra bouncing used to hide identical footfalls.

## Two legs

For humanoid gestures that still loop after footfall timing changes, use [humanoid movement](humanoid-motion.md). Compare the wrist in the travelling frame and relative to its own shoulder. Track the loaded and free hands separately.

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

## Check long, uninterrupted travel

A few excellent steps can become a conspicuous refrain. Choose a continuous route long enough to see several repetitions of the longest suspected group, including a late section. Record normal speed without cuts, turnarounds, time scaling or controller resets. Keep distance, direction, camera, floor and load matched. Test several controlled speeds separately when applicable. If the source is only a short shot, identify the repeated block as a constructed control. Do not claim that a long native recording existed.

- Compare the original sequence repeated continuously with a separately paced walk on the same support. Maintain contact across block boundaries, including the last swing into the first footprint. Let task, landmarks and effort motivate longer or shorter groups. Derive footprint positions from actual travel and planned support times. Avoid independent random noise, cyclic speed multiplication and identical pauses every few strides.
- Record support-frame toe and heel contacts from the final transforms. In a scrolling view remove camera motion exactly once. Keep world distance, character-local sockets and projected pixels in distinct frames. Test two translated instances. Attachments must remain attached in both. Check the actual foreground motion against foot locks.
- Review at 1× from start to finish. Compare separated windows near the beginning, middle and end, first with the feet isolated and then with the whole actor. Listen for evenly returning accents. A background, gaze, cape, flickering light or inertial prop can hide a repeat. Check the leg pose again at the suspected period in ticks. Require a positive control that detects the known repeat and a negative example with a broken sequence.

For an alternating walk, pass the same complete swings as above to `recurrence(swings, max_tick_difference=1, height_error=2., distance_error=5., path_error=.03)`. These example tolerances refer to 60 Hz pixel-space recordings. Calibrate them against noise and the smallest relevant visible change. Exclude partial swings at the boundaries and disclose coverage. Use at least twelve swings. The helper tests even offsets up to one third of the sample so three periods can fit. At each offset compare incoming intervals, time airborne, peak clearance, forward displacement and the normalised curve. The first landing lacks an incoming interval. A fraction of 1 means every eligible pair matches within tolerance. Check timing and shape separately, the longest consecutive match at **each** offset and both halves. A short, isolated match is different from a sustained repeat. A small fraction cannot rule out a visual habit, an upper-body rhythm, a slower period or a repeated sequence outside the sample. Keep intended marches and musical timing intact.

Also compare the sound or spacing of footfalls alone. A pair of similar stretches far apart can be noticeable even when the arcs differ and a third copy does not fit. For example, call `matching_intervals(heel_ticks, max_tick_difference=1, min_separation_ticks=1200)` for two stretches starting at least 20 seconds apart at 60 Hz. Use ordered landing ticks of alternating feet, with no missing steps. By default the helper checks all even offsets for the longest two non-overlapping runs of similar intervals. The tolerance applies per interval, so contact times can gradually diverge. Review both timestamp ranges at 1×. Say when a familiar cadence returns even if the combined timing and trajectory test found no sustained loop. Do not treat an isolated resemblance as proof of a copied clip.

## Break an unintended recurring cadence

Choose an observation window and count a failure before editing. Record the original ranges, cadence, support and the longest pair of repeated intervals. Keep the old take available. Check the full walk without a minimum time gap as well as the distant passages. Step timing can sound familiar even when the opposite foot leads. Compare both settings of `same_foot`. Preserve purposeful synchronisation, limps, a carried load and the speed requested by the controller.

1. Start with a few changes of intention over the route. Give approaching a doorway, checking a burden and returning to stride different lengths and emphases. Repeating the same eased acceleration at different times can recreate an entire run of footfalls after tick rounding. Keep the variation small enough to preserve balance and avoid repeated abrupt reversals.
2. Plan actual contacts in the support frame. Calibrate the heel offset for each feasible step duration on the rig at its target rate. An interval across two steps of durations A and B is `A - heel[A] + heel[B]`. A different clip length alone may leave the same interval. Recompute future footprints from integrated travel and reach. Never move a planted foot to repair timing. Do not shuffle samples, add frame noise or modulate the game clock.
3. For an offline, directed biped walk with shared heel offsets, `plan_steps` in [walk_rhythm.py](../scripts/walk_rhythm.py) chooses feasible durations near an authored target and checks previous intervals before committing. It limits adjacent changes and also rejects overlapping repeated patterns. An impossible passage or an exhausted search budget raises an error. Revisit the intentions or available poses and record the tradeoff. Do not silently relax the test. For interactive movement, plan only future unlocked contacts, keep history across boundaries and prioritise input, planted contacts and safe reach. This helper does not implement a runtime controller.
4. Export the measured heel times again. Compare both feet and both starting parities, check sliding, contact order, interval changes, repeated paths, pelvis transfer and acceleration. Inspect the longest surviving match and the previous problem sections at 1×. Align the first contacts once and let time advance normally. Inspect the entire trajectory at a looser tolerance too. An isolated similar phrase may be desirable. Do not force every step to be different.

Example for a particular 60 Hz side view, with `targets` in ticks and `offsets` measured for that rig:

```python
from walk_rhythm import matching_intervals, plan_steps

lengths = plan_steps(targets, offsets, max_change=4, max_interval_change=4,
                     limits={0: 3, 1: 4, 2: 7})
# After animating, read heel_ticks from the final sole transforms.
pairs = [matching_intervals(heel_ticks, max_tick_difference=error,
                            min_separation_ticks=1, same_foot=False)
         for error in (0, 1, 2)]
```

Here the three limits are maximum counts of similar successive intervals with per-interval differences of zero, one and two ticks. They are specific to the shot. The measured search reports non-overlapping passages and can return None. A physical timing claim also needs a live run. Report real draw intervals separately from the fixed-rate recording, including repeats, omissions and incomplete steps.

For a dual walk comparison, index every displayed pose and keep the timestamps of all post-draw callbacks. After a stall several physics ticks may precede one display frame. A display can also repeat a pose. For a non-interactive comparison on a matched 60 Hz clock only, a short bounded presentation buffer can absorb brief scheduling differences. Retain the physics clock, declare the added delay and catch-up cap, and report any remaining skips and real elapsed time. Verify the same pose sequence before and after changing delivery. Do not buffer player controls or substitute a capped render loop for elapsed-time movement. Preserve failing logs and report the worst frame intervals even when every pose appears.

For stiffness, collapsing joints or foot roll even after varying the cadence, use [walking biomechanics](biomechanics.md). Preserve contact times while isolating limb geometry.
