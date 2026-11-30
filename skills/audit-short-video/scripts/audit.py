"""Produce an evidence-first review of a short final cut, transcript and captions."""
import argparse
import json
import sys
from difflib import SequenceMatcher
from pathlib import Path

from tracks import Track, load_script, load_subtitles, stamp


def compare(left, right, previous_lines, timing_ms):
    matcher = SequenceMatcher(None, left.tokens, right.tokens, autojunk=False)
    findings = []
    equal_blocks = []
    for op, a, b, c, d in matcher.get_opcodes():
        if op == "equal":
            equal_blocks.append((a, b, c))
            continue
        expected, actual = left.evidence(a, b), right.evidence(c, d)
        old_match = False
        if previous_lines and c < d:
            indices = set(right.owners[c:d])
            old_match = any(tuple(right.tokens[s:e]) in previous_lines
                            for (s, e), i in right.spans.items() if i in indices)
        findings.append({"type": {"replace": "changed", "delete": "missing", "insert": "extra"}[op],
                         "left": expected, "right": actual, "previous_line_match": old_match})
    timing_checked = 0
    if timing_ms is not None:
        for a, b, c in equal_blocks:
            for (start, end), i in left.spans.items():
                if start < a or end > b:
                    continue
                mapped = (c + start - a, c + end - a)
                j = right.spans.get(mapped)
                if j is None:
                    continue
                timing_checked += 1
                x, y = left.cues[i], right.cues[j]
                ds, de = y.start - x.start, y.end - x.end
                if max(abs(ds), abs(de)) >= timing_ms:
                    findings.append({"type": "timing-review", "left": left.evidence(start, end),
                                     "right": right.evidence(*mapped), "start_delta_ms": ds, "end_delta_ms": de})
    return {"left": left.name, "right": right.name, "comparable_timed_cue_pairs": timing_checked,
            "findings": findings}


def evidence_text(evidence):
    loc = evidence["loc"]
    if evidence["start_ms"] is not None:
        loc += f' {stamp(evidence["start_ms"])}–{stamp(evidence["end_ms"])}'
    if evidence["kind"] == "anchor":
        return f"[near {loc}] ∅"
    return f'[{loc}] {evidence["text"]}'


def render(data):
    lines = ["# Short video audit", "", f'Speech evidence: {data["speech_source"]}.',
             f'Coverage: {", ".join(data["tracks"])}.', "",
             "Ranges are cue-level. A bracket marked ‘near’ is a search window for absent text.", ""]
    for pair in data["comparisons"]:
        lines.extend([f'## {pair["left"]} → {pair["right"]}', ""])
        if pair["left"] == "speech" and pair["right"] == "captions":
            lines.append(f'Identically bounded cue pairs available for timing review: {pair["comparable_timed_cue_pairs"]}.')
            lines.append("")
        if not pair["findings"]:
            lines.extend(["No differences found in the normalized text or applicable timing checks.", ""])
        for row in pair["findings"]:
            note = " · matches a previous script line" if row.get("previous_line_match") else ""
            lines.append(f'- **{row["type"]}{note}**')
            for key in ("left", "right"):
                lines.append(f'  - {pair[key]} — {evidence_text(row[key])}')
            if row["type"] == "timing-review":
                lines.append(f'  - Caption minus speech, start {row["start_delta_ms"]:+d} ms, end {row["end_delta_ms"]:+d} ms.')
            else:
                left = " ".join(row["left"]["tokens"]) or "∅"
                right = " ".join(row["right"]["tokens"]) or "∅"
                lines.append(f'  - Changed tokens: {left} → {right}')
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def audit(args):
    script = Track("script", load_script(args.script))
    old = set()
    if args.previous:
        prev = Track("previous", load_script(args.previous))
        current = {tuple(script.tokens[a:b]) for a, b in script.spans}
        old = {tuple(prev.tokens[a:b]) for a, b in prev.spans} - current
    speech = Track("speech", load_subtitles(args.speech)) if args.speech else None
    captions = Track("captions", load_subtitles(args.captions)) if args.captions else None
    results = [compare(script, track, old, None) for track in (speech, captions) if track]
    if speech and captions:
        results.append(compare(speech, captions, set(), args.timing_ms))
    tracks = [t.name for t in (script, speech, captions) if t]
    return {"tracks": tracks, "speech_source": args.speech_source if speech else "unavailable",
            "timing_threshold_ms": args.timing_ms, "comparisons": results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--script", required=True, help="UTF-8 approved spoken copy, one logical line per utterance")
    p.add_argument("--previous", help="optional previous spoken script in the same format")
    p.add_argument("--speech", help="timecoded transcript of the actual audio, SRT or WebVTT")
    p.add_argument("--speech-source", choices=["unspecified", "asr", "human-reviewed", "simulated"], default="unspecified")
    p.add_argument("--captions", help="released subtitle track, SRT or WebVTT")
    p.add_argument("--timing-ms", type=int, default=500, help="flag comparable cue boundary differences at or above this threshold")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = p.parse_args()
    if not (args.speech or args.captions) or args.timing_ms <= 0:
        p.error("supply --speech and/or --captions and a positive --timing-ms")
    if args.speech and args.captions and Path(args.speech).resolve() == Path(args.captions).resolve():
        p.error("supply independent speech evidence; the same subtitle file cannot be both tracks")
    try:
        data = audit(args)
    except (OSError, ValueError) as exc:
        p.exit(2, f"Input error: {exc}\n")
    if args.format == "json":
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(render(data))


if __name__ == "__main__":
    main()
