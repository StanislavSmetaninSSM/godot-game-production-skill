# 010 · Runtime inverse kinematics

The user accepted the concrete 1.5.0 proposal in conversation and explicitly requested autonomous implementation, original models, motion and live checks. This is the record of that approval. Scope covers a local skill update and a standalone demonstration. There is no unresolved product decision.

## Scenarios

1. US1. A creator needs to keep the animated stride while matching feet to actual steps and a slope. They must distinguish imported motion from runtime adjustments, surface detection, contact lock, and pelvis compensation.
2. US2. A four-legged mechanical spider crosses broken rock with independently supported feet. A swordsman changes guard while the support hand follows the handle. Each trial must include a matching run with IK disabled.
3. US3. A user can watch the evidence, run the example and reuse the local instructions, scripts and editable models.

## Requirements

- FR-01. Add conditional 3D IK authoring, failure diagnosis and runtime validation to Godot Game Production 1.5.0. Preserve 1.4.0 commands, game approval, evidence, scope, release ownership and 2D routing. Use local tools. No publication or existing game modification.
- FR-02. Generate three original rigged models and base animations. Use evaluated movement in Godot 4.7. Include secondary movement without allowing it to displace a planted limb.
- FR-03. Implement the knight and four-legged spider trials. Query collision, align feet, respect stance and swing, stabilize targets, adapt body height, handle reach and missing support. Include stairs, incline and uneven rock.
- FR-04. Implement the swordsman with one authoritative moving weapon, changing poses, a secondary grip target and an elbow guide. Avoid feedback and impossible stretching.
- FR-05. Record matched off/on runs with the same source clips, path, timing and framing. Measure final contacts, drift and grip over time. Include negative cases and visual review. Keep local source, clips, runnable demo, videos and numerical evidence.

## Acceptance

- SC-01. Each model and motion is observable after import. Provide three paired comparisons at native playback speed with at least two gait cycles and multiple guard poses.
- SC-02. On valid declared stance intervals the enabled trials reduce positional error versus the baseline. Check gaps, drift and sole orientation. For grip measure both separation and orientation. Target under 5 mm positional error and under 2 degrees for supported poses in this meter-scale fixture. Log failure cases separately. Do not claim a general gameplay verdict.
- SC-03. Real engine tests exercise a named two-bone chain, target orientation, pole, no-hit or out-of-reach handling and ownership. Baseline and final reading exercises, regression and independent review cover the skill.
- SC-04. Verify installed bytes, archive contents, videos, project launch, editable models and version. Keep 1.4.0 recoverable.
