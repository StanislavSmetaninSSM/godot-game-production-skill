# Godot Game Production

**Version 1.26.0** adds checks for [responsive input](godot-game-production/references/responsive-input.md), [camera movement](godot-game-production/references/camera-follow.md), [weapon impacts](godot-game-production/references/impact-sync.md), [enemy perception and pursuit](godot-game-production/references/enemy-navigation.md), [interface and audio after loading](godot-game-production/references/interface-audio.md) and [performance across a full route](godot-game-production/references/route-performance.md). The [2D stealth mission guide](godot-game-production/references/stealth-mission.md) shows how to test foot contact, [full-body turns](godot-game-production/references/2d-turns-and-hair.md#full-body-reversals), guard sight and recovery from a checkpoint.

**Version 1.25.0** adds four guides for building and checking environments in Godot. Follow a [terrain route](godot-game-production/references/3d/terrain-route.md) on foot and by cart, track [lighting and shadow stability](godot-game-production/references/workshop-light.md), connect [effects and weather](godot-game-production/references/effects-weather.md) to gameplay events, and check [2.5D occlusion and isometric movement](godot-game-production/references/height-views.md) above and below a bridge. Each guide links to reusable scripts. The [roadmap](specs/012-production-roadmap/tasks.md) records the test results and limitations.

**Version 1.24.0** covers five topics with reusable checks. Test [breakable cover](godot-game-production/references/breakable.md), [falls and recovery](godot-game-production/references/recovery.md), [buoyancy and wading](godot-game-production/references/water.md), [vehicle steering, wheel slip and reverse](godot-game-production/references/3d/vehicles.md) and [2D tile connections](godot-game-production/references/2d-tile-levels.md). Each guide describes what to measure in Godot and how to detect a specific failure.

**Version 1.23.0** adds [walking across surfaces](godot-game-production/references/surface-walk.md) and [prop transfers](godot-game-production/references/prop-transfer.md) in 2D and 3D. Check braking, foot contact and movement relative to a platform. For a handoff, verify both grips and keep one owner through interruptions. Clear ownership if the item disappears.

For [drawn hands](godot-game-production/references/drawn-grip.md), inspect the wrist, cuff and fingers as they wrap around a handle. The [silhouette test](godot-game-production/scripts/hand_exposures.py) compares consecutive frames in wrist coordinates to catch sudden drawing changes and frozen fingers during a quick grip.

**Version 1.22.0** adds a 2D character workflow from [character design](godot-game-production/references/2d-character-design.md) and [matched views](godot-game-production/references/2d-reference-views.md) through [key poses](godot-game-production/references/2d-key-poses.md), [breakdowns](godot-game-production/references/2d-breakdowns.md) and [acting details](godot-game-production/references/2d-acting-details.md). Compare the [face in motion](godot-game-production/references/2d-face-in-motion.md) with its [original drawings](godot-game-production/references/2d-face-reference.md). Check [eye readability](godot-game-production/references/2d-eye-readability.md), [painted glints and lashes](godot-game-production/references/2d-drawn-eyes.md), hair and the [turning silhouette](godot-game-production/references/2d-turns-and-hair.md) at both game and close-up sizes.

Version 1.21.2 extends [arm review](godot-game-production/references/arm-gestures.md#check-the-pair-before-accepting-either-arm) to both sides. Compare the two sleeves in a common pose, then inspect both hands and their independent motion in the final shot.

Version 1.21.1 adds [whole-body reach checks](godot-game-production/references/arm-gestures.md#check-the-body-behind-the-arm). Compare pelvis, chest, shoulders and gaze with oblique reference poses. Test whether a frozen torso slips through the hand checks.

**Version 1.21.0** adds [speech animation](godot-game-production/references/speech-animation.md) and a [Godot sampler](godot-game-production/scripts/speech_track.gd) for timed mouth poses, Russian speech cues, interrupted lines and independent expression. Use [voice direction](godot-game-production/references/voice-direction.md) to check acting and complete words separately from lip timing. The [arm gesture guide](godot-game-production/references/arm-gestures.md) and [joint checker](godot-game-production/scripts/gesture_quality.py) cover elbow and wrist motion, palm direction and target alignment.

Version 1.20.3 adds [screen placement for standalone 60 Hz demonstrations](godot-game-production/references/motion-quality.md#choose-a-screen-before-measuring). The optional [Godot helper](godot-game-production/scripts/window_placement.gd) fits the decorated window to a display's work area. The guide separates coverage, focus and timing checks.

Version 1.20.2 adds [a mouth continuity check](godot-game-production/references/face-quality.md#opening-and-closing-the-mouth). The [Python diagnostic](godot-game-production/scripts/face_quality.py) locates missing, split or clipped contours in registered animation frames. The guide covers curved muzzles, closure and flicker.

Version 1.20.1 extends [facial animation checks](godot-game-production/references/face-quality.md) through mouth opening and closure. Check for a second smile, a broken nose-to-lip join and early exposure of teeth or tongue in the engine.

Version 1.20.0 adds [3D melee animation and first contact](godot-game-production/references/3d/combat-animation.md). Inspect the elbow silhouette, support and speed into a blow with [strike_motion.py](godot-game-production/scripts/strike_motion.py). The optional [Godot sweep](godot-game-production/scripts/strike_contact.gd) finds first entry between moving weapon and target sites and suppresses repeated hits during a held contact.

Version 1.19.0 adds [3D grip, cloak and suspension checks](godot-game-production/references/3d/equipment.md). [Equipment diagnostics](godot-game-production/scripts/equipment.py) locate a bent wrist, reversed fingers, slipping handle, incorrect blade or edge direction, hidden trim, flipped folds and detached fittings in measured tracks.

Version 1.18.1 expands [concept-to-view generation](godot-game-production/references/3d/reference-views.md) and adds [3D paw and tail inspection](godot-game-production/references/3d/walk-surfaces.md). [Surface checks](godot-game-production/scripts/walk_surfaces.py) locate close approaches during swing, stretched edges and local folds. Verify action bindings after reopening Blender and the time base after Godot import.

Version 1.18.0 adds [3D reference production](godot-game-production/references/3d/reference-views.md). Separate the concept from the modeling views, compare registered landmarks with [reference_views.py](godot-game-production/scripts/reference_views.py), resolve contradictions, then test the blockout and the moving model from matched and independent angles.

Version 1.17.7 adds [standalone Windows pacing checks](godot-game-production/references/motion-quality.md#standalone-windows-presentation). Collect real window samples with [window_probe.py](godot-game-production/scripts/window_probe.py) and pair them with Godot draw records using [window_pacing.py](godot-game-production/scripts/window_pacing.py). A complete pose sequence and a passing timing budget are both required.

Version 1.17.6 adds [facial geometry and expression review](godot-game-production/references/face-quality.md) and [checks for silhouette leaks, blink transitions and facial movement](godot-game-production/scripts/face_quality.py). Measure each eye separately and check how the expression reads as the head turns.

Version 1.17.5 adds a [layered fur and blinking pass](godot-game-production/references/character-art.md#layered-fur-and-blinking) and [checks for attachment, clearance and eye closure](godot-game-production/scripts/surface_motion.py). Verify free sections during movement and both eyes in rendered close-ups.

Version 1.17.4 adds a [Godot frame pacing procedure](godot-game-production/references/motion-quality.md#frame-pacing-in-godot) and a [monotonic interval analyzer](godot-game-production/scripts/frame_pacing.py). Check draw order, worst frame, percentiles and phase drift alongside unchanged animation and geometry.

Version 1.17.3 adds [coat markings, paws and tail roots](godot-game-production/references/biomechanics.md#coat-markings-paws-and-tail-roots) and checks that each intended attachment forms one closed border. Inspect the animated skin, including the underside and toes, in neutral and final materials.

Version 1.17.2 adds [continuous skin checks](godot-game-production/references/biomechanics.md#continuous-skin-for-organic-characters) for organic characters. Check the shared mesh, deformation across the flank and the moving silhouette in addition to limb attachment.

Version 1.17.1 adds [limb junction checks](godot-game-production/references/biomechanics.md#check-the-junctions-including-both-ends-of-every-limb) for exposed mesh boundaries, inserted boot cuffs and 2D sprite overlap. The Python helper reports open edges, inconsistent winding, collapsed triangles and disconnected components.

Version 1.17.0 adds [walking biomechanics](godot-game-production/references/biomechanics.md), [foot roll and three-link limb geometry](godot-game-production/scripts/biomechanics.gd) and [measured limb checks](godot-game-production/scripts/biomechanics.py) for bipeds and quadrupeds.

Version 1.16.0 adds [editable Blender handoff](godot-game-production/references/3d/blender-bake.md) for runtime motion, a [Blender 4.5 LTS action writer](godot-game-production/scripts/procedural_bake.py) and checks for deformation, packed files and saved pose edits.

Version 1.15.0 adds [artistic revision checks](godot-game-production/references/art-review.md), a [local overlay and landmark viewer](godot-game-production/scripts/anchors.html), Godot camera stations and protected regional comparisons.

Version 1.14.12 adds [2D upper-body acting](godot-game-production/references/2d-humanoid-motion.md), [Godot arm controls](godot-game-production/scripts/humanoid_motion_2d.gd) and [planar gesture measurements](godot-game-production/scripts/humanoid_motion.py) for long walks.

Version 1.14.11 adds [humanoid movement](godot-game-production/references/humanoid-motion.md), [Godot controls for a loaded walk](godot-game-production/scripts/humanoid_motion.gd) and [phase-aligned gesture checks](godot-game-production/scripts/humanoid_motion.py).

Version 1.14.10 adds [long-distance quadruped timing](godot-game-production/references/quadruped-walk.md) and [footfall planning and repeat checks](godot-game-production/scripts/gait_variation.py).

Version 1.14.9 adds [planning and verifying footfall timing](godot-game-production/references/natural-motion.md) and [an offline step planner and checks for either starting foot](godot-game-production/scripts/walk_rhythm.py).

Version 1.14.8 adds [long-walk recurrence checks](godot-game-production/references/natural-motion.md) and [layered clothing openings](godot-game-production/references/character-contacts.md).

Version 1.14.7 adds [natural movement in 2D and 3D](godot-game-production/references/natural-motion.md) and [biped timing and foot-path checks](godot-game-production/scripts/walk_rhythm.py).

Version 1.14.6 adds [four-beat cadence changes and matched footfall review](godot-game-production/references/quadruped-walk.md) with [rhythm checks](godot-game-production/scripts/gait_variation.py).

Version 1.14.5 adds [within-stride motion, travelling bends and turn inspection](godot-game-production/references/quadruped-walk.md) with [swing, wave and surface checks](godot-game-production/scripts/gait_variation.py).

Version 1.14.4 adds [quadruped walking and tail follow-through](godot-game-production/references/quadruped-walk.md) with [stride and delay checks](godot-game-production/scripts/gait_variation.py).

Version 1.14.3 adds [2D turn and hair checks](godot-game-production/references/2d-turns-and-hair.md) and [ordered drawing and attachment tests](godot-game-production/scripts/turn_2d.py).

Version 1.14.2 adds [2D body motion](godot-game-production/references/2d-body-motion.md) with isolated acting checks and [pose group measurements](godot-game-production/scripts/body_2d.py).

Version 1.14.1 corrects [outside-layer checks](godot-game-production/references/character-contacts.md) with bounded rigid placement, body containment checks and [gait timing](godot-game-production/references/motion-quality.md).

Version 1.14.0 added [character contacts and garment occlusion](godot-game-production/references/character-contacts.md) with a [Godot contact helper](godot-game-production/scripts/character_contact.gd), triangle clearance checks and controls for visible and covered accessories.

Version 1.13.0 added [2D and 3D secondary motion](godot-game-production/references/secondary-motion.md) and a [Godot strand helper](godot-game-production/scripts/secondary_chain.gd) for delayed response, wind, constrained shaping and settling checks.

Version 1.12.0 added [moving foot supports](godot-game-production/references/3d/runtime-ik.md#plan-a-step-across-moving-surfaces) and an optional [Godot 4.7 foot planner](godot-game-production/scripts/foot_support.gd) for landing forecasts, local anchors, footprint checks and immediate release on lost collision.

Version 1.11.0 added [3D clip transfer](godot-game-production/references/3d/retarget.md) and an optional [Godot skeleton baker](godot-game-production/scripts/retarget.gd) for matching chains, calibrated rest axes, scaled root offsets and equipment checks after reimport.

**Version 1.10.0** adds [3D animation blending](godot-game-production/references/3d/blending.md) and an optional [upper-body filter and action timer](godot-game-production/scripts/upper_layer.gd) for Godot. It covers directional locomotion, contact checks and interruption while moving.

**Version 1.9.0** adds [character art in motion](godot-game-production/references/character-art.md) and [rendered detail checks](godot-game-production/scripts/art_check.py) for view-specific visibility, expressions, silhouette and interaction review.

**Version 1.8.0** adds [interrupted 2D locomotion at 60 Hz](godot-game-production/references/2d-transitions.md), a [persistent pose driver](godot-game-production/scripts/transition_2d.gd) and [input, joint and post-draw checks](godot-game-production/scripts/transition_check.py). The controller owns movement and accepted events.

**Version 1.7.0** adds [2D rigs and moving contacts](godot-game-production/references/2d-rigging.md) and a [two-link solver and contact anchor](godot-game-production/scripts/limb_2d.gd) for Godot 4.7. Verify the final skeleton and its interaction with actual colliders in both directions.

**Version 1.6.0** adds [smooth 2D motion at 60 Hz](godot-game-production/references/2d-smooth-motion.md) and [Godot 4.7 pose baking and cadence checks](godot-game-production/scripts/motion_2d.gd). A continuous cycle can be checked for missing poses, holds and timing. Inspect body motion and measure real-time playback separately. Preserve approved limited art and source techniques.

Version 1.5.0 added [runtime IK in motion](godot-game-production/references/3d/runtime-ik.md) and a [Godot 4.7 two-bone helper](godot-game-production/scripts/runtime_ik.gd). It covers stairs and slopes, four independent feet, a moving two-hand grip, lost support and measurement after skeletal modifiers. The skill stays local. Example art, projects and recordings are separate.

Version 1.4.0 added [practical 3D animation authoring](godot-game-production/references/3d/animation.md) and an optional [Godot clip sampler](godot-game-production/scripts/sample_animation.gd). The exercises cover support, arcs, secondary motion, loop closure and transferred channels. The sampler runs in a trusted disposable project with a freshly imported GLB.

Version 1.3.0 added [phased 3D guidance, offline landmark measurement, named Blender captures and material comparisons](godot-game-production/references/3d/inspection.md). Optional [Godot import diagnostics](godot-game-production/references/godot-checks.md#optional-editor-import) keep their own deadline and logs. New helpers operate locally. The grid opens in a browser with the adjacent JavaScript file. Run `node tests/test_grid.js` to check coordinate conventions during development.

Version 1.2.0 added [local Godot checks](godot-game-production/references/godot-checks.md) for resource moves and physics scenarios. It also adds [PNG and GLB diagnostics](godot-game-production/references/quality-tools.md), [atlas baking](godot-game-production/references/3d/surfaces.md) and [tracked and mixed vehicles](godot-game-production/references/3d/vehicles.md) to [local 3D production](godot-game-production/references/3d/production.md).

The skill follows the requested operation and any exclusions. A gameplay check that rules out export still tests gameplay. An asset review preserves the source. Use the engine commands only with trusted projects and saved copies. A completed diagnostic supplies a limited observation. The existing game evidence and release rules still apply.

`godot-game-production` is a shared skill for Kimi Work and Codex for creating, continuing, repairing, and broadly developing Godot 2D, 2.5D, and 3D games. It coordinates game intent, visual direction, mechanics, production evidence, and release decisions; it is not intended for a single isolated asset or a narrow audit.

## What the skill enforces

The workflow moves through `AUDIT -> SPECIFY -> VISUAL_PENDING -> VISUAL_APPROVED -> GODOT_FEASIBILITY -> CORE_LOOP -> PRODUCTION -> RELEASE`.

Visual references are needs-derived rather than fixed in count. The user approves
the complete slot set before image generation through the selected image provider;
the deterministic command then issues an exact batch authorization; one authorized row budgets one generated result. Before generation, read
`godot-game-production/references/image-generation.md` and the selected provider's
adapter. A late visual delta repeats the decision and authorization flow, and a
correction needs fresh authorization; unauthorized raw output cannot enter verified evidence
as an approved reference or a release result as proof. During approval,
machine JSON stays in project files. Chat shows detailed, numbered image descriptions and approval questions in the user's language.

Explicit user delegation can authorize a distinct independent reviewer to approve
visual decisions. The evidence ledger preserves the real user instruction and
reviewer role, and binds the grant to the complete visual contract chain. Without
that delegation, the normal user approval flow remains required.

After visual target approval, the agent independently chooses suitable existing
assets, procedural/native authoring, the selected image provider, or a combination
for production art. It explicitly considers image generation for textures, sprites,
decals, and other bitmap assets through the neutral adapter, generates and refines
them without per-image approval, and checks their integration in Godot. A change to
the approved visual direction reopens reference approval; routine asset production
does not.

Important: screenshots are design evidence only. They never prove mechanics. Mechanics require evidence from the target Godot build that shows the input, state change, and outcome, with filmstrip or video evidence where the skill calls for it.

The installed skill contains no showcase game or sample Godot project. The repository includes a small [test-only scene](tests/fixtures/local_3d/) for local 3D verification.

Game-design work conditionally loads three practical guides: production-code mechanic
gyms with live shared tuning and experience hypotheses, distinctive mechanic cards
with owner-aware interactions, and storyboard → checked engine blockout → final
narrative staging. Records remain in the existing Spec Kit feature; these practices
do not replace visual approval, integrated Godot evidence or human-play observations.
See [mechanic playtests](godot-game-production/references/mechanic-playtests.md),
[mechanic ideas](godot-game-production/references/mechanic-ideas.md) and
[narrative staging](godot-game-production/references/narrative-staging.md).
Adapted workflow ideas credit studioigor-skill under its
[retained MIT notice](godot-game-production/references/third-party-notices.md).

For concurrent production work, the skill conditionally loads
`references/production-operations.md` to keep one authoritative owner per mutable
game fact, define measurable conflict-aware slices, and verify their integrated
candidate. A single bounded serial slice keeps the normal lighter routing.

Visual and motion diagnostics support both dimension families: comparable frame
captures, contact/pose/event measurements, and explicit coverage gaps. Production
checks include early exported-build capture, risky mechanic combinations, continuous
audio/performance runs, and bounded cold-player sessions. Agent completion does not
establish human enjoyment, pacing, replay value or native input quality.

## Prerequisites

- A supported host (Kimi Work or Codex) with skill loading enabled.
- Git and a Godot project appropriate to the work being requested.
- [GitHub Spec Kit](https://github.com/github/spec-kit) and [Superpowers](https://github.com/obra/superpowers) installed and available to the current host.
- The separately installed [`spec-kit-superpowers-bridge`](https://github.com/StanislavSmetaninSSM/spec-kit-superpowers-bridge) workflow available to the current host. The skill requires that named workflow: Spec Kit owns durable constitution, specification, plan, tasks, and consistency; Superpowers owns execution.
- An available image-generation capability and selected provider when the visual-contract gate is reached. Use `godot-game-production/references/image-generation.md` and the provider adapter for initial and material visual re-entry.
- Python 3.10+ for bundled diagnostic and validation scripts. Frame comparison
  requires Pillow and NumPy. The PNG check uses Pillow. Motion and evidence checks use the standard library.

This repository supplies the `godot-game-production` skill only. It does not install or vendor any prerequisite.

## Installation

For a fresh install, use Codex's official skill installer. It downloads only the installable `godot-game-production` folder and refuses to overwrite an existing installation. Use the update procedure below when the skill is already installed.

### Windows (PowerShell)

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$installer = Join-Path $codexHome 'skills\.system\skill-installer\scripts\install-skill-from-github.py'
& python $installer --repo StanislavSmetaninSSM/godot-game-production-skill --path godot-game-production
if ($LASTEXITCODE -ne 0) { throw 'Codex skill installation failed.' }
```

### macOS and Linux (shell)

```sh
codex_home="${CODEX_HOME:-$HOME/.codex}"
installer="$codex_home/skills/.system/skill-installer/scripts/install-skill-from-github.py"
python3 "$installer" --repo StanislavSmetaninSSM/godot-game-production-skill --path godot-game-production
```

Restart or reload Codex after installation if its current session does not discover the skill automatically.

## Kimi Work installation and invocation

1. Clone or download this repository and copy the same `godot-game-production/`
   folder into `~/.agents/skills/godot-game-production/` without renaming it. The
   installed entry point must be
   `~/.agents/skills/godot-game-production/SKILL.md` (a
   `godot-game-production/SKILL.md` path beneath the skills root), not a nested
   repository-folder duplicate.
2. Start a new session or reload skills so Kimi Work discovers the installation.
3. Invoke `$godot-game-production` for a broad Godot production task.

Kimi Work also needs the required Spec Kit, Superpowers, and bridge workflows. For
image generation, the installed `image_generation:image_generation` capability and
its credentials are prerequisites, not vendored secrets; this repository supplies
neither the capability nor API keys. The prepared Kimi provider is the host default,
and its adapter performs preflight before any generation.

## Local 3D production in Codex

Start with [3D production](godot-game-production/references/3d/production.md) after the relevant game target is approved. A local Blender build, procedural Godot resource or repair of an existing asset needs no model provider, subscription, Kimi installation or MCP service. Keep external jobs within their own adapter rules. Visual reference generation and project acceptance are unchanged.

Choose the guide for the asset. Use [forms](godot-game-production/references/3d/forms.md) to build editable cross sections, [recovery](godot-game-production/references/3d/recovery.md) to protect existing work and [delivery](godot-game-production/references/3d/delivery.md) for fresh import and playback. The [local tool guide](godot-game-production/references/3d/tools.md) gives installed-layout commands, dependencies, output formats and limits.

For an offline example with the repository checkout, see the [courier exercise](tests/behavioral/local-3d.md). Run the following in PowerShell with actual executable paths, Python 3.10+, Pillow and NumPy. Use a new output location. For a .NET build of Godot verify that the same process can run `dotnet --list-sdks`.

```powershell
$env:BLENDER_BIN = "<absolute path to blender.exe>"
$env:GODOT_BIN = "<absolute path to godot.exe>"
$env:LOCAL_3D_OUT = "<new absolute directory outside the skill>"
python -m unittest discover -s tests -p test_local_3d_engines.py -v
```

The engine test is opt-in. Headless runs check importing and playing the sample, while `LOCAL_3D_DISPLAY=1` also requests an actual rendered Godot frame. Inspect the saved images. This synthetic example gives no game or artistic approval.

## 3D model provider installation, selection, and artifacts

The optional external 3D workflow is documented in
[`godot-game-production/references/model-generation.md`](godot-game-production/references/model-generation.md).
Its prepared Tripo adapter is
[`godot-game-production/references/model-providers/tripo.md`](godot-game-production/references/model-providers/tripo.md).
Python 3.10+ is sufficient for offline provider resolution and GLB inspection; these
operations need no additional package, API key, or network access.

Actual generation and processing through the prepared `tripo` provider additionally
require the separately installed `model3d_generation:model3d_generation` capability,
its documented native launcher/watcher prerequisites, and Tripo API access with the
required credentials. Those native prerequisites and credentials are external and
**not vendored** by this repository. The adapter preflights their availability before
submission; resolving a provider does not check credentials or paid-service
availability.

### Select a model provider

Model-provider precedence is **explicit current-user choice → persisted project choice → host default**.
The Kimi host default is `tripo`. Codex has no model-provider default and therefore
requires an explicit or persisted project choice. Run these deterministic commands
from the repository checkout; replace the project-root `.` with the actual Godot
project root when it differs:

```sh
python godot-game-production/scripts/model_provider.py resolve --runtime kimi --project-root .
python godot-game-production/scripts/model_provider.py resolve --runtime codex --project-root . --provider tripo
```

To persist a project choice, create `docs/visual-contract/model-provider.json` beneath
the Godot project root with exactly these fields:

```json
{
  "schema_version": "model-provider-selection/v1",
  "provider_id": "tripo"
}
```

An explicit `--provider <provider-id>` overrides and bypasses persisted project
selection. Unknown, ambiguous, unavailable, malformed, or unsafe selections fail
closed with no automatic fallback to another model provider or to an image provider.
Model and image registries, selection files, resolver commands, and adapter documents
remain separate.

### Native operations and retained artifacts

The prepared adapter supports the five separately authorized operations `generate`,
`texture`, `segment`, `complete`, and `decimate`. Follow the prepared adapter for
native models, flags, source/task compatibility, launcher/watcher use, and limits;
this README intentionally does not duplicate all native flags. There is no common model-generation CLI:
the selected adapter owns native invocation.

Retain the raw model from generation and each distinct processed model output without
overwriting its source. Record provider, native model, operation, upstream task and
log identities, raw/processed paths and hashes, input references, and approved target
linkage as model provenance in project asset notes. Preview outcome is independent:
an unavailable or failed preview does not invalidate a saved valid model and never
causes duplicate generation.

Before Godot import, inspect the accepted local GLB from the repository checkout:

```sh
python godot-game-production/scripts/model_artifact.py inspect --project-root "<project-root>" --model "<portable-relative.glb>"
```

The inspector checks safe local containment, GLB 2.0 structure, mesh primitives,
SHA-256, and triangle-count status. It does not prove visual quality, scale, pivot,
materials, rigging, animation, Godot import success, consuming-scene behavior, or
gameplay evidence; the existing Godot and independent-review gates remain mandatory.

A custom generator follows the neutral contract with exactly two integration
artifacts: one model-registry entry and one neutral adapter document. It does not
change image-provider configuration or portable visual approval, and a hypothetical
test provider is not added to the prepared production registry.

**Live provider testing is not part of the default validation.** The deterministic
suites use local fixtures and do not upload references, submit jobs, download
previews, or contact Tripo API. Real generation, processing, upload, watcher, preview
download, or other live/billable provider testing requires separate explicit authorization
and the native prerequisites above. Local resolution and GLB inspection
remain offline and do not establish live-provider success.

## Image provider selection and configuration

Provider precedence is **explicit current-user choice → persisted project choice → host default**.
The Kimi host default is `kimi`; the Codex host default is `codex`.
The resolver only selects and validates the adapter: it performs no generation or provider availability check.
The selected adapter performs its own preflight before generation.

To persist a project choice, create the optional
`docs/visual-contract/image-provider.json` beneath the project root. Its schema is
`image-provider-selection/v1`, with exactly `schema_version` and `provider_id` fields; the prepared provider IDs are `kimi` and `codex`.

```json
{
  "schema_version": "image-provider-selection/v1",
  "provider_id": "kimi"
}
```

Run these commands from the repository checkout to resolve the host defaults without
generating images:

```sh
python godot-game-production/scripts/image_provider.py resolve --runtime kimi --project-root .
python godot-game-production/scripts/image_provider.py resolve --runtime codex --project-root .
```

An explicit current-user choice overrides both lower-precedence sources:

```sh
python godot-game-production/scripts/image_provider.py resolve --runtime kimi --project-root . --provider codex
```

The override bypasses project configuration, including malformed persisted configuration.
For an unknown, ambiguous, or unavailable selection, no fallback occurs.
Selection and extension failures fail closed as specified in
`godot-game-production/references/image-generation.md`; adding a custom provider does
not change the portable visual-approval sequence.

## Safe updates

The commands below leave the working installation untouched until an official-installer download passes Codex's validator in a unique transaction directory under the skills root. If moving the current installation to its backup fails, the command stops before changing the target. If replacement or final validation fails, rollback prioritizes restoring the confirmed backup; the failed replacement may be discarded.

### Windows (PowerShell)

```powershell
$ErrorActionPreference = 'Stop'
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skillsRoot = Join-Path $codexHome 'skills'
$target = Join-Path $skillsRoot 'godot-game-production'
$transactionRoot = Join-Path $skillsRoot ('.godot-game-production-update-' + [guid]::NewGuid())
$stagingRoot = Join-Path $transactionRoot 'staging'
$backup = Join-Path $transactionRoot 'backup'
$installer = Join-Path $codexHome 'skills\.system\skill-installer\scripts\install-skill-from-github.py'
$validator = Join-Path $codexHome 'skills\.system\skill-creator\scripts\quick_validate.py'

New-Item -ItemType Directory -Force -Path $skillsRoot | Out-Null
if (Test-Path -LiteralPath $transactionRoot) { throw "Transaction path already exists: $transactionRoot" }
New-Item -ItemType Directory -Path $transactionRoot | Out-Null

function Write-ManualRecovery {
  Write-Warning "Manual recovery: after inspecting '$target', move '$backup' to '$target'."
}

function Restore-Backup {
  if (-not (Test-Path -LiteralPath $backup)) { return }
  if (Test-Path -LiteralPath $target) {
    try {
      Remove-Item -Recurse -Force -LiteralPath $target
    } catch {
      Write-Warning "Rollback could not remove failed replacement '$target': $($_.Exception.Message)"
      Write-ManualRecovery
      return
    }
  }
  try {
    Move-Item -LiteralPath $backup -Destination $target
  } catch {
    Write-Warning "Rollback could not restore backup '$backup': $($_.Exception.Message)"
    Write-ManualRecovery
  }
}

try {
  & python $installer --repo StanislavSmetaninSSM/godot-game-production-skill --path godot-game-production --dest $stagingRoot
  if ($LASTEXITCODE -ne 0) { throw 'Staged Codex installer download failed.' }
  & python $validator (Join-Path $stagingRoot 'godot-game-production')
  if ($LASTEXITCODE -ne 0) { throw 'Staged skill failed Codex validation.' }

  if (Test-Path -LiteralPath $target) {
    Move-Item -LiteralPath $target -Destination $backup
  }

  Move-Item -LiteralPath (Join-Path $stagingRoot 'godot-game-production') -Destination $target
  & python $validator $target
  if ($LASTEXITCODE -ne 0) { throw 'Replacement skill failed final Codex validation.' }

  if (Test-Path -LiteralPath $backup) {
    Write-Host "Update succeeded. Previous version retained at $backup."
  } else {
    Write-Host "Update succeeded. Transaction directory retained at $transactionRoot."
  }
} catch {
  Restore-Backup
  throw
}
```

### macOS and Linux (shell)

```sh
set -u
codex_home="${CODEX_HOME:-$HOME/.codex}"
skills_root="$codex_home/skills"
target="$skills_root/godot-game-production"
installer="$codex_home/skills/.system/skill-installer/scripts/install-skill-from-github.py"
validator="$codex_home/skills/.system/skill-creator/scripts/quick_validate.py"

mkdir -p "$skills_root"
mkdir_status=$?
if [ "$mkdir_status" -ne 0 ]; then exit "$mkdir_status"; fi
transaction_root="$(mktemp -d "$skills_root/.godot-game-production-update.XXXXXX")"
transaction_status=$?
if [ "$transaction_status" -ne 0 ]; then exit "$transaction_status"; fi
staging_root="$transaction_root/staging"
backup="$transaction_root/backup"

manual_recovery() {
  printf >&2 'Manual recovery: after inspecting "%s", move "%s" to "%s".\n' "$target" "$backup" "$target"
}

restore_backup() {
  if [ -e "$backup" ] || [ -d "$backup" ]; then
    if [ -e "$target" ]; then
      rm -rf "$target"
      removal_status=$?
      if [ "$removal_status" -ne 0 ] || [ -e "$target" ]; then
        printf >&2 'Rollback could not remove failed replacement "%s"; backup remains at "%s".\n' "$target" "$backup"
        manual_recovery
        return
      fi
    fi
    mv "$backup" "$target"
    restore_status=$?
    if [ "$restore_status" -ne 0 ]; then
      printf >&2 'Rollback could not restore backup "%s"; backup remains at "%s".\n' "$backup" "$backup"
      manual_recovery
    fi
  fi
}

on_exit() {
  status=$?
  trap - EXIT HUP INT TERM
  if [ "$status" -ne 0 ]; then restore_backup; fi
  exit "$status"
}

on_signal() {
  trap - HUP INT TERM
  exit "$1"
}

trap 'on_exit' EXIT
trap 'on_signal 129' HUP
trap 'on_signal 130' INT
trap 'on_signal 143' TERM

python3 "$installer" --repo StanislavSmetaninSSM/godot-game-production-skill --path godot-game-production --dest "$staging_root"
installer_status=$?
if [ "$installer_status" -ne 0 ]; then exit "$installer_status"; fi
python3 "$validator" "$staging_root/godot-game-production"
staged_validation_status=$?
if [ "$staged_validation_status" -ne 0 ]; then exit "$staged_validation_status"; fi
if [ -e "$target" ]; then
  mv "$target" "$backup"
  backup_status=$?
  if [ "$backup_status" -ne 0 ]; then exit "$backup_status"; fi
fi
mv "$staging_root/godot-game-production" "$target"
replacement_status=$?
if [ "$replacement_status" -ne 0 ]; then exit "$replacement_status"; fi
python3 "$validator" "$target"
final_validation_status=$?
if [ "$final_validation_status" -ne 0 ]; then exit "$final_validation_status"; fi

if [ -e "$backup" ] || [ -d "$backup" ]; then
  printf 'Update succeeded. Previous version retained at %s.\n' "$backup"
else
  printf 'Update succeeded. Transaction directory retained at %s.\n' "$transaction_root"
fi
trap - EXIT HUP INT TERM
exit 0
```

## Manual installation

1. Clone or download this repository.
2. Locate Codex's skills directory: `${CODEX_HOME}/skills` when `CODEX_HOME` is set, otherwise `~/.codex/skills`.
3. Copy this repository's `godot-game-production` directory into that skills directory without renaming it.
4. Restart or reload Codex.

The installed path must be `.../skills/godot-game-production/SKILL.md`.

## Invocation

Ask Codex to use `$godot-game-production` for a broad Godot game task, or describe a qualifying Godot 2D, 2.5D, or 3D production task and let Codex select the skill. The skill must use its required workflows before it changes creative behavior or implementation.

## Update and removal

Use the safe update procedure above to replace the installed copy with the latest repository version.

To remove it, delete only the installed `godot-game-production` directory from Codex's skills directory, then restart or reload Codex. Do not delete the repository clone unless you also intend to remove your local source checkout.

## Validation

From a checkout of this repository, run:

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
& python (Join-Path $codexHome 'skills\.system\skill-creator\scripts\quick_validate.py') godot-game-production
```

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" godot-game-production
```

The expected result is `Skill is valid!`. This validates the skill's basic structure and metadata; it does not demonstrate a Godot game's mechanics or release readiness.

Run both executable suites from the repository root (Pillow and NumPy are required
for the frame-comparison tests). On Windows, use `python` in place of `python3`:

```sh
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s godot-game-production/tests -v
```

The diagnostic command contracts and limits are documented in
[`quality-tools.md`](godot-game-production/references/quality-tools.md). The optional
delegation extension to `evidence-run/v2` requires the updated validator; existing
ledgers without that extension retain their original behavior.

## License

This project is released under the [Unlicense](LICENSE).

### Adapter kind and installed layout

Runtime guide commands run from the installed skill directory containing `SKILL.md`,
so their scripts are `scripts/image_provider.py`, `scripts/model_provider.py` and
`scripts/model_artifact.py`. The repository-root examples above deliberately include
the `godot-game-production/` prefix. Resolve absolute script paths from the loaded
skill when running from elsewhere, and keep the game project root explicit.

A custom model adapter begins with `<!-- provider-kind: model -->` on its first line.
Prepared image adapters declare `<!-- provider-kind: image -->`; legacy unmarked image
adapters remain supported. Conflicting, malformed or repeated declarations fail
closed. The marker belongs to the existing adapter document: a custom provider still
requires exactly its registry entry and adapter document, at any safe relative path.

The GLB inspector verifies bounded container/storage and supported byte-backed
triangle accounting. Unsupported external, sparse or compressed geometry yields
`triangle_count=null` / `unavailable`, never a fabricated budget claim. It is not a
full glTF validator and does not replace Godot import or runtime evidence. Original
non-GLB processing sources are preserved and hashed separately from converted GLB.
