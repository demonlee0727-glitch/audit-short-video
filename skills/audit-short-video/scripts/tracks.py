"""Read spoken-copy lines and timed cues without assuming matching line breaks."""
import html
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Cue:
    label: str
    text: str
    start: int = None
    end: int = None


# Keep semantic punctuation such as signs, decimal points in numbers and units.
# Chinese numbers are normalized only before a short list of unambiguous counters.
COUNTERS = "秒|分钟|小时|毫升|厘米|毫米|次|个|张|格|杯"
LEX = re.compile(
    r"[零〇一二两三四五六七八九十百]+(?=(?:" + COUNTERS + r"))"
    r"|[0-9]+(?:\.[0-9]+)?|[A-Za-z]+|[^\s]"
)
ZH = dict(zip("零〇一二两三四五六七八九", (0, 0, 1, 2, 2, 3, 4, 5, 6, 7, 8, 9)))
TIMESTAMP = r"(?:\d{2,}:)?[0-5]\d:[0-5]\d[.,]\d{3}"
TIME = re.compile(r"^(" + TIMESTAMP + r")\s*-->\s*(" + TIMESTAMP + r")(?:\s+.*)?$")
TAG = re.compile(r"</?(?:b|i|u|c|v|lang|ruby|rt|font)(?:[.\s][^>]*)?>|<\d[\d:.]*>", re.I)


def numeral(text):
    """Convert canonical 0–99 forms only. Leave uncertain expressions untouched."""
    if len(text) == 1 and text in ZH:
        return str(ZH[text])
    match = re.fullmatch(r"([二三四五六七八九]?)十([一二三四五六七八九]?)", text)
    if match:
        tens, ones = match.groups()
        return str(ZH.get(tens, 1) * 10 + ZH.get(ones, 0))
    return text


def lex(text):
    norm = unicodedata.normalize("NFKC", text)
    result = []
    for m in LEX.finditer(norm):
        word = m.group()
        if word in '。，,、;；:：!?！？“”‘’"（）()【】[]…．.':
            continue
        if re.match(COUNTERS, norm[m.end():]):
            word = numeral(word)
        result.append(word)
    return result


def stamp(value):
    seconds, ms = divmod(value, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}.{ms:03}"


def millis(text):
    parts = text.replace(",", ".").split(":")
    seconds, ms = parts[-1].split(".")
    hours = int(parts[0]) if len(parts) == 3 else 0
    return ((hours * 60 + int(parts[-2])) * 60 + int(seconds)) * 1000 + int(ms)


def load_script(path):
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    cues = [Cue(f"L{i}", line.strip()) for i, line in enumerate(lines, 1) if line.strip()]
    if not cues:
        raise ValueError(f"{path}: script is empty")
    return cues


def load_subtitles(path):
    raw = Path(path).read_text(encoding="utf-8-sig").strip()
    blocks = re.split(r"\n[ \t]*\n", raw)
    cues = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines()]
        if not lines:
            continue
        if lines[0] == "WEBVTT" or lines[0].startswith("WEBVTT "):
            lines = lines[1:]
            if not any("-->" in s for s in lines):
                continue
        if not lines or lines[0].split(" ")[0] in {"NOTE", "STYLE", "REGION"}:
            continue
        index = 0 if "-->" in lines[0] else 1
        match = TIME.fullmatch(lines[index]) if index < len(lines) else None
        if not match:
            raise ValueError(f"{path}: invalid cue near {lines[0]!r}; supply timed SRT or WebVTT")
        start, end = (millis(x) for x in match.groups())
        body = html.unescape(TAG.sub("", " ".join(lines[index + 1:]))).strip()
        if end <= start or not body or (cues and start < cues[-1].start):
            raise ValueError(f"{path}: empty, out-of-order or nonpositive cue near {lines[index]!r}")
        cues.append(Cue(f"#{len(cues) + 1}", body, start, end))
    if not cues:
        raise ValueError(f"{path}: no timed cues")
    return cues


class Track:
    def __init__(self, name, cues):
        self.name = name
        self.cues = cues
        self.tokens = []
        self.owners = []
        self.spans = {}
        for i, cue in enumerate(cues):
            keys = lex(cue.text)
            if keys:
                start = len(self.tokens)
                self.tokens.extend(keys)
                self.owners.extend([i] * len(keys))
                self.spans[(start, len(self.tokens))] = i
        if not self.tokens:
            raise ValueError(f"{name}: no comparable text")

    def evidence(self, begin, end):
        if begin < end:
            first, last = self.owners[begin], self.owners[end - 1]
            cues = self.cues[first:last + 1]
            timed = cues[0].start is not None
            return {"kind": "observed", "loc": "–".join(dict.fromkeys([cues[0].label, cues[-1].label])),
                    "text": " / ".join(c.text for c in cues),
                    "tokens": self.tokens[begin:end],
                    "start_ms": cues[0].start, "end_ms": max(c.end for c in cues) if timed else None}
        before = self.cues[self.owners[begin - 1]] if begin else None
        after = self.cues[self.owners[end]] if end < len(self.tokens) else None
        # An omission within one cue has no observed instant. Return the enclosing
        # cue (or intervening gap) as a listening window, never as measured speech.
        bounds = [t for t in (before.end if before else None, after.start if after else None) if t is not None]
        return {"kind": "anchor", "loc": " / ".join(dict.fromkeys(c.label for c in (before, after) if c)),
                "text": "", "tokens": [], "start_ms": min(bounds) if bounds else None,
                "end_ms": max(bounds) if bounds else None}
