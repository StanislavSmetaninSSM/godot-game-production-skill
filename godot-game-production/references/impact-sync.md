# Weapon contact, damage, sound and visible response

Use alongside [3D combat animation](3d/combat-animation.md) or a 2D attack with authored shapes. Preserve existing combat authority, damage rules, audio direction and interrupt policy. A staged strike tests choreography. Add live input, rollback, hit stop, immunity, blocks and multiplayer authority tests only where those systems exist.

## Choose one owner

1. Declare who can hit whom, attack lifetime, permission to interrupt, valid surfaces, reach and rearming rule. Define the expected count for each outcome up front. For a single-hit attack use (attacker lifetime, attack sequence, target lifetime). Resolve several hurtboxes on the same body to one target ID. A multi-hit action needs explicit distinct windows and rearm rules.
2. At each physics step evaluate the actual pose and moving target transforms in a common frame. Preserve the previous samples. Trace from previous to current, including both endpoints and the interior. Match contact geometry to the visible blade taper and armour. Look for protruding trim, an earlier hand or shield obstruction, and the leading face of a fast rotation. Compare the first contact with a second view or independent shape check. Subdivide curved sweeps to a tested error limit. Re-seed after teleports or rig changes.
3. Resolve pre-contact interrupts and collisions in a documented order. Choose the earliest permitted encounter. If several targets compete for one stop, sort candidates by time of impact with a deterministic tie rule **before** committing. A shield or wall may consume the attack. Commit once, then publish that decision to the health, animation, audio and effect receivers. Remove parallel animation-key damage, delayed timers and duplicate overlap callbacks. An interrupt after commitment keeps the result. Never replay consumers when resuming the pose.
4. For an accepted damaging strike, apply health, start the audio command and change a visible joint or body pose in that step. Allow physical recoil to grow afterwards. Use the surface normal, travel, support and mass to select direction and amplitude. Check hand retention, balance, recovery and the defeated state. Validate the actual mesh, with particles and shake isolated. Preserve deliberate authored delays as explicit contracts with their own checks.

## Optional local GDScript helper

Copy [impact_dispatch.gd](../scripts/impact_dispatch.gd) alongside [strike_contact.gd](../scripts/strike_contact.gd). One dispatcher per attacking actor, one continuous observer per weapon and target pair. This example implements one damaging hit per victim per attack for a local, unblocked strike. Keep the existing gameplay owner if one exists.

```gdscript
# Connect non-deferred receivers once, before ticking.
var flow = preload("res://impact_dispatch.gd").new()
func _ready():
    flow.impact.connect(apply_damage)
    flow.impact.connect(play_impact)
    flow.impact.connect(start_recoil)

# Call once each physics tick, including inactive ticks.
func resolve(tick, attack, cancelled, pairs, delta):
    if not flow.begin_tick(tick, attack):
        push_error("Invalid combat timeline")
        return
    if cancelled:
        flow.cancel()
    for pair in pairs:
        var result = pair.observer.advance(pair.blade, pair.target, delta, attack)
        if not result.ok:
            push_error("Invalid sweep")
            continue
        flow.accept(tick, pair.victim_id, result.hit)
```

Use increasing nonnegative ticks and nonnegative sequence IDs, repeating an active ID only within that window. Pass -1 outside. A cancelled ID stays closed. Treat a false begin or invalid sweep as failed evidence. Each synchronous receiver takes (tick, attack, victim, hit). The flat read-only snapshot includes point, normal, closing speed, fraction and site indices. Record the tick **seen inside** each consumer and its actual effect. Keep the target alive until all have run. Queue further timeline changes outside signal delivery. The helper validates shape and deduplicates. It cannot detect a cached hit relabelled as current, choose collision priority, guarantee receiver success or provide rollback. Feed only current results. Adapt 2D coordinates to the same units with z = 0 if using this sphere sampler for planar circles.

## Test the whole chain

- Establish a positive take and a negative matrix. Include held overlap, re-entry, simultaneous hurtboxes, another target, miss, cancel one tick before, same tick before and after commitment, one tick later, and a clean next action. Confirm health delta and **counts** for each receiver, including zero on rejected events. Inject late, missing, duplicated and corrupt observations into copies of evidence and require rejection.
- Keep an uninterrupted trace of ticks, endpoints, target pose, signed gap, first entry fraction, IDs, HP before and after, reaction transforms, sound commands and actual draw timestamps. For a hit in (k−1,k] record k−1+fraction and compare to the first available pose k. Check frames k−2 through recovery at speed and one by one. Compare an otherwise identical no-response pass or separate masks. A changing HUD or spark alone cannot prove visible recoil.
- Preload audio. Inspect the leading silence and allow space for tails. Capture the **actual mix** with AudioEffectCapture, before warm-up, logging rate, driver, frame counters and discarded frames. For a quiet test scene detect isolated transients at a declared threshold relative to a calibrated hit. For overlapping sounds isolate a bus and also audit the final mix. Check voice limits and clipping. Verify silence on a miss. A play call can precede the transient by several buffers.
- Pair cumulative mixed samples with frame_post_draw on a common clock. Test drift, discontinuities and quantization. For a steady 60 Hz pass one possible origin is the median of (pushed frames − frame index × sample rate / 60) over **all** frames. Check both that grid and the directly observed counter at each contact. Flag disagreement and report block granularity. Never align each hit individually. Recheck after a common change to the source cue, buffer or scheduler. Measure decoded delivery too, including codec priming. Mark results near the tolerance as uncertain if resolution is insufficient. This measures engine output. For speaker-to-screen latency use an external synchronized recording.
- Verify [real window delivery](quality-tools.md) separately. Require render-to-tick agreement for one-to-one playback claims. Compare all poses, HP and events with the fixed-step capture before combining its images with a continuous live mix. State FPS, frame budget, equipment and limits. Retain failed attempts and the original timestamps.
