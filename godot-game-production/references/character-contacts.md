# Character contacts and garment occlusion

Use this pass for parts of the **same character** that can overlap as the pose changes. Secondary motion, IK and body motion each keep their own history. A valid chain, a working floor collider or a stable attachment says nothing about the surfaces around it. Include rigid parts that never enter a strand solver.

For an apparent break between two moving parts, also run [limb junction checks](biomechanics.md#check-the-junctions-including-both-ends-of-every-limb). Check the complete rim and the rendered seam alongside the underlying attachment.

For a 3D cloak, check [back, panel, fold, trim and fasteners](3d/equipment.md) as separate relations. Keep the 2D occlusion path below for painted layers.

## First make a pair list

For each pair record the owner, spaces, surfaces or canvas items (including tips, hardware and lining), intended relation by view, contact thickness, any permitted sewn overlap, and the observation that will fail. Distinguish:

- physical separation of two 3D surfaces,
- intentional overlap in the image with a required front layer,
- regions allowed to join under a socket or seam,
- gameplay contacts that stay in the physics controller.

Check the rest pose, hardest pitch and yaw, both turns, crouch, recoil, wind reversal and recovery. Find failing frames in the original asset before adjusting it. Reuse the same cameras and base animation after correction. New art or changes to the turn angle invalidate a simple before/after comparison.

## Preserve the outside layer first

Write the inside-to-outside order for each region. For example, a neck supports the scarf, cheek locks lie outside both neck and scarf, and their roots join the face. Distinguish roots from free lengths and the face surface from the neck. Record which seams must stay connected, the size and silhouette of protected pieces, the movement range and which joint can yield. Establish a reference in the undeformed bind frame before applying any solver.

A pairwise gap can pass after squeezing the cloth or driving a tuft into the face. A triangle crossing test also misses complete containment. Reject both. Check **signed** outside distance to the underlying skin, all adjacent volumes and rigid trim, including after each correction. Use a correctly oriented closed surface, an enclosing convex proxy or a verified support plane. Check the interior of faces as well as their edges. A separating plane must put the objects on their **intended** sides. Verify that the base remains seated. Include negative controls for a buried but non-intersecting tip, lost volume and an unattached joint.

Prefer fitting the rest shape or adjusting an allowed articulation with the entire protected shape intact. When one layer has to remain rigid, the optional helper can find an outward translation. Use a plane supporting the whole obstacle in the common frame. For every protected part collect its fully posed points in that same frame. Supply a unit axis along the anatomical travel, plus the available distance in scene units.

```gdscript
var lift := pair.outward_travel(posed_points, outside_plane, axis, margin, budget)
if not is_finite(lift):
    return false
joint.position = authored_origin + axis * lift # common frame is the joint parent
```

Use a fresh authored pose each tick. A zero result is valid. For multiple planes with positive gain along the **same** axis take the maximum required travel from the same starting pose. Check every constraint again on the final pose, including attachments, curvature, upper clearance and the other side of the turn. A fixed travel axis cannot resolve every surface arrangement. Refit the rig or use a verified corrective if the budget is exceeded. A plane models a local bound, not the whole character.

Compare free length, cross-section, volume, endpoints in the attachment frame and visible coverage against the source. Reject shrinkage, disappearing tips, thread-through and floating roots even when numerical gaps pass. Re-run the original failing pose sequence alongside any retimed motion. For a rigid part, verify unchanged vertices **and** a unit, orientation-preserving transform. Inspect both profiles and a continuous close-up.

## 3D · protect the final surfaces

Build the base pose, apply IK and secondary motion once, then resolve local contact and read back the final geometry. Use continuous fitting, skinned correctives or appropriate colliders on articulated rigs. Avoid competing writers. For a strap that can wrap around a body, use multiple colliders, thickness, swept tests, segment and triangle checks, plus a clear fallback on failure. Check fast passages between samples. Projecting a few endpoints cannot make a sheet collision-free.

Only use compression where the art contract allows both pieces to yield within measured bounds. For a **locally separable pair** such as compressible cheek fur meeting a collar, [character_contact.gd](../scripts/character_contact.gd) can apply a smooth unilateral stop to each side. Pick a shared plane following the contact patch, with a normal pointing from cloth to fur. Fit it to preserve volume, folds, anchors and rigid jewelry. The two local planes must represent the same plane in the same units. The examples below assume orthonormal transforms, a common parent and two small triangle meshes. Bind once to immutable rest meshes, keeping unrelated surfaces separate.

```gdscript
const Pair = preload("res://character_contact.gd")
var fur = Pair.new()
var band = Pair.new()

func bind_pair(cheek: MeshInstance3D, collar: MeshInstance3D) -> bool:
    return (fur.bind_mesh(cheek.mesh, PackedInt32Array([0]))
            and band.bind_mesh(collar.mesh, PackedInt32Array([0])))

func fit_pair(cheek: MeshInstance3D, collar: MeshInstance3D, patch: Plane) -> bool:
    var a = fur.resolve(cheek.transform.affine_inverse() * patch, 1, 0.003, 0.030)
    var b = band.resolve(collar.transform.affine_inverse() * patch, -1, 0.003, 0.030)
    if a == null or b == null:
        return false
    cheek.mesh = a
    collar.mesh = b
    return true
```

The plane normal must be finite and unit length. The gap is the total target clearance. Each side reserves half. Softness controls the positive-distance band in which compression begins. With signed distance h from the reserved boundary and softness s, h ≥ s stays fixed. Otherwise use s²/(2s − h). Value and first derivative match at s. Vertices on one side of a plane guarantee their linear triangles are also on that side. This proof requires **all** vertices of **both** final surfaces, with no subsequent displacement. Rigid pieces on either side need their own checks. Verify thickness in world units and inspect silhouette, texture stretch, gaps and flipped faces. If a pose fails, log the pair and use a verified fallback for both meshes together.

This CPU example rebuilds simple ArrayMesh surfaces. It assumes static source topology, finite data and rigid transforms. Do not use it to preserve LODs, custom buffers, skinning, blend shapes or material displacement. Check render cost on target. Split out the contact patch, use a baked corrective or move the same constraints to a validated deformation pass if throughput drops. Avoid flattening long tufts against a plane where a curved collar needs custom geometry. This example provides neither self-collision nor a continuous dynamics solver.

## 2D · cover the right pixels

Set depth from the character's turn or camera-relative pose. Keep a single owner of that view state, including turns through the back, holds and reversals. For noisy angles use distinct enter and leave thresholds. Where a whole sheet would pop across the character, use overlapping panels, a moving mask or authored transition drawings.

In a flat stack of sibling CanvasItems, put straps and buckles above the profile cloth and below the rear cloth. Leave hair on top. For example, with hardware at 10–12 and locks at 16–17, call:

```gdscript
var ok = pair.place_cover(cape, [strap_a, strap_b, pin_a, pin_b],
        [lock_a, lock_b], back_view, 2, 13)
```

Instantiate `pair` from the same helper. Check the return value. The helper changes only the cover's Z index after validating both arrangements. Use ordinary siblings under one canvas, without top-level items, Y sorting or mixed relative modes. Ensure effective Z indices stay distinct after inherited offsets and clamping. Declare arm, body and lining positions separately. Keep hidden straps simulated. Opaque pixels hide only what they actually cover. Edges and holes can reveal moving ends. A mask or split geometry is required where one item alternates over and under on the same frame.

## Prove both cases

1. Track every declared pair through the whole pose sequence. Measure the signed gap or triangle intersections from final surfaces in one space. Inspect opposite views and the worst frame. Keep the original failure as a negative test.
2. For coverage, capture the final image and a matched control with only the under-layer removed. In an opaque interior they should match. Require visible differences where ends emerge and in an exposed view. Account for antialiasing, holes, transparencies, shadows and other occluders. Check pins separately. Z numbers alone can encode the original bug.
3. Reject gaps in the measurements, non-finite inputs, missing parts, a frozen pose, a clamped turn or incorrect layer order. Recheck sockets, unchanged motion, silhouette and [live cadence](motion-quality.md) separately. State which pairs, views, sampling rate and exceptions were actually covered. Never declare untested pairs clear.

## A sleeve, glove or boot looks empty

Check the painted opening even when every socket and floor marker is correct. An opaque ellipse painted on a complete boot can hide the leg behind the dark interior. The same problem occurs at glove cuffs and collars.

1. Draw the order at a section through the opening. Keep the rear lip behind the incoming fabric, carry the fabric into the opening, then overlay the near lip. Preserve the outside volume, contact pivot, decoration and original pose. Shrinking a garment or filling a hole with a flat patch does not create a connected limb.
2. In 2D mark the inner rim and front arc in each view. Transform them through the actual boot, including mirroring and roll. Bend and gather the existing trouser folds toward that opening from the knee. Extend the hem a little beneath the front arc. Use a split drawing or a mask in the opening's own space. Keep atlas neighbours and hidden leg layers out. For 3D inspect the same cross-section with real meshes, both sides of the opening, deformation and depth.
3. Test both limbs separately through the complete turn and again in the final composition. More than one side can look correct in profile and fail from behind. Inspect a band above the rim, inside the opening and across the front lip. Verify continuous cloth, retained leather and no background leak or exposed empty cavity. Use temporary material IDs for similar colours. If sampling by colour, calibrate against both materials under the actual lighting. Keep a failing original sample. Compare the silhouette, folds and all contact markers after restoring the outfit and props.
