# Animation authoring implementation plan

Use superpowers:executing-plans with [tasks](tasks.md) and [spec](spec.md). See [research](research.md), [sampling](contracts/sample.md), [data model](data-model.md), [verification](quickstart.md).

**Goal** — Turn intent into authored, transferable motion and test the supplement on real original models.
**Architecture** — Keep the top-level route short. Add a conditional 3D guide and one opt-in Godot diagnostic to sample a specific local track. Reuse the existing motion checker for stance. Author and render in an isolated trial.
**Stack** — Markdown, Godot 4.7 GDScript, Python unittest, Blender 4.5.11, glTF 2.0 and local video encoding.

Constitution I–IV hold. This dedicated checkout starts from f5117a4 on branch 009-animation-authoring. No project edits, replacements of approvals or new external dependencies for skill use. Give independent review the exact revisions and the trial evidence.

1. US1. Compare the source guides with the current workflow. Test a rushed request on 1.3.0 with a separate reader, then apply a concrete blocking and troubleshooting recipe. Test repeatability on a fresh reader.
2. US2. Define local sample semantics and fail first on a tiny disposable animated GLB. Verify a named channel, loop endpoint handling, and broken selections. Add a minimal Godot script and make cases pass. Keep metrics descriptive.
3. US3. Create a rough timing test and develop two distinct rigs. Inspect the walk, greeting and flexing swim across fresh import. Correct artistic and technical issues at their source. Save short videos and reusable model files.
4. Review the complete block, run regressions, verify corrections and install only after comparing local bytes. Reopen delivered artifacts. Record concrete results in tasks.md.
