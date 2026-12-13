# Explained Visually

**A code-driven studio for 60-second AI and tech explainer videos, built with Blender and Python.**

Each episode goes from a written script to a finished YouTube upload with one pipeline:
a natural neural voice-over is generated and measured, and every animation cue is timed
to the moment its words are spoken. The look is neon cyan and magenta on deep navy. The
camera always shows what the narrator is talking about, and stays readable on a phone.

> Channel: **AI/ML Explainer** · *AI, explained visually*

```
script.md ──► explainer voice ──► timings.json ──► scene.py (Blender) ──► explainer render ──► MP4 (H.264 + AAC)
 (beats)        Kokoro TTS         beat + word         explainer_kit           Eevee, glow       │
                                    timings                                                     ├─► captions (.srt)
                                                                                                └─► youtube.md (title, chapters, tags)
```

## Episodes

| # | Episode | What you see | Status |
|---|---------|--------------|--------|
| 00 | [Channel intro](episodes/00-channel-intro) | A spark becomes a neural network, an AI core, then the title (60 s loop) | rendered |
| 01 | [How your phone finds faces: CNN edge detection](episodes/01-cnn-edge-detection) | Phone camera → pixels as numbers → a 3×3 filter sliding and multiplying → feature map → layers inside the phone's AI chip | rendered |
| 02 | [From edges to faces: how a CNN sees you (Part 2)](episodes/02-cnn-edges-to-faces) | Many filters → ReLU → max pooling → layer 2 shapes → layer 3 face parts → a 98% face score | rendered |
| 02s | [Short: How your phone knows it's you](episodes/02s-short-edges-to-faces) | 15 s vertical (1080×1920) looping teaser for Part 2: edges → shapes → face parts → 98% | rendered |
| 03 | [How a GPU runs AI](episodes/03-how-a-gpu-runs-ai) | 70 s + 4 Shorts: CPU vs GPU → inside a graphics card → a layer split across the cores → memory feeds the cores | rendered |

## Features

- **Voice-first timing.** `timings.json` holds the measured start and end of every spoken beat, and
  scenes ask for word times (`tl.word(5, "jumps")`). Change the voice or script and the animation re-times itself.
- **Local neural voice.** [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (default `af_heart`) runs
  offline. A macOS `say` fallback is included.
- **Reusable Blender toolkit (`explainer_kit`)** covering neon strokes that draw themselves, pixel grids, pop
  and pulse motion, a tracking camera rig with timed shots and on-screen labels, bloom, a loop-safe
  starfield and beat markers. It works on Blender 4.2 through 5.x.
- **Review before render.** `explainer stills` renders the middle of every beat as PNGs to check
  readability, overlap and framing.
- **Publish kit.** ffprobe verification, SRT captions (sentence cues, 2 × 42 chars), and a YouTube
  title/description with auto-built chapters, tags and an upload checklist.
- **Channel rules built in.** Each episode is 1920×1080 at 30 fps, has a strong ending or seamless
  loop, one 3-5 frame easter egg, and timeline markers on every beat for music sync.

## Quick start

```bash
# 1. Python 3.11-3.12 environment (uv shown; plain venv + pip works too)
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[voice]"
source .venv/bin/activate

# 2. Blender 4.2+ (on macOS the app is found automatically; elsewhere set BLENDER=/path/to/blender)
brew install ffmpeg            # ffmpeg/ffprobe for audio and checks

# 3. Produce episode 01
explainer voice 01             # narration -> voiceover.wav + timings.json
explainer stills 01            # review PNGs at every beat's midpoint
explainer render 01            # renders/01-cnn-edge-detection/01-cnn-edge-detection_0001-1800.mp4
explainer publish 01           # verify + .srt captions + youtube.md
```

Start a new episode with `explainer new 03 how-a-gpu-works --title "How a GPU works"`, then write
its `script.md` and `scene.py`. See [docs/workflow.md](docs/workflow.md). To post on YouTube, TikTok,
Instagram and Facebook, see [docs/publishing-guide.md](docs/publishing-guide.md) and the per-video kits in
[docs/social/](docs/social/).

## Repository layout

```
explainer_kit/          Blender-side toolkit (imports bpy)
  animation.py            keyframe, pop_in/out, pulse, move_to, flash, trace_stroke, interpolation
  camera.py               CameraRig: tracking shots + top-of-frame labels
  materials.py            emission materials (the neon look)
  palette.py              channel colors and fonts
  scene.py                render/output settings, glow, voice-over strip, markers, starfield
  shapes.py               rects, text, neon polylines, pixel grids, spheres, outline helpers
  timeline.py             Timeline: beat and word times from timings.json
explainer_pipeline/     command-line pipeline (`explainer ...`)
  voice.py                Kokoro / say TTS, trimming, gap fitting, timings.json
  blender.py              headless stills and renders
  captions.py             SRT export
  youtube.py              title, description, chapters, tags, checklist
  episode.py, audio.py, cli.py
episodes/NN-slug/       one folder per video: episode.toml, script.md, scene.py, voiceover/timings.json
templates/episode/      starting point for `explainer new`
docs/                   workflow, style guide, publishing guide, social/ posting kits
renders/                output (git-ignored)
```

## Tech

Blender 5.x (Eevee, compositor bloom, Video Sequencer audio) · Python 3.12 · Kokoro TTS ·
ffmpeg/ffprobe.

## License

Code is MIT ([LICENSE](LICENSE)). Rendered videos and the channel branding are not covered.
