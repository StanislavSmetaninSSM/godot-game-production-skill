# 2D-02 · Working character sheets

Once the views agree, use [whole key poses](2d-key-poses.md) to test an action in story order. A sequence of camera angles does not demonstrate weight transfer.

Use after [establishing the drawn character](2d-character-design.md) and before cutting layers, multiplying poses or [animating a turn](2d-turns-and-hair.md). A working study implements an existing design. A missing material choice, redesign or new player-visible treatment follows the [visual contract](visual-contract.md) and its scope, authorization and correction rules. An inferred back remains a proposal for unseen details. Keep approval records, production drawings and runtime evidence separate.

## Plan the set

- Keep the full figure for build and the close-up for features. Identify the original facing, lighting, support and scale. Name which input governs each decision. A pose sheet can guide a gesture without redefining proportions. Keep layout examples out of the identity inputs.
- Specify the required cameras and visible cues **before** judging results. For a turnable lead include front, both profiles, back and oblique views where shoulders, eyes or limbs change overlap. Draw both sides of an asymmetric feature. Choose additional angles for a top-down camera or foreshortened action. A fixed-view actor can use a smaller set with a recorded reason.
- Use unambiguous labels such as “nose toward screen right” and “rear with right shoulder nearer”. Mark accessories by the actor's anatomical side and track their projection separately. A right-shoulder scarf reads on screen left from the front, then screen right from the rear. Check its attachment, visible span, far-side occlusion and reappearance. The tip can move without the anchor changing sides.
- Hold stance, perspective, clothing, light, head tilt and baseline constant. Define the master levels, measuring convention, tolerances and legitimate occlusions. In a rear view replace a hidden chin or buckle with visible levels such as the top of the shoulder silhouette, coat hem, trouser turn-up or top of boot. Keep at least two independent body levels. A covered landmark is recorded as hidden. An unexamined landmark remains unresolved.

## Produce comparable drawings

Use the [image adapter](image-generation.md) for requested generation. For [production studies](production-assets.md) use the same primary design throughout. Generate clean orthogonal views first, then fill oblique gaps using the corrected set and master. Ask for whole bodies with margins in separate cells. Request transparency for isolated figures, a quiet background for detailed reference plates. Preserve raw images, prompts, source identities, revisions and actual cell boundaries. Record the observed view independently. A camera request alone proves no angle.

| Study | Keep fixed | Inspect |
| --- | --- | --- |
| Body and costume | Pose, scale and shoes | A clothed construction drawing with outer layer removed beside the same stance in costume. Compare shoulder, elbow, wrist, waist and knee levels, sleeve openings, hood, seams, underlayers and pocket access. Distinguish inferred joints from visible contours. |
| Face | Matched neutral, rotation, framing, gaze baseline | Compare brow, eyelids, cheeks, jaw and one mouth contour per expression. Separate rotation from acting. Inspect open and closed eyes. Expression sketches supply intent, not blink timing or speech shapes. |
| Hands | Forearm, sleeve, anatomical side and hand scale | Pair palm and back, then relaxed, open, grasping or task-specific gestures. Trace wrist to thumb and each visible finger. Identify deliberate overlaps. Check the cuff with the arm attached. A diagram of a grip cannot establish actual object contact. |

Review adjacent panels and the last-to-first seam. Read face, shoulders, hips, knees, heels, toes and ground contact together. Reject a torso that turns while both shoes still point straight ahead. A strict profile can legitimately hide the far eye and far boot. Check that an oblique reveals them gradually. Compare both sides with the master. Flipping a frame does not establish the unseen side. Redraw the affected region or sheet, then inspect its neighbours again.

## Check the set in Godot

1. Inspect uncropped cells at source scale first. Check cap and sole margins, disconnected details, touching neighbours and low-alpha fringes. At rest, match the baseline with uniform scaling only. Keep the source dimensions and scale factors. Avoid normalising away a change of age or body width. Preserve true height loss in bent poses.
2. Use the actual renderer, texture settings and background. Inspect separately, as a lineup at minimum gameplay size, and with registered guides over the same captures. Check the unmarked captures too. Read the silhouette against busy scenery. Examine individual detail sheets at legible size.
3. Keep accepted views, rejected versions, unresolved details and a separate reviewer judgment. Record the clock and shot order for a real-time test. Keep GPU readback and encoding in a separate run and compare the sequences. A 60 FPS viewer proves that presentation workload only. Check animation, occlusion transitions, weight transfer and contact during the corresponding movement tasks.

## Optional recorded measurements

Run `python scripts/view_set_2d.py brief.json observed.json` from the skill root. The brief is independent of the measured records. Freeze it before evaluating candidates. These two miniature examples illustrate the format.

```json
{
  "master":{"top":10,"chin":110,"belt":250,"hem":450,"cuff":590,"sole":710},
  "tolerance":0.05, "head_tolerance":0.10,
  "views":{
    "front":{"hidden":[],"cues":{"scarf":"screen-left","eyes":"two"}},
    "back":{"hidden":["chin","belt"],"cues":{"scarf":"screen-right","eyes":"none"}}
  }
}
```

```json
[
  {"slot":"front","observed":"front","pixels":"<sha256 of front cell>",
   "levels":{"top":10,"chin":110,"belt":250,"hem":450,"cuff":590,"sole":710},
   "cues":{"scarf":"screen-left","eyes":"two"}},
  {"slot":"back","observed":"back","pixels":"<sha256 of back cell>",
   "levels":{"top":20,"chin":null,"belt":null,"hem":240,"cuff":310,"sole":370},
   "cues":{"scarf":"screen-right","eyes":"none"}}
]
```

Replace each placeholder with a distinct lowercase 64-character SHA-256 of the decoded cell pixels. Preserve the rectangle, channel order and source. Verify digests against the images when reusing a record. A digest detects exact reuse only. The tool compares submitted labels and measurements. It cannot observe an image, authenticate a hash, identify a mirrored drawing or certify anatomy.

Use pixel y increasing downward. The tool compares body levels as fractions of full height, and the visible height-to-head ratio by relative error. Omit chin from the entire contract when inappropriate. Named cues must be nonempty strings. Exit 0 means within supplied bounds, 1 indicates a mismatch, 2 indicates incomplete or invalid evidence. Use [matched pose checks](2d-character-design.md) separately for any changed pose or camera.
