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

For 3D paws, measure [pair clearance throughout swing, skin stretch and tail shape](3d/walk-surfaces.md) on the imported surfaces alongside the chain tests.

- Distinguish the elbow and carpus of a foreleg from the stifle and hock of a hindleg. Map the shoulder socket and hip separately. Establish directional conventions from an anatomical side view. For these canids the elbow points back, the stifle points forward. Keep the distal joint above the paw. Let the shoulder move relative to the ribs and the pelvis respond to rear support.
- Solve a planted paw first. Use distinct timing and angles for the front wrist fold and the rear hock, allowing reach, load acceptance and lift. A fixed vertical offset plus a swing-dependent vector stretches the metacarpal or metatarsal segment. A capped knee bulge also changes lengths. Instead choose a feasible distal direction, set the wrist or hock one fixed length away and intersect the remaining two lengths in the pole plane.
- Copy [biomechanics.gd](../scripts/biomechanics.gd) into the target project. Call `Walk.chain(root, paw, forward, pole_sign, upper, lower, distal, tilt)` with normalized forward, pole sign −1 or +1 respectively, lengths in one unit and radians measured from the root-to-paw direction. The result is root, elbow or stifle, wrist or hock, paw. An empty result requires a reach or pole correction. Keep the planted paw fixed, adjust the socket or tilt within the approved pose, or shorten a future step. Avoid clamping the square root and reporting success.
- Test tight flexion under low obstacles. Track signed pole displacement as well as unsigned flexion, joint-angle changes, chain length, stance drift, ground penetration and support count. On procedural surfaces watch the inside of the bend, texture seam and apparent volume. Check tail and scarf again after changes to the torso. See [quadruped walk](quadruped-walk.md).

## Check the limb surface at maximum flexion

A tube can have valid segment lengths and a folded inner edge. Read every adjacent pair of vertex rings from the final mesh, in one coordinate frame. Skip a duplicated seam ring but keep both colors when inspecting the render. Use `Walk.section_gap(a, b, axis)` along the center-to-center vector and both local tangents, all oriented from the root toward the paw. Each result is the minimum projection on the later ring minus the maximum on the earlier one. Require finite results. A nonpositive gap calls for close inspection of that bend and the neighboring frames. A positive gap is a local check only. Also check winding, silhouette, twist and distant self-contact.

Before changing volume, place the neighboring sections at equal physical distances on the two rays from the hinge. With symmetric spacing the hinge tangent bisects their travel directions. Allow room for both hinges on a shared bone. Recheck the actual vertices over the full walk, keeping the original radii and inspecting the most compressed poses. Preserve timing and contact points during this comparison.

## Check the junctions, including both ends of every limb

Run this alongside the [contact and layer checks](character-contacts.md). A solved skeleton can still show a detached shoulder, an empty boot or a sleeve ending in midair. Use a separate row per side, attachment and tick. Include neck, shoulder, elbow, wrist, hip, knee and boot or paw as appropriate. List which parts may enter one another, which rim must stay covered, and which intentional gap or layer change is visible. Preserve thickness and the approved contact schedule. Record the failure before adjusting the model.

1. **Check the rendered seam.** At 1× compare identical poses in the same camera. Inspect enlarged views from both sides, including a full reach, support, deep flexion, strongest twist and the worst measured tick. Use the actual costume, then isolate each pair to rule out occlusion by an unrelated limb, cape or shadow. Include a view across the rim. A hard texture boundary can look like two separate parts even when the geometry is continuous.
2. **Check the endpoints.** A fixed bone length, central anchor inside the parent, or good spacing between intermediate rings cannot prove closure. Sample the entire perimeter, including the hidden side. Use final deformed vertices in a common coordinate system after all pose modifiers. Test both the upper attachment and lower connection against the correct parts. For intended insertion, verify coverage around the rim, depth and side clearance in the moving socket. If no triangles cross, test containment before reporting a gap. If some triangles cross, still inspect the free edges.
3. **Check topology on the actual shell.** For a standalone closed tube, pass the final indexed triangles to `inspect_shell(vertices, triangles, quantum=...)` from [biomechanics.py](../scripts/biomechanics.py). Supply Python lists, three coordinates per vertex and zero-based triples. Pick a weld grid well below the thinnest deliberate separation. Log it in model units. Check split UV and material vertices before welding and track paired positions throughout motion. Inspect a failure near a grid boundary directly. A closed edge graph alone cannot certify a surface against self-intersection, reversed volume or detached placement. For intentionally open insertions, require the entire boundary to remain concealed in its parent instead. Never seal an authored opening indiscriminately.
4. **Check drawn pieces.** For 2D transform the actual cropped alpha masks with the sprite pivot, scale, mirroring and final pose. Resolve effective visibility including `self_modulate`. If a polygon replaces a hidden sprite, sample its final transformed triangles and UVs against the supporting layer and both sides of the occlusion boundary. Measure common opaque pixels or interior samples at each expected link in isolation. Inspect the narrowest overlap in the composite with final filtering, shader discard, layering and deformation. A single pixel or an incidental overlap away from the socket is insufficient. Check the clothing behind the lip of an opening.
5. **Repair and retest.** Keep the motion and extremities stable while repairing continuity. For a modular limb, reuse the boundary indices for a shaped transition. Blend normals, UVs and material direction over the join. Keep the underlying parent and moving part engaged across the whole step. Recheck volume, floor, gear, signed clearance, junctions and camera after the change. Remove one face or offset one piece in a test fixture to ensure the check can fail. Record actual rendered markers on the new surface. When the motion is unchanged, unchanged joint markers cannot distinguish a repaired shell from the old one.

## Continuous skin for organic characters

A character may pass attachment checks and still look assembled. A circular shoulder cap, isolated moving highlight or stiff strip of fur is a failure for a natural animal. Widen the shot until the back and feet are visible, then inspect the point of attachment in a moving crop. Keep the reference walk, camera and contact schedule. Do not change the character's design to hide a join.

- **Choose the surface contract.** For an organic trunk and limbs, default to a connected deforming surface through shoulders, hips, legs and exposed extremities. Use common borders with shared vertices, continuous normals and a consistent material flow. Modular armour, separate clothing and deliberately articulated toys can have visible joints. A rounded cap, overlapping solids, depth fades or a shadow alone cannot establish a continuous body.
- **Move the flank.** Treat a bone as an internal control. Spread the change in reach and load into the adjacent rib cage, shoulder blade, waist and pelvis. Leave the opposite side free to carry a different load. Preserve the volume of the shoulder and thigh as they rotate. With a rig, review weights and corrective shapes. With a cage, leave enough edge loops at the armpit, connect the rings through the body and distribute deformation over the surrounding loops before subdivision. Pin the sole against the support after smoothing.
- **Follow the coat across the join.** Use texture coordinates bound to the skin. Check pattern direction, stretch, popping normals and view-dependent highlights. A material seam should follow the approved markings. Avoid abrupt bands around the limb. Keep independent accessories on their own clearance checks.
- **Try to disprove continuity.** Use the actual indexed surface after animation. For a single indexed mesh, pass its trunk vertex IDs, including the shared boundary, and disjoint remaining limb vertex groups to `inspect_skin(vertices, triangles, trunk, limbs)` in [biomechanics.py](../scripts/biomechanics.py). Require full label coverage. Compare shared edge counts with the authored borders. Use canonical adjacency from the authoring mesh if an exporter duplicates vertices at a UV split, and also verify split copies stay together on every pose. Do not weld by proximity to make independent parts pass. Reject a test fixture of separate touching shells even when each is closed. The helper checks connectivity and edge counts only. Check the intended boundary cycles, deformed triangles and the image separately.
- **Review the result in motion.** Inspect side, reverse and oblique angles, with both neutral and final materials. Check the loaded and lifted sides, maximum reach, tightest crouch, silhouette and return to rest. Record the actual displayed skin at multiple locations across each join. Check for degenerate or flipped triangles, self-contact on non-neighboring faces, foot drift and floor penetration. Report the surfaces and poses actually covered. Retain a before/after clip at 1× and include the view most likely to show a remaining defect.

## Coat markings, paws and tail roots

Use this pass when a coloured patch reads like clothing, a pale underside floats, or a brush looks pushed into the rump. Match the existing character and intended viewing distance. Find side and three-quarter photographs of the relevant species in stance and swing. Identify what is fur colour, what changes the outline, and what actually flexes. Reference observation does not grant rights to reuse photos as textures.

1. **Separate pigment from volume.** Inspect a plain material with the art layers hidden. A colour change along the belly normally follows the body surface. Paint it in bind space with a mask that follows the underside across the moving flanks. Look for a rigid lip, a second shadow, projection onto the upper leg or drift as the spine bends. Keep real projecting chest tufts separate where the design calls for them. If the belly and bib share a material, isolate the unwanted component by connectivity before removing any triangles.
2. **Read the paw in silhouette.** Keep the wrist or hock, taper below the joint and the small grouped toes distinct from a single tube with a rounded cap. Compare fore and hind profiles. Check a planted paw, the lift and the forward reach from a low camera. In a red fox, preserve the dark lower legs where present in the reference. Follow each side of the limb with directional fur and a varied transition. Avoid a level ring at the same fraction of every leg. In neutral light, inspect the toe grooves for collapse and recheck support on the final sole after smoothing.
3. **Continue the back into the tail.** When the coat forms one surface, open the rump and bridge its border to the first tail sections. Distribute the change in tangent over adjacent sections and carry the material across them. Drive the remaining sections with the approved inertial chain. Check a moving rear three-quarter view and a deep bend for a notch, flattening, twisting or a visible collar. Do not let a hidden guide stand in for the displayed brush.
4. **Prove the specific join.** On an indexed skin, include the tail as its own region in `inspect_skin`. For each expected ring, collect the actual index pairs separating the two face regions. Run `closed_border(edges)` from [biomechanics.py](../scripts/biomechanics.py) separately per ring. Check the intended vertex set and edge count too. Two separate loops can have the right total count. Check the deformed mesh for narrow folds, self-intersection, ground and obstacle clearance. Sample the visible root, middle and tip against the reference movement. Keep a normal-speed matched crop and a continuous gameplay view.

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
