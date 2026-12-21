# 008 tasks

[Spec](spec.md) · [Plan](plan.md). All skill paths below are under godot-game-production/.

## Setup
- [x] T001 Compare pinned sources, constitution and control exercise in research.md (FR-07).
- [x] T002 Record negative CLI and behavioral cases in tests/test_visual_workflow.py, tests/test_grid.js and tests/behavioral/visual-workflow.md before changes (FR-01 to FR-06, SC-01).

## US1
- [x] T003 [US1] Implement scoped guide preview and bounded continuation in scripts/workflow_3d.py, link SKILL.md and references/3d/production.md (FR-01, SC-01).
- [x] T004 [US1] Create offline grid in scripts/ and artist guidance in references/3d/inspection.md. Check real anchors and exclusions (FR-02, SC-01).

## US2
- [x] T005 [US2] Extend scripts/blender_audit.py to check saved names and isolate explicit meshes. Exercise missing inputs (FR-03, SC-01).
- [x] T006 [US2] Implement scripts/material_delta.py, compare consistent previews and confirm a deliberate fault (FR-04, SC-02).

## US3
- [x] T007 [US3] Add bounded transfer, optional trace and interruption guidance in scripts/workflow_3d.py and references/3d/inspection.md (FR-05, SC-03).
- [x] T008 [US3] Add independent import and timeout cases to scripts/godot_probe.py and references/godot-checks.md (FR-06, SC-03).

## Integration and verification
- [x] T009 Update attribution, README.md, SKILL.md and cross-links. Exercise from a clean package (FR-07, SC-04).
- [x] T010 Create and inspect fresh editable models, test GLBs and Godot captures. Document results here (FR-08, SC-01 to SC-04).
- [x] T011 Run regression and a fresh reading exercise. Complete independent review and verify corrections (FR-07, FR-08, SC-01 to SC-04).
- [x] T012 Install the reviewed package locally, compare all bytes and deliver the verified archive (FR-07, SC-04).

Sequence T001–T002, US1 through US3, T009–T012. Visual and import trials use disposable projects only. Each changed behavior starts with a failing example.

## Verification record

- The local checkout started at 396017f. A separate reader using 1.2.0 found generic review and mask checks. With the extracted 1.3.0 candidate a fresh reader chose the robot, prop and plant guides, honored exclusions in the mixed brief and identified the correct signed offset and diagnostics. This measured discoverability. The following executions used original assets created for this investigation.
- Initial failing cases covered guide selection, receipt reuse, grid math, copying, isolation, comparisons and import. Final extracted preview and reads delivered 2, 5 and 2 guides across design, model and export under a 32,000 character budget. The offline page in Chrome measured a manually selected elbow center moving about 12 px right and 29 px down on the 760 × 566 joint render. Grid, grayscale, hiding points, reset and an incompatible aspect were exercised. No remote provider was used.
- Blender 4.5.11. The first close view showed the arm protruding through the wrist. Revised elbow and cap geometry, preserved the grip, checked the same camera and an oblique view. Saved Bot, Can, Sprout and Dew as editable Blender sources plus GLBs. Reopened Studio with lighting and cameras and performed a test render. Delivery inventory comparisons reported no listed differences at 0.001 for each pair. A request including an absent mesh failed. A contact check found zero triangle intersections for pitcher–pot, spout–plant and pitcher–plant. The gripper overlaps the handle in this static pose. No rig or moving clearance claim.
- In two fresh controlled views, the changed orange-to-blue GLB preserved all alpha bytes. The quarter mask IoU was 1.0. Fractions of foreground above 0.02, front and quarter, were 0.034% / 0.024% for the exported can, 68.53% / 69.63% for the deliberate pigment change and 0.113% / 0.142% across the unaltered diorama export. Inspected the original views and the differences separately.
- Four verified copies matched sender hashes. A duplicate destination and a wrong sender digest were rejected. Trace records separated guide reads, copies and attestation. In separate disposable projects, Godot 4.7 timed out at one second with 78 bytes retained, matching hash and only one failed import stage. With a 120-second limit import and resource checks succeeded. A Forward+ scene instantiated each GLB twice, with 18, 10, 3 and 2 meshes in Dew, Bot, Can and Sprout respectively. All 103 surfaces in Dew had materials. The 1200 × 960 native capture preserved the face, droplets and grip, with harder shadows than in the studio. Static diagnostics only.
- Independent review of fc774d1 exposed hidden collections, ambiguity across libraries, render color overrides and lost guide context. Four additional failing checks also covered masks and malformed evidence. Corrected those cases. Pixel equality uses decoded RGBA since camera names and timing change PNG metadata. Targeted independent re-review of 17ea20e confirmed the fixes and checked all six measured comparisons. Keeping the independent reader separate from the technical reviewer proved useful for distinguishing discoverability from actual behavior.
- Final regression ran 436 cases, 419 passed and 17 Windows symlink cases skipped with WinError 1314. All 45 bundled cases passed in a clean extraction. Node grid checks and skill validation passed. Installed locally after verifying the 1.2.0 baseline and making a backup. Verified all 68 files against the archive, installation and checkout. The installed helper reproduced the comparison report byte for byte. Atelier.zip includes 57 verified entries with models, renders and evidence. No game repository or external service was changed.
