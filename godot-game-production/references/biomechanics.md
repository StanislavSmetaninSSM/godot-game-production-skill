# Walking mechanics for 2D and 3D characters

Use when the cadence varies but legs look broken, springy, permanently bent, floating or nailed flat. Work on a copy. Save the approved artwork, take, speed, contact schedule, support transforms, floor line and camera. Review the original at 1× before changing the motion. Preserve intentional exaggeration, held drawings and asymmetry.

## Decide what can be measured

- Split walk, start, stop, turn, stair, slip and crouch. Label near and far legs by anatomy across turns. Compare equal-speed windows on both sides, including under obstacles. For regularity, run the [long walk checks](natural-motion.md) independently.
- Establish forward, up, rig scale, neutral bone lengths and intended bend planes. Record hip or shoulder attachment, each hinge, ankle or wrist, heel, toe or paw, plus pelvis and chest. A bent boot cuff is not the joint. For a painted leg take positions from the final sprite transforms. For skinned characters read the poses after modifiers. For tubes read the final cross sections and inspect surface folds separately. Verify landmarks on visible pixels or deformed surfaces.
- Convert anchors to the supporting object's coordinate system. In a scrolling side view add the actual travel back to screen x. Measure a planted landmark against its first position throughout the hold. Track heel and toe independently, allowing a period of simultaneous contact. Sliding a midpoint can be appropriate during a roll. Never reset the anchor every frame.
- Treat lengths in 2D as projected spans. Calibrate a profile view or account for foreshortening. Joint trajectories and displacement of the pelvis are kinematic clues. They do not measure forces, joint torques or the actual distribution of body mass.

## Biped walking

1. At contact place the leading point, typically the heel on a level human walk. Let the forefoot settle while the knee yields and the trailing limb unloads. Keep lateral shift toward the supporting side in depth-aware views. Check that the pelvis rises over single support and that the knee can extend without locking or switching sides.
2. Let the body pass over the foot. Lift the heel around the planted forefoot before toe release. During swing let the knee flex, advance the thigh, clear the ground and extend into a controlled landing. Inspect heel and toe immediately before and after contact. A fixed active sole for the entire stance can hide a flat-footed gait.
3. Solve the ankle around the selected pivot before leg IK. In the final rig, validate both sole extremes, knee direction, ankle reach and segment lengths. Use a smooth downward correction of the pelvis to satisfy both reach limits. Leave some bend reserve. Replan an impossible stride. Evaluate arm swing, attachments, hem and ground again after any change to the pelvis.
4. Screen-positive y and world-positive y have opposite signs. In the 2D side rig below, `pitch` is a positive toe-down drawing angle. The helper accepts a positive **toe-up** angle in a forward/up plane. In 3D map its x and y onto the character's forward and up directions.

```gdscript
const Walk = preload("res://biomechanics.gd")
# u spans one step from the old swing leg becoming support to the next handoff.
var pitch = Walk.boot_pitch(is_swing_side, u, accent, .10, .16)
var offset = Walk.rocker(-pitch, heel_distance, toe_distance, sole_depth)
if not offset.is_finite():
    return
var ankle = support_origin + Vector2(offset.x, -offset.y - clearance)
```

The `boot_pitch` profile uses a shared alternating clock. An individual leg changes its role at the step boundary. Clearance and contact timing still belong to the controller. `accept(u)` is an optional early compression envelope. `settle(a,b,width)` combines two required downward offsets with a smooth maximum. Blend toward a neutral pose during stops. Do not drive all body parts with the same curve.

## Digitigrade quadrupeds

- Distinguish the elbow and carpus of a foreleg from the stifle and hock of a hindleg. Map the shoulder socket and hip separately. Establish directional conventions from an anatomical side view. For these canids the elbow points back, the stifle points forward. Keep the distal joint above the paw. Let the shoulder move relative to the ribs and the pelvis respond to rear support.
- Solve a planted paw first. Use distinct timing and angles for the front wrist fold and the rear hock, allowing reach, load acceptance and lift. A fixed vertical offset plus a swing-dependent vector stretches the metacarpal or metatarsal segment. A capped knee bulge also changes lengths. Instead choose a feasible distal direction, set the wrist or hock one fixed length away and intersect the remaining two lengths in the pole plane.
- Copy [biomechanics.gd](../scripts/biomechanics.gd) into the target project. Call `Walk.chain(root, paw, forward, pole_sign, upper, lower, distal, tilt)` with normalized forward, pole sign −1 or +1 respectively, lengths in one unit and radians measured from the root-to-paw direction. The result is root, elbow or stifle, wrist or hock, paw. An empty result requires a reach or pole correction. Keep the planted paw fixed, adjust the socket or tilt within the approved pose, or shorten a future step. Avoid clamping the square root and reporting success.
- Test tight flexion under low obstacles. Track signed pole displacement as well as unsigned flexion, joint-angle changes, chain length, stance drift, ground penetration and support count. On procedural surfaces watch the inside of the bend, texture seam and apparent volume. Check tail and scarf again after changes to the torso. See [quadruped walk](quadruped-walk.md).

## Check the limb surface at maximum flexion

A tube can have valid segment lengths and a folded inner edge. Read every adjacent pair of vertex rings from the final mesh, in one coordinate frame. Skip a duplicated seam ring but keep both colors when inspecting the render. Use `Walk.section_gap(a, b, axis)` along the center-to-center vector and both local tangents, all oriented from the root toward the paw. Each result is the minimum projection on the later ring minus the maximum on the earlier one. Require finite results. A nonpositive gap calls for close inspection of that bend and the neighboring frames. A positive gap is a local check only. Also check winding, silhouette, twist and distant self-contact.

Before changing volume, place the neighboring sections at equal physical distances on the two rays from the hinge. With symmetric spacing the hinge tangent bisects their travel directions. Allow room for both hinges on a shared bone. Recheck the actual vertices over the full walk, keeping the original radii and inspecting the most compressed poses. Preserve timing and contact points during this comparison.

## Evidence

Record the joints whose movement changed after drawing, in addition to stable landmarks. A match on unchanged paw targets cannot establish that the new elbows or hocks were shown. Try a negative control by substituting the original joints at the same ticks.

Use [biomechanics.py](../scripts/biomechanics.py) on a contiguous walking pass per limb. Rows are ordered by integer tick. Supply the physical landmarks that are down as a dictionary, empty during flight of this limb. Use an independently established ground tolerance and compare against intended contacts. Require enough observations of both feet and every support transition.

```python
from biomechanics import inspect_limb
# Example row in a longer series
row = dict(tick=81, joints=[hip, knee, ankle], anchors={"heel": heel_xy})
report = inspect_limb(rows, [thigh_length, shin_length], first=0, count=5400)
```

Require observed contact and reach evidence in addition to this report. It returns errors in the input units and unsigned flexion changes in degrees per sample. Set limits per performer and camera before evaluating. Aggregate by limb and gait phase. Compare loading, midstance, push-off and swing after aligning on contacts. Report worst cases, not only medians. A numerically constant bone may still fold backward. Verify 1× motion, an isolated lower-body view and the worst frames. Preserve failed runs. For 60 Hz evidence check consecutive post-draw ticks, elapsed time, stalls and pose agreement with a separate capture. Do not filter duplicate ticks. A presentation buffer in a noninteractive test must not delay input.

### Background and limits

- [AAPM&R, Biomechanics of Normal Gait](https://now.aapmr.org/biomechanics-normal-gait/) describes human stance phases and foot rockers. Use the sequence as guidance. Speed, footwear and acting affect timing.
- [Tesio and Rota, 2019](https://doi.org/10.3389/fneur.2019.00999) review whole-body center-of-mass motion. A hip marker is a proxy.
- [Catavitello, Ivanenko and Lacquaniti, 2015](https://doi.org/10.1371/journal.pone.0133936) compare segment coordination in dogs. [Holler et al., 2010](https://pubmed.ncbi.nlm.nih.gov/20594074/) compare level walking and other tasks. These observations guide joint order and test selection. They do not prescribe angles for a stylized fox.
