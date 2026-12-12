"""Beat timings: the bridge between the voice-over and the animation.

``voiceover/timings.json`` (written by ``explainer voice``) holds the measured
start and end of every spoken beat. Scenes place every cue relative to it::

    tl = Timeline.from_episode(EPISODE_DIR)
    tl.frame(tl.start(3))                 # frame where beat 3 starts speaking
    tl.frame(tl.word(3, "minus one"))     # about when "minus one" is said
"""

import json
import os

try:
    import tomllib
except ImportError:            # Python < 3.11
    tomllib = None


def load_episode_config(episode_dir):
    path = os.path.join(episode_dir, "episode.toml")
    if tomllib is None or not os.path.exists(path):
        return {}
    with open(path, "rb") as fh:
        return tomllib.load(fh)


class Beat:
    def __init__(self, number, title, text, start, end):
        self.number, self.title, self.text = number, title, text
        self.start, self.end = start, end

    @property
    def duration(self):
        return self.end - self.start

    @property
    def middle(self):
        return (self.start + self.end) / 2

    def __repr__(self):
        return f"Beat({self.number}, {self.title!r}, {self.start:.2f}-{self.end:.2f})"


class Timeline:
    def __init__(self, beats, fps=30, seconds=60.0, audio_path=None, config=None):
        self.beats = {b.number: b for b in beats}
        self.fps, self.seconds = fps, seconds
        self.audio_path = audio_path
        self.config = config or {}

    @classmethod
    def from_episode(cls, episode_dir):
        config = load_episode_config(episode_dir)
        video = config.get("video", {})
        timings_path = os.path.join(episode_dir, "voiceover", "timings.json")
        if not os.path.exists(timings_path):
            raise FileNotFoundError(f"{timings_path} missing: run `explainer voice` first")
        with open(timings_path) as fh:
            data = json.load(fh)
        beats = [Beat(b["beat"], b["title"], b["text"], b["start"], b["end"]) for b in data["beats"]]
        audio = os.path.join(episode_dir, "voiceover", data.get("audio", "voiceover.wav"))
        return cls(beats, video.get("fps", 30), video.get("seconds", 60), audio, config)

    # --- conversions -------------------------------------------------------
    def frame(self, seconds):
        """Seconds -> frame number (frame 1 is t = 0)."""
        return int(round(seconds * self.fps)) + 1

    @property
    def end_frame(self):
        return int(round(self.seconds * self.fps))

    # --- beat queries (seconds) ---------------------------------------------
    def beat(self, n):
        return self.beats[n]

    def start(self, n):
        return self.beats[n].start

    def end(self, n):
        return self.beats[n].end

    def middle(self, n):
        return self.beats[n].middle

    def word(self, n, phrase, at_end=False):
        """Approximate time ``phrase`` is spoken in beat n, from its character position."""
        beat = self.beats[n]
        index = beat.text.find(phrase)
        if index < 0:
            raise ValueError(f"{phrase!r} is not in beat {n}: {beat.text!r}")
        if at_end:
            index += len(phrase)
        return beat.start + beat.duration * index / len(beat.text)
