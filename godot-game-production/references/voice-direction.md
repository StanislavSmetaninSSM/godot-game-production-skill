# Directing character voices

Use this before [binding speech to the face](speech-animation.md). Voice acting and synchronization need separate decisions. A neutral system voice is useful for testing the timing pipeline. Leave acting acceptance open until the final dialogue passes a listening review.

## Direct an exchange

1. Write the words, pronunciation of names, stress, ё, numbers and allowed variants separately from performance notes. Ask what the speaker has just noticed, who is listening, what response they want and what changes before the line ends. Describe one playable action per beat. Give the listener a reason to speak next.
2. Establish an identity reference for each role. Record the vocal register, diction, age impression, relationship, distance and acoustic space that must survive emotional shifts. Cast at the same perceived level in dialogue order. Compare the most excited call to the quietest answer. A remembered role name or saved voice ID cannot guarantee audible continuity.
3. Use a recording the user can use or an authorized synthesis workflow. Follow that provider's saving, privacy, consent, casting, retry and export rules. Keep credentials and private voice identifiers out of public packages. Save originals and provenance outside the runtime project. Never require a specific vendor or subscription.
4. Split by speaker if necessary. Let each actor respond to what just happened. Keep enough lead-in, breaths and trailing silence to edit around the complete thought. Direct the intended rhythm and leave room for variation. Avoid padding words to hit an arbitrary duration. A single loudness or pitch change across all lines does little to distinguish intent.
5. Prepare a quiet, dry dialogue pass with no music. Audition the difficult exchange before animating or adding spatial effects. Choose compatible performances first. In a repair, compare the changed words with the preceding and following lines at matched listening level. Recheck sibilants, doubled syllables, pitch drift, abrupt cuts and different apparent speakers after any processing.

## Example in Russian

A keeper notices a firefly. Her mechanical friend recognizes its flashes. They briefly consider catching it and then let it go.

| Spoken line | Direction | Listen for |
| --- | --- | --- |
| Лот, смотри! У меня на ладони огонёк! | Call to a friend, then lower the voice to protect the discovery | A legible name, a breath and a shift in intimacy |
| Мира! Он мигает, как мой маяк! | Recognize a familiar pattern with sudden pride | Clear Ми́ра and a recognizable voice at higher volume |
| Может, попробуем его поймать? | Share a mischievous idea, leave room for a reply | The whisper still carries «поймать» |
| Подожди, я ему посвечу! | Gently interrupt the idea, take a breath, offer help | A change of purpose within one line |
| Пусть летит! | Change your mind and release it | Softness with a clear last т |
| Счастливого пути! | Let the goodbye follow the departing light | The same speaker as before, a natural release on пути́ |

Use neutral transcript text. Put acting notes only in the provider's direction fields. Listen for Russian unstressed vowels, consonant clusters at word joins, misplaced stress on names, breath and final syllables. A stress mark in a prompt needs an audible check.

## An independent listening pass

- Give a second listener the dry exchange without the picture, intended emotions or role labels where possible. Ask them to transcribe it, identify how many speakers they hear, describe the relationship, pick the emotional turning point and name anything ambiguous. Blind review requires actual playback. If unavailable, record the gap.
- Compare their report with the script. Flag extra words, a new apparent actor, a name that sounds different, wrong stress, missing endings, an inaudible whisper, distant room sound or an unexplained jump in level. Mark the exact phrase and cause. Distinguish excited projection from a change of identity. If identity is doubtful, review adjacent lines side by side. Keep the take provisional if the doubt remains.
- Check the first and last audible portions of each line against the dry source and listen through the full mix. For a clean speech-only demo compare roughly the first and last 160 ms of active speech separately, allowing for codec delay. Inspect low-level endings manually. Correlation against a full sentence can hide a chopped syllable, an extra word or a flat delivery. Prove the check with a cut-off copy.
- Preserve all complete words in the audience version. Put gameplay cancellation tests behind an explicit mode with separate audio, footage and logs. Return to the unchanged line if the next camera shot is early. Move the shot, extend the hold or recast the delivery within the approved script.
- After changing a take, update every affected PCM fingerprint, format field, cue, pause, reaction and transition. Rebuild both passes. Audit the game bus, rendered mouth and final encoded audio, including quiet speech after loud lines. Record the two decisions separately as performance and technical synchronization. Name the remaining limitation without claiming that a timing score proves natural acting.
