"""YouTube upload kit: title, description with chapters, tags, and a checklist.

Chapters come from the beats, merged so each is at least 10 s long (YouTube's
minimum; it also needs 3+ chapters starting at 0:00).
"""

MIN_CHAPTER_SECONDS = 10
MAX_TAG_CHARS = 500


def timestamp(seconds):
    seconds = int(seconds)
    return f"{seconds // 60}:{seconds % 60:02d}"


def build_chapters(timings, video_seconds):
    """[(start_seconds, title)] with the first at 0 and every chapter >= 10 s."""
    beats = timings["beats"]
    chapters = []
    for beat in beats:
        start = 0.0 if not chapters else beat["start"]
        if chapters and start - chapters[-1][0] < MIN_CHAPTER_SECONDS:
            continue                                         # too soon: fold into the previous chapter
        chapters.append((start, beat["title"]))
    while len(chapters) > 1 and video_seconds - chapters[-1][0] < MIN_CHAPTER_SECONDS:
        chapters.pop()                                       # last chapter too short
    return chapters if len(chapters) >= 3 else []


def build_tags(tags):
    kept, used = [], 0
    for tag in tags:
        if used + len(tag) + 1 > MAX_TAG_CHARS:
            break
        kept.append(tag)
        used += len(tag) + 1
    return kept


def build_metadata(episode, timings):
    yt = episode.config.get("youtube", {})
    title = yt.get("title", episode.title)
    chapters = build_chapters(timings, episode.video["seconds"])
    description = [yt.get("description", "").strip(), ""]
    if chapters:
        description += ["Chapters"] + [f"{timestamp(t)} {name}" for t, name in chapters] + [""]
    voice = f"{timings['engine']} ({timings['voice']})"
    description += [f"Animated in Blender. Voice: {voice}.", "", " ".join(yt.get("hashtags", []))]
    tags = build_tags(yt.get("tags", []))

    video = episode.latest_video()
    lines = [
        f"# YouTube upload: {episode.slug}", "",
        f"**Video file:** `{video}`" if video else "**Video file:** not rendered yet",
        f"**Captions:** `{episode.render_dir / (episode.slug + '.srt')}` (upload as English subtitles)", "",
        "## Title", "", title, "",
        "## Description", "", "```", *description, "```", "",
        "## Tags", "", "```", ", ".join(tags), "```", "",
        "## Checklist", "",
        "- [ ] Upload the MP4, paste the title and description",
        "- [ ] Subtitles: upload the .srt (language: English)",
        "- [ ] Thumbnail: a bright frame (feature map or title card) + 3-word hook",
        f"- [ ] Category: {yt.get('category', 'Education')}; audience: not made for kids",
        "- [ ] End screen: link the next episode / subscribe",
        "- [ ] Add the video URL to README.md (Episodes table)",
    ]
    return "\n".join(lines) + "\n"
