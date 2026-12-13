"""Episodes on disk: finding them, their paths, config and narration script.

    episodes/<NN-slug>/
        episode.toml          title, video, voice and YouTube settings
        script.md             beats: narration + what is on screen
        scene.py              Blender scene (built with explainer_kit)
        voiceover/            generated audio + timings.json
"""

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EPISODES_DIR = REPO_ROOT / "episodes"
RENDERS_DIR = REPO_ROOT / "renders"
TEMPLATE_DIR = REPO_ROOT / "templates" / "episode"

BEAT_PATTERN = re.compile(
    r"### Beat (?P<number>\d+) · (?P<minutes>\d+):(?P<seconds>\d+) · (?P<title>.+?)\n"
    r"\*\*Narration:\*\* \"(?P<text>.+?)\"")


@dataclass
class ScriptBeat:
    number: int
    title: str
    target_start: float
    text: str

    @property
    def word_count(self):
        return len(self.text.split())


@dataclass
class Episode:
    root: Path
    config: dict = field(default_factory=dict)

    # --- lookup -------------------------------------------------------------
    @classmethod
    def find(cls, key):
        """Find an episode by number ("1", "01"), slug or folder name."""
        key = str(key).strip().rstrip("/").split("/")[-1]
        candidates = sorted(p for p in EPISODES_DIR.iterdir() if p.is_dir() and not p.name.startswith((".", "_")))
        for path in candidates:
            number = path.name.split("-", 1)[0]
            if key in (path.name, number) or (key.isdigit() and number.isdigit() and int(key) == int(number)):
                return cls.load(path)
        names = ", ".join(p.name for p in candidates)
        raise SystemExit(f"No episode matches {key!r}. Available: {names}")

    @classmethod
    def load(cls, root):
        root = Path(root)
        config_path = root / "episode.toml"
        config = tomllib.loads(config_path.read_text()) if config_path.exists() else {}
        return cls(root, config)

    @classmethod
    def all(cls):
        return [cls.load(p) for p in sorted(EPISODES_DIR.iterdir())
                if p.is_dir() and not p.name.startswith((".", "_"))]

    # --- identity -----------------------------------------------------------
    @property
    def slug(self):
        return self.root.name

    @property
    def title(self):
        return self.config.get("title", self.slug)

    @property
    def video(self):
        return {"fps": 30, "seconds": 60, "width": 1920, "height": 1080, **self.config.get("video", {})}

    @property
    def has_vertical(self):
        """Episodes in the 70 s + Shorts format also render a 9:16 version ([shorts] in episode.toml)."""
        return "shorts" in self.config

    def video_spec(self, vertical=False):
        """Expected video settings; the vertical render swaps width and height."""
        spec = dict(self.video)
        if vertical:
            spec["width"], spec["height"] = sorted((spec["width"], spec["height"]))
        return spec

    @property
    def voice_settings(self):
        return self.config.get("voice", {})

    @property
    def has_voiceover(self):
        return self.script_path.exists()

    # --- paths --------------------------------------------------------------
    @property
    def script_path(self):
        return self.root / "script.md"

    @property
    def scene_path(self):
        return self.root / "scene.py"

    @property
    def voice_dir(self):
        return self.root / "voiceover"

    @property
    def timings_path(self):
        return self.voice_dir / "timings.json"

    @property
    def voiceover_path(self):
        return self.voice_dir / "voiceover.wav"

    @property
    def render_dir(self):
        return RENDERS_DIR / self.slug

    @property
    def render_prefix(self):
        """Blender -o prefix; Blender appends the frame range, e.g. _0001-1800.mp4."""
        return self.render_dir / f"{self.slug}_"

    @property
    def vertical_dir(self):
        return self.render_dir / "vertical"

    @property
    def shorts_dir(self):
        return self.render_dir / "shorts"

    def output_prefix(self, vertical=False):
        return self.vertical_dir / f"{self.slug}_vertical_" if vertical else self.render_prefix

    def latest_video(self, vertical=False):
        folder = self.vertical_dir if vertical else self.render_dir
        videos = sorted(folder.glob(f"{self.slug}_*.mp4"), key=lambda p: p.stat().st_mtime) if folder.exists() else []
        return videos[-1] if videos else None

    # --- script -------------------------------------------------------------
    def script_beats(self):
        text = self.script_path.read_text()
        beats = [ScriptBeat(int(m["number"]), m["title"].strip(),
                            int(m["minutes"]) * 60 + int(m["seconds"]), m["text"])
                 for m in BEAT_PATTERN.finditer(text)]
        if not beats:
            raise SystemExit(f"No beats found in {self.script_path} (expected '### Beat N · m:ss · Title')")
        return beats
