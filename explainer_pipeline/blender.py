"""Run Blender headless on an episode's scene: stills for review, full renders."""

import os
import shutil
import subprocess
from pathlib import Path

MAC_BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"


def find_blender():
    """$BLENDER, then `blender` on PATH, then the standard macOS app location."""
    for candidate in (os.environ.get("BLENDER"), shutil.which("blender"), MAC_BLENDER):
        if candidate and Path(candidate).exists():
            return candidate
    raise SystemExit("Blender not found. Set BLENDER=/path/to/blender.")


def _run(args, log_path=None):
    # --python-exit-code makes a Python error in the scene fail the run (Blender exits 0 otherwise)
    command = [find_blender(), "-b", "--python-exit-code", "1", "-P", *map(str, args)]   # args[0] = scene
    if log_path:
        with open(log_path, "w") as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
    else:
        result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "" if log_path else (result.stdout + result.stderr)[-3000:]
        raise SystemExit(f"Blender failed ({result.returncode}). {tail}")
    return result


def midpoint_frames(timings, fps):
    return [int(round((b["start"] + b["end"]) / 2 * fps)) + 1 for b in timings["beats"]]


def render_stills(episode, frames, out_dir=None):
    """PNG stills of the given frames. Returns their paths."""
    out_dir = Path(out_dir or episode.render_dir / "stills")
    out_dir.mkdir(parents=True, exist_ok=True)
    args = [episode.scene_path, "-o", out_dir / "frame_####", "-F", "PNG"]
    for frame in frames:
        args += ["-f", frame]
    _run(args)
    return [out_dir / f"frame_{f:04d}.png" for f in frames]


def render_video(episode, log_path=None):
    """Full animation as MP4 into renders/<slug>/. Blocks until done."""
    episode.render_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_path or episode.render_dir / "render.log"
    _run([episode.scene_path, "-o", episode.render_prefix, "-a"], log_path)
    return episode.latest_video()


def render_thumbnail(episode):
    """1280x720 JPEG from the episode's own scene and its [thumbnail] settings."""
    episode.render_dir.mkdir(parents=True, exist_ok=True)
    out = episode.render_dir / "thumbnail.jpg"
    _run([episode.scene_path, "--python-expr", "from explainer_kit.thumbnail import main; main()",
          "--", episode.scene_path.parent, out])
    return out
