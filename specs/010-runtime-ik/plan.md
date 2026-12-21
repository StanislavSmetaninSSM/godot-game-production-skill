# Runtime IK implementation plan

Execute with superpowers:executing-plans against [tasks](tasks.md). [Spec](spec.md), [research](research.md), [contract](contracts/solver.md), [data](data-model.md), [verification](quickstart.md).

**Goal** — Demonstrate and teach measured, live IK after authored animation on three original rigs.
**Architecture** — Skin articulated geometry in Blender, animate baseline bone transforms and export GLBs. Run an isolated Godot project with the same imported animation with and without a runtime chain. Share the reusable helper in the skill and the demo. Inspect actual final transforms, rendered sequences and support-local errors.
**Stack** — Blender 4.5.11, Godot 4.7, Python tests, FFmpeg for local encoding.

The constitution I–IV holds. Use the dedicated local branch 010-runtime-ik from f61ce11. Keep generated examples outside the portable skill. No games, provider changes, remote deployment or publishing. Use geometry for shape and material detail. A generated bitmap is unnecessary.

1. US1. Record control reading. Write failing executable cases before adding scripts. Exercise the real engine at known target transforms. Preserve routing boundaries.
2. US2. Test a simple chain before detailing. Build reusable procedural skeleton and geometry routines, create original gaits and a two-hand pose sequence. Test animation in each imported scene and adjust reach, contacts and timing.
3. US3. Run and inspect paired movies and sample reports. Document the recipes and negative cases. Exercise a clean extraction, compare baselines, complete independent review and verify corrections. Install locally with a backup and validate the artifacts.
