# Local 3D tools

Run from the folder containing this skill's SKILL.md. Use absolute source and output paths with Blender. Use a new directory for every run. The commands below assume executables on PATH. Substitute the actual Blender binary and file locations. Tested with Blender 4.5.11. No live server, model-provider resolution or network access is required.

## Build a controlled section mesh

[form_sections.py](../../scripts/form_sections.py) provides the [profile recipe](forms.md). Import it in a trusted Blender script. The pure Python function `sections(centers, radii, sides=12, axis=None, rolls=None)` returns vertices, face indices and per-corner UVs. The Blender wrapper `mesh_object(name, collection, centers, radii, **options)` adds one object without changing the selection. Verify the actual outline, cap UV packing and self-intersections before reuse.

## Inspect a saved file

For explicit inventory, isolated subjects, material rendering and signed landmark measurements, follow [inspection](inspection.md). Keep the neutral silhouette comparison below separate.

Use [blender_audit.py](../../scripts/blender_audit.py) on a trusted local .blend or .glb in a **new background process**. Supply a dedicated saved delivery scene with the intended visible objects. The process discards its changes. It reads scene dependencies, so treat files and linked resources as trusted inputs. The auto-execution switch is an extra precaution.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/blender_audit.py -- "<source.blend>" "<new-source-audit>" --frame 12 --center 0 0 1.5 --span 5 --size 384 --views front quarter --pair Nose Muzzle
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/blender_audit.py -- "<delivery.glb>" "<new-delivery-audit>" --frame 12 --center 0 0 1.5 --span 5 --size 384 --views front quarter --pair Nose Muzzle
```

These numbers and names describe the example only. Omit the optional pair or replace with two exact mesh names. Repeat `--pair` for suspect interfaces only. Omit `--views` for data only. For views give a fixed world-space center, orthographic width and unique names from front (camera on −Y), side (+X), rear, quarter, high or low. World up is +Z. Output is square, 64–2048 pixels. Inspect framing for crop and occlusion. Do not auto-fit a changed model.

- `audit.json` records file and capture hashes, active scene inventory, sampled pivots and evaluated mesh bounds in Blender world units, mesh statistics, UV and material slots, bone parents, armature references and action times. Inventory includes hidden objects and actions outside the active clip. Realized instances, graph visibility and non-mesh surfaces need separate verification.
- Each view is a neutral, opaque-material diagnostic render with transparent background. Its alpha includes the rendered scene. It cannot establish alpha cutout, color, groom, shader or in-game appearance. Check the PNG itself. Use explicit isolated geometry for comparisons.
- Named contact checks report intersecting triangle pairs and a sample-based upper bound from vertices on nondegenerate triangles on the minimum surface distance in scene units. Large surfaces can be expensive. Check thin/open surfaces, full containment and deliberate overlap manually. No found intersection does not prove clearance through motion.

## Compare silhouettes

[compare_3d.py](../../scripts/compare_3d.py) uses Pillow and NumPy for masks. Provide deliberate grayscale or alpha PNG masks of identical size up to 2048 pixels per side. The foreground threshold is 128. RGB photos, fully empty/full masks and heavily fragmented outlines are rejected. Use an explicit reviewed reference mask, retaining source and any transform. No automatic segmentation or image stretching occurs.

```text
python scripts/compare_3d.py masks "<new-source-audit>/front.png" "<new-delivery-audit>/front.png" "<new-mask-report>" --aligned
```

Use `--aligned` only after reviewing pose, camera, crop, frame and correspondence. Without that declaration distances are unregistered diagnostics. Adjacent audit manifests bind render hashes. When both exist the camera setup, frame, FPS, action start times and view must agree. Inspect the active pose separately. For an optional `--points landmarks.json` use pixel coordinates relative to the top left in reference a and candidate b.

```json
[
  {"name":"left ear","visibility":"visible","a":[125,67],"b":[128,71]},
  {"name":"far eye","visibility":"hidden"}
]
```

Use hidden or partial for landmarks that cannot be measured. `report.json` includes overlap divided by union (IoU), the changed pixel count, pooled two-way nearest outline distances in pixels and visible landmark offsets. `overlay.png` shows reference-only amber, candidate-only cyan and overlap gray. Inspect small identity features even when overall overlap is high. A match from the front says little about depth.

## Compare deliveries

```text
python scripts/compare_3d.py delivery "<new-source-audit>/audit.json" "<new-delivery-audit>/audit.json" "<new-comparison>" --tolerance 0.005
```

Pick position tolerance from asset scale and intended precision before capture. It applies to world bounds and pivots, in scene units. Default 0.0001. The report compares frame, FPS, unit scale, object identity and hierarchy, mesh binding, material slots and the set of slots used by evaluated faces, bone names/parents, UV and shape names and action names, starts and lengths (0.001 s time tolerance). Redistributing faces among the same set of used slots still needs visual inspection. A difference can be a legitimate conversion or a regression. Examine it. Use the actual output hashes to confirm freshness. Avoid comparing two copies of the same observation.

Exit 0 means a diagnostic was written without a listed delivery difference, 1 indicates delivery differences, 2 indicates invalid inputs or unavailable comparison. A failed Blender process may leave partial images. Never reuse that output directory. Independent checks remain necessary for texture content, mesh correspondence, rest matrices, weights, animation semantics, visible quality and performance. See [delivery](delivery.md).
