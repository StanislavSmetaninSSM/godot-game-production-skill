# Hand contact and prop transfer in Godot

Use with [arm gestures](arm-gestures.md) for interactive hands. For equipment used in combat keep the weapon socket and impact checks too. A reach, a supporting grip and the right to move an object are separate facts.

## Block and inspect the exchange

1. Draw or collect a close reference for both hands, the item at scale, the back of the handle and a three-quarter view with both actors. Mark contact surfaces, opposing thumb, palm center, approach and withdrawal directions, pivot, shelf plane, clearances and a free place for every incoming hand. Check size against the art at play resolution. Give the prop its own stable origin.
2. Author look and weight shift, reach with open fingers, seat palms, close, take weight, lift, carry, offer, overlap, commit, open, withdraw and settle. The giver continues to support while the receiver closes. Match the two object paths in world pose and velocity at the exchange. Land fully before releasing on the shelf. Test an asymmetric grip and use a different contract for a one-handed item.
3. Solve the torso and clavicle before the elbow, wrist and finger joints. For two hands solve each from a different object-local socket. For a hinged door derive the handle from the actual pivot and rotation. Clear the edge before raising a released wrist. Sweep arm and finger volumes past the prop, other arms, torso and scenery, including the partially open door. A tiny palm error can coexist with a large elbow flip. Check successive elbow deltas and pole continuity even while the hand is locked. Change stance, approach or pole path before stretching bones.
4. In 2D use final painted shoulder sockets in the correctly scaled torso, a continuous cuff and an explicit layer order for far sleeve, palm, handle, curled fingers and near sleeve. Compare actual drawn endpoints when foreshortening. Check the far wrist while occluded, and frames on both sides of any order change. In 3D compare the palm frame against the grip axis, curl tips around the rail with a thumb on the opposite side and inspect from another angle. Distinguish intentional pad compression from a finger passing through metal. Inspect at speed and step through contact, release and interruption at game resolution and close up.

## A single writer

Copy `scripts/prop_transfer.gd` into the project. Keep one instance per prop in a persistent host. The script owns permission only. The host solves poses, collisions, weight, IK and recovery. Call on the main thread after nodes enter the scene tree.

```gdscript
var authority = preload("res://prop_transfer.gd").new()
var attempt := -1

func start_delivery(box: Node):
    attempt = authority.bind_item(box, "rack") # -1 means refused

func handoff(saved_token: int, giver_locked: bool, receiver_locked: bool):
    return authority.commit(saved_token, "sender", "receiver", giver_locked, receiver_locked)
```

- Save the returned token in each callback. Call `poll()` each tick before consuming input. Process cancellation and queued deletion before a coincident commit. If the target vanished, clear constraints, invalidate scheduled effects and recover open hands from their last pose. A replacement has its own identity and a fresh bind. Do not duplicate a controlled node with authority metadata.
- One valid attempt can follow `rack → sender → receiver → shelf`. At each scheduled boundary call `commit(token, from, to, source_ready, destination_ready)` once. For either actor require **both** final contacts and curled fingers. For a support verify resting pose, collision and load. On refusal keep the current support responsible. An unready pair invalidates the token. Wrong source, duplicate or stale requests fail. `abort(token)` invalidates the attempt and retains the current owner. After recovery use `begin()` for a fresh attempt on that same prop. Bind a new instance after loss. Do not use the latest token in a delayed callback from a previous attempt.
- Write the transform only once per tick from the winning path. For a moving receiver cache the current object transform in its grip space at handoff and blend the offset out under contact. Preserve world pose across any reparent. Gate sounds and inventory effects on successful commit. Provide an explicit supported return or controlled drop if cancelling while carrying.
- Inject cancel, missing readiness and deletion one tick before, on and after **each** handoff. After a successful commit the new holder remains responsible. Test stale callbacks after replacement, a second controller, removal from tree and queued deletion. Rewind through missed events in order.

## Check a controlled trial

Run `python scripts/prop_contacts.py plan.json trace.json` per rendering. Success exits 0, violations exit 1, malformed input exits 2. This fixture covers a fixed rack, a hinged door opening at least 1.3 radians, an interrupted pickup, loss, replacement, exchange and static shelf. Build the schedule independently before recording. Use contiguous zero-based ticks and inclusive windows. Choose distance limits in rig units for the asset and sample rate. The following example uses metres at 60 Hz.

```json
{"count":720,"tolerance":0.006,"max_step":0.026,"max_elbow_step":0.036,
 "events":[[393,"sender"],[537,"receiver"],[648,"shelf"]],
 "lock":[[386,548,0],[522,656,1]],"door":[48,111],
 "abort":[196],"loss":[270],"respawn":[322],"recovery":[227,310,714]}
```

Use a clasped knob for this trial. Record the door hand in `curl` even before the actor picks up the parcel. Over the entire inclusive `door` interval the opening hand must have curl ≥0.9. By default this is the sender's near hand. To switch, set `door_hand` to [actor index, hand index], zero-based in the order below. The angle starts from the closed reference and must stay nonnegative. Cancel only while a prop is present.

The trace is a JSON array of objects. Report actual final node transforms and the visible item count. Keep depth for the 3D pose. For 2D use a common unit scale and zero depth for planar positions. When using a projected rig, measure invariant bone lengths in rig space and verify the rendered sleeve separately.

- `tick`, `holder` (rack, sender, receiver, shelf or empty), `event` (sender, receiver, shelf, cancel, loss or empty), positive integer `uid`, integer `copies`, `pos` as [x,y,z]. During absence use zero identity and count, empty holder and empty position array. Respawn starts back on the rack with a fresh ID and empty event.
- `grip` holds [[giver near error, giver far error],[receiver near error, receiver far error]]. Use nonnegative socket distances and the same layout for `curl` from 0 open to 1 closed. Require ≥0.9 throughout each lock, ≤0.1 with boolean `resting` true on each recovery. `hinge` is pivot drift, `knob` is hand-to-handle error, `opening` is the continuous positive opening angle in radians.
- `arms` contains four arrays in the same order, each [shoulder-to-wrist distance, upper length, lower length, elbow x, elbow y, elbow z]. Extra diagnostic coordinates may follow.

For this specific trial plan an open-hand recovery after each cancellation or loss before the next attempt or replacement, and after shelf placement. Put pickup, handoff and landing at distinct locations separated by more than the tolerance. For in-place handovers author a matching test instead.

For a repeatable clearance test, sample the shoulder ball and both arm segments at their actual radii. Check the far rail, back corners and shelf as well as the body of the item. For a swinging door transform the sleeve and cuff into the moving leaf's local coordinates each tick and include edge trim. If the cuff hits, adjust the knob offset, reach and withdrawal path, then recheck the hinge. In 2D confirm a closed opaque panel hides both rails before it opens. Inspect the reveal one frame at a time. At the wrist, stop the sleeve proxy and check finger pads separately. Save the minimum distance, frame, limb and camera. Recheck all states after changing the stand-off distance or grip orientation. In a mailbox trial a large elbow flip survived accurate palm contact, and a shoulder hit the back rail even after the case itself cleared. If time spikes during contact, profile unchanged draw geometry and first-use materials. Cache rigid sleeve details separately from foreshortening. Re-run the complete sequence after any performance change.

Inspect the first violating tick and its neighbors. Keep a known bad trace or mutation for each fixed defect. This numeric check cannot prove visible finger contact, grip orientation, correct destination, collision freedom or natural movement. Save the rendered sequence and inspect the final silhouettes. Separately time consecutive native runs without capture or fixed simulation speed, using the same scene, quality and contact schedule.
