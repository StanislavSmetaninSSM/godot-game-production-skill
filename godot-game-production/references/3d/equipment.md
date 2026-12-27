# Held weapons, draped cloth and hanging hardware

Use the relevant sections when building or diagnosing a 3D performer. Start with the reported failure and the same pose, speed, camera and light. Keep the accepted design, both hands, weapon dimensions and garment coverage. A review request permits observations only.

For [strikes and blocks](combat-animation.md), check the elbow silhouette and the working edge against the moving target even when the hand and handle agree.

## Fit before rigging

From the [registered views](reference-views.md), add close views of the gripping side, thumb side, inside of the wrist, rear clasp, layered fold and hem. Establish which parts are sewn, pinned, hinged, sliding or free. Draw the body under the armour. Record the load path from each accessory through its fastener to the supporting bone. Plan visible seams, silhouette and clearances in model units. Resolve ambiguous intersections in profile and rear oblique before adding tooling or ornament.

Block one difficult assembly in its actual pose. Test maximum reach and a compressed pose with both legs advancing in turn. Include turns, action blends and interruptions where supported. Flex each joint separately. Check weight sums, unbound vertices, the export influence limit, left/right isolation and the opposing thumb. Keep plates rigid where intended. Overlap cuffs and underlayers enough to cover the joint through motion.

During [humanoid locomotion](../humanoid-motion.md), settle footprints, trunk and shoulder counter-rotation before adding the equipment response. Compare the hand path relative to the shoulder with and without the load. Preserve the leading foot and weight transfer when adjusting the grip. Give a heavy weapon a plausible restrained swing and follow-through. Keep the unloaded arm from mirroring its restraint.

## A grip can stay attached and still be wrong

- Declare hand, gesture, contact interval, direct or reverse grip, blade and edge directions, clearance and allowed wrist angle for that action. A lowered walking carry, raised guard, thrust and reverse dagger need different targets. Calibrate from the actual hilt, independent of the moving socket. For a straight sword the positive axis runs from pommel through guard toward the point.
- Build the palm and finger wrap around the handle cross-section. In a forward grip the index lies nearer the guard than the little finger. Check their **signed projection** along the hilt, including a mirrored performer. Inspect finger pads, the thumb opposing them, knuckle clearance, guard, pommel and forearm from both sides. Keep the centre of the grasp between guard and pommel throughout the hold.
- Align elbow, wrist and palm first. Compare elbow→wrist with wrist→grasp centre on the hand. Also track palm orientation and pronation visually. This positional angle cannot measure axial twist. Adjust shoulder, elbow pole and forearm roll, then refit the hand. Moving the weapon alone can preserve the same broken wrist.
- Compare an independent grasp landmark on the glove with the weapon's handle centre, plus direction to the point and transverse edge. Sweep the entire blade and guard against the body, front cloth, nearby gear and scenery between samples when necessary. Test the lowest tip against the actual support plane.
- Keep one driver. Let the weapon follow the primary hand during a carry. Solve a [support grip](runtime-ik.md#two-hands-on-a-moving-weapon) from the evaluated weapon. Respect attachment, transfer and release windows. After [retargeting](retarget.md), sample the final mix and IK on the same tick. Check finger order and edge roll again after mirroring.

## Diagnose a disappearing fold from the inside out

1. Isolate the body, back plate, main panel, folded lip, braid and shoulder fasteners. Use neutral and final materials plus a rear view with one layer hidden at a time. A positive back-to-panel gap can coexist with the entire lip **behind the panel**. Check back→panel, panel→fold and fold→trim separately, including gaps between pins. Also rule out flipped normals, culling and coincident faces.
2. For a sculpted fold, continue one grid across the ridge. Place the trim on the actual triangulated surface using stable vertex or barycentric anchors. Follow the same deformation along the whole seam. Check the centre of the trim against its intended embed depth and the exposed outer rim separately. For a free flap retain two surfaces with thickness, shared seam constraints, ordering and self-contact. Preserve the approved width, length and folds.
3. Bind the top to the shoulder or chest at actual attachment sites. Match strap ends to the moving panel and pin the studs. Distribute leg and torso influence through several rows. Couple adjacent columns so a single guide cannot form a spike. Give the free hem inertia, damping and a length budget. Use the [secondary-motion](../secondary-motion.md) solver with a warm-up. Separate the trailing leg and heel envelope from the leading knee and front tabard.
4. Resolve the body first, then cloth, then supported pieces. Limit stretch and correct contacts against the swept surfaces. Reapply pins and check order after smoothing, decimation, skinning and import. Track both triangles of each vulnerable cell against an independently transported outward normal. Inspect side seams and the underside during the worst bend. For a deliberate overfold use a local transported frame and a separate self-contact check.
5. For a bell, simulate the belt anchor, chain, shell and clapper in sequence. Feed in root travel and acceleration once, including starts and stops. Give each hanging part its own pivot, length and damped response. Check the first and last rings, full chain reach, shell rigidity, clapper arc, clearance to other bells, armour, fabric and hands. Preserve intentional strikes. A decorative chain between two anchors needs its own sag and length check. Recompute attachments after filtering. Reject a free-floating or motionless load even if the ring gap is zero.

## Screen measured tracks

Use [equipment.py](../../scripts/equipment.py) with NumPy on observations from the project. Put the skill's scripts directory on the import path. The helper reads arrays supplied by the caller. It does not collect meshes, solve collisions or accept a build.

Freeze the first tick, expected count, site list and bounds **before** capture. Keep the complete contiguous interval of at least two ticks. Use one coordinate frame, one distance unit, degrees and squared distance units for projected area. Sample final world transforms after pose evaluation. Apply skinning to actual surface probes with the exported weights and bind transforms, including any shape changes. Validate against rendered frames. Keep solver targets separate from measured points. For example, obtain the world hand frame from `skeleton.global_transform * skeleton.get_bone_global_pose(hand_id)`, then transform a palm offset fixed on the glove. Obtain the grip point from the evaluated weapon transform and its own hilt offset. Use the basis only for direction vectors. Confirm bind axes against the mesh before trusting bone names.

On a dense grid work in groups of sites across the full interval. Preserve the site manifest. Record off-silhouette rays separately from valid pairs, inspect the exposed contour from another angle and resolve unexpected misses before accepting coverage. A ray can hit a triangle even when no vertex is nearby. For a sewn trim use that triangle's three animated vertices and the original barycentric coordinates.

```python
from equipment import grip, joins, layer, patches

window = dict(first=start_tick, count=expected_frames)
hand = grip(ticks, **window, **landmarks, **carry_limits)
lip = layer(ticks, **window, sites=seam_names, inner=panel, outer=trim,
            normal=outward, min_gap=embed_min, max_gap=embed_max, max_slide=slip)
fold = patches(ticks, **window, sites=cell_names, quads=cells,
               normal=transported, min_area=area_floor)
rings = joins(ticks, **window, sites=ring_names, parent=chain_end,
              child=bell_eye, max_gap=pin_error)
```

- For one held straight weapon, `landmarks` supplies [ticks, 3] XYZ points `elbow, wrist, palm, handle, index, little, tip, floor` and vectors `edge, aim, edge_goal, up`. Use corresponding knuckles, the local ground point below the tip and its upward normal. Give a signed transverse direction on the actual blade and an independent one on the target. The edge check compares their directions after removing the respective lengthwise components. Supply `order` ("forward" or "reverse"), positive `min_order`, `max_bend, max_gap, max_aim, max_edge, min_height` in `carry_limits`. For curved blades, hafted tools or changing hand positions define the relevant local axes, stations and windows separately.
- Other calls use named tracks [ticks, sites, 3]. Supply outward vectors from independent reference patches. Pair corresponding material locations on sewn sections. For sliding layers find the underlying surface along a valid local direction every tick and keep the intended tangential tolerance. A missed ray needs investigation. Run separate passes per relation and thickness band. Use `joins` for coincident attachment points. Restrict allowed sewn overlap to declared seam regions.
- `cells` is [ticks, sites, 4, 3] in outward perimeter order. Use corners 0,1,3 and 1,2,3 matching the actual diagonal. Rotate indices for the other split. Set a positive projected area floor appropriate to the cell size. For heterogeneous topology group similar cells or check individual triangles directly.
- Invalid coverage or directions raise `ValueError`. Each metric reports its worst value, tick and applicable site, plus inclusive failing spans across all sites. A false `clear` requires inspection. Recheck both sides of every failing span. A true result covers only those measurements. It cannot detect unsampled collisions, rhythm, weight or expression.

## Deliver and replay

Reopen the [editable bake](blender-bake.md). Preserve one time base and root path. In Godot compare evaluated poses with the source across the whole take. For a long walk check varied support durations, heel-to-toe roll and competing arm motion with the weapon's weight. Review at 1× with a continuous camera and a second close pass. Keep isolated inspection angles in still mode. Check position, angle and FOV continuity on every playback camera. Retain matched before/after frames for the reported pose, including the back and grip.

Separate the recorded movie from [window timing](../motion-quality.md#standalone-windows-presentation). When replaying the same clip for capture, compare sampled bone names and transforms with the measured run. State which secondary motion was baked and which responds to the current world. Changing a carrier, terrain, speed or animation can require a new solve and a new contact pass.
