"""Create independent speech evidence from a local final cut using faster-whisper."""
import argparse
import sys
from pathlib import Path

from tracks import stamp


def transcribe(media, folder, language):
    from faster_whisper import WhisperModel
    model = WhisperModel(str(folder), device="cpu", compute_type="int8", local_files_only=True)
    segments, _ = model.transcribe(str(media), language=language, vad_filter=False,
                                   condition_on_previous_text=False)
    cues = []
    for s in segments:
        text = s.text.strip()
        if text:
            start, end = round(s.start * 1000), round(s.end * 1000)
            if end > start:
                cues.append(f"{len(cues) + 1}\n{stamp(start).replace('.', ',')} --> "
                            f"{stamp(end).replace('.', ',')}\n{text}\n")
    if not cues:
        raise ValueError("No speech segments detected. Check the audio track or supply a reviewed transcript.")
    return "\n".join(cues) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("media", type=Path, help="video/audio file with the intended dialogue as its first audio stream")
    p.add_argument("--model", required=True, type=Path, help="existing local CTranslate2 Whisper model directory")
    p.add_argument("--language", help="spoken language code, e.g. zh or en; omit to detect")
    args = p.parse_args()
    if not args.media.is_file() or not args.model.is_dir():
        p.error("provide a readable media file and an existing local model directory")
    try:
        output = transcribe(args.media, args.model, args.language)
    except ImportError:
        p.exit(2, "Local ASR requires faster-whisper. Install it in the active Python environment or supply a timed transcript.\n")
    except (OSError, ValueError, RuntimeError) as exc:
        p.exit(2, f"Transcription failed: {exc}\n")
    sys.stdout.write(output)


if __name__ == "__main__":
    main()
