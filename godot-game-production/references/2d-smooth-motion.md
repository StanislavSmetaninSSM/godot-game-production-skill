# Smooth 2D motion in Godot

When taking held keys to a continuous performance, use [breakdowns](2d-breakdowns.md) to choose intermediate drawings and check progress within the actor's frame as well as in the scene.

For a mechanical rhythm at normal speed, see [natural movement](natural-motion.md). Compare successive swings of each limb before judging the contribution of loose parts.

For a figure that feels like a moving picture, sparse acting, stiff limbs or missing weight shifts, follow [body motion](2d-body-motion.md). Check the registered figure without accessories and compare it with the final shot.

For delayed hair, capes, tails or straps, follow [secondary motion](secondary-motion.md). For garment clipping or occlusion, verify [character contacts](character-contacts.md).

For speed changes, braking, interrupted jumps and turns, use [2D transitions](2d-transitions.md) to audit actual input and joint progress.

For live procedural limbs and moving contacts, use [2D rigs and contacts](2d-rigging.md) alongside these cadence checks.

Use inside approved production for smooth 2D motion, a request for 60 frames or a character that stutters. For a detailed platformer with a fluid-motion goal, plan for **60 evaluated poses per second during continuous movement**. Verify on the consuming character. Keep approved stylized holds, limited animation, pixel cadence and impact stops intentional. Preserve the source technique, visual approvals, gameplay timing, travel, collision and event ownership. A timing diagnosis alone grants no new asset work.

## Define the cadence

A panel rendering at 60 fps can keep displaying one pose. Report display draws, animation ticks, meaningful drawings, exposures and elapsed time separately. If asked for 60 frames in a particular sheet or action, honor that count and its specified duration. For 60 Hz continuous motion, use the action clock.

| Motion example | Timing at 60 Hz | Source plan |
| --- | --- | --- |
| Walk at 240 px/s for 240 px | 1.0 s · 60 ticks | 60 evaluated drawings or rig samples, 4 px of travel per tick |
| Run at 480 px/s for 192 px | 0.4 s · 24 ticks | 24 evaluated poses, 8 px per tick. Six drawings held four ticks each only give 15 changes/s |
| Jump and land | Air time 0.8 s · 48 ticks in the example | Match anticipation, actual takeoff, apex, descent, contact, compression and recovery to the owner |
| Attack, turn, brake or recoil | Use the actual windows | Preserve the contact tick and interruption. Declare any intentional holds separately |

These are example distances. Keep the actual controller values. For a cycle of length L and speed v, use duration L / abs(v) at steady speed. Evaluate evenly spaced times i / 60 in the half-open clip interval. Exclude the duplicated closing pose. For non-integral tick lengths, keep continuous time or distance with fractional remainder across cycles. Do not round the loop period repeatedly. At changing speeds evaluate the gait from measured travel. When speed approaches zero transition into a stop or idle. A nearest-slot distance lookup alone can stall at low speed and skip at high speed. Use a live rig or denser source motion across the supported range. Inspect turns, slopes and accelerations separately.

## Make the in-betweens

1. Block silhouette and contact on one registered skeleton or a common drawing grid. Establish hip, head, knee, ankle, hand, sole, clothing roots and visible tips. Play the rough in the actual controller, review at intended size and speed and retain the existing independent advance decision before detailed multiplication.
2. For an approved rig or procedural actor, evaluate joints at **every** target time. Use arcing wrist and toe paths, anticipation, eased directional reversals, overlap and different delays for loose parts. Protect limb length, avoid flipping bend sides when the ankle approaches the hip and keep the stance foot on its support. Bake the resulting shapes or run the rig live. Interpolating frame numbers or cross-fading textures leaves the limb motion unresolved.
3. For required illustrated frames, follow [frame production](animation-2d-production.md). Budget all necessary in-betweens and check them in time order. Keep a shared pivot, floor and scale. Use the selected source method. If existing generated video has too few real poses, looping, duplicate slots, optical-flow artifacts or a 60 fps transcode cannot close the gap. Obtain the missing coherent poses within scope or mark unfinished. Do not silently substitute rigs for promised individual drawings.
4. For approved sparse/pixel animation, preserve its deliberate holds. Check the [pixel loop](pixel-sprite-animation.md), camera, root snapping and exposure sequence. Only apply a strict one-drawing-per-tick check to an explicitly continuous interval. A stepped face can coexist with fluid limbs.
5. Check the whole movement, including start, stop, turn, takeoff, apex, landing, interruption, retry, pause and wrap as applicable. Ease between compatible poses without delaying player input or the event owner. Inspect at play size before enlarging. Watch hands against clothing, elbows, heels, tips and occlusion. Keep limb silhouettes readable at passing positions.

## Bake an authored 2D rig locally

[Motion utilities](../scripts/motion_2d.gd) use Godot 4.7. Copy to a trusted scratch project as res://motion_2d.gd. Use a real renderer. Headless mode cannot supply these viewport pixels. Preflight memory and clip count. The helper limits each call to 33,554,432 pixels (128 MiB raw RGBA8, excluding staging, CPU/GPU copies and overhead). Split long outputs into pages with continuous absolute time and sufficient margins for limbs. It returns an in-memory SpriteFrames. Save or pack explicitly only when authorized.

```gdscript
const Motion = preload("res://motion_2d.gd")

# The dedicated SubViewport is already in the tree. Its child implements pose.
func bake_walk(view: SubViewport, actor: Node2D) -> SpriteFrames:
    view.transparent_bg = true
    view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
    view.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS
    return await Motion.bake(view, Callable(actor, "pose"), &"walk", 60)
```

Set the viewport size, anchor and lighting once. Keep the backdrop outside it. The callback receives an integer index and seconds. Set the entire rig synchronously and return true on success. For a manually controlled AnimationPlayer, select the clip once and seek to the supplied time with immediate evaluation. For custom drawing set the joints and call queue_redraw(). Disable competing animation, physics and random updates during the bake. Use time-indexed secondary motion or a deterministic warm-up across the seam. A null result means the bake failed. Check the engine log and visible bounds as well. Validate orientation, alpha fringes and registration again after atlas packing and import.

## Test the consuming loop

For an isolated, uniform, unheld loop at normal speed with one texture per tick, declare the expected slot count from the design **before** sampling. Capture two or more whole cycles, starting at slot zero. The controller owns the pose. In a controlled test advance one tick, allow rendering to finish, then obtain a row. Do not write the expected slot from the observer.

```gdscript
# In a fixed-step test harness, after the owner set its pose for this tick.
await RenderingServer.frame_post_draw
rows.append(Motion.sample(sprite, owner_tick, roundi(owner_seconds * 1000000.0)))
# After 48 observations covering two 0.4 s runs
var report := Motion.check(rows, "run", 24, 2)
```

Supply actual elapsed simulation time from the synchronized cycle start. In this exact fixture use nearest microseconds from the integer clock, without adding rounded frame durations. Keep the native in-memory dictionaries for the check. JSON decoding can change integer types. The report checks slot, time, clip, cell size, repeated texture content, changes across wrap and unique visible RGBA images. Empty cells, invalid or missing samples and repeated slots do not pass. Test a deliberately sparse control. A failed or partial observation needs investigation even if some counts look right.

This probe reads texture pixels, ignoring RGB under zero alpha. It cannot see pose semantics, a shader, an occluder, camera jitter or offsets in the final composite. Tiny decoration changes can mask a frozen body. For deforming rigs, variable speed, intentional holds and one-shots, track visible anchors and action phases directly with the [motion contract](motion-quality.md) and [measurements](quality-tools.md). Do not force them through a fixed texture-loop test. Check adjacent root-local joint deltas and reversals including the last-to-first seam. Measure planted points in support space. Do not join separate stances. A fast deliberate arc and an accidental knee flip need different responses.

## Check elapsed playback separately

Use one playback owner. With [AnimatedSprite2D](https://docs.godotengine.org/en/4.7/classes/class_animatedsprite2d.html) either let the animation run, or disable autoplay and let one controller set the slot. For native playback, [SpriteFrames](https://docs.godotengine.org/en/4.7/classes/class_spriteframes.html) holds relative durations. Actual seconds equal relative duration divided by animation fps and absolute playing speed. Check speed scaling, pauses and transitions that reassign or restart an animation on every tick.

1. Capture complete motions at 60 Hz on a controlled clock. Inspect normal-speed playback and strips of high-risk transitions, including the seam. Verify the decoded movie rate, count and duration. A GIF is only a preview.
2. Separately run the real scene on target hardware without image readbacks, PNG writes, artificial time scaling or a movie clock. Warm up, then record elapsed wall time, distinct controller ticks actually drawn, displayed slots, skipped ticks, interval distribution, major stalls and scene boundaries. Also test cold entry. Do not count identical redraws as new poses.
3. If display skips while the clock is correct, time the actor, background, UI, camera and capture separately. Reuse static drawing commands or prebuilt scenery and move layers by transforms. Avoid regenerating the whole scene per physics step. Investigate catch-up bursts, fractional camera motion and inconsistent render/physics interpolation. Recheck timing after the change. Report hardware and missing coverage. Never promise a frame rate for untested games or devices.
