# Binding, motion and exportable clips

## Before binding

Protect the accepted silhouette and the original rest pose. Place joints using the supported anatomical or mechanical axes. Keep separate rigid parts attached to a named bone or node if deformation would bend them. Document skeleton hierarchy, bone orientation, scale, expected rest transforms, mapping to game roles and ownership of root movement. Check for mirrored scale and compensating parent transforms.

Pose the hardest movement before naming a finished rig. Establish supporting loops around compressing and stretching sections. Paint broad influences, then isolate each bend. Inspect zero-weight vertices, unintended remote influence, normalization and platform-specific limits. Test a neutral pose, extreme bend and combined twist at the support joint. Compare compressed and stretched sides. Restore the original neutral pose between isolated tests.

| Defect | Distinguish | Verify |
| --- | --- | --- |
| Shoulder caves in | Wrong center, missing clavicle contribution, sparse loops, weights | Raise, reach forward and rotate. Inspect the rear contour and garment. |
| Cuff twists or tears | Weight spill, split seam, missing twist distribution | Turn the palm while holding elbow angle. Inspect both seam sides. |
| Jaw opens through cheek | Pivot depth, mouth interior and incompatible shapes | Blink, smile, speak and combine expressions. |
| Feet slide | Clip travel, playback rate, root/controller ownership, moving support | Compare planted foot to support-local anchors, plus sole distance to ground. |
| Tail or cable hits the carrier | Incorrect root, phase, angular range, collision responsibility | Check rest, acceleration, reversal and settling. |

## Build clips in time

Use [3D animation authoring](animation.md) for blocking, body mechanics, delayed chains, one-shots and local Godot sampling.

Mark contact, load, anticipation, accent, follow-through and return by time in seconds. For a loop preview at least two cycles. Compare pose and velocity across the seam. Preserve a matching final key where the export needs it, then check whether the engine displays a duplicate hold. Compare motion at gameplay speed before judging slow frames. Test interruption and blend from the actual entry states. Inspect the largest screen-space movement and the smallest action signal.

For a rigid hinge verify pivot and local axis before keying. Use intermediate angular samples for complete turns so interpolation retains the intended direction. For secondary motion use a delayed arc and decay appropriate to weight. Use IK for a defined reach or support issue. Decide explicitly which constraints run in Godot and which need baking on a delivery copy.

## Export and playback

Record intended clip names, source FPS, start frame and duration. Compare times with t = (frame − clip start) / FPS. Exporters can rebase a clip to time zero. A working timeline of frames 1–25 at 24 FPS becomes 0–24 after rebasing. Compare the source midpoint at 13 with the delivery midpoint at 12, or prepare a synchronized delivery copy for the same-frame tools. Keep the original. Do not increase position tolerance to conceal time drift.

Inspect the installed exporter's action selection, active action, slots, NLA tracks, sampling, trimming and grouping options. Ensure a channel lands on the intended object and clip. Names can merge independent tracks or split one action. Check material animation in the target renderer. For an unsupported channel use an approved parameter driven by the owning game state.

Fresh-import and inspect selected starting, contact, extreme and end poses. Check the intended Godot skeleton, retargeting profile, root track, looping flags and blend settings. A static scene or an animation name cannot establish playback. Follow [delivery](delivery.md) and [game motion evidence](../motion-quality.md).
