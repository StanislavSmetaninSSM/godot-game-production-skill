# Runtime IK tasks

[Specification](spec.md) · [Plan](plan.md). Skill paths are under godot-game-production. Examples live in the separate Kinetic output.

- [x] T001 Scope source guidance, review baseline and define evidence in research.md (FR-01).
- [x] T002 [US1] Control reading and failing engine cases in tests/test_runtime_ik.py (FR-01, SC-03).
- [x] T003 [US1] Implement reusable runtime helper and validate target, pole, orientation and invalid selections (FR-01, FR-03, FR-04, SC-03).
- [x] T004 [US2] Build the knight, four-leg and swordsman rigs and animated models. Validate GLBs and fresh playback (FR-02, SC-01).
- [x] T005 [US2] Build matched terrain and grip scenarios with final-pose records and negative controls (FR-03, FR-04, SC-02, SC-03).
- [x] T006 [US3] Finalize 3D guide, runtime routes, version and fresh reading. Capture, inspect and encode comparisons (FR-01, FR-05, SC-01, SC-02).
- [x] T007 [US3] Check regressions, review independently and verify corrections (FR-01 through FR-05, SC-03).
- [x] T008 [US3] Verify demo, archives and local install against retained baseline (FR-05, SC-04).

Execute in order with model and runtime iteration as needed. Mark completed work against observed evidence below.

## Evidence

- T002–003. A control reader on installed 1.4.0 found clip checks but no complete runtime order. The initial real-engine case failed on the missing script. A second negative failed on resuming a scaled platform. Both pass after implementing the modifier and stale support handling. The test also covers a rotated and translated skeleton and platform, orientation, pole side, bad chain, lost support, unreachable targets, release and disposal.
- T004. Blender 4.5.11 produced Orion (17 bones, Stride), Mica (16, Stride) and Kage (16, Guard). GLB diagnostics passed. Godot 4.7 imported the 1 s gaits and 4 s guard with linear looping. Comparison runs use identical source SHA-256, target, phase, camera and controller for each pair.
- T005. Fixed a 14.47 mm toe penetration in swing at frame 63 by delaying horizontal advance uphill. At nine sole probes per swing frame, the worst sampled penetration is below 0.001 mm in the final enabled run. Across 150 / 240 / 120 paired support or grip samples, peak errors in mm went from 70.00 / 156.48 / 673.56 to 0.344 / <0.001 / <0.001. Peak rotation <0.01 degrees enabled. Max foot drift 0.344 mm. Zero invalid targets. The separate Kinetic project includes recordings and measurements. This is a deterministic fixture.

- T006. The clean-reader exercise identified the live helper, control order, release, four independent legs, grip offsets, final callback and timing-only boundaries. Captured 390 paired frames at 1440 × 810, 30 fps, 13 s. Inspected contacts, slope, stones and high/low guards. FFmpeg decoded the full movie and 72-frame GIF.
- T007. Regression discovery ran 439 cases (17 Windows symlink privilege skips), all 45 package cases and the grid check with no failures. Independent review of f61ce11 to tree 155cb7e and the example found that matching incorrect phase labels in both modes could pass. Confirmed with corrupted copies. The separate example validator now verifies each limb and interval against its own schedule, finite observations and drift. Swapped state, unknown bone, wrong phase and NaN all fail. The reviewer confirmed closure. One owner and an independent reviewer caught a missed validation condition. No change to that workflow needed.
- T008. Reopened all three .blend files, sampled each animated extremity and verified loop closure. A clean import and replay reproduced the capture's observations byte for byte. Tested pause, 1/2/3, live removal and return of a floor collider. Rechecked the updated validator inside the 25-file Kinetic ZIP. The skill validator passed. Compared all 70 previous installed files to the 1.4.0 archive before updating. Backed up replaced files and verified all 72 installed files plus packaged LICENSE against the skill archive and checkout. Local only.
