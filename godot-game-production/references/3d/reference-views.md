# 3D reference production

Run this step **before detailed geometry** for an important or complex asset, a close match, or an asset that will turn, deform or be seen from several directions. Use it on a repair when a missing view may explain a repeated failure. For a simple distant object, a known library model or a fixed view, record which existing sources already settle the visible shape. Scale the work to the uncertainty. Do not force new art when calibrated drawings or sufficient physical evidence already exist.

## 1. Establish the design

Open the actual [visual target](../visual-contract.md) and [design record](design.md). Identify what the person supplied as the concept, what is only an example of the sheet layout, and which regions the game will reveal. Preserve the hero view as a separate check. Record the source files, hashes, version, asymmetry, characteristic shapes, pose, materials and features that must survive. A color sample taken in shadow is evidence of appearance under that light. It may differ from base color.

Follow the existing scope, target, authorization and correction rules. A proposed new identity, a new player-visible choice or a missing material decision needs visual re-entry. Treat a generated back as a proposal for unseen details. For working production studies implementing an established design, follow [production assets](../production-assets.md) and the [image adapter](../image-generation.md). Follow any explicit request for new studies and any exclusions. A sheet supplied solely as a layout example must not be passed as an identity reference. A study, a texture and a gameplay target have separate roles.

## 2. Get the missing views

Derive the working views from the same chosen design. Preserve the master reference when refining any view. Keep a neutral pose, scale, focal convention, lighting, handedness and color treatment. Prefer separate clean panels without labels over a busy collage. Keep the whole subject within each frame. Retain every raw output, the source link and the requested camera. Label the **observed** camera separately. A prompt requesting orthographic projection does not prove that the result is orthographic.

- For a turnable hero, start with front, true profile and rear at rest. Add the other side for asymmetry, top for depth or plan, and underside when contacts or a low camera expose it. Reserve an oblique view to challenge the combined volume. Match a perspective key illustration separately. Keep a visible tail or accessory in one view and expose its attachment in another.
- For an animal, add skeleton and contact studies under the coat, fur masses and growth, muzzle, ear back, feet and tail root. For a humanoid, separate anatomy, hair, clothes, equipment, grip, feet and hidden joins. Request facial turns, neutral and expressive shapes and the hardest motion poses. A drawing of a stride supplies intent. Check the support order and joint motion against [biomechanics](../biomechanics.md).
- For [held weapons and draped gear](equipment.md), include both sides of the loaded hand, blade orientation, shoulder pins and the rear fold over the back plate. Inspect covered and uncovered layers in matching poses when the join is ambiguous.
- For machines, keep axle centers, track contact, pivot ranges, underside and attachments in register. For buildings, align plans, elevations, entrances and playable clearances. For props, show sections, hinges or contact patches. For repeating assets or plants, check the most revealing variant and viewing distance.
- Include surface studies where they decide the result. Use a separate swatch or authored material for texture work. Avoid casting a painted highlight, eye, shadow or text from a turnaround onto the geometry.

### Generate the views in stages

If the brief calls for new artwork, use the [image adapter](../image-generation.md) for the missing studies. When the identity is still open, first generate a single clear concept from the brief and settle the visual choice through the existing workflow. If the user already supplied the chosen concept, that image starts the process. Use the actual chosen image as a visual input to the next generation. Record which inputs the provider really received. With text-only generation, flag the weaker identity link and verify it visually before reuse.

| Pass | Inputs and request | Check before using the result |
| --- | --- | --- |
| Model views | The chosen concept plus any authorised design evidence. Ask for one subject in a neutral pose from front, profile, rear and needed plan views. | Same body, resting expression, asymmetry, proportions, foot spacing and markings. Reserve a three-quarter view for volume review. |
| Construction and motion | Concept and usable panels. Ask for an exposed attachment, sole, hidden joint chain or section. For a character add facial turns, contact, crossover and peak bend poses. | Identify inferred anatomy. Check far limbs, pad count, overlapping locks and hidden joins. Keep the character's expression and silhouette legible in motion. |
| Material | A validated patch or the design showing the relevant surface. Request a separate, evenly lit material sample with the growth or grain direction. | Inspect UV flow, scale, seams, vertex tint and continuity through flexion in the engine. Test tiling before claiming seamlessness. After import, check vertex colour space and tint multiplication on a known patch to catch lost or doubled colour. |
| Correction | Preserve valid panels. Supply the design and best calibrated neighbour. Regenerate the conflicting projection with shared guides and the same pose. | Repeat the failed measurement with new landmarks and recheck protected ones. Keep the original conflict and the corrected view with their separate uses. |

For a fox with a raised tail, adapt this prompt to the features of the chosen design.

> Draw the same animal as the selected concept. Keep the muzzle length, ear tips, eye spacing, chest marking, dark paws and high curved tail. Show the whole animal standing on four paws, front, exact left profile, rear and directly overhead. Use clean separated panels at a shared scale. Align floor and heights in the standing views. Use flat lighting and a plain background. Keep the lifted tail foreshortened from overhead. No text, ruler labels or cast scene shadows.

For a mismatched plan, pair a fresh overhead study with the trusted profile. If only the outer contour is observable, use it for the envelope. Keep a hidden pelvis uncertain. Save a short source chain in the existing asset notes with parent image IDs, intended role, camera, accepted measurements, disputed features and the next comparison. Never feed a layout-only example into the identity chain. For an existing model with adequate views, go directly to the missing evidence.

This example brief requests an aligned plan view.

> Use the approved concept for the same subject. Draw clean, separated side and plan views of the same rest pose. At matching scale align nose, shoulders, hips and rearmost contour on shared vertical guides. Keep the tail raised in both, shortened in plan by projection. Show the top of the head from above. Leave a white margin. No dimensions, names or scene shadows.

## 3. Check the sheets before building

1. Write one local frame and units for the model. Record each panel rectangle, projected axes, pixel origin, scale, registration landmarks, pose, occlusions and estimated uncertainty. Keep a known length or common ruler. A landmark used to derive scale or translation cannot independently validate that scale or translation. Preserve raw coordinates. Do not size each render to the observed bounding box.
2. Compare common heights in front and profile, widths in front and plan, depths in plan and profile. Check stance, physical part count, marking continuity and chirality separately. Do not silently mirror details, infer a hidden joint from a contour or use printed measurements without checking endpoints. Pair identical features or identified extents only. A symmetric silhouette can hide a swapped side.
3. Declare the relevant checks and tolerances before comparison. For a conflict, record the view pair, signed discrepancy, possible cause, and which dimension remains usable. Fix calibration, request a corrected view within scope or keep an explicit bounded assumption. Do not average contradictory sizes. If identity, function or clearance is still uncertain, defer that dependent geometry. Retain the first result. Recheck the correction and protect unaffected features.
4. Freeze the use and limits of each source, including rejected views, **before** the first blockout. Distinguish profile length, envelope, and visible surface. A curled tail can look long from the side and nearly round from above.

### Check registered landmarks

Run `python scripts/reference_views.py marks.json` from the skill root. This optional standard-library tool compares manually marked common-axis coordinates for one pose. Example:

```json
{
  "pose": "rest, one unit per 100 mm",
  "views": [
    {"id":"front", "axes":["+x","-z"], "origin":[160,300], "scale":200,
     "points":{"hinge":[100,140]}},
    {"id":"side", "axes":["+y","-z"], "origin":[220,450], "scale":300,
     "points":{"hinge":[180,210]}}
  ],
  "checks":[["hinge","front","side","z",0.025]]
}
```

Use full-image pixel coordinates. Axes describe increasing pixel column and row respectively. Origin is the projected model origin. Scale is pixels per model unit in both directions. The tool subtracts the origin, applies the sign and divides by scale. A check names the feature, two distinct views, shared unsigned axis and nonnegative tolerance in model units. The example gives 0.80 in both views. Use a separate file for a different pose. Omit invisible points, document the gap and cover it elsewhere. An explicitly required missing point is invalid. Include an explicit check for each necessary correspondence and at least one per view.

Exit 0 means declared differences are within tolerance, 1 reports conflicting check indices starting at zero, 2 rejects invalid input. The report includes the input hash, transformed coordinates and second minus first. It cannot authenticate source images, detect a reused view under another name, infer camera validity or decide whether checks are sufficient. Retain images and calibration notes with the report.

## 4. Test in volume and in motion

- Set front and profile cameras once. Save transform, projection, scale, crop, resolution, pose and material state. Inspect the rough masses in silhouette and neutral light. Use [registered mask and anchor comparisons](tools.md) with both global and local measurements. Keep a disconfirming oblique or moving view. Check thin parts separately even if total overlap is high.
- Correct the common volume, then re-render all protected views. Compare the blockout and final with the same masks. Keep failed comparisons. Report segmentation errors, unmeasured details and any regression. Good overlap cannot certify a face, a joint or a contact.
- Recreate the original key pose in a separate camera. Compare expression, proportions, silhouette, texture direction and negative space. Inspect attachments, far-side occlusion, blink and contact under movement in [Godot](../godot-3d.md). Inspect the imported clip and tracks. A good static pose can conceal a missing facial channel.
- Archive concept, sheets, versioned corrections, registration, before/after views, motion sample and outstanding limitations with the [evidence](../evidence-ledger.md). For claims about time saved or rework reduced, compare like-for-like tasks and record actual iterations. Different subjects cannot isolate the effect of this step.
