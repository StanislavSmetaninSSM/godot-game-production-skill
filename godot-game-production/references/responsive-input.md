# Responsive platform controls

For jump timing, direction changes, wall contact or a moving support, test the
actual character at gameplay scale. Pair with [transitions](2d-transitions.md)
and [gameplay evidence](gameplay-evidence.md). Keep the project's input map,
bindings, game speed and existing movement authority.

## Capture, decide, move, draw

1. Capture transitions of **one logical action** in the gameplay input path.
   Use physical keys for layout-independent movement when appropriate. Resolve
   simultaneous bindings, device dead zones and UI consumption before the gate.
   Ignore keyboard echo. Preserve a down/up pair received between physics ticks.
   Polling just the final held state loses that tap.
2. Copy [jump_input.gd](../scripts/jump_input.gd) into the project. One instance
   per actor, one step per active physics tick. Pass floor and signed wall normal
   from the last completed move. Never carry contacts across a teleport. Sample
   axis intent separately. Keep simulation time independent of animation and draw.
3. Apply at most one jump impulse, then the optional release cap, then move once.
   Read actual new contact and displacement after moving. Publish that pose for
   the next draw, including the very first rising frame. Do not delay movement
   for squash, anticipation or a blend. Record the first changed pixels too.
4. Current floor wins a corner, current wall wins over grace. Only allow an
   eligible wall with a usable outward normal. Author steering lock, stamina,
   repeated wall rules and moving-platform momentum separately. A held button
   alone cannot relaunch. Verify that rising into a ceiling does not reset grace.
5. On pause, focus loss or despawn, clear pending commands. Stop the simulation
   clock, discard gameplay edges during pause and call `suspend(actual_down)`
   again on resume. The held action must be released before rearming. Recreate
   the gate on respawn and initialise held state. Do not replay a cached jump.

Example for one Space binding mapped to jump, Godot 4, 2D, positive Y down.
The caller routes input only during gameplay and owns horizontal acceleration,
wall steering lock, ceiling handling, pause and reset.

```gdscript
var gate = preload("res://jump_input.gd").new()

func _unhandled_input(event):
    if event.is_action_pressed("jump"):
        gate.edge(true)
    elif event.is_action_released("jump"):
        gate.edge(false)

func _physics_process(delta):
    var side = signi(roundi(get_wall_normal().x)) if is_on_wall() else 0
    var cmd = gate.step(is_on_floor(), side)
    velocity.y += 2000.0 * delta
    if cmd.kind != "":
        velocity.y = -800.0
        if cmd.away:
            velocity.x = cmd.away * 424.0
    if cmd.cut:
        velocity.y = maxf(velocity.y, -244.0)
    move_and_slide()
```

## Define time before tuning feel

`edge(down, echo)` records a distinct transition. A fresh press replaces a
waiting one. The first subsequent step has age zero. A released buffered tap
still fires short. `step(grounded, wall_sign)` returns kind (empty, floor,
wall or edge), away, age (−1 without impulse) and cut. Apply cut once to
upward velocity only. Do not use it to modify falling speed or a different
source of launch. These defaults are starting points at 60 Hz, not release
thresholds for every game. Convert desired durations to ticks explicitly at
other rates. Zero grace and zero buffer still allow immediate ground jumps.

| Reference tick | Probe offsets in active ticks | Expected impulses |
| --- | --- | --- |
| First step that sees floor after landing, buffer 6 | −7, −6, −5 | 0, 1, 1 |
| Last step starting supported, grace 5 | +4, +5, +6 | 1, 1, 0 |

Use a no-press pass to find each reference tick on each route. Count the entire
attempt, including the next landing. For negative cases allow no later wall or
floor inside the still valid buffer. Label any such later contact separately.
Repeat on a static surface and a lift. Measure sole against the actual physics
surface rather than the next animation target. Check platform carry and inherited
velocity separately. Record axis onset, time to reverse sign, stop time and
distance after release, short vs held apex, wall launch direction, a same-tick
tap, auto-repeat, pause with a queued token and a fresh press after resume.

## Evidence boundary

Log input dispatch time, target tick, decision, position/velocity and first
post-draw stamp on one monotonic clock. Separate waiting for a legal contact
from unintended delay. Inject at different points between updates where possible.
Compare at normal cadence and with fewer draws or an induced stall. Match events
and motion by physics tick, including catch-up steps. Never hide a stall by
counting each catch-up step as a visible frame. A scripted key event does not
measure switch, OS, monitor or human response. For live stability follow
[release checks](release-checks.md) and report misses. Keep fixed-rate capture
and deliberately degraded runs separate. Repeat on a new layout from the
packaged skill before generalizing.
