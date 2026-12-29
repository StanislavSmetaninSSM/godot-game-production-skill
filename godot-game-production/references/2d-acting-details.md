# 2D-05 · Acting between keys

Before accepting facial acting, [pair each required expression with its original drawing](2d-face-reference.md) at matched head size and check it in gameplay.

Use this pass when a [body in motion](2d-breakdowns.md) still carries a frozen expression, a paddle hand or a rigid accessory. Preserve the approved character, camera, contact ticks and body performance. Work on only the channels the action calls for. Deliberate holds belong in the timing sheet. Avoid a repeating noise track or a blink on every beat.

## Make the intention visible

1. **Mark what changes first.** Write a short sequence such as spot the light, turn, receive, smile, release, look away. Mark the gaze target, contact surface and frames of rest. Choose a consistent local coordinate system for each moving part. Use screen coordinates only for checking final coverage and reading the silhouette.
2. **Prepare source art.** Use the [image adapter](image-generation.md) with the approved [views](2d-reference-views.md). Generate missing intermediate angles or separated components. For a layered face, request clean cheeks, nose, ear and hair with the moving features omitted. Check for residual lines, stray alpha, duplicated angles, changes in jaw width and new accessories. Keep the original prompts, sheets and selection. Retain the painted expression as the model for the new line weight, palette and spacing.
3. **Direct the eyes.** Bring the target into head space. Allow the eyes to lead a head turn and then settle, with a gradual limit on iris travel. Inspect the direction in the actual drawing. A distant target may saturate a linear clamp for most of a shot. Avoid a one-frame reset when the light lands or the character turns away. Register the ear, hat, brow line and chin across the turn. Draw the far eye according to how much of the socket is visible.
4. **Animate each visible eyelid.** Close over a fixed-size iris, clip the entire eye including highlights and leave a single lash shape on closure. Include intermediate closing and opening. Distinguish a quick blink from a smile that lifts the cheeks and holds the eyes closed. Split the audit when a far eye turns out of view. Record that occlusion explicitly. Check the previous and following drawings at every change of angle.
5. **Give the mouth a single owner.** Let the corners lead or follow the jaw. Draw the cavity, teeth and tongue inside the lip boundary. Remove any baked smile before opening. Inspect the cheeks, corners and gap under the nose through closure using the [face checks](face-quality.md). For dialogue also follow [speech animation](speech-animation.md).
6. **Follow the hand from the shoulder.** Confirm the elbow exits the cuff, including on the resting arm. Track the thumb side as the forearm turns. Draw the palm plane and change the knuckles, finger lengths in projection and fingertip arcs around it. Stagger the digits according to the grasp and the release. Check at least one finger and the thumb relative to the wrist after undoing palm rotation. Watch for pinched joints and a detached cuff. Use [arm gestures](arm-gestures.md) for the complete reach.
7. **Inspect contact in the picture.** Compare the object's actual boundary without glow and the hand without the object. Use the same camera and sample every held tick, plus entry and exit. Check the nearest relevant edge along the contact normal. Isolate the intended contact patch. Exclude the thumb when testing palm contact and include the thumb pad when it presses a button. A prop assigned directly to a palm marker can report perfect contact even when the art is displaced. Test a shifted drawing with the marker unchanged.
8. **Give cloth a length and an attachment.** For each loose end mark the pin under the collar, bend, hem and fringe. Drive a strip along linked sections with independent tangents, delay and damping. Use actual root motion and wind as inputs. Fix segment lengths, check the width and depth order and keep warm-up outside the performance. Verify the root against the garment, then compare changes in tangent near the root and tip. A moving tip alone also passes for a rigid rod. For a distinct impulse compare onset and peak ticks, or use the peak of the root-to-tip cross-correlation for a longer nonperiodic shot. Inspect the curves for misleading periodic matches. A bend track alone cannot establish lag. Check each end against the other for duplicated motion. With wind disabled expect residual movement to decay. See [secondary motion](secondary-motion.md).

## Check the close-up

For moving eyes also run the [paired eye check](2d-eye-readability.md). A fleck of iris color or an intact rig channel can pass the motion check when the pupil has disappeared. Compare the actual pupil in the gameplay render with the direction measured in the portrait at the same tick.

Register the portrait camera to a stable socket. Check all four edges at both ends of the shot and at maximum travel. Keep the painted background under the entire viewport, including during camera limits. Apply the same transform to particles and shadows, or cull offscreen effects. Measure features with the final clamped camera. Compare the portrait with the unmodified gameplay view at identical ticks.

## Keep rendering costs visible

If the interval log shows spikes after the final wait, check whether the canvas still submits many shapes at that point. In a fixed-size Godot scene, try drawing the actor and background in a native-resolution 2D SubViewport before the main viewport's compositor runs. Preserve antialiasing and the original camera. Submit one unfiltered copy without scaling. This costs an extra render target and may affect input routing. Compare each raw draw at the same tick, check controls and the first frame, then measure again in a separate window. Keep failed runs. Record visibility, focus and always-on-top separately. A pinned test cannot establish that an obscured window is stable.

## Check local movement

Choose tracks, units, tolerances and inclusive windows before evaluating the final sequence. Derive tracks from rendered landmarks or the actual drawing operations. Report how each was obtained. Do not use an intended state label as proof of a visible contour.

Run `python scripts/detail_motion_2d.py plan.json draws.json`. Both inputs are JSON. The plan below covers a gaze shift and one visible eye during a blink.

```json
{
  "ticks": 7,
  "moves": [["look", 0, 3, 0.6, 0.35, 3]],
  "blinks": [["lid", "iris", 0, 6, 0.4]],
  "bounds": [["seam_px", 0, 6, 0, 1.5]]
}
```

Supply one object per draw in a JSON array, in order from integer tick 0. A row could be `{"tick":0,"look":0,"lid":1,"iris":23,"seam_px":0.5}`. Values must be finite scalars. Use empty arrays for unused groups and provide at least one check.

- **moves** takes a name, first and last tick, signed minimum net change, maximum absolute change per tick and minimum number of moving intervals (at least two). Use separate windows for the outward and return strokes and for changing direction. Examples include normalized gaze, lip aperture, fingertip height in hand space and tip angle minus root angle in unwrapped radians. Counted changes must exceed 1e-8. This check does not prove monotonicity or natural acceleration.
- **blinks** takes a lid channel, visible iris amount, first and last tick and maximum aperture step. Normalize lid opening to [0,1]. Both ends must be at least 0.9 open. Require one continuous closure at or below 0.02, a partial opening on each side, no iris at closure and some iris at all fully open samples. Use only on a visible eye with this design. Inspect actual lash and glint masks separately.
- **bounds** takes a channel, first and last tick, inclusive minimum and maximum. Useful for drift and attachment error. The script reports per-window measurements and failed rules. Exit codes are 0 for a pass, 1 for failed checks and 2 for malformed inputs.

Challenge the result by freezing fingers while the shoulder moves, leaving an iris on a closed eye, rotating a rigid strip or replacing a reach with one jump. Compare full-speed gameplay, small scale, silhouette and a stabilized close-up at matching ticks. Check the [frame clock](2d-smooth-motion.md) in a separate uncaptured run. This diagnostic measures supplied channels. Keep image inspection, contact measurements, cloth lag and window timing as separate evidence.
