# Godot Game Production 1.2.0 implementation plan

Execute [tasks](tasks.md) with Superpowers executing-plans. [Spec](spec.md) · [research](research.md) · [contract](contracts/checks.md) · [validation](quickstart.md).

## Summary and technical context

Use the dedicated checkout and branch 007-godot-evidence-routing from 1f5bd14. Ship optional local Python 3.10+ commands and a Godot 4 probe in the existing scripts folder. Use Pillow only for image validation. Retain Markdown routing for both runtimes. Test with unittest and local Godot 4.7 Mono. Avoid game changes and external dependencies.

## Constitution check and review focus

I–IV hold before and after design. Existing visual, provider and ledger formats stay intact. Scope diagnostics explicitly. Check false positives on skipped ticks, failed imports, mixed assertions, missing resources, stale captures and excluded actions. Protect the original project, prior reports and local overrides. One developer owns integration. An independent reviewer inspects the exact staged tree.

## Project structure and steps

1. Write failing examples in tests/test_godot_probe.py and tests/test_delivery_checks.py for [the interface](contracts/checks.md), including optional engine exercises in isolated directories. Preserve failing output before implementing.
2. Build scripts/godot_probe.py and scripts/runtime_probe.gd. Validate JSON, schedule inputs at physics boundaries and reconcile every record. Check UID dependencies and scope exceptions to explicit log lines. Exercise positive and incomplete runs.
3. Add scripts/delivery_checks.py as a companion to model_artifact.py. Validate PNG structure and dimensions. Snapshot GLB appearance metadata and compare with earlier files. Keep legacy commands and manifest rules intact.
4. Exercise a disposable atlas fixture and scripts/atlas_map.py in a fresh Blender process per map. Connect the commands via conditional references, update task routing, tracked chassis, atlas, blind review and attribution. Add application cases and validate installed links. Version the skill and README together.
5. Run both suites, examine engine logs and file differences. Review, correct findings, publish through a pull request, confirm tag and compare the installed package with the committed tree.
