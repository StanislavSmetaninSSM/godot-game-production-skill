# Local diagnostics

- godot_probe.py validate PLAN rejects invalid requests without a process. resources PROJECT OUT checks an imported project. run PROJECT OUT PLAN requires the resource check and the complete runtime trace. Supply --godot EXECUTABLE for engine modes.
- A plan uses scene (res://), ticks, inputs and checks. Use integer tick indices from zero. Press, release and tap name an input action. Each check tests one node's presence, one property, or an input state. Output includes status, digests and per-phase observations. Nonzero means incomplete or invalid.
- delivery_checks.py png FILE WIDTH HEIGHT inspects one image. glb ROOT MODEL optionally takes --against MODEL. Check from the same project root. Nonzero denotes a diagnostic failure or a comparison change. No command updates approval state.
