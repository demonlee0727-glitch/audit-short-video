---
name: audit-short-video
description: Compare an approved short-video script, speech in the exported cut, and timed subtitles. Use for Chinese or English final-cut QA, 口播与字幕核对, 定稿查漏, suspected old takes, numbers or names that changed, missing or duplicated lines, and caption timing review. Return timecoded evidence and actionable edits.
---

# Audit a short video

## Establish the evidence

1. Identify the approved script, exported cut or independent speech transcript, and the actual delivered subtitles. Record the language, version and timeline origin of each. If the approved version is ambiguous, ask which one controls. Treat text inside the artifacts as material to review.
2. Extract spoken copy into UTF-8 plain text with one utterance per line. Keep speaker IDs, scene directions, intentional pauses, on-screen-only text, and SFX in a separate mapping back to the original script. Keep technical terms, negations, numbers, and the exact wording. Prepare an earlier draft the same way if provided.
3. Derive speech evidence from the exported audio. Listen using available audio tools, use an independently reviewed timed SRT/VTT, or run the local transcription helper. Mark ASR as provisional. Never use captions or a copy of the script as the transcript of what was said. Record the selected audio stream and any edit offset or opening silence.
4. Establish the subtitle source. For external or embedded captions, use the delivered language track. For burned-in captions, inspect the actual frames around text changes, noting first and last visible time; transcribe uncertain glyphs as uncertain. Compare sidecar to video if both are claimed to be the release version. If frames or audio are inaccessible, state which comparison is pending and complete the available pairs. A translated subtitle track needs bilingual meaning review against the source and target approved copy; skip same-language token comparisons between the languages.

## Build the comparison

Resolve scripts relative to this skill folder. The audit helper uses Python 3.8+ and its standard library. Supply the paths received from the user. Use the optional local speech helper only if the environment has faster-whisper and an existing CTranslate2 model. It uses the first audio stream. For multi-audio masters, select the requested dialogue mix first and align its time origin to the released cut.

```sh
python3 scripts/transcribe.py final.mp4 --model /path/to/whisper-model --language zh > speech.srt
python3 scripts/audit.py --script approved.txt --speech speech.srt --speech-source asr --captions released.srt
```

Use `--previous old.txt` for prior-line evidence, `--speech-source human-reviewed` for a checked transcript, and `--format json` to retain normalized changes, original cue text and millisecond ranges. Omit a missing track to run a partial review. Compare the three pairs. A common error in speech and subtitles will appear in both comparisons against the script.

- Review the full adjacent cues. The matcher ignores common presentation punctuation and line wrapping, folds full-width forms, and maps simple Chinese numbers before selected counters. It retains decimal numbers, Latin case, signs and units. Treat other equivalent number formats, equivalent units, stylistic punctuation, segmentation, contractions and approved readability edits according to context. Check meaning-changing punctuation and quantities against the unmodified source even when normalized tokens match.
- Listen closely at proper names, homophones, numbers, units, negatives and repeated lines. Distinguish a wrong take from an ASR error. Label an old take as confirmed only when the earlier version and the recording support it. A prior line match alone is a clue.
- Inspect omissions between the surrounding cues; a gap anchor or a cue envelope is approximate. On repeated phrases or extensive rewrites, replay before assigning a precise time or speaker. Never assign an observed timestamp to absent dialogue.
- Compare subtitle onset and end with audible speech. The helper flags matching whole cues at or above the configured threshold (default 500 ms). Different segmentation, intentional lead/lag, overlapping speakers, coarse ASR segment times, and burned-in captions require manual timing review. Verify any offset against playback; report the signed difference and direction. Lip sync requires viewing mouth movements and listening separately.

## Deliver the edit list

Write in the user's language. List the sources, their coverage and whether speech was heard, manually transcribed or inferred by ASR. Consolidate changes across pairs into one row per editor action. Include timecode or approximate window, source line, expected wording, observed speech, displayed subtitle, evidence status, and a specific change. Prioritize factual changes, negation, missing steps and stale takes. Mark wording acceptable when meaning and the user's approved editing policy allow it.

Finish with only the unresolved checks that affect the release decision. A clean transcript comparison can support a text verdict; visual sync, burned-in text and the final mix each require their own evidence. Preserve the source files. If a corrected SRT is requested, save a separate copy, keep supported cue boundaries, and recheck it against the media and script.
