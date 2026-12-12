"""SRT captions from timings.json: one cue per sentence, at most 2 lines of 42 chars."""

import re
import textwrap

MAX_LINE = 42
MAX_LINES = 2


def srt_timestamp(seconds):
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def split_sentences(text):
    """Sentences, further split at commas/colons when too long for two lines."""
    parts = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        if len(sentence) <= MAX_LINE * MAX_LINES:
            parts.append(sentence)
            continue
        chunk = ""
        for piece in re.split(r"(?<=[,:;])\s+", sentence):
            if chunk and len(chunk) + 1 + len(piece) > MAX_LINE * MAX_LINES:
                parts.append(chunk)
                chunk = piece
            else:
                chunk = f"{chunk} {piece}".strip()
        parts.append(chunk)
    return [p for p in parts if p]


def build_cues(timings):
    """[(start, end, text)]: each beat's time is shared by its sentences by length."""
    cues = []
    for beat in timings["beats"]:
        parts = split_sentences(beat["text"])
        total_chars = sum(len(p) for p in parts)
        clock = beat["start"]
        for part in parts:
            length = beat["duration"] * len(part) / total_chars
            cues.append((clock, clock + length, part))
            clock += length
    return cues


def build_srt(timings):
    blocks = []
    for i, (start, end, text) in enumerate(build_cues(timings), 1):
        lines = textwrap.wrap(text, MAX_LINE)
        if len(lines) > MAX_LINES:                       # rebalance into two lines
            lines = textwrap.wrap(text, (len(text) + 1) // 2 + 1)
        blocks.append(f"{i}\n{srt_timestamp(start)} --> {srt_timestamp(end)}\n" + "\n".join(lines))
    return "\n\n".join(blocks) + "\n"
