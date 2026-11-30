# Short Video Script, Speech and Caption Audit

[简体中文](README.md) · [Example report](examples/answer-card/report.md) · [Skill instructions](skills/audit-short-video/SKILL.md)

Find which track an editor should change after a script revision. Compare the approved script to recorded speech, the script to delivered captions, and recorded speech to captions. The last comparison alone can miss a stale line repeated in both tracks.

## What an editor gets

The fictional 12-second [answer-card example](examples/answer-card) contains an earlier opening take, a spoken “five” where the script says “three,” an omitted instruction and a caption 800 ms late. The full report includes the original wording, cue ranges, and approximate anchors for omissions. The checked-in speech file is a simulated timed transcript.

## Installation

With Node.js and npm installed, run the following command and select a supported agent.

```sh
npx skills add demonlee0727-glitch/audit-short-video --skill audit-short-video
```

For a manual project installation in Codex, copy [the complete skill folder](skills/audit-short-video) into `.agents/skills/` in your project.

> Use $audit-short-video to compare my approved script, exported video and delivered captions. Flag changed numbers and names, old takes, and missing lines. Give the expected and observed wording, timecode, evidence quality, and the track to fix.

## Try the fixture

From the repository root with Python 3.8+:

```sh
python3 skills/audit-short-video/scripts/audit.py \
  --script examples/answer-card/approved.txt \
  --previous examples/answer-card/previous.txt \
  --speech examples/answer-card/speech.srt --speech-source simulated \
  --captions examples/answer-card/captions.srt
```

Add `--format json` for machine-readable findings. Plain-text scripts use one spoken utterance per line. Keep stage directions and screen-only copy in a separate reference. Transcripts and captions accept UTF-8 SRT or WebVTT. You can supply just one timed track for a partial check. An earlier draft is optional.

## Use a final cut

Use an independent timed transcript from the released audio, or install [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and supply a local CTranslate2 Whisper model. The transcription helper reads the first audio stream on CPU. Select the intended mix and verify the edit's timeline origin for multi-track media.

```sh
python3 -m pip install faster-whisper
python3 skills/audit-short-video/scripts/transcribe.py final.mp4 \
  --model /path/to/local-ctranslate2-model --language en > speech.srt
python3 skills/audit-short-video/scripts/audit.py \
  --script final.txt --speech speech.srt --speech-source asr --captions released.vtt
```

Use `--speech-source human-reviewed` for a transcript checked by ear. Burned-in subtitles require frame inspection. Translated captions need bilingual meaning review. Automated timing checks compare only identically segmented matching cues. Adjust the default 500 ms threshold with `--timing-ms`. Listen back for names, numbers, repeated dialogue or possible ASR errors. Gap anchors cover nearby cues; word-level timing and lip sync require separate review.
