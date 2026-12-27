# Characters, stylized faces and costume

Start with [design](design.md). Pick the shots that must preserve identity, including the smallest gameplay view and the closest conversation. Preserve the project's facial style and the existing [3D character policy](../godot-3d.md). A graphic face can work at distance while dialogue uses an approved, consistent portrait.

For held props, draped layers and suspended fittings, block the [grip and garment contacts](equipment.md) with the body before detailing them.

## Construct a posed volume

1. Mark floor, ankle, knee, pelvic tilt, ribcage, clavicle, chin and skull crown on the reference where visible. Measure shoulder and pelvis spans in the agreed view. Separate skull from the hairstyle and shoes from standing anatomy. Do not impose a universal head count. Record foreshortened or obscured measurements as uncertain.
2. Place the pelvis and ribcage as tilted masses, joined through the waist. Check the weight line against the support polygon for a resting pose. Read the neck emerging between shoulders in profile. Test both scapula and arm clearance before merging.
3. Use [section profiles](forms.md) for limbs. Offset elbow and knee axes to support the intended bend. Locate the taper at the wrist and ankle. Shape a palm wedge, opposing thumb and finger groups around the actual object grip. Check foot sole, toe roll and heel contact without hiding penetration under a floor.
4. Before detail, inspect front, profile, rear, oblique and relevant high and low views. Test the largest gesture and the crouched silhouette. Keep intentionally enlarged hands, head or boots. Correct identity in the model, then recheck the pose. A compensating scale on an unrelated bone will break other actions.

## A face that survives the turn

- Fit skull depth, temple, brow plane, cheek wedge, jaw and chin first. Review without bangs. Turn the head until the nose overlaps the far cheek. If the face becomes a flat sticker, shape the midface and cheeks before adjusting surface artwork.
- Choose a shallow eye surface, wrapped graphic or eyeball with seated lids according to shot distance and expressions. Place the iris in the supported viewing direction. Reserve space for closure and inspect full blink, upward glance and a three-quarter view. Check for floating lashes, exposed sockets and lost highlights.
- Keep corners of the mouth supported by cheek volume. For speech test closing lips and an open jaw, including the interior if visible. Protect vertex correspondence on expressive shapes. Inspect both the neutral expression and the most asymmetric one.
- Use authorized graphic features with [local surface transfer](surfaces.md). Recover a partly obscured feature only within approved direction. Keep the original occluder as a separate layer. Never infer a hidden eye design solely from a generated angle.

## Hair and clothes

Build a scalp envelope and parting. Group a few primary locks around the silhouette, insert smaller overlaps at transitions, then add accents only where readable. Use an elliptical section with changing depth and a deliberate twist. Test the rear crown and hair tucked behind an ear. Check neck and shoulder intersections when looking up and turning.

Drape clothing from support points. Draw tension lines from the belt, fastenings, elbows and seated hips. Keep folds broad on heavy fabric and compressed near gathered ends. Add thickness only where exposed. A seam belongs where panels meet. Maintain breathing space between a collar and a turning jaw. Test a raised arm, bent hip and backpack strap under motion. Hide underlying body triangles only on a delivery copy after all outfit variants and deformation have been checked.

## Diagnose before repainting

A dark patch that rotates with the light suggests shading, normals or occlusion. A feature sliding during a blink suggests binding or UV drift. A missing eyebrow at native size may need a larger value group. Render a neutral close-up, the intended lighting and the actual play view before choosing a repair. For skinning continue with [motion](motion.md).
