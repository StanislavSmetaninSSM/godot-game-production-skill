# Handoff from the saved source to Godot

For scoped captures and a quantitative comparison of actual materials after reimport, use [inspection](inspection.md). Check saved identities before transfer and verify the receiving bytes before import.

## Prepare a delivery copy

Preserve the editable master, textures and earlier delivery. Produce a dedicated scene containing the meshes, rig, sockets, actions and dependencies meant to ship. Exclude helpers by explicit selection. Check origins, forward/up conventions, units, parent transforms and rest pose on a known dimension. Inspect evaluated modifiers and instances, normals, triangulation, tangent space, UVs, shape keys, material slots and authored clips. Bake unsupported controls into a copy. Reopen the copy before exporting.

Record Blender version, exporter options, frame and intended action. Export to a new GLB. Run the existing inspector from the installed skill before importing a GLB in Godot.

```text
python scripts/model_artifact.py inspect --project-root "<absolute-project-root>" --model "art/courier.glb"
```

If inspection fails, stop dependent import and diagnose the file. Retain unavailable triangle accounting as unavailable. Keep upstream provider records for provider work. Local work uses actual source, operator, versions, hashes and target linkage. No fictitious model job or new approval record.

Before handoff check [delivery properties](../quality-tools.md) for required materials, slot assignments, texture references, node bindings, camera and light settings and animation targets. In particular, confirm each promised clip name, animated property, channel target, sampler, interpolation, duration and start time. A changed animation pointer can redirect an otherwise identical channel. Check the actual midpoint and both boundaries. A material name can stay fixed while texture bytes change.

## Test independent loading

Use [the audit and comparison commands](tools.md) with new output directories. Start a separate factory process for the GLB. Use the same time basis and view. Recheck actual positions and appearances in the delivered file. Distinguish a changed representation, such as a triangulated face, renamed UV or converted curve, from an actual loss. A named slot may still point to the wrong image. Compare the intended visible result before explaining away a difference. Preserve the raw report.

## Diagnose by layer

| Symptom | Compare | Follow-up |
| --- | --- | --- |
| Tiny, enormous or backward | Known scale proxy and axes in both source and imported files | Inspect root scale, unit conversion, applied transforms and game wrapper. |
| Flat, dark or shiny | Neutral material and known-good asset under the same Godot lights | Test normal orientation, tangents, texture channels, color space, exposure and material override. |
| Clip absent or static | Source frame and channel, GLB action range, Godot player and target tracks | Check selection, slot, baking, import trimming, skeleton and action owner. |
| Local change affects neighbors | Two instances before and after editing or playing | Inspect resource sharing, unique materials, skeleton ownership and wrapper overrides. |
| Reimport loses behavior | Clean asset instance versus authored scene | Keep game code, state, collision layers and editable overrides outside replaced content. |

## Runtime

Verify the project's engine and renderer. For Godot Mono confirm the same process can run `dotnet --list-sdks` before launching an import. If the branch needs no C# and an appropriate standard editor is already available, use the project's selected compatible engine. Do not install an SDK or edit the user's global settings as a side effect.

Inspect the import settings on that version. Check expected orientation, material extraction, skins, animation sampling, LOD, lightmap UVs, collision hints and actual generated node types. Keep source and import options with the project. Avoid editing generated cache files. Test a controlled reimport into the real wrapper and a second instance. Verify motion at action boundaries, contacts, traversal, navigation, camera collision, visibility and worst target load. Keep representative screen captures and telemetry. A headless load exercises structure and logic only.

Give the independent reviewer original targets, scoped constraints, protected zones and actual before/after views without leading them with a builder verdict. Bind any changes to fresh affected captures. Use [the game's evidence rules](../gameplay-evidence.md) and [release requirements](../release-checks.md).
