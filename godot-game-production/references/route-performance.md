# Performance across systems

Set the hardware, build, resolution, quality, physics rate, latency tolerances and budgets for cadence, process memory and video memory before measuring. Keep the earliest baseline. Establish a reproducible input stream with a resettable world. Name one owner for each transition and define the failure case. Rehearse on short routes before a full game.

## Cross-system probes

- 2D. Land a real jump on a moving support, turn, initiate an attack, then take a hit. Trace input edges, motion, support ID and local clearance, camera position, active attack, contact, health, visible reaction and audio. A miss must not hurt. Compare frames at contact −1, contact and +1. Check audio on the mixer clock as in `interface-audio.md`.
- 3D. Load both hands on a slope, change support, release the load before operating a door, interrupt, recover and pass a guard. Verify actual grip anchors in world space. Try the door with full hands. Test clearance with the player's shape, also while partially open. Restore control on cancellation. Check the camera sweep, player visibility, patrol clearance and separation from the guard at every tick. Include the obstruction in path decisions. Keep a blocked attempt as evidence.
- Follow each participating module's own acceptance checks. These probes target the connections between systems. They do not establish manual play quality or release readiness.

## Capture

Run the same route twice in a fresh process, then repeat with a different process. Record launch to first draw, resource loading, first route and warm repeat separately. State exactly what was warmed up, including shader or presentation preparation. A new process can still benefit from OS or driver caches. Do not reset system caches. Preserve failed runs and inspect the first bad interval. Ramp the count of objects and active effects in at least three reproducible stages. Record counts actually submitted, not only the configured limit.

On the main thread, connect one post-draw callback. Copy `scripts/draw_observer.gd` into the project. Count physics ticks in the physics loop and rendered frames independently. Capture the most recent completed simulation tick at each draw. Never fill a hole by advancing the physics index from the draw counter. Keep a continuous zero-based index through the repeat.

```gdscript
var probe = preload("res://draw_observer.gd").new()

func after_draw():
    var stamp = Time.get_ticks_usec()
    if measuring:
        probe.observe(stamp, rendered, simulated, actor_us, world_us, fx_us,
            object_count, fx_count)
        rendered += 1
```

Time non-overlapping CPU sections with the monotonic clock. Include simulation, animation and world queries in the appropriate section. Name any excluded work. A script timer cannot attribute GPU cost. Use identical replay with one factor changed, draw calls, primitive counts and a renderer profiler to investigate rendering. Monitor process resident memory externally including startup and record peak working set. Also sample the engine's estimated video memory. These counters measure different things. Unsupported or missing counters leave the corresponding claim open.

Write `probe.rows` as JSON after measurement. Columns are post-draw microseconds, draw index, latest physics index, character/world/effect microseconds, draw calls, primitives, engine video bytes, object count and active effect count. This instrument targets nonempty rendered scenes with video memory reporting. Missing, duplicated or reordered ticks are failures even at a perfect average rate.

## Compare

Use Python with the skill's scripts directory on the import path. Example budgets below must be adapted in advance to the target.

```python
from route_profile import compare
result = compare(before_rows, after_rows, lap=1200, video_bytes=1024**3,
                 p95_ms=17.67, worst_ms=20.834)
assert result["after"]["within_budget"]
```

The helper checks two consecutive 60 Hz passes, the seam, nonnegative integer telemetry, memory, equal object and effect counts, and the existing frame pacing limits. Lap peak indices are relative to that lap. Inspect the full result, not only the mean gain. Apply `window_pacing.py` independently to each live window using the same stamps, native window samples and `--require-points`. Reject fixed time or a hidden viewport as live evidence. Check process peaks independently.

Counts alone can hide quality loss. Bind the baseline, optimized process and restart to the same scene, seed, camera, settings, route states and event trace. Compare rendered pixels in a separate deterministic capture, including peak load, transitions and effects. Allow only declared tolerances. Keep an unmodified control. For batching or pooling, preserve every transform, instance count, material and shadow rule. Report regressions too. Fewer submissions do not establish lower GPU time or greater FPS when presentation is capped.

## First-frame faults on reset

Call `route_profile.check_replay(rows, lap=1200, reference=baseline_pass)` on a separate gameplay trace. Each row is a flat list of booleans, strings and integers. Quantize geometry at a declared resolution, keep exact flags and preserve every tick including the first. Omit the optional reference for the first baseline. A match establishes repeatability only. Independently assert the expected transitions and miss cases.

Test resets from a deliberately different end state. For instance, finish with an open door and reset it shut. Compare the visible panel with an immediate player-sized clearance query in the very first physics step and across the passability threshold. A queued transform update can leave the old collider visible to this query for one tick. On a Node3D with a pending transform, call `force_update_transform()` before the dependent direct-space query when appropriate, then reproduce both the old fault and the correction. Check partial openings and the first accepted movement. Keep timing evidence separate from gameplay acceptance even on a perfectly paced run.

The same ordering matters on a moving 2D platform. Log the observed foot or collider height minus the live deck height, even while the floor flag and support ID remain correct. Compare it with the platform's displacement in the previous step. An error that follows the displacement with the opposite sign suggests a stale transform. Reproduce on an isolated rise, synchronize the moved platform before the passenger's physics query and repeat the entire route. Do not add a second carry delta if the engine already applies it.

For dense 2D effects, compare repeated tessellation with a shared coverage texture at the same positions, radii and alpha. For repeated 3D scenery, compare per-node submission with spatially grouped instances. Larger batches can increase off-screen geometry. Keep primitive counts alongside draw calls and sample the same camera path. Verify visual differences separately from the speedup.
