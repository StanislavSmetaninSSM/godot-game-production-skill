# Review a model in context

Use for a local 3D asset within approved scope. Keep every applicable reference, budget and approval gate. The commands below run from the installed skill directory. They do not authorize work.

For colour overlays, multiple landmarks, an orbit sweep, lighting challenges and restoring protected sources, use [artistic revision checks](../art-review.md).

## Choose work before opening guides

Read the full request, including exclusions after lists, in the user's language. Note the requested verb per object and any later explicit revision. “Воссоздай диораму робота с лейкой и ростком. Риг, анимация и экспорт не нужны” calls for a distinct editable robot, prop and plant. Keep their contacts and composition together. “Keep the parts separate” describes new objects. Splitting an existing imported mesh is a repair request. Excluding a robot leaves the remaining subjects. “Export the existing diorama” calls for delivery alone. Review permits observations only. If the subject is unclear resolve it first.

The agent interprets intent. For complex briefs an optional local index reads short headings first. Give it only the requested operations. Use build with --reference for reconstruction, add --export only for a requested delivery. Other actions are review, repair and export. Inspect the offered phases, then read just the current one. Example for the approved diorama:

```text
python scripts/workflow_3d.py preview build --subjects robot prop plant --reference
python scripts/workflow_3d.py read build --subjects robot prop plant --reference --phase design > DESIGN.json
python scripts/workflow_3d.py read build --subjects robot prop plant --reference --phase model --retained DESIGN.json --budget 32000 > MODEL.json
```

Use fresh UTF-8 paths. Keep the same scope, apply the actual delivered text, carry the latest combined receipts only while that text remains available. Missing documents require another read with sufficient character budget before dependent work. An incomplete read blocks switching phases with those receipts. Changed documents in the current phase are read again. For stale documents from another phase, refresh the indicated phase or start fresh. Discard receipts after a revised brief, an agent handoff or lost context. A single clear task can follow existing links directly. Continue relevant game checks and conditional guides, including [3D animation](animation.md) for motion when requested. Preview and reads are advisory.

## Before multiplication

For each input distinguish exact identity, broad style and original design. Identify which source controls each and label guesses about hidden sides. Choose one immediately recognizable relationship and one feature that must survive repair. Compare alternatives under the same framing when they would change a costly decision. Preserve deliberate exaggeration.

Make one difficult junction close to finished **in the assembly** before repeating it. For a gardener, resolve the gripper around the handle, clearance around the nozzle, and the droplet's path to a leaf. Keep the mounting pivot and visible contact. Check a clean frame at actual display size, an oblique angle that reveals gaps, and a neutral view. Correct the common cause before repeating. Inspect all repeats, particularly the last, nearest and mirrored ones. One successful sample covers that sample alone.

## Register and measure

For close matches, open [the local viewer](../../scripts/anchors.html) alongside anchor_math.js. Load reference and actual render locally. Start with clean frames. Match crop, aspect, pose, projection, horizon and orientation. Preserve the original framing. Mark edges, contacts, negative space and a near/far pair. Grid positions are fractions from top left. The signed change is render minus reference in percentage points and render pixels, right and down positive. If a feature moves from 30% to 34% height on a 900 px render it is 36 px lower. Compare like aspects. Manual clicks are estimates. Recheck clean images at delivery size. For calibrated mask checks use [the existing registered comparison](tools.md).

Repeated shifts across the frame suggest camera aim or crop. Opposing near and far drift calls for a camera-distance check while keeping subject size fixed. A single bad anchor suggests a part, pose or attachment. Check foreshortening before editing geometry. Change one cause and recheck both affected and protected features at the original cameras. Compare against the strongest earlier version.

## Independent artistic check

Give an independent reader the original intent, constraints and unlabeled comparable images without a preferred verdict. Ask what draws attention first and which visible relationships carry identity. Inspect the angle most likely to disprove success, competing highlights and lost depth. Hide overlays first. A small grayscale view can locate merged values. A grazing view reveals floating trim and texture seams. Compare exposure and clipping before editing color. Check a moving camera in the target renderer for unstable surfaces if movement is promised.

For faces separate silhouette, feature spacing, gaze, hand contacts and expression. For spaces check the first turn, oblique approach and nearest permitted view. Keep artistic findings separate from technical measurements. Record the observed issue, relevant camera, bounded change, protected region and remaining uncertainty. Reopen affected checks. If local edits stall, reassess the underlying form or method. Existing review and acceptance authority stays unchanged.

## Save, isolate and inspect

Use trusted sources only. Run commands from the skill folder with absolute asset and output paths. Use one fresh folder per invocation. Keep full-scene checks in [tools](tools.md) and [delivery](delivery.md). Verify that each promised datablock is present in a fresh process. --expect-object checks the active scene. --expect-collection and --expect-material check the file inventory. An unused material can still be present. Check face assignments, external dependencies and the actual reopened view separately.

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_audit.py -- MASTER.blend A --expect-collection Props --expect-material Enamel --expect-object Body --only Body --only Handle --appearance --views front quarter --center 0 0 1 --span 4 --size 512
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_audit.py -- DELIVERY.glb B --only Body --only Handle --appearance --views front quarter --center 0 0 1 --span 4 --size 512
python scripts/material_delta.py MASTER.blend A DELIVERY.glb B RESULTS --view quarter
```

--only isolates unique visible mesh names for the render only. Resolve conflicting names from linked libraries and hidden collections before capturing. Repeat it for all requested parts. Avoid instances and include any geometry needed to explain contact. A renamed or missing part requires a new explicit mapping. Never widen scope silently. The adjacent inventory stays complete. Without --only the render covers the scene. --appearance keeps materials and uses an orthographic diagnostic camera, CPU Cycles, a fixed sun, neutral world, Standard view with sRGB output and transparent background. Keep external color profiles, unusual shader effects and render drivers under manual review. Without it the original neutral override remains. Check the first frame and an independently chosen weak view. Run the comparison for each view in a new folder.

Examine both original images first. Compare only like revisions and cameras, verify that intended parts actually contribute pixels and that external textures are identical or explicitly under test. Compare the full scene separately. The difference image maps maximum channel change to brightness. The mean, peak and share above 0.02 use the union of foreground pixels in linear premultiplied RGBA after decoding the Standard PNGs. Tiny antialiasing, denoising, shader or triangulation differences need interpretation. An empty foreground is invalid. A zero exit means a report was produced. Manually judge material character, reflections and the exported result in Godot. Archive both audits beside source hashes and note what reopened.

## Local delivery and context history

```text
python scripts/workflow_3d.py copy DELIVERY.glb NEW.glb --sha256 SENDER_DIGEST --trace RUN.jsonl
python scripts/workflow_3d.py record review NEW.glb REPORT.json --trace RUN.jsonl
```

For local transfers use an existing destination directory supporting hard links and a fresh filename. The optional sender digest checks identity. Source, staging and published bytes are verified. Default maximum 256 MiB, override with --limit-mib. Do not inline a large binary. On an interrupted operation, unexpectedly large response or a failed check after publication inspect existing files and live state before any retry. Prefer a compact report, named region or smaller capture. The tool does not operate a remote server.

Without --trace no log is produced. Where useful, pass a dedicated external log to preview, read or copy. Keep it private per run, separate from inputs and outputs. Successful context entries show the requested action and phase. Reads include retained document digests and pending counts. Transfer entries show the local outcome. Record entries are manual attestations with file digests, never proof that a guide was applied, a review was independent or a game was accepted. Status ok refers to the invocation. Check the pending count or attested decision separately. Preserve the existing evidence ledger.
