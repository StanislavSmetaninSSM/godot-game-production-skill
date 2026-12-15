# Godot evidence and task routing in 1.2.0

**Feature** 007-godot-evidence-routing · 2026-12-15 · [plan](plan.md) · [tasks](tasks.md)

## User scenarios and testing

### US1 — Trust a Godot check (P1)

A creator tests a single tap and its result. A declared assertion late in the run must be observed. An early exit, a missing resource or a malformed plan must never look successful. A known log exception remains visible with its reason. Moving a resource while retaining its identity must be distinguishable from losing it.

### US2 — Get just the relevant guidance (P1)

A developer asks for input repair without a GLB export. Keep the game task. A review of a roof, a ramp, a road or an animation signal should stay in the right context. For a tracked passenger bus, preserve the body, then fit and verify the new locomotion. Keep review, creation and export separately scoped.

### US3 — Hand off verifiable assets (P2)

A reviewer compares two captures and a reimport. A damaged or wrong-size capture, changed material, light or camera, stale evidence and incompatible views must surface. Separate independent observations from conclusions. The installed package must stand alone.

### Edge cases

Duplicate or missing records, fractional frames, out-of-range inputs, unknown actions, conflicting checks, a final tick tap, interrupted execution, stale file paths, ambiguous tasks and mixed designs. Missing optional tools leave their checks unverified.

## Requirements

- FR-01. Validate plans before running. Require discrete ticks, one predicate per check and a nonempty set of checks. Account for all inputs, assertions and ticks. Observe after physics and release a tap on the next tick.
- FR-02. Provide distinct resource and runtime checks with moved-UID diagnostics, missing dependency failure, separate traceable logs and narrow, explained error exceptions that cannot hide missing coverage.
- FR-03. Route by requested action, host and exclusions. Load the minimum relevant guidance. Preserve game ownership on mixed requests, uncertainty on empty routes and isolated review on review-only tasks.
- FR-04. Add conditional tracked and mixed civilian vehicle guidance with scale, motion, attachment and camera checks. Include atlas, assembly and surface quality refinements.
- FR-05. Verify capture integrity and sizing, extend GLB diagnostics, and document when changed inputs, tools or review scope invalidate a conclusion.
- FR-06. Preserve existing skill identity, provider boundaries, portable local operation, approval chain, ledger, mechanics proof, independent review and release facets. No new service or change to games. Respect external authorship and publish only original work.
- FR-07. Publish the versioned skill to GitHub as 1.2.0 through the existing pull request workflow and verify the tag and installable files.

**Entities** — Task, route, resource identity, scenario, input event, observation, log, asset and review.

## Success criteria

- SC-01. A real Godot test distinguishes successful movement, an incomplete run and broken resources. Malformed scenarios fail before launch. Evidence states exactly what ran.
- SC-02. Mixed, excluded and ambiguous tasks have repeatable examples. An ordinary Godot task avoids Blender context. Negative image and model examples have explicit outcomes.
- SC-03. Regression and installation checks, an independent review and repository verification cover the release. Disclose unavailable coverage. Diagnostic success never grants game acceptance.

## Decisions

The request expressly approved the proposed Tools-C 4.5.0 improvements to Godot checks, routing, negation, context and mixed vehicles, plus publication as 1.2.0. Reuse the skill's local checks and original conditional guidance. A separate upstream router or service would add unrequested dependencies. Keep upstream packaging, bridge deployment, unrelated domains and external assets outside scope. No unresolved product decision.
