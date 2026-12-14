# Tasks for local 3D production

See [spec](spec.md) and [plan](plan.md). Package paths start in godot-game-production/ unless prefixed with tests/, README.md or specs/.

## Phase 1 — Setup
- [X] T001 Check branch, local engine binaries and installed package baseline against SKILL.md (FR-01, FR-06).

## Phase 2 — Foundation
- [X] T002 Add failing route, geometry, comparison and delivery cases in tests/test_local_3d.py and tests/test_local_3d_engines.py (FR-03, FR-05, FR-07, SC-03).

## Phase 3 — US1 Local work
- [X] T003 [US1] Route native work before providers in SKILL.md, references/runtimes/, references/production-assets.md, references/model-generation.md and references/godot-3d.md with references/3d/production.md (FR-01, FR-06, SC-01).
- [X] T004 [US1] Verify host and installation compatibility using tests/test_local_3d.py and tests/test_model_provider_contract.py (FR-01, SC-01).

## Phase 4 — US2 Form
- [X] T005 [US2] Implement scripts/form_sections.py and verify usable profiles, UV and invalid paths (FR-03).
- [X] T006 [US2] Add mask and landmark mode to scripts/compare_3d.py with tested overlays and incomparability (FR-02, FR-03, SC-02).
- [X] T007 [US2] Write focused reference, shape, domain and finishing guides under references/3d/ and exercises in tests/behavioral/local-3d.md (FR-02, FR-04, FR-07).

## Phase 5 — US3 Handoff
- [X] T008 [US3] Add scripts/blender_audit.py, delivery mode in scripts/compare_3d.py and preservation guidance in references/3d/ (FR-03, FR-04, FR-05).
- [X] T009 [US3] Exercise tests/fixtures/local_3d/ through Blender, fresh import, model_artifact.py and Godot using tests/test_local_3d_engines.py (FR-05, SC-01, SC-02).
- [X] T010 [US3] Document commands, limits and attribution in references/3d/, references/third-party-notices.md and README.md (FR-07).

## Phase 6 — Verification
- [X] T011 Run both suites and inspect evidence, installed layout and final diff, record results here (FR-06, SC-03).
- [X] T012 Obtain independent review of the full change, handle findings and record final status here (FR-07, SC-03).

## Dependencies and execution order
T001 → T002 → US1 → US2 → US3 → T011 → T012. Run serially for shared files. Independent checks can overlap, e.g. host docs and provider tests in US1, geometry and masks in US2, source and imported file reads in US3.

## Checkpoint
2026-12-15 on 006-local-3d-production, base 93bf1b2. Spec Kit setup-plan and setup-tasks resolved this feature. The pre-implementation consistency check mapped FR-01 through FR-07 and SC-01 through SC-03 to T001 through T012 with no gaps or constitution conflicts.

- T001 to T004. Isolated branch and installed-package baseline checked. The control lacked local Blender construction and species guidance. A fresh exercise with the updated skill selected local construction without provider resolution. Provider contract checks passed. Kimi compatibility was checked through routing and package tests only.
- T005 to T010. After initial failures with missing tools and guidance, profile, mask, landmark and delivery checks passed. The original fox went through Blender 4.5.11 LTS, a saved GLB, fresh import and the existing GLB inspector (15,872 triangles). A one-frame shift caused about 0.007 units of drift. Synchronized sampling at 12/24 seconds kept the 0.005 tolerance. Both sampled silhouette masks matched on this example. Godot 4.7 Mono rendered the fox and verified animation with an independent second instance. The test process used the existing local .NET SDK. No external model service was used. Other domains have exercises in tests/behavioral/local-3d.md. This run does not establish general artistic quality.
- T011. The repository suite ran 402 tests with 17 symlink skips on Windows (WinError 1314). The package suite ran 45 tests without skips. Zero failures. The engine test used the installed layout. Reviewed the final diff and checked whitespace.
- T012. Independent review of tree d119b26 found that loose vertices could hide a gap, animation times and scale needed validation, material presence could mask a lost face assignment, and the fixture location needed clarification. Added failing regression cases and verified fixes, including the Blender contact and assignment probes. Follow-up review of 93dcdd6 confirmed the corrections without further findings. Keep independent review because it exposed defects beyond the original example.
- Publication. Version 1.1.0 introduces explicit skill versioning in SKILL.md and README.md. The public change includes the synthetic test fixture and excludes personal study assets.
