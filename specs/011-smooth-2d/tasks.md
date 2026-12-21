# 011 · Tasks

[Spec](spec.md) · [Plan](plan.md). Execute in order, iterate on evidence within each story.

- [x] T001 [US1] Read 1.5.0 control and write failing engine and corruption tests in tests/test_smooth_2d.py (FR01 FR02 SC01 SC02).
- [x] T002 [US1] Implement motion_2d.gd and verify positive and negative cases (FR01 FR04 SC02).
- [x] T003 [US2] Prove an original gait, bake and consume walk and run and the sparse control in the example (FR03 FR04 SC02 SC03).
- [x] T004 [US2] Verify transitions, support, speed, loop closure, and rendered 60 fps movie (FR03 FR04 FR05 SC03).
- [x] T005 [US3] Update the conditional guide and 1.6.0 routes. Exercise the extracted guidance (FR01 FR02 FR05 SC01).
- [x] T006 [US3] Run regressions, review independently, fix and retest affected behavior (FR01 FR02 FR03 FR04 FR05 SC04).
- [x] T007 [US3] Reopen example archive, install backed-up local package and verify files (FR05 SC04).

## Evidence

- T001–002. Control on installed 1.5.0 distinguished exposure counts but found no bundled 60 Hz production or cadence tool. The new test failed with the absent script, then the viewport bake passed. A repeated-slot control exposed early termination of the count at the first bad slot. The corrected checker reports holds across the entire well-formed trace, while rejecting an unexpected schedule.
- T003. Rough silhouette sheets approved to continue with near/far limb contrast. Baked registered 384 × 320 drawings using 4× MSAA in Godot 4.7 Mobile. Two loops each in the player gave 60/24 distinct textures, zero holds. Sparse controls failed with 12/6 textures and 96/36 holds.
- T004. Corrected a self-intersecting scarf notch, knee direction and excessive ankle lift during compression. Max course joint delta dropped from 91.27 to 21.75 px. Peak support-anchor drift below 0.001 px. Separated live rendering from deterministic recording. Rebuilding vector scenery initially overwhelmed physics playback. Scrolling cached layers restored 720/720 observed simulation ticks over 12.046 seconds at 1440 × 810 on RTX 3060. The 60 fps video is a separate controlled capture.

- T005. A fresh reader working only from the extracted package correctly distinguished 60 updates from 15, gave the native baker and exact two-cycle API, and preserved deliberate pixel holds and required generated-art sources.
- T006. 440 repository cases (17 Windows symlink privilege skips), 45 package cases and the JS grid completed without failures. Independent review of 8618bd1 and the example caught an unmeasured 24 px toe slide on braking, missing course validation and insufficiently strict digest and size strings. Reproduced defects before correction. The final step now plants the leading foot on tick 302 and lifts the other by 12.86 px. Added toe and heel probes, corrected tilt at compressed landing and verified every course tick. Real-engine regressions for casing and sizes and nine negative trace cases passed. The reviewer confirmed closure on bdbcdfd and corrected example sources. One owner plus separate motion review identified visible faults outside the original numerical checks. Retain this combination.
- T007. Re-baked and recorded corrected sources. Godot 4.7, 1440×810 on RTX 3060, live 720 ticks in 12.045592 s, zero skipped after warm-up, p95 23.462 ms. These measurements are specific to this fixture. Decoded all 720 movie frames at 60 fps, inspected wrap, jump, landing and brake strips. Reimport and replay from the 25-file example ZIP gave byte-identical records. SHA-256 b52df787d78c3f3efd16e00c6bcb580ac0e7c3dd3e93f46194b03ded937431ec. Verified 72 prior files before installation, preserved 1.5.0 and backed up replacements. All 74 installed files match the validated package. No publication.
