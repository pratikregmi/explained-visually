"""`explainer` command line.

    explainer list                              episodes and their status
    explainer new 02 how-a-gpu-works            scaffold a new episode from the template
    explainer voice 01                          narration -> voiceover.wav + timings.json
    explainer stills 01                         PNG at the middle of every beat (review before rendering)
    explainer render 01                         full MP4 (H.264 + AAC) into renders/<slug>/
    explainer verify 01                         ffprobe check: duration, resolution, fps, audio
    explainer captions 01                       renders/<slug>/<slug>.srt
    explainer youtube 01                        renders/<slug>/youtube.md (title, description, chapters, tags)
    explainer publish 01                        verify + captions + youtube
"""

import argparse
import json
import re
import shutil
import sys

from . import blender, captions, voice, youtube
from .audio import probe
from .episode import EPISODES_DIR, TEMPLATE_DIR, Episode


def _timings(episode):
    if not episode.timings_path.exists():
        raise SystemExit(f"No timings for {episode.slug}: run `explainer voice {episode.slug}` first")
    return json.loads(episode.timings_path.read_text())


# --------------------------------------------------------------------- commands

def cmd_list(args):
    for ep in Episode.all():
        status = []
        if ep.timings_path.exists():
            status.append("voice")
        if ep.latest_video():
            status.append("rendered")
        print(f"{ep.slug:32s} {ep.title[:50]:50s} {', '.join(status) or '-'}")


def cmd_new(args):
    slug = f"{int(args.number):02d}-{re.sub(r'[^a-z0-9]+', '-', args.name.lower()).strip('-')}"
    target = EPISODES_DIR / slug
    if target.exists():
        raise SystemExit(f"{target} already exists")
    shutil.copytree(TEMPLATE_DIR, target)
    toml = target / "episode.toml"
    toml.write_text(toml.read_text().replace("{{slug}}", slug).replace("{{title}}", args.title or args.name))
    print(f"Created {target}\nNext: write script.md, then `explainer voice {slug}`")


def cmd_voice(args):
    ep = Episode.find(args.episode)
    timings = voice.build_voiceover(ep, engine=args.engine, voice=args.voice, speed=args.speed)
    print(voice.describe(timings, ep.video["seconds"]))
    print(f"Wrote {ep.voiceover_path} and {ep.timings_path}")


def cmd_stills(args):
    ep = Episode.find(args.episode)
    frames = args.frames or blender.midpoint_frames(_timings(ep), ep.video["fps"])
    for path in blender.render_stills(ep, frames, args.out, vertical=args.vertical):
        print(path)


def cmd_render(args):
    ep = Episode.find(args.episode)
    print(f"Rendering {ep.slug}{' (vertical)' if args.vertical else ''} ...", flush=True)
    video = blender.render_video(ep, vertical=args.vertical)
    print(video)


def cmd_shorts(args):
    from . import shorts
    ep = Episode.find(args.episode)
    ok = verify_video(ep, vertical=True)
    for path, duration, w, h in shorts.make_shorts(ep, _timings(ep)):
        print(f"  {path.name}: {duration:.2f}s {w}x{h}")
    print(ep.shorts_dir / "shorts.md")
    return 0 if ok else 1


def verify_video(ep, vertical=False):
    video = ep.latest_video(vertical)
    if not video:
        raise SystemExit(f"No render in {ep.render_dir}")
    info = probe(video)
    streams = {s["codec_type"]: s for s in info["streams"]}
    v, a = streams.get("video", {}), streams.get("audio")
    num, den = map(int, v.get("r_frame_rate", "0/1").split("/"))
    want = ep.video_spec(vertical)
    checks = [
        ("duration", f"{float(info['format']['duration']):.2f}s",
         abs(float(info["format"]["duration"]) - want["seconds"]) < 0.5),
        ("resolution", f"{v.get('width')}x{v.get('height')}",
         (v.get("width"), v.get("height")) == (want["width"], want["height"])),
        ("fps", f"{num / den:.2f}", abs(num / den - want["fps"]) < 0.01),
        ("video codec", v.get("codec_name"), v.get("codec_name") == "h264"),
        ("audio", f"{a['codec_name']} {a.get('sample_rate')} Hz {a.get('channels')} ch" if a else "missing",
         a is not None or not ep.has_voiceover),
    ]
    print(video)
    for name, value, ok in checks:
        print(f"  {'OK  ' if ok else 'FAIL'} {name:12s} {value}")
    return all(ok for *_, ok in checks)


def cmd_thumbnail(args):
    print(blender.render_thumbnail(Episode.find(args.episode)))


def cmd_verify(args):
    return 0 if verify_video(Episode.find(args.episode), getattr(args, "vertical", False)) else 1


def cmd_captions(args):
    ep = Episode.find(args.episode)
    ep.render_dir.mkdir(parents=True, exist_ok=True)
    out = ep.render_dir / f"{ep.slug}.srt"
    out.write_text(captions.build_srt(_timings(ep)))
    print(out)


def cmd_youtube(args):
    ep = Episode.find(args.episode)
    ep.render_dir.mkdir(parents=True, exist_ok=True)
    out = ep.render_dir / "youtube.md"
    out.write_text(youtube.build_metadata(ep, _timings(ep)))
    print(out)


def cmd_publish(args):
    ok = cmd_verify(args) == 0
    cmd_captions(args)
    cmd_youtube(args)
    return 0 if ok else 1


# --------------------------------------------------------------------- parser

def build_parser():
    parser = argparse.ArgumentParser(prog="explainer", description="Explained Visually production pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list episodes").set_defaults(func=cmd_list)

    p = sub.add_parser("new", help="scaffold a new episode")
    p.add_argument("number")
    p.add_argument("name", help="short slug words, e.g. how-a-gpu-works")
    p.add_argument("--title")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("voice", help="generate the voice-over and timings")
    p.add_argument("episode")
    p.add_argument("--engine", choices=["kokoro", "say"])
    p.add_argument("--voice")
    p.add_argument("--speed", type=float)
    p.set_defaults(func=cmd_voice)

    p = sub.add_parser("stills", help="render review stills (default: middle of each beat)")
    p.add_argument("episode")
    p.add_argument("frames", nargs="*", type=int)
    p.add_argument("--out")
    p.add_argument("--vertical", action="store_true", help="the 9:16 layout (70 s + Shorts episodes)")
    p.set_defaults(func=cmd_stills)

    p = sub.add_parser("render", help="render the full video")
    p.add_argument("episode")
    p.add_argument("--vertical", action="store_true", help="render the 9:16 version for Shorts")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("verify", help="check the rendered video with ffprobe")
    p.add_argument("episode")
    p.add_argument("--vertical", action="store_true")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("shorts", help="cut the vertical render into Shorts with end cards")
    p.add_argument("episode")
    p.set_defaults(func=cmd_shorts)

    for name, func, text in (("thumbnail", cmd_thumbnail, "render the YouTube thumbnail (1280x720 JPEG)"),
                             ("captions", cmd_captions, "export SRT captions"),
                             ("youtube", cmd_youtube, "write the YouTube upload kit"),
                             ("publish", cmd_publish, "verify + captions + youtube")):
        p = sub.add_parser(name, help=text)
        p.add_argument("episode")
        p.set_defaults(func=func)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
