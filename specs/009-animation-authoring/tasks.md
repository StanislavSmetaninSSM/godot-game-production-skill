# 009 verification and tasks

[Spec](spec.md) · [Plan](plan.md) · [Research](research.md). Skill-relative paths below use godot-game-production as root.

## Setup
- [x] T001 Record sources and boundaries in research.md and spec.md (FR-01, FR-02).
- [x] T002 Capture a 1.3.0 control reading and failing fixture in tests/test_animation_sample.py (FR-01, FR-03, SC-01, SC-02).

## US1
- [x] T003 [US1] Write references/3d/animation.md, connect motion routes, README.md and version. Check exclusions and a fresh reading (FR-01, FR-02, SC-01).

## US2
- [x] T004 [US2] Implement scripts/sample_animation.gd and check successful and broken imports with the fixture (FR-03, SC-02).

## US3
- [x] T005 [US3] Block walk, greeting and fish motion. Build, save and export original models outside the skill (FR-04, SC-03).
- [x] T006 [US3] Inspect movement, stance, seams, angles and one-shot recovery from fresh imports. Record findings and encode previews (FR-03, FR-04, SC-02, SC-03).
- [x] T007 [US3] Run regression and independent review, resolve findings, verify the retained contracts (FR-02, FR-05, SC-01, SC-04).
- [x] T008 [US3] Preserve 1.3.0, install reviewed 1.4.0 locally and verify archives, videos and sources (FR-05, SC-04).

Sequence T001–T008 with real trials informing refinements before review.

## Verification record

- A 1.3.0 control reader inferred a viable gait but found no packaged imported-track sampler. A fresh reader of 1.4.0 located the concrete timings, executable node and bone cases, root/weight distinction, sampling limits and timing-only exclusions.
- RED. The disposable animated GLB failed before the helper existed. The first Godot 4.7 import removed the loop suffix. A scale peak at 0.50 s was reduced and shifted to 0.533 s. The isolated test disables optimizer reduction to check the actual authored peak. Positive translation, endpoint, scale and nine rejection cases passed. Normal imports for the real models used default optimization.
- Created Pip and Sumi in Blender 4.5.11 at 30 fps. Before detailing, inspected four rough poses per action, including profiles. The full rough playback was captured retrospectively, after detail work. Corrected wing/head separation, color boundaries and the distant runway. The actual sampler checked eight node or bone cases. A named clip, static screen or capture count alone did not establish playback.
- Reopened the Blender sources and imported GLBs. Isolated nonparticipating tracks from the previous action. The selected bird wing and foot components matched to six decimal places in six poses per action. The leaf bone display length differed after import. Compared a fixed local marker and independently compared deformed fish geometry in six poses with generated bone widgets off. Maximum bidirectional nearest-vertex distance was 0.00000767 units or less. Koi vertex colors existed in the file but the first imported surface ignored them. Changing the order of surfaces restored the pattern. Rechecked the new hash, rendered appearance and pose traces.
- Actual Godot 4.7 Forward+ playback, advancing at 1/30 s. Three translated Waddle cycles, one Salute with exactly one completion event and two Current cycles. The key turned −6.28319 rad around its local Z per stride. Peak support drift for both feet was below 0.000008 m/s. Sampled grounded vertices were within 0.001 m of nominal ground. Adding 0.20 m/s to the trace triggered measured failure. Salute returned to rest after high points at frames 19, 32 and 48. Waddle entries at 0.21 and 0.68 s were interrupted with a blend to Salute. Both feet recovered by 0.30 s and wing translation reset on return. The fish tail marker spanned 0.587 m laterally and its two cycles matched at sampled times. No claim about unobserved subframes or gameplay.
- Independent review of d898415 found no blocking skill defect. Separate visual inspection caught the missing colors, identified a potential runway discontinuity and questioned rough playback coverage. Extended the runway, repeated the relevant render, retained the original rough sequence for comparison and clarified interval limits. Review helped identify weaknesses outside the numeric tests.
- 438 repository cases, 421 passed and 17 Windows symlink cases skipped for WinError 1314. All 45 extracted package cases passed. Node grid checks passed. All 390 studio and 298 engine frames decoded successfully, plus 298 rough frames and 30 GIF frames. Verified 28 entries in Clockwork.zip. The independent closeout of 2d03aee confirmed the revised guide, clips and README. Verified 38 internal guide links. Preserved the previous package, checked 70 installed files against the extracted 1.4.0 archive and checkout, validated skill metadata, and reproduced the 120-interval Fan bone result with the installed command. No external publication or live game edit.
