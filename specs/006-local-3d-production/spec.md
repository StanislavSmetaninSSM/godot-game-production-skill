# Feature Specification: Local 3D production for Godot games

**Feature Branch**: `006-local-3d-production`
**Created**: 2026-12-15
**Status**: Implemented and independently reviewed. Windows symlink coverage remains unverified.
**Input**: Integrate as much transferable 3D craft as possible from ConstantineJJ/Tools-C into godot-game-production. Local production must work without a Tripo subscription.

## User Scenarios & Testing

### User Story 1 - Produce game assets without a subscription (Priority: P1)

A game creator has approved the intended view and wants to build a model with local tools. The agent chooses between an existing source, Blender authoring and procedural Godot geometry before considering an external job. Codex is the primary host. Preserve local routing on both hosts without provider discovery. Keep Kimi compatibility without adding Kimi or Tripo features or requiring installation.

**Independent Test** — Produce a local example in a clean setup without Tripo, Tools-C or a bridge service. Check the delivered scene in Godot.

**Acceptance Scenarios**

1. Given a user with no subscription, when a new asset is needed, then no paid call, credential check, upload or provider resolution occurs for local work.
2. Given a procedural family, when one representative works, then the existing seed and worst-case evidence requirements still govern multiplication.
3. Given an explicitly chosen provider operation, when it cannot run, then report the existing failure without silently retrying or switching.

### User Story 2 - Turn a design into convincing volume (Priority: P1)

A creator wants an identifiable model from an approved design. The agent distinguishes visible features, required choices, estimates and unsupported hidden surfaces. It constructs the broad volumes and their functional connections before adding detail.

**Independent Test** — Review one stylized character, one animal and one environment example from more than one view. Include a deliberate discrepancy and an occluded landmark.

**Acceptance Scenarios**

1. Given a frontal design, when another angle disagrees, then preserve the approved design and record uncertainty. A diagnostic capture cannot approve a redesign.
2. Given a primitive-looking form, when it is corrected, then inspect its silhouette, neutral volume, alternate view and target distance before detailing.
3. Given different poses, cameras or unknown alignment, then any numerical comparison is qualified or withheld. A good score never grants artistic acceptance.

### User Story 3 - Repair and deliver a model safely (Priority: P1)

A creator needs a local change to a model with valuable UVs, rig or graphics. Diagnosis isolates geometry, contact, material, deformation, export and import issues. Only the affected region and its dependencies are reopened.

**Independent Test** — Preserve source bytes, compare sampled data before and after a fresh import and show a missing component or clip is detected. Check playback or pose in a consuming Godot scene.

**Acceptance Scenarios**

1. Given a pre-existing model, when one part is repaired, then protect unrelated appearance, mapping, animation and intended gaps. Record outstanding checks.
2. Given an apparently successful export, when required information disappears, then flag the loss before release. Keep structural success separate from runtime and visual evidence.

### Edge Cases

Absent Blender, absent image masks, hidden landmarks, unusable references, empty geometry, a deliberate toy silhouette, changed lighting, a fused part, shared data, destructive topology changes, clipped animation, missing textures, unsupported export features, stale measurements and a failed provider job must each have an honest bounded outcome. A narrow 2D request must not enter this route.

## Requirements

### Functional Requirements

- **FR-01** Integrate the local-first choice and conditional guidance into the installed game production skill for Codex and Kimi. Keep existing provider selection and provenance rules scoped to provider operations.
- **FR-02** Carry the approved target, supported dimensions, protected traits, functional relationships, assumptions, tolerances and revision through construction, comparison and handoff in existing asset notes. Separate style inspiration from literal reconstruction.
- **FR-03** Teach actual shape construction including variable profiles, editable curves, joints, silhouette and negative space. Provide usable local tools for geometry, controlled multi-view capture, measurements, silhouette and landmark differences, and export comparison.
- **FR-04** Include load-on-demand craft for characters and stylized faces, creatures and fur, architecture, outdoor fixtures, props, vegetation, roads, vehicles, products, benign articulated mechanisms and environment breakage. Cover sculpting, local recovery, assembly fit, topology, surface transfer, finishing, skinning, deformation, animation and performance.
- **FR-05** Preserve original sources. Verify the delivered file independently of the live source session. Compare relevant scale, structure, material roles and animation. Test actual Godot import, motion and a second instance where appropriate. Record unsupported checks.
- **FR-06** Preserve approvals, image and model provider boundaries, existing GLB inspection, gameplay evidence, independent review, ownership, release facets, and 2D/2.5D behavior. Keep one evidence trail and local corrections within approved direction.
- **FR-07** Include practical examples, routing and negative cases, operator instructions, attribution and repeatable checks in the repository. The installed package must work without access to this repository's development files.

### Key Entities

Approved target and production task, source asset and revision, protected features, comparison view and mask, saved delivery, runtime capture, observed defect and verification result.

## Success Criteria

### Measurable Outcomes

- **SC-01** Both host routes distinguish at least three local choices from an explicitly selected external operation. Zero external model jobs are needed in the local demonstration.
- **SC-02** Three example domains have repeatable exercises. At least one local end-to-end run includes a saved model, two or more views, fresh import and a Godot scene. An altered silhouette, occlusion and a delivery regression have distinguishable outcomes.
- **SC-03** Existing and new automated checks pass or any platform limitations are explicitly reported as unverified. Independent review covers instructions, tools and evidence. Neither file counts nor structural metrics grant game acceptance.

## Assumptions

**Decision history** — The preceding proposal covered a conditional 3D section, Blender construction, reference analysis, local recovery, geometry/capture/comparison/export tools, Godot-native procedural assets and optional external help. The approved scope includes all transferable techniques that work without a Tripo dependency. The subsequent publication request covers the versioned skill on GitHub. Changes to live games and publication of separate model studies are outside scope.

**Approaches** — Integrating original procedures and tools into the existing skill keeps local operation portable. Delegating to a separately installed toolkit would impose an extra dependency. A provider-led workflow would require external access. Adopt the integrated approach. The implementation may choose file layout, diagnostic algorithms and representative fixtures.

**Boundaries** — Develop independently from the concepts studied at Tools-C revision a87ddcb. Do not redistribute its scripts, prose or sample art. No new plugin server, license change, credentials, automatic installs, external jobs or extra approval system. The subject is game art production. Generic non-weapon mechanics only. No promise of artistic improvement without comparative trials. No change to the initial visual review or mandatory target-build acceptance. No outstanding user choice within these boundaries.
