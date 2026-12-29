---
name: godot-game-production
description: Use when creating, continuing, repairing, or broadly developing a Godot 2D, 2.5D, or 3D game across game intent, visual direction, mechanics, production, or release. Do not use for one isolated asset or a narrow one-facet audit.
metadata:
  version: "1.22.0"
---

# Godot Game Production

## Required sub-skills

**RUNTIME ROUTING:** On Kimi Work, read `references/runtimes/kimi.md` before dependent phase skills/generation and apply its native mappings.

**RUNTIME ROUTING:** On Codex, read `references/runtimes/codex.md` before dependent phase skills/generation and apply its native mappings.

**REQUIRED SUB-SKILL:** Use `brainstorming` before creative definition or behavior changes.

**REQUIRED SUB-SKILL:** Use `spec-kit-superpowers-bridge`; Spec Kit owns durable constitution, spec, plan, tasks, and consistency, while Superpowers owns execution.

**REQUIRED IMAGE ADAPTER:** For the initial visual contract, every material visual re-entry, and production bitmap assets when generation or editing is the suitable authoring method, read `references/image-generation.md`, resolve the selected image provider, and follow its adapter. Use the host runtime adapter for native invocation and bitmap display; never route the portable workflow through a Codex-only generation requirement.

**3D REFERENCES:** For complex or prominent 3D assets and close matches, apply `references/3d/reference-views.md` before detailed modeling. Establish the concept first. Generate missing modeling views from that same design, keeping layout examples and texture studies separate. Check common landmarks, resolve conflicting views and freeze cameras for the blockout and final comparison. Keep the existing visual gates.

**3D AUTHORING:** For 3D game assets, use `references/3d/production.md` to choose local Blender, Godot procedural geometry or suitable existing sources without model-provider resolution. Only a chosen external model operation enters the provider flow.

**REQUIRED MODEL ADAPTER:** For external `production_asset` 3D model generation or processing within approved direction and the existing task/budget, read `references/model-generation.md`, resolve the selected model provider, and follow its adapter plus the host runtime's native invocation path. Model and image providers are not interchangeable. Generated GLB and provider previews are production source/design artifacts; they do not create reference authorization or replace Godot evidence.

For implementation use `test-driven-development`; for failures use `systematic-debugging`; before completion use `requesting-code-review` and `verification-before-completion`.

## Start or resume

For an existing project, preserve reality before planning. Do not reset, clean, overwrite, or regenerate user work. Record the initial working-tree status before any write; inspect `project.godot`, engine/import settings, entry scenes, autoloads, input actions, save data, logs, and current specs; then run the existing game before changing it. Actual target-build behavior outranks status prose. Retain an old pass only when its exact artifacts, hashes, review coverage, and requirement still match. Reopen stale, missing, changed, unreviewed, or runtime-contradicted evidence. Resume the first unpassed gate without rebuilding already verified work. If safe inspection is blocked, report the pending audit instead of guessing.

For a new project, establish the bounded experience promise, player, platform, input, dimension, camera, session, mechanics, failure/retry, persistence, target hardware, references, exclusions, and risks. Ask only consequential unresolved decisions, one at a time.

## Mandatory state sequence

`AUDIT -> SPECIFY -> VISUAL_PENDING -> VISUAL_APPROVED -> GODOT_FEASIBILITY ->
CORE_LOOP -> PRODUCTION -> RELEASE`

Explicit user delegation of visual decisions persists within its stated scope.
When present, have a reviewer distinct from the builder exercise that authority
through the same exact-set scope, generation and target gates; retain the user's
source instruction and the actual reviewer identity. Do not ask again or label an
agent as `user`. This overrides the human-wait steps below only within that scope.
Use the delegated review binding in `references/evidence-ledger.md` for acceptance.
Without explicit delegation, the normal user approval procedure remains required.

When the brief and core mechanics are sufficient and no consequential specification decision remains, read `references/visual-contract.md` and `references/evidence-ledger.md` before creating or changing a visual decision.

The numbered approval procedure below governs reference images that establish or change visual direction. Working textures, sprites, decals, and other production assets implementing approved direction follow **Production asset authoring** below; they do not consume reference slots or require per-image user approval.

1. Before writing any pending `visual-decision/v2`, read `references/visual-contract.md` and `references/evidence-ledger.md` in the current turn. Construct it from the exact complete `visual-decision/v2` schema in `references/visual-contract.md`; abbreviated, invented aliases, and short objects are invalid. Derive a needs-based initial or delta row set; a requested image count is not an input to cardinality. Every row has one complete localized `presentation`, and each `user_interface` string uses the user's current conversation language. If that language genuinely cannot be inferred, ask once before constructing the decision. Write the complete object with `approval: null` and no invented supplied value to `docs/visual-contract/pending/<decision-id>/decision.json`.
2. Run `scripts/visual_gate.py check-decision` with that decision path and sibling `decision-report.json`. A nonzero exit blocks presentation. Only a hash-bound `VALID_PENDING` report permits the next step; it never permits image generation.
3. For pending `initial_scope` or `delta_scope` decisions, run `present-decision` against those two files and copy its stdout verbatim into chat. The projection has one numbered item per row, in plan order. Each item says what the image is, what the image visibly contains and how it is composed, and why production needs it. The final line is the localized scope question stored in the decision. Wait for explicit full-set approval; partial approval changes nothing.
4. Normal chat contains only that human projection. Never paste decision JSON, a JSON code fence, internal IDs, hashes, schema names, or artifact paths into chat. A premature or scope-invalid request for a pending `initial_scope` or `delta_scope` may be explicitly refused, but the same response must continue the file-first gate with the validated localized projection, never refusal-only prose. If writing, validation, report binding, or rendering fails, explain the failure in the user's language without JSON; ask no approval question and do not invoke the selected image provider.
5. After the user's exact full-set approval, write the exact `visual-scope-approval/v1` record and run `authorize-generation` against the unchanged decision and approval bytes.
6. For reference generation, only when the emitted immutable `visual-generation-authorization/v1` says `AUTHORIZED`, invoke the selected image provider through `references/image-generation.md`. The historical ImageGen name is provider-neutral and does not select a provider. Make exactly one generation request—one call for every authorized slot—and no request for any other slot in that reference batch.
7. Save and hash every result, and put the authorization's exact `authorization_id` on its `target_gameplay_image` or `rejected_target_image` artifact row. Raw output without that chain is retained for audit but cannot validate or enter an approved visual contract.
8. Present the complete authorized candidate batch, then run `present-target-question` against the bound decision and report and copy its localized stdout verbatim. Target approval remains separate and occurs only after generation and display of the complete exact batch.
9. A later uncovered material question uses a new delta decision and repeats both approval gates. Treat a missing or changed player-visible state in an approved production, including a phase transformation, camera, environment, character, UI, or VFX treatment, as sufficient to reopen the visual gate. Write and validate the complete `delta_scope` decision before any implementation-detail question or game change; unresolved machine-only bindings stay as pending placeholders, while every user-facing `presentation` field remains complete. Never announce or reopen a visual delta in prose only. A missing base contract or target identity uses `<required-value>` or an indexed `<required-value:label>` in the complete pending object; put stated independent work in `continuing_work`. The localized scope question is the only user question in that response.
10. Local deltas block only dependent work. A global change uses one independently useful visual question per row and one `affected_targets` entry per affected target—never one representative or catch-all row or target for style, camera, UI, or other non-combinable questions. When exact target IDs are unavailable, use distinct placeholder identities such as `<required-value:style-target>` and remain pending. Replacements bind exact supersession.
11. User rejection consumes the old authorization and authorizes no retry. Record the rejected attempt, obtain a distinct `visual-correction-approval/v1`, then use the correction form of `authorize-generation`; the fresh authorization permits exactly one replacement result for that slot.
12. A `reference_not_proof` decision rejects references as runtime/release proof and preserves all canonical evidence gates. `reference_not_proof` writes its complete decision to the pending path, renders only its localized stored message, does not ask the scope question, and cannot reach authorization.

Reference images cannot enter an approved visual contract without the exact approved authorization chain. Production assets are project source files; their integration is checked through Godot runtime evidence. The decision validator is `scripts/visual_gate.py`; the behavioral acceptance scorer for pending reference proposals is `tests/behavioral/score_dynamic_visual_reference.py`.

Remain `VISUAL_PENDING` until the initial contract receives exact target approval. If image generation is unavailable, expose the pending gate; prose, code, an unrelated generator, or a source render does not replace it.

Generated targets are design evidence only. After approval, reproduce one representative target in the actual Godot project. Read `references/gameplay-evidence.md` and prove a complete causal core loop before content multiplication.

For a new or substantially reworked core/signature mechanic, read
`references/mechanic-playtests.md` while planning that loop. Schedule its applicable
promise/property/transition → target-build clip → independent quality decision as
a dependency before the content that relies on it. A completed gym/report or a
list of action names does not close that dependency. Keep sufficient baseline
behavior; an unrelated narrow fix does not start a new gym program.

At that first playable loop, run the short exported-build and capture preflight in
`references/gameplay-evidence.md`. Before freezing a candidate, exercise its risky
mechanic intersections and applicable dimension-specific contacts. Reserve the full
acceptance capture for a candidate that survives those checks.

When broad enemy, level, UI, asset, or content production is requested before exact target approval, explicitly state this order: `complete target gameplay pack with per-frame buildability accounts -> exact user approval -> one representative target reproduced in the actual Godot project -> asset and content multiplication`.

## Production asset authoring

After target approval, use `references/3d/production.md` for 3D assets including representative feasibility. For any dimension choose how to implement each needed asset or coherent asset family: suitable existing/library assets, procedural or native authoring, the selected image provider, or a combination. Explicitly consider image generation when choosing how to make bitmap art; use it when it materially helps achieve the approved appearance, rather than treating reference generation as its only role. Read `references/image-generation.md` before provider invocation. Record the choice briefly in the existing production task or asset notes. Do not generate images merely to satisfy a tool-use quota.

Read `references/production-assets.md` when producing textures, materials, sprites, tiles, decals, portraits, or other game art. Independently generate, edit, integrate, and refine working assets within approved direction and the user's task and budget; do not ask the user to approve the method, prompt, each texture, or routine revisions. This also applies to assets needed for representative Godot feasibility before broad production.

Judge the boundary by what the image decides, not its filename: a texture implementing approved costume fabric is production work; a proposed new costume identity or material language needs reference re-entry. New or changed visual direction, an uncovered material visual question, or a user-requested redesign repeats scope and target approval. A rejected implementation can be corrected autonomously while its direction remains approved. Reference rejection still follows the reference correction gate. Communicate progress and results in the user's language; displaying a working asset is not an approval request.

## Route only what is needed

For mixed 3D briefs, exact visual matching, repeated assemblies or material differences, use `references/3d/inspection.md`. Apply exclusions across the full list, including trailing negatives. Keep new editable pieces distinct from repair of an imported asset. Optional preview and scoped guide reads never authorize work.

Within the active production, separate each requested action, affected object and exclusion before selecting guides. Keep the positive part of a mixed request. “Check jump input, don't export GLB” still needs Godot gameplay evidence. A noun alone does not authorize an operation. Review reports findings, export preserves the approved source, and creation follows the existing visual contract. If no target matches, offer plausible choices and ask for the missing distinction before dependent work. Suggestions leave the task unresolved.

- For Godot input, script, resource or signal checks, use `references/godot-checks.md` with the relevant game evidence. A ramp collision or animation signal stays with its gameplay owner. Skip asset guides and providers unless asset work is actually needed.
- For mixed modeling, first resolve any required reference decision. Establish the host object's scale and silhouette, then add only relevant component guides. A road surface, building roof and vehicle are different subjects. Keep authored form, gameplay behavior and delivery separate.

- Before rigging or revising a drawn 2D character, use `references/2d-character-design.md`. Preserve the full figure across the concept, production art and Godot. Compare a stance and a contrasting pose at the same camera scale and check the smallest gameplay size.
- For 2D turnarounds, missing angles, character sheets, hand studies or expression sets, use `references/2d-reference-views.md`. Compare neighbouring drawings, record hidden landmarks and check the set in Godot before authoring movement.
- For drawn 2D key poses, pose-to-pose acting, timed holds or a pre-rig action test, use `references/2d-key-poses.md`. Stage the action with whole drawings. Check the acting hand, weight transfer, prop contact and timing in Godot before adding transitions.
- For 2D breakdowns, in-betweens or taking a timed strip to continuous motion, use `references/2d-breakdowns.md`. Trace each limb through the transition, check the visible contact surfaces and verify the actor separately from the frame clock.
- For 2D acting details, including gaze, blinking, expression changes, finger articulation or loose fabric, use `references/2d-acting-details.md`. Test local motion with `scripts/detail_motion_2d.py` and inspect the visible shapes in Godot at the same ticks.
- For moving 2D eyes, follow `references/2d-eye-readability.md`. Check both pupils in the final gameplay render and measure socket spacing across head turns with `scripts/eye_readability_2d.py`. A passing blink curve can hide a missing pupil.
- For hand-drawn eyes, painted iris layers, blink substitutions or persistent eye shape mismatches, use `references/2d-drawn-eyes.md`. Test the drawings on the face at both sizes before wider integration. Check the exposure sequence with `scripts/drawn_eyes_2d.py`. For a turn into profile, check the dedicated profile set, the return to both eyes and each visible iris against its own reference with `scripts/eye_angles_2d.py`. For turns with fully open eyes, measure both directions and all partially occluded frames with `scripts/open_turn_2d.py`. At each held profile, check the visible iris width, nasal gap, pupil position and native coverage with `scripts/profile_iris_2d.py`. For catchlights, lash detail or printed grain, compare matched crops with `scripts/eye_finish_2d.py` and inspect the moving marks at both scales.
- For a walking 2D character, head inclination or eye contact with a prop, use `references/2d-face-in-motion.md`. Check neutral stride, far pupil size, foreshortening and return of focus after a blink at both portrait and gameplay size.
- Before accepting any new or revised 2D face, follow `references/2d-face-reference.md`. Compare the original portrait and expression drawings directly with matched Godot captures and the gameplay view. Compare the full opening of each eye to its drawing across expressions, with aligned crops and a check of corners and lid curvature. Record visual mismatches even when the tracking and proportion checks pass.
- For character creation, animation or repair, read `references/character-art.md`. Check identity, expression, silhouette and contact in final game frames. Include both views, intentional occlusions and previously reported defects. For layered fur, rigid chest hair, cheek tufts or blinking, follow the layered fur and blinking pass in `references/character-art.md` and run `scripts/surface_motion.py` checks on actual observations.
- For facial geometry, eyelids, gaze or expression, follow `references/face-quality.md`. Check both turns, visible lip and lid contours, and acting relative to the head. Trace mouth opening and closure through every transition frame for a surviving smile, clipping or flicker. Use `scripts/face_quality.py` on registered masks and measured tracks where the design calls for them.
- For voiced dialogue, lip sync, visual speech or interruption, read `references/speech-animation.md` and use `scripts/speech_track.gd` for timed poses. Check the visible mouth against the actual voice, gaze and blink independence, a live cut and the next line. Keep complete words in the main take and isolate forced interruptions in a labeled test.
- For reaching, waving, catching or presenting an open hand, use `references/arm-gestures.md` and `scripts/gesture_quality.py`. Check support, pelvis, chest, both shoulders and gaze against an oblique pose before approving elbow, wrist, thumb side or contact. Inspect the return. For a planned weight shift, test a frozen torso too. After editing one arm, check both rigs and compare the sleeves in a common pose.
- For voice performance, casting, emotional delivery or monotone dialogue, start with `references/voice-direction.md`. Listen to the scene without pictures before binding new takes.
- For artistic regressions, identity, weak angles or poses, material response and measuring multiple landmarks, read `references/art-review.md`. Freeze the best accepted evidence and retest protected features in the target renderer.
- Read `references/visual-quality.md` when reproducing an approved target or diagnosing composition, palette, scale, material, or readability gaps. Compare the actual Godot result against the agreed fidelity criteria; recognisable style or a prototype label does not close material gaps. It provides a measured passport and controlled comparisons for both 2D and 3D.
- For 3D melee animation, weak sword strikes, thrusts, parries or weapon hits that miss, tunnel or repeat, use `references/3d/combat-animation.md`. Check body drive, support, elbow silhouette and recovery with `scripts/strike_motion.py` where applicable. For moving targets see the optional Godot sweep in `scripts/strike_contact.gd`. Keep one gameplay event owner.
- For 3D weapon grips, implausible wrists, cloaks clipping through backs, layered folds, straps or hanging hardware, follow `references/3d/equipment.md`. Fit the hand and load before rigging. Check finger order, blade direction, adjacent surfaces, fold orientation and attachment points on evaluated tracks with `scripts/equipment.py` where applicable.
- For transferring 3D clips to another skeleton, mapping bones, correcting rest axes or verifying hand sockets after reimport, follow `references/3d/retarget.md`.
- For moving while acting, directional 3D locomotion, masks or interrupted upper-body actions, use `references/3d/blending.md` for AnimationTree, synchronized contacts and single event ownership.
- For editable Blender handoff, weighted rigs or baking procedural movement, follow `references/3d/blender-bake.md`. Capture final runtime surfaces and contacts, keep editable controls and verify a saved pose change in Blender.
- For creating, refining or transferring 3D movement, follow `references/3d/animation.md` for timed blocking, movement studies and optional Godot clip sampling. For target-dependent 3D movement, foot planting, runtime IK or a supporting grip, also use `references/3d/runtime-ik.md`. For changing foot supports, see the optional `scripts/foot_support.gd` planner there. Honor timing-only and no-export boundaries.
- For empty boot or glove openings, visible garment seams, clothing clipping, contact between character parts, fur against accessories, or layer order through turns, follow `references/character-contacts.md`. Preserve volume and outside order against the underlying body and adjacent parts, including rigid hardware. Check final surfaces or actual covered pixels.
- For walking biomechanics in 2D or 3D, bent or stretching legs, weight transfer, foot roll, collapsing paws, detached limbs or visible joint seams, follow `references/biomechanics.md`. Measure final joints and individual support anchors, including through handoffs. Inspect both ends of each limb in the final artwork and evaluate exposed boundaries separately. If an organic character looks assembled, follow the continuous skin checks in the same guide and review the moving flank in neutral and final materials. For paw shape, coat markings or a visible tail joint, also use its section on coat markings, paws and tail roots.
- For a walk that feels mechanical despite smooth playback, or to vary gait in 2D or 3D, use `references/natural-motion.md`. Separate same-limb timing, normalised swing paths and support from acting and follow-through. Preserve intentional regularity. Check recurring groups and footfall timing even when the starting foot switches. For persistent repetition, plan future contacts and remeasure the uninterrupted walk.
- For a repeating 2D upper body, read `references/2d-humanoid-motion.md`. Compare both wrist paths against the corresponding shoulder, check deliberate holds and test full-speed passages after matching foot contacts.
- For natural humanoid motion, repetitive arm swings, head turns or carried objects during a walk, read `references/humanoid-motion.md`. Compare both hands relative to the shoulders after registering full strides on contacts. Preserve the feet and grip while checking gaze, load transfer and follow-through.
- For 3D quadruped rigging, passing paws, pulled skin, a lumpy tail tip or a folded plume, use `references/3d/walk-surfaces.md` and `scripts/walk_surfaces.py`. Check all six paw pairs through swing, skin strain and the posed tip from multiple views. Verify actual imported samples and reopened actions.
- For a natural quadruped walk, repetitive footfalls or a stiff tail, read `references/quadruped-walk.md`. Check sustained changes of cadence, within-stride reach and roll, limb timing, lateral support, windless bend propagation and visible tail shape through the turn. On long walks check repeated four-paw sequences and each paw’s periods independently.
- For secondary motion of tails, cloth, hair, loose straps or other gear in 2D or 3D, read `references/secondary-motion.md` for socket order, constraints, wind and settling tests.
- Read `references/motion-quality.md` when authoring or judging motion, contacts, attack/effect timing, transitions, or reactive surroundings. Choose animation techniques by style and dimension; declare coverage before capture. Missing required observations remain non-passing. For stutters, uneven delivery or stable FPS requests, use the frame pacing section and `scripts/frame_pacing.py`. Measure real draw intervals separately from visual fidelity and fixed-step capture. For a standalone Windows target, follow the standalone window procedure in `references/motion-quality.md`. Pair `scripts/window_probe.py` and `scripts/window_pacing.py` with the engine observer. Check repeated poses, native window visibility and full-run timing. For a 60 Hz demonstration, check screen placement before warm-up and distinguish focus loss from occlusion. Report pinned runs separately.
- For 2D locomotion transitions, interrupted actions, turning or landing, read `references/2d-transitions.md`. Preserve contact phase and reconcile inputs with physics, events and the rendered pose on one clock.
- For 2D character rigs, skinning, limb IK or hand and foot contacts, read `references/2d-rigging.md`. Confirm support in physics and measure the final markers on both facings.
- For 2D turns, mirrored facing changes or long hair, read `references/2d-turns-and-hair.md`. Verify the ordered views of each visible part, hair attachment and overlaps through both directions. For jumping bangs or ear locks, separate the moving ink from the skin underneath and compare registered regions in both directions with `scripts/hair_continuity_2d.py`. For each new head turn, compare rendered nose and jaw outlines against the character’s own drawings in both directions with `scripts/face_silhouette_2d.py --first`. Inspect the eyes, neck, hair and internal lines at both sizes. Use the paired mode for a measured repair.
- When a 2D actor looks like a moving picture or lacks expressive in-betweens, use `references/2d-body-motion.md`. Check the isolated figure, weight transfer, silhouette changes and whole-shot acting.
- For smooth 2D character motion, a 60-frame request or jerky playback, read `references/2d-smooth-motion.md`. Target 60 evaluated poses/s for continuous movement. Preserve approved art technique and deliberate holds. Verify actual pose changes and real-time playback separately.
- Read `references/pixel-sprite-animation.md` when producing or repairing low-resolution character cycles in a 2D production, especially when the body looks undersized, eyes flicker, secondary motion disappears, or overlapping outlines break during a step.
- Read `references/animation-2d-production.md` before budgeting or producing generated frame-based 2D animation: plan meaningful drawings/exposures per action, prove rough timed motion before detailed-frame multiplication, then use real video generation or individual native image-provider frames. Judge final movement at actual gameplay speed; render/capture counts and correct events cannot replace motion quality. Existing approval/provider gates remain.
- Read `references/quality-tools.md` to verify declared capture resolution or compare GLB delivery properties with `scripts/delivery_checks.py`. Keep the existing GLB inspector and visual checks.
- Read `references/quality-tools.md` when using `scripts/frame_compare.py` or `scripts/motion_check.py` on captured images or project-exported telemetry. These are diagnostic helpers, not Godot capture adapters or acceptance gates; their results cannot replace the existing evidence and review requirements.
- Read `references/production-operations.md` when the current production interval has two or more implementation slices scheduled to overlap or be delegated concurrently, or when multiple agents or worktrees will implement related parts of the same candidate. Do not read it merely for several serial steps in one bounded slice.
- Read `references/gameplay-evidence.md` when planning or judging playtest matrices, fixtures, seeded coverage, or integrated player-journey evidence. This routing complements the existing post-approval core-loop use of that reference.
- Read `references/mechanic-playtests.md` when developing/reworking a core mechanic or diagnosing stalled feel tuning: use production-code gyms with shared live parameters and falsifiable experience hypotheses, then verify the integrated journey.
- Read `references/mechanic-ideas.md` when a core/signature mechanic needs a new or materially revised rule: record distinctive alternatives and owner-aware interactions in the existing Spec Kit feature, respecting prior approvals.
- Read `references/narrative-staging.md` when approved work includes story, dialogue or a cutscene: bind beats to gameplay and stage storyboard, checked Godot blockout and final production with state-safe return to play.
- Read `references/procedural-art.md` for generated visual systems or repeated assets.
- For 2D or 2.5D, read `references/godot-2d.md` and do not read the 3D reference.
- For 3D, read `references/godot-3d.md`, load `references/3d/production.md` for asset work and do not read the 2D reference.
- Load both only for an explicitly hybrid pipeline. State the next user-visible approval or evidence gate after routing.
- Read `references/evidence-ledger.md` when creating or validating milestone evidence.
- Read `references/release-checks.md` for milestone or release decisions, quality-of-play claims, and continuous audio/performance capture. A completed agent route alone establishes none of human pacing, enjoyment, replay value or native input quality.

## Stop rules

- Give every mutable state, decision, event, timer, and persisted save fact exactly one authoritative owner. Consumers read or subscribe to that owner; they must not infer, shadow, or independently write a competing version. When an owner knows a fact but does not publish it, the implementation slice must extend the owner's transition before a consumer uses that fact. A neutral consumer fallback or post-release owner change does not complete requested fact-specific behavior; if the owner change is forbidden, stop and escalate the conflict instead of moving or deferring the authority boundary.
- A screenshot never proves mechanics; require input, state, outcome, and filmstrip/video evidence from the target Godot build.
- Core play, systems/holism, content, visual, audio/feedback, UX/onboarding, reliability/performance, and ship each fail closed; never average them.
- Translate commercial references into bounded experience and quality attributes, never their inventory. Before feature implementation, record a feasibility decision and bounded production contract based on the promised session, target hardware, pipeline, risks, and demonstrated production rate.
- Count a repair only when it fixes one foundation/gate, declares its hypothesis, records the bounded change, captures representative Godot evidence, and receives independent review. After two qualified attempts with the same structural failure, pivot the foundation.
- Validate procedural canonical, random, boundary, and worst-observed seeds.
- Default story-driven 3D casts to readable stylized world faces. Use coherent 2D portraits for expressive dialogue. Conceal faces only when role, faction, or premise justifies it.
- A path, hash, count, manifest, `BLOCKED`, or builder-authored PASS is not acceptance.
