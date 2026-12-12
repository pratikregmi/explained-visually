"""Small ffmpeg/ffprobe wrappers used by the voice and verify steps."""

import json
import shutil
import subprocess
from pathlib import Path


def require(tool):
    if shutil.which(tool) is None:
        raise SystemExit(f"{tool} not found. Install it (macOS: brew install ffmpeg).")


def duration_seconds(path):
    require("ffprobe")
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(path)])
    return float(out)


def to_trimmed_wav(source, target, sample_rate=48000, threshold_db=-50):
    """Convert to mono 16-bit WAV and cut leading/trailing silence."""
    require("ffmpeg")
    trim = f"silenceremove=start_periods=1:start_threshold={threshold_db}dB"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(source),
                    "-af", f"{trim},areverse,{trim},areverse",
                    "-ar", str(sample_rate), "-ac", "1", "-c:a", "pcm_s16le", str(target)], check=True)


def probe(path):
    """ffprobe JSON (format + streams) for a media file."""
    require("ffprobe")
    out = subprocess.check_output(["ffprobe", "-v", "error", "-print_format", "json",
                                   "-show_format", "-show_streams", str(Path(path))])
    return json.loads(out)
