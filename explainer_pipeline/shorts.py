"""Cut the 9:16 render into Shorts: one per 15 s segment, each with a 2 s end card.

Episodes in the 70 s format have ``[voice] slots`` (e.g. 15, 15, 15, 15, 10) and a ``[shorts]``
table in episode.toml. Segment i of the vertical render becomes ``shorts/<slug>_short<i>.mp4``:
the segment as rendered, then the end card ("Part i of N", "Follow for part i+1").
No re-rendering or re-voicing: it is all cut from the one render.
"""

import json
import subprocess

from . import blender
from .audio import probe


def segments(timings, shorts_config):
    """[(start, duration)] of the Short segments (the outro slot is not a Short)."""
    count = shorts_config.get("count", 4)
    beats = timings["beats"][:count]
    return [(b["slot_start"], b["slot_end"] - b["slot_start"]) for b in beats]


def card_texts(count):
    """[top, middle, bottom] lines per card: follow for the next part; the last points to the full video."""
    return [[f"Part {i} of {count}", "Follow for", f"part {i + 1} →"] if i < count
            else [f"Part {i} of {count}", "Full video", "on the channel"] for i in range(1, count + 1)]


def cut_short(source, start, duration, card, out, fps=30, card_seconds=2.0):
    """Segment + still card (fades in) with silence under it, re-encoded H.264 + AAC."""
    graph = (f"[1:v]fps={fps},format=yuv420p,setsar=1,fade=in:st=0:d=0.25[card];"
             f"[0:v]setsar=1[seg];[seg][0:a][card][2:a]concat=n=2:v=1:a=1[v][a]")
    command = ["ffmpeg", "-loglevel", "error", "-y",
               "-ss", f"{start:.3f}", "-t", f"{duration:.3f}", "-i", str(source),
               "-loop", "1", "-t", f"{card_seconds}", "-i", str(card),
               "-f", "lavfi", "-t", f"{card_seconds}", "-i", "anullsrc=r=48000:cl=stereo",
               "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)]
    subprocess.run(command, check=True)
    return out


def make_shorts(episode, timings):
    shorts_config = episode.config.get("shorts", {})
    source = episode.latest_video(vertical=True)
    if not source:
        raise SystemExit(f"No vertical render: run `explainer render {episode.slug} --vertical` first")
    parts = segments(timings, shorts_config)
    out_dir = episode.shorts_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    cards = blender.render_end_cards(card_texts(len(parts)), out_dir / "cards")
    results = []
    for i, ((start, duration), card) in enumerate(zip(parts, cards), start=1):
        out = cut_short(source, start, duration, card, out_dir / f"{episode.slug}_short{i}.mp4",
                        episode.video["fps"])
        info = probe(out)
        video = next(s for s in info["streams"] if s["codec_type"] == "video")
        results.append((out, float(info["format"]["duration"]), video["width"], video["height"]))
    (out_dir / "shorts.md").write_text(shorts_markdown(episode, results, shorts_config))
    return results


def shorts_markdown(episode, results, shorts_config):
    titles = shorts_config.get("titles", [])
    yt = episode.config.get("youtube", {})
    hashtags = " ".join(["#Shorts"] + [h for h in yt.get("hashtags", []) if h != "#Shorts"][:3])
    lines = [f"# Shorts: {episode.slug}", "",
             f"Cut from the vertical render. Related video for every Short: \"{yt.get('title', episode.title)}\".",
             "Post one every 1-2 days, in order. Captions: use each platform's auto captions.", ""]
    for i, (path, duration, w, h) in enumerate(results, start=1):
        title = titles[i - 1] if i <= len(titles) else f"{episode.title} (part {i})"
        lines += [f"## Short {i}: {title}", "",
                  f"- File: `{path}` ({duration:.1f} s, {w}x{h})", "",
                  "Title (YouTube):", "```", f"{title} #Shorts", "```",
                  "Caption (TikTok / Instagram / Facebook):", "```",
                  f"{title} (part {i} of {len(results)}). Full 70-second video on the channel 👀",
                  hashtags.replace("#Shorts ", ""), "```", ""]
    return "\n".join(lines)
