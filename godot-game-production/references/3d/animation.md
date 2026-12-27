# Create an expressive 3D clip

For an editable .blend or baked runtime take, use [Blender handoff](blender-bake.md) and its action writer. Include procedural geometry, original timing and a verified control edit.

For four-legged characters, check the [deformed paws and tip](walk-surfaces.md) at pickup, mid-swing and maximum bend.

For [melee attacks and first contact](combat-animation.md), work back from the intended surface and support. Review approach, impact and recovery at game speed and frame by frame.

For an armed or cloaked performer, check [hand posture, moving folds and fasteners](equipment.md) through the whole action and again after import.

For trailing chains, wind or equipment inertia, follow [secondary motion](../secondary-motion.md). For garment clipping or occlusion, verify [character contacts](../character-contacts.md).

For transferring clips to other performers and rechecking sockets, follow [retargeting](retarget.md).

For action layers during locomotion and interruptions, follow [AnimationTree blending](blending.md).

Use inside authorized 3D production. For each requested action keep a compact timing sheet, an editable master, a rough playback and the best previous take. For timing-only work lock the mesh, rest pose, weights, materials and unrelated actions. Editing a clip alone does not request a rig change, export, new provider or game edit.

For contact with moving or uneven ground and changing grip targets, follow [runtime IK](runtime-ik.md) for the consuming scene and final-pose evidence.

## Decide what must read

Write the verb and the change an observer must notice. “A wind-up bird spots a friend, gathers itself, lifts one wing, waves twice and settles” gives a testable sequence. Pick the camera, intended screen size, speed, frame rate, coordinate axes, support, amplitude and the feature that must remain legible. Locate a physical pivot and a visible point far from it. Inspect reference movement at normal speed and frame by frame when provided. Record your own timing choices separately.

Choose where each channel lives. Use rigid local transforms for hinges, articulated parts and pivots. Choose a skinned chain for a continuous bending surface, morphs for shape changes, runtime control for target-dependent placement. Assign world travel once to a controller, extracted root motion, or a moving carrier. A moving head can carry a stationary eye. Decide whether you intend to test the local eye blink or the resulting gaze in world space.

## Block, time, refine

1. Duplicate the working action and inventory slots, tracks, constraints, keys, ranges and clip users. Protect the source and current best take. Check axes and extreme poses with [binding guidance](motion.md) before adding many keys.
2. Block intent, anticipation, load, accent, overlap, recovery and hold. Omit beats that would weaken this specific action. Choose extremes with readable negative space at the game camera. A compact rig can use held or stepped blocking. A procedural curve can use a low-detail timed preview with the same endpoints and pivots.
3. Time the beats in seconds. A held look, quick lift and slower recovery communicate a decision. A uniformly eased curve between every pair creates stops. Mark which keys are passing through, which stop and which reverse abruptly. Track a wrist, toe, beak or fin tip in space. Shape the breakdown to follow an arc around the joint. Check the opposite view for depth mistakes.
4. Review an entire rough take at speed before fine work. Check body mass and screen readability first. Look at the silhouette alone, then at the center of mass relative to support. Delay the flexible end behind the driver, vary timing by mass and damp repeated reversals. Add blinks or small accents where they reinforce the action. Move a distracting accent away from the main beat.
5. Inspect the graph around each planted interval, strongest acceleration, hold, reversal and loop. Remove overshoot across stops or ground. Use linear keys for constant-speed travel and a fixed-rate spin. For smooth intentional changes use controlled tangents. Preserve deliberate stepped holds and avoid interpolating a cut. Dense procedural samples are useful for transfer when the editable construction is retained.
6. Test the settled transition, two complete cycles for a loop, its weakest angle and any requested interruption. Compare a changed take to the strongest earlier one in the same framing. Correct the cause before touching secondary details.

## Worked movement studies

Numbers below describe one small example. Adapt to scale, mechanics, intent, camera and style.

### A planted step

For a 1 s stride and 1.2 m/s of forward controller travel, each foot returns after 1.2 m. With alternating half-cycle stances, the next contact advances 0.6 m. On level ground, the active sole anchor moves from +0.30 m to −0.30 m along local forward over the first half second. The controller supplies +0.60 m over that interval. Shift the other foot by 0.5 s. Solve the support point through its complete support transform for slopes, platforms and turns. For rolling toes, declare the current pivot and split contact intervals.

| Time from touch | What to inspect |
| --- | --- |
| 0.00 | Read the leading foot in silhouette. Begin transferring weight. |
| 0.08 | Loaded side compresses. Check knee or shell clearance. |
| 0.25 | Free foot passes with clearance. Body rides over the supporting side. |
| 0.33 | Rise, head catching up. Keep space above the toe through swing. |
| 0.50 | Opposite touch. Recheck both sides under actual travel. |

An example smooth swing uses phase `u` from 0 to 1 over the remaining 0.5 s. Forward position in meters is `-0.30 - 0.60*u + 1.20*u*u*(3-2*u)`. Height above ground is `clearance * sin(pi*u)^2`. Both endpoints meet the stance speed and zero vertical speed. Check the small overshoot against leg reach. Use actual contact markers, heel/toe roll and knee poles for a humanoid. Match playback rate to actual stride and stop or transition at zero speed.

Judge weight by the timing of load, lateral transfer, roll and head delay. Measure drift separately using the world sole relative to its support with [motion_check](../quality-tools.md). Also measure signed sole height. A stationary planted point can belong to a floating foot. If only the target build slides, inspect controller speed, import sampling, blends and duplicate root travel before editing source keys.

### A greeting with a clear end

For a 2.4 s one-shot, try a small dip at 0.30 s, full lift at 0.64 s, two smaller reversals with high points at 1.08 and 1.60 s, lowering near 2.1 s and a quiet endpoint. Angle the head away to leave space around the raised wing. Keep an offset shoulder pivot and test the furthest tip in profile. Compare the unblended end pose to rest. Test actual entry, early interruption and recovery separately when a controller is involved. For a strike replace the wave with a specific accent. Synchronize the visible contact to the gameplay owner's hit time and test misses and interruptions.

### A living chain

Fix the base, orient bone roll consistently and give each bend enough cross-sections. Blend neighboring influences around the joint. Begin with two neighboring segments and inspect reversal for pinching. Animate the driver before the trailing chain. For a repeating wave, one starting curve is `angle[i] = amplitude[i] * sin(2*pi*cycles*t/duration - i*lag)`. Use radians, integer cycles per loop, a small lead amplitude and a delayed larger tail response. Local rotations accumulate. Check the actual tip path from above, test both directions and reduce the distal angles if it folds through the body. On stopping, continue the tip briefly and decay its amplitude toward rest. Check the anchor, the attached surface and both fin roots. Preserve weights unless a binding defect is confirmed and a repair authorized.

## Transfer without sacrificing the master

Use [delivery](delivery.md) and [motion](motion.md) for scoped export. Check the installed exporter's modes. In Blender 4.5.11 a tested organization uses one Action per animated object per clip with an assigned slot, and the same NLA track name across objects belonging to that clip. Assign the strip's actual action slot. Clear the active Action after assigning the strip, isolate the selected tracks to preview, and include the intended tracks in a disposable export copy. Select NLA Tracks with merge by track and verify exact clip membership and channel times in the delivered GLB. An alternative is a single shared slotted Action when the exporter and rig support it. Check every target. Unkeyed properties can inherit a previous pose. Test each clip from neutral and after another clip.

A full revolution has the same start and end orientation. A two-key quaternion track can lose the whole turn. Key intermediate angles well below half a revolution, sample the export and check the **signed direction** with an off-axis marker. Check Euler wrapping, negative scales and unexpected scale keys. Keep Blender constraints, IK, cloth and procedural controls editable. Decide explicitly which evaluated transforms to bake on a transfer copy and which effects need engine simulation or material parameters. Verify support before depending on extension channels.

Record source FPS including FPS base and clip origin. A 30 fps cycle on frames 0 through 30 is 1 s. Keep the closing pose for interpolation. Play frames 0 through 29 for a 30-frame preview. Compare incoming and outgoing velocities as well as pose across the seam. For a one-shot inspect the final pose, completion callback and recovery. Distinguish a deliberate root displacement from a failed in-place seam.

### Round-trip traps from the exercises

- Isolate every participating object's active Action after reimport. A foot can keep playing the previous walk while the wing performs a greeting on another track. Check the foot from rest and through a live switch.
- A terminal bone's displayed length can change when reconstructed. Use the same named joint plus a known local offset in both versions. Compare the evaluated skinned surface separately. Exclude display widgets, for example with Blender's disable_bone_shape import option. Vertex counts may grow at material or normal splits.
- Check colors on moving surfaces in the actual renderer. In the Godot 4.7 case study the first surface contained COLOR_0 but its material did not enable vertex color as albedo. Inspect the active material and attribute data before repainting. On an export copy placing a uniformly colored detail first restored the pattern on the next surface. Verify per build, especially after a material merge or re-export.

## Sample an imported clip

First inspect and hash the GLB, import it in a trusted disposable project and check the import log. Reimport after any source or import-option change. Inspect the actual node tree and AnimationPlayer names. In the Godot 4.7 trial, Waddle_Loop imported as Waddle with linear looping. Do not infer the imported name solely from the GLB. Run from the skill directory with absolute paths in place of PROJECT and SAMPLER, where SAMPLER is [scripts/sample_animation.gd](../../scripts/sample_animation.gd).

```text
godot --headless --path PROJECT --script SAMPLER -- res://Pip.glb Waddle Foot_L 60
godot --headless --path PROJECT --script SAMPLER -- res://Pip.glb Salute Body/Wing_R 72
godot --headless --path PROJECT --script SAMPLER -- res://Sumi.glb Current Current/Skeleton3D:Fan 120
```

Use an imported GLB with one AnimationPlayer. Give an exact clip, a model-relative Node3D path with optional :bone and 2–4096 equal intervals. Quote paths containing spaces. Require a clean process, exit 0 and one stdout line starting with `POSE_SAMPLE `. Parse the remaining JSON. Keep stderr and the import evidence separately. The GLB hash identifies source bytes on disk. It cannot establish that a stale Godot cache was rebuilt.

The sampler disables wrapping in memory, evaluates local translation, quaternion XYZW and scale at both ends and every subdivision, then restores the loop setting. Position uses parent units. Scale is dimensionless. Paths sum consecutive distances. Rotation uses unsigned shortest arcs in radians. Gaps compare endpoints. Check the named track indices, original loop mode and duration. A static selection fails. If sampling missed the motion, repeat at a higher, noncommensurate rate. Tiny nonzero changes can be noise. A fitted endpoint can still hide a velocity jump.

| Symptom | Discriminating check |
| --- | --- |
| Empty action or frozen target | Confirm slot, enabled strip, included channels, imported name and actual local track. Check inherited motion, morphs and runtime drivers separately. |
| Peak lost in transfer | Compare source, raw GLB and sampled engine pose at the same second. Try changing just the import optimizer on an isolated copy. In one fixture a peak at 0.500 s moved to 0.533 s under default optimization. Retest with the intended shipping settings. |
| Clip works alone, breaks on switch | Check missing return keys, RESET or rest contributions, blend duration, state ownership, phase sync and root handling. |
| Contact slips only during a turn | Test support-space orientation, timing and controller displacement. Inspect the actual feet under the consuming blend. |

Sampling bypasses normal playback events and ignores skin appearance, collision, world travel and AnimationTree blends. In the consuming scene, run the real player forward, observe the mesh and verify events on the shared clock. When an AnimationTree is active, drive its parameters through the owning controller. Use [motion coverage](../motion-quality.md) and existing evidence requirements. Neither the helper nor a movie grants game or release approval.

## Verify the time base after import

Record clip start, duration, key times, moving targets and root convention. A 90 s take at 60 Hz has 5,400 presentation intervals. A uniformly baked moving track including both endpoints has 5,401 samples. Present indices 0 through 5,399 once and use the last key as the interpolation boundary. An efficiently keyed static or sparse track has a different count. Verify actual values between keys.

In a Godot 4.7 runtime GLB test, setting only `GLTFState.bake_fps` left the moving bone tracks at 2,701 keys while eyelids had 5,401. Pass the intended rate to the active scene generation call, e.g. `doc.generate_scene(state, 60.0)` after successful append. For editor imports inspect the project's animation import settings and optimisation separately. Compare source, reopened Blender, raw GLB and evaluated game poses in one basis at equal times. Include odd samples, extrema, blink, first contact, crossover, middle and end. Verify rig, morphs, materials and motion after reload. A short diagnostic subsample cannot certify a long take.

For an in-place clip pair the exact travel curve with the animation clock and apply it once. Reconstruct world contacts after travel, including parent transforms. Keep the stationary clip and the trajectory together in the handoff. For an embedded moving root check culling and avoid adding a second displacement.

For a long [playback test](../motion-quality.md), save the independent live and recording streams of pose IDs, root motion, joint transforms and facial channels, plus their mapping. Compare aligned records or identical canonical bytes in deterministic runs. Keep the inputs needed to repeat the comparison in the delivered evidence. Decode the movie and check timestamps and duplicates against the intended holds. Use the same window visibility criteria for measurement and replay of the logs, including `--require-points` when making a five-point visibility claim.
