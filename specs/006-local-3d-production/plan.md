# Local 3D production implementation plan

> Use superpowers:executing-plans against [tasks.md](tasks.md). One developer owns integration. Separate review covers the completed change.

**Goal** — Support local 3D authoring through Codex without a subscription, preserving existing routes.

**Architecture** — Route only relevant asset guidance. Independent local scripts construct profiles, capture files and compare observations. Godot evidence remains authoritative.

**Tech Stack** — Markdown, Python 3, Pillow, NumPy, Blender Python, Godot 4 and unittest.

**Spec** — [006-local-3d-production](spec.md) on branch 006-local-3d-production, 2026-12-15.

## Global constraints and constitution check

Preserve visual authorization, external provider rules, source versus runtime evidence, independent review, ownership and all release criteria. No Kimi installation, paid jobs, external server, upstream redistribution, live game or unrelated changes. New behavior follows red/green tests. Keep tools and guides in the installable directory. Constitution I–IV satisfied before and after interface design.

## Review focus

1. Accidental provider invocation during native work and hidden runtime-specific overrides.
2. Flat or reversed sections and twisting profiles.
3. Empty masks, occluded landmarks and incompatible camera settings.
4. Lost scale, parts, material assignment or clips after fresh import.
5. Overwritten inputs or inflated claims from partial and headless checks.

## Summary and technical context

Test from an isolated repository clone and an installed-layout copy. Keep engine binaries outside the package. Use process-local environment variables for integration. Short example runs target the detected Blender 4.5 and Godot 4.7 versions. Constrain input masks and compute spatial differences without a quadratic all-pixels search. No persistent service.

## Project structure and task interfaces

Paths below are relative to godot-game-production/ except repository README.md, tests/ and specs/. The step checklist lives only in tasks.md.

### US1 — local routing and dependencies

In tests/test_local_3d.py exercise shipped links and route order before editing SKILL.md, references/{runtimes/*,production-assets,model-generation,godot-3d}.md and README.md. Assert local options precede the conditional external path on both hosts. Preserve registry and adapter bytes. Add references/3d/production.md and load focused chapters by task.

### US2 — construction, visual inspection and craft

Add tests for invalid profiles, five-ring output and masks. In scripts/form_sections.py provide sections(centers, radii, sides=12, ...) returning vertices, faces and loop UVs plus a Blender mesh builder. In scripts/compare_3d.py provide mask_metrics(reference, candidate) returning a dict with IoU and symmetric outline offsets. Test identical, translated and invalid cases, require explicit visibility and camera qualifications. Add domain guides and tests/behavioral/local-3d.md. Connect capture inputs from US3.

### US3 — delivery, recovery and runtime

Write tests for missing items and immutable outputs. In scripts/blender_audit.py inspect a saved source or fresh GLB independently, sample world bounds and fixed views and inventory relevant nodes, skins, materials and clips. In scripts/compare_3d.py implement delivery_delta(before, after, tolerance) returning explicit differences. Write tests/test_local_3d_engines.py and tests/fixtures/local_3d/ with original examples, paired capture and Godot scene. Exercise missing clip or part and real playback. Document scope and CLI under references/3d/.

### Verification

Run `python -m unittest discover -s tests -v` and `python -m unittest discover -s godot-game-production/tests -v`. Expect zero failures and explicitly distinguish opt-in or platform skips. Check links and git diff, send exact revision and results to independent reviewer, resolve validated findings and update the existing checkpoint. The original implementation stopped at local verification. A subsequent request authorizes publishing the versioned skill to GitHub through the repository's pull request workflow. Keep separate model studies local.

See [research](research.md), [data](data-model.md), [interfaces](contracts/diagnostics.md) and [validation](quickstart.md).
