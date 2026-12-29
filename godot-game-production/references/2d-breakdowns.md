# 2D-04 · Breakdowns and continuous movement

Once the body passes, check [2D acting details](2d-acting-details.md). A continuously moving wrist can carry a frozen hand.

Use after the [key poses](2d-key-poses.md) read at game scale. Keep the original drawings and timing beside the new scene. Preserve the visual contract, camera, travel, gameplay cues, contact times and shot duration. Re-time an approved event only with authorization. A breakdown describes **how the actor gets to the next key**. Its most useful instant can be well before or after the midpoint.

## Choose what needs drawing

1. Compare neighbouring keys at the same scale with the floor registered. Mark the acting side, direction of weight, lifted foot, leading shoulder, visible fingers and where the gaze goes. Identify what disappears behind the body. For each transition record its ticks, the change in overlap and the maximum tolerable displacement. Separate a cut back to the opening shot from a playable loop.
2. Use the [image adapter](image-generation.md) for requested generation. Give it the two relevant neighbours and the approved model sheet. Specify one change per figure. Ask for separate full silhouettes and clear spaces around fingertips and footwear. Reject duplicate poses, swapped sides, short forearms, invented hands and copies of both endpoints with a different smile. Store the raw sheets and prompts.
3. State which drawings are shown whole, which inform a joint path and which supply visible layers. For frame-by-frame work, draw the missing transitions and time each exposure. For an approved [articulated actor](2d-rigging.md), use the drawings to place the joints, then prepare separate parts with painted overlap, multiple hand shapes and angle-specific heads. Retain whole poses for comparison. Never report rig evaluations as new drawings.
4. Compare each head replacement at the ear, collar, eyes and a fixed accessory. Correct orientation as well as position. Inspect both sides of every crop for stray fragments of adjacent sleeves, hair and hats. Trace the thumb from the same shoulder before and after the switch. Use [arm checks](arm-gestures.md) on both sides. A moving shoulder can conceal a frozen elbow.

| Transition | Insert | Verify in scene |
| --- | --- | --- |
| Opposite stride | Compression, passing knee, leading heel | Shoulders counter the hips. The planted boot stays with the floor as its contact rolls. |
| Brake and pivot | Unload, heel up, toe clear, replace foot | Observe the second shoe too. Sliding it sideways with the first foot locked still fails. |
| Reach and receive | Chest leads, elbow opens, forearm turns, fingers unfold | Track the wrist relative to the chest and inspect the gap from the object to the palm with glow disabled. |
| Lift and let go | Hand follows, fingers relax, weight passes to the next leg | Check one tick before and after release, then the first free swing. Keep the prop on a continuous arc. |

## Evaluate between drawings

Use one action clock and [60 Hz evaluation](2d-smooth-motion.md) when requested. Sample each tick from authored controls. Stagger the peaks for eyes, torso, arm, hand and loose clothing. Allow a deliberate facial exposure while joints continue to move. Keep acceleration continuous where possible. An object may contact the hand during a head replacement. Keep the attachment on the actual hand layer.

- Define the foot roll around the visible toe or heel. Solve the knee from the hip and ankle in the intended bend direction. If reaching a distant step snaps the knee straight or thrusts the hip down, anticipate the required hip clearance over adjacent ticks. Check fixed link lengths and the actual sole contour at several angles after solving.
- Inspect the uncluttered actor without the prop, light, particles or camera motion. Compare adjacent silhouettes, mark disconnected areas, and check the normal view and a smaller one. Changing pixels alone can come from translation. Also measure named joints in body space. Track changes in velocity around landings, handoffs and direction reversals. Find the worst tick and inspect neighbours.
- Save a clean 1× movie and full draw log. Check decoded length and cadence. Independently test normal playback from cold entry and [standalone frame pacing](motion-quality.md) without capture. Diagnostic preroll must never flash in ordinary playback. Report dropped or late intervals and whether a window was pinned.

## Check a trace

Run `python scripts/breakdowns_2d.py plan.json draws.json`. Supply an independently specified plan, a fixed camera and positions in stage pixels, y down. Log final markers after all pose corrections. For moving cameras bring observations into a stable coordinate system first.

```json
{"ticks":60,"body":["pelvis","neck"],"size":100,"tolerance":2,"max_delta":12,
 "spans":[["wrist",0,30,20,2],["elbow",0,30,8,3],["knee",25,59,14,2]],
 "plants":[["heel",0,24,220,450]],"steps":[["toe",24,56,28,8]],
 "contact":["palm","lantern",15,28]}
```

The draw file is an ordered JSON array with exactly one object per tick, beginning at zero. Each needs an integer `tick`, both body landmarks and every point required for that tick as a named `[x,y]` pair. All ranges include both ends and need at least two samples, or three for a step. Use the key pose check for a single contact tick. Unknown plan fields are rejected. Choose limits for the action and camera before measuring. The numbers here illustrate a schema.

- **spans** require a marker, first tick, last tick, minimum excursion from the initial position and longest allowed still run in intervals. Each marker is checked separately. The two body markers define origin and axis, normalized to the chosen size. Motion below 0.25 normalized pixels accumulates from the last meaningful position. The largest adjacent displacement in each span must fit max_delta. Include each expected moving limb, including a receiving hand. Leave intentionally static joints out of those intervals and document why.
- **plants** optionally specify a marker, first and last tick and target x and y. Test both mark error and consecutive displacement against tolerance. Split at a change of pivot. **steps** optionally specify a point, first and last tick, minimum horizontal travel and required clearance above both endpoints for a level floor. These two extrema can coexist with a slide or a one-frame hop. Inspect the entire path and bracket it with plant windows. Use a terrain-relative check for slopes.
- **contact** optionally specifies two distinct markers and the first and last attached tick. Inspect approach and separation independently. A coincident pair of markers alone cannot prove that the object touches the visible skin.
- Exit 0 means the declared windows pass, 1 indicates a mismatch and 2 indicates invalid input. Inspect missing coverage, identity, silhouettes, velocity changes, visual contacts and real-time pacing separately. Root motion, a moving light, duplicated marker tracks or plausible labels cannot stand in for visual evidence.
