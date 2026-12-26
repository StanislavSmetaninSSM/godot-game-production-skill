# Motion, feedback and coverage

For a mechanical rhythm at normal speed, see [natural movement](natural-motion.md). Compare successive swings of each limb before judging the contribution of loose parts.

Use for character motion, contacts, attacks, transitions, reactive surroundings
and time-driven effects. Preserve the approved technique: frame-by-frame sprites,
2D rigs, 3D skeletal animation and physical/procedural motion are all valid.
Do not replace a style with cut-out rigs merely to simplify measurement.

For tails, hems, hair and straps, follow [secondary motion](secondary-motion.md). For garment clipping or occlusion, verify [character contacts](character-contacts.md).

For fluid 2D movement, follow [smooth 2D motion](2d-smooth-motion.md) and verify both the consumed poses and elapsed frame delivery.

For 3D foot placement or a moving grip, use [runtime IK](3d/runtime-ik.md) to compare actual contacts after skeletal modifiers.

For an approved generated frame-based 2D technique, read
`animation-2d-production.md` for the per-action drawing/exposure/feasibility record,
rough-before-detail motion test and real video/purple-key or individual-image source
branches. Source frames support the coverage and target-build checks below; neither
their count nor correct mechanical events establish convincing movement.

For 3D clips use [animation authoring](3d/animation.md) to construct the action and inspect sampled transforms before judging actual scene playback.

## Judge the movement, not only its bookkeeping

Before detailed frame multiplication or content that depends on a new movement,
review a complete rough timed sample through the actual production animation path.
Then judge the final art in translated normal-speed gameplay at native play scale.
Contact accuracy and source identity are necessary checks; separately assess body
articulation, weight/support transfers, arcs, rhythm, anticipation, impact,
follow-through, recovery and start/stop/loop transitions against the approved style.
Reject a rigid illustration sliding between locations or abrupt unrelated poses
when continuous body action was promised, even if gameplay and trace checks pass.

Report render FPS, distinct meaningful drawings, timeline slots/holds and actual
pose-exposure cadence separately. For distance-driven clips, use actual owner speed
and stride rather than the source asset's reference-speed label. A long capture
can contain only two authored poses, and several named actions can alias one
inadequate sequence. Inspect that distinction before accepting coverage. A few rig
keys with runtime interpolation or an approved intentionally held/limited animation
are judged by their own visible contract; a blanket PNG-count threshold is invalid.

## Distinguish gait from recording speed

For a mechanical four-beat gait or a stiff tail during travel, read [quadruped walk](quadruped-walk.md). Compare each paw at matched fractions of successive swings and compare whole groups of footfalls at normal speed. Check toe roll, timing between limbs, loading at both ends of the spine and tail response without wind.

Check the simulation step, actual travel in world units, post-draw timestamps, source frame count and decoded presentation timestamps. A stable 60 Hz walk can still look like a run. Measure cruise speed, stride length between consecutive contacts of the same foot and stride frequency. Their product should match the travel speed. Compare footfall order, support duration, lift and body bounce to the requested gait. For a relaxed four-beat quadruped walk stagger all four contacts and keep overlapping planted phases. Simultaneous diagonal contacts suggest a trot. Track each supporting paw in the surface frame and report slide separately from intentional pivots.

Fix distance, foot targets, weight transfer and cadence in the controller. Capture at normal speed without duplicating frames or changing playback rate. Preserve the old turn as a separate regression clip or pose sweep when gait changes invalidate frame-by-frame comparisons.

## Declare the coverage before capture

Extend the existing playtest matrix with one row per meaningful claim. Give each
row a stable check ID, actor/object, action and transition, direction/view/support
condition, input/prior state, expected outcome, measurement and units, justified
tolerance, capture/trace identity, and applicability. Cover only the promised
features. Include affected failure/retry paths and the integrated journey under
`gameplay-evidence.md`; focused diagnostic fixtures retain its provenance rules.

Distinguish required rows, reasoned non-applicability, and unverified rows. Missing
data is not non-applicability. Review the planned IDs against actor/action/state
inventories: a tool cannot discover a direction or character omitted from both
the plan and the trace. Preserve that plan's identity with the diagnostic inputs.

## Choose useful measurements

| Claim | Measurement and conditions |
| --- | --- |
| Planted contact | Point drift relative to the actual support during confirmed continuous stance; separate swing and support changes. |
| Pose continuity | Root-relative motion across sampled transitions; inspect frame strips for discontinuity and attachment errors. |
| Attack and effect alignment | Authoritative attack/hit timestamp versus visible contact/feedback; source point versus visible emitter in each relevant pose/facing. |
| HUD | Supported viewport/text-scale extremes and actual longest localized messages, simultaneous overlays and transitions. Inspect clipping, wrapping and overlap. |
| Temporal effects | Time-spaced captures through onset, steady state and fade; check frozen motion, phase jumps, occlusion and disappearance. |

Define tolerances from the approved style, gameplay contract, pixel/world scale,
sampling cadence and noise. Do not import an unexplained one-pixel, percentage,
FPS or human-gait threshold. For intentionally stepped art, preserve holds and
designed pose changes; a continuous-motion acceleration bound may be inapplicable.
Record that reason and use cadence/contact/transition frame review instead.

Capture state, event and animation samples on a shared simulation clock. Record
tick/sample intervals, dropped frames, pause/time-scale behavior and coordinate
space. Do not align an unsynchronized wall-clock recording by guessing. A hit
cannot be inferred from a sword-near-enemy still.

Use `python scripts/motion_check.py` with `quality-tools.md` for four scoped
measurements: contact drift, relative pose acceleration, anchor distance and
event offset. It checks declared coverage and numeric observations. HUD layout,
frozen effects, visual attachment, ground penetration and aesthetic quality still
need project instrumentation or frame/video review; do not claim the helper
automates them. Missing required observations keep the affected claim pending.

## Instrument the authoritative owner

Reuse the project's capture harness and extend the owner of a fact when needed.
Gameplay owns movement/contact/hit decisions; animation and effects consume the
published transition. Export those facts and the rendered points used by the
consumer, linked to the same frame/time. Never make the diagnostic collector a
second state machine or infer an unavailable damage event from a visual effect.

Point/reference vectors must share a declared space and units. For moving or
rotating supports, use a contact anchor transported by the full support transform
or express both points in support-local coordinates. Subtracting the platform
origin alone does not remove rotation. End a stance at support changes; mark a
non-contact boundary between intervals so the checker does not join them.
For pose continuity, use root-local coordinates when root rotation matters.
Project-specific export code must be tested against the locked Godot version;
the helper neither connects to Godot nor authenticates its declared provenance.

## Make reactions share a cause

For each promised action, record its authoritative event and the applicable
immediate/short/settling responses: pose, contact sound, VFX, world response and
camera response. Set their order/timing from the action, preserving accessibility
and camera preferences. Do not add shake, particles or ambient creatures to meet
a universal quota. A shared wind/time/event source can coordinate vegetation,
cloth and sound when those systems belong to the game; consumers retain their
own appropriate response, not competing causes.

Inspect response onset, peak and settling, interrupted actions, pause/resume and
representative adverse views. A user-reported defect gets a reproduction and a
check of the affected class: for a mirrored muzzle error, inspect other relevant
facings and held items. A passing synthetic trace proves the diagnostic algorithm;
only target-build captures can establish the game's behavior. Submit findings
in the measured review format from `visual-quality.md`.

For an animated character, inspect [character art in motion](character-art.md) alongside telemetry. Sample what remains visible through turns, expressions, overlapping effects and contact.

## Frame pacing in Godot

Use this when movement hitches even though the average approaches the refresh target. First compare the simulated motion and the spacing of actual draws. Keep the original scene path, camera, renderer, resolution, MSAA, lighting, pose order, action lengths, contacts and materials. Make a baseline and a separate candidate. Agree on a percentile, a worst interval and a maximum drift from the schedule before tuning. State the duration, warm-up, device and measurement boundary. A cap is only a request.

### Measure before optimizing

1. Record a monotonic microsecond timestamp and the **displayed** pose ID in the same order at `RenderingServer.frame_post_draw`. A physics callback, an animation index before drawing, smoothed delta, MP4 metadata or a fixed-FPS run cannot establish real-time pacing. Preserve every observation including stalls. If using a different rendering thread, verify which image the callback describes. A viewport event alone cannot prove monitor scan-out or input latency.
2. Compare against a second observer in the normal launch. Keep the same scene and rendering options. Run one performance test at a time. Use preallocated memory when possible, then write logs after the last measurement. Profile solver, geometry generation, upload, scheduling, rendering and capture separately. Move screenshots, GPU readback and expensive checks to an independent content run. Identify submitted CPU geometry and actual mesh readback separately and verify their correspondence.
3. For a continuous, one-pose-per-frame 60 Hz take, use [frame_pacing.py](../scripts/frame_pacing.py). Input is UTF-8 JSON with `mode` equal to `play` or `live` and a `draws` array. Each row starts with `[monotonic_microseconds, zero_based_pose_id]`. Do not renumber frames or discard repeated observations. Keep recorded skips and a fixed-rate override in the log if present. The caller must verify the original launch flags and timing source. An edited label cannot certify a real-time run.

   `python scripts/frame_pacing.py walk.json --count 5400 --fps 60`

   The Ember fixture uses 120 pre-roll ticks followed by 5,400 poses (5,399 intervals). Its example gate requires a mean within 0.01 Hz, nearest-rank p99 of absolute interval errors at most 1 ms, and both worst absolute interval error and accumulated phase error at most a quarter period. Phase is measured against the first display and the intended cadence. Check early intervals too. Exit 0 means that example budget passed, 1 reports a timing miss, and 2 rejects incomplete or unsuitable data. Other targets need their own explicit budget and pose policy, especially intentional holds, interactive games and variable refresh displays.

### Fix the measured source

- Keep scene access, physics queries, final submission and display on the main thread. For expensive mesh work, pass independent numerical snapshots to bounded worker jobs. Give each outstanding job a private deformation buffer. Consume by pose ID, retain the matching camera, face, attachments and environment, and join all jobs on exit. Avoid feeding restored display matrices back to the solver. Verify a cold start, the last pose and stopping early.
- A predetermined non-interactive walk through static obstacles can prepare several poses ahead. Do not predict player decisions or future dynamic collisions using that shortcut. Account for memory and input latency. Interactive controls require an appropriate latency budget, invalidation on state changes and checks for stale transforms.
- A fixed-rate presentation may use deadlines relative to one monotonic origin to avoid compounding late sleeps. Keep time-critical waiting out of the physics solver. Measure time left after expensive work, clock overshoot and the cost between release and actual draw completion. Bound any active wait, report CPU cost, and support the chosen renderer. Never delay a timestamp after presentation to manufacture stable results. If the device misses budget, report the failure and retained worst frames.
- Verify content separately against an unchanged reference. Compare topology, final positions, normals, UVs, transforms and sample pixels, including fast motion and contacts. Then repeat the full uninterrupted real-time take with all quality settings intact. Use a timing plot and original logs to show cadence. A smoothly encoded film illustrates the art only.
