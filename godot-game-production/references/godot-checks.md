# Local Godot 4 checks

Use for resource changes or reproducible input and state diagnostics in an existing production. Start from the installed skill folder. Run only against a trusted project and engine. Godot loads project code, autoloads and resources and may write caches or user saves. Use a disposable project copy and isolated save location for tests that could change data. Preserve the live project. The runner installs nothing. It was exercised with Godot 4.7 Mono. Use a build with SceneTree.scene_changed and GDScript abstract-class support. Leave error output enabled. The probe checks the project setting and the engine error flag at phase boundaries and physics steps. It cannot detect code that suppresses and restores errors within one callback. For Mono verify `dotnet --list-sdks` in the same process first.

## Choose the smallest check

1. Review scene paths, owners and the input map. Prefer editor moves to preserve resource UIDs, keep tracked script .uid files with their scripts, search for old text paths and check exported references and signal targets. Leave imported internals and generated caches alone. Refresh imports after moving files or renaming global classes. For a trusted isolated copy use `godot --headless --path PROJECT --import` and inspect its log separately.
2. Validate any scenario before launching. Use a new output folder outside PROJECT per run. Commands below take actual paths. A standalone resource scan is useful when only repairing references. The run command includes the scan.
3. Inspect the result, phase logs and state trace. For player-visible claims continue to [gameplay evidence](gameplay-evidence.md), including an integrated target-build capture. This diagnostic is headless. It cannot certify physical key mapping, timing feel, rendering, exported behavior or release readiness.

```text
python scripts/godot_probe.py validate jump.json
python scripts/godot_probe.py resources PROJECT OUT_A --godot GODOT_EXECUTABLE
python scripts/godot_probe.py run PROJECT OUT_B jump.json --godot GODOT_EXECUTABLE
```

The resource phase scans visible native scenes, .tres/.res and .gd files including orphans. It skips hidden folders and directories marked .gdignore. Inspect C#, shaders, native extensions, import settings and dynamically computed paths separately. A dependency reported by Godot can carry a [UID and fallback path](https://docs.godotengine.org/en/stable/classes/class_resourceloader.html#class-resourceloader-method-get-dependencies). A resolved move appears under relocations. An unknown UID appears under unresolved_uids and blocks the run even if the fallback exists. Refresh imports and confirm the intended identity before repairing the reference. Repair stale text paths in the source editor. A missing target, failed load or unhandled error blocks execution. A load alone never establishes runtime success.

## Optional editor import

On a trusted disposable project use `python scripts/godot_probe.py resources PROJECT OUT --godot GODOT_EXECUTABLE --import-timeout 600`. The same flag works with run. It explicitly opts into a headless editor import before resource scanning. This can write caches or execute project code. Without the flag the original behavior stays unchanged. Give the import 1–86400 seconds independently of --timeout. Preserve import.log and its report hash, even after timeout with partial or empty output. The command requires a zero exit, no reported errors and both observed Godot 4.7 completion markers for filesystem scan and editor layout. Other builds with different logging can fail closed. Inspect their logs separately. Runtime exemptions cannot waive an import error.

## One tap and one jump

This example expects an existing InputMap action and a Player node whose authoritative integer counter starts at zero. Replace the example names and expected values with the actual contract. Do not add behavior solely to satisfy a test.

```json
{
  "scene": "res://scenes/trial.tscn",
  "ticks": 5,
  "inputs": [{"tick": 1, "event": "tap", "action": "jump"}],
  "checks": [
    {"tick": 0, "node": "Player", "property": "jump_count", "value": 0},
    {"tick": 1, "node": "Player", "property": "jump_count", "value": 1},
    {"tick": 2, "action": "jump", "pressed": false},
    {"tick": 4, "node": "Player", "property": "jump_count", "value": 1}
  ]
}
```

- A plan spans 1–36000 physics ticks indexed from zero. Inputs and checks are arrays of up to 20000 entries each. At least one check is mandatory. Use integer ticks within the run. No combined predicates or duplicate JSON keys.
- A press persists until release. A tap lasts one physics tick. Send one event per named action per tick. Optional press/tap strength is in (0,1]. The probe emits synthetic InputEventAction events. It dispatches before the intended physics step so pressed and just-pressed state reach that step together. A [physics timer](https://docs.godotengine.org/en/stable/classes/class_scenetree.html#class-scenetree-method-create-timer) observes state after node physics callbacks. The probe then releases outstanding taps before new inputs. This timing does not cover a later idle frame. A final tap gets a cleanup release. Each event and check must appear exactly once in schedule order, including releases.
- Use `{"tick":0,"node":".","exists":true}` for scene-relative presence. The scene itself must remain loaded. For properties use a boolean, string or finite number. For vectors name a component such as `velocity:y`. Operators are == (default), !=, <, <=, >, >= and approx. Ordering and approximation require numbers. Give approx an explicit nonnegative absolute tolerance. Check an expected delayed change on its actual tick.
- VALID_PLAN means the structure is valid. RESOURCES_ONLY covers the load scan. OBSERVED requires both phases and every predicate. Failure, absent output, timeout or stale evidence leaves the claim open. The default timeout is 120 seconds per phase. Use --timeout SECONDS for 1–1800.
- Preserve report.json, the effective plan and all phase records together. Check the independent SHA-256 hashes of logs, results and tools before reuse. Bind the report to the candidate in the existing ledger. Engine output alone cannot complete a missing record.
- For a diagnosed pre-existing runtime issue only, use the run command and pair `--allow-line "ERROR: exact known line"` with `--reason "baseline reproduction and impact"`. Matches are literal after trimming. Inspect the listed exceptions. The resource scan always checks all error lines. Inspect import logs separately. They cannot waive failed predicates, missing resources or a nonzero process exit.

If the scene exits intentionally, test its transition from a persistent harness or collect target-build evidence outside this probe. A process exit code cannot stand in for pending observations.
