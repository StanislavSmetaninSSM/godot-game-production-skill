# Interrupted 2D motion at 60 Hz

For a 2D turn, a facing pop or stiff hair, follow [turns and hair](2d-turns-and-hair.md). Check intermediate drawings, gradual occlusion and both hair roots in the rendered poses.

Use in a 2D production with approved visual direction, movement and event rules. Keep the chosen artwork technique and intentional holds. Start with a moving silhouette and check the dressed character at gameplay zoom after adding props. For rigid or deforming limbs also use [rigging](2d-rigging.md). Preserve gameplay timing when fixing a visual pop.

## One command and one result per tick

1. Record the command before movement. Use edges for presses and releases. The movement controller decides whether a jump is legal, applies at most one impulse per accepted edge and can cut upward speed once on early release. Holding jump through landing must not relaunch unless the game explicitly allows it. Simulation owns object activation and collision. Animation may consume these events once.
2. Resolve movement once in physics. For [CharacterBody2D](https://docs.godotengine.org/en/4.7/classes/class_characterbody2d.html), read floor state and actual displacement after move_and_slide(). Keep pre-move contact to distinguish landing from continuing contact. Subtract platform carry in a common local frame and project onto the path tangent. Separate corrections and teleports from stride. A wall can produce zero travel under full input.
3. Update one persistent pose state from the result. Preserve the current blend and fractional step when a new command interrupts acceleration or braking. Use hysteresis around speed thresholds. Airborne pose wins over gait. On the contact tick apply the landing response once, while continuing to steer and turn. A ceiling hit or falling off an edge does not create a second jump.
4. Resolve limb contacts after animation and before sampling the final joints. A second writer, a track that resets on entry or a delayed event can invalidate an otherwise correct trace. Keep collision, rendered pose and replay on one timeline. When interpolation is enabled account for its display delay or measure the interpolated pose separately.

## Choose the representation

- For animation graphs align footfall markers and contact parity across clips. Map normalized phase across unequal lengths. Crossfade from the currently evaluated pose, even on interruption. Use [state machine travel](https://docs.godotengine.org/en/4.7/classes/class_animationnodestatemachineplayback.html) on actual state changes. Test disconnected transitions and restart flags. Check both blend endpoints and the midpoint. Keep a single root-motion owner.
- For drawn frames, choose the matching lead foot and phase on transfer. Supply turn, takeoff, airborne and recovery drawings for the approved cadence. Avoid restarting the clip at slot zero every tick. Check steady loops with [smooth motion](2d-smooth-motion.md), then inspect the actual displayed limbs during changes. Preserve deliberate limited animation.
- For a live rig, a signed distance clock can run forward and backward in world space. If using a facing-local gait instead, remap phase and leg identity at reversal. Transfer weight through an actual intermediate pose. Keep planted feet on the same support, rotate shoulders, trail the head and equipment and preserve volume through the front view. Never pass a whole rig through zero scale. Keep a persistent left/right joint order for measurements. Blend joint angles over the shortest arc.
- During jump ascent, tuck and extend according to actual flight and remaining clearance. Release the stance constraint on takeoff. Prepare the foot for real contact, then absorb the landing through knees and hips. Drive secondary motion from body acceleration. An animated accessory can hide a frozen body.

## Optional driver for a side view

Copy [transition_2d.gd](../scripts/transition_2d.gd) to the project. Use one instance per actor and an integer clock starting at zero. This example uses a constant same-foot stride with changing cadence, one horizontal axis and a single grounded jump.

```gdscript
const Driver = preload("res://transition_2d.gd")
var motion := Driver.new()

func start_pose(on_floor: bool) -> bool:
    return motion.setup(156.0, 156.0, 390.0, 1, on_floor, 0.0)

func sample_pose(tick: int, axis: float, on_floor: bool, signed_px: float,
        vy: float, accepted: bool, cut: bool) -> Dictionary:
    return motion.step(tick, axis, on_floor, signed_px, vy, accepted, cut)
```

Check setup and the returned ok flag. On refusal, log the reason and stop the fixture. A bad row leaves the previous state unchanged. Call setup at initialization or a deliberate replay reset. Use a 60 Hz simulation, speed in pixels per second, upward velocity negative, and an input axis in [−1,1]. Pass the actual jump acceptance and cut, never a held button. The built-in driver excludes double jumps, delayed acceptance after a ledge and same-tick takeoff and landing. Extend the controller contract and tests for those games.

The output phase wraps a full same-foot cycle in [0,1) and advances only between successive grounded samples. With 156 px per stride, 156 and 390 px/s yield 60 and 24 steps of the simulation clock per cycle. Blend the live targets with motion, sprint and air in [0,1]. Facing is a continuous signed projection, including through a reversal during landing. Use it to place body parts, never as a root scale. The state string prioritizes launch, cut, rise/fall and land over turn, brake, walk, run and idle. The land flag is an edge. Compression is a visual recovery envelope, independent of physics. If a new jump interrupts it, unwind from the current depth without delaying the impulse. Use landing prediction for the approach. The helper does not predict a floor, plant a foot, move the actor or own an animation graph.

## Repeatable evidence

Define expected windows before recording. Use a new actor with different proportions, speeds, jump height and an interactive object. Exercise release mid-acceleration, early reversal, walk/run, interrupted braking, cut and full jumps, continuing to hold jump, and turning one tick before, on and after landing. Require a measurable environmental response such as a pressure plate changing state. Compare height, actual contact, input, pose and object reaction. Independently reconstruct vertical speed and height from gravity, accepted impulses, cuts and collisions. A second impulse can occur even with no event flag. Press and release twice in one ascent, then retry a fresh jump at each tick of landing recovery. Only shorten a jump if release actually reduces upward speed. Check the final joint positions across these interruptions. Inspect the seams at speed and in strips from the final render.

[transition_check.py](../scripts/transition_check.py) is a Python 3 library for a controlled fixture on stationary horizontal ground. Import it into the consuming test. Run check(rows, commands, stride, height, events) and then display(draws, rows). Contract violations fail the run. Start grounded, at zero phase, with no jump held. Use a positive height in game pixels. Keep the full independent command list and explicit lists of accepted ticks for launch, cut and land in events. Confirm that meaningful cases exist, including a shorter cut jump, a true reversal, braking, both gait speeds, clear feet and a live interaction. Assert those route-specific conditions in the project test.

- Supply one dictionary per tick. Fields are tick, command (axis, sprint boolean, jump-held boolean in a JSON array), floor, dx, vy, phase, facing, state, launch, cut, land, root (world x,y), joints. Use game-space pixels after the final pose. Pack joints as a flat world x,y array of hips, head, foot A, foot B, hand A, hand B, then any knees and elbows. Preserve identities and exclude clothing. Check body-relative steps. Reject adjacent displacements above 5% of standing height for hips/head, 15% for limbs, a facing change above 0.26, or wrapped phase error above 0.0001 cycles. These example budgets detect spikes. Inspect velocity changes, penetration, foot slip and silhouettes separately.
- Make a 720-tick reference film at fixed 60 Hz, one pose per tick, and verify the decoded count. Separately run three complete cycles after warm-up without readbacks or PNG writes. In [frame_post_draw](https://docs.godotengine.org/en/4.7/classes/class_renderingserver.html) record every [monotonic_microseconds, tick, final_joint_array], including repeated draws through the first tick zero after the third cycle. Sample the actual actor. Match every draw to the reference, require 720 distinct ordered ticks per cycle in 11.9–12.1 s, and report repeats, median, p95 and worst intervals. This measures engine presentation. Monitor scanout and input latency need their own instrumentation.
- Attack the test with copies missing a tick or the terminal pose, a frozen skeleton with moving cloth, shifted input, a hard mirror, duplicate impulse and phase reset. Require rejection. Rebuild from a clean extraction and repeat on a different character. State how unsupported mechanics, deliberate holds and platform travel were treated.
