# Character art in motion

For 2D faces, [original-to-render comparisons](2d-face-reference.md) are required. Include the expression sheet and the actual game camera.

For protected identity cues across poses and revisions, see [artistic revision checks](art-review.md).

For drawn eyes compare the painted reference with the moving [eyes in both cameras](2d-eye-readability.md). Watch the far eye when the head turns and when the gaze reaches its limits.

Use for a new or revised character, missing features, inconsistent views, expressions, silhouette changes or a mismatch between pleasing art and stiff or broken movement. Work at the smallest supported gameplay scale as well as close up. Keep the existing [visual contract](visual-contract.md), [asset procedure](production-assets.md), [capture comparisons](visual-quality.md) and [motion review](motion-quality.md). This guide grants no approval or generation authority.

## Describe what must survive

For drawn 2D actors, start with the [whole figure in two poses](2d-character-design.md). Repeat the comparison after replacing parts or changing the camera, import scale or rig. Matching two sleeves to each other alone can preserve the wrong proportions.

When different drawings describe one actor, use the [2D reference sheet procedure](2d-reference-views.md) to compare build, costume, expressions and hand construction across the set.

Use the approved images. Add a compact character row to the existing work record before detailed animation. Separate observed traits from chosen tolerances. Keep one annotated neutral view and the extreme views. Repeat for each materially different character or style.

| Question | Evidence to keep |
| --- | --- |
| Who is this at play scale? | Height in pixels, head/body ratio, contour breaks, eyes or alternative landmarks, relative spacing, hair mass, emblem, handedness and asymmetric costume details. |
| What changes with the view? | Near and far side identities, projection of face and limbs, gaze direction, occlusion order, which features remain visible and for how long. Include rear views if used. |
| What changes with expression? | Eyelids, brows, mouth corners, cheek volume, expression onset, apex and release. Distinguish a blink, a wink and a lost eye. |
| What carries force? | Shoulder, elbow, wrist, fingers, grip, support geometry, load direction, extension limits, centre of mass and recovery. Include contact shadows or deformation if designed. |
| What makes the style legible? | Relative values against the busiest background, palette landmarks, line or pixel weight, intentional exaggeration, brush grain, material response, lighting and allowed holds. |

A strict profile can hide the far eye. A three-quarter face that still shows the far cheek usually needs a readable second eye. Move the nose, brows, hairline, mouth and accessories consistently with the head. A sliver caused by scaling a single feature through zero while the face stays frontal is a defect. For a mask, cyclops or animal choose the landmarks its design actually uses. Never impose a human face template on the cast.

## Build for the chosen visual language

- Inspect the approved concept and comparable in-game view together. When bitmap generation is suitable, follow [image generation](image-generation.md) and the active adapter for references and for usable production textures. Retain the images, prompts, identity constraints, asset provenance, consuming nodes, import settings and actual runtime captures separately. A design sheet alone cannot demonstrate integration. Preserve approvals when a new view would decide a previously uncovered visual question.
- For a drawn rig, keep overlap under joints. Separate near and far limbs, hands, tool, hair, eyelids and attached props where motion requires it. Set pivots from anatomy. Align both ends of each visible connection in the extreme pose. Use [2D rigging](2d-rigging.md) for contacts. Use authored alternate views for turns that reveal new surfaces. For drawn frames preserve volume, lead limb and asymmetry across drawings. For pixel art inspect native pixels and [cycle seams](pixel-sprite-animation.md).
- For animal coats, compare the markings with the neutral silhouette. Check fur along the underside, the blend into the tail and the loaded paw from both sides. Use [coat markings, paws and tail roots](biomechanics.md#coat-markings-paws-and-tail-roots) for a separating belly patch, a visible tail collar or feet that read as boots.
- In 3D inspect face deformation, normals, skin weights, eyelid penetration and mesh intersections from the actual cameras. Recheck outlines, materials, attachment sockets and distant detail levels under gameplay lighting. Use projected markers after all modifiers. A clean bind pose cannot establish this.
- Test a rough moving assembly before detail multiplication. Inspect normal speed, consecutive stills around each critical instant and a silhouette against light and dark. Include the worst background, edge of camera, fast reversal, overlapping effects, idle, contact and return. Check both sides without silently mirroring asymmetric markings. Verify that ears, fingers, tips and props stay legible and that secondary motion does not conceal a held torso.

For living bodies, flag separate shoulder bulbs, rigid hip contours or a ring of texture sliding across the flank even when the limb never detaches. Check [continuous skin](biomechanics.md#continuous-skin-for-organic-characters) in an untextured view as well as final lighting.

## Compare the picture to the action

Write expected coverage before evaluating the final run. Drive a reproducible command sequence. Log actual pose markers, command, accepted event, contact, affected object state and feedback on one clock. Include a near miss or blocked contact. Check anticipation, impact and settling on the actual final render with effects and foreground enabled. The contact owner must trigger the reaction. Check the gap or penetration against an independently sampled contour of the actual surface, including its finite ends. Comparing a tip with a contact point derived from that same tip can hide a miss. Inspect a second pass without the impact flash when effects obscure the touching edges. Include the last-to-first step in looping pose and prop measurements. Compare a clean diagnostic view only to attribute a defect. For 60 Hz use [real-time observation](2d-transitions.md) separately from a fixed-step movie. Report skipped poses and timing variation.

A skeleton can be correct when an eye has vanished under hair. Obtain screen regions from the camera and stable parent anchors independent of the feature under test. Never shrink the search region with a disappearing part. Declare visibility from the intended shot and performance, not from the observed result. Bound every exception by tick, side and reason. Evaluate each side separately. If a foreground effect shares the color, use a more specific channel, a registered shape comparison or manual review of the actual pictures. Missing evidence stays open.

### Optional measured check

[art_check.py](../scripts/art_check.py) is a Python 3.10+ library using Pillow. It checks a controlled shot with separable colors. It neither tracks a face nor judges art. Pass a fresh sequence of pairs of zero-based tick and opaque Pillow RGB image in display order, the full independent list of rules and the expected (width, height). Verify decoded timestamps separately. Do not discard alpha from a layer to simulate a final composite.

```python
from art_check import audit

def rule(x, y, closed):
    # Example only. Localize this iris color and scale on the reference.
    return dict(box=[x, y, 20, 16], color=[195, 121, 31], tolerance=28,
                pixels=[0, 0] if closed else [18, 110],
                span=[0, 0] if closed else [5, 15])

schedule = [dict(left=rule(x-28, y, t in blink), right=rule(x+8, y, t in blink))
            for t, (x, y) in enumerate(expected_head)]
report = audit(decoded_frames, schedule, (1280, 720))
```

Each tick must contain the same named features in separate non-overlapping boxes [left, top, width, height] with integer pixels. Color channels and tolerance use 0–255, with tolerance below 255 applied individually. The inclusive ranges count matching pixels and their horizontal extent including gaps. Require a positive lower bound for each visible trait. Use both [0, 0] for planned absence of that color. Set separate positive bands for partially closed eyes. Calibrate on a known good source and actual camera scale, lock before final capture, test bad examples and inspect false matches. This is not an area estimate of a whole anatomical part.

An invalid measurement raises ValueError with the first failing observation. By default identical complete frames are rejected, including nonadjacent duplicates. For intentional holds or exact cycles independently validate the allowed repeat pairs and only then pass unique=False. Record the distinct body poses as well. Moving scenery alone can change a frame digest.

## Close the defect

Keep paired crops before and after at identical ticks and a strip through each transition. Test a hidden eye with unchanged anchors, misplaced hand, repeated frame and missing observation. Identify the root cause in the art, layer order, deformation, motion, camera, interaction or measuring tool. Repair at that source. Repeat affected views, other side, contact and real-time playback. Ask the independent reviewer to inspect the pictures, motion and failures. Record what was not exercised. A threshold pass cannot replace that review or clear any release facet.

## Layered fur and blinking

Use this pass when a coat reads as a hard plate, loose locks disappear with a stride, or a blink distorts the eye. Keep a reference copy and change one layer at a time. Capture the same pose from the gameplay camera and from the front, side and three quarters. Include the opposite support phase, an extreme reach and a crouch. Compare the normal material, neutral lighting, the underlying surface and an isolated overlay. An attached surface can still look rigid in motion.

### Coat, roots and free ends

1. Put broad color markings and the main throat volume on the deforming skin. Align the flow of the coat with the neck and flanks. Inspect the profile with the scarf and ornaments hidden. A solid bib that reproduces the whole outline on its own needs a new transition. Avoid a second smooth shell under the loose fur. Feather edges in stable material coordinates and soften the change of normal at roots.
2. Check both cheeks, the throat, shoulders and both sides of the garment. Retain the intentionally embedded root. Vary the length, direction, overlap and taper of adjacent locks. Check for identical spikes, isolated hooks, seams and gaps when viewed at game size. Attach each side to its own moving landmarks. Let the approaching limb spread or bend its local section. Preserve volume, markings and the garment silhouette. Uniformly shrinking or hiding either layer evades the contact problem.
3. Mark the root zone and free section in the topology before measuring. Sample the final drawn surface in one coordinate frame, including the garment, pins and limbs. Check attachment throughout the walk, triangle crossings over the entire free section, and signed distances at multiple cross sections through the tip. Check folds, temporal jumps and neighbor ordering in moving close-ups. Triangle intersections alone miss a piece fully inside another. Signed distances at isolated points miss crossings between them. For a closed mesh verify classification near contact with another direction or method. For open sheets use oriented separation and the intended visible layer instead.
4. Use [surface_motion.py](../scripts/surface_motion.py) with `inspect_tufts(frames, count=...)` for numerical probes. Supply one row per displayed pose and one ordered list per lock. Each list holds the signed distance of the embedded root, one or more free-section probes and the tip. Negative means inside the body. A zero distance is ambiguous and fails this fixture. Check the actual contact tolerance separately. Report the smallest free clearance, bad lock-frame pairs and first failing pose. Measure the revised head geometry against the neck and scarf again even when the original solver has not changed.

### Eyelids and rendered closure

1. Keep the eye and iris at their working scale. Animate an upper and lower lid or a curved aperture in local eye coordinates. Occlude the sclera, iris, pupil and highlights together. Preserve a readable curved lid at closure. Verify both eyes in front and oblique views. Flat scaling, a thin white slit and highlights left on top of the lid are failures.
2. Match a frontal camera to the head for measurement. Track the actual visible eye area separately per eye using a material ID pass or a registered mask. Check intermediate closing, full closure, intermediate opening and a return to the resting pose. An occluded far eye cannot prove closure. Verify the intended lid contour remains visible and inspect the final materials too.
3. For one uninterrupted, fully open to fully open blink, call `inspect_blink(rows, closed=index)`. Supply normalized left and right visible apertures per draw, 1 at full opening and 0 at full closure. A close or reopen without an intermediate observation fails. The exact monotonic rule is for clean masks or measured rig apertures. Keep raw pixel counts and account for sampling error separately. Check every blink in the sequence. Preserve the original acting beats unless a change is intentional.
4. Separate expensive surface readback, diagnostic masks and frame capture from [real-time pacing](motion-quality.md#frame-pacing-in-godot). Match the displayed pose, facial state and free-end movement between passes. Include a normal-speed clip and comparable close crops of the worst old and new frames.

## 3D tail silhouette

For a split, lumpy or horned tail silhouette in 3D, isolate any added locks and inspect the [entire moving brush](3d/walk-surfaces.md) from the rear, above and in profile. Preserve intentionally separate locks and verify their attachment through peak bends.

For an offered palm, reach, catch or wave, check the [whole pose](arm-gestures.md#check-the-body-behind-the-arm) at game scale. Hide the arm to read the stance. Compare the projected shoulders, neckline, seam and belt with an oblique reference. Then check both hands, including the wrist under the sleeve.
