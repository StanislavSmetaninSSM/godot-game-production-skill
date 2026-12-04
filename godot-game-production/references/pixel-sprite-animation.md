# Pixel sprite animation

Use this during 2D production for character sheets whose eyes, silhouette or overlapping parts depend on individual pixels. Work on the approved character at the size players see.

## Establish scale and facings

Use the design art for identity, costume and props. Take head construction, eye treatment, limb proportions, line weight and step cadence from the approved style reference. Place a standing pose beside a comparable character on the same floor at the same camera zoom. For the first actor, use the approved gameplay target and a known tile or world dimension. Compare foot-to-crown height and torso width. Measure the space occupied by ears, tails, a cloak or a weapon separately. If a wide tail fan squeezes the body, restore the intended body scale and give every cell enough shared padding for the swing around a common foot pivot. Respect the consumer's actual cell limits.

Check representative front, side and rear poses before multiplying frames. At play size, compare the eye clusters' width, height and spacing within the face against the same facing in the reference. Check that an eyelid or iris still contrasts with pale skin and that the weapon visibly meets the hand. Use the view that exposes a many-part silhouette to establish its count and shapes. A fluffy tail should have enough width through the middle to read as fur when only its tip projects past a neighbour. In profile, let nearer forms hide farther ones as they do in the style reference. Follow visible tips through the step and check where each passes behind another shape.

## Build and test the motion in body coordinates

Start from a checked pose for each facing. Keep the eye clusters with the head, the grip with the hand, the feet on their contact path and the roots of flexible parts attached to the torso. Give tails, braids or cloth the secondary motion called for by the brief. Move their shading and outline together. A correction to a stable gaze or silhouette can otherwise freeze the very motion the player asked to see.

Align the phases on the head. For a steady expression, compare the iris and eyelid pixels across steps, including their size and position within the face. For a blink or gaze change, follow the intended eye poses.

Align on the hips to inspect the tails. Track the root and an identifiable tip through the ordered exposures. For example, if the hips and tip both rise one pixel, their vertical separation is constant. If the hips rise one and the tip rises three, the tip rises two relative to the hips. When several parts should follow through separately, compare at least two visible tips against their roots and each other. Look for the intended differences in travel or reversal timing across both steps and the wrap. Check both axes and choose the amplitude from the approved rhythm.

## Repair a flickering overlap

If pale fur eats a dark braid edge on one step, compare that area across body-aligned frames. Trace the visible braid and its entire shared outline into the foreground mask. Complete enough hidden fur behind it to cover the swing. Move the fur fill and its own outline behind the braid, then composite the foreground in pose. Decide shared pixels by the shapes and depth order at that facing. Hair and fur can share every palette colour. Recheck every phase that uses the corrected mask, including the opposite step.

## Inspect the delivered loop

Play the consuming animation's actual exposure order and durations, including repeated poses and the wrap, at gameplay scale and speed in the scene. Use integer nearest-neighbour enlargement for frame-by-frame diagnosis. If a GIF or other preview is delivered, decode it and compare its displayed frames with the atlas on the same pixel grid. Fractional resizing of the preview alone can make a stable one-pixel line flicker.

Give the independent reviewer the final loop, its facings and the reported defect. Have them follow the same tip and foreground edge through each transition, then watch the whole character at play size. Inspect disappearing tips, detached dark pixels, new transparent holes and doubled outlines in context. Compare against the standing pose and intended occlusion before filling a gap. Keep the source/preview findings distinct from observations made in the Godot build.
