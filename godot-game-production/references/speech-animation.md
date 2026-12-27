# Speech, expression and interruption

Start with [voice direction](voice-direction.md) for casting and emotional delivery. Use this with [facial geometry](face-quality.md), [staging](narrative-staging.md) and [motion quality](motion-quality.md). It covers prerecorded lines, including Russian. Live microphone recognition, phoneme extraction, speaker licensing and physically measured display-to-speaker latency are separate work.

## Keep the audience take intact

Default playback and the main shareable clip must preserve every intended word, including the final consonant. Put forced stops behind an explicit test option and give the resulting clip a different filename and label. Only cut a line in the main take if the approved story calls for it. Preserve natural silence at both ends. Check the first and last voiced segments against the dry take, including soft consonants, on the bus and again after encoding. Use the same scene and assets for both runs. Test that a deliberately truncated take fails the complete-dialogue check. Keep a frozen list of reviewed accents outside the runtime timeline so losing a cue cannot silently change the expected result.

## Record the performance first

1. Make a readable beat sheet with the speaker, listener, object of attention, gesture, intended emotion before and after each line, words that must land, and what cancels the line. Include an interruption during a voiced sound, a silent hold, then a fresh line for **each** actor. Preserve an uncut take for the cancellation test.
2. Use a licensed recording or an available speech voice. Retain the final dry audio and transcript, speaker, language, sample rate, channels, speed, pitch and trimming. Keep a portable PCM WAV for the reference test. Validate those format fields on import. A change in rate can preserve the same bytes while changing every time. Recheck after conversion, trimming, edits or revoicing.
3. Check actual timing marks returned by the voice or aligner. If unavailable, audition the take in small sections and mark audible closures, stressed vowels, frication and silence using the waveform. Listen at normal speed again. The text is a hint. Evenly spacing letters, copying English viseme numbers or deriving jaw opening from volume misses silent closures and reduced vowels. In Russian listen for unstressed reductions, softened consonants, voicing changes and adjacent vowels. Keep ё and stress information in the source.
4. Author ordered [millisecond, shape] anchors from the first decoded sample, including leading silence. A mark identifies an intended pose peak or hold boundary. Repeat a shape at both ends of a long hold. Include rest at zero, a rest in each pause and a final rest before the audio ends. Store any planned lead relative to a separate sound landmark. Never silently widen tolerances to match a render.

## Choose visible contrasts

| Key | Russian starting point | Read on the face |
| --- | --- | --- |
| rest | air or pause | return control to the current expression |
| M | м, б, п | both lips meet, no teeth or open jaw |
| F | ф, в | lower lip meets upper teeth |
| A, E, I | а, э, и | open, then progressively wider with less jaw |
| O, U | о, у | round, then narrower and more protruded |
| S, SH | с, з, ц vs ш, ж, ч, щ | narrow teeth, then more rounding |
| L, K | л, н, д, т vs к, г, х | raised tongue vs a less visible back closure |

This is a reduced visual palette. Choose by sound, speaker and design. A display face can encode these contrasts as aperture, width and an inner stroke. Test each at gameplay size. Merge forms that genuinely look identical. Keep bilabials, contrasting rounded and spread vowels, and rest distinct. Look for abrupt single-frame excursions on dense clusters. Anticipate the next syllable only when the previous target still reads.

## Bind and play in Godot 4

Copy [speech_track.gd](../scripts/speech_track.gd) into the project. Create one instance per active utterance. It owns speech weights only. A sidecar should store a **previously authored** SHA-256 over the decoded PCM bytes, not the WAV container. Compute it once at authoring with `Track.digest(wav.data)`. Check it again at playback against the stored value. Do not recompute the expected value from the candidate file.

```gdscript
const Track = preload("res://speech_track.gd")
var mouth = Track.new()

func bind_line(wav: AudioStreamWAV, sheet: Dictionary) -> bool:
    if wav.format != AudioStreamWAV.FORMAT_16_BITS or wav.stereo != sheet.stereo or wav.mix_rate != sheet.rate:
        mouth = Track.new()
        return false
    return mouth.bind_audio(sheet.cues, sheet.sha, wav.data, wav.get_length())
```

Illustrative anchors for a short ма-му exercise, in milliseconds. Replace them with measured timings.

```json
[[0,"rest"],[85,"M"],[155,"A"],[249,"M"],[326,"U"],[435,"rest"]]
```

- Start sound only after the scene, audio device and start epoch are ready. No scheduling during shader warm-up. For a short line use a common monotonic clock with the estimated delay to the next mix and output latency. For long streams sample playback position plus time since mix minus output latency. Clamp small backward jumps within the same take, reset on seek or replacement, handle pause and playback speed explicitly. See [Godot audio synchronization](https://docs.godotengine.org/en/stable/tutorials/audio/sync_with_audio.html). A frame index alone is valid only for an offline timeline or a deadline-driven presentation that also schedules sound against those deadlines.
- Call `mouth.sample(local_seconds)` with fractional time. The helper holds distant anchors, eases through up to 110 ms between poses and returns normalized jaw, seal, rounding, width, teeth, tongue and active channels. The amplitude already includes interpolation to rest. A useful aperture is `(jaw * max_gap + (1.0 - active) * emotional_gap) * (1.0 - seal)`. Preserve corner attitude while closed. Never leave a second smile, upper seam, teeth or tongue floating across the opening. Mask eyelids and pupils independently. Parent face features to the moving head. Check head turns for an exposed far eye, floating screen, texture seams and lost neck contact.
- In 2D use an unmarked face layer and one replaceable contour with clipped iris, lids and oral cavity. Articulate head, torso, shoulders, forearms, clothing and feet independently. In 3D use bones, shapes or a surface-bound display with real occlusion and local dimensions. Verify width and opening after all expression and material overrides. Aim eyes at the moving object, then involve head and shoulders. Give the listener a reaction. Check a smiling blink, held pause, gesture, and speech while moving.
- Cancel the sound owner and its queued events for this utterance. Stop or fade the player, account for already buffered samples and call `mouth.cancel(local_seconds)` at the visible cut. Advance a separate local release clock from that same time even when the player returns zero. Sample `source_seconds_at_cut + wall_seconds_since_cut`. For a 1.25× voice this keeps the release at 90 ms. Multiplying the elapsed release by 1.25 would shorten it to 72 ms. The held pose decays over 90 ms. Keep gaze, blink and emotion running. Discard stale callbacks by line ID. On restart use a new instance or a successful bind. A new bind clears old state, even on failure. Check the actual bus for speech leakage. A pretrimmed video cannot prove cancellation.

## Prove it

- Log visible gap, width, landmark position, blink, gaze and expression **after** combining controls. Align recorded bus samples to the original PCM independently of the cue reader. Record mix rate, dropped blocks, sample counts, draw timestamps and latency estimate. Hold out a set of sound landmarks for comparison. Inspect rendered mouth pixels as well as channels. A timestamp echoed from the cue file proves nothing about the face.
- Declare sample count, target poses, threshold and time offset before comparison. At 60 Hz a starting tolerance for selected clear accents is two frames (33.33 ms), including frame quantization. Report the worst absolute offset and failed count per voice. Look for a closed M, broader A, narrow U, sustained rests, a live mid-vowel stop, no future mouth poses or audio tail after the release budget, and a clean restart. Reject empty or missing evidence. Deliberately shift the recorded mouth by six frames and remove one required event. Both controls should fail.
- Watch the final mux at 1×. Scrub the two frames on either side of closures, gestures, blinks, cuts and joins. Check front, oblique and profile where supported. Verify the final encoded audio separately for trimming and delay. Capture is a separate pass from real-time pacing. Match pose traces across passes. State whether timing comes from a bus estimate, an encoded file or a physical capture. Test another voice, rate and rig mapping before claiming transfer.
