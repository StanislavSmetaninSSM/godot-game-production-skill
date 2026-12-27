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

### Standalone Windows presentation

A successful embedded player or a window parked outside the desktop does not establish what happens in a normal window. Test exactly the requested mode. Keep foreground focus, monitor, client size, refresh, renderer, V-Sync policy, display scale and launch flags in the report. A 60 Hz content clock on a different fixed refresh rate will not have an equal number of refreshes per frame. Do not change the user's desktop settings. State the measured boundary.

1. Launch the real Godot executable directly at a position within a monitor's work area, with a visible client rectangle. On Windows the console wrapper may have a different PID. Avoid `--wid`, hidden startup flags, `--headless`, `--fixed-fps` and movie writing. If testing a single-window configuration, pass `--single-window` explicitly. Test the exported target separately if relevant. Do not generalize a result to other modes.
2. In a disposable copy attach an observer to the existing scene. At [frame_post_draw](https://docs.godotengine.org/en/stable/classes/class_renderingserver.html#class-renderingserver-signal-frame-post-draw) retain monotonic time, the submitted pose and actual window state. Cross-check the PID and [native HWND](https://docs.godotengine.org/en/stable/classes/class_displayserver.html#enum-displayserver-handletype) against a separate observer. Verify the entire client rectangle is on a monitor in physical pixels. Negative desktop coordinates alone are valid. Log owned, embedded, minimized, invisible and cloaked windows, and every sampling gap. Do not infer foreground or lack of occlusion from visibility. Preserve all signals and save after the run.
3. Count **adjacent repeated pose IDs** in addition to skips. A late system wake-up can consume multiple physics steps or lose notifications. If presentation waits for a missing physics credit, subsequent refreshes can repeatedly submit an old pose even when the animation index advances in order. Simulate a missing notification after warm-up. Confirm that elapsed time, pose count, image content and frame timing are all being checked.
4. For a scripted, deterministic presentation with independently prepared poses, the next pose can be submitted once per render iteration against absolute monotonic deadlines. Keep the original pose timeline, hold durations, sample rate and order. Keep the first deadline when recovering from a stall. Use a bounded preparation queue and wait for its matching result. Never conceal an overrun by dropping or relabeling draws. **Interactive gameplay and physics stay on the simulation clock.** Use interpolated presentation of simulation snapshots, bounded input latency and a separate pose policy for intentional repeats. Do not run player logic or move collision bodies once per render iteration.
5. Repeat a normal walk and a walk with landmark tracking. Compare both against preserved content using head, paw, tail and face tracks, mesh samples, camera and matched images. Collect rendered images in a third pass outside timing. When a run fails, keep its log and compare pose work, presentation wait and post-render cost at the worst frames. A long delay before a callback does not by itself identify the driver, scheduler or GPU as the cause.

#### Choose a screen before measuring

A Godot window can stay visible without keyboard focus. In the Sorrel walk, the same unfocused window first had five unobstructed sample points and later had none. The 99th percentile of the absolute frame interval error rose from roughly 0.56 to 13.4 ms across these two spans. Treat that association as a reason to reproduce the change. Keep the whole failed run. Optimizing meshes or reducing animation samples would erase the comparison.

- For a standalone 60 Hz demonstration, copy [window_placement.gd](../scripts/window_placement.gd) into the Godot project. Call `var placement = preload("res://window_placement.gd").place(get_window())` once at startup **before warm-up**. Use this in a test harness or opt-in demo. Respect an existing player position or monitor preference in a game. Pass a Godot screen index as the second argument to request a particular display.
- Automatic selection prefers a fitting secondary work area near 60 Hz (within 0.5 Hz), then a matching primary. If no rate matches it prefers a fitting primary. The helper centers the outer frame including decorations. An empty dictionary means no move was made. Check returned bounds, reported rates, actual client coordinates and size after the move, especially across different DPI scales. Never silently shrink the viewport, change desktop refresh, or span two monitors to make a test pass.
- Record the initial screen choice with the native observation log. Compare focus and the five hit tests separately. Align each observation to elapsed time by subtracting the engine's first wall timestamp from the sample wall timestamp. Use monotonic draw timestamps for interval measurements. Treat changes between samples as approximate. Compare the longest intervals with the last visible and first obscured samples. A visible window can still miss deadlines.
- Test normal playback first. If another window covers the test, a separate run can temporarily pin **only the demo window** with `get_window().always_on_top = true` before warm-up. Do this only when appropriate, disclose the mode and leave ordinary playback unchanged. Never steal focus in a loop. Keep pinned results separate from ordinary runs. Apply the original full-run limits to both. A passing pinned run says nothing about a covered window.
- Compare matching captures outside the timed run. Preserve the model and animation files, camera, scene settings and effects. For deterministic clips compare every pose, including facial shape weights, using the same joint order, and check rendered pixels at registered frames. Report engine draw cadence separately from physical display refresh.

#### Collect and score a window run

Use the [native probe](../scripts/window_probe.py) on Windows with Python 3.11+. Pass an unused file path, the mode, then the real executable and its arguments. The process must exit on its own when the predeclared sequence finishes. Configure an engine observer in a test copy first. The native probe does not inject code into Godot. This example expects the scene to save `draws.json` and `runtime.json` itself. Select a position within the target monitor. Exclude calls to capture video or synchronously read geometry from this run.

```powershell
python scripts/window_probe.py windows.json play $env:GODOT_BIN --path $project --position 80,80 --resolution 1280x720 --single-window --disable-vsync res://Walk.tscn
```

In the scene's observer, sample `OS.get_process_id()` and `DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, get_window().get_window_id())`. Exercise these calls, the window queries and both clocks in pre-roll. At each draw check the window against the requested mode, handle, client size and rendering quality, plus the pose against the **displayed** sequence. Record the actual first and last observations using `Time.get_ticks_usec()` and `Time.get_unix_time_from_system()`. Keep expensive serialization outside measured intervals. Attach the metadata observer before any last-frame listener that flushes logs or quits, then write at exit. Compare the order of callbacks against the timing log.

#### Evaluate the evidence

`python scripts/window_pacing.py draws.json runtime.json windows.json --count 5400 --width 1280 --height 720`

The [window validator](../scripts/window_pacing.py) applies the same Ember budget as [frame_pacing.py](../scripts/frame_pacing.py). Exit 0 means timing passed with complete window evidence, 1 means timing failed, 2 means the evidence is unsuitable. It does not start the game. Use the following UTF-8 JSON records.

- Draws use the frame pacing format above. Include `skips: 0` and no fixed-rate override. The two probes must use the same `mode`, either `play` or `live`.
- Runtime records the engine's positive integer `pid` and `hwnd`, `mode`, `count`, `width`, `height`, engine `args` array and `bad_at` (−1 for no invalid observed draw). Set it to the first bad draw if identity, ordering, visibility, window mode or quality changes. Record `first_us` and `last_us` from the same monotonic clock within 5 ms of the corresponding draws. Include `first` and `last` as Unix seconds for alignment only.
- The external record carries matching `pid`, `mode`, full `command` array, `returncode` and ordered `samples` of `[elapsed_seconds, state, unix_seconds]`. Sample about eight times a second. Allow at most 250 ms between samples, including coverage to both endpoints. Use monotonic elapsed seconds. Check gaps between in-run samples in both time domains. Use Unix time for the first and last partial gaps. Reject clock jumps, accumulated drift over 50 ms and missing state inside the measured interval.
- Only enumerate visible windows of the recorded process. Each state has matching integer `hwnd`, physical client `width` and `height`, booleans `root` and `inside` true, `child`, `owned`, `iconic` and `cloaked` false. Record `foreground` independently. Report focused sample counts. This check measures engine pacing in a sampled visible window. To claim scan-out or end-to-end latency, obtain independent presentation or physical measurements.

- To check for overlap during a visible demonstration, repeat the same run at a stationary position and score it with `--require-points`. The native observer counts how many of five Win32 hit tests (center and corners inset by 5%) resolve to the game HWND. This option requires `points: 5` at **every** sampled instant within the measured window. Missing observations, partial coverage and focus changes are different conditions. Record `five_point_samples` and `foreground_samples` separately. A null hit count means the run has no hit-test data. Input transparency, small overlays and events between samples can escape these checks. Neither hit tests nor keyboard focus prove physical scan-out. If an always-on-top control is appropriate, disclose it separately and do not change the normal player to always-on-top.
