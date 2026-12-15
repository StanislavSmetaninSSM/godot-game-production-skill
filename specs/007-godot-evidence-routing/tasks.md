# Tasks for 1.2.0

[Specification](spec.md) · [Plan](plan.md). Package paths relative to godot-game-production/. Tests and README are at repository root.

## Setup
- [X] T001 Compare the two tagged workflows in research.md and verify a clean branch from 1f5bd14 (FR-06).
## Foundation
- [X] T002 Add failing CLI, negative and integration cases in tests/test_godot_probe.py and tests/test_delivery_checks.py (FR-01, FR-02, FR-05, SC-01, SC-02).
## US1
- [X] T003 [US1] Implement strict preflight and trace comparison in scripts/godot_probe.py (FR-01).
- [X] T004 [US1] Run scripts/runtime_probe.gd for dependencies, input and post-physics observations with real engine tests (FR-01, FR-02, SC-01).
- [X] T005 [US1] Document usage and evidence limits in references/godot-checks.md and references/gameplay-evidence.md (FR-02, FR-06).
## US2
- [X] T006 [US2] Add cases in tests/behavioral/routing-450.md and route only relevant contexts via SKILL.md and references/3d/production.md (FR-03, SC-02).
- [X] T007 [US2] Integrate tracked and mixed vehicle practice in references/3d/vehicles.md and assembly and baking guidance in references/3d/, with scripts/atlas_map.py tested through tests/test_atlas_map.py (FR-04).
## US3
- [X] T008 [US3] Implement scripts/delivery_checks.py and exercise PNG and GLB regressions (FR-05, SC-02).
- [X] T009 [US3] Connect references/quality-tools.md, evidence, notices, README.md and SKILL.md metadata (FR-05, FR-06, FR-07).
## Release
- [X] T010 Verify both suites, review the complete diff independently, handle findings and record checks here (FR-06, SC-03).
- [ ] T011 Publish through GitHub and verify version 1.2.0, tag, archive and local install (FR-07, SC-03).

## Dependencies and checkpoint

T001 → T002 → US1 → US2 → US3 → T010 → T011. Asset checks and routing examples can be developed independently after their failing examples. Release verification follows the merge.

## Verification record

On 2026-12-15 the consistency check mapped FR-01 through FR-07 and SC-01 through SC-03 to the work above. The production contract, provider rules and evidence formats remain in place.

- An independent control with 1.1.0 lacked the tap scenario, resource identity check, quantitative turn example and independent resolution check. A fresh reader found all four in the revised package and preserved both exclusions. This exercise tested written routing only.
- Regression tests started with missing commands and reproduced each subsequent failure before correction. The repository run covered 427 tests with 17 Windows link creation skips (WinError 1314) and no failures. All 45 tests in the package suite passed. After adding the final exit-code case, all 19 Godot probe tests passed, including 16 with Godot 4.7 Mono. The extra case brings the repository total to 428 distinct tests.
- Blender 4.5.11 baked a color and a scalar map from a disposable file. Invalid sources failed. The extracted package passed validation, link inspection, example plan validation, a 900 by 780 capture check, a 15,872 triangle GLB inspection and the resource scan. No external model service or Kimi runtime was used.
- Independent review of 7b5b1c6 exposed hidden engine errors, UID fallback, physics timing and count issues, incomplete PNG data and dangling GLB textures. Review of 2b48e1c confirmed the corrections and caught a final-step exit code override. The focused follow-up on f3ccf56 confirmed the fix and exact callback count. Keep the independent engine exercise for changes in timing.
- T011 is a post-merge operation. Its completion record belongs in the publishing pull request so it can name the actual merge commit and the verified tag without changing that commit.
