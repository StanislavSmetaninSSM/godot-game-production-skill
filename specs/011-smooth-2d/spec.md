# 011 · Smooth 2D motion at 60 Hz

The user reported sparse, jerky platformer animation and explicitly requested autonomous delivery of 60-frame animation in 2D games. Prior conversation identified the personal godot-game-production skill and a same-speed comparison. This scope follows those instructions. The earlier game is not in the available workspace. No unresolved material choices.

## Goals and boundaries

- FR01 / US1. Teach smooth 2D animation at 60 pose updates per second in the local skill. Provide a reusable means of obtaining real in-between drawings and checking them in Godot. A one-second action has 60 samples, shorter actions retain their gameplay duration.
- FR02 / US1. Preserve approved limited art, exact frame-by-frame generation contracts, authorizations, providers, physics, event ownership, 3D and release requirements. No external service, publishing, purchases or edits to existing games.
- FR03 / US2. Create an original animated 2D character. Demonstrate the same motion at sparse and full cadence at equal travel, then show representative platformer movement including acceleration, jump, landing and stop.
- FR04 / US2. Check actual consumed pose changes, holds, timing, ordering, contacts, loop seams and action boundaries. Flag missing or duplicate movement evidence. Distinguish faithful playback of sparse art from smooth motion.
- FR05 / US3. Provide local verified installation, recoverable baseline, reusable package, playable demonstration, source, measurements and 60 fps video.

## Acceptance

- SC01. A clean-reader exercise identifies both the practical production route and how to detect false 60 fps claims. Limited styles and pre-existing approvals remain intact.
- SC02. In real Godot playback a one-second walking cycle contains 60 different visible pose drawings. A 0.4 s run contains 24. Every required moving tick at 60 Hz advances the expected pose, including wrap. The sparse control fails that same check. Test corrupted or missing samples too.
- SC03. Inspect normal-speed sequences, phase strips, contact and transition records. Preserve authored travel, avoid unintended sliding, jitter, duplicate endpoints or resets. Report the actual observation scope separately from graphics throughput.
- SC04. Reimport and replay the isolated example, verify the encoded movie and packages, run regressions, have an independent reviewer inspect the full change, resolve confirmed findings and check installed bytes.
