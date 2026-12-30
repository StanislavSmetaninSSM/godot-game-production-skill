# Falling and getting back up in Godot 4

Use for a character whose control moves from animation or input to physics and back. Prepare a separate fall scene before integrating combat. For a 3D rig choose PhysicalBoneSimulator3D under Skeleton3D, align body and joint offsets at rest, limit knees, elbows, shoulders and neck. Use coarse collision solids and keep non-participating ornaments out of the simulation. Verify a bend in both directions. Tune fall mass and damping on the actual slope. In 2D the same ownership rule applies to jointed bodies and a swept 2D controller shape. The supplied clearance helper is 3D only.

## One owner per tick

1. Drive the animation normally. Record the world transform of the pelvis and each joint before release. On the physics boundary stop every pose writer, disable the motor collision and transfer velocities. Start the simulator once, then apply any external impulse once. Do not start a new simulator on every contact.
2. Let physics own the pose until motion is sufficiently slow and the character has support. Capture the **current world pose** before stopping the solver. For a PhysicalBone3D the corresponding bone frame is its global transform times the inverse body offset. Check it against visible markers. Derive parent-relative rotations from this pose. Never reset the skeleton or position to the spawn point to perform the handoff.
3. Test both the end capsule and the path from the fallen position. Reject a missing floor, excessive slope, low ceiling, overlap or a wall between two individually legal positions. Preserve the fall when blocked. Recheck the world after the obstruction clears. Restore motor collision and input only after the final pose fits.
4. Choose a side, face-up or face-down recovery by orientation and available space. Match the recorded pose on the first frame, tuck the legs, brace, shift weight over the foot and extend. Keep joint lengths fixed. Inspect every limb during the arc, not just the pelvis. If upright clearance or the swept path changes, stop before contact and replan. Test a real input after the blend.

## Static-world helper

Copy [recovery.gd](../scripts/recovery.gd). Make one instance per character. Call `configure(radius, height, world_mask, maximum_distance)` with a +Y upright capsule and a mask containing the world only. Check the result. All lengths use world units. On `drop()` success release animation to physics. After settling, call `begin_rise(space, world_pelvis, candidate)` in the physics step. Only X and Z of the candidate are used. The support has to be within reach of the actual pelvis. A failed call leaves FALL unchanged. A success selects `feet` and enters RISE. Call `resume()` after the validated blend.

The helper checks an upright capsule at the destination, a vertical then horizontal sphere sweep for the pelvis and one floor sample with normal Y ≥ 0.8. It assumes a static world during the rise. Its sphere must fit at the fallen anchor. It cannot prove clearance for a different path, narrow ledges, moving obstacles, arms, a large helmet or a long weapon. Add support rays under both feet, sweep the actual limb paths, reject unsafe alternatives and repeat before handing back control. Start overlaps require an explicit overlap query as a motion cast alone can miss them. Keep a blocked attempt off the animation path entirely.

## Acceptance

Fall on stairs, sideways on a slope and by a wall. Obstruct one attempt and clear it later. Record real physical-bone simulation flags, world pelvis, joint gaps, driver writes, controller position, clearance and return of motion each tick. Compare the frame on both sides of the handoff. Check control after recovery, not just a standing pose. Negative controls include a reset to world zero away from the origin, two writers, missing frames and a free endpoint hidden behind a thin solid wall. Repeat on a differently proportioned rig. Record fixed-step frames separately from live window timing.

[PhysicalBoneSimulator3D](https://docs.godotengine.org/en/stable/classes/class_physicalbonesimulator3d.html) · [PhysicalBone3D](https://docs.godotengine.org/en/stable/classes/class_physicalbone3d.html) · [Space queries](https://docs.godotengine.org/en/stable/classes/class_physicsdirectspacestate3d.html)

## What to measure on the rendered body

A solver may keep the capsule clear while the sole or mitten passes through the floor. For primitives, project the actual oriented ellipsoid or capped cylinder onto the support plane, including nonuniform scale. For a step, also check its finite footprint, riser and edge. Log the lowest named part, signed distance, duration and the corresponding pixels. A floor plane alone cannot prove stair contact. Adjust joint placement and collision proxies first. During an authored transition, solve the bracing arm and minimum support height before finalizing the root. Check the arm is close to the ground during weight transfer and that a blocked attempt never starts that transition. Treat solver penetration during an impact separately from persistent clipping in a driven pose. If extra physics substeps are needed, measure the whole live scene again.

## Separate the limbs and isolate the rejection

Check opposite knees, shins and boots in 3D through the physical fall **and** the animated recovery. Exclude directly connected joints as needed, give opposing legs compatible layers, and keep enough heel and toe volume on the collision shapes. If the feet end up crossed, allow one knee to flex before the other. Inspect the resulting silhouettes in a second projection. A center-distance alarm catches severe overlap but cannot certify full mesh clearance. For a hand brace, measure the palm and finger surfaces separately from the forearm. Log any correction between the last simulated pose and first authored pose.

When testing a thin wall, prove the destination fits independently from the far side before trying to reach it from the near side. Repeat far from the world origin. Never skip a sweep on the basis of a relative comparison of two world positions.

For steps, include the trim in the measured edge. A boot can clear the lower floor yet intersect the upper corner. In a side section of a straight step, project each oriented primitive onto outward normals spanning the tread and riser. Use its true projected radius. A positive minimum projection from the corner on any one of those axes proves separation of that primitive from the solid quadrant. If no axis separates them, inspect and refine the test. Check each step and each frame of the rise. When needed, move the selected stance away from the edge, retime the hand brace and rerun the path checks.
