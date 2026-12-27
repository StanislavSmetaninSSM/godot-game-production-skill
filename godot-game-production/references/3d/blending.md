# Mix 3D locomotion with an independent action

Use when one actor needs to move, turn or stop while guarding, aiming, firing or handling an object. For a single clip start with [animation](animation.md). Preserve the project's controller, input timing, rig and root-motion contract.

## Separate movement, pose and consequences

1. Record an input timeline in physics ticks. Include entry, sustain, release, rapid re-entry and a missed interaction. Pick the event tick from the authored contact. Decide how cancellation on that tick works. Keep ammo, targets, guard validity and damage with the controller. Never issue a second effect from a mixed method track, animation callback or render frame.
2. Assign one owner of displacement and yaw. For in-place clips drive the body once, read back its actual displacement after collision and derive phase from distance on the supporting plane. Strip travel and world yaw from pose tracks. For a root-motion game extract the blended delta once and pass it through the existing collision path. Check the visible origin against the body through starts, stops, walls and turns.
3. Use one AnimationPlayer library and one active AnimationTree. Compare actual imported track paths, rest values and lengths first. Make a common neutral RESET pose where needed. Fill missing channels deliberately. Check [mixer defaults](https://docs.godotengine.org/en/4.7/classes/class_animationmixer.html) before changing deterministic blending. Never play a competing AnimationPlayer on these joints.
4. Put idle, walk and run on a continuous speed axis. Mix heading from local planar velocity using matching diagonal clips or a directional BlendSpace2D. Bound inputs, smooth abrupt reversals and keep the last stable facing near zero. Match left/right support phases across clips. Set [sync](https://docs.godotengine.org/en/4.7/classes/class_animationnodesync.html) to advance silent inputs when appropriate. This does not align different foot contacts. For different clip lengths map a shared cycle fraction to seconds per clip with [TimeSeek](https://docs.godotengine.org/en/4.7/classes/class_animationnodetimeseek.html). Keep the action clock independent.
5. Route locomotion to input 0 of a [filtered Blend2](https://docs.godotengine.org/en/4.7/classes/class_animationnodeblend2.html) and a full upper pose to input 1. Connect its output to the tree output. For several actions chain filters with explicit priority. For additive recoil author a neutral-relative delta and test its zero pose. Keep pelvis, supporting legs and travel out of the mask. Include both hands, sockets and necessary ancestors above the pelvis. Test grip and aiming after the final mix and any [IK](runtime-ik.md). Inspect silhouette, occlusion and materials in motion with [character art](../character-art.md).

## Copy the optional driver

Copy [upper_layer.gd](../../scripts/upper_layer.gd) into the project. Use one instance per actor and action. Configure the graph before activation. Use exact [track paths](https://docs.godotengine.org/en/4.7/classes/class_animationnode.html) from Animation.track_get_path(), including the skeleton node and bone subname for skeletal animation. The helper rejects malformed lists but cannot identify a misspelled bone. Validate against both the library and the live rig. A parent path does not select descendants.

```gdscript
const Layer = preload("res://upper_layer.gd")
var guard = Layer.new()

func wire(graph, tree, paths):
    var mask = Layer.filtered(paths) # e.g. [^"Rig:Spine", ^"Rig:Arm.L"]
    if mask == null or not guard.setup(12, 14, 10):
        return false
    graph.add_node("Guard", mask)
    graph.connect_node("Guard", 0, "Locomotion")
    graph.connect_node("Guard", 1, "ShieldPose")
    graph.connect_node("output", 0, "Guard")
    tree.tree_root = graph
    tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    tree.active = true
    return true
```

With the [tree](https://docs.godotengine.org/en/4.7/classes/class_animationtree.html) bound to the player, call once per physics tick after solving movement and setting locomotion inputs. Use local sequential ticks from zero. Handle a rejected sample explicitly. In an existing automatic graph keep its single clock and arrange post-mix contact checks after evaluation.

```gdscript
var s = guard.step(tick, requested and not cancelled)
if not s.ok:
    push_error("Guard clock out of sequence")
    return
tree.set("parameters/Guard/blend_amount", s.weight)
tree.advance(delta)
if s.event:
    try_guard_contact() # controller checks actual reach and collision
```

Positive rise and fall lengths drive a smoothstep envelope from its current level. The first held tick counts as one. Here the tenth consecutive held tick offers one event even if the actor keeps holding. Release consumes that tick, clears age and fades out. A new press starts a fresh age even during fade. Weight is visual. The event is a request, separate from sustained blocking, hit confirmation or an ammo transaction. For a reload use age to sample its own clip, retain the interrupted pose during fade and resolve the transaction only once. Avoid abruptly rewinding a still-visible action.

## Prove it on the receiving rig

- Run identical movement with the layer enabled and with weight fixed to zero. Compare final foot transforms at every tick. Deliberately include a conflicting leg key in a disposable action to prove the mask has teeth. Vary speed and direction under load. Check stance slip, sole clearance, reach, local quaternion steps using the shortest arc and seams around the largest changes.
- Release a tick before, on and after commitment. Verify controller events, physics hits, miss responses and resources against an independent expectation. Include a second press and a held action. Reject a fabricated duplicate event and a frozen base pose.
- Capture a readable game view and inspect side and rear extrema. Decode the movie and check timestamps. Separately sample actual post-draw joint positions with a monotonic clock through several warmed cycles, including the next boundary. Reconcile every tick to offline poses. Report repeats, gaps, timing spread, stalls and machine limits separately from simulation rate. See [motion checks](motion.md) where applicable.
