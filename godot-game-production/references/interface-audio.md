# Interface and audio across save/load

Read this when health, equipment, quest text, footsteps, dialogue or music depends on play state. Also use the release checks for timing claims. Choose observable promises before building the demonstration.

## Two paths through the same state

1. Name a single gameplay owner. Validate the change, publish one consistent snapshot for world and HUD, then emit each short-lived cue once. A widget setter, binding, animation seek or redraw must never play damage, loot or unlock sounds. Use stable pickup IDs and include their consumed state in the snapshot. Reconcile transforms, camera, quest, surface, contact phase and item visibility together.
2. Bind once per lifetime. Disconnect freed or replaced owners, cancel pending callbacks and guard async completions against stale timeline tokens. Route footfalls from actual planted feet to the material at the contact point. Test both sides of the material seam. Pause simulation and voice on the same boundary, or explicitly choose another dialogue policy. Restore sustained ambience and music by reconciling one instance per layer. Give speech headroom, duck music with a short ramp, release it on completion, interruption and load.
3. On load validate the entire versioned candidate, including cross-field constraints, before any side effects. On failure preserve state, focus, cues and retry path. On success invalidate old commands, stop obsolete players, timers, captions and flashes, reconcile world and UI before resuming input. Never persist an event queue or play the historical pickup again. If loading deserves a cue, key it to a new successful load request. Account for already mixed samples. Do not claim physical silence from a stop call.
4. Make the menu process during pause. Give real controls initial focus, reachable neighbours, a visible highlight and one activation path. Test switching devices while open, release and held confirm, cancellation, restoration of gameplay focus and the longest translated copy at target scale. Inspect actual line boxes, fallback glyphs and rendered edges. Distinguish injected engine events from hardware tests.

## Optional local example for Godot 4.7

Copy `scripts/feedback_state.gd` into a scratch project. The schema callback must validate all required keys, types, ranges, IDs and nested values. Convert whole JSON numbers to integers only after checks. Keep IDs that require exact precision as strings.

```gdscript
func validate(raw):
    var n = raw.get("charge")
    if raw.size() != 1 or typeof(n) not in [TYPE_INT, TYPE_FLOAT]:
        return {}
    if not is_finite(float(n)) or n < 0 or n > 6 or int(n) != n:
        return {}
    return {"charge": int(n)}

func setup():
    var state = preload("res://feedback_state.gd").new(validate)
    state.changed.connect(redraw_meter)
    state.effect.connect(play_one_shot)
    state.reset_transients.connect(stop_old_cues)
    state.commit(state.token(), {"charge": 5})
    var ticket = state.token()
    if state.commit(ticket, {"charge": 4}, "cast"):
        if state.save_slot("user://example.json"):
            state.restore("user://example.json")
```

Keep the instance with the gameplay owner. Snapshot getters return deep copies. Treat signal data as read-only. One accepted commit or restore consumes the current ticket. Reuse the original ticket on retries. A fresh token on every callback allows duplicates. This single-writer example rejects nested changes and other pending writers, including unrelated ones. Aggregate simultaneous changes centrally, or use a separate per-event ledger and timeline epoch. For multiple cues, publish the accepted batch once and fan out by ID. A failed call emits nothing. Use small JSON dictionaries (read limit 1 MiB), no objects, NaNs or resource paths. This direct writer is for a disposable local slot. Use the game's backup, migration and crash-safe replacement policy for real progress.

## Prove synchronization

- Log the committed tick, cause, previous/new values, contact and display frame. Observe actual Control properties and pixels independently at t−1, t and t+1. Compare with disk, inventory and world. Save after changes, diverge on purpose, pause, switch device, load twice, repeat a real action. Try stale requests and a corrupt slot. Fail on hidden duplicates even if the final HUD looks correct.
- Capture the actual Master bus continuously across silence with a preallocated buffer. Check the mix rate, dropped frames, clipping, sample continuity and clock drift. Record pushed samples at post-draw. Establish one sample-to-frame mapping for the take. Locate known sounds in the entire PCM, including quiet load intervals, and compare count and onset with the accepted events. Calibrate source lead-in and buffer size before testing. Keep one common timeline when exporting. Never slide individual sounds to pass.
- Set a tolerance in advance (for example one frame at 60 Hz for immediate effects). Report observed offsets, misses, extra peaks and any exceptions. Listen through both surfaces, speech over music, pause and load. State what you actually heard. A peak meter cannot establish intelligibility. Mixer timing excludes the speaker, display and listener.
- Measure live pacing separately from movie capture. Require consecutive stable windows and physics-to-render alignment for frame claims. If pairing a fixed-step film with live audio, require equal event and state traces, then check decoded timing, sound and visible changes again. Keep failures and distinguish generated art, rehearsal inputs and real output.
