"""Voice-over: one audio clip per beat, measured, joined, and timed.

Engines
    kokoro  local neural TTS (natural, free, offline). Needs the [voice] extra.
            Voices: af_heart, af_bella, am_michael, am_puck, bm_george, bf_emma...
    say     macOS built-in voices (robotic; kept as a no-install fallback)

Output (in the episode's voiceover/ folder)
    beats/beatNN.wav   trimmed clip per beat (48 kHz mono)
    voiceover.wav      all beats joined with pauses sized to hit target_total
    timings.json       start/end of every beat: drives the animation and captions
"""

import json
import subprocess
import tempfile
import wave
from pathlib import Path

from .audio import duration_seconds, to_trimmed_wav

SAMPLE_RATE = 48000
DEFAULTS = {"engine": "kokoro", "voice": "af_heart", "speed": 1.0, "rate": 144,
            "lead_in": 0.3, "tail": 0.5, "target_total": 59.0, "min_gap": 0.35, "max_gap": 1.2}


# --------------------------------------------------------------------- engines

class KokoroVoice:
    """Kokoro-82M neural voice. The voice id's first letter picks the accent (a = US, b = UK)."""

    def __init__(self, voice="af_heart", speed=1.0):
        try:
            from kokoro import KPipeline
        except ImportError as error:
            raise SystemExit("Kokoro is not installed: uv pip install -e '.[voice]'") from error
        self.voice, self.speed = voice, speed
        self.pipeline = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")

    def synthesize(self, text, out_path):
        import numpy as np
        import soundfile as sf
        chunks, phonemes = [], []
        for _, phones, audio in self.pipeline(text, voice=self.voice, speed=self.speed):
            chunks.append(audio.numpy())
            phonemes.append(phones)
        sf.write(str(out_path), np.concatenate(chunks), 24000)
        return " ".join(phonemes)


class SayVoice:
    """macOS `say`. Real speed is ~11% faster than the rate you ask for."""

    def __init__(self, voice="Samantha", rate=144):
        self.voice, self.rate = voice, rate

    def synthesize(self, text, out_path):
        subprocess.run(["say", "-v", self.voice, "-r", str(self.rate), "-o", str(out_path), text], check=True)
        return ""


def make_voice(settings):
    if settings["engine"] == "kokoro":
        return KokoroVoice(settings["voice"], settings["speed"])
    if settings["engine"] == "say":
        return SayVoice(settings["voice"], settings["rate"])
    raise SystemExit(f"Unknown voice engine {settings['engine']!r}")


# --------------------------------------------------------------------- build

def spoken_text(text, pronunciations):
    """Rewrite text for the ear only (captions keep the original), e.g. AI/ML -> A.I. M.L."""
    for written, spoken in pronunciations.items():
        text = text.replace(written, spoken)
    return text


def fit_gap(speech_seconds, beat_count, settings):
    """Pause between beats so the whole track lands near target_total."""
    free = settings["target_total"] - settings["lead_in"] - settings["tail"] - speech_seconds
    gap = free / max(1, beat_count - 1)
    return max(settings["min_gap"], min(settings["max_gap"], gap))


def _read_frames(path):
    with wave.open(str(path)) as clip:
        return clip.readframes(clip.getnframes())


def _silence(seconds):
    return b"\x00\x00" * int(seconds * SAMPLE_RATE)


def _place_in_slots(episode, beats, slots, settings):
    """70 s + Shorts format: beat i starts lead_in after the start of slot i (15 s segments, 10 s outro),
    so every segment boundary falls in silence and can be cut into a Short."""
    if len(slots) != len(beats):
        raise SystemExit(f"[voice] slots has {len(slots)} entries but script.md has {len(beats)} beats")
    margin = settings.get("slot_margin", 0.4)
    too_long = [f"beat {b['beat']}: {b['duration']:.2f}s > {slot - settings['lead_in'] - margin:.2f}s"
                for b, slot in zip(beats, slots) if b["duration"] > slot - settings["lead_in"] - margin]
    if too_long:
        raise SystemExit("Narration doesn't fit its slot (trim words or raise speed):\n  " + "\n  ".join(too_long))
    audio, clock = bytearray(), 0.0
    for beat, slot in zip(beats, slots):
        beat["slot_start"], beat["slot_end"] = round(clock, 3), round(clock + slot, 3)
        beat["start"] = round(clock + settings["lead_in"], 3)
        beat["end"] = round(beat["start"] + beat["duration"], 3)
        audio += _silence(settings["lead_in"]) + _read_frames(episode.voice_dir / beat["file"])
        audio += _silence(slot - settings["lead_in"] - beat["duration"])
        clock += slot
    return audio


def build_voiceover(episode, **overrides):
    """Generate every beat, join them and write timings.json. Returns the timings dict."""
    settings = {**DEFAULTS, **episode.voice_settings,
                **{k: v for k, v in overrides.items() if v is not None}}
    if settings["engine"] == "say" and settings["voice"] == DEFAULTS["voice"]:
        settings["voice"] = "Samantha"
    pronunciations = episode.voice_settings.get("pronunciations", {})
    voice = make_voice(settings)

    beats_dir = episode.voice_dir / "beats"
    beats_dir.mkdir(parents=True, exist_ok=True)
    beats = []
    with tempfile.TemporaryDirectory() as tmp:
        for beat in episode.script_beats():
            raw = Path(tmp) / f"beat{beat.number:02d}.{'wav' if settings['engine'] == 'kokoro' else 'aiff'}"
            clip = beats_dir / f"beat{beat.number:02d}.wav"
            phonemes = voice.synthesize(spoken_text(beat.text, pronunciations), raw)
            to_trimmed_wav(raw, clip, SAMPLE_RATE)
            beats.append({"beat": beat.number, "title": beat.title, "target_start": beat.target_start,
                          "text": beat.text, "file": f"beats/{clip.name}",
                          "duration": round(duration_seconds(clip), 3), "phonemes": phonemes})

    speech = sum(b["duration"] for b in beats)
    slots = settings.get("slots")
    if slots:
        audio, gap = _place_in_slots(episode, beats, slots, settings), 0.0
    else:
        gap = fit_gap(speech, len(beats), settings)
        audio = bytearray(_silence(settings["lead_in"]))
        clock = settings["lead_in"]
        for i, beat in enumerate(beats):
            beat["start"] = round(clock, 3)
            audio += _read_frames(episode.voice_dir / beat["file"])
            clock += beat["duration"]
            beat["end"] = round(clock, 3)
            if i < len(beats) - 1:
                audio += _silence(gap)
                clock += gap
        audio += _silence(settings["tail"])
    with wave.open(str(episode.voiceover_path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes(bytes(audio))

    words = sum(len(b["text"].split()) for b in beats)
    timings = {
        "engine": settings["engine"], "voice": settings["voice"],
        "speed": settings.get("speed") if settings["engine"] == "kokoro" else None,
        "sample_rate": SAMPLE_RATE, "audio": episode.voiceover_path.name,
        "total_duration": round(duration_seconds(episode.voiceover_path), 3),
        "gap": round(gap, 3), "lead_in": settings["lead_in"], "slots": slots,
        "words": words, "words_per_minute": round(words / speech * 60, 1),
        "beats": beats,
    }
    episode.timings_path.write_text(json.dumps(timings, indent=2) + "\n")
    return timings


def describe(timings, video_seconds):
    lines = [f"{timings['engine']}:{timings['voice']}  total {timings['total_duration']:.2f}s  "
             f"gap {timings['gap']:.2f}s  {timings['words_per_minute']:.0f} wpm"]
    for b in timings["beats"]:
        drift = b["start"] - b["target_start"]
        lines.append(f"  beat {b['beat']}: {b['start']:6.2f} -> {b['end']:6.2f}  "
                     f"({b['duration']:.2f}s, {drift:+.1f}s vs plan)  {b['title']}")
    if timings["total_duration"] > video_seconds:
        lines.append(f"  WARNING: audio is longer than the {video_seconds}s video. "
                     "Raise the speed or trim the script.")
    return "\n".join(lines)
