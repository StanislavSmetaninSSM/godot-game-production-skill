# Plan · 011 Smooth 2D

[Specification](spec.md) · [Tasks](tasks.md) · [Contract](contracts/cadence.md) · [Checks](quickstart.md). Use the isolated 011-smooth-2d branch from 2a55841. The skill keeps its existing routing and adds a conditional guide with a standalone native Godot 4.7 helper. The example stays outside the portable package.

- US1. Compare 1.5.0 guidance with an explicit 60 Hz request. In tests/test_smooth_2d.py and a Godot fixture demonstrate sparse impostors, false order, duplicate textures and a real passing sequence before accepting scripts/motion_2d.gd. Use deterministic poses and synchronized viewport readback. Cue one manual AnimatedSprite2D owner from the actual controller clock. Review the limits in references/animation-2d-production.md and references/godot-2d.md.
- US2. Make a local original vector puppet with a shared floor pivot and solved leg endpoints. Test the rough stride. Bake true RGBA poses into SpriteFrames, put them on a moving path, and compare the same poses sampled sparsely. Render an isolated 60 Hz platformer demonstration in Godot. Measure anchors and compare pose history. Inspect silhouettes and timing, then encode frames at their native rate.
- US3. Update local guidance and 1.6.0 routing. Validate a clean ZIP, repeat tests on extraction, run regressions, get independent review, correct findings, install over matching files only and verify every byte.

Constitution I–IV preserved. No reference copying, existing game tuning, release decision or service invocation. Technical behavior changes are tested first. The native rig is authored for the example, independent of any prescribed provider workflow.
