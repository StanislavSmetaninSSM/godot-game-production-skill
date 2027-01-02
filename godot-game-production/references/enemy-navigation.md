# Enemy perception, pursuit and return

Use for patrols, enemies following a player through cover, a guard that can see through walls, blocked routes or deadlocks. Keep the game's existing controller, dimensions, locomotion, combat owner and evidence contracts. Select the smallest relevant checks. A single guard exercise does not establish crowd behaviour.

## Split observation, intent and movement

- In the physics step update player and barrier transforms before sampling. Confirm the actual body and the navigation obstacle agree on the **first** closed and open tick. If changing a collider transform and querying immediately, synchronize the transform or apply the state at the next physics boundary. Exclude self from queries. Define what glass, low cover, friendly actors and doors block. Draw eye, target samples, ray hits and cone angle in world space. Use multiple authored target points when partial cover matters.
- Test range, facing and unobstructed rays independently. Models and camera occlusion alone cannot establish perception. A hearing sensor delivers a discrete source position with radius and lifetime. Define attenuation across walls explicitly. Repeated polling of one sound must not restart an alert.
- Pass an observed position or null to the decision layer. Discard access to the hidden actor's position, velocity, destination and path. Keep the last confirmed point and tick. Give sight priority over noise. Separate a short occlusion tolerance from bounded investigation and search. Face and scan the reachable boundary if the remembered point is cut off. Reacquisition interrupts the search. A return ends only when the mover reaches a real patrol waypoint. Verify the next leg as well.
- Movement owns progress. A physics body advances to the next safe corner with capped travel, steering and turning. Drive the animation from actual travel. Assign strike distance, stopping, attack cancellation and damage separately in [combat](impact-sync.md). Program player inputs and world stimuli in a test, never the observer's state transitions or chase trajectory.

## Sight during a turn

Use this check when the player relies on an enemy's gaze to cross a path.

1. Separate movement intent, head direction, visible target, attention and alarm. For each observer resolve motion and the head pose once on the physics clock. Use that tick's eye position and signed gaze for visibility, then update memory and alarm. Draw the same pose. Off-screen, skipped and repeated draws must leave the simulation unchanged. A new sound can steer the body while the head is still looking back. Contact, hearing and any distraction window keep their own rules.
2. Choose the geometry for the game. In a side view with depth foreshortening, one option is the signed horizontal projection `q` of the gaze, from −1 through 0 to +1. For a profile reach `R` and signed world offset `dx`, test `dx*q >= 0` and `abs(dx) < R*abs(q)` after clamping numerical zero. At a frontal pose the horizontal reach is zero. Keep light, cover, height and concealment tests. Multiplying the *distance* by the projection instead can grant almost unlimited reach near the crossing. In a top view or 3D, retain the actual world-space cone, range and occlusion tests with the eye or head forward vector.
3. Reverse an incomplete arc from its current pose. Pause, resume, move off screen and return. Save the state needed to reproduce the next sample, including delayed channels. Validate lengths, finite ranges and plausible adjacent steps before applying a save. Test a disk round trip, checkpoint retry and isolated safety preview halfway through a turn. When older slots lack a gaze, initialise from their stored facing once. Reject corrupt data without mutating play.
4. For both directions and each observer, record tick, intent, rendered eye direction, actual detection sample, range, observation, attention and alert. Probe just inside, on and outside both profile and moving boundaries. Include the frontal tick, an interruption, a sound behind the observer and patrol return. Check before and after the crossing at native size. Match the first gain or loss of sight to the actual helmet or eyes and verify the alarm threshold separately. Reacquire on the final pursuit tick. Refresh the same pursuit without a false turn, duplicate alarm or repeated sound. Run the missed-target control through the first patrol step. Compare the input replay, an exposed target and a concealed control. Measure live pacing separately from fixed-step captures.

## Optional deterministic helpers

[watch_state.gd](../scripts/watch_state.gd) uses planar Vector2 values (XY in 2D, XZ on a flat 3D surface). Supply two or more ordered patrol targets, adjacent points more than twice the reach apart. The first target is the initial destination. Configure positive tick durations and a positive arrival radius. Pass consecutive nonnegative ticks. A false ok invalidates the observation. The caller owns the sensory tests, locomotion, stuck handling and pause policy.

```gdscript
var brain = preload("res://watch_state.gd").new(patrol, lost_ticks, search_ticks, sound_ticks, reach)

func decide(tick, actual_position, visible_point, noise_pulse):
    var order = brain.advance(tick, actual_position, visible_point, noise_pulse)
    if not order.ok:
        push_error("Incomplete patrol timeline")
        return
    mover.request_goal(order.goal, order.state)
```

The state is patrol, investigate, chase, search or return. Only patrol and return accept sound. Investigation ends upon arrival or timeout. Sight refreshes memory. During loss grace chase keeps its last observation, even if the player turns a corner. Search has a fixed budget including travel. Log reason, observed, since and waypoint. Keep a separate timer for blocked patrol and return. Skip an inaccessible waypoint only if allowed, choose an alternate reachable anchor or report failure after a bound. The state helper alone cannot resolve disconnected patrols.

[watch_path.gd](../scripts/watch_path.gd) is an optional small flat-map adapter. Pass a Rect2 arena, solid axis-aligned Rect2 obstacles, conservative positive body radius and positive corner offset. Build once per geometry revision. It shrinks the arena, expands obstacles and caches clear edges among offset corners. The arena's positive edges are exclusive. route(start, goal) returns a PackedVector2Array excluding the start and ending at the goal. Empty means no safe route found. An inflated corner or narrow opening can reject a feasible passage. Always run real collision checks and segment clearance. Never silently route through a wall. For larger maps, slopes, dynamic crowds and multiple floors prefer the project's navigation regions, layers, links and agent radii. Wait for a synchronized map, then compare the final path position with the intended target and the body after movement.

## When the world changes

1. Invalidate cached paths on topology changes, a blocked next segment or a new intention. Throttle minor destination drift while pursuing. Do not rebuild a whole obstacle graph each tick. Distinguish unreachable, waiting, arrived and temporarily missing navigation data.
2. Give each choke point an owner, exit condition, bounded lease, priority and reachable retreat. Avoid both agents repeatedly yielding to one another. Require actual release, clearance and subsequent progress by both. Local avoidance cannot open a disconnected route. For persistent blockage try a known safe alternate, pause or fail the action according to design. Never teleport the actor to make the test pass.
3. Track distance along the remaining path and time since meaningful movement. Straight-line distance can increase during a valid detour. Recheck intended and actual velocity, animation, planted feet, body radius, door volume and turn clearance. Inspect rounded corners with the full swept body.

## Evidence before acceptance

Predeclare the required transitions, tick budgets, speed, separation and acceptable end state. Capture continuous ticks, positions before and after, heading, sensor results, stimulus, last observation, reason, goal, path revision and corners, occupancy and collisions. Verify independently against the actual layout. Use a clear overview and readable labels. Inspect the discovery, obstacle edge, gate switch, queue, release and return frames at speed and frame by frame.

- Run a visible moving target and a near miss behind cover. Mute the sound in a control take. Confirm the noise leads to its source without granting sight.
- Move the hidden player to a different destination in a paired take. Match decisions, goals, route and poses until the next legitimate observation. Exercise a short occlusion, sustained loss, a locked door, and reopening during search.
- Force contention and watch both sides clear the passage. Check progress after search and return on actual positions. Include edge grazing, a gap narrower than the actor, a disconnected destination and an invalid timeline.
- Remove or corrupt expected observations in copies and require the checker to reject them. Confirm [live frame delivery](quality-tools.md) in separate windows, then compare all physics samples with the recorded sequence. Report the tested map, hardware, limits, and differences from interactive gameplay.
