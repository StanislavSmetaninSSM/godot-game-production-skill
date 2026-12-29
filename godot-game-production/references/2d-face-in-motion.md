# Faces during a platformer walk

Use this with [acting details](2d-acting-details.md), [eye readability](2d-eye-readability.md) and [reference pairs](2d-face-reference.md) when a 2D character walks, turns or looks at an object. Keep the existing style, camera, foot contacts and timing.

## Stage the action

1. Make a strip at the actual player size. Include foot contact, compression, passing, high point and the next contact. Check both supporting legs. Keep the ear, jaw, hat and eyes registered to the skull. Let the head follow the movement at the neck. Watch for a gap above the collar at the highest point and clipping at the lowest.
2. Mark ordinary strides, target acquisition, tracking, an intervening blink, reopening, release and return to walking. Only include applicable events. Give the actor a reason to look. Keep the gaze on the path in neutral strides unless the scene calls for a glance. Avoid driving blinks or gaze shifts with a repeating gait phase.
3. Choose a hierarchy appropriate to the art. In an authored sprite sequence, keep a consistent head construction across the walk drawings. A tiny face may need only a few eye states. In a rig, attach the face through the torso, neck and skull. Let each eyelid mask its own iris and pupil. The eye on the far side narrows as the face turns, and can disappear behind the nose in profile.
4. For a new focus, time the eyes and head separately. A quick look can lead a slower nod. Keep the gaze engaged with the object during a held contact. If the character laughs or blinks, check where they look as soon as the lids part. Let the head follow the target away. Preserve the walk rhythm.

## Look down and turn

Match a drawing with the same view, head tilt and action. Compare a line from the inner ear to the nose tip, the eye line, crown to chin, nose to near cheek and the relative widths of the eyes. State the sign convention. Ear-to-nose slope is a projected cue, affected by yaw and design. Never use it alone as a physical pitch angle.

A flat rotation can leave the nose, jaw and foreshortened eye in the wrong relationship. Use another drawing, or project a surface with depth at the brow, nose, cheek and temple. Carry the mouth and both eyes with that surface. Limit stretch, check triangle orientation and compression across the complete movement, and inspect the face against the neck, hair and collar. Precompute expensive recurring shapes outside the live loop where useful.

At a change in view, **remeasure the projected head unit**. Reusing a frontal height can hide excess eye spacing. Compare the new spacing and the projected diameter of each iris at the changed angle. Keep the original acceptance limits. If the action drawing and the portrait differ in perspective, document the remaining difference.

## Match the small face and the portrait

- Measure the width of the far pupil relative to its own full projected iris, and separately compare the near eye. State whether the width comes from the draw path or from visible pixels. Compare the same expression and direction. Inspect catchlights, the amount of white on both sides, and the exposed lower rim.
- At gameplay size, an eye can span only a few pixels. Inspect the actual rendered frames through fractional camera positions. A dark core can vanish between pixel centers even when the portrait looks right. Try a cleaner silhouette, less competing highlight or a small-size variant with explicit optical compensation. Preserve the gaze and lid mask. Report the size difference. Check that the pupil does not become a square, float or flicker. Do not snap the entire head to fix a single eye.
- During a selected fixed-gaze stride, inverse-transform each measured pupil centroid into head space. Report the range there alongside the vertical travel of the head. A pupil that bobs inside the socket with every landing indicates a second motion transform or a sampling problem. Exclude intended glances and blinks from this fixed-gaze test. Check them on their own timelines.
- Save the failed frames before the fix. Verify every tick in both views, show the face and target together at normal speed, and inspect turns, occlusion and holds. Repeat live pacing outside capture. Record the actual number of neutral steps. A brief action does not test a long walking loop.

## Open teaching references

- [ACMI's game sprite lesson](https://www.acmi.net.au/education/school-program-and-resources/videogame-sprites-creating-characters-and-objects/) lays out platformer actions and key walk poses. The [Python and Pygame textbook example](https://www.programarcadegames.com/python_examples/en/sprite_sheets/) selects a walking sprite by travel and direction. Those pose counts are examples, independent of presentation rate.
- [2D Game Art Guru on character animation](https://2dgameartguru.com/character-animation-in-inkscape/) shows head height through a step. Its [game character design lesson](https://2dgameartguru.com/complete-game-character-design-part2/) gives small characters legible expressive features.
- [Godot's cutout lesson](https://docs.godotengine.org/en/stable/tutorials/animation/cutout_animation.html) explains the parent hierarchy and pivots. [Toon Boom on character breakdown](https://learn.toonboom.com/modules/creating-a-rig-template/topic/about-character-breakdown) describes separate eye components and eyelid masking.
- [Animation Mentor's lesson on blinks and eye movement](https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/) discusses focus changes and head follow. Apply the acting principles to the chosen 2D style.

The sampling checks and limits for a specific shot come from its art, resolution and captured evidence.
