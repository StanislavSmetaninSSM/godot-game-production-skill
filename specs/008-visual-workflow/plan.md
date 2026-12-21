# Visual review and local delivery implementation plan

Use superpowers:executing-plans with the checkboxes in [tasks](tasks.md). [Spec](spec.md) · [research](research.md) · [data](data-model.md) · [contracts](contracts/local.md) · [checks](quickstart.md).

**Goal** — Bring relevant 4.5.11 practices to 1.3.0 and demonstrate with original models.
**Architecture** — Keep the skill's intent selection, offer explicit phased reads in a local helper and attach optional bounded diagnostics. Extend the existing Blender subprocess and Godot wrapper. Add an offline measurement page. No live service.
**Stack** — Python 3.10+, Pillow and NumPy for measurements, local HTML/JavaScript, Blender 4.5 and Godot 4.7 on Windows. Node for tests only.

## Constraints and review focus
Constitution I–IV checked before design and against the contracts. Preserve providers, independent review, scope, style boundaries and all gates. Never modify a user's game. Use the clean dedicated checkout on 008-visual-workflow from 396017f. Verify prior package bytes before installing, retain a backup. One developer integrates. Independent review inspects the exact diff, exercise results, rendered output and evidence limits. Watch for wrong targets, incompatible material views, hidden errors and accidental evidence reuse.

## Steps
1. Record source decisions, baseline and failing cases before code. Keep tests in tests/test_visual_workflow.py and tests/test_grid.js. Use real binaries where a mock cannot establish behavior.
2. US1 (FR-01, FR-02) Add scoped phases, offline anchors and examples in conditional guides. Use explicit caller interpretation to avoid guessing negation. Check mixed-language and negative cases.
3. US2 (FR-03, FR-04) Add named isolation and saved inventory to blender_audit.py. Compare controlled material captures, preserve neutral comparison and verify broken inputs.
4. US3 (FR-05, FR-06) Add checked local file transfer and optional activity records. Extend godot_probe.py with opt-in import and a distinct deadline. Require a complete log and test timeout without an actual game.
5. FR-07, FR-08. Connect attribution, versions and documentation. Generate new models, deliberate errors and corrected views. Run regression, install and review. Verify SC-01 to SC-04 with direct observations.
