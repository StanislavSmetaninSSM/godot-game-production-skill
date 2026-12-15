# Local recovery and assembly diagnostics

## Freeze useful work

Treat library models, scans, procedural output and earlier AI exports as potentially valuable sources. Record provenance and authorized use. Keep the original file and linked textures unchanged. Take a separate working copy, inventory shared meshes, images, armature modifiers, shape keys, parent transforms, materials, vertex groups and actions. Record the camera, rest pose and affected extremes. Select protected features and one alternate view that must survive. Use [local tools](tools.md) on a saved copy.

## Triage by visible symptom

| Observation | Isolate first | Bounded repair and check |
| --- | --- | --- |
| Floating strap or handle | Parent-space pivot, supporting surface, intended gap, material contrast | Use a side view and named contact pair. Adjust the seat and retest travel and outline. |
| Dark triangle or split highlight | Face direction, degenerate triangles, split normals, UV seam and actual light | Correct local normals or flow. Check the same highlight and other side. |
| Open edge | Is it a cuff, leaf, rim, intentional gap or torn patch? | Bridge matched loops or patch only unintended damage. Restore material and UV. |
| Duplicate shell or weld candidate | Separate islands, seam data, thickness and shared users | Merge only selected coincident vertices at an asset-relative tolerance. Inspect boundaries and shading. |
| Texture looks soft or slips | Image binding, mip, texel density, UV stretch and deformation | Repair the affected mapping, rebake from the preserved source and compare under movement. |
| Bend collapses | Pivot position, rest transform, weights, edge flow, action | Isolate with a minimal rotation and neutral pose. Use [deformation checks](motion.md). |

A boundary count alone is insufficient. Avoid scene-wide welding, automatic hole fill, indiscriminate decimation and global remesh as cleanup. They can erase functional gaps, thin layers, skin bindings and distinct artwork.

## Separate a fused piece

Identify whether the visible item is geometry, a disconnected island, a material region or only painted detail. Check hidden backs and clips. Draw the intended cut on the actual surface, including where the separated part seats. Split by connectivity or material only when that partition expresses the desired object. For continuous geometry rebuild cut edges locally. Add missing thickness or interior only where needed. Label reconstructed hidden faces as estimates.

Compare world placement, original silhouette, UV corners, material assignments, vertex groups, shape keys, modifiers and clip playback before deleting any redundant working copy. A moving part needs an origin at its axis and clearance through its range. Test attachment from below and with surrounding pieces present. Preserve logical part names for reimport.

## Retopology and revision

For a local sculpt preserve nearby profiles with masks and reference sections. For a new lower-density surface place loops where silhouettes, seams or bends need them. Route poles away from the strongest creases and highlights. Test a small projection with a limited distance to avoid wrapping onto a nearby opposing wall. Inspect concavities and mirrored seams. Transfer attributes to a copy and compare representative poses before committing. Face keys require explicit correspondence or reconstruction. UV changes can invalidate paint, hair roots and baked maps.

Read the same named views again with [the audit](tools.md). Reopen the saved candidate, compare the protected features and exercise all dependent instances. Record the defect, cause, operation, observed difference and remaining uncertainty. An ambiguous operation timeout requires inspecting actual files and scene state before another mutation.
