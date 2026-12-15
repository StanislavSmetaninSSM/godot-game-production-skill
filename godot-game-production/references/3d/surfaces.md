# Surface identity, UV, baking and finishing

## Choose the representation

Test the intended material under neutral light and the real game lights. Inspect one broad highlight, a shadow and a silhouette edge. Distinguish base color, roughness, metallic response, transparency, normal orientation, emission and baked lighting. Keep large value groups quiet enough to reveal animation. Hide the surface pattern if a suspected shape problem remains. See [forms](forms.md).

## Transfer original artwork when authorized

1. Identify the exact image region, usage permission, supporting mesh, useful resolution and features to preserve. Separate cast shadows, perspective distortion, glare and foreground hair from artwork.
2. Reuse a clean region directly. For a partly occluded mark keep reliable strokes, infer only the missing transition under approved direction and record which portion was rebuilt. Never invent factual details behind an occluder. New imagery follows [production assets](../production-assets.md).
3. Locate corresponding corners, eyelids or pattern anchors on the actual surface. Compare projected landmarks from the primary camera. For a label on a rigid bottle unwrap around the cylinder. For a face bind to the actual deforming UV. A decal needs a stable orientation and verified edge depth.
4. Extend underlying color across the patch boundary before adding the linework. Feather the supporting tone around a natural contour while protecting crisp feature edges. Extrapolate border pixels into unused padding. Restore occluding geometry and inspect oblique close-ups for rectangular outlines, halos and sliding when animated.
5. Compare unlit color, neutral lit volume and intended scene lighting. Derive physical controls separately. A painted highlight in an eye is a stylistic choice. A baked cast shadow on a moving sleeve usually needs removal. Verify mip behavior at native size.

## UV and baking

Use a checker with a known repeat distance. Compare visible texel density on adjacent pieces and align directional motifs with grain, fabric or growth. Hide seams behind natural divisions and verify the other side. Deliberate overlap is suitable for repeating parts with identical art. Unique marks, baked occlusion and lightmaps need the appropriate unique mapping. Repack caps from the section helper. Check negative scale, mirrored tangent handedness, zero-area faces and unused material slots.

Before a high-to-low bake preserve a matched low target, evaluated high source, explicit projection UV, correct image slot and margin for the smallest mip. Stabilize final triangulation and tangent basis. Test a small region first, especially recessed areas and adjacent panels. For streaks isolate the casting pair and inspect cage direction before increasing distance. Bake color without direct lighting unless the target deliberately includes it. Save image data to a new path and reopen it. Reload the delivered file with its actual dependencies.

Keep base color in the intended color space, scalar controls and normals as data. Record packed channels explicitly. Confirm normal-map orientation on a known raised detail before applying a channel inversion. Procedural nodes need an exportable bake or an equivalent Godot material. Compare a small atlas trial with separate materials for seams, batching, update cost and memory.

## Finish only after form

Place wear where a hand, wheel, weather or repeated contact explains it. Start with a local mask, vary coverage by exposure and keep untouched regions. Combine geometry curvature with a reason for the wear. Uniform bright edges make unrelated parts look alike. Inspect emission with glow disabled first, then compare the intended exposure in a dark and a bright scene. An effect that hides missing form, weakens readability or exceeds fill-rate budget should be revised at its source.

## Bake one atlas channel offline

Freeze a delivery copy. Keep evaluated normals, remove unused slots and check that opaque parts have a common UV map with non-overlapping islands and padding. Verify texel density, thin strips and mirrored text. Keep transparent, animated or emissive parts separate where flattening would lose behavior. Confirm the map at the intended mip level.

Use [atlas_map.py](../../scripts/atlas_map.py) with a trusted saved copy in object mode, one explicit job and a fresh output directory. Start a separate Blender process for each channel. This isolates temporary node and selection changes, including on cancellation. No bridge, in-editor bake or background task to poll is required.

```json
{"objects":["Panel"],"uv":"UVMap","size":1024,"channel":"color","sources":{"Panel finish":["Tint","Color"]}}
```

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/atlas_map.py -- COPY.blend job.json NEW_DIRECTORY
```

Every assigned material needs its own named node and output socket. Point to an existing color output for color, or a scalar or grayscale output for roughness, metallic or occlusion. Use an explicit value node for constants. The tool passes those values through emission to avoid lighting or dark metallic diffuse values. Occlusion here means a supplied source, not a new geometric AO solve. Keep normal baking separate. A nonzero exit or missing map.json leaves the job incomplete. Inspect the log and check representative painted pixels before packing.

Reopen each map. Pack occlusion, roughness and metallic into red, green and blue in linear data space. Keep base color in sRGB. Verify that the delivery material uses the intended UV and tangent basis, wires each channel explicitly, and exports an occlusion binding as well as the metallic-roughness texture. Inspect the delivered slots with [delivery checks](../quality-tools.md) and compare the rebuilt result to the original from the same cameras in Godot.
